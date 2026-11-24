"""Build, bake PBR 2048px atlas, QA-check (0 errors), and export IndustrialProps_Kit for Unity URP.

Produces:
  - ArtSource/Environment/IndustrialProps_Kit.blend
  - Game/Assets/_Project/Art/Environment/Industrial/Prop_*.fbx (9 hero industrial props)
  - Game/Assets/_Project/Art/Environment/Industrial/Textures/T_IndustrialProps_*.png
  - Review contact sheets + Cycles beauty render in Docs/Tests/Evidence/CAMPAIGN-ENV-01/
"""
from math import cos, pi, radians, sin
from pathlib import Path
import json
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_OUT = ROOT / "ArtSource/Environment/IndustrialProps_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Industrial"
TEX_DIR = EXPORT_DIR / "Textures"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/CAMPAIGN-ENV-01"

for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))


def fix_all_island_normals(bm):
    """Guarantee every closed connected mesh island has positive signed volume (outward normals)."""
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


def add_box(bm, center, size, rot_euler=(0, 0, 0), mat_idx=0, bevel=0.0, bevel_segs=2):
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


def add_bent_tube(bm, points, radius, segs=10, mat_idx=0, cap_start=True, cap_end=True, closed_loop=False):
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
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
        b = t.cross(ref).normalized()
        n = b.cross(t).normalized()
        rings.append([p + (b * cos(2 * pi * s / segs) + n * sin(2 * pi * s / segs)) * radius for s in range(segs)])
    add_loft(bm, rings, mat_idx=mat_idx, cap_start=cap_start, cap_end=cap_end, closed_loop=closed_loop)


M_CONT_TEAL = 0
M_STEEL_DARK = 1
M_GEN_YELLOW = 2
M_CONCRETE = 3
M_HAZARD_RED = 4
M_WOOD = 5
M_CRATE_OLIVE = 6
M_RUBBER = 7
M_AMBER_EMIT = 8
M_FUNGAL_MUD = 9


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


def build_shipping_container():
    """ISO 20-ft hero shipping container (6.06 x 2.44 x 2.59 m), zero floating ribs, zero coplanar rails."""
    bm = bmesh.new()
    L, W, H = 6.06, 2.44, 2.59
    hl, hw = L * 0.5, W * 0.5

    # Core structural shell (roof at 2.52, bottom at 0.08 so roof ribs & frame rails overlap cleanly)
    add_box(bm, (0, 0, H * 0.5), (L - 0.14, W - 0.14, H - 0.14), mat_idx=M_CONT_TEAL, bevel=0.015, bevel_segs=1)

    # Perimeter structural rails cleanly terminating inside corner posts (no coplanar overlap with posts/castings!)
    for sz in (0.10, H - 0.095):
        for sy in (-hw + 0.085, hw - 0.085):
            add_box(bm, (0, sy, sz), (L - 0.34, 0.15, 0.16), mat_idx=M_CONT_TEAL, bevel=0.014, bevel_segs=1)
        for sx in (-hl + 0.085, hl - 0.085):
            add_box(bm, (sx, 0, sz), (0.15, W - 0.34, 0.16), mat_idx=M_CONT_TEAL, bevel=0.014, bevel_segs=1)

    # 4 corner posts + 8 proud ISO corner castings (larger footprint 0.22x0.22x0.21)
    for sx in (-hl + 0.095, hl - 0.095):
        for sy in (-hw + 0.095, hw - 0.095):
            add_box(bm, (sx, sy, H * 0.5), (0.18, 0.18, H - 0.36), mat_idx=M_CONT_TEAL, bevel=0.014, bevel_segs=1)
            for sz in (0.105, H - 0.105):
                add_box(bm, (sx, sy, sz), (0.22, 0.22, 0.21), mat_idx=M_STEEL_DARK, bevel=0.015, bevel_segs=1)

    # 18 vertical corrugation ribs per side + 9 roof ribs firmly embedded into roof deck (z=2.535, h=0.09 -> bottom 2.49 < 2.525)
    rib_xs = np.linspace(-hl + 0.34, hl - 0.34, 18)
    for x in rib_xs:
        for sy in (-1, 1):
            add_box(bm, (float(x), sy * (hw - 0.055), H * 0.5), (0.15, 0.10, H - 0.34),
                    mat_idx=M_CONT_TEAL, bevel=0.016, bevel_segs=1)
    for x in rib_xs[::2]:
        add_box(bm, (float(x), 0.0, H - 0.065), (0.18, W - 0.32, 0.09),
                mat_idx=M_CONT_TEAL, bevel=0.012, bevel_segs=1)
    for y in np.linspace(-hw + 0.32, hw - 0.32, 7):
        add_box(bm, (-hl + 0.055, float(y), H * 0.5), (0.10, 0.16, H - 0.34),
                mat_idx=M_CONT_TEAL, bevel=0.014, bevel_segs=1)

    # Forklift pockets protruding slightly from bottom side rails
    for fx in (-1.05, 1.05):
        for sy in (-1, 1):
            add_box(bm, (fx, sy * (hw - 0.04), 0.10), (0.42, 0.12, 0.11), mat_idx=M_STEEL_DARK, bevel=0.01)

    # Double rear cargo doors (+X end) with center gasket, hinges, 4 vertical cam-locking rods & handles
    add_box(bm, (hl - 0.035, 0.0, H * 0.5), (0.06, 0.04, H - 0.32), mat_idx=M_RUBBER)
    for sy_door in (-1, 1):
        add_box(bm, (hl - 0.045, sy_door * 0.54, H * 0.5), (0.08, 1.00, H - 0.36),
                mat_idx=M_CONT_TEAL, bevel=0.012, bevel_segs=1)
        for hz in (0.40, 1.00, 1.60, 2.20):
            add_box(bm, (hl + 0.012, sy_door * (hw - 0.14), hz), (0.09, 0.11, 0.09), mat_idx=M_STEEL_DARK, bevel=0.01)
    for ly in (-0.78, -0.26, 0.26, 0.78):
        add_cyl(bm, (hl + 0.035, ly, 0.18), (hl + 0.035, ly, H - 0.18), 0.022, 0.022, segs=10, mat_idx=M_STEEL_DARK)
        for bz in (0.24, 0.95, 1.75, H - 0.24):
            add_box(bm, (hl + 0.012, ly, bz), (0.085, 0.072, 0.08), mat_idx=M_STEEL_DARK, bevel=0.008)
        add_box(bm, (hl + 0.055, ly + (0.14 if ly < 0 else -0.14), 1.15), (0.04, 0.26, 0.045),
                mat_idx=M_GEN_YELLOW, bevel=0.006)

    # Side placard & hazard stripes (firmly embedded into outer rib faces)
    for sy in (-1, 1):
        add_box(bm, (1.85, sy * (hw - 0.002), 1.85), (0.85, 0.04, 0.42), mat_idx=M_GEN_YELLOW, bevel=0.006)
        add_box(bm, (-2.15, sy * (hw - 0.002), 0.52), (0.65, 0.04, 0.16), mat_idx=M_HAZARD_RED, bevel=0.005)

    def wear(co):
        r = 0.45 if co.z < 0.35 or co.z > 2.38 else 0.10
        g = 0.55 if co.z < 0.22 else 0.0
        return (r, g, 0.0)

    return finalize_mesh(bm, "Prop_ShippingContainer_Hero", wear_fn=wear)


def build_diesel_generator():
    """Industrial standby diesel generator (2.60 x 1.15 x 1.55 m), cleanly stepped overlaps."""
    bm = bmesh.new()

    # Heavy welded I-beam steel skid + mounts
    add_box(bm, (0, 0, 0.11), (2.56, 1.12, 0.22), mat_idx=M_STEEL_DARK, bevel=0.016)
    for sx in (-1.15, 1.15):
        for sy in (-0.49, 0.49):
            add_box(bm, (sx, sy, 0.225), (0.16, 0.12, 0.09), mat_idx=M_RUBBER, bevel=0.01)
    for fx in (-0.58, 0.58):
        add_box(bm, (fx, 0, 0.095), (0.28, 1.16, 0.10), mat_idx=M_RUBBER, bevel=0.008)

    # Acoustic steel canopy embedded 20mm into skid top (bottom z=0.20, top z=1.44 -> zero coplanar!)
    add_box(bm, (0.04, 0, 0.82), (2.32, 1.04, 1.24), mat_idx=M_GEN_YELLOW, bevel=0.03, bevel_segs=2)
    add_box(bm, (0.04, 0, 1.465), (2.38, 1.08, 0.11), mat_idx=M_STEEL_DARK, bevel=0.02)
    add_box(bm, (0.04, 0, 1.59), (0.36, 0.08, 0.18), mat_idx=M_STEEL_DARK, bevel=0.012)

    # Front radiator exhaust grille + louvers
    add_box(bm, (-1.13, 0, 0.85), (0.18, 0.84, 0.92), mat_idx=M_STEEL_DARK, bevel=0.018)
    for lz in np.linspace(0.47, 1.23, 9):
        add_box(bm, (-1.21, 0, float(lz)), (0.07, 0.74, 0.032),
                rot_euler=(0, radians(28), 0), mat_idx=M_STEEL_DARK, bevel=0.004)

    # Side access doors + recessed latches + cooling louvers (stepped cleanly in Y -> zero coplanar!)
    for sy in (-1, 1):
        for dx in (-0.48, 0.42):
            add_box(bm, (dx, sy * 0.525, 0.81), (0.78, 0.055, 0.94), mat_idx=M_GEN_YELLOW, bevel=0.012)
            add_box(bm, (dx + 0.28, sy * 0.562, 0.81), (0.08, 0.032, 0.12), mat_idx=M_STEEL_DARK, bevel=0.006)
            for lz in (0.45, 0.53, 0.61, 0.69):
                add_box(bm, (dx - 0.06, sy * 0.558, lz), (0.46, 0.030, 0.028),
                        rot_euler=(radians(-sy * 25), 0, 0), mat_idx=M_STEEL_DARK, bevel=0.004)

    # Side electrical control cabinet + illuminated display + red E-stop + breakers
    add_box(bm, (0.98, 0.525, 0.96), (0.44, 0.105, 0.54), mat_idx=M_STEEL_DARK, bevel=0.012)
    add_box(bm, (0.98, 0.585, 1.06), (0.30, 0.032, 0.20), mat_idx=M_AMBER_EMIT, bevel=0.005)
    add_cyl(bm, (0.86, 0.555, 0.80), (0.86, 0.635, 0.80), 0.044, 0.052, segs=12, mat_idx=M_HAZARD_RED)
    for bx in (0.98, 1.06, 1.12):
        add_box(bm, (bx, 0.585, 0.80), (0.03, 0.042, 0.06), mat_idx=M_RUBBER, bevel=0.004)

    # Roof muffler + vertical exhaust pipe + attached rain cap with hinge bracket (zero floating!)
    add_cyl(bm, (-0.75, 0.0, 1.64), (0.25, 0.0, 1.64), 0.16, 0.16, segs=18, mat_idx=M_STEEL_DARK)
    for mx in (-0.52, 0.02):
        add_box(bm, (mx, 0.0, 1.545), (0.08, 0.24, 0.17), mat_idx=M_STEEL_DARK, bevel=0.008)
    add_cyl(bm, (-0.65, 0.0, 1.66), (-0.65, 0.0, 2.08), 0.062, 0.058, segs=14, mat_idx=M_STEEL_DARK)
    add_box(bm, (-0.70, 0.0, 2.07), (0.05, 0.05, 0.07), mat_idx=M_STEEL_DARK, bevel=0.005)
    add_box(bm, (-0.64, 0.0, 2.095), (0.16, 0.15, 0.026),
            rot_euler=(0, radians(-16), 0), mat_idx=M_HAZARD_RED, bevel=0.004)

    # Rear terminal box & coiled feeder cable
    add_box(bm, (1.21, -0.18, 0.62), (0.16, 0.34, 0.30), mat_idx=M_STEEL_DARK, bevel=0.012)
    cable_pts = [
        (1.26, -0.18, 0.52), (1.36, -0.18, 0.38), (1.40, 0.05, 0.18),
        (1.36, 0.28, 0.06), (1.18, 0.42, 0.05), (0.96, 0.48, 0.05),
    ]
    add_bent_tube(bm, cable_pts, 0.032, segs=10, mat_idx=M_RUBBER)

    def wear(co):
        r = 0.40 if co.z < 0.28 or (co.x < -0.45 and co.z > 1.45) else 0.08
        g = 0.35 if co.z < 0.16 else 0.0
        return (r, g, 0.0)

    return finalize_mesh(bm, "Prop_DieselGenerator", wear_fn=wear)


def build_jersey_barrier():
    bm = bmesh.new()
    profile_yz = [
        (-0.31, 0.00), (0.31, 0.00),
        (0.31, 0.10), (0.17, 0.34),
        (0.095, 0.90), (0.075, 0.92),
        (-0.075, 0.92), (-0.095, 0.90),
        (-0.17, 0.34), (-0.31, 0.10),
    ]
    xs = [-1.20, -1.16, -0.75, 0.0, 0.75, 1.16, 1.20]
    sections = [[(x, y * (0.97 if abs(x) > 1.18 else 1.0), z) for y, z in profile_yz] for x in xs]
    add_loft(bm, sections, mat_idx=M_CONCRETE, cap_start=True, cap_end=True, smooth=True)

    for fx in (-0.68, 0.68):
        add_box(bm, (fx, 0.0, 0.06), (0.28, 0.64, 0.10), mat_idx=M_STEEL_DARK, bevel=0.008)
    for sx in (-1, 1):
        add_cyl(bm, (sx * 1.16, 0.0, 0.45), (sx * 1.25, 0.0, 0.45), 0.032, 0.028, segs=10, mat_idx=M_STEEL_DARK)
    for idx, hx in enumerate(np.linspace(-0.88, 0.88, 5)):
        add_box(bm, (float(hx), 0.0, 0.80), (0.30, 0.22, 0.12),
                mat_idx=M_GEN_YELLOW if idx % 2 == 0 else M_HAZARD_RED, bevel=0.008)

    return finalize_mesh(bm, "Prop_JerseyBarrier",
                         wear_fn=lambda co: (0.35 if co.z > 0.76 else 0.10, 0.65 if co.z < 0.24 else 0.0, 0.0))


def build_hazard_drum():
    bm = bmesh.new()
    segs = 24
    profile = [
        (0.285, 0.00), (0.296, 0.015), (0.296, 0.045), (0.282, 0.06),
        (0.282, 0.27), (0.298, 0.29), (0.298, 0.32), (0.282, 0.34),
        (0.282, 0.54), (0.298, 0.56), (0.298, 0.59), (0.282, 0.61),
        (0.282, 0.82), (0.298, 0.84), (0.298, 0.875), (0.280, 0.88),
        (0.272, 0.855),
    ]
    sections = [[(cos(2 * pi * s / segs) * r, sin(2 * pi * s / segs) * r, z) for s in range(segs)]
                for r, z in profile]
    add_loft(bm, sections, mat_idx=M_HAZARD_RED, cap_start=True, cap_end=True, smooth=True)

    for f in bm.faces:
        cz = f.calc_center_median().z
        if 0.33 < cz < 0.55:
            f.material_index = M_GEN_YELLOW
        elif cz > 0.85:
            f.material_index = M_STEEL_DARK

    add_cyl(bm, (0.14, 0.0, 0.84), (0.14, 0.0, 0.885), 0.036, 0.034, segs=12, mat_idx=M_STEEL_DARK)
    add_cyl(bm, (-0.15, 0.04, 0.84), (-0.15, 0.04, 0.882), 0.020, 0.018, segs=10, mat_idx=M_STEEL_DARK)

    return finalize_mesh(bm, "Prop_HazardDrum",
                         wear_fn=lambda co: (0.55 if co.z < 0.14 or co.z > 0.80 else 0.12, 0.30 if co.z < 0.10 else 0.0, 0.0))


def build_cargo_pallet_crates():
    bm = bmesh.new()
    for sy in (-0.42, 0.0, 0.42):
        add_box(bm, (0.0, sy, 0.02), (1.20, 0.12, 0.025), mat_idx=M_WOOD, bevel=0.004, bevel_segs=1)
        for sx in (-0.52, 0.0, 0.52):
            add_box(bm, (sx, sy, 0.075), (0.14, 0.12, 0.095), mat_idx=M_WOOD, bevel=0.005, bevel_segs=1)
        add_box(bm, (0.0, sy, 0.125), (1.20, 0.12, 0.025), mat_idx=M_WOOD, bevel=0.004, bevel_segs=1)
    for sx in np.linspace(-0.52, 0.52, 6):
        add_box(bm, (float(sx), 0.0, 0.15), (0.15, 1.00, 0.026), mat_idx=M_WOOD, bevel=0.004, bevel_segs=1)

    def add_crate(center, size, yaw, mat_i):
        cx, cy, cz = center
        lx, ly, lz = size
        add_box(bm, (cx, cy, cz), (lx, ly, lz), (0, 0, yaw), mat_idx=mat_i, bevel=0.015)
        add_box(bm, (cx, cy, cz + lz * 0.44), (lx + 0.03, ly + 0.03, 0.07), (0, 0, yaw), mat_idx=mat_i, bevel=0.012)
        rot = Euler((0, 0, yaw), "XYZ").to_matrix()
        for rx in (-lx * 0.30, 0.0, lx * 0.30):
            for sgn in (-1, 1):
                p = Vector((cx, cy, cz)) + rot @ Vector((rx, sgn * (ly * 0.50), 0.0))
                add_box(bm, p, (0.045, 0.035, lz - 0.08), (0, 0, yaw), mat_idx=M_STEEL_DARK, bevel=0.005)
        for sgn in (-1, 1):
            p = Vector((cx, cy, cz + lz * 0.30)) + rot @ Vector((sgn * lx * 0.25, ly * 0.515, 0.0))
            add_box(bm, p, (0.055, 0.03, 0.10), (0, 0, yaw), mat_idx=M_GEN_YELLOW, bevel=0.005)

    add_crate((-0.26, 0.02, 0.40), (0.58, 0.84, 0.49), radians(2), M_CRATE_OLIVE)
    add_crate((0.31, -0.02, 0.37), (0.50, 0.82, 0.43), radians(-3), M_STEEL_DARK)
    add_crate((-0.06, 0.0, 0.82), (0.72, 0.58, 0.38), radians(7), M_CRATE_OLIVE)

    for sx in (-0.28, 0.24):
        strap_pts = [
            (sx, -0.49, 0.14), (sx, -0.46, 0.65),
            (sx, -0.32, 1.02), (sx, 0.32, 1.02),
            (sx, 0.46, 0.65), (sx, 0.49, 0.14),
        ]
        add_bent_tube(bm, strap_pts, 0.016, segs=8, mat_idx=M_RUBBER)

    return finalize_mesh(bm, "Prop_CargoPallet_Crates",
                         wear_fn=lambda co: (0.25 if co.z > 0.60 else 0.08, 0.45 if co.z < 0.16 else 0.0, 0.0))


def build_junction_box_cables():
    """Electrical NEMA cabinet + conduits + sagging cables (stepped caps/radii -> zero z-fighting)."""
    bm = bmesh.new()

    # Backplate cleanly offset behind cabinet (-0.01..+0.05 vs cabinet -0.02..-0.30 -> 1 cm solid embed)
    add_box(bm, (0.0, 0.02, 0.48), (0.72, 0.06, 0.96), mat_idx=M_STEEL_DARK, bevel=0.01)
    add_box(bm, (0.0, -0.15, 0.50), (0.62, 0.30, 0.80), mat_idx=M_CONT_TEAL, bevel=0.018)
    # Hinged front door embedded 15mm into cabinet front (y=-0.305, thick 0.045)
    add_box(bm, (0.0, -0.305, 0.50), (0.56, 0.045, 0.74), mat_idx=M_CONT_TEAL, bevel=0.012)
    add_box(bm, (0.0, -0.33, 0.64), (0.24, 0.025, 0.18), mat_idx=M_GEN_YELLOW, bevel=0.004)
    add_cyl(bm, (-0.18, -0.31, 0.78), (-0.18, -0.348, 0.78), 0.026, 0.022, segs=10, mat_idx=M_AMBER_EMIT)
    # Side rotary disconnect switch
    add_box(bm, (0.33, -0.14, 0.54), (0.09, 0.08, 0.14), mat_idx=M_STEEL_DARK, bevel=0.008)
    add_box(bm, (0.39, -0.14, 0.62), (0.04, 0.045, 0.22),
            rot_euler=(radians(-20), 0, 0), mat_idx=M_HAZARD_RED, bevel=0.006)

    # Top & bottom conduits with distinct stepped Z endpoints and radii (zero coplanar caps!)
    for cx in (-0.16, 0.0, 0.16):
        add_cyl(bm, (cx, -0.12, 0.84), (cx, -0.12, 1.18), 0.024, 0.024, segs=10, mat_idx=M_STEEL_DARK)
        add_cyl(bm, (cx, -0.12, 0.875), (cx, -0.12, 0.945), 0.040, 0.040, segs=10, mat_idx=M_STEEL_DARK)
        add_cyl(bm, (cx, -0.12, 0.15), (cx, -0.12, 0.00), 0.030, 0.030, segs=10, mat_idx=M_STEEL_DARK)

    # Heavy rubber feeder cables exiting cleanly from lower side of bottom conduits
    c1 = [(-0.16, -0.12, 0.08), (-0.28, -0.16, 0.04), (-0.55, -0.12, 0.026), (-0.82, -0.06, 0.026)]
    c2 = [(0.16, -0.12, 0.08), (0.28, -0.20, 0.04), (0.52, -0.14, 0.026), (0.78, -0.05, 0.026)]
    add_bent_tube(bm, c1, 0.020, segs=8, mat_idx=M_RUBBER)
    add_bent_tube(bm, c2, 0.020, segs=8, mat_idx=M_RUBBER)

    return finalize_mesh(bm, "Prop_JunctionBox_Cables",
                         wear_fn=lambda co: (0.28 if co.z < 0.18 else 0.08, 0.0, 0.0))


def build_emergency_beacon():
    """Industrial strobe beacon with clean closed torus guard ring & top finial (zero degenerate faces)."""
    bm = bmesh.new()

    add_cyl(bm, (0, 0, 0.00), (0, 0, 0.065), 0.19, 0.17, segs=16, mat_idx=M_STEEL_DARK)
    for i in range(4):
        a = i * pi * 0.5 + radians(45)
        add_cyl(bm, (cos(a) * 0.145, sin(a) * 0.145, 0.045), (cos(a) * 0.145, sin(a) * 0.145, 0.082),
                0.016, 0.016, segs=8, mat_idx=M_STEEL_DARK)
    add_cyl(bm, (0, 0, 0.05), (0, 0, 0.245), 0.12, 0.13, segs=16, mat_idx=M_GEN_YELLOW)
    add_cyl(bm, (0, 0, 0.225), (0, 0, 0.295), 0.148, 0.148, segs=16, mat_idx=M_STEEL_DARK)
    add_cyl(bm, (0.09, 0, 0.14), (0.24, 0, 0.14), 0.032, 0.032, segs=10, mat_idx=M_STEEL_DARK)

    # Emissive amber Fresnel dome lens
    segs = 20
    dome_prof = [
        (0.114, 0.275), (0.118, 0.42), (0.112, 0.54),
        (0.092, 0.61), (0.056, 0.645), (0.022, 0.660),
    ]
    dome_sections = [[(cos(2 * pi * s / segs) * r, sin(2 * pi * s / segs) * r, z) for s in range(segs)]
                     for r, z in dome_prof]
    add_loft(bm, dome_sections, mat_idx=M_AMBER_EMIT, cap_start=True, cap_end=True, smooth=True)

    # Top guard finial cap (clean anchor for the 6 cage ribs so they never pinch to a single degenerate point!)
    add_cyl(bm, (0, 0, 0.655), (0, 0, 0.695), 0.045, 0.035, segs=12, mat_idx=M_STEEL_DARK)

    for i in range(6):
        a = 2 * pi * i / 6
        ca, sa = cos(a), sin(a)
        rib_pts = [
            (ca * 0.136, sa * 0.136, 0.265),
            (ca * 0.140, sa * 0.140, 0.535),
            (ca * 0.106, sa * 0.106, 0.635),
            (ca * 0.032, sa * 0.032, 0.678),
        ]
        add_bent_tube(bm, rib_pts, 0.011, segs=8, mat_idx=M_STEEL_DARK)

    # True closed circular torus loop (18 unique points, closed_loop=True -> zero duplicate seam!)
    ring_pts = [(cos(2 * pi * s / 18) * 0.140, sin(2 * pi * s / 18) * 0.140, 0.46) for s in range(18)]
    add_bent_tube(bm, ring_pts, 0.011, segs=8, mat_idx=M_STEEL_DARK, closed_loop=True)

    return finalize_mesh(bm, "Prop_EmergencyBeacon")


def build_fungal_fracture_skirt():
    bm = bmesh.new()
    rng = random.Random(707)
    segs = 20

    def make_ring(rx, ry, z_base, jitter_r, jitter_z):
        pts = []
        for s in range(segs):
            a = 2.0 * pi * s / segs
            wave = 1.0 + 0.12 * sin(a * 3.0 + 0.4) + 0.08 * cos(a * 5.0 - 0.7)
            r_j = wave + rng.uniform(-jitter_r, jitter_r)
            z_j = z_base + rng.uniform(-jitter_z, jitter_z)
            pts.append((cos(a) * rx * r_j, sin(a) * ry * r_j, max(0.0, z_j)))
        return pts

    outer_bot = make_ring(1.38, 1.18, 0.00, 0.06, 0.00)
    outer_top = make_ring(1.26, 1.06, 0.035, 0.06, 0.012)
    lip_top = make_ring(0.84, 0.70, 0.155, 0.09, 0.045)
    inner_drop = make_ring(0.62, 0.50, 0.025, 0.06, 0.010)

    rings_v = [[bm.verts.new(Vector(p)) for p in ring] for ring in (outer_bot, outer_top, lip_top, inner_drop)]
    for r_idx in range(3):
        r0, r1 = rings_v[r_idx], rings_v[r_idx + 1]
        mat_i = M_CONCRETE if r_idx == 0 else M_FUNGAL_MUD
        for j in range(segs):
            jn = (j + 1) % segs
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.material_index = mat_i
            f.smooth = True

    c_top = bm.verts.new(Vector((0.0, 0.0, 0.018)))
    c_bot = bm.verts.new(Vector((0.0, 0.0, 0.0)))
    for j in range(segs):
        jn = (j + 1) % segs
        f_in = bm.faces.new((rings_v[3][j], rings_v[3][jn], c_top))
        f_in.material_index = M_FUNGAL_MUD
        f_in.smooth = True
        f_bot = bm.faces.new((rings_v[0][jn], rings_v[0][j], c_bot))
        f_bot.material_index = M_CONCRETE
        f_bot.smooth = False

    for i in range(7):
        a = 2.0 * pi * i / 7.0 + rng.uniform(-0.2, 0.2)
        px, py = cos(a) * rng.uniform(0.75, 1.02), sin(a) * rng.uniform(0.62, 0.86)
        add_box(bm, (px, py, 0.09), (rng.uniform(0.32, 0.52), rng.uniform(0.24, 0.40), 0.11),
                rot_euler=(radians(rng.uniform(-20, 20)), radians(rng.uniform(-20, 20)), a),
                mat_idx=M_CONCRETE, bevel=0.015, bevel_segs=1)

    def wear(co):
        dist = (co.x * co.x / 1.8 + co.y * co.y / 1.4) ** 0.5
        spore = max(0.0, min(1.0, 1.15 - dist * 0.9))
        moss = max(0.0, min(0.7, 0.85 - dist * 0.7))
        return (0.15 * spore, moss, spore)

    return finalize_mesh(bm, "Prop_FungalFractureSkirt", wear_fn=wear)


def build_safety_sign():
    """Freestanding quarantine/hazard A-frame sign with stripes firmly embedded on tilted sign face."""
    bm = bmesh.new()
    for sx in (-0.30, 0.30):
        add_cyl(bm, (sx, -0.22, 0.01), (sx, -0.02, 0.96), 0.018, 0.018, segs=10, mat_idx=M_STEEL_DARK)
        add_cyl(bm, (sx, 0.22, 0.01), (sx, 0.02, 0.96), 0.018, 0.018, segs=10, mat_idx=M_STEEL_DARK)
        add_box(bm, (sx, 0.0, 0.025), (0.06, 0.48, 0.05), mat_idx=M_RUBBER, bevel=0.008)
    add_cyl(bm, (-0.30, 0.0, 0.95), (0.30, 0.0, 0.95), 0.020, 0.020, segs=10, mat_idx=M_STEEL_DARK)
    add_box(bm, (0.0, 0.0, 0.24), (0.58, 0.36, 0.03), mat_idx=M_STEEL_DARK, bevel=0.005)

    # Panel center at (0, sy * 0.095, 0.62) rotated by rot_x = -sy * 12 deg.
    # Use panel local-to-world transform so header & footer bars sit flush INSIDE the panel (zero floating!)
    for sy in (-1, 1):
        ang = radians(sy * 12.0)  # Top leans inward toward y=0 as z increases
        panel_rot = Euler((ang, 0, 0), "XYZ").to_matrix()
        panel_center = Vector((0.0, sy * 0.095, 0.62))
        add_box(bm, panel_center, (0.60, 0.026, 0.58), rot_euler=(ang, 0, 0), mat_idx=M_GEN_YELLOW, bevel=0.006)
        p_top = panel_center + panel_rot @ Vector((0.0, sy * 0.012, 0.18))
        p_bot = panel_center + panel_rot @ Vector((0.0, sy * 0.012, -0.16))
        add_box(bm, p_top, (0.54, 0.022, 0.12), rot_euler=(ang, 0, 0), mat_idx=M_HAZARD_RED, bevel=0.004)
        add_box(bm, p_bot, (0.54, 0.022, 0.08), rot_euler=(ang, 0, 0), mat_idx=M_STEEL_DARK, bevel=0.004)

    return finalize_mesh(bm, "Prop_SafetySign")


def make_proc_mat(name, rgb, metallic, roughness, scale=6.0, grunge=0.18, bump=0.18, emit=None, emit_s=0.0):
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
    ao.inputs["Distance"].default_value = 0.35
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.32
    nt.links.new(mix.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.08, roughness - 0.15)
    mr.inputs["To Max"].default_value = min(0.96, roughness + 0.15)
    nt.links.new(n1.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metallic

    if bump > 0:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.008
        nt.links.new(n2.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

    if emit and emit_s > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s

    mat.diffuse_color = (*rgb, 1.0)
    return mat


def create_source_materials():
    return [
        make_proc_mat("Src_ContTeal", (0.14, 0.23, 0.26), 0.15, 0.56, 3.2, 0.24, 0.16),
        make_proc_mat("Src_SteelDark", (0.24, 0.26, 0.28), 0.85, 0.42, 5.5, 0.22, 0.20),
        make_proc_mat("Src_GenYellow", (0.68, 0.45, 0.07), 0.08, 0.48, 4.5, 0.22, 0.14),
        make_proc_mat("Src_Concrete", (0.36, 0.37, 0.36), 0.0, 0.86, 5.0, 0.26, 0.34),
        make_proc_mat("Src_HazardRed", (0.54, 0.11, 0.08), 0.10, 0.50, 4.8, 0.22, 0.14),
        make_proc_mat("Src_Wood", (0.36, 0.24, 0.13), 0.0, 0.82, 7.0, 0.24, 0.30),
        make_proc_mat("Src_CrateOlive", (0.18, 0.22, 0.14), 0.04, 0.60, 5.0, 0.18, 0.16),
        make_proc_mat("Src_Rubber", (0.06, 0.064, 0.068), 0.0, 0.78, 8.0, 0.14, 0.20),
        make_proc_mat("Src_AmberEmit", (0.98, 0.56, 0.06), 0.0, 0.18, 4.0, 0.05, 0.05,
                      emit=(1.0, 0.55, 0.06), emit_s=6.0),
        make_proc_mat("Src_FungalMud", (0.11, 0.09, 0.08), 0.0, 0.46, 6.0, 0.32, 0.38),
    ]


def configure_cycles_safe(scene, samples=12):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    print("[Cycles] Using CPU (deterministic bake)")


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


def bake_atlas(objs, res=2048):
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    configure_cycles_safe(scene, samples=12)

    scene.render.bake.use_clear = True
    scene.render.bake.margin = 16
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True

    def mk(name, cs):
        im = bpy.data.images.new(name, width=res, height=res, alpha=False, float_buffer=False)
        im.colorspace_settings.name = cs
        return im

    img_bc = mk("T_IndustrialProps_BaseColor", "sRGB")
    img_r = mk("T_IndustrialProps_Rough_tmp", "Non-Color")
    img_m = mk("T_IndustrialProps_Metal_tmp", "Non-Color")
    img_n = mk("T_IndustrialProps_Normal", "Non-Color")
    img_ao = mk("T_IndustrialProps_AO", "Non-Color")
    img_em = mk("T_IndustrialProps_Emission", "sRGB")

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

    def run_bake(btype, im, samples=8):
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
    run_bake("NORMAL", img_n, 8)
    run_bake("EMIT", img_em, 6)
    run_bake("AO", img_ao, 20)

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

    img_ms = bpy.data.images.new("T_IndustrialProps_MetallicSmoothness", width=res, height=res, alpha=True)
    img_ms.colorspace_settings.name = "Non-Color"
    img_ms.pixels.foreach_set(ms.ravel())

    paths = {}
    for im, fn in (
        (img_bc, "T_IndustrialProps_BaseColor.png"),
        (img_n, "T_IndustrialProps_Normal.png"),
        (img_ms, "T_IndustrialProps_MetallicSmoothness.png"),
        (img_ao, "T_IndustrialProps_AO.png"),
        (img_em, "T_IndustrialProps_Emission.png"),
    ):
        fp = TEX_DIR / fn
        im.filepath_raw = str(fp)
        im.file_format = "PNG"
        im.save()
        paths[fn] = str(fp)

    bpy.data.images.remove(img_r)
    bpy.data.images.remove(img_m)
    return img_bc, img_n, img_ms, img_ao, img_em, paths


def assign_shared_material(objs, img_bc, img_n, img_ms, img_em):
    mat = bpy.data.materials.new("M_IndustrialProps_Atlas")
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


def render_kit_beauty_shot(out_path):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("KitBeautyWorld")
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.09, 0.11, 0.14, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    key_data = bpy.data.lights.new("KeySun", type="SUN")
    key_data.energy = 3.2
    key_data.color = (1.0, 0.94, 0.85)
    key = bpy.data.objects.new("KeySun", key_data)
    key.rotation_euler = Euler((radians(50), 0, radians(32)), "XYZ")
    scene.collection.objects.link(key)

    cam_data = bpy.data.cameras.new("KitCam")
    cam_data.lens = 38
    cam = bpy.data.objects.new("KitCam", cam_data)
    cam.location = Vector((4.5, -14.2, 5.2))
    cam.rotation_euler = (Vector((2.2, -0.4, 1.1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
    scene.name = "IndustrialProps_Kit"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = "AgX"

    src_mats = create_source_materials()
    specs = [
        ("Prop_ShippingContainer_Hero", build_shipping_container, (-6.5, 0.0, 0.0)),
        ("Prop_DieselGenerator", build_diesel_generator, (-1.0, 0.0, 0.0)),
        ("Prop_JerseyBarrier", build_jersey_barrier, (2.6, 0.0, 0.0)),
        ("Prop_HazardDrum", build_hazard_drum, (4.8, 0.0, 0.0)),
        ("Prop_CargoPallet_Crates", build_cargo_pallet_crates, (6.5, 0.0, 0.0)),
        ("Prop_JunctionBox_Cables", build_junction_box_cables, (8.6, 0.0, 0.0)),
        ("Prop_EmergencyBeacon", build_emergency_beacon, (10.2, 0.0, 0.0)),
        ("Prop_SafetySign", build_safety_sign, (11.6, 0.0, 0.0)),
        ("Prop_FungalFractureSkirt", build_fungal_fracture_skirt, (2.6, -3.6, 0.0)),
    ]

    objs = []
    for name, fn, loc in specs:
        me = fn()
        for m in src_mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(name, me)
        scene.collection.objects.link(obj)
        obj.location = Vector(loc)
        objs.append(obj)

    bpy.context.view_layer.update()
    setup_uvs_and_sharps(objs)
    img_bc, img_n, img_ms, img_ao, img_em, tex_paths = bake_atlas(objs, res=2048)
    assign_shared_material(objs, img_bc, img_n, img_ms, img_em)

    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)

    import qa_check
    import export_asset

    qa_summary = {}
    failed = []
    for obj in objs:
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

    beauty_path = EVIDENCE_DIR / "IndustrialProps_Kit_beauty.png"
    render_kit_beauty_shot(beauty_path)

    if failed:
        print("QA_FAILED:", json.dumps(failed, indent=2))
        sys.exit(2)

    exp = export_asset.run(
        preset="unity",
        objects=[o.name for o in objs],
        batch=True,
        out=str(EXPORT_DIR / "Prop.fbx"),
        no_anim=True,
    )
    print("EXPORT_REPORT:", json.dumps(exp, indent=2))
    print("BEAUTY:", str(beauty_path))
    print("TEXTURES:", json.dumps(tex_paths))


if __name__ == "__main__":
    run()
