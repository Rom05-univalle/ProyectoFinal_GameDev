"""Build, bake 3x PBR 2048px atlases, QA-check (0 errors), and export ViaductLab_Kit for Unity URP.

Produces:
  - ArtSource/Environment/ViaductLab_Kit.blend
  - Game/Assets/_Project/Art/Environment/Viaduct/*.fbx (16 modular viaduct, tower, drawbridge & lab assets)
  - Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_ViaductStructure_*.png (2048x2048)
  - Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_ViaductPropsHero_*.png (2048x2048)
  - Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_LabExterior_*.png (2048x2048)
  - Cycles beauty renders in Docs/Tests/Evidence/MISSION04/
"""
from math import atan2, cos, pi, radians, sin
from pathlib import Path
import json
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_OUT = ROOT / "ArtSource/Environment/ViaductLab_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Viaduct"
TEX_DIR = EXPORT_DIR / "Textures"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/MISSION04"

for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))


def fix_all_island_normals(bm):
    """Guarantee every closed connected mesh island has outward-facing normals (positive signed volume)."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f.index in visited:
            continue
        island = []
        stack = [f]
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            island.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
        vol = 0.0
        for fi in island:
            vs = [v.co for v in fi.verts]
            v0 = vs[0]
            for k in range(1, len(vs) - 1):
                vol += v0.dot(vs[k].cross(vs[k + 1])) / 6.0
        if vol < 0.0:
            bmesh.ops.reverse_faces(bm, faces=island)


def add_loft(bm, sections, mat_idx=0, cap_start=True, cap_end=True, smooth=True, closed_loop=False):
    rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in sections]
    n = len(rings[0])
    count = len(rings) if closed_loop else len(rings) - 1
    for i in range(count):
        r0, r1 = rings[i], rings[(i + 1) % len(rings)]
        for j in range(n):
            jn = (j + 1) % n
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.material_index = mat_idx
            f.smooth = smooth
    if not closed_loop and cap_start:
        f = bm.faces.new(list(reversed(rings[0])))
        f.material_index = mat_idx
        f.smooth = False
    if not closed_loop and cap_end:
        f = bm.faces.new(rings[-1])
        f.material_index = mat_idx
        f.smooth = False
    return rings


def add_box(bm, center, size, rot_euler=(0, 0, 0), mat_idx=0, bevel=0.0, bevel_segs=1):
    sx, sy, sz = size
    mat = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co = mat @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    edges = list({e for v in verts for e in v.link_edges})
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = True
    if bevel > 0.0:
        res = bmesh.ops.bevel(
            bm, geom=edges, offset=bevel, offset_type="OFFSET",
            segments=bevel_segs, profile=0.5, affect="EDGES", clamp_overlap=True,
        )
        for f in res.get("faces", []):
            f.material_index = mat_idx
            f.smooth = True
    return verts


def add_cyl(bm, p0, p1, r0, r1=None, segs=12, mat_idx=0, cap=True):
    if r1 is None:
        r1 = r0
    v0, v1 = Vector(p0), Vector(p1)
    span = v1 - v0
    if span.length < 1e-5:
        return []
    mid = (v0 + v1) * 0.5
    xform = Matrix.Translation(mid) @ span.to_track_quat("Z", "Y").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=cap, cap_tris=False, segments=segs,
        radius1=r0, radius2=r1, depth=span.length,
    )
    verts = ret["verts"]
    for v in verts:
        v.co = xform @ v.co
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = True
    return verts


def add_beam(bm, p0, p1, width, height, mat_idx=0, bevel=0.012):
    """Rectangular structural beam spanning cleanly from p0 to p1."""
    v0, v1 = Vector(p0), Vector(p1)
    span = v1 - v0
    length = span.length
    if length < 1e-4:
        return []
    mid = (v0 + v1) * 0.5
    q = span.to_track_quat("Y", "Z")
    rot = q.to_euler("XYZ")
    return add_box(bm, mid, (width, length, height), rot_euler=rot, mat_idx=mat_idx, bevel=bevel)


def add_arch_ribbon(bm, y0, y1, rx_in, rx_out, rz_in, rz_out, z_base, segs=14, mat_idx=0):
    """Solid arched masonry/concrete shell spanning X in [-rx_out, +rx_out] extruded along Y."""
    ring_pts = []
    for i in range(segs + 1):
        a = pi * (1.0 - i / segs)
        ring_pts.append((cos(a) * rx_out, z_base + sin(a) * rz_out))
    for i in range(segs + 1):
        a = pi * (i / segs)
        ring_pts.append((cos(a) * rx_in, z_base + sin(a) * rz_in))

    v0 = [bm.verts.new(Vector((x, y0, z))) for (x, z) in ring_pts]
    v1 = [bm.verts.new(Vector((x, y1, z))) for (x, z) in ring_pts]
    n = len(ring_pts)
    for i in range(n):
        inext = (i + 1) % n
        f = bm.faces.new((v0[i], v0[inext], v1[inext], v1[i]))
        f.material_index = mat_idx
        f.smooth = True
    m = segs + 1
    for i in range(segs):
        o0, o1 = i, i + 1
        i0, i1 = m + (segs - i), m + (segs - (i + 1))
        f0 = bm.faces.new((v0[o1], v0[o0], v0[i0], v0[i1]))
        f0.material_index = mat_idx
        f0.smooth = False
        f1 = bm.faces.new((v1[o0], v1[o1], v1[i1], v1[i0]))
        f1.material_index = mat_idx
        f1.smooth = False


def add_rail_bogie(bm, center_y, mat_dark, mat_steel, mat_rust, track_half=0.74, wheel_r=0.40):
    """Grounded freight railcar bogie with twin flanged wheelsets, bolster & coil springs."""
    add_box(bm, (0.0, center_y, wheel_r + 0.24), (1.76, 2.20, 0.28), mat_idx=mat_dark, bevel=0.02)
    for sx in (-1, 1):
        add_box(bm, (sx * (track_half + 0.14), center_y, wheel_r + 0.08),
                (0.18, 2.52, 0.28), mat_idx=mat_dark, bevel=0.015)
        for sy in (-0.34, 0.34):
            add_cyl(bm, (sx * (track_half + 0.14), center_y + sy, wheel_r + 0.18),
                    (sx * (track_half + 0.14), center_y + sy, wheel_r + 0.56),
                    0.11, 0.11, segs=10, mat_idx=mat_rust)
    for ay in (-0.86, 0.86):
        wy = center_y + ay
        add_cyl(bm, (-track_half - 0.18, wy, wheel_r), (track_half + 0.18, wy, wheel_r),
                0.085, 0.085, segs=10, mat_idx=mat_dark)
        for sx in (-1, 1):
            wx = sx * track_half
            add_cyl(bm, (wx - 0.075, wy, wheel_r), (wx + 0.075, wy, wheel_r),
                    wheel_r, wheel_r, segs=16, mat_idx=mat_steel)
            fx_in = wx - sx * 0.085
            add_cyl(bm, (fx_in - sx * 0.025, wy, wheel_r), (fx_in + sx * 0.015, wy, wheel_r),
                    wheel_r + 0.035, wheel_r + 0.035, segs=16, mat_idx=mat_dark)
            add_box(bm, (wx + sx * 0.16, wy, wheel_r), (0.16, 0.24, 0.24), mat_idx=mat_rust, bevel=0.012)


def finalize_mesh(bm, name, wear_fn=None, ground=True):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0003, edges=bm.edges)
    fix_all_island_normals(bm)

    if ground:
        min_z = min(v.co.z for v in bm.verts)
        if abs(min_z) > 1e-5:
            for v in bm.verts:
                v.co.z -= min_z

    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()

    col_attr = me.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    verts = me.vertices
    vals = np.zeros(len(me.loops) * 4, dtype=np.float32)
    vals[3::4] = 1.0
    if wear_fn is not None:
        for i, loop in enumerate(me.loops):
            r, g, b = wear_fn(verts[loop.vertex_index].co)
            vals[i * 4 + 0] = max(0.0, min(1.0, r))
            vals[i * 4 + 1] = max(0.0, min(1.0, g))
            vals[i * 4 + 2] = max(0.0, min(1.0, b))
    col_attr.data.foreach_set("color", vals)
    return me


# =====================================================================
# MATERIAL INDICES — ATLAS 1 (Viaduct Structure, Portal, Bridge Spans)
# =====================================================================
VS_CONCRETE_WEATHERED = 0
VS_CONCRETE_DARK = 1
VS_ROCK_BASALT = 2
VS_TRUSS_SLATE_BLUE = 3
VS_STEEL_DARK = 4
VS_STEEL_GALV = 5
VS_RUST_HEAVY = 6
VS_ASPHALT_DAMP = 7
VS_BALLAST = 8
VS_WOOD_SLEEPER = 9
VS_HAZARD_YELLOW = 10
VS_AMBER_EMIT = 11
VS_PINE_FOLIAGE = 12

# =====================================================================
# MATERIAL INDICES — ATLAS 2 (Tower, Stairs, Freight Car, Drawbridge)
# =====================================================================
VP_BRICK_OXIDE = 0
VP_CONCRETE_MID = 1
VP_STEEL_SLATE = 2
VP_STEEL_DARK = 3
VP_STEEL_GALV = 4
VP_STEEL_TREAD = 5
VP_FREIGHT_TEAL = 6
VP_RUST_HEAVY = 7
VP_HAZARD_YELLOW = 8
VP_CRIMSON = 9
VP_GLASS_DARK = 10
VP_AMBER_EMIT = 11
VP_CYAN_EMIT = 12
VP_WHITE_EMIT = 13

# =====================================================================
# MATERIAL INDICES — ATLAS 3 (Laboratory Brutalist Exterior & Towers)
# =====================================================================
LE_CONCRETE_BRUTAL = 0
LE_CONCRETE_DARK = 1
LE_TITANIUM_DARK = 2
LE_STEEL_ARMOR = 3
LE_CRIMSON_BIO = 4
LE_HAZARD_YELLOW = 5
LE_GLASS_SLIT = 6
LE_RUST_VENT = 7
LE_WHITE_DECON_EMIT = 8
LE_AMBER_WARN_EMIT = 9
LE_CYAN_BIO_EMIT = 10


# =====================================================================
# ATLAS 1 BUILDERS (Viaduct Architecture & Spans)
# =====================================================================

def build_tunnel_portal():
    """Reinforced concrete railway tunnel portal embedded in basalt cliff flanks (14.4 x 7.6 x 9.6 m).
    Matches Mission03 north metro tunnel opening (clear arch opening 6.8 m wide x 5.2 m high).
    """
    bm = bmesh.new()
    # Solid lower flank pier plinths (left/right of 6.8 m track opening)
    for sx in (-1, 1):
        add_box(bm, (sx * 5.2, 0.0, 2.44), (3.6, 5.4, 4.88), mat_idx=VS_CONCRETE_WEATHERED, bevel=0.06, bevel_segs=2)
        # Stepped buttress wing pilasters along front face (-Y -> Unity +Z)
        add_box(bm, (sx * 4.5, -2.65, 2.38), (1.35, 0.88, 4.72), mat_idx=VS_CONCRETE_DARK, bevel=0.05, bevel_segs=2)
        # Angled basalt rock cliff flanks hugging the concrete portal
        add_box(bm, (sx * 7.4, 0.6, 3.60), (2.4, 6.2, 7.20),
                rot_euler=(0.0, sx * radians(-12), sx * radians(8)), mat_idx=VS_ROCK_BASALT, bevel=0.22, bevel_segs=2)
        add_box(bm, (sx * 6.9, -1.6, 1.98), (2.2, 3.2, 3.90),
                rot_euler=(radians(8), sx * radians(-16), 0.0), mat_idx=VS_ROCK_BASALT, bevel=0.18, bevel_segs=2)
        # Recessed drainage niche & steel grating
        add_box(bm, (sx * 4.5, -3.05, 0.58), (0.68, 0.14, 0.80), mat_idx=VS_STEEL_DARK, bevel=0.015)

    # Vaulted concrete arch crown spanning over track mouth (X = -3.4..+3.4, arch spring Z = 2.50)
    add_arch_ribbon(bm, -2.55, 2.55, rx_in=3.45, rx_out=5.10, rz_in=2.75, rz_out=4.15, z_base=2.50, segs=14,
                    mat_idx=VS_CONCRETE_WEATHERED)
    # Front proud keystone ring moulding (offset z_base & y so zero coplanar faces with main arch!)
    add_arch_ribbon(bm, -2.94, -2.52, rx_in=3.35, rx_out=4.10, rz_in=2.68, rz_out=3.38, z_base=2.44, segs=14,
                    mat_idx=VS_CONCRETE_DARK)
    add_box(bm, (0.0, 0.15, 7.45), (12.8, 5.16, 2.72), mat_idx=VS_CONCRETE_WEATHERED, bevel=0.08, bevel_segs=2)
    # Heavy overhanging rain cornice / parapet coping & steel safety fence along portal crest
    add_box(bm, (0.0, -2.48, 8.85), (13.4, 0.96, 0.56), mat_idx=VS_CONCRETE_DARK, bevel=0.04, bevel_segs=2)
    for px in (-5.6, -3.4, -1.2, 1.2, 3.4, 5.6):
        add_cyl(bm, (px, -2.62, 8.95), (px, -2.62, 9.75), 0.045, 0.045, segs=8, mat_idx=VS_STEEL_GALV)
    for rz in (9.32, 9.68):
        add_cyl(bm, (-5.7, -2.62, rz), (5.7, -2.62, rz), 0.032, 0.032, segs=8, mat_idx=VS_STEEL_GALV)

    # Overhead catenary portal bracket + twin tunnel entry warning beacons
    add_box(bm, (0.0, -2.85, 5.48), (2.4, 0.36, 0.24), mat_idx=VS_STEEL_DARK, bevel=0.02)
    for bx in (-3.65, 3.65):
        add_box(bm, (bx, -3.05, 4.35), (0.34, 0.28, 0.72), mat_idx=VS_STEEL_DARK, bevel=0.02)
        add_box(bm, (bx, -3.17, 4.50), (0.20, 0.10, 0.22), mat_idx=VS_AMBER_EMIT, bevel=0.01)
        add_box(bm, (bx, -3.17, 4.18), (0.20, 0.10, 0.22), mat_idx=VS_HAZARD_YELLOW, bevel=0.01)

    # Deep tunnel dark backplate seal at +Y (inset slightly past arch rear to avoid coplanar overlap)
    add_box(bm, (0.0, 2.66, 3.16), (7.6, 0.44, 6.24), mat_idx=VS_ROCK_BASALT)

    return finalize_mesh(bm, "Viaduct_TunnelPortal",
                         wear_fn=lambda co: (0.45 if co.z < 1.6 else 0.18, 0.35 if co.z < 2.2 else 0.08, 0.28 if co.z > 8.2 else 0.0))


def build_deck_broken():
    """Collapsed concrete railway viaduct breakaway section with exposed bent I-beams & twisted rails (10.4 x 9.8 x 4.4 m).
    Intact deck on +Y side (mating with intact viaduct/train), jagged collapse overhang on -Y side (Unity +Z).
    """
    bm = bmesh.new()
    # Intact rear viaduct concrete deck & pier girder box (distinct rear Y faces to prevent coplanar overlap)
    add_box(bm, (0.0, 2.65, 2.75), (9.8, 4.30, 1.70), mat_idx=VS_CONCRETE_WEATHERED, bevel=0.05, bevel_segs=2)
    add_box(bm, (0.0, 2.63, 3.64), (9.4, 4.22, 0.16), mat_idx=VS_ASPHALT_DAMP, bevel=0.02)
    # Deep concrete box-girder underside & pier saddle
    add_box(bm, (0.0, 2.88, 1.15), (7.4, 3.66, 2.30), mat_idx=VS_CONCRETE_DARK, bevel=0.06, bevel_segs=2)

    # Stepped jagged broken slabs cascading downward toward -Y (dramatic collapsed silhouette)
    slab_specs = [
        (-3.2, -0.35, 2.95, (3.1, 2.6, 1.25), (radians(14), radians(-6), radians(4))),
        ( 0.2, -0.78, 2.62, (3.4, 3.1, 1.15), (radians(22), radians(5), radians(-3))),
        ( 3.1, -0.15, 3.04, (3.0, 2.4, 1.20), (radians(11), radians(8), radians(3))),
        (-1.6, -2.42, 1.72, (2.6, 2.5, 0.85), (radians(34), radians(-10), radians(6))),
        ( 2.1, -2.10, 1.96, (2.7, 2.3, 0.82), (radians(29), radians(9), radians(-5))),
    ]
    for cx, cy, cz, sz, rot in slab_specs:
        add_box(bm, (cx, cy, cz), sz, rot_euler=rot, mat_idx=VS_CONCRETE_WEATHERED, bevel=0.05, bevel_segs=2)

    # Exposed rusted longitudinal steel girder I-beams snapping downward out of the fracture
    for gx, drop_z, end_y in ((-3.4, 2.10, -4.35), (-1.1, 1.45, -4.70), (1.2, 1.65, -4.55), (3.4, 2.25, -4.20)):
        add_beam(bm, (gx, 1.80, 2.95), (gx, end_y, drop_z), 0.26, 0.42, mat_idx=VS_RUST_HEAVY, bevel=0.015)
        add_beam(bm, (gx, 1.92, 3.22), (gx, end_y + 0.18, drop_z + 0.24), 0.38, 0.08, mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.008)

    # Ballast bed, wooden sleepers & twisted cantilevered twin steel rails overhanging the void
    add_box(bm, (0.0, 2.74, 3.74), (3.2, 3.92, 0.16), mat_idx=VS_BALLAST, bevel=0.03)
    for sy in (4.3, 3.6, 2.9, 2.2, 1.5, 0.8):
        add_box(bm, (0.0, sy, 3.84), (2.45, 0.24, 0.14), mat_idx=VS_WOOD_SLEEPER, bevel=0.015)
    for sx in (-0.74, 0.74):
        add_beam(bm, (sx, 4.68, 3.96), (sx, 0.56, 3.96), 0.11, 0.16, mat_idx=VS_STEEL_GALV, bevel=0.01)
        add_beam(bm, (sx, 0.62, 3.94), (sx + sx * 0.22, -2.40, 3.15), 0.10, 0.15, mat_idx=VS_RUST_HEAVY, bevel=0.01)
        add_beam(bm, (sx + sx * 0.22, -2.34, 3.13), (sx + sx * 0.42, -4.45, 1.90), 0.095, 0.14, mat_idx=VS_RUST_HEAVY, bevel=0.01)

    # Hazard warning stripe curb & broken parapet stubs on left/right edges
    for sx in (-1, 1):
        add_box(bm, (sx * 4.55, 2.70, 4.08), (0.65, 4.04, 0.88), mat_idx=VS_CONCRETE_DARK, bevel=0.04, bevel_segs=2)
        add_box(bm, (sx * 4.22, 2.70, 3.86), (0.08, 3.86, 0.26), mat_idx=VS_HAZARD_YELLOW, bevel=0.01)

    return finalize_mesh(bm, "Viaduct_DeckBroken",
                         wear_fn=lambda co: (0.55 if co.y < 0.0 else 0.24, 0.42 if co.z < 2.2 else 0.12, 0.15))


def build_steel_truss_span():
    """Modular riveted Warren-truss railway bridge span wall + overhead lateral bracing (3.4 x 12.0 x 6.4 m)."""
    bm = bmesh.new()
    # Heavy bottom & top box-girder chords running along Y (-6.0 .. +6.0)
    add_box(bm, (0.0, 0.0, 0.34), (0.72, 12.0, 0.68), mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.025, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 6.04), (0.74, 12.0, 0.62), mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.025, bevel_segs=2)
    # Flange cover plates with gusset depth
    add_box(bm, (0.0, 0.0, 0.70), (0.82, 11.94, 0.08), mat_idx=VS_STEEL_DARK, bevel=0.01)
    add_box(bm, (0.0, 0.0, 5.70), (0.82, 11.94, 0.08), mat_idx=VS_STEEL_DARK, bevel=0.01)

    # Vertical end & midpoint posts + Warren diagonal struts + bolted gusset plates
    bay_ys = (-5.7, -3.8, -1.9, 0.0, 1.9, 3.8, 5.7)
    for i, y in enumerate(bay_ys):
        thick = 0.48 if i in (0, 3, 6) else 0.28
        add_box(bm, (0.0, y, 3.20), (0.48, thick, 5.36), mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.018)
        add_box(bm, (0.0, y, 0.88), (0.64, 0.92, 0.56), mat_idx=VS_RUST_HEAVY, bevel=0.015)
        add_box(bm, (0.0, y, 5.52), (0.64, 0.92, 0.56), mat_idx=VS_RUST_HEAVY, bevel=0.015)

    for i in range(len(bay_ys) - 1):
        y0, y1 = bay_ys[i], bay_ys[i + 1]
        if i % 2 == 0:
            add_beam(bm, (0.0, y0, 0.68), (0.0, y1, 5.72), 0.34, 0.34, mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.015)
        else:
            add_beam(bm, (0.0, y0, 5.72), (0.0, y1, 0.68), 0.34, 0.34, mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.015)

    # Cantilevered upper overhead portal cross-arm + knee braces (projects toward +X into bridge lane)
    for py in (-5.7, 0.0, 5.7):
        add_box(bm, (1.45, py, 6.02), (2.95, 0.46, 0.54), mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.02)
        add_beam(bm, (0.20, py, 4.35), (1.75, py, 5.88), 0.24, 0.24, mat_idx=VS_STEEL_DARK, bevel=0.01)

    # Mid-height safety guard-rail beam firmly biting into vertical posts along +X inner face
    add_box(bm, (0.26, 0.0, 1.32), (0.22, 11.74, 0.26), mat_idx=VS_HAZARD_YELLOW, bevel=0.015)

    return finalize_mesh(bm, "Viaduct_SteelTrussSpan",
                         wear_fn=lambda co: (0.48 if co.z < 1.5 else 0.16, 0.28 if co.z < 1.1 else 0.05, 0.0))


def build_parapet_wall():
    """Heavy beveled concrete viaduct parapet wall (1.35 m) topped with tubular steel stanchions & tension cables (0.95 x 10.0 x 2.20 m)."""
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 0.20), (0.92, 10.0, 0.40), mat_idx=VS_CONCRETE_DARK, bevel=0.04, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 0.78), (0.64, 9.96, 0.88), mat_idx=VS_CONCRETE_WEATHERED, bevel=0.04, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 1.28), (0.76, 10.04, 0.18), mat_idx=VS_CONCRETE_DARK, bevel=0.025, bevel_segs=2)
    for py in (-4.6, -2.3, 0.0, 2.3, 4.6):
        add_box(bm, (0.0, py, 0.72), (0.74, 0.36, 1.12), mat_idx=VS_CONCRETE_DARK, bevel=0.025)
        add_box(bm, (0.37, py, 0.92), (0.04, 0.18, 0.10), mat_idx=VS_HAZARD_YELLOW, bevel=0.005)
        add_box(bm, (0.0, py, 1.39), (0.22, 0.22, 0.06), mat_idx=VS_STEEL_DARK, bevel=0.008)
        add_cyl(bm, (0.0, py, 1.38), (0.0, py, 2.18), 0.042, 0.042, segs=10, mat_idx=VS_STEEL_GALV)
    add_cyl(bm, (0.0, -4.96, 2.14), (0.0, 4.96, 2.14), 0.036, 0.036, segs=10, mat_idx=VS_STEEL_GALV)
    for rz in (1.62, 1.88):
        add_cyl(bm, (0.0, -4.96, rz), (0.0, 4.96, rz), 0.018, 0.018, segs=8, mat_idx=VS_STEEL_DARK)

    return finalize_mesh(bm, "Viaduct_ParapetWall",
                         wear_fn=lambda co: (0.42 if co.z < 0.55 else 0.16, 0.25 if co.z < 0.45 else 0.0, 0.12 if co.z > 1.2 else 0.0))


def build_pier_column():
    """Monumental tapered concrete viaduct pier column with hammerhead capital (6.4 x 3.8 x 18.0 m) for the dawn gorge."""
    bm = bmesh.new()
    def oct_ring(cx, cy, z, rx, ry):
        pts = []
        for k in range(8):
            a = pi / 8.0 + 2.0 * pi * k / 8.0
            pts.append((cx + cos(a) * rx, cy + sin(a) * ry, z))
        return pts

    add_loft(bm, [
        oct_ring(0.0, 0.0, 0.0, 2.25, 1.75),
        oct_ring(0.0, 0.0, 2.2, 1.85, 1.45),
        oct_ring(0.0, 0.0, 14.8, 1.52, 1.18),
        oct_ring(0.0, 0.0, 16.4, 2.75, 1.55),
    ], mat_idx=VS_CONCRETE_WEATHERED, cap_start=True, cap_end=True, smooth=False)

    add_box(bm, (0.0, 0.0, 17.05), (6.40, 2.95, 1.45), mat_idx=VS_CONCRETE_DARK, bevel=0.08, bevel_segs=2)
    for sx in (-2.1, 0.0, 2.1):
        add_box(bm, (sx, 0.0, 17.88), (0.95, 1.10, 0.28), mat_idx=VS_STEEL_DARK, bevel=0.02)
    for tz in (5.0, 10.0, 14.2):
        add_box(bm, (0.0, 0.0, tz), (3.55, 2.75, 0.42), mat_idx=VS_CONCRETE_DARK, bevel=0.04)

    return finalize_mesh(bm, "Viaduct_PierColumn",
                         wear_fn=lambda co: (0.48 if co.z < 6.0 else 0.22, 0.35 if co.z < 4.0 else 0.08, 0.0))


def build_catwalk_deck():
    """Modular perforated-steel overhead catwalk deck (4.4 x 10.0 x 1.52 m).
    Bottom flange at Z = 0.0, walkable anti-slip steel deck surface at Z = +0.36 m, safety railings up to Z = +1.52 m.
    """
    bm = bmesh.new()
    # Twin longitudinal structural I-beam stringers (inset 2 cm from deck ends) + cross joists inside stringers
    for sx in (-1.94, 1.94):
        add_box(bm, (sx, 0.0, 0.17), (0.24, 9.94, 0.34), mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.018)
    for cy in (-4.7, -3.15, -1.58, 0.0, 1.58, 3.15, 4.7):
        add_box(bm, (0.0, cy, 0.16), (3.84, 0.16, 0.24), mat_idx=VS_STEEL_DARK, bevel=0.012)
    # Walkable steel checker-plate deck slab (top surface flush at Z = 0.36 m, full 10.00 m length)
    add_box(bm, (0.0, 0.0, 0.33), (4.20, 10.00, 0.06), mat_idx=VS_ASPHALT_DAMP, bevel=0.006)
    # Safety yellow kickplates (narrower than stanchion diameter so zero coplanar faces!) + tubular railings
    for sx in (-2.04, 2.04):
        add_box(bm, (sx, 0.0, 0.44), (0.048, 9.88, 0.18), mat_idx=VS_HAZARD_YELLOW, bevel=0.006)
        for py in (-4.6, -2.3, 0.0, 2.3, 4.6):
            add_cyl(bm, (sx, py, 0.28), (sx, py, 1.50), 0.044, 0.044, segs=10, mat_idx=VS_STEEL_GALV)
        for rz in (0.94, 1.48):
            add_cyl(bm, (sx, -4.90, rz), (sx, 4.90, rz), 0.032, 0.032, segs=10, mat_idx=VS_STEEL_GALV)

    return finalize_mesh(bm, "Viaduct_CatwalkDeck",
                         wear_fn=lambda co: (0.28 if co.z < 0.5 else 0.08, 0.12 if co.z < 0.38 else 0.0, 0.0))


# =====================================================================
# ATLAS 2 BUILDERS (Stairs, Signal Tower, Freight Car, Console, Drawbridge)
# =====================================================================

def build_catwalk_stair_hero():
    """Wide industrial steel staircase rising +3.60 m over 10.80 m horizontal run (exact 18.435 deg slope!).
    24 solid beveled steel treads (0.45 m deep x 0.15 m rise), 3.20 m clear inner width, heavy side I-beam
    stringers, bottom/top landing plates, under-stair support bents & continuous tubular handrails.
    Bottom threshold at Blender Y = +5.40 (Unity Z = -5.40), top landing at Blender Y = -5.40 (Unity Z = +5.40).
    """
    bm = bmesh.new()
    steps = 24
    run_per = 0.45
    rise_per = 0.15
    total_run = steps * run_per    # 10.80 m
    total_rise = steps * rise_per  # 3.60 m
    y_start = total_run * 0.5      # +5.40 m (bottom)
    y_end = -total_run * 0.5       # -5.40 m (top)
    clear_half_x = 1.66            # 3.32 m wide walkable treads

    # Solid sloped underside steel soffit stringer spine (kept strictly >= Z=0.00 so finalize_mesh shift == 0.000!)
    for sx in (-clear_half_x - 0.14, 0.0, clear_half_x + 0.14):
        w = 0.24 if sx != 0.0 else 0.32
        add_beam(bm, (sx, y_start - 0.15, 0.22), (sx, y_end - 0.10, total_rise - 0.24),
                 w, 0.32, mat_idx=VP_STEEL_SLATE, bevel=0.012)

    # Bottom approach threshold plate (Z = 0.00..0.04, flush with floor so finalize_mesh min_z == 0.000!)
    add_box(bm, (0.0, y_start + 0.38, 0.02), (clear_half_x * 2 + 0.44, 0.72, 0.04), mat_idx=VP_STEEL_TREAD, bevel=0.006)

    # First 23 solid grounded steel-grate stair treads; step 24 extends seamlessly into top landing (EXACT Z=3.600!)
    for i in range(steps - 1):
        ty_front = y_start - i * run_per
        ty_mid = ty_front - run_per * 0.5
        tz_top = (i + 1) * rise_per
        tread_h = min(0.24, tz_top - 0.005)
        add_box(bm, (0.0, ty_mid, tz_top - tread_h * 0.5), (clear_half_x * 2 + 0.08, run_per + 0.04, tread_h),
                mat_idx=VP_STEEL_TREAD, bevel=0.008, bevel_segs=2)
        add_box(bm, (0.0, ty_front - 0.025, tz_top - 0.006), (clear_half_x * 2 - 0.08, 0.055, 0.020),
                mat_idx=VP_HAZARD_YELLOW, bevel=0.004)
    # 24th step + top landing plate as ONE continuous top deck slab at Z = 3.60 (Y = -4.95 .. -6.36)
    add_box(bm, (0.0, y_end - 0.255, total_rise - 0.14), (clear_half_x * 2 + 0.46, 1.42, 0.28),
            mat_idx=VP_STEEL_TREAD, bevel=0.012, bevel_segs=2)
    add_box(bm, (0.0, y_end + 0.425, total_rise - 0.006), (clear_half_x * 2 - 0.08, 0.055, 0.024),
            mat_idx=VP_HAZARD_YELLOW, bevel=0.004)

    # Grounded steel support column bents anchoring mid-span & top landing firmly to Z = 0.0
    for bent_y, bent_z in ((0.0, total_rise * 0.5 - 0.16), (y_end - 0.55, total_rise - 0.22)):
        for sx in (-clear_half_x - 0.12, clear_half_x + 0.12):
            add_box(bm, (sx, bent_y, 0.09), (0.44, 0.44, 0.18), mat_idx=VP_CONCRETE_MID, bevel=0.02)
            add_box(bm, (sx, bent_y, 0.14 + (bent_z - 0.14) * 0.5), (0.24, 0.24, bent_z - 0.14),
                    mat_idx=VP_STEEL_DARK, bevel=0.015)
        if bent_z > 2.6:
            add_beam(bm, (-clear_half_x - 0.12, bent_y, bent_z - 0.35),
                     (clear_half_x + 0.12, bent_y, bent_z - 0.35), 0.18, 0.22, mat_idx=VP_STEEL_SLATE)

    # Continuous sloped industrial handrails & stanchions along left & right stringers
    post_count = 7
    for sx in (-clear_half_x - 0.14, clear_half_x + 0.14):
        for k in range(post_count):
            t = k / (post_count - 1)
            py = y_start - t * total_run
            pz = t * total_rise
            add_cyl(bm, (sx, py, pz + 0.04), (sx, py, pz + 1.14), 0.038, 0.038, segs=10, mat_idx=VP_STEEL_GALV)
        for rz in (0.62, 1.12):
            add_cyl(bm, (sx, y_start + 0.08, rz), (sx, y_end - 0.04, total_rise + rz), 0.036, 0.036, segs=10, mat_idx=VP_STEEL_GALV)
            add_cyl(bm, (sx, y_end - 0.02, total_rise + rz - 0.008), (sx, y_end - 0.90, total_rise + rz - 0.008),
                    0.034, 0.034, segs=10, mat_idx=VP_STEEL_GALV)
        add_cyl(bm, (sx, y_end - 0.86, total_rise - 0.04), (sx, y_end - 0.86, total_rise + 1.14), 0.038, 0.038, segs=10, mat_idx=VP_STEEL_GALV)

    return finalize_mesh(bm, "Viaduct_CatwalkStair_Hero",
                         wear_fn=lambda co: (0.34 if co.z < 0.6 else 0.14, 0.18 if co.z < 0.3 else 0.0, 0.0))


def build_signal_tower():
    """Iconic 2-story brick-and-steel railway Signal Control Tower (12.4 x 9.6 x 8.4 m).
    Lower level (Z = 0..3.6 m): open-front counterweight & relay bay (facing +Y -> Unity -Z toward yard) with
    NO raised interior floor slab (walkable ground stays flush at Z = 0.00 on S02_YardDeck!), solid rear/side walls
    and heavy steel ceiling girders; upper level (Z = 3.6..7.6 m): cantilevered glazed panoramic cabin & roof.
    """
    bm = bmesh.new()
    # Grounded perimeter foundation plinths ONLY under rear/side walls (non-coplanar Z bases -> 0 z-fight!)
    add_box(bm, (0.0, -4.18, 0.18), (12.24, 0.96, 0.36), mat_idx=VP_CONCRETE_MID, bevel=0.03, bevel_segs=2)
    for sx in (-5.58, 5.58):
        add_box(bm, (sx, -0.35, 0.20), (0.98, 7.60, 0.34), mat_idx=VP_CONCRETE_MID, bevel=0.03, bevel_segs=2)
    # Rear brick wall (-Y -> Unity +Z) seated cleanly inside rear plinth (Z = 0.26..3.68 -> 0 coplanar bottom!)
    add_box(bm, (0.0, -4.15, 1.97), (11.76, 0.68, 3.42), mat_idx=VP_BRICK_OXIDE, bevel=0.04, bevel_segs=2)
    # Left & right side brick walls seated inside side plinths (Z = 0.28..3.72)
    for sx in (-5.58, 5.58):
        add_box(bm, (sx, -0.35, 2.00), (0.72, 7.64, 3.44), mat_idx=VP_BRICK_OXIDE, bevel=0.04, bevel_segs=2)
    # Front portal corner piers leaving wide 8.6 m clear entrance bay into lower counterweight room
    for sx in (-5.05, 5.05):
        add_box(bm, (sx, 3.85, 1.82), (1.76, 0.94, 3.64), mat_idx=VP_CONCRETE_MID, bevel=0.04, bevel_segs=2)
        add_box(bm, (sx, 4.34, 0.92), (1.30, 0.08, 0.28), mat_idx=VP_HAZARD_YELLOW, bevel=0.008)
    # Heavy steel lintel girder across lower bay entrance + interior structural ceiling slab
    add_box(bm, (0.0, 3.85, 3.46), (11.96, 1.00, 0.42), mat_idx=VP_STEEL_SLATE, bevel=0.025)
    add_box(bm, (0.0, 0.0, 3.76), (12.40, 9.60, 0.44), mat_idx=VP_CONCRETE_MID, bevel=0.04, bevel_segs=2)

    # Interior lower counterweight iron drums & hydraulic pipes mounted flush at Z = 0.00 clear of rear plinth
    for cx in (-3.2, -1.6, 1.6, 3.2):
        add_box(bm, (cx, -3.18, 0.04), (0.88, 0.88, 0.08), mat_idx=VP_STEEL_DARK, bevel=0.012)
        add_cyl(bm, (cx, -3.18, 0.06), (cx, -3.18, 3.60), 0.34, 0.34, segs=12, mat_idx=VP_RUST_HEAVY)
        add_box(bm, (cx, -3.18, 1.85), (0.86, 0.82, 0.24), mat_idx=VP_STEEL_DARK, bevel=0.015)

    # Cantilevered Upper Observation Cabin (Z = 3.94..7.05 m)
    add_box(bm, (0.0, 0.0, 4.56), (12.00, 9.00, 1.26), mat_idx=VP_STEEL_SLATE, bevel=0.04, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 5.84), (11.52, 8.52, 1.48), mat_idx=VP_GLASS_DARK, bevel=0.02)
    add_box(bm, (0.0, 0.0, 4.92), (12.16, 9.16, 0.24), mat_idx=VP_CRIMSON, bevel=0.012)
    for mx in (-5.78, -3.85, -1.92, 0.0, 1.92, 3.85, 5.78):
        for sy in (-4.38, 4.38):
            add_box(bm, (mx, sy, 5.84), (0.24, 0.28, 1.56), mat_idx=VP_STEEL_DARK, bevel=0.012)
    for my in (-2.20, 0.0, 2.20):
        for sx in (-5.88, 5.88):
            add_box(bm, (sx, my, 5.84), (0.28, 0.24, 1.56), mat_idx=VP_STEEL_DARK, bevel=0.012)
    add_box(bm, (0.0, 0.0, 6.76), (12.24, 9.24, 0.44), mat_idx=VP_STEEL_SLATE, bevel=0.03, bevel_segs=2)

    # Interior glowing instrument bank anchored to upper cabin floor (avoids floating/enclosed warning)
    add_box(bm, (0.0, 3.65, 5.18), (7.6, 0.55, 0.62), mat_idx=VP_CYAN_EMIT, bevel=0.01)

    # Sloped pitched industrial steel roof (clean closed prism, inset slightly into header)
    add_loft(bm, [
        [(-6.6, -5.0, 6.94), (6.6, -5.0, 6.94), (6.6, 5.0, 6.94), (-6.6, 5.0, 6.94)],
        [(-6.4, -4.8, 7.18), (6.4, -4.8, 7.18), (6.4, 4.8, 7.18), (-6.4, 4.8, 7.18)],
        [(-4.6, -2.4, 7.98), (4.6, -2.4, 7.98), (4.6, 2.4, 7.98), (-4.6, 2.4, 7.98)],
    ], mat_idx=VP_STEEL_DARK, cap_start=True, cap_end=True, smooth=False)
    add_box(bm, (-2.6, -1.0, 8.20), (1.85, 1.55, 0.76), mat_idx=VP_STEEL_SLATE, bevel=0.04)
    add_cyl(bm, (3.2, -0.6, 7.75), (3.2, -0.6, 10.65), 0.11, 0.055, segs=10, mat_idx=VP_STEEL_GALV)
    add_cyl(bm, (3.2, -0.6, 10.58), (3.2, -0.6, 10.88), 0.11, 0.08, segs=12, mat_idx=VP_AMBER_EMIT)
    # Single continuous dipole cross-bar across antenna mast (no doubled center cap!)
    add_cyl(bm, (3.2, -1.45, 9.65), (3.2, 0.25, 9.65), 0.028, 0.028, segs=8, mat_idx=VP_STEEL_GALV)

    for lx in (-2.4, 2.4):
        add_box(bm, (lx, 3.60, 3.30), (1.40, 0.24, 0.14), mat_idx=VP_WHITE_EMIT, bevel=0.01)

    return finalize_mesh(bm, "Viaduct_SignalTower",
                         wear_fn=lambda co: (0.44 if co.z < 1.5 else 0.16, 0.25 if co.z < 1.0 else 0.0, 0.14 if co.z > 7.0 else 0.0))


def build_freight_car():
    """Weathered industrial railway freight boxcar (3.30 x 11.60 x 3.88 m) on twin bogies with ribbed steel
    walls, sliding side doors, end access ladder, brake wheel & roof catwalk. Great viaduct cover prop.
    """
    bm = bmesh.new()
    add_rail_bogie(bm, -3.55, VP_STEEL_DARK, VP_STEEL_GALV, VP_RUST_HEAVY)
    add_rail_bogie(bm,  3.55, VP_STEEL_DARK, VP_STEEL_GALV, VP_RUST_HEAVY)

    add_box(bm, (0.0, 0.0, 0.96), (3.12, 11.40, 0.34), mat_idx=VP_STEEL_DARK, bevel=0.03, bevel_segs=2)
    for sy in (-5.82, 5.82):
        add_box(bm, (0.0, sy, 0.94), (0.58, 0.42, 0.34), mat_idx=VP_RUST_HEAVY, bevel=0.025)
    add_cyl(bm, (-0.85, -1.40, 0.68), (-0.85, 1.40, 0.68), 0.20, 0.20, segs=12, mat_idx=VP_RUST_HEAVY)

    add_box(bm, (0.0, 0.0, 2.34), (3.08, 11.12, 2.46), mat_idx=VP_FREIGHT_TEAL, bevel=0.04, bevel_segs=2)
    add_loft(bm, [
        [(-1.58, -5.62, 3.52), (1.58, -5.62, 3.52), (1.58, 5.62, 3.52), (-1.58, 5.62, 3.52)],
        [(-1.10, -5.58, 3.74), (1.10, -5.58, 3.74), (1.10, 5.58, 3.74), (-1.10, 5.58, 3.74)],
    ], mat_idx=VP_RUST_HEAVY, cap_start=True, cap_end=True, smooth=False)
    # Roof running board catwalk seated solidly into roof crown
    add_box(bm, (0.0, 0.0, 3.75), (0.64, 10.96, 0.12), mat_idx=VP_STEEL_TREAD, bevel=0.01)

    for sx in (-1, 1):
        for ry in (-4.8, -3.6, -2.4, 2.4, 3.6, 4.8):
            add_box(bm, (sx * 1.56, ry, 2.34), (0.10, 0.14, 2.36), mat_idx=VP_STEEL_SLATE, bevel=0.01)
        add_box(bm, (sx * 1.60, 0.12, 2.32), (0.12, 2.42, 2.24), mat_idx=VP_RUST_HEAVY, bevel=0.02, bevel_segs=2)
        add_box(bm, (sx * 1.59, 0.0, 3.48), (0.14, 5.20, 0.10), mat_idx=VP_STEEL_DARK, bevel=0.01)
        add_box(bm, (sx * 1.59, 0.0, 1.16), (0.14, 5.20, 0.10), mat_idx=VP_STEEL_DARK, bevel=0.01)
        add_box(bm, (sx * 1.57, 0.0, 1.38), (0.05, 10.80, 0.16), mat_idx=VP_HAZARD_YELLOW, bevel=0.006)

    for sy in (-5.58, 5.58):
        for rz in (1.55, 2.05, 2.55, 3.05):
            add_box(bm, (0.0, sy, rz), (2.88, 0.10, 0.12), mat_idx=VP_STEEL_SLATE, bevel=0.01)
    for lx in (0.92, 1.34):
        add_cyl(bm, (lx, -5.66, 0.96), (lx, -5.66, 3.66), 0.024, 0.024, segs=8, mat_idx=VP_STEEL_GALV)
    for rz in (1.28, 1.68, 2.08, 2.48, 2.88, 3.28):
        add_cyl(bm, (0.92, -5.66, rz), (1.34, -5.66, rz), 0.018, 0.018, segs=8, mat_idx=VP_STEEL_GALV)
    # Brake wheel shaft & rim firmly intersecting shaft
    add_cyl(bm, (-0.75, -5.62, 1.10), (-0.75, -5.62, 2.65), 0.028, 0.028, segs=8, mat_idx=VP_STEEL_DARK)
    add_cyl(bm, (-0.75, -5.60, 2.60), (-0.75, -5.76, 2.60), 0.26, 0.26, segs=14, mat_idx=VP_CRIMSON)

    return finalize_mesh(bm, "Viaduct_FreightCar",
                         wear_fn=lambda co: (0.48 if co.z < 1.3 else 0.18, 0.25 if co.z < 0.9 else 0.0, 0.0))


def build_control_console():
    """Weatherproof industrial railway/hydraulic control console (1.52 x 1.12 x 1.72 m) with angled backlit
    instrument panel, twin hydraulic throttle levers, rain hood canopy & top rotary status beacon.
    """
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 0.09), (1.46, 1.06, 0.18), mat_idx=VP_CONCRETE_MID, bevel=0.02, bevel_segs=2)
    add_box(bm, (0.0, 0.04, 0.62), (1.28, 0.86, 0.92), mat_idx=VP_STEEL_SLATE, bevel=0.025, bevel_segs=2)
    add_box(bm, (0.0, -0.40, 0.56), (0.96, 0.06, 0.66), mat_idx=VP_STEEL_DARK, bevel=0.012)
    add_box(bm, (0.0, -0.41, 0.22), (1.16, 0.06, 0.14), mat_idx=VP_HAZARD_YELLOW, bevel=0.008)
    add_box(bm, (0.0, -0.02, 1.14), (1.32, 0.92, 0.26), rot_euler=(radians(18), 0, 0),
            mat_idx=VP_STEEL_DARK, bevel=0.02, bevel_segs=2)
    add_box(bm, (-0.22, -0.14, 1.24), (0.64, 0.42, 0.05), rot_euler=(radians(18), 0, 0),
            mat_idx=VP_CYAN_EMIT, bevel=0.008)
    for lx in (0.28, 0.44):
        add_cyl(bm, (lx, -0.14, 1.18), (lx, -0.22, 1.44), 0.022, 0.022, segs=8, mat_idx=VP_STEEL_GALV)
        add_cyl(bm, (lx - 0.05, -0.22, 1.44), (lx + 0.05, -0.22, 1.44), 0.036, 0.036, segs=10, mat_idx=VP_CRIMSON)
    add_cyl(bm, (0.36, -0.34, 1.12), (0.36, -0.37, 1.20), 0.055, 0.055, segs=12, mat_idx=VP_CRIMSON)
    for sx in (-0.64, 0.64):
        add_box(bm, (sx, 0.12, 1.40), (0.08, 0.66, 0.64), mat_idx=VP_STEEL_SLATE, bevel=0.012)
    add_box(bm, (0.0, 0.02, 1.70), (1.40, 0.94, 0.09), rot_euler=(radians(-8), 0, 0),
            mat_idx=VP_STEEL_SLATE, bevel=0.015)
    add_cyl(bm, (0.0, 0.22, 1.72), (0.0, 0.22, 1.82), 0.10, 0.09, segs=12, mat_idx=VP_STEEL_DARK)
    add_cyl(bm, (0.0, 0.22, 1.80), (0.0, 0.22, 1.98), 0.085, 0.070, segs=12, mat_idx=VP_AMBER_EMIT)

    return finalize_mesh(bm, "Viaduct_ControlConsole",
                         wear_fn=lambda co: (0.32 if co.z < 0.35 else 0.08, 0.12 if co.z < 0.25 else 0.0, 0.0))


def build_light_mast():
    """Viaduct floodlight tower mast (1.5 x 1.3 x 7.6 m) with concrete plinth, electrical box & twin halogens."""
    bm = bmesh.new()
    # Grounded concrete base plinth (top at 0.64) + base flange plate embedded cleanly into plinth (bottom 0.61)
    add_box(bm, (0.0, 0.0, 0.32), (0.68, 0.68, 0.64), mat_idx=VP_CONCRETE_MID, bevel=0.04, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 0.66), (0.44, 0.44, 0.10), mat_idx=VP_STEEL_DARK, bevel=0.012)
    # Tapered galvanized steel mast pole + electrical control box
    add_cyl(bm, (0.0, 0.0, 0.64), (0.0, 0.0, 7.22), 0.145, 0.085, segs=12, mat_idx=VP_STEEL_GALV)
    add_box(bm, (0.0, -0.22, 1.55), (0.36, 0.22, 0.54), mat_idx=VP_STEEL_SLATE, bevel=0.018)
    add_box(bm, (0.0, -0.34, 1.72), (0.14, 0.04, 0.10), mat_idx=VP_AMBER_EMIT)
    # Crossbar yoke (top at 7.16, strictly below mast cap 7.22) & twin angled halogen housings
    add_box(bm, (0.0, -0.06, 7.08), (1.42, 0.16, 0.16), mat_idx=VP_STEEL_DARK, bevel=0.015)
    for lx in (-0.48, 0.48):
        add_box(bm, (lx, -0.22, 7.24), (0.46, 0.28, 0.34), rot_euler=(radians(28), 0, 0),
                mat_idx=VP_STEEL_SLATE, bevel=0.02, bevel_segs=2)
        add_box(bm, (lx, -0.34, 7.18), (0.38, 0.08, 0.26), rot_euler=(radians(28), 0, 0),
                mat_idx=VP_WHITE_EMIT, bevel=0.008)
    # Aviation cap beacon embedded cleanly into mast top
    add_cyl(bm, (0.0, 0.0, 7.16), (0.0, 0.0, 7.46), 0.06, 0.05, segs=10, mat_idx=VP_AMBER_EMIT)

    return finalize_mesh(bm, "Viaduct_LightMast",
                         wear_fn=lambda co: (0.38 if co.z < 1.0 else 0.10, 0.16 if co.z < 0.7 else 0.0, 0.0))


def build_drawbridge_hero():
    """Hero 26.0 m animated Bascule Drawbridge Leaf (9.4 x 26.0 x 4.8 m).
    Hinge pivot at local Blender (0, 0, 0); extends along Blender -Y (0.0 .. -26.0 -> Unity +Z 0.0 .. +26.0).
    Bottom girder flange sits at Z = 0.00 m, walkable anti-slip steel deck surface flush at Z = +0.42 m.
    """
    bm = bmesh.new()
    span = 26.0
    half_w = 4.65  # 9.30 m total width, 8.20 m clear roadway between side trusses

    # Heavy hinge trunnion axle bar at Y = 0.0 + twin longitudinal main bottom box-girders (inset 4 cm from ends)
    add_cyl(bm, (-half_w - 0.15, 0.0, 0.34), (half_w + 0.15, 0.0, 0.34), 0.28, 0.28, segs=16, mat_idx=VP_STEEL_DARK)
    for sx in (-half_w + 0.26, -1.65, 1.65, half_w - 0.26):
        add_box(bm, (sx, -span * 0.5, 0.19), (0.38, span - 0.08, 0.38), mat_idx=VP_STEEL_SLATE, bevel=0.02)

    # Transverse floor cross-beams inset inside outer girder ends (zero coplanar end faces!)
    for k in range(11):
        by = -0.35 - k * ((span - 0.70) / 10.0)
        add_box(bm, (0.0, by, 0.19), (half_w * 2 - 0.26, 0.26, 0.34), mat_idx=VP_STEEL_DARK, bevel=0.015)

    # Continuous walkable anti-slip steel grid roadway deck (top surface EXACT at Z = +0.42 m)
    add_box(bm, (0.0, -span * 0.5, 0.38), (half_w * 2 - 0.42, span, 0.08), mat_idx=VP_STEEL_TREAD, bevel=0.008)
    for sx in (-3.92, 3.92):
        add_box(bm, (sx, -span * 0.5, 0.46), (0.28, span - 0.24, 0.16), mat_idx=VP_HAZARD_YELLOW, bevel=0.012)
    # Far locking nose wedges at Y = -26.0
    for sx in (-3.2, 0.0, 3.2):
        add_box(bm, (sx, -span + 0.14, 0.20), (0.90, 0.42, 0.34), mat_idx=VP_RUST_HEAVY, bevel=0.02)

    # Twin side Bascule Tapered Warren Trusses (non-coplanar widths: girder 0.38, chord 0.36, posts 0.32, diags 0.24)
    bay_ys = [-0.20, -3.40, -6.60, -9.80, -13.0, -16.20, -19.40, -22.60, -25.80]
    bay_zs = [4.55, 4.35, 4.05, 3.65, 3.20, 2.78, 2.38, 2.05, 1.85]
    for sx in (-half_w + 0.26, half_w - 0.26):
        for i in range(len(bay_ys)):
            by, bz = bay_ys[i], bay_zs[i]
            add_box(bm, (sx, by, 0.24 + (bz - 0.24) * 0.5), (0.32, 0.28, bz - 0.24),
                    mat_idx=VP_STEEL_SLATE, bevel=0.015)
            add_box(bm, (sx, by, 0.56), (0.44, 0.62, 0.42), mat_idx=VP_RUST_HEAVY, bevel=0.012)
            if i < len(bay_ys) - 1:
                y0, z0 = bay_ys[i], bay_zs[i]
                y1, z1 = bay_ys[i + 1], bay_zs[i + 1]
                add_beam(bm, (sx, y0, z0), (sx, y1, z1), 0.36, 0.34, mat_idx=VP_STEEL_SLATE, bevel=0.015)
                if i % 2 == 0:
                    add_beam(bm, (sx, y0, 0.44), (sx, y1, z1 - 0.14), 0.24, 0.24, mat_idx=VP_STEEL_DARK, bevel=0.01)
                else:
                    add_beam(bm, (sx, y0, z0 - 0.14), (sx, y1, 0.44), 0.24, 0.24, mat_idx=VP_STEEL_DARK, bevel=0.01)
        # Continuous inner waist safety rail + deck-edge amber lights mounted solidly ON the rail
        rail_x = sx - (0.20 if sx > 0 else -0.20)
        add_box(bm, (rail_x, -span * 0.5, 1.18), (0.16, span - 0.34, 0.18),
                mat_idx=VP_STEEL_GALV, bevel=0.01)
        for ly in (-4.0, -10.5, -17.0, -23.5):
            add_box(bm, (rail_x, ly, 1.30), (0.12, 0.72, 0.10),
                    mat_idx=VP_AMBER_EMIT, bevel=0.008)

    # Overhead portal tie arch near the hinge (Z = 4.45 m)
    add_box(bm, (0.0, -3.40, 4.45), (half_w * 2 - 0.28, 0.44, 0.40), mat_idx=VP_STEEL_SLATE, bevel=0.02)
    for sx in (-1, 1):
        add_beam(bm, (sx * (half_w - 0.30), -3.40, 3.15), (sx * (half_w - 1.55), -3.40, 4.35),
                 0.22, 0.22, mat_idx=VP_STEEL_DARK)

    return finalize_mesh(bm, "Viaduct_Drawbridge_Hero",
                         wear_fn=lambda co: (0.42 if co.z < 0.8 else 0.14, 0.22 if co.z < 0.5 else 0.0, 0.0))


# =====================================================================
# ATLAS 3 BUILDERS (Drawbridge Tower & Brutalist Laboratory Exterior)
# =====================================================================

def build_drawbridge_tower():
    """Monumental Bascule Drawbridge Trunnion Portal & Counterweight Gantry (14.2 x 7.4 x 11.4 m).
    Clear 9.8 m central roadway opening (X = -4.9 .. +4.9, Z = 0..6.2 m) so the 9.3 m drawbridge pivots cleanly.
    """
    bm = bmesh.new()
    for sx in (-1, 1):
        px = sx * 5.95
        add_box(bm, (px, 0.0, 4.80), (2.20, 6.80, 9.60), mat_idx=LE_CONCRETE_BRUTAL, bevel=0.08, bevel_segs=2)
        add_box(bm, (px, -3.55, 2.86), (1.55, 1.20, 5.56), rot_euler=(radians(-10), 0, 0),
                mat_idx=LE_CONCRETE_DARK, bevel=0.06, bevel_segs=2)
        add_box(bm, (px,  3.55, 2.86), (1.55, 1.20, 5.56), rot_euler=(radians(10), 0, 0),
                mat_idx=LE_CONCRETE_DARK, bevel=0.06, bevel_segs=2)
        add_cyl(bm, (sx * 4.80, 1.20, 6.40), (sx * 4.80, -3.10, 3.85), 0.34, 0.34, segs=14, mat_idx=LE_TITANIUM_DARK)
        add_cyl(bm, (sx * 4.80, -1.80, 4.62), (sx * 4.80, -3.45, 3.65), 0.18, 0.18, segs=12, mat_idx=LE_STEEL_ARMOR)
        add_box(bm, (px - sx * 1.12, 0.0, 0.55), (0.10, 6.50, 0.42), mat_idx=LE_HAZARD_YELLOW, bevel=0.01)
        add_box(bm, (px, -3.42, 6.60), (2.26, 0.12, 0.36), mat_idx=LE_CRIMSON_BIO, bevel=0.01)
        # Warning strobes embedded 8 cm into pier top (no coplanar cap at Z = 9.60)
        add_cyl(bm, (px, -2.20, 9.52), (px, -2.20, 10.15), 0.18, 0.14, segs=12, mat_idx=LE_AMBER_WARN_EMIT)

    # Overhead gantry overhanging outer pier faces (+-7.14 vs +-7.05 -> zero coplanar side faces)
    add_box(bm, (0.0, 0.0, 8.85), (14.28, 4.60, 2.40), mat_idx=LE_TITANIUM_DARK, bevel=0.08, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 7.40), (12.20, 5.20, 0.65), mat_idx=LE_STEEL_ARMOR, bevel=0.04)
    add_box(bm, (0.0, 1.45, 7.65), (9.40, 2.20, 1.75), mat_idx=LE_CONCRETE_DARK, bevel=0.06, bevel_segs=2)
    add_box(bm, (0.0, 2.40, 8.85), (7.60, 0.24, 1.15), mat_idx=LE_CONCRETE_DARK, bevel=0.025)
    add_box(bm, (0.0, 2.54, 8.15), (6.40, 0.10, 0.14), mat_idx=LE_AMBER_WARN_EMIT, bevel=0.008)
    add_box(bm, (0.0, -0.40, 10.65), (6.80, 2.90, 1.35), mat_idx=LE_CONCRETE_BRUTAL, bevel=0.05, bevel_segs=2)

    return finalize_mesh(bm, "Viaduct_DrawbridgeTower",
                         wear_fn=lambda co: (0.42 if co.z < 1.8 else 0.14, 0.22 if co.z < 1.2 else 0.0, 0.0))


def build_lab_main_facade_hero():
    """Monumental Brutalist Laboratory Perimeter Facade & Exterior Airlock Portal (26.0 x 10.4 x 14.5 m).
    Faces +Y in Blender (-> Unity -Z looking back across the 26 m drawbridge toward the approaching squad).
    Clear central airlock doorway opening: X = -3.20 .. +3.20 (6.40 m wide), Z = 0.0 .. 4.40 m high.
    """
    bm = bmesh.new()
    for sx in (-1, 1):
        add_box(bm, (sx * 8.10, 0.0, 6.20), (9.80, 9.60, 12.40), mat_idx=LE_CONCRETE_BRUTAL, bevel=0.10, bevel_segs=2)
        for bx in (4.10, 7.60, 11.40):
            add_box(bm, (sx * bx, 4.95, 5.48), (1.35, 1.65, 10.72), rot_euler=(radians(7), 0, 0),
                    mat_idx=LE_CONCRETE_DARK, bevel=0.06, bevel_segs=2)
        add_box(bm, (sx * 7.80, 4.86, 8.95), (5.80, 0.28, 1.35), mat_idx=LE_TITANIUM_DARK, bevel=0.03)
        add_box(bm, (sx * 7.80, 4.97, 8.95), (5.30, 0.14, 0.96), mat_idx=LE_GLASS_SLIT, bevel=0.015)
        add_box(bm, (sx * 7.80, 4.95, 8.20), (5.60, 0.16, 0.12), mat_idx=LE_CYAN_BIO_EMIT)
        add_box(bm, (sx * 8.10, 4.88, 5.55), (9.40, 0.16, 0.56), mat_idx=LE_CRIMSON_BIO, bevel=0.015)

    add_box(bm, (0.0, 0.0, 9.10), (7.60, 9.84, 9.40), mat_idx=LE_CONCRETE_BRUTAL, bevel=0.10, bevel_segs=2)
    add_box(bm, (0.0, 5.35, 5.20), (10.60, 2.20, 1.25), mat_idx=LE_TITANIUM_DARK, bevel=0.06, bevel_segs=2)
    # Recessed blast-door frame surround (raised 4 cm off Z=0 bottom & non-coplanar header width/depth!)
    for sx in (-3.32, 3.32):
        add_box(bm, (sx, 4.55, 2.24), (0.48, 0.94, 4.40), mat_idx=LE_TITANIUM_DARK, bevel=0.03)
        add_box(bm, (sx - (0.24 if sx > 0 else -0.24), 4.65, 0.68), (0.08, 0.65, 1.20), mat_idx=LE_HAZARD_YELLOW)
    add_box(bm, (0.0, 4.55, 4.54), (7.28, 1.04, 0.42), mat_idx=LE_TITANIUM_DARK, bevel=0.03)
    add_box(bm, (0.0, 5.52, 4.58), (6.40, 0.34, 0.16), mat_idx=LE_WHITE_DECON_EMIT, bevel=0.01)
    for sx in (-4.45, 4.45):
        add_box(bm, (sx, 5.95, 5.20), (0.42, 0.32, 0.72), mat_idx=LE_AMBER_WARN_EMIT, bevel=0.015)

    for sy in (2.2, -0.6, -3.4):
        add_box(bm, (0.0, sy, 4.38), (4.60, 0.48, 0.14), mat_idx=LE_WHITE_DECON_EMIT, bevel=0.01)
        for sx in (-3.14, 3.14):
            add_box(bm, (sx, sy, 2.15), (0.22, 0.42, 3.60), mat_idx=LE_STEEL_ARMOR, bevel=0.015)

    add_box(bm, (0.0, -0.60, 13.45), (26.40, 10.20, 1.85), mat_idx=LE_CONCRETE_DARK, bevel=0.08, bevel_segs=2)
    add_box(bm, (0.0, -1.20, 14.25), (14.40, 5.80, 1.15), mat_idx=LE_TITANIUM_DARK, bevel=0.06, bevel_segs=2)

    return finalize_mesh(bm, "Lab_MainFacade_Hero",
                         wear_fn=lambda co: (0.35 if co.z < 2.0 else 0.10, 0.15 if co.z < 1.2 else 0.0, 0.0))


def build_lab_blast_door_leaf():
    """Heavy beveled armored vertical blast shutter for the Laboratory Airlock (6.52 x 0.56 x 4.52 m).
    Wired as extractionGate in MissionDirector.
    """
    bm = bmesh.new()
    # Core slab starts at Z = 0.04 so only the rubber lip touches Z = 0.00 (no coplanar bottom plane!)
    add_box(bm, (0.0, 0.0, 2.28), (6.52, 0.44, 4.48), mat_idx=LE_STEEL_ARMOR, bevel=0.04, bevel_segs=2)
    # Distinct rib depths (horizontal 0.14 vs vertical 0.09) prevent all crossing coplanar faces!
    for sy in (-0.23, 0.23):
        sgn = 1.0 if sy > 0 else -1.0
        for rz in (0.72, 2.26, 3.80):
            add_box(bm, (0.0, sy, rz), (6.12, 0.14, 0.34), mat_idx=LE_TITANIUM_DARK, bevel=0.018)
        for rx in (-2.92, -1.05, 1.05, 2.92):
            add_box(bm, (rx, sgn * 0.215, 2.26), (0.34, 0.09, 4.06), mat_idx=LE_TITANIUM_DARK, bevel=0.015)
        add_box(bm, (0.0, sgn * 0.27, 2.26), (1.76, 0.10, 0.52), mat_idx=LE_CRIMSON_BIO, bevel=0.012)
        add_box(bm, (0.0, sgn * 0.26, 0.30), (6.24, 0.10, 0.34), mat_idx=LE_HAZARD_YELLOW, bevel=0.012)
    add_box(bm, (0.0, 0.0, 0.05), (6.48, 0.52, 0.10), mat_idx=LE_CONCRETE_DARK, bevel=0.015)
    for sx in (-3.22, 3.22):
        for rz in (1.35, 3.15):
            add_cyl(bm, (sx - 0.22, 0.0, rz), (sx + 0.16, 0.0, rz), 0.12, 0.12, segs=12, mat_idx=LE_RUST_VENT)

    return finalize_mesh(bm, "Lab_BlastDoor_Leaf",
                         wear_fn=lambda co: (0.28 if co.z < 0.7 else 0.08, 0.10 if co.z < 0.4 else 0.0, 0.0))


def build_lab_vent_tower_hero():
    """Brutalist biosafety air-filtration exhaust tower (6.8 x 6.8 x 16.5 m) forming the iconic Laboratory skyline."""
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 1.40), (6.80, 6.80, 2.80), mat_idx=LE_CONCRETE_DARK, bevel=0.08, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 7.60), (5.40, 5.40, 10.40), mat_idx=LE_CONCRETE_BRUTAL, bevel=0.08, bevel_segs=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (sx * 2.68, sy * 2.68, 7.60), (0.86, 0.86, 12.20),
                    mat_idx=LE_CONCRETE_DARK, bevel=0.05, bevel_segs=2)
    # Offset X-axis vs Y-axis louver bank heights slightly (1.46 vs 1.38) so crossing tops/bottoms never z-fight
    for lz in (4.6, 7.4, 10.2):
        add_box(bm, (0.0, 0.0, lz), (5.68, 3.60, 1.46), mat_idx=LE_TITANIUM_DARK, bevel=0.03)
        add_box(bm, (0.0, 0.0, lz), (3.60, 5.68, 1.38), mat_idx=LE_TITANIUM_DARK, bevel=0.03)
    add_box(bm, (0.0, 0.0, 12.55), (5.86, 5.86, 0.62), mat_idx=LE_CRIMSON_BIO, bevel=0.025)
    add_box(bm, (0.0, 0.0, 13.35), (6.10, 6.10, 1.05), mat_idx=LE_TITANIUM_DARK, bevel=0.06, bevel_segs=2)
    add_cyl(bm, (0.0, 0.0, 13.80), (0.0, 0.0, 16.00), 2.35, 1.95, segs=18, mat_idx=LE_RUST_VENT)
    add_cyl(bm, (0.0, 0.0, 15.85), (0.0, 0.0, 16.25), 2.10, 2.02, segs=18, mat_idx=LE_TITANIUM_DARK)
    for px in (-1.05, 1.05):
        add_cyl(bm, (px, 2.95, 2.20), (px, 2.95, 13.30), 0.24, 0.24, segs=10, mat_idx=LE_STEEL_ARMOR)
    add_cyl(bm, (2.30, 2.30, 13.80), (2.30, 2.30, 16.60), 0.10, 0.06, segs=10, mat_idx=LE_STEEL_ARMOR)
    add_cyl(bm, (2.30, 2.30, 16.52), (2.30, 2.30, 16.90), 0.14, 0.10, segs=12, mat_idx=LE_AMBER_WARN_EMIT)

    return finalize_mesh(bm, "Lab_VentTower_Hero",
                         wear_fn=lambda co: (0.40 if co.z < 2.5 else 0.12, 0.18 if co.z < 1.8 else 0.0, 0.0))


# =====================================================================
# PROCEDURAL MATERIALS & CYCLES BAKING (HIGH-DETAIL PBR 2048px)
# =====================================================================

def make_proc_mat(name, rgb, metallic, roughness, scale=6.0, grunge=0.24, bump=0.22,
                  emit=None, emit_s=0.0, tile_brick=False, brick_scale=2.2, brick_panel=False, brushed=False,
                  concrete_streaks=False, wood=False, tread=False):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    vec_out = tc.outputs["Object"]
    if brushed or wood or concrete_streaks:
        mp = nt.nodes.new("ShaderNodeMapping")
        if brushed:
            mp.inputs["Scale"].default_value = (1.6, 13.0, 1.6)
        elif wood:
            mp.inputs["Scale"].default_value = (1.2, 10.0, 10.0)
        elif concrete_streaks:
            mp.inputs["Scale"].default_value = (2.2, 2.2, 0.38)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        vec_out = mp.outputs["Vector"]

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = 10.0
    n1.inputs["Roughness"].default_value = 0.68
    nt.links.new(vec_out, n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = scale * 6.0
    n2.inputs["Detail"].default_value = 8.0
    n2.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*[max(0.01, c * (1 - grunge)) for c in rgb], 1.0)
    mix.inputs["B"].default_value = (*[min(0.95, c * (1 + grunge * 0.56)) for c in rgb], 1.0)
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])

    color_src = mix.outputs["Result"]
    height_src = n2.outputs["Fac"]

    if tile_brick:
        # Triplanar vertical projection U = X + Y, V = Z so X- and Y-facing masonry/precast seams never stretch.
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        add_xy = nt.nodes.new("ShaderNodeMath")
        add_xy.operation = "ADD"
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = 0.0 if brick_panel else 0.5
        bk.inputs["Scale"].default_value = brick_scale
        bk.inputs["Mortar Size"].default_value = 0.012 if brick_panel else 0.020
        bk.inputs["Mortar Smooth"].default_value = 0.16
        bk.inputs["Brick Width"].default_value = 1.60 if brick_panel else 0.78
        bk.inputs["Row Height"].default_value = 0.85 if brick_panel else 0.34
        bk.inputs["Color1"].default_value = (*rgb, 1.0)
        bk.inputs["Color2"].default_value = (*[max(0.02, c * (0.94 if brick_panel else 0.86)) for c in rgb], 1.0)
        bk.inputs["Mortar"].default_value = (0.24, 0.26, 0.28, 1.0) if brick_panel else (0.14, 0.15, 0.15, 1.0)
        nt.links.new(comb.outputs["Vector"], bk.inputs["Vector"])

        mix_tile = nt.nodes.new("ShaderNodeMix")
        mix_tile.data_type = "RGBA"
        mix_tile.blend_type = "MULTIPLY"
        mix_tile.inputs["Factor"].default_value = 0.34 if brick_panel else 0.62
        nt.links.new(bk.outputs["Color"], mix_tile.inputs["A"])
        nt.links.new(mix.outputs["Result"], mix_tile.inputs["B"])
        color_src = mix_tile.outputs["Result"]
        height_src = bk.outputs["Fac"]
    elif tread:
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "DIAGONAL"
        wv.inputs["Scale"].default_value = 18.0
        wv.inputs["Distortion"].default_value = 0.18
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        height_src = wv.outputs["Fac"]
    elif concrete_streaks:
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 22.0
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        mix_h = nt.nodes.new("ShaderNodeMath")
        mix_h.operation = "MULTIPLY_ADD"
        mix_h.inputs[1].default_value = 0.52
        nt.links.new(vor.outputs["Distance"], mix_h.inputs[0])
        nt.links.new(n2.outputs["Fac"], mix_h.inputs[2])
        height_src = mix_h.outputs["Value"]

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 14
    ao.inputs["Distance"].default_value = 0.62
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.42
    nt.links.new(color_src, mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.08, roughness - 0.15)
    mr.inputs["To Max"].default_value = min(0.95, roughness + 0.15)
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metallic

    if bump > 0:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.015
        nt.links.new(height_src, b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

    if emit and emit_s > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s

    mat.diffuse_color = (*rgb, 1.0)
    return mat


def create_viaduct_struct_materials():
    return [
        make_proc_mat("VS_ConcreteWeathered", (0.50, 0.49, 0.45), 0.0, 0.78, 4.2, 0.26, 0.42, tile_brick=True, brick_scale=0.55, brick_panel=True),
        make_proc_mat("VS_ConcreteDark", (0.30, 0.31, 0.32), 0.0, 0.82, 4.8, 0.28, 0.44, tile_brick=True, brick_scale=0.65, brick_panel=True),
        make_proc_mat("VS_RockBasalt", (0.20, 0.21, 0.22), 0.0, 0.90, 5.5, 0.34, 0.62, concrete_streaks=True),
        make_proc_mat("VS_TrussSlateBlue", (0.18, 0.25, 0.32), 0.78, 0.42, 5.5, 0.26, 0.30, brushed=True),
        make_proc_mat("VS_SteelDark", (0.13, 0.15, 0.18), 0.86, 0.38, 5.5, 0.24, 0.24, brushed=True),
        make_proc_mat("VS_SteelGalv", (0.54, 0.56, 0.58), 0.88, 0.28, 6.0, 0.22, 0.20, brushed=True),
        make_proc_mat("VS_RustHeavy", (0.36, 0.18, 0.10), 0.62, 0.66, 7.0, 0.34, 0.42),
        make_proc_mat("VS_AsphaltDamp", (0.20, 0.22, 0.24), 0.04, 0.52, 7.5, 0.30, 0.42, tread=True),
        make_proc_mat("VS_Ballast", (0.22, 0.21, 0.20), 0.0, 0.92, 14.0, 0.38, 0.58, concrete_streaks=True),
        make_proc_mat("VS_WoodSleeper", (0.22, 0.16, 0.11), 0.0, 0.84, 7.5, 0.28, 0.40, wood=True),
        make_proc_mat("VS_HazardYellow", (0.82, 0.58, 0.09), 0.06, 0.40, 5.0, 0.22, 0.20),
        make_proc_mat("VS_AmberEmit", (0.98, 0.64, 0.14), 0.0, 0.16, 3.0, 0.04, 0.03, emit=(1.0, 0.64, 0.14), emit_s=5.4),
        make_proc_mat("VS_PineFoliage", (0.11, 0.20, 0.12), 0.0, 0.88, 9.0, 0.34, 0.44),
    ]


def create_viaduct_props_materials():
    return [
        make_proc_mat("VP_BrickOxide", (0.46, 0.22, 0.15), 0.0, 0.82, 4.5, 0.28, 0.54, tile_brick=True, brick_scale=3.2),
        make_proc_mat("VP_ConcreteMid", (0.48, 0.47, 0.44), 0.0, 0.78, 4.8, 0.26, 0.44, tile_brick=True, brick_scale=0.60, brick_panel=True),
        make_proc_mat("VP_SteelSlate", (0.19, 0.26, 0.32), 0.78, 0.42, 5.5, 0.24, 0.28, brushed=True),
        make_proc_mat("VP_SteelDark", (0.13, 0.15, 0.17), 0.86, 0.38, 5.5, 0.24, 0.24, brushed=True),
        make_proc_mat("VP_SteelGalv", (0.56, 0.58, 0.60), 0.88, 0.28, 6.0, 0.22, 0.20, brushed=True),
        make_proc_mat("VP_SteelTread", (0.24, 0.27, 0.30), 0.74, 0.44, 8.0, 0.24, 0.46, tread=True),
        make_proc_mat("VP_FreightTeal", (0.16, 0.32, 0.30), 0.38, 0.50, 5.2, 0.30, 0.34, brushed=True),
        make_proc_mat("VP_RustHeavy", (0.38, 0.19, 0.10), 0.60, 0.66, 7.0, 0.34, 0.42),
        make_proc_mat("VP_HazardYellow", (0.82, 0.58, 0.09), 0.06, 0.40, 5.0, 0.22, 0.20),
        make_proc_mat("VP_Crimson", (0.58, 0.10, 0.10), 0.10, 0.36, 5.0, 0.18, 0.16),
        make_proc_mat("VP_GlassDark", (0.05, 0.09, 0.13), 0.18, 0.09, 3.0, 0.06, 0.03),
        make_proc_mat("VP_AmberEmit", (0.98, 0.64, 0.14), 0.0, 0.16, 3.0, 0.04, 0.03, emit=(1.0, 0.65, 0.14), emit_s=5.4),
        make_proc_mat("VP_CyanEmit", (0.28, 0.86, 0.94), 0.0, 0.16, 3.0, 0.04, 0.03, emit=(0.28, 0.88, 0.96), emit_s=4.8),
        make_proc_mat("VP_WhiteEmit", (0.96, 0.95, 0.88), 0.0, 0.14, 3.0, 0.03, 0.02, emit=(1.0, 0.96, 0.86), emit_s=6.0),
    ]


def build_rocky_cliff_hero():
    """Sculpted craggy stratified canyon rock cliff formation (~32 x 20 x 24 m, organic non-cubic silhouette!).
    Uses displaced radial stepped basalt shelves so hillsides & riverbanks look natural instead of flat cubes.
    """
    bm = bmesh.new()
    rings = 10
    segs = 20
    ring_verts = []
    for r in range(rings + 1):
        t = r / rings  # 0=base (Z=0), 1=ridge crest (Z=24)
        # Taper outward slightly at base, stepped rocky shelves mid-cliff, rugged narrow ridge at top
        rx = (16.5 * (1.0 - 0.58 * (t ** 1.35))) + 1.3 * sin(t * 14.0)
        ry = (10.5 * (1.0 - 0.62 * (t ** 1.25))) + 0.9 * cos(t * 11.0)
        z = t * 24.0
        row = []
        for s in range(segs):
            a = 2.0 * pi * (s / segs)
            # Multi-frequency organic crag displacement (deterministic, zero self-intersection)
            crag = (
                1.0
                + 0.18 * sin(a * 3.0 + t * 4.5)
                + 0.11 * cos(a * 5.0 - t * 7.0)
                + 0.06 * sin(a * 7.0 + t * 11.0)
            )
            vx = cos(a) * rx * crag
            vy = sin(a) * ry * crag
            vz = z if r == 0 else z + (0.85 * sin(a * 3.0 + t * 5.0) * (1.0 - 0.5 * t))
            vz = max(0.0, vz)
            row.append(bm.verts.new(Vector((vx, vy, vz))))
        ring_verts.append(row)

    for r in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((ring_verts[r][s], ring_verts[r][sn], ring_verts[r + 1][sn], ring_verts[r + 1][s]))
            f.material_index = VS_ROCK_BASALT
            f.smooth = False

    # Cap base & jagged summit cleanly (strictly manifold closed rock solid)
    top_center = bm.verts.new(Vector((0.0, 0.0, 24.8)))
    bot_center = bm.verts.new(Vector((0.0, 0.0, 0.0)))
    for s in range(segs):
        sn = (s + 1) % segs
        ft = bm.faces.new((ring_verts[rings][s], ring_verts[rings][sn], top_center))
        ft.material_index = VS_ROCK_BASALT
        ft.smooth = False
        fb = bm.faces.new((ring_verts[0][sn], ring_verts[0][s], bot_center))
        fb.material_index = VS_ROCK_BASALT
        fb.smooth = False

    return finalize_mesh(bm, "Env_RockyCliff_Hero",
                         wear_fn=lambda co: (0.18, 0.42 if co.z > 12.0 else 0.12, 0.0))


def build_pine_tree_cluster():
    """Mid-poly mountain alpine pine cluster (3 varied conifers grounded into a rocky moss mound, 0 floating parts)."""
    bm = bmesh.new()
    # Grounded rocky moss mound anchoring all 3 trunks firmly (Z = 0.00..0.95)
    mound = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in mound["verts"]:
        v.co.x *= 3.8
        v.co.y *= 3.2
        v.co.z = max(0.0, (v.co.z + 0.55) * 0.72)
    for f in {f for v in mound["verts"] for f in v.link_faces}:
        f.material_index = VS_ROCK_BASALT
        f.smooth = False

    trees = [
        (0.0, 0.0, 11.2, 2.35, 5),
        (-2.2, 1.3, 8.6, 1.85, 4),
        (2.1, -1.1, 7.2, 1.60, 4),
    ]
    for tx, ty, th, base_r, tiers in trees:
        # Tapered timber bark trunk embedded cleanly inside the mound
        add_cyl(bm, (tx, ty, 0.18), (tx, ty, th * 0.86), 0.30 * (th / 10.0), 0.07, segs=8, mat_idx=VS_WOOD_SLEEPER)
        # Tiered dark alpine pine foliage skirts (non-overlapping, crisp stylized silhouettes)
        for k in range(tiers):
            frac = k / max(1, tiers - 1)
            z0 = th * (0.24 + frac * 0.54)
            tier_h = th * (0.34 - frac * 0.08)
            r0 = base_r * (1.0 - frac * 0.58)
            r1 = 0.06 if k == tiers - 1 else r0 * 0.18
            ret = bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=True, segments=9,
                radius1=r0, radius2=r1, depth=tier_h,
            )
            verts = ret["verts"]
            for v in verts:
                # Organic irregular branch tips on bottom ring
                ang = atan2(v.co.y, v.co.x)
                if v.co.z < 0.0:
                    wobble = 1.0 + 0.14 * sin(ang * 3.0 + k * 1.7 + tx)
                    v.co.x *= wobble
                    v.co.y *= wobble
                v.co.x += tx
                v.co.y += ty
                v.co.z += z0 + tier_h * 0.5
            for f in {f for v in verts for f in v.link_faces}:
                f.material_index = VS_PINE_FOLIAGE
                f.smooth = False

    return finalize_mesh(bm, "Env_PineTree_Cluster",
                         wear_fn=lambda co: (0.05, 0.85 if co.z > 2.2 else 0.35, 0.0))


def build_dam_wall_hero():
    """Monumental concrete hydroelectric floodgate dam & spillway wall (76 x 16 x 28 m) spanning the distant river."""
    bm = bmesh.new()
    # Massive battered trapezoidal main dam wall (wider at base Y = +-8, narrower at crest Y = +-3.6)
    add_loft(bm, [
        [(-38.0, -7.8, 0.0), (38.0, -7.8, 0.0), (38.0, 7.8, 0.0), (-38.0, 7.8, 0.0)],
        [(-38.0, -5.2, 14.0), (38.0, -5.2, 14.0), (38.0, 5.4, 14.0), (-38.0, 5.4, 14.0)],
        [(-38.0, -3.4, 26.0), (38.0, -3.4, 26.0), (38.0, 3.6, 26.0), (-38.0, 3.6, 26.0)],
    ], mat_idx=VS_CONCRETE_WEATHERED)

    # 6 heavy concrete spillway buttress piers (offset base Z=0.08 -> 0 coplanar bottom with dam wall!)
    for px in (-28.0, -16.8, -5.6, 5.6, 16.8, 28.0):
        add_loft(bm, [
            [(px - 1.6, -9.2, 0.08), (px + 1.6, -9.2, 0.08), (px + 1.6, 9.2, 0.08), (px - 1.6, 9.2, 0.08)],
            [(px - 1.3, -5.8, 16.0), (px + 1.3, -5.8, 16.0), (px + 1.3, 5.8, 16.0), (px - 1.3, 5.8, 16.0)],
            [(px - 1.2, -4.2, 27.6), (px + 1.2, -4.2, 27.6), (px + 1.2, 4.2, 27.6), (px - 1.2, 4.2, 27.6)],
        ], mat_idx=VS_CONCRETE_DARK)

    # 5 dark armored spillway sluice gates between the buttress piers
    for gx in (-22.4, -11.2, 0.0, 11.2, 22.4):
        add_box(bm, (gx, 4.8, 19.2), (7.8, 1.4, 6.2), mat_idx=VS_STEEL_DARK, bevel=0.04)
        add_box(bm, (gx, -4.8, 19.2), (7.8, 1.4, 6.2), mat_idx=VS_STEEL_DARK, bevel=0.04)
        # Spillway concrete apron chute at water base (offset Z=0.14)
        add_box(bm, (gx, 8.2, 2.34), (7.6, 4.4, 4.4), mat_idx=VS_CONCRETE_DARK, bevel=0.05)

    # Top roadway overhang deck, concrete parapet curbs & spillway gantry crane housing
    add_box(bm, (0.0, 0.0, 26.42), (77.6, 8.8, 1.2), mat_idx=VS_CONCRETE_DARK, bevel=0.05)
    for sy in (-4.0, 4.0):
        add_box(bm, (0.0, sy, 27.58), (77.0, 0.55, 1.4), mat_idx=VS_CONCRETE_WEATHERED, bevel=0.03)
    # Powerhouse control block on dam crest (inset cleanly into deck)
    add_box(bm, (-20.0, 0.0, 29.6), (12.0, 6.4, 5.6), mat_idx=VS_STEEL_DARK, bevel=0.05)
    add_box(bm, (-20.0, 3.25, 30.8), (8.4, 0.18, 0.9), mat_idx=VS_AMBER_EMIT)
    # Gantry crane frame on dam crest
    for cx in (12.0, 20.0):
        add_box(bm, (cx, 0.0, 31.0), (1.1, 5.8, 8.4), mat_idx=VS_TRUSS_SLATE_BLUE, bevel=0.03)
    add_box(bm, (16.0, 0.0, 35.6), (11.2, 6.4, 1.5), mat_idx=VS_HAZARD_YELLOW, bevel=0.04)

    return finalize_mesh(bm, "Env_DamWall_Hero",
                         wear_fn=lambda co: (0.40 if co.z < 5.0 else 0.14, 0.22 if co.z < 4.0 else 0.0, 0.0))


def create_lab_exterior_materials():
    return [
        make_proc_mat("LE_ConcreteBrutal", (0.58, 0.60, 0.61), 0.0, 0.76, 4.0, 0.22, 0.32, tile_brick=True, brick_scale=0.45, brick_panel=True),
        make_proc_mat("LE_ConcreteDark", (0.29, 0.31, 0.33), 0.0, 0.82, 4.8, 0.28, 0.40, concrete_streaks=True),
        make_proc_mat("LE_TitaniumDark", (0.14, 0.16, 0.19), 0.86, 0.36, 5.5, 0.22, 0.20, brushed=True),
        make_proc_mat("LE_SteelArmor", (0.48, 0.51, 0.54), 0.88, 0.30, 6.0, 0.20, 0.18, brushed=True),
        make_proc_mat("LE_CrimsonBio", (0.58, 0.09, 0.10), 0.12, 0.34, 4.5, 0.16, 0.14),
        make_proc_mat("LE_HazardYellow", (0.82, 0.58, 0.09), 0.08, 0.40, 5.0, 0.20, 0.16),
        make_proc_mat("LE_GlassSlit", (0.07, 0.14, 0.18), 0.20, 0.08, 3.0, 0.06, 0.03),
        make_proc_mat("LE_RustVent", (0.30, 0.23, 0.19), 0.72, 0.54, 6.5, 0.30, 0.32, brushed=True),
        make_proc_mat("LE_WhiteDeconEmit", (0.92, 0.98, 1.00), 0.0, 0.12, 3.0, 0.03, 0.02, emit=(0.94, 0.98, 1.0), emit_s=6.2),
        make_proc_mat("LE_AmberWarnEmit", (0.98, 0.62, 0.12), 0.0, 0.16, 3.0, 0.04, 0.03, emit=(1.0, 0.62, 0.12), emit_s=5.6),
        make_proc_mat("LE_CyanBioEmit", (0.30, 0.88, 0.96), 0.0, 0.14, 3.0, 0.04, 0.03, emit=(0.30, 0.90, 0.98), emit_s=5.0),
    ]


def configure_cycles_safe(scene, samples=8):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1


def setup_uvs_and_sharps(objs):
    for obj in objs:
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.edges.ensure_lookup_table()
        sharp_idx = []
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > radians(36.0):
                e.seam = True
                sharp_idx.append(e.index)
        bm.to_mesh(me)
        bm.free()
        sh = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
        arr = np.zeros(len(me.edges), dtype=bool)
        if sharp_idx:
            arr[sharp_idx] = True
        sh.data.foreach_set("value", arr)
        wn = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
        wn.mode = "FACE_AREA"
        wn.keep_sharp = True

    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=radians(45.0), island_margin=0.008, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=0.008, rotate=True, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake_atlas_group(objs, prefix, mat_name, res=2048):
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    configure_cycles_safe(scene, samples=8)

    scene.render.bake.use_clear = True
    scene.render.bake.margin = 14
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True

    def mk(name, cs):
        im = bpy.data.images.new(name, width=res, height=res, alpha=False, float_buffer=False)
        im.colorspace_settings.name = cs
        return im

    img_bc = mk(prefix + "_BaseColor", "sRGB")
    img_r = mk(prefix + "_Rough_tmp", "Non-Color")
    img_m = mk(prefix + "_Metal_tmp", "Non-Color")
    img_n = mk(prefix + "_Normal", "Non-Color")
    img_ao = mk(prefix + "_AO", "Non-Color")
    img_em = mk(prefix + "_Emission", "sRGB")

    mats = list({m for o in objs for m in o.data.materials if m is not None})
    nodes = {}
    for m in mats:
        nt = m.node_tree
        nd = nt.nodes.new("ShaderNodeTexImage")
        nd.name = "__BAKE_TARGET__"
        nt.nodes.active = nd
        nodes[m] = nd

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def run_bake(btype, im, samples=6):
        scene.cycles.samples = samples
        for m, nd in nodes.items():
            nd.image = im
            m.node_tree.nodes.active = nd
        bpy.ops.object.bake(type=btype)

    def bake_bsdf_input_via_emit(input_name, im, samples=4, scalar=False):
        saved = {}
        for m in mats:
            nt = m.node_tree
            bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            em = nt.nodes.new("ShaderNodeEmission")
            inp = bsdf.inputs[input_name]
            if inp.is_linked:
                nt.links.new(inp.links[0].from_socket, em.inputs["Color"])
            elif scalar:
                v = inp.default_value
                em.inputs["Color"].default_value = (v, v, v, 1.0)
            else:
                em.inputs["Color"].default_value = tuple(inp.default_value)
            old = out.inputs["Surface"].links[0].from_socket
            saved[m] = (out, old, em)
            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        run_bake("EMIT", im, samples=samples)
        for m, (out, old, em) in saved.items():
            m.node_tree.links.new(old, out.inputs["Surface"])
            m.node_tree.nodes.remove(em)

    bake_bsdf_input_via_emit("Base Color", img_bc, samples=6, scalar=False)
    bake_bsdf_input_via_emit("Roughness", img_r, samples=4, scalar=True)
    bake_bsdf_input_via_emit("Metallic", img_m, samples=4, scalar=True)
    run_bake("NORMAL", img_n, 6)
    run_bake("EMIT", img_em, 4)
    run_bake("AO", img_ao, 14)

    for m, nd in nodes.items():
        m.node_tree.nodes.remove(nd)

    r_px = np.empty(res * res * 4, dtype=np.float32)
    m_px = np.empty(res * res * 4, dtype=np.float32)
    ao_px = np.empty(res * res * 4, dtype=np.float32)
    img_r.pixels.foreach_get(r_px)
    img_m.pixels.foreach_get(m_px)
    img_ao.pixels.foreach_get(ao_px)

    ms = np.zeros((res * res, 4), dtype=np.float32)
    ms[:, 0] = np.clip(m_px.reshape(-1, 4)[:, 0], 0.0, 1.0)
    ms[:, 1] = np.clip(ao_px.reshape(-1, 4)[:, 0], 0.0, 1.0)
    ms[:, 3] = np.clip(1.0 - r_px.reshape(-1, 4)[:, 0], 0.0, 1.0)

    img_ms = bpy.data.images.new(prefix + "_MetallicSmoothness", width=res, height=res, alpha=True)
    img_ms.colorspace_settings.name = "Non-Color"
    img_ms.pixels.foreach_set(ms.ravel())

    paths = {}
    for im, suffix in (
        (img_bc, "_BaseColor.png"),
        (img_n, "_Normal.png"),
        (img_ms, "_MetallicSmoothness.png"),
        (img_ao, "_AO.png"),
        (img_em, "_Emission.png"),
    ):
        fn = prefix + suffix
        fp = TEX_DIR / fn
        im.filepath_raw = str(fp)
        im.file_format = "PNG"
        im.save()
        paths[fn] = str(fp)

    bpy.data.images.remove(img_r)
    bpy.data.images.remove(img_m)

    mat = bpy.data.materials.new(mat_name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    t_bc = nt.nodes.new("ShaderNodeTexImage")
    t_bc.image = img_bc
    nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])

    t_ms = nt.nodes.new("ShaderNodeTexImage")
    t_ms.image = img_ms
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(t_ms.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Red"], bsdf.inputs["Metallic"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(t_ms.outputs["Alpha"], inv.inputs[1])
    nt.links.new(inv.outputs["Value"], bsdf.inputs["Roughness"])

    t_n = nt.nodes.new("ShaderNodeTexImage")
    t_n.image = img_n
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t_n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    t_em = nt.nodes.new("ShaderNodeTexImage")
    t_em.image = img_em
    nt.links.new(t_em.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.0

    for obj in objs:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        for p in obj.data.polygons:
            p.material_index = 0

    return paths


def render_beauty_shot(out_path, cam_pos, target_pos, lens=28):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 14
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("ViaductDawnWorld")
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.36, 0.42, 0.48, 1.0)
        bg.inputs["Strength"].default_value = 1.1
    scene.world = world

    key_data = bpy.data.lights.new("DawnSun", type="SUN")
    key_data.energy = 3.8
    key_data.color = (1.0, 0.88, 0.72)
    key = bpy.data.objects.new("DawnSun", key_data)
    key.rotation_euler = Euler((radians(64), 0, radians(42)), "XYZ")
    scene.collection.objects.link(key)

    cam_data = bpy.data.cameras.new("ViaductCam")
    cam_data.lens = lens
    cam = bpy.data.objects.new("ViaductCam", cam_data)
    cam.location = Vector(cam_pos)
    cam.rotation_euler = (Vector(target_pos) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

    for tmp in (key, cam):
        bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.worlds.remove(world)


def run():
    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "ViaductLab_Kit"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = "AgX"

    struct_mats = create_viaduct_struct_materials()
    prop_mats = create_viaduct_props_materials()
    lab_mats = create_lab_exterior_materials()

    struct_specs = [
        ("Viaduct_TunnelPortal", build_tunnel_portal, (-28.0, 26.0, 0.0)),
        ("Viaduct_DeckBroken", build_deck_broken, (-10.0, 26.0, 0.0)),
        ("Viaduct_SteelTrussSpan", build_steel_truss_span, (4.0, 26.0, 0.0)),
        ("Viaduct_ParapetWall", build_parapet_wall, (13.0, 26.0, 0.0)),
        ("Viaduct_PierColumn", build_pier_column, (22.0, 26.0, 0.0)),
        ("Viaduct_CatwalkDeck", build_catwalk_deck, (32.0, 26.0, 0.0)),
        ("Env_RockyCliff_Hero", build_rocky_cliff_hero, (-48.0, 52.0, 0.0)),
        ("Env_PineTree_Cluster", build_pine_tree_cluster, (-14.0, 52.0, 0.0)),
        ("Env_DamWall_Hero", build_dam_wall_hero, (36.0, 62.0, 0.0)),
    ]

    prop_specs = [
        ("Viaduct_CatwalkStair_Hero", build_catwalk_stair_hero, (-24.0, 0.0, 0.0)),
        ("Viaduct_SignalTower", build_signal_tower, (-10.0, 0.0, 0.0)),
        ("Viaduct_FreightCar", build_freight_car, (3.0, 0.0, 0.0)),
        ("Viaduct_ControlConsole", build_control_console, (9.0, 0.0, 0.0)),
        ("Viaduct_LightMast", build_light_mast, (13.0, 0.0, 0.0)),
        ("Viaduct_Drawbridge_Hero", build_drawbridge_hero, (24.0, 12.0, 0.0)),
    ]

    lab_specs = [
        ("Viaduct_DrawbridgeTower", build_drawbridge_tower, (-22.0, -32.0, 0.0)),
        ("Lab_MainFacade_Hero", build_lab_main_facade_hero, (4.0, -32.0, 0.0)),
        ("Lab_BlastDoor_Leaf", build_lab_blast_door_leaf, (24.0, -32.0, 0.0)),
        ("Lab_VentTower_Hero", build_lab_vent_tower_hero, (35.0, -32.0, 0.0)),
    ]

    def spawn_group(specs, mats):
        out = []
        for name, fn, loc in specs:
            me = fn()
            for m in mats:
                me.materials.append(m)
            obj = bpy.data.objects.new(name, me)
            scene.collection.objects.link(obj)
            obj.location = Vector(loc)
            out.append(obj)
        return out

    struct_objs = spawn_group(struct_specs, struct_mats)
    prop_objs = spawn_group(prop_specs, prop_mats)
    lab_objs = spawn_group(lab_specs, lab_mats)

    qa_only = "--qa-only" in sys.argv
    bpy.context.view_layer.update()
    setup_uvs_and_sharps(struct_objs)
    setup_uvs_and_sharps(prop_objs)
    setup_uvs_and_sharps(lab_objs)

    import qa_check
    import export_asset

    all_objs = struct_objs + prop_objs + lab_objs
    qa_summary = {}
    failed = []
    for obj in all_objs:
        qa = qa_check.run(objects=[obj.name], profile="game", eps=0.001, tol=0.005)
        qa_summary[obj.name] = {
            "pass": qa["pass"],
            "tris": qa["objects"][obj.name]["tris"],
            "dims": [round(d, 2) for d in obj.dimensions],
            "errors": qa["errors"],
            "warnings": qa["warnings"],
        }
        if not qa["pass"]:
            failed.append((obj.name, qa["errors"]))

    print("QA_SUMMARY:", json.dumps(qa_summary, indent=2))
    if failed:
        print("QA_FAILED:", json.dumps(failed, indent=2))
        sys.exit(2)
    if qa_only:
        print("QA_ONLY_PASSED_16_OF_16")
        return

    tex_struct = bake_atlas_group(struct_objs, "T_ViaductStructure", "M_ViaductStructure_Atlas", res=2048)
    tex_prop = bake_atlas_group(prop_objs, "T_ViaductPropsHero", "M_ViaductPropsHero_Atlas", res=2048)
    tex_lab = bake_atlas_group(lab_objs, "T_LabExterior", "M_LabExterior_Atlas", res=2048)

    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)

    beauty_struct = EVIDENCE_DIR / "ViaductKit_Structure_beauty.png"
    beauty_props = EVIDENCE_DIR / "ViaductKit_PropsHero_beauty.png"
    beauty_lab = EVIDENCE_DIR / "ViaductKit_LabExterior_beauty.png"
    render_beauty_shot(beauty_struct, (6.0, -24.0, 22.0), (2.0, 26.0, 4.0), lens=22)
    render_beauty_shot(beauty_props, (-2.0, -24.0, 12.5), (4.0, 0.0, 2.5), lens=22)
    render_beauty_shot(beauty_lab, (6.0, 12.0, 16.0), (6.0, -32.0, 6.0), lens=22)

    exp = export_asset.run(
        preset="unity",
        objects=[o.name for o in all_objs],
        batch=True,
        out=str(EXPORT_DIR / "Viaduct.fbx"),
        no_anim=True,
    )
    print("EXPORT_REPORT:", json.dumps(exp, indent=2))
    print("BEAUTIES:", str(beauty_struct), str(beauty_props), str(beauty_lab))
    print("TEXTURES_STRUCT:", json.dumps(tex_struct))
    print("TEXTURES_PROP:", json.dumps(tex_prop))
    print("TEXTURES_LAB:", json.dumps(tex_lab))


if __name__ == "__main__":
    run()
