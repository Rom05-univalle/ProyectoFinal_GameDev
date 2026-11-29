"""Build, bake 3x PBR 2048px atlases, QA-check (0 errors), and export SubwayMetro_Kit for Unity URP.

Produces:
  - ArtSource/Environment/SubwayMetro_Kit.blend
  - Game/Assets/_Project/Art/Environment/Subway/*.fbx (18 modular subway & hero train assets)
  - Game/Assets/_Project/Art/Environment/Subway/Textures/T_SubwayArchitecture_*.png (2048x2048)
  - Game/Assets/_Project/Art/Environment/Subway/Textures/T_SubwayProps_*.png (2048x2048)
  - Game/Assets/_Project/Art/Environment/Subway/Textures/T_MetroTrainHero_*.png (2048x2048)
  - Cycles beauty renders in Docs/Tests/Evidence/MISSION03/
"""
from math import cos, pi, radians, sin
from pathlib import Path
import json
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_OUT = ROOT / "ArtSource/Environment/SubwayMetro_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Subway"
TEX_DIR = EXPORT_DIR / "Textures"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/MISSION03"

for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))


def fix_all_island_normals(bm):
    """Guarantee every closed connected mesh island has positive signed volume."""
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


def add_cyl(bm, p0, p1, r0, r1=None, segs=14, mat_idx=0, cap=True):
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


def add_tube_curve(bm, points, radius, segs=10, mat_idx=0, cap_start=True, cap_end=True):
    """Loft a smooth cylindrical tube along a 3D polyline (for curved handrails, conduits, armrests, hoses)."""
    pts = [Vector(p) for p in points]
    if len(pts) < 2:
        return []
    sections = []
    prev_n = None
    for i, p in enumerate(pts):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t1 = (pts[i] - pts[i - 1]).normalized()
            t2 = (pts[i + 1] - pts[i]).normalized()
            t = (t1 + t2)
            t = t.normalized() if t.length > 1e-4 else t2
        if prev_n is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.85 else Vector((1, 0, 0))
            n = t.cross(ref).normalized()
        else:
            n = (prev_n - t * prev_n.dot(t))
            n = n.normalized() if n.length > 1e-4 else t.cross(Vector((0, 1, 0))).normalized()
        b = t.cross(n).normalized()
        prev_n = n
        ring = []
        for k in range(segs):
            a = 2.0 * pi * k / segs
            ring.append(p + (n * cos(a) + b * sin(a)) * radius)
        sections.append(ring)
    return add_loft(bm, sections, mat_idx=mat_idx, cap_start=cap_start, cap_end=cap_end, smooth=True)


def add_extruded_profile_x(bm, x0, x1, profile_yz, mat_idx=0, smooth=True):
    """Extrude a 2D (y, z) closed profile along X from x0 to x1 with clean quad side faces and caps."""
    r0 = [(x0, y, z) for (y, z) in profile_yz]
    r1 = [(x1, y, z) for (y, z) in profile_yz]
    return add_loft(bm, [r0, r1], mat_idx=mat_idx, cap_start=True, cap_end=True, smooth=smooth)


def add_stadium_z(bm, center_xy, z0, z1, width_x, length_y, arc_segs=8, mat_idx=0, bevel_top=0.0):
    """Vertical rounded-bullnose (stadium) prism along Z: semicircular ends along Y, flat sides along X."""
    cx, cy = center_xy
    r = min(width_x * 0.5, length_y * 0.48)
    straight_half = max(0.01, length_y * 0.5 - r)
    ring_2d = []
    # Front (-Y) semicircle from -X to +X
    for i in range(arc_segs + 1):
        a = pi + pi * (i / arc_segs)
        ring_2d.append((cos(a) * r, -straight_half + sin(a) * r))
    # Rear (+Y) semicircle from +X to -X
    for i in range(arc_segs + 1):
        a = pi * (i / arc_segs)
        ring_2d.append((cos(a) * r, straight_half + sin(a) * r))
    secs = []
    if bevel_top > 0.0:
        inset = max(0.70, 1.0 - bevel_top / max(r, 0.05))
        secs.append([(cx + px * inset, cy + py * inset, z0) for (px, py) in ring_2d])
        secs.append([(cx + px, cy + py, z0 + bevel_top) for (px, py) in ring_2d])
        secs.append([(cx + px, cy + py, z1 - bevel_top) for (px, py) in ring_2d])
        secs.append([(cx + px * inset, cy + py * inset, z1) for (px, py) in ring_2d])
    else:
        secs.append([(cx + px, cy + py, z0) for (px, py) in ring_2d])
        secs.append([(cx + px, cy + py, z1) for (px, py) in ring_2d])
    return add_loft(bm, secs, mat_idx=mat_idx, cap_start=True, cap_end=True, smooth=True)


def add_arch_ribbon(bm, y0, y1, rx_in, rx_out, rz_in, rz_out, z_base, segs=14, mat_idx=0):
    """Build a solid arched shell spanning X in [-rx_out, +rx_out] from angle 0..pi extruded along Y."""
    # Closed ring profile around the arch cross-section at y0 and y1
    ring_pts = []
    # Outer arc left (-rx_out) to right (+rx_out)
    for i in range(segs + 1):
        a = pi * (1.0 - i / segs)
        ring_pts.append((cos(a) * rx_out, z_base + sin(a) * rz_out))
    # Inner arc right (+rx_in) back to left (-rx_in)
    for i in range(segs + 1):
        a = pi * (i / segs)
        ring_pts.append((cos(a) * rx_in, z_base + sin(a) * rz_in))

    sec0 = [(x, y0, z) for (x, z) in ring_pts]
    sec1 = [(x, y1, z) for (x, z) in ring_pts]
    # Build quads manually so start/end arch faces stay clean quads (zero concave n-gon cap)
    v0 = [bm.verts.new(Vector(p)) for p in sec0]
    v1 = [bm.verts.new(Vector(p)) for p in sec1]
    n = len(ring_pts)
    for i in range(n):
        inext = (i + 1) % n
        f = bm.faces.new((v0[i], v0[inext], v1[inext], v1[i]))
        f.material_index = mat_idx
        f.smooth = True
    # End-cap quads pairing outer arc i with inner arc (segs - i)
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
    """Grounded railcar bogie with twin flanged wheelsets, axle beams & coil springs."""
    # Bogie side frames & center bolster sitting cleanly above axles
    add_box(bm, (0.0, center_y, wheel_r + 0.24), (1.76, 2.20, 0.26), mat_idx=mat_dark, bevel=0.02)
    for sx in (-1, 1):
        add_box(bm, (sx * (track_half + 0.14), center_y, wheel_r + 0.08), (0.16, 2.55, 0.28), mat_idx=mat_dark, bevel=0.015)
        # Coil springs
        for sy in (-0.32, 0.32):
            add_cyl(bm, (sx * (track_half + 0.14), center_y + sy, wheel_r + 0.20),
                    (sx * (track_half + 0.14), center_y + sy, wheel_r + 0.58), 0.11, 0.11, segs=10, mat_idx=mat_rust)
    # Two wheelsets grounded at Z = 0.0
    for ay in (-0.88, 0.88):
        wy = center_y + ay
        add_cyl(bm, (-track_half - 0.18, wy, wheel_r), (track_half + 0.18, wy, wheel_r),
                0.085, 0.085, segs=10, mat_idx=mat_dark)
        for sx in (-1, 1):
            wx = sx * track_half
            # Main steel tread
            add_cyl(bm, (wx - 0.075, wy, wheel_r), (wx + 0.075, wy, wheel_r),
                    wheel_r, wheel_r, segs=18, mat_idx=mat_steel)
            # Inner rail flange (slightly larger radius, stepped cleanly inboard)
            fx_in = wx - sx * 0.085
            add_cyl(bm, (fx_in - sx * 0.025, wy, wheel_r), (fx_in + sx * 0.015, wy, wheel_r),
                    wheel_r + 0.035, wheel_r + 0.035, segs=18, mat_idx=mat_dark)
            # Outer axle bearing box
            add_box(bm, (wx + sx * 0.16, wy, wheel_r), (0.16, 0.26, 0.26), mat_idx=mat_rust, bevel=0.012)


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
# MATERIAL INDICES — ATLAS 1 (Subway Architecture, Vaults, Tracks & Gates)
# =====================================================================
SA_CONCRETE_DARK = 0
SA_CONCRETE_MID = 1
SA_TILE_CREAM = 2
SA_CRIMSON_STRIPE = 3
SA_STEEL_DARK = 4
SA_STEEL_GALV = 5
SA_HAZARD_YELLOW = 6
SA_RUST_IRON = 7
SA_BALLAST_GRAVEL = 8
SA_WOOD_SLEEPER = 9
SA_FLUOR_EMIT = 10
SA_AMBER_EMIT = 11
SA_SHUTTER_CORR = 12


# =====================================================================
# MATERIAL INDICES — ATLAS 2 (Subway Station Props & Maintenance Cart)
# =====================================================================
SP_METAL_DARK = 0
SP_STEEL_BRUSHED = 1
SP_TILE_CREAM = 2
SP_CRIMSON = 3
SP_HAZARD_YELLOW = 4
SP_CONCRETE = 5
SP_GLASS_TINT = 6
SP_WOOD_SLAT = 7
SP_LUGGAGE_NAVY = 8
SP_LUGGAGE_OLIVE = 9
SP_RUST_METAL = 10
SP_AMBER_EMIT = 11
SP_CYAN_EMIT = 12
SP_RED_EMIT = 13


# =====================================================================
# MATERIAL INDICES — ATLAS 3 (Hero Articulated Metro Train)
# =====================================================================
MT_BODY_STEEL = 0
MT_BODY_SLATE = 1
MT_CRIMSON_LIVERY = 2
MT_GOLD_STRIPE = 3
MT_METAL_DARK = 4
MT_BOGIE_RUST = 5
MT_GLASS_DARK = 6
MT_RUBBER_SEAL = 7
MT_FLOOR_TREAD = 8
MT_SEAT_BLUE = 9
MT_INTERIOR_PANEL = 10
MT_HEADLIGHT_EMIT = 11
MT_TAILLIGHT_EMIT = 12
MT_INTERIOR_EMIT = 13
MT_DEST_AMBER_EMIT = 14


# =====================================================================
# ATLAS 1 BUILDERS — SUBWAY ARCHITECTURE, TRACKS & GATES
# =====================================================================

def build_stair_entry_hero():
    """Subway descent stairwell matching Mission02 METRO LINEA NORTE sealed shutter exit.
    Blender +Y is top sealed shutter landing; -Y opens into vestibule (Unity +Z forward!).
    """
    bm = bmesh.new()
    # Continuous bottom concrete foundation slab spanning full footprint (7.4 x 10.6 m, Z = 0..0.12)
    add_box(bm, (0.0, 0.0, 0.06), (7.40, 10.60, 0.12), mat_idx=SA_CONCRETE_DARK)

    # Single watertight extruded concrete stair prism from Y = -4.20 (Z = 0.12) up to Y = +5.15 (Z = 2.44)
    n_steps = 14
    y_top = 2.80
    y_bot = -4.20
    z_top = 2.42
    step_dy = (y_top - y_bot) / n_steps
    step_dz = (z_top - 0.12) / n_steps
    profile_yz = [(y_bot, 0.10)]
    for i in range(n_steps):
        y0 = y_bot + i * step_dy
        y1 = y0 + step_dy
        h = 0.12 + (i + 1) * step_dz
        profile_yz.append((y0, h))
        profile_yz.append((y1, h))
    profile_yz.append((5.18, z_top))
    profile_yz.append((5.18, 0.10))

    # Build clean prism across X in [-3.06, +3.06]
    left_vs = [bm.verts.new(Vector((-3.06, y, z))) for (y, z) in profile_yz]
    right_vs = [bm.verts.new(Vector((3.06, y, z))) for (y, z) in profile_yz]
    m = len(profile_yz)
    for k in range(m):
        kn = (k + 1) % m
        f = bm.faces.new((left_vs[k], right_vs[k], right_vs[kn], left_vs[kn]))
        f.material_index = SA_CONCRETE_MID
        f.smooth = False
    fl = bm.faces.new(list(reversed(left_vs)))
    fl.material_index = SA_CONCRETE_MID
    fr = bm.faces.new(right_vs)
    fr.material_index = SA_CONCRETE_MID

    # Yellow tactile anti-slip edge nosing proud 8mm on each tread
    for i in range(n_steps):
        h = 0.12 + (i + 1) * step_dz
        y0 = y_bot + i * step_dy
        add_box(bm, (0.0, y0 + 0.05, h + 0.012), (5.92, 0.075, 0.024), mat_idx=SA_HAZARD_YELLOW, bevel=0.003)

    # Heavy left & right stair concrete enclosure walls (X = ±3.37, Z = 0.08..5.28, Y = ±5.24 -> distinct from base!)
    for sx in (-3.37, 3.37):
        add_box(bm, (sx, 0.0, 2.68), (0.64, 10.48, 5.20), mat_idx=SA_CONCRETE_DARK, bevel=0.02)
        in_x = sx - (0.33 if sx > 0 else -0.33)
        add_box(bm, (in_x, -0.25, 2.52), (0.08, 9.56, 2.55), mat_idx=SA_TILE_CREAM, bevel=0.008)
        add_box(bm, (in_x - (0.045 if sx > 0 else -0.045), -0.25, 3.10), (0.05, 9.48, 0.22), mat_idx=SA_CRIMSON_STRIPE, bevel=0.004)

    # Overhead stairwell ceiling slab (sealed hermetically, Z = 4.98..5.42!)
    add_box(bm, (0.0, -0.04, 5.20), (7.52, 10.72, 0.44), mat_idx=SA_CONCRETE_DARK, bevel=0.02)
    # Front portal lintel fascia beam at Y = -5.24 (facing -Y -> Unity +Z into vestibule!)
    add_box(bm, (0.0, -5.28, 4.55), (7.48, 0.36, 1.38), mat_idx=SA_STEEL_DARK, bevel=0.02)
    add_box(bm, (0.0, -5.47, 4.98), (7.06, 0.07, 0.18), mat_idx=SA_CRIMSON_STRIPE, bevel=0.006)
    add_box(bm, (0.0, -5.47, 4.18), (7.06, 0.07, 0.12), mat_idx=SA_CRIMSON_STRIPE, bevel=0.006)

    # Sealed corrugated steel roller shutter at the TOP landing (matching Mission02 Outro!)
    add_box(bm, (0.0, 4.98, 3.74), (6.16, 0.50, 2.68), mat_idx=SA_CONCRETE_DARK)
    add_box(bm, (0.0, 4.62, 3.70), (5.56, 0.18, 2.56), mat_idx=SA_SHUTTER_CORR)
    for sz in np.linspace(2.60, 4.78, 11):
        add_box(bm, (0.0, 4.50, float(sz)), (5.48, 0.06, 0.08), mat_idx=SA_STEEL_DARK, bevel=0.005)
    for sx in (-2.84, 2.84):
        add_box(bm, (sx, 4.52, 3.70), (0.24, 0.28, 2.62), mat_idx=SA_STEEL_GALV, bevel=0.01)
    add_box(bm, (0.0, 4.46, 4.90), (6.00, 0.42, 0.30), mat_idx=SA_STEEL_DARK, bevel=0.015)

    # Stainless steel center & flanking handrails descending the stairs with curved return ends
    for hx in (-2.82, 0.0, 2.82):
        add_tube_curve(
            bm,
            [
                (hx, 3.25, 2.40),
                (hx, 3.25, 3.25),
                (hx, 3.05, 3.35),
                (hx, -4.35, 1.05),
                (hx, -4.52, 0.96),
                (hx, -4.52, 0.08),
            ],
            radius=0.036,
            segs=10,
            mat_idx=SA_STEEL_GALV,
        )
        for t in (0.12, 0.42, 0.72, 0.92):
            py = 3.05 + (-4.35 - 3.05) * t
            pz_top = 3.35 + (1.05 - 3.35) * t
            pz_bot = max(0.08, pz_top - 1.02)
            add_cyl(bm, (hx, py, pz_bot), (hx, py, pz_top + 0.01), 0.026, 0.026, segs=10, mat_idx=SA_STEEL_DARK)
            add_cyl(bm, (hx, py, pz_bot - 0.018), (hx, py, pz_bot + 0.055), 0.065, 0.055, segs=10, mat_idx=SA_STEEL_DARK)

    # Ceiling fluorescent cage lamps inside stairwell with beveled reflectors
    for ly in (-2.4, 1.4):
        add_box(bm, (0.0, ly, 4.92), (2.20, 0.42, 0.14), mat_idx=SA_STEEL_DARK, bevel=0.015, bevel_segs=2)
        add_box(bm, (0.0, ly, 4.83), (1.96, 0.24, 0.06), mat_idx=SA_FLUOR_EMIT, bevel=0.008, bevel_segs=2)
        for gx in (-0.85, -0.28, 0.28, 0.85):
            add_box(bm, (gx, ly, 4.802), (0.032, 0.36, 0.042), mat_idx=SA_STEEL_GALV, bevel=0.004)

    return finalize_mesh(bm, "Subway_StairEntry_Hero",
                         wear_fn=lambda co: (0.48 if co.z < 0.75 else 0.15, 0.52 if co.z < 0.42 else 0.05, 0.0))


def build_station_vault():
    """Grand OPEN-SIDE vaulted metro concourse/platform ceiling module (20.4 x 12.0 m, Z = 3.22..6.37 m).
    Leaves all wall spans below Z = 3.22 m 100% open so side security gates and spawn alcoves are never obstructed.
    """
    bm = bmesh.new()
    # Upper abutment haunch corbel beams along X = ±9.90 (strictly Z = 3.24..3.72, never dropping into doorways!)
    for sx in (-9.90, 9.90):
        add_box(bm, (sx, 0.0, 3.48), (0.64, 11.96, 0.48), mat_idx=SA_CONCRETE_DARK, bevel=0.03, bevel_segs=2)
        in_x = sx - (0.34 if sx > 0 else -0.34)
        for py in (-5.65, 0.0, 5.65):
            add_box(bm, (in_x, py, 3.44), (0.32, 0.52, 0.42), mat_idx=SA_STEEL_DARK, bevel=0.018, bevel_segs=2)

    # Vaulted concrete ceiling arch spanning X = -10.22..+10.22 from Z_base = 3.45 up to crown Z = 6.37
    add_arch_ribbon(bm, -6.0, 6.0, rx_in=9.65, rx_out=10.22, rz_in=2.45, rz_out=2.92, z_base=3.45, segs=20, mat_idx=SA_CONCRETE_MID)

    # Structural riveted steel I-beam arch ribs inside vault (distinct Y & radii -> zero coplanar!)
    for ry in (-5.65, 0.0, 5.65):
        add_arch_ribbon(bm, ry - 0.22, ry + 0.22, rx_in=9.34, rx_out=9.72, rz_in=2.22, rz_out=2.54, z_base=3.42, segs=20, mat_idx=SA_STEEL_DARK)
        # Inner steel flange cap along rib soffit (distinct z_base = 3.38 -> zero coplanar!)
        add_arch_ribbon(bm, ry - 0.28, ry + 0.28, rx_in=9.28, rx_out=9.38, rz_in=2.16, rz_out=2.26, z_base=3.38, segs=20, mat_idx=SA_STEEL_GALV)

    # Twin longitudinal overhead utility cable trays, ventilation ducts & suspended industrial fluorescent lamps
    for lx in (-4.4, 4.4):
        add_box(bm, (lx, 0.0, 5.30), (0.66, 11.94, 0.14), mat_idx=SA_STEEL_GALV, bevel=0.015, bevel_segs=2)
        # Parallel cylindrical steel ventilation conduit beside cable tray
        vx = lx + (0.68 if lx > 0 else -0.68)
        add_cyl(bm, (vx, -5.94, 5.20), (vx, 5.94, 5.20), 0.18, 0.18, segs=14, mat_idx=SA_STEEL_GALV)
        for hy in (-5.65, 0.0, 5.65):
            add_cyl(bm, (lx, hy, 5.34), (lx, hy, 5.78), 0.035, 0.035, segs=8, mat_idx=SA_STEEL_DARK)
            add_cyl(bm, (vx, hy, 5.20), (vx, hy, 5.64), 0.032, 0.032, segs=8, mat_idx=SA_STEEL_DARK)
            add_cyl(bm, (vx, hy - 0.06, 5.20), (vx, hy + 0.06, 5.20), 0.21, 0.21, segs=14, mat_idx=SA_STEEL_DARK)
        for fy in (-2.85, 2.85):
            add_box(bm, (lx, fy, 5.19), (0.44, 2.42, 0.10), mat_idx=SA_STEEL_DARK, bevel=0.012, bevel_segs=2)
            add_box(bm, (lx, fy, 5.115), (0.28, 2.18, 0.055), mat_idx=SA_FLUOR_EMIT, bevel=0.006, bevel_segs=2)

    # Central spine I-beam + hooded amber emergency beacons
    add_box(bm, (0.0, 0.0, 5.74), (0.56, 11.96, 0.28), mat_idx=SA_STEEL_DARK, bevel=0.02, bevel_segs=2)
    for ay in (-3.0, 3.0):
        add_box(bm, (0.0, ay, 5.60), (0.42, 0.64, 0.08), mat_idx=SA_STEEL_GALV, bevel=0.01, bevel_segs=2)
        add_box(bm, (0.0, ay, 5.54), (0.30, 0.52, 0.08), mat_idx=SA_AMBER_EMIT, bevel=0.008, bevel_segs=2)

    # Keep ground=False so vault remains at exact Z = 3.24..6.37 m when placed at Y = 0 in Mission03.unity!
    return finalize_mesh(bm, "Subway_StationVault",
                         wear_fn=lambda co: (0.34 if co.z < 4.0 else 0.15, 0.28 if co.z < 3.6 else 0.04, 0.0),
                         ground=False)


def build_tunnel_arch():
    """Arched single-track / service subway tunnel lining (8.8 x 12.0 x 5.4 m), hermetically solid."""
    bm = bmesh.new()
    # Grounded concrete side piers inset cleanly inside arch shell (Y = ±5.96, X inside 3.85..4.42)
    for sx in (-4.13, 4.13):
        add_box(bm, (sx, 0.0, 1.07), (0.48, 11.92, 2.14), mat_idx=SA_CONCRETE_DARK)
        # Raised service pipe ledge (bottom Z = 0.02 so distinct from pier bottom Z = 0.0!)
        in_x = sx - (0.42 if sx > 0 else -0.42)
        add_box(bm, (in_x, 0.0, 0.26), (0.44, 11.88, 0.48), mat_idx=SA_CONCRETE_MID, bevel=0.015)
        for pz, pr, pm in ((1.35, 0.085, SA_RUST_IRON), (1.68, 0.065, SA_STEEL_GALV), (1.96, 0.055, SA_STEEL_DARK)):
            px = sx - (0.34 if sx > 0 else -0.34)
            add_cyl(bm, (px, -5.94, pz), (px, 5.94, pz), pr, pr, segs=10, mat_idx=pm)
            for by in (-4.0, 0.0, 4.0):
                add_box(bm, (sx - (0.26 if sx > 0 else -0.26), by, pz), (0.24, 0.10, 0.14), mat_idx=SA_STEEL_DARK)

    # Vaulted concrete tunnel tube arch from Z_base = 2.05 to crown Z = 5.45
    add_arch_ribbon(bm, -6.0, 6.0, rx_in=3.85, rx_out=4.42, rz_in=2.85, rz_out=3.40, z_base=2.05, segs=16, mat_idx=SA_CONCRETE_DARK)
    for ry in (-4.0, 0.0, 4.0):
        add_arch_ribbon(bm, ry - 0.18, ry + 0.18, rx_in=3.62, rx_out=3.92, rz_in=2.66, rz_out=2.94, z_base=2.02, segs=16, mat_idx=SA_STEEL_DARK)

    # Warm amber emergency bulkhead tunnel lights along right/left upper haunch
    for ly in (-2.0, 4.0):
        add_box(bm, (-3.42, ly, 2.85), (0.24, 0.56, 0.24), mat_idx=SA_STEEL_DARK, bevel=0.01)
        add_box(bm, (-3.28, ly, 2.85), (0.08, 0.42, 0.14), mat_idx=SA_AMBER_EMIT, bevel=0.005)
        add_box(bm, (3.42, ly - 2.0, 2.85), (0.24, 0.56, 0.24), mat_idx=SA_STEEL_DARK, bevel=0.01)
        add_box(bm, (3.28, ly - 2.0, 2.85), (0.08, 0.42, 0.14), mat_idx=SA_AMBER_EMIT, bevel=0.005)

    return finalize_mesh(bm, "Subway_TunnelArch",
                         wear_fn=lambda co: (0.46 if co.z < 1.2 else 0.18, 0.55 if co.z < 0.65 else 0.06, 0.10 if co.z < 0.8 else 0.0))


def build_wall_tiled():
    """Modular metro tiled station wall (12.0 x 0.56 x 4.6 m) with chamfered plinth, deep backlit map boxes & conduits."""
    bm = bmesh.new()
    # Core concrete backing wall (12.0 x 0.44 x 4.60 m, Z = 0..4.60)
    add_box(bm, (0.0, 0.04, 2.30), (12.00, 0.44, 4.60), mat_idx=SA_CONCRETE_DARK)
    # Beveled granite baseboard plinth with sloped top ledge
    plinth_prof = [(-0.155, 0.02), (-0.285, 0.02), (-0.285, 0.68), (-0.215, 0.80), (-0.155, 0.80)]
    add_extruded_profile_x(bm, -5.96, 5.96, plinth_prof, mat_idx=SA_CONCRETE_MID, smooth=False)
    # 5 chamfered architectural concrete pilasters with stepped reveals
    for px in (-5.75, -2.90, 0.0, 2.90, 5.75):
        add_box(bm, (px, -0.22, 2.29), (0.36, 0.16, 4.46), mat_idx=SA_CONCRETE_MID, bevel=0.022, bevel_segs=2)
        add_box(bm, (px, -0.30, 2.25), (0.20, 0.06, 4.22), mat_idx=SA_CONCRETE_DARK, bevel=0.012, bevel_segs=2)
    # 4 ceramic tiled mid-wall bay panels strictly between pilasters
    for bx in (-4.32, -1.45, 1.45, 4.32):
        add_box(bm, (bx, -0.19, 2.12), (2.50, 0.08, 2.52), mat_idx=SA_TILE_CREAM, bevel=0.012, bevel_segs=2)
        add_box(bm, (bx, -0.238, 2.66), (2.44, 0.045, 0.24), mat_idx=SA_CRIMSON_STRIPE, bevel=0.008, bevel_segs=2)
        add_box(bm, (bx, -0.245, 2.50), (2.44, 0.035, 0.045), mat_idx=SA_STEEL_GALV, bevel=0.005, bevel_segs=2)
    # Upper cornice beam (back Y = -0.125, distinct from pilaster back -0.14!) & twin clamped steel overhead conduit pipes
    add_box(bm, (0.0, -0.215, 3.94), (11.94, 0.18, 1.00), mat_idx=SA_CONCRETE_DARK, bevel=0.022, bevel_segs=2)
    add_box(bm, (0.0, -0.325, 3.44), (11.90, 0.06, 0.09), mat_idx=SA_STEEL_DARK, bevel=0.01, bevel_segs=2)
    add_cyl(bm, (-5.94, -0.35, 3.68), (5.94, -0.35, 3.68), 0.044, 0.044, segs=12, mat_idx=SA_STEEL_GALV)
    add_cyl(bm, (-5.94, -0.35, 3.86), (5.94, -0.35, 3.86), 0.032, 0.032, segs=12, mat_idx=SA_RUST_IRON)
    for cx in (-4.32, -1.45, 1.45, 4.32):
        add_box(bm, (cx, -0.33, 3.77), (0.09, 0.14, 0.34), mat_idx=SA_STEEL_DARK, bevel=0.008, bevel_segs=2)
    # Deep-beveled transit map / illuminated metro line lightboxes on bays 2 & 3
    for mx in (-1.45, 1.45):
        add_box(bm, (mx, -0.25, 1.72), (1.80, 0.10, 1.22), mat_idx=SA_STEEL_DARK, bevel=0.018, bevel_segs=2)
        add_box(bm, (mx, -0.298, 1.72), (1.64, 0.05, 1.06), mat_idx=SA_STEEL_GALV, bevel=0.01, bevel_segs=2)
        add_box(bm, (mx, -0.322, 1.72), (1.50, 0.03, 0.92), mat_idx=SA_AMBER_EMIT if mx < 0 else SA_CONCRETE_MID, bevel=0.004)

    return finalize_mesh(bm, "Subway_WallTiled",
                         wear_fn=lambda co: (0.45 if co.z < 0.9 else 0.12, 0.55 if co.z < 0.55 else 0.0, 0.0))


def build_platform_track():
    """Modular station platform edge + sunken rail trackbed (7.2 x 12.0 x 1.24 m).
    Platform concrete deck on -X (Z = 0..1.18); sunken trackbed on +X (rail top at Z = 0.48).
    """
    bm = bmesh.new()
    # Continuous bottom concrete foundation slab spanning full width (X = -3.6..+3.6, Y = 12.0, Z = 0..0.12)
    add_box(bm, (0.0, 0.0, 0.06), (7.20, 12.00, 0.12), mat_idx=SA_CONCRETE_DARK)

    # Raised station platform concrete body on -X side (distinct Y = 11.96, X = -3.58..-0.90)
    add_box(bm, (-2.24, 0.0, 0.625), (2.68, 11.96, 1.05), mat_idx=SA_CONCRETE_MID)
    # Overhanging granite platform coping lip (distinct Y = 11.92)
    add_box(bm, (-1.12, 0.0, 1.10), (0.68, 11.92, 0.16), mat_idx=SA_CONCRETE_DARK, bevel=0.012)
    # High-visibility tactile yellow platform safety strip proud 10mm on deck
    add_box(bm, (-1.20, 0.0, 1.188), (0.36, 11.88, 0.022), mat_idx=SA_HAZARD_YELLOW, bevel=0.003)

    # Sunken gravel ballast bed on +X side (distinct Y = 11.94, X = -0.84..+3.56)
    add_box(bm, (1.36, 0.0, 0.17), (4.40, 11.94, 0.14), mat_idx=SA_BALLAST_GRAVEL)

    # 16 concrete/timber railroad sleepers centered at track X = +1.35
    track_cx = 1.35
    for sy in np.linspace(-5.62, 5.62, 16):
        add_box(bm, (track_cx, float(sy), 0.255), (2.36, 0.24, 0.13), mat_idx=SA_WOOD_SLEEPER, bevel=0.01)

    # Twin heavy I-profile steel running rails (distinct Y lengths so zero end-cap coplanar overlaps!)
    for rx in (track_cx - 0.74, track_cx + 0.74):
        add_box(bm, (rx, 0.0, 0.335), (0.13, 11.98, 0.036), mat_idx=SA_RUST_IRON)
        add_box(bm, (rx, 0.0, 0.395), (0.045, 11.94, 0.095), mat_idx=SA_RUST_IRON)
        add_box(bm, (rx, 0.0, 0.460), (0.082, 12.00, 0.048), mat_idx=SA_STEEL_GALV, bevel=0.006)

    # Electrified third rail with grounded insulator brackets supporting yellow protective shroud (zero floating!)
    tr_x = track_cx + 1.18
    for iy in np.linspace(-5.0, 5.0, 6):
        add_box(bm, (tr_x, float(iy), 0.32), (0.18, 0.18, 0.24), mat_idx=SA_CONCRETE_MID, bevel=0.008)
        # Bracket post rising from outer side of insulator up into yellow shroud!
        add_box(bm, (tr_x + 0.10, float(iy), 0.43), (0.06, 0.10, 0.28), mat_idx=SA_STEEL_DARK, bevel=0.004)
    add_box(bm, (tr_x, 0.0, 0.45), (0.09, 11.96, 0.09), mat_idx=SA_STEEL_GALV)
    add_box(bm, (tr_x + 0.03, 0.0, 0.56), (0.22, 11.90, 0.05), mat_idx=SA_HAZARD_YELLOW, bevel=0.006)

    return finalize_mesh(bm, "Subway_PlatformTrack",
                         wear_fn=lambda co: (0.50 if co.z < 0.6 else 0.15, 0.50 if co.z < 0.4 else 0.0, 0.0))


def build_column_tiled():
    """Sculpted octagonal-chamfered metro station tiled pillar (0.94 x 0.94 x 5.20 m) with flared capital & intercom."""
    bm = bmesh.new()
    # Chamfered dark granite bumper plinth (Z = 0..0.78) with tapered bevel crown
    def oct_ring(hw, ch, z):
        return [
            (-hw + ch, -hw, z), (hw - ch, -hw, z), (hw, -hw + ch, z), (hw, hw - ch, z),
            (hw - ch, hw, z), (-hw + ch, hw, z), (-hw, hw - ch, z), (-hw, -hw + ch, z),
        ]
    add_loft(bm, [oct_ring(0.47, 0.10, 0.0), oct_ring(0.47, 0.10, 0.68), oct_ring(0.42, 0.09, 0.80)],
             mat_idx=SA_CONCRETE_DARK, cap_start=True, cap_end=True, smooth=False)
    # Tiled octagonal-beveled column shaft (Z = 0.74..4.48)
    add_loft(bm, [oct_ring(0.405, 0.075, 0.74), oct_ring(0.405, 0.075, 4.48)],
             mat_idx=SA_TILE_CREAM, cap_start=True, cap_end=True, smooth=False)
    # Molded crimson station identity collar + brushed steel trim rings
    add_loft(bm, [oct_ring(0.428, 0.08, 2.56), oct_ring(0.428, 0.08, 2.84)],
             mat_idx=SA_CRIMSON_STRIPE, cap_start=True, cap_end=True, smooth=False)
    for tz in (2.52, 2.86):
        add_loft(bm, [oct_ring(0.435, 0.08, tz - 0.025), oct_ring(0.435, 0.08, tz + 0.025)],
                 mat_idx=SA_STEEL_GALV, cap_start=True, cap_end=True, smooth=False)
    # Flared 3-stage structural concrete capital loft (Z = 4.42..5.20)
    add_loft(bm, [
        oct_ring(0.415, 0.075, 4.42),
        oct_ring(0.49, 0.09, 4.68),
        oct_ring(0.51, 0.09, 4.92),
        oct_ring(0.58, 0.10, 5.04),
        oct_ring(0.58, 0.10, 5.20),
    ], mat_idx=SA_CONCRETE_MID, cap_start=True, cap_end=True, smooth=False)
    # Emergency intercom / red call box with curved protective hood & round push button on -Y face
    add_box(bm, (0.0, -0.445, 1.48), (0.30, 0.13, 0.44), mat_idx=SA_CRIMSON_STRIPE, bevel=0.018, bevel_segs=2)
    add_box(bm, (0.0, -0.47, 1.71), (0.32, 0.18, 0.04), mat_idx=SA_STEEL_DARK, bevel=0.008, bevel_segs=2)
    add_box(bm, (0.0, -0.515, 1.56), (0.18, 0.03, 0.13), mat_idx=SA_AMBER_EMIT, bevel=0.005, bevel_segs=2)
    add_cyl(bm, (0.0, -0.50, 1.38), (0.0, -0.54, 1.38), 0.038, 0.032, segs=12, mat_idx=SA_STEEL_GALV)

    return finalize_mesh(bm, "Subway_ColumnTiled",
                         wear_fn=lambda co: (0.42 if co.z < 0.85 else 0.10, 0.45 if co.z < 0.45 else 0.0, 0.0))


def build_security_gate_frame():
    """Heavy steel underground bulkhead security gate frame (6.20 x 0.92 x 5.20 m) with 5.2m clear opening."""
    bm = bmesh.new()
    # Ground threshold steel track plate (Z = 0..0.06, X = ±3.12 -> distinct from jambs ±3.08!)
    add_box(bm, (0.0, 0.0, 0.03), (6.24, 0.86, 0.06), mat_idx=SA_STEEL_DARK)
    # Heavy vertical side jambs (X = ±2.81, w = 0.54 -> ±3.08, Z = 0.04..5.14)
    for sx in (-2.81, 2.81):
        add_box(bm, (sx, 0.0, 2.59), (0.54, 0.88, 5.10), mat_idx=SA_STEEL_DARK, bevel=0.02)
        add_box(bm, (sx - (0.295 if sx > 0 else -0.295), 0.0, 0.80), (0.04, 0.72, 1.25), mat_idx=SA_HAZARD_YELLOW, bevel=0.006)
        add_box(bm, (sx - (0.245 if sx > 0 else -0.245), 0.0, 2.80), (0.08, 0.34, 4.10), mat_idx=SA_STEEL_GALV, bevel=0.008)
    # Overhead steel lintel shutter housing (Z = 4.26..5.20, X = ±3.14)
    add_box(bm, (0.0, 0.0, 4.73), (6.28, 0.96, 0.94), mat_idx=SA_STEEL_DARK, bevel=0.025)
    add_box(bm, (0.0, -0.495, 4.73), (5.50, 0.06, 0.24), mat_idx=SA_HAZARD_YELLOW, bevel=0.006)
    add_box(bm, (0.0, 0.495, 4.73), (5.50, 0.06, 0.24), mat_idx=SA_HAZARD_YELLOW, bevel=0.006)
    for sx in (-2.40, 2.40):
        add_cyl(bm, (sx, -0.50, 4.73), (sx, -0.62, 4.73), 0.09, 0.07, segs=12, mat_idx=SA_AMBER_EMIT)
        add_cyl(bm, (sx, 0.50, 4.73), (sx, 0.62, 4.73), 0.09, 0.07, segs=12, mat_idx=SA_AMBER_EMIT)

    return finalize_mesh(bm, "Subway_SecurityGateFrame",
                         wear_fn=lambda co: (0.42 if co.z < 0.9 else 0.16, 0.38 if co.z < 0.4 else 0.0, 0.0))


def build_security_gate_leaf():
    """Heavy ribbed steel bulkhead gate leaf (5.16 x 0.24 x 4.28 m) lifted by MissionDirector."""
    bm = bmesh.new()
    # Core armored steel shutter slab
    add_box(bm, (0.0, 0.0, 2.14), (5.16, 0.20, 4.28), mat_idx=SA_SHUTTER_CORR, bevel=0.012)
    # Horizontal reinforcing steel ribs on both faces
    for rz in np.linspace(0.45, 3.85, 8):
        add_box(bm, (0.0, 0.0, float(rz)), (5.06, 0.26, 0.11), mat_idx=SA_STEEL_DARK, bevel=0.008)
    # Bottom heavy rubber/steel impact beam + yellow hazard stripe on both sides
    add_box(bm, (0.0, 0.0, 0.14), (5.14, 0.28, 0.26), mat_idx=SA_HAZARD_YELLOW, bevel=0.01)
    add_box(bm, (0.0, 0.0, 1.55), (4.80, 0.275, 0.28), mat_idx=SA_CRIMSON_STRIPE, bevel=0.008)

    return finalize_mesh(bm, "Subway_SecurityGateLeaf",
                         wear_fn=lambda co: (0.45 if co.z < 0.7 else 0.18, 0.35 if co.z < 0.35 else 0.0, 0.0))


# =====================================================================
# ATLAS 2 BUILDERS — SUBWAY PROPS & MAINTENANCE RAILCAR
# =====================================================================

def build_ticket_booth():
    """Sculpted metro ticket kiosk (5.40 x 2.65 x 3.18 m) with chamfered apron, coin scoops, speak-through grilles & interior desk."""
    bm = bmesh.new()
    # Ground chamfered concrete plinth
    add_box(bm, (0.0, 0.0, 0.09), (5.42, 2.68, 0.18), mat_idx=SP_CONCRETE, bevel=0.03, bevel_segs=2)
    # Lower tiled counter shell with chamfered rounded corners (Z = 0.16..1.16)
    add_box(bm, (0.0, 0.0, 0.66), (5.18, 2.44, 1.00), mat_idx=SP_TILE_CREAM, bevel=0.06, bevel_segs=3)
    # Stainless kickplate rub-rail wrapping base
    add_box(bm, (0.0, 0.0, 0.26), (5.26, 2.52, 0.14), mat_idx=SP_STEEL_BRUSHED, bevel=0.02, bevel_segs=2)
    # Rounded bullnose brushed steel transaction counter overhang
    add_box(bm, (0.0, -0.06, 1.18), (5.38, 2.66, 0.10), mat_idx=SP_STEEL_BRUSHED, bevel=0.035, bevel_segs=3)
    # Corner & divider steel structural mullions (beveled cylindrical-corner posts)
    for mx in (-2.50, -0.84, 0.84, 2.50):
        add_box(bm, (mx, -1.16, 1.92), (0.16, 0.18, 1.52), mat_idx=SP_METAL_DARK, bevel=0.025, bevel_segs=2)
    for mx in (-2.50, 2.50):
        add_box(bm, (mx, 1.16, 1.92), (0.18, 0.18, 1.52), mat_idx=SP_METAL_DARK, bevel=0.025, bevel_segs=2)
    # Solid rear steel bulkhead wall with recessed maintenance door trim
    add_box(bm, (0.0, 1.15, 1.92), (4.86, 0.14, 1.44), mat_idx=SP_METAL_DARK)
    # Interior ticket desk & twin monitors solidly mounted on desk/counter shell
    add_box(bm, (0.0, -0.76, 1.13), (4.96, 0.90, 0.08), mat_idx=SP_WOOD_SLAT, bevel=0.01, bevel_segs=2)
    for dx in (-1.35, 1.35):
        add_cyl(bm, (dx, -0.58, 1.12), (dx, -0.58, 1.24), 0.032, 0.028, segs=10, mat_idx=SP_METAL_DARK)
        add_box(bm, (dx, -0.58, 1.32), (0.48, 0.08, 0.32), rot_euler=(radians(-12), 0, 0), mat_idx=SP_METAL_DARK, bevel=0.012, bevel_segs=2)
        add_box(bm, (dx, -0.625, 1.32), (0.40, 0.02, 0.24), rot_euler=(radians(-12), 0, 0), mat_idx=SP_CYAN_EMIT)
    # Front armored glass window bays with recessed steel trim, coin trays & perforated round speak-through grilles
    for wx in (-1.67, 0.0, 1.67):
        add_box(bm, (wx, -1.15, 1.91), (1.52, 0.06, 1.34), mat_idx=SP_GLASS_TINT)
        add_box(bm, (wx, -1.28, 1.24), (0.62, 0.26, 0.055), mat_idx=SP_STEEL_BRUSHED, bevel=0.014, bevel_segs=2)
        add_cyl(bm, (wx, -1.15, 1.72), (wx, -1.225, 1.72), 0.135, 0.125, segs=18, mat_idx=SP_STEEL_BRUSHED)
        add_cyl(bm, (wx, -1.21, 1.72), (wx, -1.245, 1.72), 0.085, 0.085, segs=16, mat_idx=SP_METAL_DARK)
    # Side glass panels
    for sx in (-2.50, 2.50):
        add_box(bm, (sx, 0.0, 1.91), (0.08, 2.18, 1.34), mat_idx=SP_GLASS_TINT)
    # Stepped chamfered roof canopy cornice with crimson transit stripe & backlit amber fascia
    add_box(bm, (0.0, -0.04, 2.86), (5.56, 2.86, 0.44), mat_idx=SP_METAL_DARK, bevel=0.045, bevel_segs=3)
    add_box(bm, (0.0, -0.04, 3.12), (5.24, 2.58, 0.16), mat_idx=SP_STEEL_BRUSHED, bevel=0.03, bevel_segs=2)
    add_box(bm, (0.0, -1.465, 3.00), (5.24, 0.05, 0.12), mat_idx=SP_CRIMSON, bevel=0.008, bevel_segs=2)
    add_box(bm, (0.0, -1.482, 2.78), (4.24, 0.06, 0.22), mat_idx=SP_AMBER_EMIT, bevel=0.008, bevel_segs=2)
    # Warm glowing interior ceiling light panel inside glass booth
    add_box(bm, (0.0, 0.0, 2.61), (4.56, 1.76, 0.06), mat_idx=SP_AMBER_EMIT)
    # Front corner rounded steel protective bollards
    for bx in (-2.56, 2.56):
        add_cyl(bm, (bx, -1.24, 0.02), (bx, -1.24, 0.92), 0.075, 0.075, segs=14, mat_idx=SP_HAZARD_YELLOW)
        add_cyl(bm, (bx, -1.24, 0.90), (bx, -1.24, 0.96), 0.072, 0.045, segs=14, mat_idx=SP_METAL_DARK)

    return finalize_mesh(bm, "Subway_TicketBooth",
                         wear_fn=lambda co: (0.38 if co.z < 0.6 else 0.10, 0.42 if co.z < 0.35 else 0.0, 0.0))


def build_turnstile_bank():
    """Sleek rounded-bullnose 3-lane metro faregate turnstile bank (4.60 x 1.12 x 1.12 m) with damaged open center arm."""
    bm = bmesh.new()
    # Grounded beveled stainless/dark diamond-plate base
    add_box(bm, (0.0, 0.0, 0.028), (4.60, 1.12, 0.056), mat_idx=SP_METAL_DARK, bevel=0.012, bevel_segs=2)

    xs = (-1.95, -0.65, 0.65, 1.95)
    for idx, x in enumerate(xs):
        # Smooth rounded-bullnose stadium stainless faregate console (not a sharp cube!)
        add_stadium_z(bm, (x, 0.0), 0.04, 1.02, width_x=0.34, length_y=1.06, arc_segs=10, mat_idx=SP_STEEL_BRUSHED, bevel_top=0.03)
        # Dark recessed base toe-kick plinth
        add_stadium_z(bm, (x, 0.0), 0.03, 0.16, width_x=0.365, length_y=1.08, arc_segs=10, mat_idx=SP_METAL_DARK, bevel_top=0.01)
        # Side crimson transit accent band
        add_box(bm, (x, 0.0, 0.62), (0.358, 0.66, 0.10), mat_idx=SP_CRIMSON, bevel=0.008, bevel_segs=2)
        # Angled RFID card-reader pod on front bullnose with glowing halo ring
        add_box(bm, (x, -0.44, 0.97), (0.26, 0.28, 0.14), rot_euler=(radians(-24), 0, 0), mat_idx=SP_METAL_DARK, bevel=0.02, bevel_segs=2)
        add_cyl(bm, (x, -0.49, 1.015), (x, -0.52, 1.03), 0.085, 0.085, segs=16,
                mat_idx=SP_CYAN_EMIT if idx in (1, 2) else SP_RED_EMIT)
        # Contoured cylindrical rotary tripod hub & stainless arms
        if idx < 3:
            hub_x = x + 0.19
            add_cyl(bm, (x + 0.11, 0.0, 0.78), (hub_x + 0.07, 0.0, 0.78), 0.095, 0.075, segs=16, mat_idx=SP_METAL_DARK)
            add_cyl(bm, (hub_x + 0.05, 0.0, 0.78), (hub_x + 0.10, 0.0, 0.78), 0.065, 0.045, segs=14, mat_idx=SP_STEEL_BRUSHED)
            if idx == 1:
                # Center lane visibly bent downward/broken open
                add_tube_curve(bm, [(hub_x, 0.0, 0.78), (hub_x + 0.16, 0.04, 0.64), (hub_x + 0.44, 0.12, 0.24)],
                               radius=0.024, segs=10, mat_idx=SP_STEEL_BRUSHED)
            else:
                add_cyl(bm, (hub_x, 0.0, 0.78), (hub_x + 0.88, 0.0, 0.78), 0.025, 0.023, segs=12, mat_idx=SP_STEEL_BRUSHED)
                add_cyl(bm, (hub_x, 0.0, 0.76), (hub_x + 0.36, 0.30, 0.34), 0.022, 0.020, segs=10, mat_idx=SP_STEEL_BRUSHED)

    return finalize_mesh(bm, "Subway_TurnstileBank",
                         wear_fn=lambda co: (0.35 if co.z < 0.35 else 0.08, 0.30 if co.z < 0.2 else 0.0, 0.0))


def build_station_bench():
    """Sculpted curved cast-iron & contoured slatted metro bench (2.60 x 0.84 x 0.94 m)."""
    bm = bmesh.new()
    # 3 sculpted curved cast-iron leg & backrest frames with bolted floor plates and curved tubular armrests
    for lx in (-1.08, 0.0, 1.08):
        # Bolted circular floor anchor pads
        for fy in (-0.26, 0.24):
            add_cyl(bm, (lx, fy, 0.0), (lx, fy, 0.045), 0.085, 0.075, segs=14, mat_idx=SP_METAL_DARK)
        # Curved front & rear cast-iron leg arch supporting the contoured seat cradle
        add_tube_curve(bm, [
            (lx, -0.26, 0.03),
            (lx, -0.25, 0.24),
            (lx, -0.22, 0.42),
            (lx, -0.04, 0.43),
            (lx, 0.16, 0.44),
            (lx, 0.24, 0.30),
            (lx, 0.24, 0.03),
        ], radius=0.036, segs=10, mat_idx=SP_METAL_DARK)
        # Curved backrest spine rising seamlessly from rear knee of frame
        add_tube_curve(bm, [
            (lx, 0.16, 0.43),
            (lx, 0.23, 0.54),
            (lx, 0.26, 0.72),
            (lx, 0.30, 0.91),
        ], radius=0.032, segs=10, mat_idx=SP_METAL_DARK)
        # Brushed stainless curved armrest loop
        add_tube_curve(bm, [
            (lx, -0.22, 0.42),
            (lx, -0.24, 0.60),
            (lx, -0.14, 0.64),
            (lx, 0.14, 0.64),
            (lx, 0.24, 0.60),
        ], radius=0.022, segs=10, mat_idx=SP_STEEL_BRUSHED)

    # Contoured ergonomic wood slats following curved waterfall front -> seat -> lumbar -> upper backrest
    slat_poses = [
        (-0.27, 0.445, 22),
        (-0.14, 0.470, 4),
        (0.00, 0.468, -4),
        (0.13, 0.482, -16),
        (0.225, 0.605, -78),
        (0.255, 0.745, -80),
        (0.285, 0.885, -80),
    ]
    for sy, sz, deg in slat_poses:
        add_box(bm, (0.0, sy, sz), (2.56, 0.108, 0.038), rot_euler=(radians(deg), 0, 0),
                mat_idx=SP_WOOD_SLAT, bevel=0.012, bevel_segs=2)

    return finalize_mesh(bm, "Subway_StationBench",
                         wear_fn=lambda co: (0.32 if co.z < 0.3 else 0.12, 0.25 if co.z < 0.18 else 0.0, 0.0))


def build_power_console():
    """Detailed industrial subway traction switchgear & dispatch console (1.85 x 0.98 x 2.26 m)."""
    bm = bmesh.new()
    # Chamfered concrete mounting plinth with anchor bolts
    add_box(bm, (0.0, 0.0, 0.11), (1.84, 0.96, 0.22), mat_idx=SP_CONCRETE, bevel=0.028, bevel_segs=2)
    # Contoured sloped industrial steel console body (ergonomic angled profile — NOT a plain cube!)
    body_prof = [
        (-0.34, 0.20), (0.40, 0.20), (0.40, 2.02), (-0.28, 2.02),
        (-0.34, 1.84), (-0.34, 1.24), (-0.54, 1.14), (-0.54, 0.98), (-0.34, 0.90),
    ]
    add_extruded_profile_x(bm, -0.82, 0.82, body_prof, mat_idx=SP_METAL_DARK, smooth=False)
    # Side heavy steel trim cheeks framing the sloped console profile
    for sx in (-0.84, 0.84):
        add_box(bm, (sx, 0.03, 1.11), (0.07, 0.78, 1.82), mat_idx=SP_STEEL_BRUSHED, bevel=0.018, bevel_segs=2)
    # Recessed hooded CRT/telemetry monitor + illuminated bezel on upper left
    add_box(bm, (-0.32, -0.35, 1.58), (0.80, 0.12, 0.50), mat_idx=SP_STEEL_BRUSHED, bevel=0.02, bevel_segs=2)
    add_box(bm, (-0.32, -0.415, 1.58), (0.68, 0.03, 0.38), mat_idx=SP_CYAN_EMIT, bevel=0.006, bevel_segs=2)
    # 3 circular analog voltage/current dial gauges on upper right
    for gx in (0.24, 0.44, 0.64):
        add_cyl(bm, (gx, -0.33, 1.68), (gx, -0.40, 1.68), 0.078, 0.072, segs=16, mat_idx=SP_STEEL_BRUSHED)
        add_cyl(bm, (gx, -0.39, 1.68), (gx, -0.412, 1.68), 0.058, 0.058, segs=14, mat_idx=SP_AMBER_EMIT)
    # High-voltage warning plate + breaker toggle row (embedded cleanly into -0.34 cabinet face!)
    add_box(bm, (0.44, -0.35, 1.42), (0.56, 0.05, 0.18), mat_idx=SP_HAZARD_YELLOW, bevel=0.008, bevel_segs=2)
    for tx in (0.22, 0.33, 0.44, 0.55, 0.66):
        add_cyl(bm, (tx, -0.30, 1.30), (tx, -0.43, 1.33), 0.014, 0.014, segs=8, mat_idx=SP_STEEL_BRUSHED)
    # Sloped operator desk keys & heavy curved traction throw lever
    for bx, bm_i in ((-0.50, SP_CYAN_EMIT), (-0.22, SP_AMBER_EMIT), (0.06, SP_RED_EMIT)):
        add_box(bm, (bx, -0.44, 1.19), (0.20, 0.13, 0.045), rot_euler=(radians(-24), 0, 0), mat_idx=bm_i, bevel=0.008, bevel_segs=2)
    add_box(bm, (0.54, -0.43, 1.18), (0.16, 0.20, 0.10), mat_idx=SP_METAL_DARK, bevel=0.014, bevel_segs=2)
    add_tube_curve(bm, [(0.54, -0.43, 1.20), (0.54, -0.52, 1.38), (0.54, -0.56, 1.50)], radius=0.022, segs=10, mat_idx=SP_STEEL_BRUSHED)
    add_cyl(bm, (0.44, -0.56, 1.50), (0.64, -0.56, 1.50), 0.036, 0.032, segs=14, mat_idx=SP_CRIMSON)
    # Lower vented transformer access doors with handles & louver slats
    for sx in (-0.38, 0.38):
        add_box(bm, (sx, -0.35, 0.55), (0.68, 0.055, 0.62), mat_idx=SP_STEEL_BRUSHED, bevel=0.012, bevel_segs=2)
        for lz in (0.36, 0.44, 0.52, 0.60):
            add_box(bm, (sx, -0.385, lz), (0.46, 0.028, 0.028), rot_euler=(radians(18), 0, 0), mat_idx=SP_METAL_DARK)
    # Top cornice cap + twin curved 90-degree bent steel conduit risers + caged rotary amber beacon
    add_box(bm, (0.0, 0.06, 2.05), (1.76, 0.80, 0.08), mat_idx=SP_STEEL_BRUSHED, bevel=0.018, bevel_segs=2)
    for cx in (-0.56, -0.36):
        add_tube_curve(bm, [(cx, 0.14, 2.04), (cx, 0.14, 2.24), (cx, 0.22, 2.30), (cx, 0.38, 2.30)],
                       radius=0.042, segs=12, mat_idx=SP_RUST_METAL)
    add_cyl(bm, (0.54, -0.06, 2.07), (0.54, -0.06, 2.13), 0.105, 0.095, segs=16, mat_idx=SP_METAL_DARK)
    add_cyl(bm, (0.54, -0.06, 2.12), (0.54, -0.06, 2.29), 0.078, 0.064, segs=16, mat_idx=SP_AMBER_EMIT)

    return finalize_mesh(bm, "Subway_PowerConsole",
                         wear_fn=lambda co: (0.42 if co.z < 0.45 else 0.12, 0.40 if co.z < 0.25 else 0.0, 0.0))


def build_luggage_barricade():
    """Detailed Jersey concrete crowd barrier + sculpted rounded rolling suitcases, canvas duffle & ribbed emergency case."""
    bm = bmesh.new()
    # Authentic sloped trapezoidal Jersey concrete barrier cross-section (zero stacked cubes!)
    jersey_prof = [
        (-0.38, 0.00), (0.38, 0.00), (0.38, 0.12), (0.21, 0.34),
        (0.14, 0.96), (0.09, 1.02), (-0.09, 1.02), (-0.14, 0.96),
        (-0.21, 0.34), (-0.38, 0.12),
    ]
    add_extruded_profile_x(bm, -1.20, 1.20, jersey_prof, mat_idx=SP_CONCRETE, smooth=False)
    # Recessed reflective chevron strip along both upper sloped faces
    for sy in (-0.165, 0.165):
        add_box(bm, (0.0, sy, 0.84), (2.14, 0.032, 0.12), mat_idx=SP_HAZARD_YELLOW, bevel=0.006, bevel_segs=2)
        for rx in (-0.72, 0.0, 0.72):
            add_box(bm, (rx, sy + (0.022 if sy > 0 else -0.022), 0.84), (0.34, 0.022, 0.10), mat_idx=SP_CRIMSON, bevel=0.004)
    # Steel rebar lifting loops embedded in concrete barrier crest
    for lx in (-0.68, 0.68):
        add_tube_curve(bm, [(lx - 0.07, 0.0, 0.98), (lx - 0.06, 0.0, 1.09), (lx + 0.06, 0.0, 1.09), (lx + 0.07, 0.0, 0.98)],
                       radius=0.015, segs=8, mat_idx=SP_RUST_METAL)

    # Hard-shell rounded rolling suitcase #1 (bevel_segs=3, ribbed shell, twin telescoping handle rods & caster wheels!)
    rot1 = radians(10)
    c1 = Vector((-0.66, -0.44, 0.42))
    add_box(bm, c1, (0.52, 0.30, 0.72), rot_euler=(0, 0, rot1), mat_idx=SP_LUGGAGE_NAVY, bevel=0.065, bevel_segs=3)
    for rz in (-0.18, 0.0, 0.18):
        add_box(bm, c1 + Vector((0, 0, rz)), (0.545, 0.325, 0.032), rot_euler=(0, 0, rot1), mat_idx=SP_METAL_DARK, bevel=0.008, bevel_segs=2)
    # Twin telescoping pull rods + curved top handle
    for rx in (-0.10, 0.10):
        off = Vector((rx * cos(rot1), rx * sin(rot1), 0))
        add_cyl(bm, c1 + off + Vector((0, 0, 0.32)), c1 + off + Vector((0, 0, 0.56)), 0.014, 0.014, segs=8, mat_idx=SP_STEEL_BRUSHED)
    add_box(bm, c1 + Vector((0, 0, 0.57)), (0.26, 0.045, 0.042), rot_euler=(0, 0, rot1), mat_idx=SP_METAL_DARK, bevel=0.012, bevel_segs=2)
    for wx in (-0.18, 0.18):
        for wy in (-0.09, 0.09):
            w_off = Vector((wx * cos(rot1) - wy * sin(rot1), wx * sin(rot1) + wy * cos(rot1), -0.38))
            add_cyl(bm, c1 + w_off, c1 + w_off + Vector((0, 0, 0.06)), 0.032, 0.032, segs=10, mat_idx=SP_METAL_DARK)

    # Contoured cylindrical olive tactical duffle bag leaning against front of barrier
    d_base = Vector((0.20, -0.48, 0.24))
    add_cyl(bm, d_base + Vector((-0.38, 0.04, 0)), d_base + Vector((0.38, -0.04, 0)), 0.23, 0.21, segs=16, mat_idx=SP_LUGGAGE_OLIVE)
    for sx in (-0.18, 0.18):
        add_cyl(bm, d_base + Vector((sx - 0.03, -sx * 0.1, 0)), d_base + Vector((sx + 0.03, -sx * 0.1, 0)),
                0.238, 0.238, segs=16, mat_idx=SP_METAL_DARK)

    # Rounded hard-shell suitcase #2 on rear side
    rot2 = radians(-14)
    c2 = Vector((0.82, 0.42, 0.34))
    add_box(bm, c2, (0.56, 0.32, 0.64), rot_euler=(0, 0, rot2), mat_idx=SP_LUGGAGE_NAVY, bevel=0.06, bevel_segs=3)
    add_box(bm, c2 + Vector((0, 0, 0.34)), (0.20, 0.04, 0.05), rot_euler=(0, 0, rot2), mat_idx=SP_METAL_DARK, bevel=0.012, bevel_segs=2)

    # Ribbed Pelican-style yellow emergency equipment case perched atop barrier
    c3 = Vector((0.52, 0.02, 1.12))
    add_box(bm, c3, (0.62, 0.36, 0.22), rot_euler=(0, 0, radians(5)), mat_idx=SP_HAZARD_YELLOW, bevel=0.035, bevel_segs=3)
    add_box(bm, c3 + Vector((0, 0, 0.02)), (0.645, 0.385, 0.032), rot_euler=(0, 0, radians(5)), mat_idx=SP_METAL_DARK, bevel=0.006, bevel_segs=2)

    return finalize_mesh(bm, "Subway_LuggageBarricade",
                         wear_fn=lambda co: (0.45 if co.z < 0.45 else 0.15, 0.48 if co.z < 0.28 else 0.0, 0.0))


def build_maintenance_cart():
    """Detailed yellow hi-rail subway maintenance utility railcar (2.82 x 7.60 x 2.66 m) with contoured cab, cable drum & crane arm."""
    bm = bmesh.new()
    # Twin grounded steel rail bogies
    add_rail_bogie(bm, -2.25, SP_METAL_DARK, SP_STEEL_BRUSHED, SP_RUST_METAL, track_half=0.74, wheel_r=0.38)
    add_rail_bogie(bm,  2.25, SP_METAL_DARK, SP_STEEL_BRUSHED, SP_RUST_METAL, track_half=0.74, wheel_r=0.38)

    # Heavy steel flatbed deck & side structural I-beam skirts + underbody cylindrical air tanks
    add_box(bm, (0.0, 0.0, 0.96), (2.78, 7.45, 0.28), mat_idx=SP_METAL_DARK, bevel=0.035, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 1.12), (2.68, 7.34, 0.08), mat_idx=SP_RUST_METAL, bevel=0.014, bevel_segs=2)
    for sx in (-1.05, 1.05):
        add_cyl(bm, (sx, -0.85, 0.68), (sx, 0.85, 0.68), 0.18, 0.18, segs=14, mat_idx=SP_METAL_DARK)
    # Front & rear heavy yellow/black rail bumpers & couplers
    for sy in (-3.76, 3.76):
        add_box(bm, (0.0, sy, 0.94), (2.74, 0.24, 0.34), mat_idx=SP_HAZARD_YELLOW, bevel=0.03, bevel_segs=2)
        add_box(bm, (0.0, sy + (0.16 if sy > 0 else -0.16), 0.84), (0.46, 0.34, 0.24), mat_idx=SP_METAL_DARK, bevel=0.025, bevel_segs=2)

    # Contoured sloped aerodynamic yellow operator cab (NOT a plain box!)
    cab_prof = [
        (-3.36, 1.12), (-1.06, 1.12), (-1.06, 2.48), (-1.22, 2.58),
        (-2.96, 2.58), (-3.18, 2.42), (-3.38, 1.72), (-3.38, 1.24),
    ]
    add_extruded_profile_x(bm, -1.26, 1.26, cab_prof, mat_idx=SP_HAZARD_YELLOW, smooth=False)
    # Recessed sloped front windshield + rear cab window + recessed side windows & grab bars
    add_box(bm, (0.0, -3.28, 2.08), (2.18, 0.10, 0.68), rot_euler=(radians(-15), 0, 0), mat_idx=SP_METAL_DARK, bevel=0.015, bevel_segs=2)
    add_box(bm, (0.0, -3.32, 2.08), (2.04, 0.06, 0.56), rot_euler=(radians(-15), 0, 0), mat_idx=SP_GLASS_TINT, bevel=0.01, bevel_segs=2)
    add_box(bm, (0.0, -1.06, 2.02), (2.06, 0.08, 0.62), mat_idx=SP_GLASS_TINT, bevel=0.012, bevel_segs=2)
    for sx in (-1.27, 1.27):
        add_box(bm, (sx, -2.14, 2.02), (0.06, 1.56, 0.66), mat_idx=SP_GLASS_TINT, bevel=0.012, bevel_segs=2)
        # External vertical stainless boarding grab rail beside cab door
        gx = sx + (0.08 if sx > 0 else -0.08)
        add_tube_curve(bm, [(sx, -1.24, 1.28), (gx, -1.24, 1.32), (gx, -1.24, 2.18), (sx, -1.24, 2.22)],
                       radius=0.020, segs=8, mat_idx=SP_STEEL_BRUSHED)
    # Front louvered radiator grille + twin hooded round work headlights + caged roof rotary beacon
    for gz in (1.28, 1.38, 1.48):
        add_box(bm, (0.0, -3.39, gz), (1.10, 0.05, 0.04), mat_idx=SP_METAL_DARK, bevel=0.005)
    for sx in (-0.88, 0.88):
        add_cyl(bm, (sx, -3.32, 1.40), (sx, -3.45, 1.40), 0.16, 0.15, segs=16, mat_idx=SP_METAL_DARK)
        add_cyl(bm, (sx, -3.42, 1.40), (sx, -3.48, 1.40), 0.125, 0.115, segs=16, mat_idx=SP_AMBER_EMIT)
    add_cyl(bm, (0.0, -2.10, 2.54), (0.0, -2.10, 2.60), 0.14, 0.13, segs=16, mat_idx=SP_METAL_DARK)
    add_cyl(bm, (0.0, -2.10, 2.59), (0.0, -2.10, 2.76), 0.10, 0.08, segs=16, mat_idx=SP_AMBER_EMIT)

    # Rear flatbed cargo: detailed A-frame high-voltage cable drum + hydraulic folding service crane + tool locker
    add_box(bm, (0.0, 0.45, 1.24), (1.82, 1.50, 0.22), mat_idx=SP_METAL_DARK, bevel=0.018, bevel_segs=2)
    add_cyl(bm, (-0.70, 0.45, 1.84), (0.70, 0.45, 1.84), 0.56, 0.56, segs=22, mat_idx=SP_RUST_METAL)
    for rx in (-0.54, -0.36, -0.18, 0.0, 0.18, 0.36, 0.54):
        add_cyl(bm, (rx - 0.05, 0.45, 1.84), (rx + 0.05, 0.45, 1.84), 0.59, 0.59, segs=22, mat_idx=SP_METAL_DARK)
    for fx in (-0.76, 0.76):
        add_cyl(bm, (fx - 0.055, 0.45, 1.84), (fx + 0.055, 0.45, 1.84), 0.74, 0.74, segs=22, mat_idx=SP_WOOD_SLAT)
        add_cyl(bm, (fx - 0.075, 0.45, 1.84), (fx + 0.075, 0.45, 1.84), 0.16, 0.16, segs=14, mat_idx=SP_METAL_DARK)
    # Articulated hydraulic service crane pedestal & folded orange/yellow boom arm
    add_cyl(bm, (0.76, 2.40, 1.14), (0.76, 2.40, 1.88), 0.20, 0.16, segs=14, mat_idx=SP_HAZARD_YELLOW)
    add_box(bm, (0.76, 2.40, 1.94), (0.28, 0.36, 0.24), mat_idx=SP_METAL_DARK, bevel=0.02, bevel_segs=2)
    add_box(bm, (0.36, 2.40, 2.12), (1.16, 0.20, 0.20), rot_euler=(0, radians(-14), 0), mat_idx=SP_HAZARD_YELLOW, bevel=0.02, bevel_segs=2)
    add_cyl(bm, (0.58, 2.40, 1.54), (0.14, 2.40, 2.04), 0.055, 0.055, segs=10, mat_idx=SP_STEEL_BRUSHED)
    # Heavy beveled brushed-steel equipment locker
    add_box(bm, (-0.56, 2.45, 1.54), (1.28, 1.52, 0.82), mat_idx=SP_STEEL_BRUSHED, bevel=0.03, bevel_segs=2)
    # Curved tubular perimeter flatbed safety rails
    for sx in (-1.28, 1.28):
        add_tube_curve(bm, [(sx, -0.96, 1.12), (sx, -0.96, 1.78), (sx, 3.54, 1.78), (sx, 3.54, 1.12)],
                       radius=0.030, segs=10, mat_idx=SP_STEEL_BRUSHED)
        for py in (0.55, 2.05):
            add_cyl(bm, (sx, py, 1.10), (sx, py, 1.80), 0.026, 0.026, segs=8, mat_idx=SP_METAL_DARK)

    return finalize_mesh(bm, "Subway_MaintenanceCart",
                         wear_fn=lambda co: (0.48 if co.z < 0.95 else 0.16, 0.40 if co.z < 0.45 else 0.0, 0.0))


# =====================================================================
# ATLAS 3 BUILDERS — HERO ARTICULATED METRO TRAIN
# =====================================================================

def build_metro_train_cab():
    """Sculpted aerodynamic hero lead/tail metro cab (3.96 x 15.20 x 3.60 m):
    6-station curved nose loft, recessed wraparound windshield + wipers, twin projector headlights,
    Scharfenberg coupler + hoses, ribbed gangway bellows, louvered HVAC pods & crimson/gold livery.
    Blender -Y = nose front (Unity +Z forward!).
    """
    bm = bmesh.new()
    # Twin grounded heavy metro bogies
    add_rail_bogie(bm, -4.40, MT_METAL_DARK, MT_BODY_STEEL, MT_BOGIE_RUST, track_half=0.74, wheel_r=0.40)
    add_rail_bogie(bm,  4.40, MT_METAL_DARK, MT_BODY_STEEL, MT_BOGIE_RUST, track_half=0.74, wheel_r=0.40)

    # Undercarriage chassis frame, battery skirts & cylindrical compressed-air reservoirs
    add_box(bm, (0.0, 0.20, 0.88), (3.44, 13.80, 0.38), mat_idx=MT_METAL_DARK, bevel=0.04, bevel_segs=2)
    for sx in (-1.74, 1.74):
        add_box(bm, (sx, 0.0, 0.78), (0.30, 5.10, 0.42), mat_idx=MT_METAL_DARK, bevel=0.03, bevel_segs=2)
    for sx in (-1.10, 1.10):
        add_cyl(bm, (sx, -1.50, 0.64), (sx, 1.50, 0.64), 0.17, 0.17, segs=14, mat_idx=MT_BOGIE_RUST)

    # Smooth 6-station aerodynamic curved subway body loft along Y (nose -7.56 -> rear gangway +7.38)
    body_prof = [
        (-7.56, 1.48, 1.06, 1.72, 0.86),
        (-7.38, 1.74, 0.98, 2.18, 0.84),
        (-7.04, 1.90, 0.94, 2.94, 0.80),
        (-6.54, 1.96, 0.92, 3.28, 0.74),
        (-5.90, 1.97, 0.92, 3.38, 0.70),
        ( 7.38, 1.97, 0.92, 3.38, 0.70),
    ]
    secs = []
    for y, hw, zb, zt, rn in body_prof:
        h = zt - zb
        secs.append([
            (-hw * 0.86, y, zb), (hw * 0.86, y, zb),
            (hw * 0.98, y, zb + h * 0.12), (hw, y, zb + h * 0.32),
            (hw, y, zt - h * 0.22), (hw * 0.93, y, zt - h * 0.08),
            (hw * rn, y, zt), (-hw * rn, y, zt),
            (-hw * 0.93, y, zt - h * 0.08), (-hw, y, zt - h * 0.22),
            (-hw, y, zb + h * 0.32), (-hw * 0.98, y, zb + h * 0.12),
        ])
    add_loft(bm, secs, mat_idx=MT_BODY_STEEL, cap_start=True, cap_end=True, smooth=True)

    # Slate upper window band, crimson/gold transit livery, drip rails & rounded-bevel panoramic windows
    for sx in (-1, 1):
        add_box(bm, (sx * 1.965, 0.65, 2.38), (0.04, 13.20, 0.98), mat_idx=MT_BODY_SLATE, bevel=0.012, bevel_segs=2)
        add_box(bm, (sx * 1.978, 0.65, 1.66), (0.04, 13.32, 0.28), mat_idx=MT_CRIMSON_LIVERY, bevel=0.01, bevel_segs=2)
        add_box(bm, (sx * 1.988, 0.65, 1.46), (0.035, 13.32, 0.08), mat_idx=MT_GOLD_STRIPE, bevel=0.005, bevel_segs=2)
        # Exterior stainless rain gutter rail above windows
        add_cyl(bm, (sx * 1.93, -5.80, 2.94), (sx * 1.93, 7.25, 2.94), 0.025, 0.025, segs=8, mat_idx=MT_BODY_STEEL)
        for wy in (-4.4, -2.0, 0.4, 2.8, 5.2):
            add_box(bm, (sx * 1.986, wy, 2.40), (0.045, 1.88, 0.90), mat_idx=MT_RUBBER_SEAL, bevel=0.04, bevel_segs=3)
            add_box(bm, (sx * 2.005, wy, 2.40), (0.035, 1.74, 0.78), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
        for dy in (-5.75, 6.45):
            add_box(bm, (sx * 1.986, dy, 2.10), (0.05, 0.98, 1.98), mat_idx=MT_BODY_SLATE, bevel=0.02, bevel_segs=2)
            add_box(bm, (sx * 2.012, dy, 2.42), (0.035, 0.68, 0.88), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
        # External cab rear-view side mirrors on curved brackets
        mx = sx * 2.10
        add_tube_curve(bm, [(sx * 1.90, -6.25, 2.38), (mx, -6.38, 2.38), (mx, -6.38, 2.08)], radius=0.018, segs=8, mat_idx=MT_METAL_DARK)
        add_box(bm, (mx, -6.40, 2.22), (0.06, 0.14, 0.34), mat_idx=MT_METAL_DARK, bevel=0.018, bevel_segs=2)

    # Sloped wraparound front windshield proud of aerodynamic nose cowl with rubber gasket, wipers & destination marquee
    add_box(bm, (0.0, -7.24, 2.40), (3.16, 0.18, 0.96), rot_euler=(radians(-25), 0, 0), mat_idx=MT_RUBBER_SEAL, bevel=0.04, bevel_segs=3)
    add_box(bm, (0.0, -7.31, 2.40), (2.96, 0.10, 0.80), rot_euler=(radians(-25), 0, 0), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
    # Twin windshield wipers
    for wx in (-0.75, 0.75):
        add_cyl(bm, (wx, -7.46, 2.00), (wx + 0.32, -7.26, 2.52), 0.015, 0.013, segs=6, mat_idx=MT_METAL_DARK)
    # Illuminated destination header bezel
    add_box(bm, (0.0, -6.96, 3.04), (2.48, 0.18, 0.30), rot_euler=(radians(-20), 0, 0), mat_idx=MT_METAL_DARK, bevel=0.028, bevel_segs=2)
    add_box(bm, (0.0, -7.06, 3.03), (2.18, 0.06, 0.20), rot_euler=(radians(-20), 0, 0), mat_idx=MT_DEST_AMBER_EMIT, bevel=0.008, bevel_segs=2)
    # Front crimson nose fascia, sculpted twin circular projector headlights & red marker lamps
    add_box(bm, (0.0, -7.45, 1.62), (3.32, 0.16, 0.30), mat_idx=MT_CRIMSON_LIVERY, bevel=0.03, bevel_segs=2)
    for sx in (-1.16, 1.16):
        add_box(bm, (sx, -7.52, 1.44), (0.62, 0.14, 0.26), mat_idx=MT_METAL_DARK, bevel=0.03, bevel_segs=2)
        for lx_off in (-0.14, 0.14):
            add_cyl(bm, (sx + lx_off, -7.54, 1.44), (sx + lx_off, -7.62, 1.44), 0.095, 0.088, segs=16, mat_idx=MT_HEADLIGHT_EMIT)
        add_cyl(bm, (sx * 0.96, -7.04, 2.98), (sx * 0.96, -7.14, 2.98), 0.075, 0.070, segs=14, mat_idx=MT_TAILLIGHT_EMIT)
        add_box(bm, (sx * 1.12, -7.56, 1.18), (0.34, 0.08, 0.10), mat_idx=MT_TAILLIGHT_EMIT, bevel=0.015, bevel_segs=2)
    # Heavy ribbed anti-climber bumper, sloped cowcatcher skirt & detailed Scharfenberg automatic coupler + brake hose
    add_box(bm, (0.0, -7.58, 0.96), (3.44, 0.28, 0.28), mat_idx=MT_METAL_DARK, bevel=0.04, bevel_segs=2)
    add_box(bm, (0.0, -7.46, 0.66), (3.16, 0.26, 0.32), rot_euler=(radians(24), 0, 0), mat_idx=MT_METAL_DARK, bevel=0.03, bevel_segs=2)
    add_cyl(bm, (0.0, -7.45, 0.78), (0.0, -7.86, 0.78), 0.12, 0.12, segs=12, mat_idx=MT_BOGIE_RUST)
    add_box(bm, (0.0, -7.90, 0.78), (0.48, 0.26, 0.28), mat_idx=MT_METAL_DARK, bevel=0.035, bevel_segs=2)
    add_tube_curve(bm, [(-0.42, -7.58, 0.86), (-0.38, -7.74, 0.62), (-0.18, -7.82, 0.72)], radius=0.025, segs=8, mat_idx=MT_RUBBER_SEAL)
    add_tube_curve(bm, [( 0.42, -7.58, 0.86), ( 0.38, -7.74, 0.62), ( 0.18, -7.82, 0.72)], radius=0.025, segs=8, mat_idx=MT_RUBBER_SEAL)

    # Ribbed multi-fold rear inter-car accordion rubber gangway bellows (solid core bridges bulkhead through all 3 ribs!)
    add_box(bm, (0.0, 7.49, 2.08), (2.26, 0.30, 2.04), mat_idx=MT_RUBBER_SEAL, bevel=0.02, bevel_segs=2)
    for gy in (7.40, 7.50, 7.60):
        add_box(bm, (0.0, gy, 2.08), (2.42, 0.085, 2.18), mat_idx=MT_RUBBER_SEAL, bevel=0.022, bevel_segs=2)
    # Streamlined beveled rooftop HVAC air conditioning shrouds with recessed louver grilles + rotary amber beacon
    for hy in (-2.4, 3.2):
        add_box(bm, (0.0, hy, 3.45), (2.36, 3.42, 0.28), mat_idx=MT_BODY_SLATE, bevel=0.07, bevel_segs=3)
        for lx in (-0.82, 0.82):
            add_box(bm, (lx, hy, 3.59), (0.48, 2.60, 0.03), mat_idx=MT_METAL_DARK, bevel=0.008, bevel_segs=2)
    add_cyl(bm, (0.0, -5.85, 3.34), (0.0, -5.85, 3.42), 0.17, 0.16, segs=16, mat_idx=MT_METAL_DARK)
    add_cyl(bm, (0.0, -5.85, 3.41), (0.0, -5.85, 3.62), 0.13, 0.105, segs=16, mat_idx=MT_DEST_AMBER_EMIT)

    return finalize_mesh(bm, "Metro_TrainCab_Hero",
                         wear_fn=lambda co: (0.45 if co.z < 1.15 else 0.10, 0.22 if co.z < 0.75 else 0.0, 0.0))


def build_metro_train_car():
    """HOLLOW WALKABLE hero evacuation metro passenger car (3.96 x 14.80 x 3.60 m).
    Matches cab curved roof silhouette, contoured passenger benches, overhead grab rails & hanging straps,
    rounded recessed windows, ribbed accordion gangways & 2.76 m open platform boarding doorway on Blender +X (Unity -X).
    """
    bm = bmesh.new()
    # Twin grounded heavy metro bogies
    add_rail_bogie(bm, -4.40, MT_METAL_DARK, MT_BODY_STEEL, MT_BOGIE_RUST, track_half=0.74, wheel_r=0.40)
    add_rail_bogie(bm,  4.40, MT_METAL_DARK, MT_BODY_STEEL, MT_BOGIE_RUST, track_half=0.74, wheel_r=0.40)

    # Undercarriage structural floor slab + non-slip interior floor tread + underbody equipment & air tanks
    add_box(bm, (0.0, 0.0, 0.885), (3.94, 14.76, 0.33), mat_idx=MT_METAL_DARK, bevel=0.03, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 1.06), (3.70, 14.48, 0.04), mat_idx=MT_FLOOR_TREAD)
    for sx in (-1.76, 1.76):
        add_box(bm, (sx, 0.0, 0.68), (0.30, 4.90, 0.36), mat_idx=MT_METAL_DARK, bevel=0.03, bevel_segs=2)
    for sx in (-1.05, 1.05):
        add_cyl(bm, (sx, -1.60, 0.62), (sx, 1.60, 0.62), 0.16, 0.16, segs=14, mat_idx=MT_BOGIE_RUST)

    # Curved aerodynamic crown roof (Z = 3.16..3.42, matching cab profile!) + glowing ceiling coves + streamlined HVAC
    roof_prof = [
        (-1.97, 3.16), (1.97, 3.16), (1.94, 3.24), (1.82, 3.33),
        (1.38, 3.41), (-1.38, 3.41), (-1.82, 3.33), (-1.94, 3.24),
    ]
    r0 = [(x, -7.38, z) for (x, z) in roof_prof]
    r1 = [(x,  7.38, z) for (x, z) in roof_prof]
    add_loft(bm, [r0, r1], mat_idx=MT_BODY_STEEL, cap_start=True, cap_end=True, smooth=True)
    for lx in (-0.92, 0.92):
        add_box(bm, (lx, 0.0, 3.135), (0.38, 13.80, 0.06), mat_idx=MT_INTERIOR_EMIT, bevel=0.012, bevel_segs=2)
    for hy in (-3.2, 3.2):
        add_box(bm, (0.0, hy, 3.49), (2.38, 3.50, 0.24), mat_idx=MT_BODY_SLATE, bevel=0.07, bevel_segs=3)
        for lx in (-0.82, 0.82):
            add_box(bm, (lx, hy, 3.61), (0.48, 2.70, 0.03), mat_idx=MT_METAL_DARK, bevel=0.008, bevel_segs=2)

    # Front & rear end bulkheads + ribbed multi-fold rubber accordion gangways (solid core bridges all 3 ribs!)
    for sy in (-7.26, 7.26):
        add_box(bm, (0.0, sy, 2.12), (3.68, 0.22, 2.20), mat_idx=MT_BODY_STEEL, bevel=0.02, bevel_segs=2)
        add_box(bm, (0.0, sy + (0.20 if sy > 0 else -0.20), 2.08), (2.26, 0.30, 2.02), mat_idx=MT_RUBBER_SEAL, bevel=0.02, bevel_segs=2)
        for fold in (0.12, 0.21, 0.30):
            fy = sy + (fold if sy > 0 else -fold)
            add_box(bm, (0.0, fy, 2.08), (2.42, 0.075, 2.16), mat_idx=MT_RUBBER_SEAL, bevel=0.02, bevel_segs=2)
        in_y = sy - (0.12 if sy > 0 else -0.12)
        add_box(bm, (0.0, in_y, 2.06), (1.38, 0.055, 1.94), mat_idx=MT_INTERIOR_PANEL, bevel=0.012, bevel_segs=2)
        add_box(bm, (0.0, in_y - (0.035 if sy > 0 else -0.035), 2.36), (0.72, 0.03, 0.88), mat_idx=MT_GLASS_DARK, bevel=0.015, bevel_segs=2)

    # FAR WALL (-X in Blender -> +X in Unity): solid wall with rounded-gasket panoramic windows & contoured seats
    add_box(bm, (-1.88, 0.0, 2.115), (0.18, 14.40, 2.17), mat_idx=MT_BODY_STEEL)
    add_box(bm, (-1.78, 0.0, 2.115), (0.05, 14.16, 2.04), mat_idx=MT_INTERIOR_PANEL)
    add_box(bm, (-1.98, 0.0, 1.66), (0.04, 14.30, 0.28), mat_idx=MT_CRIMSON_LIVERY, bevel=0.008, bevel_segs=2)
    add_box(bm, (-1.99, 0.0, 1.46), (0.035, 14.30, 0.08), mat_idx=MT_GOLD_STRIPE, bevel=0.005, bevel_segs=2)
    add_cyl(bm, (-1.94, -7.15, 2.94), (-1.94, 7.15, 2.94), 0.024, 0.024, segs=8, mat_idx=MT_BODY_STEEL)
    for wy in (-5.0, -2.5, 0.0, 2.5, 5.0):
        add_box(bm, (-1.986, wy, 2.40), (0.045, 2.00, 0.90), mat_idx=MT_RUBBER_SEAL, bevel=0.04, bevel_segs=3)
        add_box(bm, (-2.005, wy, 2.40), (0.035, 1.86, 0.78), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
        add_box(bm, (-1.75, wy, 2.40), (0.04, 1.92, 0.84), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
    # Contoured ergonomic metro passenger benches along far wall with stainless divider armrests
    for by in (-4.4, 0.0, 4.4):
        add_box(bm, (-1.50, by, 1.48), (0.50, 3.60, 0.11), mat_idx=MT_SEAT_BLUE, bevel=0.035, bevel_segs=3)
        add_box(bm, (-1.69, by, 1.79), (0.12, 3.60, 0.56), rot_euler=(0, radians(6), 0), mat_idx=MT_SEAT_BLUE, bevel=0.035, bevel_segs=3)
        for leg_y in (by - 1.55, by, by + 1.55):
            add_box(bm, (-1.48, leg_y, 1.26), (0.44, 0.08, 0.40), mat_idx=MT_METAL_DARK, bevel=0.012, bevel_segs=2)
        for end_y in (by - 1.78, by + 1.78):
            add_tube_curve(bm, [(-1.72, end_y, 1.52), (-1.28, end_y, 1.52), (-1.28, end_y, 1.92), (-1.72, end_y, 1.92)],
                           radius=0.020, segs=8, mat_idx=MT_BODY_STEEL)

    # PLATFORM SIDE WALL (+X in Blender -> -X in Unity, leaving 2.76 m open boarding doorway centered at Y = 0)
    for wy_c in (-4.28, 4.28):
        add_box(bm, (1.88, wy_c, 2.115), (0.18, 5.80, 2.17), mat_idx=MT_BODY_STEEL)
        add_box(bm, (1.78, wy_c, 2.115), (0.05, 5.66, 2.04), mat_idx=MT_INTERIOR_PANEL)
        add_box(bm, (1.98, wy_c, 1.66), (0.04, 5.74, 0.28), mat_idx=MT_CRIMSON_LIVERY, bevel=0.008, bevel_segs=2)
        add_box(bm, (1.99, wy_c, 1.46), (0.035, 5.74, 0.08), mat_idx=MT_GOLD_STRIPE, bevel=0.005, bevel_segs=2)
        for win_off in (-1.45, 1.45):
            add_box(bm, (1.986, wy_c + win_off, 2.40), (0.045, 2.14, 0.90), mat_idx=MT_RUBBER_SEAL, bevel=0.04, bevel_segs=3)
            add_box(bm, (2.005, wy_c + win_off, 2.40), (0.035, 2.00, 0.78), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
            add_box(bm, (1.75, wy_c + win_off, 2.40), (0.04, 2.04, 0.84), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
        add_box(bm, (1.50, wy_c, 1.48), (0.50, 4.40, 0.11), mat_idx=MT_SEAT_BLUE, bevel=0.035, bevel_segs=3)
        add_box(bm, (1.69, wy_c, 1.79), (0.12, 4.40, 0.56), rot_euler=(0, radians(-6), 0), mat_idx=MT_SEAT_BLUE, bevel=0.035, bevel_segs=3)
        for leg_y in (wy_c - 1.85, wy_c, wy_c + 1.85):
            add_box(bm, (1.48, leg_y, 1.26), (0.44, 0.08, 0.40), mat_idx=MT_METAL_DARK, bevel=0.012, bevel_segs=2)
        for end_y in (wy_c - 2.18, wy_c + 2.18):
            add_tube_curve(bm, [(1.72, end_y, 1.52), (1.28, end_y, 1.52), (1.28, end_y, 1.92), (1.72, end_y, 1.92)],
                           radius=0.020, segs=8, mat_idx=MT_BODY_STEEL)

    # Streamlined stainless doorway surround, top sliding door pocket track & backlit yellow boarding sill
    for dy in (-1.38, 1.38):
        add_box(bm, (1.88, dy, 2.10), (0.20, 0.12, 2.06), mat_idx=MT_METAL_DARK, bevel=0.018, bevel_segs=2)
    add_box(bm, (1.88, 0.0, 3.14), (0.22, 2.86, 0.12), mat_idx=MT_METAL_DARK, bevel=0.018, bevel_segs=2)
    add_box(bm, (2.01, 0.0, 3.16), (0.06, 5.40, 0.09), mat_idx=MT_METAL_DARK, bevel=0.012, bevel_segs=2)
    add_box(bm, (1.995, 0.0, 3.12), (0.06, 2.40, 0.08), mat_idx=MT_DEST_AMBER_EMIT, bevel=0.008, bevel_segs=2)
    add_box(bm, (1.82, 0.0, 1.084), (0.30, 2.66, 0.024), mat_idx=MT_GOLD_STRIPE, bevel=0.004)

    # Interior twin longitudinal overhead stainless grab-rails & vertical stanchions (safely clear of doorway!)
    for gx in (-1.15, 1.15):
        add_cyl(bm, (gx, -6.80, 2.86), (gx, 6.80, 2.86), 0.020, 0.020, segs=10, mat_idx=MT_BODY_STEEL)
        for hy in (-5.6, -2.8, 0.0, 2.8, 5.6):
            add_cyl(bm, (gx, hy, 2.86), (gx, hy, 3.17), 0.018, 0.018, segs=8, mat_idx=MT_METAL_DARK)
    for py in (-3.80, 3.80):
        add_cyl(bm, (-0.15, py, 1.05), (-0.15, py, 3.18), 0.026, 0.026, segs=12, mat_idx=MT_BODY_STEEL)

    return finalize_mesh(bm, "Metro_TrainCar_Hero",
                         wear_fn=lambda co: (0.40 if co.z < 1.1 else 0.08, 0.20 if co.z < 0.7 else 0.0, 0.0))


def build_metro_train_door(name, side_sign):
    """Detailed beveled animable metro sliding door leaf (0.12 x 1.38 x 2.14 m) with rounded window,
    double rubber meeting gasket, exterior pull pocket & interior safety handle.
    """
    bm = bmesh.new()
    # Main brushed steel door panel with rounded perimeter bevels
    add_box(bm, (0.0, 0.0, 1.07), (0.10, 1.36, 2.08), mat_idx=MT_BODY_STEEL, bevel=0.022, bevel_segs=2)
    # Recessed rounded panoramic door window + dark rubber gasket bezel
    add_box(bm, (0.0, 0.0, 1.44), (0.125, 0.94, 1.00), mat_idx=MT_RUBBER_SEAL, bevel=0.04, bevel_segs=3)
    add_box(bm, (0.0, 0.0, 1.44), (0.142, 0.80, 0.86), mat_idx=MT_GLASS_DARK, bevel=0.025, bevel_segs=2)
    # Exterior (+X in Blender -> -X platform side in Unity) crimson/gold transit livery matching car seamlessly
    add_box(bm, (0.056, 0.0, 0.63), (0.028, 1.32, 0.28), mat_idx=MT_CRIMSON_LIVERY, bevel=0.008, bevel_segs=2)
    add_box(bm, (0.062, 0.0, 0.43), (0.024, 1.32, 0.08), mat_idx=MT_GOLD_STRIPE, bevel=0.005, bevel_segs=2)
    # Exterior brushed emergency door-release pull pocket & interior stainless vertical grab bar
    add_box(bm, (0.058, side_sign * 0.48, 1.06), (0.028, 0.14, 0.22), mat_idx=MT_METAL_DARK, bevel=0.008, bevel_segs=2)
    add_tube_curve(bm, [(-0.04, side_sign * 0.46, 0.90), (-0.095, side_sign * 0.46, 0.94),
                        (-0.095, side_sign * 0.46, 1.32), (-0.04, side_sign * 0.46, 1.36)],
                   radius=0.016, segs=8, mat_idx=MT_BODY_STEEL)
    # Thick ribbed rubber center meeting edge seal bumper
    add_box(bm, (0.0, side_sign * 0.695, 1.07), (0.118, 0.06, 2.04), mat_idx=MT_RUBBER_SEAL, bevel=0.018, bevel_segs=2)
    # Top rolling hanger track bar & bottom steel runner guide
    add_box(bm, (0.0, 0.0, 2.115), (0.125, 1.34, 0.05), mat_idx=MT_METAL_DARK, bevel=0.01, bevel_segs=2)
    add_box(bm, (0.0, 0.0, 0.0225), (0.125, 1.34, 0.045), mat_idx=MT_METAL_DARK, bevel=0.01, bevel_segs=2)

    return finalize_mesh(bm, name,
                         wear_fn=lambda co: (0.28 if co.z < 0.35 else 0.06, 0.15 if co.z < 0.18 else 0.0, 0.0))


# =====================================================================
# PROCEDURAL MATERIALS & CYCLES BAKING (HIGH-DETAIL PBR)
# =====================================================================

def make_proc_mat(name, rgb, metallic, roughness, scale=6.0, grunge=0.22, bump=0.20,
                  emit=None, emit_s=0.0, tile_brick=False, brushed=False, concrete_streaks=False, wood=False, tread=False):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Directional vector mapping for brushed steel, wood grain or concrete vertical water streaks
    vec_out = tc.outputs["Object"]
    if brushed or wood or concrete_streaks:
        mp = nt.nodes.new("ShaderNodeMapping")
        if brushed:
            mp.inputs["Scale"].default_value = (1.5, 14.0, 1.5)
        elif wood:
            mp.inputs["Scale"].default_value = (1.2, 10.0, 10.0)
        elif concrete_streaks:
            mp.inputs["Scale"].default_value = (2.4, 2.4, 0.42)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        vec_out = mp.outputs["Vector"]

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = 10.0
    n1.inputs["Roughness"].default_value = 0.68
    nt.links.new(vec_out, n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = scale * 6.5
    n2.inputs["Detail"].default_value = 8.0
    n2.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*[max(0.01, c * (1 - grunge)) for c in rgb], 1.0)
    mix.inputs["B"].default_value = (*[min(0.95, c * (1 + grunge * 0.58)) for c in rgb], 1.0)
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])

    color_src = mix.outputs["Result"]
    height_src = n2.outputs["Fac"]

    if tile_brick:
        # Triplanar-projected subway ceramic tile mortar lines: U = X + Y, V = Z so BOTH X- and Y-facing walls get crisp tiles!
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
        bk.offset = 0.5
        bk.inputs["Scale"].default_value = 2.6
        bk.inputs["Mortar Size"].default_value = 0.022
        bk.inputs["Mortar Smooth"].default_value = 0.18
        bk.inputs["Brick Width"].default_value = 0.62
        bk.inputs["Row Height"].default_value = 0.28
        bk.inputs["Color1"].default_value = (*rgb, 1.0)
        bk.inputs["Color2"].default_value = (*[max(0.02, c * 0.88) for c in rgb], 1.0)
        bk.inputs["Mortar"].default_value = (0.14, 0.15, 0.14, 1.0)
        nt.links.new(comb.outputs["Vector"], bk.inputs["Vector"])

        mix_tile = nt.nodes.new("ShaderNodeMix")
        mix_tile.data_type = "RGBA"
        mix_tile.blend_type = "MULTIPLY"
        mix_tile.inputs["Factor"].default_value = 0.65
        nt.links.new(bk.outputs["Color"], mix_tile.inputs["A"])
        nt.links.new(mix.outputs["Result"], mix_tile.inputs["B"])
        color_src = mix_tile.outputs["Result"]
        height_src = bk.outputs["Fac"]
    elif tread:
        # Crisp ribbed/corrugated metal or anti-slip floor tread pattern
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "DIAGONAL"
        wv.inputs["Scale"].default_value = 18.0
        wv.inputs["Distortion"].default_value = 0.2
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        height_src = wv.outputs["Fac"]
    elif concrete_streaks:
        # Fine Voronoi concrete aggregate micro-pitting mixed with damp noise
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 24.0
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        mix_h = nt.nodes.new("ShaderNodeMath")
        mix_h.operation = "MULTIPLY_ADD"
        mix_h.inputs[1].default_value = 0.55
        nt.links.new(vor.outputs["Distance"], mix_h.inputs[0])
        nt.links.new(n2.outputs["Fac"], mix_h.inputs[2])
        height_src = mix_h.outputs["Value"]

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 14
    ao.inputs["Distance"].default_value = 0.58
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.44
    nt.links.new(color_src, mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.06, roughness - 0.16)
    mr.inputs["To Max"].default_value = min(0.96, roughness + 0.16)
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metallic

    if bump > 0:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.014
        nt.links.new(height_src, b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

    if emit and emit_s > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s

    mat.diffuse_color = (*rgb, 1.0)
    return mat


def create_arch_materials():
    return [
        make_proc_mat("SA_ConcreteDark", (0.19, 0.21, 0.23), 0.0, 0.84, 4.5, 0.30, 0.42, concrete_streaks=True),
        make_proc_mat("SA_ConcreteMid", (0.34, 0.36, 0.37), 0.0, 0.80, 5.0, 0.28, 0.38, concrete_streaks=True),
        make_proc_mat("SA_TileCream", (0.65, 0.63, 0.57), 0.04, 0.32, 4.0, 0.18, 0.32, tile_brick=True),
        make_proc_mat("SA_CrimsonStripe", (0.52, 0.10, 0.10), 0.08, 0.36, 5.0, 0.18, 0.16),
        make_proc_mat("SA_SteelDark", (0.13, 0.15, 0.17), 0.86, 0.42, 5.5, 0.24, 0.24, brushed=True),
        make_proc_mat("SA_SteelGalv", (0.50, 0.52, 0.54), 0.88, 0.30, 6.0, 0.22, 0.20, brushed=True),
        make_proc_mat("SA_HazardYellow", (0.78, 0.55, 0.08), 0.06, 0.44, 5.0, 0.22, 0.18),
        make_proc_mat("SA_RustIron", (0.28, 0.16, 0.11), 0.68, 0.62, 7.0, 0.32, 0.36),
        make_proc_mat("SA_BallastGravel", (0.15, 0.145, 0.14), 0.0, 0.92, 12.0, 0.36, 0.52, concrete_streaks=True),
        make_proc_mat("SA_WoodSleeper", (0.21, 0.16, 0.12), 0.0, 0.84, 7.5, 0.28, 0.38, wood=True),
        make_proc_mat("SA_FluorEmit", (0.86, 0.96, 0.98), 0.0, 0.14, 3.0, 0.04, 0.03, emit=(0.82, 0.95, 1.0), emit_s=4.8),
        make_proc_mat("SA_AmberEmit", (0.98, 0.64, 0.14), 0.0, 0.16, 3.0, 0.04, 0.03, emit=(1.0, 0.64, 0.14), emit_s=5.2),
        make_proc_mat("SA_ShutterCorr", (0.24, 0.26, 0.28), 0.78, 0.46, 6.0, 0.26, 0.34, tread=True),
    ]


def create_prop_materials():
    return [
        make_proc_mat("SP_MetalDark", (0.13, 0.145, 0.165), 0.84, 0.42, 5.5, 0.24, 0.22, brushed=True),
        make_proc_mat("SP_SteelBrushed", (0.54, 0.56, 0.58), 0.90, 0.26, 6.5, 0.22, 0.18, brushed=True),
        make_proc_mat("SP_TileCream", (0.64, 0.62, 0.56), 0.04, 0.34, 4.5, 0.18, 0.30, tile_brick=True),
        make_proc_mat("SP_Crimson", (0.56, 0.10, 0.10), 0.10, 0.38, 5.0, 0.20, 0.16),
        make_proc_mat("SP_HazardYellow", (0.78, 0.53, 0.08), 0.08, 0.42, 5.0, 0.24, 0.20),
        make_proc_mat("SP_Concrete", (0.35, 0.36, 0.35), 0.0, 0.86, 5.5, 0.30, 0.42, concrete_streaks=True),
        make_proc_mat("SP_GlassTint", (0.04, 0.08, 0.11), 0.14, 0.10, 3.0, 0.08, 0.04),
        make_proc_mat("SP_WoodSlat", (0.34, 0.22, 0.14), 0.0, 0.60, 6.5, 0.26, 0.32, wood=True),
        make_proc_mat("SP_LuggageNavy", (0.11, 0.18, 0.28), 0.06, 0.48, 5.5, 0.22, 0.20),
        make_proc_mat("SP_LuggageOlive", (0.20, 0.25, 0.17), 0.04, 0.64, 6.0, 0.26, 0.26),
        make_proc_mat("SP_RustMetal", (0.29, 0.17, 0.11), 0.66, 0.62, 6.5, 0.30, 0.34),
        make_proc_mat("SP_AmberEmit", (0.98, 0.64, 0.14), 0.0, 0.16, 3.5, 0.05, 0.04, emit=(1.0, 0.65, 0.14), emit_s=5.0),
        make_proc_mat("SP_CyanEmit", (0.24, 0.82, 0.92), 0.0, 0.16, 3.5, 0.05, 0.04, emit=(0.24, 0.86, 0.96), emit_s=4.4),
        make_proc_mat("SP_RedEmit", (0.94, 0.16, 0.12), 0.0, 0.18, 3.5, 0.05, 0.04, emit=(0.98, 0.18, 0.14), emit_s=4.5),
    ]


def create_train_materials():
    return [
        make_proc_mat("MT_BodySteel", (0.58, 0.60, 0.62), 0.86, 0.26, 5.5, 0.20, 0.16, brushed=True),
        make_proc_mat("MT_BodySlate", (0.14, 0.18, 0.23), 0.38, 0.34, 4.5, 0.20, 0.16),
        make_proc_mat("MT_CrimsonLivery", (0.58, 0.09, 0.09), 0.14, 0.34, 4.5, 0.18, 0.14),
        make_proc_mat("MT_GoldStripe", (0.84, 0.64, 0.14), 0.24, 0.36, 5.0, 0.16, 0.12),
        make_proc_mat("MT_MetalDark", (0.11, 0.12, 0.14), 0.86, 0.44, 5.5, 0.24, 0.22, brushed=True),
        make_proc_mat("MT_BogieRust", (0.26, 0.15, 0.11), 0.70, 0.62, 7.0, 0.32, 0.34),
        make_proc_mat("MT_GlassDark", (0.04, 0.07, 0.10), 0.16, 0.08, 3.0, 0.06, 0.03),
        make_proc_mat("MT_RubberSeal", (0.06, 0.06, 0.065), 0.0, 0.84, 8.0, 0.16, 0.24),
        make_proc_mat("MT_FloorTread", (0.22, 0.24, 0.26), 0.10, 0.68, 9.0, 0.24, 0.36, tread=True),
        make_proc_mat("MT_SeatBlue", (0.13, 0.23, 0.36), 0.04, 0.50, 5.5, 0.20, 0.18),
        make_proc_mat("MT_InteriorPanel", (0.70, 0.71, 0.68), 0.06, 0.40, 4.5, 0.16, 0.14),
        make_proc_mat("MT_HeadlightEmit", (0.98, 0.96, 0.88), 0.0, 0.12, 3.0, 0.03, 0.02, emit=(1.0, 0.96, 0.86), emit_s=7.0),
        make_proc_mat("MT_TaillightEmit", (0.96, 0.12, 0.10), 0.0, 0.14, 3.0, 0.03, 0.02, emit=(1.0, 0.14, 0.10), emit_s=6.0),
        make_proc_mat("MT_InteriorEmit", (0.95, 0.92, 0.82), 0.0, 0.16, 3.0, 0.04, 0.02, emit=(0.98, 0.94, 0.82), emit_s=4.5),
        make_proc_mat("MT_DestAmberEmit", (0.98, 0.68, 0.16), 0.0, 0.16, 3.0, 0.04, 0.03, emit=(1.0, 0.68, 0.16), emit_s=5.5),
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

    world = bpy.data.worlds.new("SubwayBeautyWorld")
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.09, 0.11, 0.14, 1.0)
        bg.inputs["Strength"].default_value = 1.2
    scene.world = world

    key_data = bpy.data.lights.new("KeySun", type="SUN")
    key_data.energy = 3.2
    key_data.color = (0.94, 0.96, 1.0)
    key = bpy.data.objects.new("KeySun", key_data)
    key.rotation_euler = Euler((radians(48), 0, radians(38)), "XYZ")
    scene.collection.objects.link(key)

    cam_data = bpy.data.cameras.new("SubwayCam")
    cam_data.lens = lens
    cam = bpy.data.objects.new("SubwayCam", cam_data)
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
    scene.name = "SubwayMetro_Kit"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = "AgX"

    arch_mats = create_arch_materials()
    prop_mats = create_prop_materials()
    train_mats = create_train_materials()

    arch_specs = [
        ("Subway_StairEntry_Hero", build_stair_entry_hero, (-24.0, 22.0, 0.0)),
        ("Subway_StationVault", build_station_vault, (-6.0, 22.0, 0.0)),
        ("Subway_TunnelArch", build_tunnel_arch, (12.0, 22.0, 0.0)),
        ("Subway_WallTiled", build_wall_tiled, (25.0, 22.0, 0.0)),
        ("Subway_PlatformTrack", build_platform_track, (36.5, 22.0, 0.0)),
        ("Subway_ColumnTiled", build_column_tiled, (43.0, 22.0, 0.0)),
        ("Subway_SecurityGateFrame", build_security_gate_frame, (49.0, 22.0, 0.0)),
        ("Subway_SecurityGateLeaf", build_security_gate_leaf, (56.0, 22.0, 0.0)),
    ]

    prop_specs = [
        ("Subway_TicketBooth", build_ticket_booth, (-14.0, 0.0, 0.0)),
        ("Subway_TurnstileBank", build_turnstile_bank, (-7.0, 0.0, 0.0)),
        ("Subway_StationBench", build_station_bench, (-2.0, 0.0, 0.0)),
        ("Subway_PowerConsole", build_power_console, (2.0, 0.0, 0.0)),
        ("Subway_LuggageBarricade", build_luggage_barricade, (6.0, 0.0, 0.0)),
        ("Subway_MaintenanceCart", build_maintenance_cart, (11.5, 0.0, 0.0)),
    ]

    train_specs = [
        ("Metro_TrainCab_Hero", build_metro_train_cab, (-4.0, -18.0, 0.0)),
        ("Metro_TrainCar_Hero", build_metro_train_car, (3.0, -18.0, 0.0)),
        ("Metro_TrainDoor_Left", lambda: build_metro_train_door("Metro_TrainDoor_Left", 1), (8.0, -16.8, 0.0)),
        ("Metro_TrainDoor_Right", lambda: build_metro_train_door("Metro_TrainDoor_Right", -1), (8.0, -19.2, 0.0)),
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

    arch_objs = spawn_group(arch_specs, arch_mats)
    prop_objs = spawn_group(prop_specs, prop_mats)
    train_objs = spawn_group(train_specs, train_mats)

    bpy.context.view_layer.update()
    setup_uvs_and_sharps(arch_objs)
    setup_uvs_and_sharps(prop_objs)
    setup_uvs_and_sharps(train_objs)

    tex_arch = bake_atlas_group(arch_objs, "T_SubwayArchitecture", "M_SubwayArchitecture_Atlas", res=2048)
    tex_prop = bake_atlas_group(prop_objs, "T_SubwayProps", "M_SubwayProps_Atlas", res=2048)
    tex_train = bake_atlas_group(train_objs, "T_MetroTrainHero", "M_MetroTrainHero_Atlas", res=2048)

    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)

    import qa_check
    import export_asset

    all_objs = arch_objs + prop_objs + train_objs
    qa_summary = {}
    failed = []
    for obj in all_objs:
        qa = qa_check.run(objects=[obj.name], profile="game", eps=0.001, tol=0.005)
        qa_summary[obj.name] = {
            "pass": qa["pass"],
            "tris": qa["objects"][obj.name]["tris"],
            "errors": qa["errors"],
            "warnings": qa["warnings"],
        }
        if not qa["pass"]:
            failed.append((obj.name, qa["errors"]))

    print("QA_SUMMARY:", json.dumps(qa_summary, indent=2))

    beauty_train = EVIDENCE_DIR / "SubwayKit_HeroTrain_beauty.png"
    beauty_props = EVIDENCE_DIR / "SubwayKit_Props_beauty.png"
    beauty_arch = EVIDENCE_DIR / "SubwayKit_Arch_beauty.png"
    render_beauty_shot(beauty_train, (15.0, -34.0, 6.2), (1.0, -18.0, 1.8), lens=28)
    render_beauty_shot(beauty_props, (-1.0, -16.5, 5.8), (-1.0, 0.0, 1.2), lens=26)
    render_beauty_shot(beauty_arch, (12.0, -18.0, 14.0), (14.0, 22.0, 2.5), lens=22)

    if failed:
        print("QA_FAILED:", json.dumps(failed, indent=2))
        sys.exit(2)

    exp = export_asset.run(
        preset="unity",
        objects=[o.name for o in all_objs],
        batch=True,
        out=str(EXPORT_DIR / "Subway.fbx"),
        no_anim=True,
    )
    print("EXPORT_REPORT:", json.dumps(exp, indent=2))
    print("BEAUTIES:", str(beauty_train), str(beauty_props), str(beauty_arch))
    print("TEXTURES_ARCH:", json.dumps(tex_arch))
    print("TEXTURES_PROP:", json.dumps(tex_prop))
    print("TEXTURES_TRAIN:", json.dumps(tex_train))


if __name__ == "__main__":
    run()
