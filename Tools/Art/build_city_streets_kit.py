"""Build, bake dual PBR 2048px atlases, QA-check (0 errors), and export CityStreets_Kit for Unity URP.

Produces:
  - ArtSource/Environment/CityStreets_Kit.blend
  - Game/Assets/_Project/Art/Environment/City/City_*.fbx (14 modular urban assets)
  - Game/Assets/_Project/Art/Environment/City/Textures/T_CityVehiclesProps_*.png (2048x2048)
  - Game/Assets/_Project/Art/Environment/City/Textures/T_CityArchitecture_*.png (2048x2048)
  - Cycles beauty renders in Docs/Tests/Evidence/CAMPAIGN-ENV-01/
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
BLEND_OUT = ROOT / "ArtSource/Environment/CityStreets_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/City"
TEX_DIR = EXPORT_DIR / "Textures"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/CAMPAIGN-ENV-01"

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


def add_cyl(bm, p0, p1, r0, r1=None, segs=16, mat_idx=0, cap=True):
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


def add_bent_tube(bm, points, radius, segs=10, mat_idx=0, cap_start=True, cap_end=True, closed_loop=False, up_hint=None):
    pts = [Vector(p) for p in points]
    rings = []
    n_pts = len(pts)
    for idx, p in enumerate(pts):
        if closed_loop:
            t1 = (p - pts[(idx - 1) % n_pts]).normalized()
            t2 = (pts[(idx + 1) % n_pts] - p).normalized()
            t = (t1 + t2).normalized()
        elif idx == 0:
            t = (pts[1] - pts[0]).normalized()
        elif idx == n_pts - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = ((pts[idx] - pts[idx - 1]).normalized() + (pts[idx + 1] - pts[idx]).normalized()).normalized()
        if up_hint is not None:
            ref = Vector(up_hint)
        else:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
        b = t.cross(ref).normalized()
        n = b.cross(t).normalized()
        rings.append([p + (b * cos(2 * pi * s / segs) + n * sin(2 * pi * s / segs)) * radius for s in range(segs)])
    add_loft(bm, rings, mat_idx=mat_idx, cap_start=cap_start, cap_end=cap_end, closed_loop=closed_loop)


def add_wheel(bm, center_x, side_sign, center_y, radius, width, mat_tire, mat_rim, mat_hub):
    """Add grounded tire + recessed wheel rim + hubcap + axle stub connecting cleanly into chassis."""
    x_in = center_x - side_sign * (width * 0.5)
    x_out = center_x + side_sign * (width * 0.5)
    # Axle stub connecting wheel solidly into underbody chassis (zero floating!)
    add_cyl(bm, (center_x - side_sign * 0.42, center_y, radius),
            (center_x, center_y, radius), 0.065, 0.065, segs=10, mat_idx=mat_hub)
    # Tire cylinder
    add_cyl(bm, (x_in, center_y, radius), (x_out, center_y, radius), radius, radius, segs=18, mat_idx=mat_tire)
    # Stepped outer rim disc (proud by 18mm so zero coplanar faces!)
    add_cyl(bm, (x_out - side_sign * 0.04, center_y, radius),
            (x_out + side_sign * 0.022, center_y, radius), radius * 0.62, radius * 0.58, segs=16, mat_idx=mat_rim)
    # Center lug cap
    add_cyl(bm, (x_out, center_y, radius),
            (x_out + side_sign * 0.042, center_y, radius), radius * 0.22, radius * 0.18, segs=10, mat_idx=mat_hub)


def finalize_mesh(bm, name, wear_fn=None):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0003, edges=bm.edges)
    fix_all_island_normals(bm)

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
# MATERIAL INDICES — ATLAS 1 (Vehicles, Street Furniture & Metro Hero)
# =====================================================================
VP_CAR_SLATE = 0
VP_VAN_CREAM = 1
VP_BUS_BLUE = 2
VP_METAL_DARK = 3
VP_STEEL_GALV = 4
VP_GLASS_DARK = 5
VP_RUBBER = 6
VP_HAZARD_YELLOW = 7
VP_CRIMSON = 8
VP_CONCRETE = 9
VP_AMBER_EMIT = 10
VP_HEADLIGHT_EMIT = 11
VP_METRO_EMIT = 12


# =====================================================================
# MATERIAL INDICES — ATLAS 2 (Roads, Sidewalks & Modular Buildings)
# =====================================================================
AR_ASPHALT = 0
AR_PAINT_WHITE = 1
AR_CONCRETE_SIDE = 2
AR_CURB_GRANITE = 3
AR_BRICK_RED = 4
AR_PLASTER_BEIGE = 5
AR_CONCRETE_DARK = 6
AR_SHUTTER_STEEL = 7
AR_AWNING_GREEN = 8
AR_AWNING_BURGUNDY = 9
AR_WINDOW_DARK = 10
AR_IRON_DARK = 11
AR_SIGN_EMIT = 12


# =====================================================================
# ATLAS 1 BUILDERS — VEHICLES, STREET FURNITURE & HERO METRO ENTRANCE
# =====================================================================

def build_car_sedan():
    """Contoured urban 4-door sedan (1.84 x 4.55 x 1.44 m), grounded wheels, zero coplanar overlaps."""
    bm = bmesh.new()
    wheel_r = 0.34

    # Underbody chassis spine (bridges all 4 wheel axles cleanly)
    add_box(bm, (0.0, 0.0, 0.34), (1.36, 3.65, 0.24), mat_idx=VP_METAL_DARK, bevel=0.02)

    # Lower body loft along Y (front = -Y, rear = +Y)
    lower_prof = [
        (-2.22, 0.80, 0.34, 0.72),
        (-1.85, 0.88, 0.30, 0.84),
        (-1.10, 0.90, 0.28, 0.92),
        (0.95,  0.90, 0.28, 0.94),
        (1.75,  0.88, 0.30, 0.92),
        (2.22,  0.80, 0.36, 0.84),
    ]
    sections = []
    for y, hw, zb, zt in lower_prof:
        sections.append([
            (-hw * 0.92, y, zb), (hw * 0.92, y, zb),
            (hw, y, zb + 0.16), (hw * 0.98, y, zt - 0.08),
            (hw * 0.86, y, zt), (-hw * 0.86, y, zt),
            (-hw * 0.98, y, zt - 0.08), (-hw, y, zb + 0.16),
        ])
    add_loft(bm, sections, mat_idx=VP_CAR_SLATE, cap_start=True, cap_end=True, smooth=True)

    # Upper cabin greenhouse loft (embedded 6cm into lower body deck -> zero gap / zero coplanar!)
    cabin_prof = [
        (-1.02, 0.78, 0.86, 0.96),
        (-0.58, 0.72, 0.86, 1.41),
        (0.62,  0.72, 0.86, 1.42),
        (1.22,  0.76, 0.86, 0.95),
    ]
    cab_secs = []
    for y, hw, zb, zt in cabin_prof:
        cab_secs.append([
            (-hw, y, zb), (hw, y, zb),
            (hw * 0.82, y, zt), (-hw * 0.82, y, zt),
        ])
    add_loft(bm, cab_secs, mat_idx=VP_CAR_SLATE, cap_start=True, cap_end=True, smooth=True)

    # Windshield, rear glass & side window glazing (protruding 14mm past cabin walls cleanly)
    add_box(bm, (0.0, -0.78, 1.15), (1.30, 0.06, 0.56), rot_euler=(radians(-44), 0, 0), mat_idx=VP_GLASS_DARK, bevel=0.01)
    add_box(bm, (0.0, 0.90, 1.16), (1.30, 0.06, 0.62), rot_euler=(radians(48), 0, 0), mat_idx=VP_GLASS_DARK, bevel=0.01)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.70, 0.04, 1.16), (0.08, 1.38, 0.36), rot_euler=(0, radians(sx * 16), 0), mat_idx=VP_GLASS_DARK, bevel=0.008)
        # B-pillar & side mirror (stepped cleanly so zero coplanar faces!)
        add_box(bm, (sx * 0.725, 0.02, 1.16), (0.11, 0.11, 0.44), rot_euler=(0, radians(sx * 16), 0), mat_idx=VP_METAL_DARK, bevel=0.008)
        add_box(bm, (sx * 0.95, -0.72, 0.95), (0.18, 0.12, 0.10), mat_idx=VP_CAR_SLATE, bevel=0.015)
        add_box(bm, (sx * 0.84, -0.72, 0.95), (0.15, 0.06, 0.05), mat_idx=VP_METAL_DARK)
        # Door handles & side rub strip
        add_box(bm, (sx * 0.90, 0.02, 0.60), (0.04, 2.05, 0.06), mat_idx=VP_METAL_DARK, bevel=0.006)
        for hy in (-0.18, 0.62):
            add_box(bm, (sx * 0.905, hy, 0.80), (0.045, 0.15, 0.04), mat_idx=VP_METAL_DARK, bevel=0.006)

    # Front & rear bumpers, radiator grille, headlights & taillights
    add_box(bm, (0.0, -2.23, 0.44), (1.74, 0.22, 0.22), mat_idx=VP_METAL_DARK, bevel=0.03, bevel_segs=2)
    add_box(bm, (0.0, 2.24, 0.48), (1.74, 0.22, 0.24), mat_idx=VP_METAL_DARK, bevel=0.03, bevel_segs=2)
    add_box(bm, (0.0, -2.21, 0.66), (0.76, 0.10, 0.18), mat_idx=VP_METAL_DARK, bevel=0.01)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.62, -2.20, 0.67), (0.34, 0.12, 0.14), mat_idx=VP_HEADLIGHT_EMIT, bevel=0.012)
        add_box(bm, (sx * 0.62, 2.21, 0.72), (0.36, 0.10, 0.14), mat_idx=VP_CRIMSON, bevel=0.012)
        # Wheel arch fender flares
        for wy in (-1.36, 1.32):
            add_box(bm, (sx * 0.88, wy, 0.62), (0.12, 0.80, 0.12), mat_idx=VP_METAL_DARK, bevel=0.015)

    # 4 Grounded wheels
    for sx in (-1, 1):
        for wy in (-1.36, 1.32):
            add_wheel(bm, sx * 0.79, sx, wy, wheel_r, 0.24, VP_RUBBER, VP_STEEL_GALV, VP_METAL_DARK)

    return finalize_mesh(bm, "City_CarSedan",
                         wear_fn=lambda co: (0.45 if co.z < 0.48 else 0.14, 0.25 if co.z < 0.28 else 0.0, 0.0))


def build_cargo_van():
    """Commercial utility/quarantine cargo van (2.08 x 5.35 x 2.38 m), bullbar, roof rack, grounded wheels."""
    bm = bmesh.new()
    wheel_r = 0.39

    # Heavy chassis frame
    add_box(bm, (0.0, 0.0, 0.40), (1.58, 4.50, 0.26), mat_idx=VP_METAL_DARK, bevel=0.02)

    # Sloped front hood + cab shell
    cab_prof = [
        (-2.62, 0.94, 0.38, 1.14),
        (-2.05, 1.00, 0.36, 1.24),
        (-1.45, 1.01, 0.36, 2.18),
        (-0.50, 1.02, 0.36, 2.26),
        (2.58,  1.02, 0.36, 2.26),
    ]
    secs = []
    for y, hw, zb, zt in cab_prof:
        secs.append([
            (-hw * 0.94, y, zb), (hw * 0.94, y, zb),
            (hw, y, zb + 0.18), (hw, y, zt - 0.12),
            (hw * 0.88, y, zt), (-hw * 0.88, y, zt),
            (-hw, y, zt - 0.12), (-hw, y, zb + 0.18),
        ])
    add_loft(bm, secs, mat_idx=VP_VAN_CREAM, cap_start=True, cap_end=True, smooth=True)

    # Windshield + side cab windows + mirrors
    add_box(bm, (0.0, -1.78, 1.66), (1.76, 0.08, 0.84), rot_euler=(radians(-30), 0, 0), mat_idx=VP_GLASS_DARK, bevel=0.01)
    for sx in (-1, 1):
        add_box(bm, (sx * 1.025, -1.25, 1.66), (0.06, 0.92, 0.62), mat_idx=VP_GLASS_DARK, bevel=0.008)
        add_box(bm, (sx * 1.13, -1.56, 1.46), (0.14, 0.12, 0.28), mat_idx=VP_METAL_DARK, bevel=0.012)
        add_box(bm, (sx * 1.03, -1.56, 1.46), (0.15, 0.05, 0.06), mat_idx=VP_METAL_DARK)
        # Side cargo body ribs + quarantine hazard stripe
        add_box(bm, (sx * 1.025, 0.72, 0.82), (0.04, 3.20, 0.14), mat_idx=VP_HAZARD_YELLOW, bevel=0.008)
        add_box(bm, (sx * 1.022, 0.72, 1.56), (0.036, 3.00, 0.08), mat_idx=VP_METAL_DARK, bevel=0.006)
        # Wheel arches (outer face at ±1.07, proudly clearing stripe ±1.045)
        for wy in (-1.62, 1.48):
            add_box(bm, (sx * 0.995, wy, 0.74), (0.15, 0.92, 0.14), mat_idx=VP_METAL_DARK, bevel=0.015)

    # Rear double doors seam + windows + taillights (distinct Y steps -> zero coplanar!)
    add_box(bm, (0.0, 2.582, 1.32), (0.06, 0.04, 1.72), mat_idx=VP_METAL_DARK)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.44, 2.592, 1.72), (0.64, 0.06, 0.56), mat_idx=VP_GLASS_DARK, bevel=0.008)
        add_box(bm, (sx * 0.88, 2.602, 0.86), (0.18, 0.08, 0.34), mat_idx=VP_CRIMSON, bevel=0.01)

    # Heavy bumpers, grille, headlights & front steel bullbar
    add_box(bm, (0.0, -2.65, 0.54), (2.02, 0.24, 0.28), mat_idx=VP_METAL_DARK, bevel=0.03)
    add_box(bm, (0.0, 2.62, 0.52), (2.02, 0.22, 0.26), mat_idx=VP_METAL_DARK, bevel=0.03)
    add_box(bm, (0.0, -2.63, 0.88), (1.08, 0.09, 0.30), mat_idx=VP_METAL_DARK, bevel=0.01)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.76, -2.62, 0.90), (0.32, 0.10, 0.22), mat_idx=VP_HEADLIGHT_EMIT, bevel=0.012)
        add_cyl(bm, (sx * 0.44, -2.74, 0.54), (sx * 0.44, -2.74, 1.15), 0.034, 0.034, segs=10, mat_idx=VP_STEEL_GALV)
        add_cyl(bm, (sx * 0.44, -2.74, 1.10), (sx * 0.44, -2.54, 1.10), 0.028, 0.028, segs=10, mat_idx=VP_STEEL_GALV)
    add_cyl(bm, (-0.48, -2.74, 1.11), (0.48, -2.74, 1.11), 0.032, 0.032, segs=10, mat_idx=VP_STEEL_GALV)
    add_cyl(bm, (-0.48, -2.74, 0.84), (0.48, -2.74, 0.84), 0.026, 0.026, segs=10, mat_idx=VP_STEEL_GALV)

    # Roof utility rack + amber beacon bar solidly seated into flat roof (Z=2.26)
    for sx in (-0.82, 0.82):
        add_box(bm, (sx, 0.55, 2.345), (0.06, 3.30, 0.06), mat_idx=VP_STEEL_GALV, bevel=0.008)
        for ry in (-0.95, 0.55, 2.05):
            add_box(bm, (sx, ry, 2.26), (0.08, 0.09, 0.15), mat_idx=VP_METAL_DARK)
    for ry in (-0.95, -0.20, 0.55, 1.30, 2.05):
        add_box(bm, (0.0, ry, 2.385), (1.72, 0.05, 0.045), mat_idx=VP_STEEL_GALV, bevel=0.006)
    add_box(bm, (0.0, -0.82, 2.29), (1.10, 0.24, 0.16), mat_idx=VP_AMBER_EMIT, bevel=0.015)

    for sx in (-1, 1):
        for wy in (-1.62, 1.48):
            add_wheel(bm, sx * 0.855, sx, wy, wheel_r, 0.28, VP_RUBBER, VP_STEEL_GALV, VP_METAL_DARK)

    return finalize_mesh(bm, "City_CargoVan",
                         wear_fn=lambda co: (0.42 if co.z < 0.55 else 0.12, 0.30 if co.z < 0.32 else 0.0, 0.0))


def build_transit_bus():
    """Hero municipal transit bus (2.56 x 10.40 x 3.12 m) for roadblocks & major avenue cover."""
    bm = bmesh.new()
    wheel_r = 0.50

    # Underbody frame
    add_box(bm, (0.0, 0.0, 0.52), (2.05, 9.50, 0.32), mat_idx=VP_METAL_DARK, bevel=0.02)

    # Main bus body shell
    add_box(bm, (0.0, 0.0, 1.72), (2.52, 10.20, 2.48), mat_idx=VP_BUS_BLUE, bevel=0.08, bevel_segs=2)

    # Lower cream/white transit livery skirt band (stepped proud 18mm along sides/front/rear)
    for sx in (-1, 1):
        add_box(bm, (sx * 1.26, 0.0, 0.92), (0.04, 10.02, 0.72), mat_idx=VP_VAN_CREAM, bevel=0.01)
        add_box(bm, (sx * 1.27, 0.0, 1.32), (0.04, 10.04, 0.12), mat_idx=VP_HAZARD_YELLOW, bevel=0.006)

    # Panoramic front windshield + glowing amber route destination header
    add_box(bm, (0.0, -5.11, 1.88), (2.26, 0.08, 1.32), mat_idx=VP_GLASS_DARK, bevel=0.015)
    add_box(bm, (0.0, -5.12, 2.74), (1.76, 0.09, 0.26), mat_idx=VP_AMBER_EMIT, bevel=0.01)
    # Rear engine vents + rear window
    add_box(bm, (0.0, 5.11, 2.15), (2.05, 0.08, 0.78), mat_idx=VP_GLASS_DARK, bevel=0.01)
    add_box(bm, (0.0, 5.11, 1.15), (1.85, 0.09, 0.76), mat_idx=VP_METAL_DARK, bevel=0.01)

    # Side passenger window bays (6 per side) + recessed double boarding doors on right side (+X)
    win_ys = np.linspace(-3.60, 3.80, 6)
    for sx in (-1, 1):
        for wy in win_ys:
            add_box(bm, (sx * 1.265, float(wy), 2.04), (0.06, 1.22, 0.98), mat_idx=VP_GLASS_DARK, bevel=0.008)
        for wy in (-2.95, 2.75):
            add_box(bm, (sx * 1.24, wy, 0.96), (0.14, 1.22, 0.16), mat_idx=VP_METAL_DARK, bevel=0.015)
    # Boarding door frames on +X side
    for dy in (-4.42, 0.12):
        add_box(bm, (1.265, dy, 1.56), (0.07, 1.06, 1.98), mat_idx=VP_METAL_DARK, bevel=0.01)
        add_box(bm, (1.28, dy, 1.72), (0.05, 0.88, 1.48), mat_idx=VP_GLASS_DARK, bevel=0.006)

    # Front & rear heavy bumpers + headlights/taillights + mirrors
    add_box(bm, (0.0, -5.16, 0.62), (2.52, 0.24, 0.30), mat_idx=VP_METAL_DARK, bevel=0.03)
    add_box(bm, (0.0, 5.16, 0.62), (2.52, 0.24, 0.30), mat_idx=VP_METAL_DARK, bevel=0.03)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.92, -5.13, 0.96), (0.36, 0.10, 0.20), mat_idx=VP_HEADLIGHT_EMIT, bevel=0.01)
        add_box(bm, (sx * 0.96, 5.13, 0.96), (0.26, 0.10, 0.36), mat_idx=VP_CRIMSON, bevel=0.01)
        add_box(bm, (sx * 1.38, -4.96, 1.90), (0.16, 0.14, 0.42), mat_idx=VP_METAL_DARK, bevel=0.01)
        add_box(bm, (sx * 1.28, -4.96, 1.90), (0.16, 0.06, 0.06), mat_idx=VP_STEEL_GALV)

    # Rooftop HVAC air-conditioning pods
    add_box(bm, (0.0, -1.20, 3.04), (1.72, 2.85, 0.28), mat_idx=VP_VAN_CREAM, bevel=0.04)
    add_box(bm, (0.0, 2.35, 3.02), (1.58, 2.15, 0.24), mat_idx=VP_STEEL_GALV, bevel=0.03)

    # 4 heavy wheels
    for sx in (-1, 1):
        for wy in (-2.95, 2.75):
            add_wheel(bm, sx * 1.12, sx, wy, wheel_r, 0.34, VP_RUBBER, VP_STEEL_GALV, VP_METAL_DARK)

    return finalize_mesh(bm, "City_TransitBus",
                         wear_fn=lambda co: (0.48 if co.z < 0.65 else 0.15, 0.35 if co.z < 0.38 else 0.0, 0.0))


def build_street_lamp():
    """Municipal galvanized street lamp with gooseneck arm & warm emissive cobra luminaire (6.20 m tall)."""
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.58), 0.24, 0.20, segs=12, mat_idx=VP_CONCRETE)
    add_cyl(bm, (0, 0, 0.52), (0, 0, 0.68), 0.18, 0.16, segs=12, mat_idx=VP_METAL_DARK)
    add_cyl(bm, (0, 0, 0.62), (0, 0, 5.45), 0.105, 0.065, segs=14, mat_idx=VP_STEEL_GALV)
    # Electrical access hatch on lower pole
    add_box(bm, (0.0, -0.095, 1.25), (0.09, 0.04, 0.34), mat_idx=VP_METAL_DARK, bevel=0.006)
    # Curved cantilevered arm toward +X (street side)
    arm_pts = [
        (0.0, 0, 5.38), (0.14, 0, 5.74), (0.46, 0, 6.02),
        (0.98, 0, 6.13), (1.45, 0, 6.12),
    ]
    add_bent_tube(bm, arm_pts, 0.042, segs=10, mat_idx=VP_STEEL_GALV, up_hint=(0, 1, 0))
    # Cobra luminaire head + glowing lens
    add_box(bm, (1.68, 0, 6.11), (0.64, 0.30, 0.14), mat_idx=VP_METAL_DARK, bevel=0.025)
    add_box(bm, (1.70, 0, 6.03), (0.48, 0.22, 0.06), mat_idx=VP_AMBER_EMIT, bevel=0.01)

    return finalize_mesh(bm, "City_StreetLamp")


def build_traffic_light():
    """Urban intersection traffic signal mast with cantilevered arm and dual amber caution signals."""
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.48), 0.26, 0.22, segs=12, mat_idx=VP_CONCRETE)
    add_cyl(bm, (0, 0, 0.42), (0, 0, 5.70), 0.125, 0.095, segs=14, mat_idx=VP_METAL_DARK)
    # Cantilevered cross arm extending toward +X
    add_cyl(bm, (-0.05, 0, 5.35), (3.40, 0, 5.45), 0.085, 0.058, segs=12, mat_idx=VP_METAL_DARK)
    add_box(bm, (0.0, 0.0, 5.35), (0.28, 0.26, 0.28), mat_idx=VP_STEEL_GALV, bevel=0.015)

    def add_signal_head(cx, cy, cz):
        add_box(bm, (cx, cy, cz), (0.34, 0.26, 0.96), mat_idx=VP_METAL_DARK, bevel=0.02)
        add_box(bm, (cx, cy, cz + 0.56), (0.10, 0.10, 0.24), mat_idx=VP_STEEL_GALV)
        # 3 hooded lenses (top red off, mid amber glowing, bottom dark)
        for idx, (lz, lmat) in enumerate([(0.28, VP_CRIMSON), (0.0, VP_AMBER_EMIT), (-0.28, VP_GLASS_DARK)]):
            add_cyl(bm, (cx, cy - 0.10, cz + lz), (cx, cy - 0.155, cz + lz), 0.095, 0.090, segs=12, mat_idx=lmat)
            add_box(bm, (cx, cy - 0.19, cz + lz + 0.09), (0.22, 0.16, 0.03), mat_idx=VP_METAL_DARK, bevel=0.004)

    add_signal_head(1.55, -0.02, 4.82)
    add_signal_head(3.05, -0.02, 4.88)
    # Pedestrian signal box on main mast
    add_box(bm, (0.0, -0.22, 2.45), (0.32, 0.24, 0.36), mat_idx=VP_METAL_DARK, bevel=0.015)
    add_box(bm, (0.0, -0.34, 2.45), (0.22, 0.04, 0.24), mat_idx=VP_AMBER_EMIT, bevel=0.006)

    return finalize_mesh(bm, "City_TrafficLight")


def build_quarantine_barricade():
    """Street quarantine checkpoint barricade (2.80 x 0.90 x 1.95 m): concrete blocks + steel riot fence + warning light."""
    bm = bmesh.new()
    # Two concrete weighted bases + vertical posts (top 1.94 > top rail 1.89)
    for sx in (-1.05, 1.05):
        add_box(bm, (sx, 0, 0.24), (0.62, 0.78, 0.48), mat_idx=VP_CONCRETE, bevel=0.025)
        add_cyl(bm, (sx, 0, 0.40), (sx, 0, 1.94), 0.046, 0.046, segs=10, mat_idx=VP_STEEL_GALV)
    # Central steel beam + lower solid splash plate + upper hazard fascia
    add_box(bm, (0, 0, 0.78), (2.68, 0.13, 0.56), mat_idx=VP_METAL_DARK, bevel=0.012)
    add_box(bm, (0, 0, 1.56), (2.74, 0.11, 0.30), mat_idx=VP_HAZARD_YELLOW, bevel=0.01)
    # Red warning stripes proud on both faces of fascia
    for ix in (-0.90, -0.30, 0.30, 0.90):
        add_box(bm, (ix, 0, 1.56), (0.26, 0.145, 0.24), mat_idx=VP_CRIMSON, bevel=0.006)
    # Vertical steel security pickets spanning lower plate to top rail (top rail wider & cleanly below post cap)
    add_box(bm, (0, 0, 1.85), (2.72, 0.11, 0.07), mat_idx=VP_STEEL_GALV, bevel=0.008)
    for px in np.linspace(-0.82, 0.82, 7):
        add_cyl(bm, (float(px), 0, 1.02), (float(px), 0, 1.84), 0.022, 0.022, segs=8, mat_idx=VP_STEEL_GALV)
    # Top amber beacon lamp seated cleanly on right post cap (1.92..2.08)
    add_cyl(bm, (1.05, 0, 1.92), (1.05, 0, 2.08), 0.068, 0.056, segs=12, mat_idx=VP_AMBER_EMIT)

    return finalize_mesh(bm, "City_QuarantineBarricade",
                         wear_fn=lambda co: (0.35 if co.z < 0.55 else 0.10, 0.45 if co.z < 0.25 else 0.0, 0.0))


def build_bus_stop_shelter():
    """Modular cantilevered city bus stop shelter (3.80 x 1.65 x 2.58 m) with bench & glowing transit map."""
    bm = bmesh.new()
    # Base plinth pads + 3 structural rear steel posts
    for sx in (-1.75, 0.0, 1.75):
        add_box(bm, (sx, 0.58, 0.06), (0.24, 0.26, 0.12), mat_idx=VP_CONCRETE, bevel=0.01)
        add_box(bm, (sx, 0.58, 1.32), (0.11, 0.11, 2.48), mat_idx=VP_METAL_DARK, bevel=0.012)
        # Cantilever roof bracket arms
        add_box(bm, (sx, -0.04, 2.46), (0.09, 1.48, 0.11), mat_idx=VP_METAL_DARK, bevel=0.01)
    # Angled rain canopy roof + fascia rim
    add_box(bm, (0.0, -0.05, 2.54), (3.88, 1.68, 0.09), rot_euler=(radians(-4), 0, 0), mat_idx=VP_STEEL_GALV, bevel=0.015)
    # Rear framed glass bays
    add_box(bm, (0.0, 0.58, 1.24), (3.44, 0.05, 2.10), mat_idx=VP_GLASS_DARK, bevel=0.006)
    add_box(bm, (0.0, 0.58, 0.22), (3.50, 0.09, 0.10), mat_idx=VP_METAL_DARK, bevel=0.008)
    # Right side glowing transit timetable ad-box (diegetic city light source!)
    add_box(bm, (1.75, -0.06, 1.28), (0.22, 1.32, 2.28), mat_idx=VP_METAL_DARK, bevel=0.018)
    add_box(bm, (1.75, -0.06, 1.34), (0.26, 1.06, 1.62), mat_idx=VP_AMBER_EMIT, bevel=0.008)
    # Waiting bench
    for bx in (-1.20, 0.35):
        add_box(bm, (bx, 0.18, 0.25), (0.09, 0.44, 0.50), mat_idx=VP_METAL_DARK, bevel=0.01)
    add_box(bm, (-0.42, 0.18, 0.50), (1.92, 0.48, 0.08), mat_idx=VP_STEEL_GALV, bevel=0.012)

    return finalize_mesh(bm, "City_BusStopShelter",
                         wear_fn=lambda co: (0.28 if co.z < 0.4 else 0.08, 0.35 if co.z < 0.20 else 0.0, 0.0))


def build_electrical_cabinet():
    """Municipal street power/substation cabinet (1.45 x 0.80 x 1.65 m) with louvers, warning beacon & conduit."""
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.14), (1.44, 0.78, 0.28), mat_idx=VP_CONCRETE, bevel=0.02)
    add_box(bm, (0, 0, 0.90), (1.30, 0.66, 1.30), mat_idx=VP_STEEL_GALV, bevel=0.02)
    add_box(bm, (0, 0, 1.56), (1.38, 0.74, 0.10), mat_idx=VP_METAL_DARK, bevel=0.016)
    # Dual front access doors + handles + cooling louvers
    for sx in (-0.31, 0.31):
        add_box(bm, (sx, -0.34, 0.90), (0.58, 0.05, 1.12), mat_idx=VP_STEEL_GALV, bevel=0.01)
        add_box(bm, (sx + (0.20 if sx < 0 else -0.20), -0.375, 0.92), (0.05, 0.04, 0.16), mat_idx=VP_METAL_DARK, bevel=0.006)
        for lz in (0.48, 0.56, 0.64):
            add_box(bm, (sx, -0.37, lz), (0.38, 0.03, 0.028), mat_idx=VP_METAL_DARK, bevel=0.004)
    # High-voltage hazard placard + illuminated status panel + roof warning beacon
    add_box(bm, (-0.31, -0.375, 1.18), (0.28, 0.025, 0.24), mat_idx=VP_HAZARD_YELLOW, bevel=0.004)
    add_box(bm, (0.31, -0.375, 1.18), (0.24, 0.03, 0.18), mat_idx=VP_AMBER_EMIT, bevel=0.004)
    add_cyl(bm, (0.46, 0.0, 1.60), (0.46, 0.0, 1.76), 0.07, 0.055, segs=12, mat_idx=VP_AMBER_EMIT)
    # Side conduit pipes into plinth
    for cy in (-0.14, 0.14):
        add_cyl(bm, (0.68, cy, 0.12), (0.68, cy, 1.15), 0.032, 0.032, segs=10, mat_idx=VP_METAL_DARK)
        add_cyl(bm, (0.58, cy, 1.12), (0.70, cy, 1.12), 0.032, 0.032, segs=10, mat_idx=VP_METAL_DARK)

    return finalize_mesh(bm, "City_ElectricalCabinet",
                         wear_fn=lambda co: (0.38 if co.z < 0.35 else 0.10, 0.40 if co.z < 0.24 else 0.0, 0.0))


def build_metro_entrance_hero():
    """HERO urban subway entrance (8.40 x 7.60 x 4.45 m) with steel canopy, glowing METRO marquee, parapets, rails & vestibule."""
    bm = bmesh.new()
    # Continuous grounded base concrete pad (single solid plinth -> zero coplanar slab overlaps!)
    add_box(bm, (0.0, 0.0, 0.055), (8.40, 7.40, 0.11), mat_idx=VP_CONCRETE)
    # Raised flanking curb ledges & rear sill (strictly inside outer pad, bottom Z=0.09 -> zero coplanar!)
    for sx in (-3.35, 3.35):
        add_box(bm, (sx, 0.0, 0.155), (1.66, 7.28, 0.13), mat_idx=VP_CONCRETE, bevel=0.015)

    # Heavy concrete side parapets & stainless safety guardrails
    for sx in (-2.95, 2.95):
        add_box(bm, (sx, 0.25, 0.76), (0.86, 6.80, 1.14), mat_idx=VP_CONCRETE, bevel=0.025)
        add_cyl(bm, (sx, -3.05, 1.60), (sx, 3.45, 1.60), 0.036, 0.036, segs=10, mat_idx=VP_STEEL_GALV)
        for py in (-2.90, -1.35, 0.20, 1.75, 3.30):
            add_cyl(bm, (sx, py, 1.28), (sx, py, 1.62), 0.030, 0.030, segs=8, mat_idx=VP_METAL_DARK)

    # Rear enclosure wall & dark underground tunnel backplate
    add_box(bm, (0.0, 3.42, 1.98), (6.72, 0.56, 3.76), mat_idx=VP_CONCRETE, bevel=0.03)
    add_box(bm, (0.0, 3.06, 1.56), (4.98, 0.24, 2.86), mat_idx=VP_METAL_DARK)

    # 4 Main Structural H-Columns supporting the Metro Canopy Roof (embedded above pedestal base Z=0.17 -> zero coplanar!)
    for sx in (-3.05, 3.05):
        for sy in (-2.85, 3.08):
            add_box(bm, (sx, sy, 2.18), (0.34, 0.34, 3.90), mat_idx=VP_METAL_DARK, bevel=0.018)
            add_box(bm, (sx, sy, 0.42), (0.46, 0.46, 0.50), mat_idx=VP_CONCRETE, bevel=0.02)

    # Overhead Canopy Frame + Ribbed Roof + Glass Skylight Strip
    add_box(bm, (0.0, 0.15, 4.12), (7.60, 7.20, 0.28), mat_idx=VP_METAL_DARK, bevel=0.03)
    add_box(bm, (0.0, 0.15, 4.30), (7.10, 6.70, 0.16), mat_idx=VP_STEEL_GALV, bevel=0.02)
    for ry in (-2.2, -0.7, 0.8, 2.3):
        add_box(bm, (0.0, ry, 4.39), (5.80, 0.92, 0.10), mat_idx=VP_GLASS_DARK, bevel=0.01)

    # Iconic Front METRO Fascia Marquee + Crimson Accent Band + Illuminated Sign Boxes
    add_box(bm, (0.0, -3.54, 4.08), (7.68, 0.34, 0.72), mat_idx=VP_METAL_DARK, bevel=0.02)
    add_box(bm, (0.0, -3.72, 4.24), (7.20, 0.08, 0.16), mat_idx=VP_CRIMSON, bevel=0.008)
    add_box(bm, (0.0, -3.72, 3.96), (4.60, 0.08, 0.30), mat_idx=VP_METRO_EMIT, bevel=0.008)
    # Vertical steel shutter guide tracks flanking entrance opening + side illuminated totems
    for sx in (-2.52, 2.52):
        add_box(bm, (sx, -2.85, 2.04), (0.20, 0.24, 3.82), mat_idx=VP_STEEL_GALV, bevel=0.012)
        tx = sx * 1.44
        add_box(bm, (tx, -3.30, 1.32), (0.42, 0.22, 2.40), mat_idx=VP_METAL_DARK, bevel=0.015)
        add_box(bm, (tx, -3.42, 1.98), (0.34, 0.06, 0.56), mat_idx=VP_METRO_EMIT, bevel=0.006)
        add_box(bm, (tx, -3.42, 1.35), (0.34, 0.06, 0.36), mat_idx=VP_CRIMSON, bevel=0.006)

    # Under-canopy illuminated ceiling strips + center handrail + tactile entrance strip
    for sy in (-1.40, 0.80):
        add_box(bm, (0.0, sy, 3.94), (4.20, 0.32, 0.08), mat_idx=VP_HEADLIGHT_EMIT, bevel=0.008)
    add_cyl(bm, (0.0, -2.20, 0.94), (0.0, 2.40, 0.94), 0.034, 0.034, segs=10, mat_idx=VP_STEEL_GALV)
    for py in (-2.0, 0.1, 2.2):
        add_cyl(bm, (0.0, py, 0.08), (0.0, py, 0.96), 0.028, 0.028, segs=8, mat_idx=VP_METAL_DARK)
    add_box(bm, (0.0, -2.95, 0.118), (4.86, 0.42, 0.028), mat_idx=VP_HAZARD_YELLOW, bevel=0.004)

    return finalize_mesh(bm, "City_MetroEntrance_Hero",
                         wear_fn=lambda co: (0.30 if co.z < 0.65 else 0.08, 0.40 if co.z < 0.25 else 0.0, 0.0))


# =====================================================================
# ATLAS 2 BUILDERS — ROADS, SIDEWALKS & MODULAR CITY BUILDINGS
# =====================================================================

def build_road_straight():
    """Modular 2-lane urban asphalt roadway (10.0 x 12.0 x 0.14 m) with dashed divider, manhole & gutter edge."""
    bm = bmesh.new()
    # Asphalt core slab (width 8.96m, bottom Z=0.00, top Z=0.12)
    add_box(bm, (0.0, 0.0, 0.06), (8.96, 12.0, 0.12), mat_idx=AR_ASPHALT)
    # Concrete drainage gutters cleanly outboard (X=±4.74, width 0.52 -> 4.48..5.00; Z=0.008..0.136 -> zero coplanar!)
    for sx in (-4.74, 4.74):
        add_box(bm, (sx, 0.0, 0.072), (0.52, 11.98, 0.128), mat_idx=AR_CURB_GRANITE, bevel=0.006)
    # Center dashed road lane markings (proud 10mm above asphalt)
    for ly in (-4.2, -1.4, 1.4, 4.2):
        add_box(bm, (0.0, ly, 0.122), (0.18, 1.65, 0.016), mat_idx=AR_PAINT_WHITE, bevel=0.003)
    # Side shoulder lines
    for sx in (-4.24, 4.24):
        add_box(bm, (sx, 0.0, 0.122), (0.14, 11.80, 0.016), mat_idx=AR_PAINT_WHITE, bevel=0.003)
    # Cast-iron sewer manhole cover with collar ring (stepped Z -> zero coplanar!)
    add_cyl(bm, (2.10, -1.80, 0.06), (2.10, -1.80, 0.132), 0.44, 0.42, segs=16, mat_idx=AR_IRON_DARK)
    add_cyl(bm, (2.10, -1.80, 0.124), (2.10, -1.80, 0.142), 0.36, 0.35, segs=16, mat_idx=AR_SHUTTER_STEEL)

    return finalize_mesh(bm, "City_RoadStraight",
                         wear_fn=lambda co: (0.25 if abs(co.x) > 4.2 else 0.08, 0.35 if abs(co.x) > 4.5 else 0.0, 0.0))


def build_sidewalk_curb():
    """Modular urban sidewalk with beveled granite curb blocks, concrete expansion grooves & storm drain grate (3.4 x 12.0 x 0.24 m)."""
    bm = bmesh.new()
    # Main sidewalk concrete deck (bottom Z=0.012, top Z=0.22 -> zero coplanar bottom with curb blocks!)
    add_box(bm, (0.18, 0.0, 0.116), (3.04, 12.0, 0.208), mat_idx=AR_CONCRETE_SIDE)
    # Segmented granite curb blocks along -X road edge (bottom Z=0.00, top Z=0.24)
    for iy in np.linspace(-5.25, 5.25, 8):
        add_box(bm, (-1.47, float(iy), 0.12), (0.28, 1.44, 0.24), mat_idx=AR_CURB_GRANITE, bevel=0.018)
    # Cast-iron storm drain inlet grate set cleanly at curb midpoint
    add_box(bm, (-1.46, 0.0, 0.142), (0.34, 0.86, 0.25), mat_idx=AR_IRON_DARK, bevel=0.01)
    for gy in np.linspace(-0.34, 0.34, 7):
        add_box(bm, (-1.46, float(gy), 0.272), (0.28, 0.04, 0.024), mat_idx=AR_SHUTTER_STEEL)
    # Expansion joint strips across sidewalk pavers
    for jy in (-4.0, -2.0, 0.0, 2.0, 4.0):
        add_box(bm, (0.20, jy, 0.222), (2.94, 0.04, 0.016), mat_idx=AR_CONCRETE_DARK)

    return finalize_mesh(bm, "City_SidewalkCurb",
                         wear_fn=lambda co: (0.30 if co.x < -1.1 else 0.10, 0.50 if co.x < -1.2 else 0.0, 0.0))


def build_facade_shopfront():
    """3-story urban commercial building module (10.0 x 3.2 x 10.6 m) with roller shutters, awning, framed windows & cornice."""
    bm = bmesh.new()
    # Core structural building shell (front face at Y = -1.40, Z = 0.00..10.40)
    add_box(bm, (0.0, 0.10, 5.20), (10.0, 3.00, 10.40), mat_idx=AR_BRICK_RED)
    # Ground-floor dark concrete commercial plinth & structural pilasters (distinct X edges & Z bottoms -> zero coplanar!)
    add_box(bm, (0.0, -1.42, 1.80), (9.92, 0.18, 3.44), mat_idx=AR_CONCRETE_DARK, bevel=0.015)
    for px in (-4.71, -1.55, 1.55, 4.71):
        add_box(bm, (px, -1.50, 5.17), (0.56, 0.26, 10.30), mat_idx=AR_CONCRETE_DARK, bevel=0.02)

    # 3 Ground-floor closed corrugated metal shop shutters with recessed frames
    for sx in (-3.15, 0.0, 3.15):
        add_box(bm, (sx, -1.49, 1.50), (2.56, 0.14, 2.74), mat_idx=AR_IRON_DARK, bevel=0.015)
        add_box(bm, (sx, -1.55, 1.48), (2.34, 0.08, 2.52), mat_idx=AR_SHUTTER_STEEL)
        for sz in np.linspace(0.38, 2.56, 10):
            add_box(bm, (sx, -1.595, float(sz)), (2.28, 0.032, 0.07), mat_idx=AR_IRON_DARK, bevel=0.005)
        add_box(bm, (sx, -1.58, 3.16), (2.68, 0.16, 0.56), mat_idx=AR_IRON_DARK, bevel=0.015)
        add_box(bm, (sx, -1.665, 3.16), (2.38, 0.04, 0.36), mat_idx=AR_SIGN_EMIT if sx == 0.0 else AR_AWNING_GREEN, bevel=0.006)

    # Cantilevered sloped commercial rain marquee/awning + steel tie rods
    add_box(bm, (0.0, -2.18, 3.44), (9.60, 1.38, 0.14), rot_euler=(radians(12), 0, 0), mat_idx=AR_AWNING_GREEN, bevel=0.02)
    for tx in (-3.8, -1.2, 1.2, 3.8):
        add_cyl(bm, (tx, -1.52, 4.18), (tx, -2.70, 3.36), 0.024, 0.024, segs=8, mat_idx=AR_IRON_DARK)

    # 2nd & 3rd floor framed recessed windows (mullions stepped cleanly in Y & size -> zero coplanar!)
    for fz in (5.35, 8.20):
        add_box(bm, (0.0, -1.46, fz - 1.30), (10.04, 0.24, 0.22), mat_idx=AR_CONCRETE_SIDE, bevel=0.015)
        for wx in (-3.15, 0.0, 3.15):
            add_box(bm, (wx, -1.46, fz), (1.76, 0.16, 1.88), mat_idx=AR_IRON_DARK, bevel=0.012)
            add_box(bm, (wx, -1.535, fz), (1.56, 0.06, 1.66), mat_idx=AR_WINDOW_DARK)
            add_box(bm, (wx, -1.57, fz), (0.08, 0.05, 1.74), mat_idx=AR_IRON_DARK)
            add_box(bm, (wx, -1.58, fz + 0.12), (1.64, 0.05, 0.08), mat_idx=AR_IRON_DARK)
            add_box(bm, (wx, -1.58, fz - 0.98), (1.96, 0.26, 0.14), mat_idx=AR_CONCRETE_SIDE, bevel=0.012)
            add_box(bm, (wx, -1.56, fz + 0.98), (1.92, 0.20, 0.16), mat_idx=AR_CONCRETE_SIDE, bevel=0.012)

    # Roof cornice parapet + downspout + rooftop HVAC
    add_box(bm, (0.0, -1.56, 10.36), (10.12, 0.44, 0.48), mat_idx=AR_CONCRETE_SIDE, bevel=0.025)
    add_box(bm, (0.0, 0.10, 10.58), (10.06, 3.06, 0.34), mat_idx=AR_CONCRETE_DARK, bevel=0.02)
    add_cyl(bm, (-4.38, -1.66, 0.15), (-4.38, -1.66, 10.22), 0.065, 0.065, segs=10, mat_idx=AR_SHUTTER_STEEL)
    add_box(bm, (2.20, 0.30, 11.04), (1.80, 1.30, 0.72), mat_idx=AR_SHUTTER_STEEL, bevel=0.03)

    return finalize_mesh(bm, "City_Facade_Shopfront",
                         wear_fn=lambda co: (0.45 if co.z < 1.2 else 0.12, 0.50 if co.z < 0.7 else 0.0, 0.0))


def build_facade_apartment():
    """4-story urban apartment/office facade (10.0 x 3.2 x 12.8 m) with stone plinth, balconies, railings & cornice."""
    bm = bmesh.new()
    add_box(bm, (0.0, 0.10, 6.30), (10.0, 3.00, 12.60), mat_idx=AR_PLASTER_BEIGE)
    add_box(bm, (0.0, -1.42, 1.68), (10.06, 0.22, 3.28), mat_idx=AR_CURB_GRANITE, bevel=0.02)
    # Center recessed entrance lobby doors & portico canopy
    add_box(bm, (0.0, -1.52, 1.48), (2.40, 0.18, 2.74), mat_idx=AR_IRON_DARK, bevel=0.015)
    add_box(bm, (0.0, -1.60, 1.46), (2.10, 0.08, 2.50), mat_idx=AR_WINDOW_DARK)
    add_box(bm, (0.0, -1.645, 1.46), (0.08, 0.05, 2.60), mat_idx=AR_IRON_DARK)
    add_box(bm, (0.0, -2.05, 3.00), (3.10, 1.15, 0.22), mat_idx=AR_CONCRETE_DARK, bevel=0.02)
    for sx in (-3.35, 3.35):
        add_box(bm, (sx, -1.52, 1.75), (1.85, 0.14, 1.72), mat_idx=AR_IRON_DARK, bevel=0.01)
        add_box(bm, (sx, -1.585, 1.75), (1.65, 0.06, 1.52), mat_idx=AR_WINDOW_DARK)

    # 3 Upper stories with windows + balconies (stepped rails -> zero coplanar!)
    for fz in (4.80, 7.65, 10.50):
        add_box(bm, (0.0, -1.46, fz - 1.35), (10.08, 0.22, 0.18), mat_idx=AR_CONCRETE_SIDE, bevel=0.01)
        for wx in (-3.25, 0.0, 3.25):
            add_box(bm, (wx, -1.46, fz), (1.72, 0.14, 1.84), mat_idx=AR_IRON_DARK, bevel=0.01)
            add_box(bm, (wx, -1.525, fz), (1.52, 0.06, 1.64), mat_idx=AR_WINDOW_DARK)
            add_box(bm, (wx, -1.56, fz), (0.07, 0.05, 1.72), mat_idx=AR_IRON_DARK)
            add_box(bm, (wx, -1.54, fz + 0.96), (1.92, 0.22, 0.14), mat_idx=AR_CONCRETE_SIDE, bevel=0.01)
            if abs(wx) > 1.0:
                add_box(bm, (wx, -1.96, fz - 1.12), (2.35, 1.02, 0.18), mat_idx=AR_CONCRETE_SIDE, bevel=0.015)
                add_box(bm, (wx, -2.42, fz - 0.16), (2.36, 0.065, 0.06), mat_idx=AR_IRON_DARK)
                for sx_r in (-1.12, 1.12):
                    add_box(bm, (wx + sx_r, -1.96, fz - 0.22), (0.055, 0.94, 0.05), mat_idx=AR_IRON_DARK)
                for bx in np.linspace(wx - 1.08, wx + 1.08, 7):
                    add_cyl(bm, (float(bx), -2.42, fz - 1.06), (float(bx), -2.42, fz - 0.16), 0.018, 0.018, segs=6, mat_idx=AR_IRON_DARK)

    add_box(bm, (0.0, -1.58, 12.52), (10.16, 0.48, 0.44), mat_idx=AR_CONCRETE_SIDE, bevel=0.025)
    add_box(bm, (0.0, 0.10, 12.76), (10.06, 3.06, 0.36), mat_idx=AR_CONCRETE_DARK, bevel=0.02)
    add_cyl(bm, (4.60, -1.62, 0.15), (4.60, -1.62, 12.40), 0.065, 0.065, segs=10, mat_idx=AR_SHUTTER_STEEL)

    return finalize_mesh(bm, "City_Facade_Apartment",
                         wear_fn=lambda co: (0.40 if co.z < 1.3 else 0.10, 0.45 if co.z < 0.7 else 0.0, 0.0))


def build_facade_corner_passage():
    """Walkable commercial passage portal building (10.0 x 3.2 x 10.6 m) with 4.8m wide x 3.8m tall open archway."""
    bm = bmesh.new()
    for sx in (-3.70, 3.70):
        add_box(bm, (sx, 0.10, 1.95), (2.60, 3.00, 3.90), mat_idx=AR_CONCRETE_DARK, bevel=0.02)
        add_box(bm, (sx, -1.44, 1.65), (1.80, 0.14, 2.25), mat_idx=AR_IRON_DARK, bevel=0.012)
        add_box(bm, (sx, -1.515, 1.65), (1.60, 0.06, 2.04), mat_idx=AR_SHUTTER_STEEL)
    # Steel portal arch frame lining the walkable passage (stepped cleanly in Z/Y -> zero coplanar!)
    for sx in (-2.38, 2.38):
        add_box(bm, (sx, 0.10, 1.90), (0.24, 3.08, 3.74), mat_idx=AR_IRON_DARK, bevel=0.015)
    add_box(bm, (0.0, 0.10, 3.84), (5.04, 3.14, 0.28), mat_idx=AR_IRON_DARK, bevel=0.015)

    # Upper 2 floors overhanging 2cm past piers (zero coplanar side/seam faces!)
    add_box(bm, (0.0, 0.10, 7.12), (10.06, 3.06, 6.56), mat_idx=AR_BRICK_RED)
    add_box(bm, (0.0, -1.58, 4.30), (5.60, 0.24, 0.68), mat_idx=AR_IRON_DARK, bevel=0.018)
    add_box(bm, (0.0, -1.70, 4.30), (5.10, 0.06, 0.44), mat_idx=AR_SIGN_EMIT, bevel=0.008)
    add_box(bm, (0.0, -2.14, 3.88), (5.80, 1.24, 0.14), rot_euler=(radians(10), 0, 0), mat_idx=AR_AWNING_BURGUNDY, bevel=0.018)

    for fz in (6.15, 8.65):
        for wx in (-3.20, 0.0, 3.20):
            add_box(bm, (wx, -1.48, fz), (1.74, 0.16, 1.72), mat_idx=AR_IRON_DARK, bevel=0.012)
            add_box(bm, (wx, -1.555, fz), (1.54, 0.06, 1.52), mat_idx=AR_WINDOW_DARK)
            add_box(bm, (wx, -1.59, fz - 0.90), (1.92, 0.24, 0.14), mat_idx=AR_CONCRETE_SIDE, bevel=0.01)
    add_box(bm, (0.0, -1.58, 10.36), (10.16, 0.44, 0.46), mat_idx=AR_CONCRETE_SIDE, bevel=0.025)
    add_box(bm, (0.0, 0.10, 10.58), (10.10, 3.10, 0.34), mat_idx=AR_CONCRETE_DARK, bevel=0.02)

    return finalize_mesh(bm, "City_Facade_CornerPassage",
                         wear_fn=lambda co: (0.42 if co.z < 1.2 else 0.10, 0.45 if co.z < 0.7 else 0.0, 0.0))


# =====================================================================
# PROCEDURAL MATERIALS & CYCLES BAKING
# =====================================================================

def make_proc_mat(name, rgb, metallic, roughness, scale=6.0, grunge=0.20, bump=0.20, emit=None, emit_s=0.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale
    n1.inputs["Detail"].default_value = 8.0
    n1.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = scale * 6.5
    n2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*[max(0.01, c * (1 - grunge)) for c in rgb], 1.0)
    mix.inputs["B"].default_value = (*[min(0.95, c * (1 + grunge * 0.6)) for c in rgb], 1.0)
    nt.links.new(n1.outputs["Fac"], mix.inputs["Factor"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.34
    nt.links.new(mix.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.06, roughness - 0.14)
    mr.inputs["To Max"].default_value = min(0.96, roughness + 0.14)
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metallic

    if bump > 0:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.010
        nt.links.new(n2.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

    if emit and emit_s > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s

    mat.diffuse_color = (*rgb, 1.0)
    return mat


def create_vp_materials():
    return [
        make_proc_mat("VP_CarSlate", (0.16, 0.21, 0.25), 0.20, 0.36, 4.0, 0.18, 0.10),
        make_proc_mat("VP_VanCream", (0.64, 0.62, 0.56), 0.08, 0.46, 4.5, 0.20, 0.14),
        make_proc_mat("VP_BusBlue", (0.12, 0.24, 0.38), 0.16, 0.42, 3.8, 0.22, 0.14),
        make_proc_mat("VP_MetalDark", (0.15, 0.16, 0.18), 0.82, 0.44, 5.5, 0.20, 0.18),
        make_proc_mat("VP_SteelGalv", (0.44, 0.46, 0.48), 0.86, 0.38, 6.0, 0.22, 0.16),
        make_proc_mat("VP_GlassDark", (0.04, 0.07, 0.10), 0.12, 0.12, 3.0, 0.08, 0.04),
        make_proc_mat("VP_Rubber", (0.055, 0.058, 0.062), 0.0, 0.82, 9.0, 0.14, 0.24),
        make_proc_mat("VP_HazardYellow", (0.74, 0.50, 0.07), 0.06, 0.48, 5.0, 0.20, 0.14),
        make_proc_mat("VP_Crimson", (0.58, 0.10, 0.09), 0.10, 0.42, 5.0, 0.18, 0.12),
        make_proc_mat("VP_Concrete", (0.38, 0.39, 0.38), 0.0, 0.86, 5.0, 0.26, 0.34),
        make_proc_mat("VP_AmberEmit", (0.98, 0.62, 0.10), 0.0, 0.18, 4.0, 0.05, 0.04, emit=(1.0, 0.62, 0.12), emit_s=5.5),
        make_proc_mat("VP_HeadlightEmit", (0.92, 0.94, 0.88), 0.0, 0.16, 4.0, 0.04, 0.04, emit=(0.95, 0.96, 0.88), emit_s=3.8),
        make_proc_mat("VP_MetroEmit", (0.96, 0.82, 0.56), 0.0, 0.20, 4.0, 0.05, 0.04, emit=(1.0, 0.78, 0.42), emit_s=6.0),
    ]


def create_arch_materials():
    return [
        make_proc_mat("AR_Asphalt", (0.14, 0.145, 0.155), 0.0, 0.76, 6.5, 0.28, 0.38),
        make_proc_mat("AR_PaintWhite", (0.72, 0.70, 0.64), 0.0, 0.68, 7.0, 0.24, 0.22),
        make_proc_mat("AR_ConcreteSide", (0.42, 0.43, 0.42), 0.0, 0.84, 5.5, 0.26, 0.34),
        make_proc_mat("AR_CurbGranite", (0.33, 0.34, 0.35), 0.0, 0.80, 6.5, 0.28, 0.36),
        make_proc_mat("AR_BrickRed", (0.36, 0.18, 0.14), 0.0, 0.82, 8.0, 0.28, 0.40),
        make_proc_mat("AR_PlasterBeige", (0.48, 0.45, 0.40), 0.0, 0.84, 5.5, 0.26, 0.32),
        make_proc_mat("AR_ConcreteDark", (0.24, 0.25, 0.26), 0.0, 0.84, 5.5, 0.26, 0.34),
        make_proc_mat("AR_ShutterSteel", (0.34, 0.37, 0.40), 0.76, 0.44, 6.0, 0.24, 0.22),
        make_proc_mat("AR_AwningGreen", (0.12, 0.25, 0.20), 0.04, 0.68, 5.0, 0.22, 0.18),
        make_proc_mat("AR_AwningBurgundy", (0.34, 0.11, 0.12), 0.04, 0.68, 5.0, 0.22, 0.18),
        make_proc_mat("AR_WindowDark", (0.06, 0.09, 0.12), 0.15, 0.14, 3.0, 0.08, 0.05),
        make_proc_mat("AR_IronDark", (0.13, 0.14, 0.16), 0.84, 0.46, 6.0, 0.22, 0.20),
        make_proc_mat("AR_SignEmit", (0.96, 0.64, 0.24), 0.0, 0.20, 4.0, 0.06, 0.05, emit=(1.0, 0.64, 0.22), emit_s=4.5),
    ]


def configure_cycles_safe(scene, samples=10):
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
    configure_cycles_safe(scene, samples=10)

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
    run_bake("AO", img_ao, 16)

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

    # Create final shared baked PBR material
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


def render_beauty_shot(out_path, cam_pos, target_pos, lens=35):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 14
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("CityBeautyWorld")
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.10, 0.12, 0.16, 1.0)
        bg.inputs["Strength"].default_value = 1.15
    scene.world = world

    key_data = bpy.data.lights.new("KeySun", type="SUN")
    key_data.energy = 3.0
    key_data.color = (0.94, 0.96, 1.0)
    key = bpy.data.objects.new("KeySun", key_data)
    key.rotation_euler = Euler((radians(48), 0, radians(35)), "XYZ")
    scene.collection.objects.link(key)

    cam_data = bpy.data.cameras.new("CityCam")
    cam_data.lens = lens
    cam = bpy.data.objects.new("CityCam", cam_data)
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
    scene.name = "CityStreets_Kit"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = "AgX"

    vp_mats = create_vp_materials()
    arch_mats = create_arch_materials()

    vp_specs = [
        ("City_CarSedan", build_car_sedan, (-11.0, 0.0, 0.0)),
        ("City_CargoVan", build_cargo_van, (-6.8, 0.0, 0.0)),
        ("City_TransitBus", build_transit_bus, (-1.2, 0.0, 0.0)),
        ("City_StreetLamp", build_street_lamp, (3.2, -1.5, 0.0)),
        ("City_TrafficLight", build_traffic_light, (6.0, -1.5, 0.0)),
        ("City_QuarantineBarricade", build_quarantine_barricade, (4.5, 2.2, 0.0)),
        ("City_BusStopShelter", build_bus_stop_shelter, (9.8, 0.5, 0.0)),
        ("City_ElectricalCabinet", build_electrical_cabinet, (14.0, 0.5, 0.0)),
        ("City_MetroEntrance_Hero", build_metro_entrance_hero, (22.0, 0.0, 0.0)),
    ]

    arch_specs = [
        ("City_RoadStraight", build_road_straight, (-12.0, 18.0, 0.0)),
        ("City_SidewalkCurb", build_sidewalk_curb, (-4.2, 18.0, 0.0)),
        ("City_Facade_Shopfront", build_facade_shopfront, (5.0, 18.0, 0.0)),
        ("City_Facade_Apartment", build_facade_apartment, (16.5, 18.0, 0.0)),
        ("City_Facade_CornerPassage", build_facade_corner_passage, (28.0, 18.0, 0.0)),
    ]

    vp_objs, arch_objs = [], []
    for name, fn, loc in vp_specs:
        me = fn()
        for m in vp_mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(name, me)
        scene.collection.objects.link(obj)
        obj.location = Vector(loc)
        vp_objs.append(obj)

    for name, fn, loc in arch_specs:
        me = fn()
        for m in arch_mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(name, me)
        scene.collection.objects.link(obj)
        obj.location = Vector(loc)
        arch_objs.append(obj)

    bpy.context.view_layer.update()
    setup_uvs_and_sharps(vp_objs)
    setup_uvs_and_sharps(arch_objs)

    tex_vp = bake_atlas_group(vp_objs, "T_CityVehiclesProps", "M_CityVehiclesProps_Atlas", res=2048)
    tex_arch = bake_atlas_group(arch_objs, "T_CityArchitecture", "M_CityArchitecture_Atlas", res=2048)

    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)

    import qa_check
    import export_asset

    all_objs = vp_objs + arch_objs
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

    beauty1 = EVIDENCE_DIR / "CityStreets_VehiclesProps_beauty.png"
    beauty2 = EVIDENCE_DIR / "CityStreets_ArchMetro_beauty.png"
    render_beauty_shot(beauty1, (-3.0, -23.0, 8.5), (-1.5, 0.0, 1.8), lens=26)
    render_beauty_shot(beauty2, (16.5, -18.0, 8.5), (16.5, 6.0, 3.5), lens=26)

    if failed:
        print("QA_FAILED:", json.dumps(failed, indent=2))
        sys.exit(2)

    exp = export_asset.run(
        preset="unity",
        objects=[o.name for o in all_objs],
        batch=True,
        out=str(EXPORT_DIR / "City.fbx"),
        no_anim=True,
    )
    print("EXPORT_REPORT:", json.dumps(exp, indent=2))
    print("BEAUTIES:", str(beauty1), str(beauty2))
    print("TEXTURES_VP:", json.dumps(tex_vp))
    print("TEXTURES_ARCH:", json.dumps(tex_arch))


if __name__ == "__main__":
    run()
