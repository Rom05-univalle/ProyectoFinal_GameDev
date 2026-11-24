"""Build, bake PBR 2048px textures, QA-check (0 errors), and export Hero_InsertionHeli for Unity URP.

Produces:
  - ArtSource/Environment/Hero_InsertionHeli.blend
  - Game/Assets/_Project/Art/Environment/Industrial/Hero_InsertionHeli.fbx
  - Game/Assets/_Project/Art/Environment/Industrial/Textures/T_HeroHeli_*.png
  - Review contact sheets + EEVEE beauty render in Docs/Tests/Evidence/CAMPAIGN-ENV-01/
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
BLEND_OUT = ROOT / "ArtSource/Environment/Hero_InsertionHeli.blend"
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
        island_faces = []
        stack = [f]
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            island_faces.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
        # Signed volume of island via fan triangulation around origin
        vol = 0.0
        for fi in island_faces:
            vs = [v.co for v in fi.verts]
            v0 = vs[0]
            for k in range(1, len(vs) - 1):
                vol += v0.dot(vs[k].cross(vs[k + 1])) / 6.0
        if vol < 0.0:
            bmesh.ops.reverse_faces(bm, faces=island_faces)


def add_loft(bm, sections, mat_idx=0, cap_start=True, cap_end=True, face_mat_fn=None):
    """Create a clean closed manifold loft from ordered cross-section rings."""
    rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in sections]
    n = len(rings[0])
    created = []
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n):
            jn = (j + 1) % n
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.material_index = face_mat_fn(i, f) if face_mat_fn else mat_idx
            f.smooth = True
            created.append(f)
    if cap_start:
        f = bm.faces.new(list(reversed(rings[0])))
        f.material_index = face_mat_fn(0, f) if face_mat_fn else mat_idx
        f.smooth = False
        created.append(f)
    if cap_end:
        f = bm.faces.new(rings[-1])
        f.material_index = face_mat_fn(len(rings) - 2, f) if face_mat_fn else mat_idx
        f.smooth = False
        created.append(f)
    return created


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


def add_bent_tube(bm, points, radius, segs=12, mat_idx=0, cap_start=True, cap_end=True):
    pts = [Vector(p) for p in points]
    rings = []
    for idx, p in enumerate(pts):
        if idx == 0:
            t = (pts[1] - pts[0]).normalized()
        elif idx == len(pts) - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t1 = (pts[idx] - pts[idx - 1]).normalized()
            t2 = (pts[idx + 1] - pts[idx]).normalized()
            t = (t1 + t2).normalized()
            if t.length < 1e-4:
                t = t1
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
        b = t.cross(ref).normalized()
        n = b.cross(t).normalized()
        rings.append([p + (b * cos(2 * pi * s / segs) + n * sin(2 * pi * s / segs)) * radius for s in range(segs)])
    add_loft(bm, rings, mat_idx=mat_idx, cap_start=cap_start, cap_end=cap_end)


def heli_ring(y, w_bot, w_mid, w_top, z_bot, z_chine, z_shoulder, z_top):
    return [
        (w_bot * 0.42, y, z_bot),
        (w_bot * 0.92, y, z_bot + 0.09),
        (w_mid, y, z_chine),
        (w_mid * 0.95, y, z_shoulder),
        (w_top * 0.58, y, z_top),
        (-w_top * 0.58, y, z_top),
        (-w_mid * 0.95, y, z_shoulder),
        (-w_mid, y, z_chine),
        (-w_bot * 0.92, y, z_bot + 0.09),
        (-w_bot * 0.42, y, z_bot),
    ]


MAT_PAINT = 0       # Tactical matte dark olive-slate hull
MAT_STRIPE = 1      # Rescue weathered high-vis amber-orange
MAT_METAL = 2       # Brushed gunmetal / dark anodized steel
MAT_EXHAUST = 3     # Heat-stained dark titanium / soot
MAT_RUBBER = 4      # Matte charcoal rubber / grip / non-slip
MAT_WARN = 5        # Yellow/black warning markings
MAT_EMIT_RED = 6    # Red anti-collision beacon / nav light
MAT_EMIT_WHITE = 7  # Searchlight lens / strobe
MAT_GLASS = 8       # Armored dark tinted cockpit & cabin glass (separate material in Unity)


def build_fuselage_mesh():
    bm = bmesh.new()

    # 1. Main sculpted fuselage loft (facing -Y: nose at y=-4.65, aft taper at y=3.30)
    body_sections = [
        heli_ring(-4.65, 0.16, 0.24, 0.14, 1.05, 1.15, 1.28, 1.36),
        heli_ring(-4.25, 0.45, 0.62, 0.42, 0.92, 1.12, 1.38, 1.50),
        heli_ring(-3.55, 0.72, 0.94, 0.70, 0.84, 1.12, 1.50, 1.66),
        heli_ring(-2.85, 0.88, 1.08, 0.84, 0.80, 1.16, 1.66, 1.88),
        heli_ring(-1.95, 0.96, 1.14, 0.94, 0.78, 1.18, 2.08, 2.48),
        heli_ring(-0.80, 0.98, 1.16, 0.96, 0.78, 1.18, 2.18, 2.58),
        heli_ring(0.75, 0.98, 1.16, 0.96, 0.78, 1.18, 2.18, 2.58),
        heli_ring(1.95, 0.90, 1.08, 0.88, 0.82, 1.24, 2.14, 2.50),
        heli_ring(2.70, 0.56, 0.68, 0.54, 1.18, 1.48, 2.02, 2.34),
        heli_ring(3.30, 0.34, 0.42, 0.34, 1.44, 1.64, 1.98, 2.16),
    ]
    add_loft(bm, body_sections, mat_idx=MAT_PAINT, cap_start=True, cap_end=True)

    # 2. Flush sculpted cockpit windshield panes + integrated armored canopy brow & mullions
    # Slope from (-2.85, z=1.88) to (-1.95, z=2.48) => dz/dy = 0.60/0.90 => pitch ~ -34 deg from horizontal (56 deg from vertical)
    for sx in (-1, 1):
        # Armored front windshield glass tucked cleanly along nose slope (no protruding corners!)
        add_box(bm, (sx * 0.36, -2.42, 2.14), (0.58, 0.08, 0.78),
                rot_euler=(radians(-55), radians(sx * 6), radians(-sx * 10)),
                mat_idx=MAT_GLASS, bevel=0.012, bevel_segs=1)
        # Side cockpit door windows (proud by 2.5cm of cockpit side panel -> zero coplanar!)
        add_box(bm, (sx * 1.095, -1.76, 1.83), (0.14, 0.68, 0.48),
                rot_euler=(0, radians(sx * 4), radians(-sx * 4)),
                mat_idx=MAT_GLASS, bevel=0.012, bevel_segs=1)
        # Outer A-pillar mullion framing the windshield cleanly into the roof brow
        add_box(bm, (sx * 0.70, -2.42, 2.13), (0.09, 0.11, 0.86),
                rot_euler=(radians(-55), radians(sx * 10), radians(-sx * 8)),
                mat_idx=MAT_METAL, bevel=0.012)
    # Center windshield divider post, upper sun-visor brow & lower glare sill
    add_box(bm, (0.0, -2.44, 2.15), (0.11, 0.12, 0.86),
            rot_euler=(radians(-55), 0, 0), mat_idx=MAT_METAL, bevel=0.012)
    add_box(bm, (0.0, -1.96, 2.45), (1.46, 0.22, 0.12),
            rot_euler=(radians(-12), 0, 0), mat_idx=MAT_METAL, bevel=0.016)
    add_box(bm, (0.0, -2.84, 1.84), (1.54, 0.18, 0.10),
            rot_euler=(radians(-18), 0, 0), mat_idx=MAT_METAL, bevel=0.014)

    # 3. Overhead twin-turbine engine cowling & gearbox housing
    cowling_sections = [
        heli_ring(-1.35, 0.64, 0.72, 0.52, 2.40, 2.58, 2.86, 3.04),
        heli_ring(-0.60, 0.78, 0.86, 0.66, 2.42, 2.66, 3.00, 3.16),
        heli_ring(0.85, 0.78, 0.86, 0.66, 2.42, 2.66, 3.00, 3.16),
        heli_ring(1.90, 0.66, 0.74, 0.54, 2.38, 2.58, 2.86, 3.02),
        heli_ring(2.75, 0.36, 0.42, 0.30, 2.14, 2.30, 2.52, 2.64),
    ]
    add_loft(bm, cowling_sections, mat_idx=MAT_PAINT, cap_start=True, cap_end=True)

    for sx in (-1, 1):
        add_box(bm, (sx * 0.64, -1.06, 2.78), (0.36, 0.68, 0.36),
                rot_euler=(0, radians(sx * 6), 0), mat_idx=MAT_METAL, bevel=0.025)
        add_cyl(bm, (sx * 0.66, -1.43, 2.78), (sx * 0.66, -1.24, 2.78), 0.145, 0.165, segs=16, mat_idx=MAT_EXHAUST)
        add_cyl(bm, (sx * 0.54, 1.45, 2.78), (sx * 0.96, 2.15, 2.74), 0.21, 0.16, segs=16, mat_idx=MAT_EXHAUST)
        add_box(bm, (sx * 0.70, 1.65, 2.76), (0.28, 0.58, 0.32),
                rot_euler=(0, 0, radians(-sx * 24)), mat_idx=MAT_METAL, bevel=0.02)
        # Rescue stripe proudly offset from cowling wall slope (outer face at +/-0.885 -> zero coplanar!)
        add_box(bm, (sx * 0.82, 0.28, 2.80), (0.13, 1.62, 0.16), mat_idx=MAT_STRIPE, bevel=0.01)

    # Rotor transmission collar (steps cleanly below Heli_MainRotor shaft at z=3.42, no overlapping radii)
    add_cyl(bm, (0.0, 0.25, 3.00), (0.0, 0.25, 3.33), 0.35, 0.24, segs=20, mat_idx=MAT_METAL)

    # 4. Side troop sliding doors, windows, rescue stripe, rails & boarding steps
    for sx in (-1, 1):
        add_box(bm, (sx * 1.13, 0.15, 1.56), (0.09, 1.72, 1.24), mat_idx=MAT_PAINT, bevel=0.02)
        add_box(bm, (sx * 1.16, 0.15, 1.82), (0.07, 1.12, 0.50), mat_idx=MAT_GLASS, bevel=0.012, bevel_segs=1)
        add_box(bm, (sx * 1.07, 1.48, 1.82), (0.09, 0.58, 0.44),
                rot_euler=(0, 0, radians(sx * 6)), mat_idx=MAT_GLASS, bevel=0.012, bevel_segs=1)
        add_box(bm, (sx * 1.15, 0.15, 1.16), (0.08, 1.66, 0.18), mat_idx=MAT_STRIPE, bevel=0.01)
        add_box(bm, (sx * 1.12, 1.38, 1.56), (0.08, 1.40, 0.06),
                rot_euler=(0, 0, radians(sx * 5)), mat_idx=MAT_METAL, bevel=0.008)
        add_box(bm, (sx * 1.16, -0.35, 0.88), (0.24, 1.85, 0.06), mat_idx=MAT_RUBBER, bevel=0.01)
        for y_br in (-1.05, 0.35):
            add_box(bm, (sx * 0.96, y_br, 0.88), (0.34, 0.08, 0.07), mat_idx=MAT_METAL, bevel=0.008)
        add_box(bm, (sx * 1.19, -0.56, 1.52), (0.06, 0.16, 0.07), mat_idx=MAT_METAL, bevel=0.008)
        add_box(bm, (sx * 1.18, 1.55, 1.24), (0.22, 0.52, 0.24),
                rot_euler=(0, radians(sx * 12), radians(sx * 8)), mat_idx=MAT_METAL, bevel=0.02)

    # 5. Tapered angular tail boom + horizontal stabilizers + swept vertical fin
    tail_sections = [
        heli_ring(3.05, 0.36, 0.44, 0.34, 1.40, 1.60, 1.98, 2.18),
        heli_ring(4.25, 0.25, 0.30, 0.24, 1.56, 1.70, 1.98, 2.12),
        heli_ring(5.35, 0.18, 0.22, 0.18, 1.68, 1.78, 1.98, 2.08),
        heli_ring(6.05, 0.14, 0.16, 0.13, 1.76, 1.84, 1.98, 2.06),
    ]
    add_loft(bm, tail_sections, mat_idx=MAT_PAINT, cap_start=True, cap_end=True)

    add_box(bm, (0.0, 4.45, 2.14), (0.16, 2.60, 0.12),
            rot_euler=(radians(-2.5), 0, 0), mat_idx=MAT_METAL, bevel=0.015)
    add_box(bm, (0.0, 4.75, 1.87), (0.56, 0.34, 0.50), mat_idx=MAT_STRIPE, bevel=0.012)
    add_box(bm, (0.0, 5.15, 1.89), (0.50, 0.16, 0.46), mat_idx=MAT_WARN, bevel=0.01)

    for sx in (-1, 1):
        add_box(bm, (sx * 0.78, 5.12, 1.88), (1.36, 0.48, 0.08),
                rot_euler=(radians(4), radians(-sx * 3), radians(-sx * 8)), mat_idx=MAT_PAINT, bevel=0.015)
        add_box(bm, (sx * 1.42, 5.20, 1.92), (0.07, 0.56, 0.42),
                rot_euler=(radians(12), 0, 0), mat_idx=MAT_STRIPE, bevel=0.012)

    fin_sections = [
        [(0.14, 5.28, 1.82), (0.14, 6.08, 1.82), (-0.14, 6.08, 1.82), (-0.14, 5.28, 1.82)],
        [(0.11, 5.60, 2.48), (0.11, 6.32, 2.48), (-0.11, 6.32, 2.48), (-0.11, 5.60, 2.48)],
        [(0.07, 5.92, 3.22), (0.07, 6.52, 3.22), (-0.07, 6.52, 3.22), (-0.07, 5.92, 3.22)],
    ]
    add_loft(bm, fin_sections, mat_idx=MAT_PAINT, cap_start=True, cap_end=True)
    add_box(bm, (0.0, 6.20, 3.16), (0.18, 0.62, 0.22), mat_idx=MAT_STRIPE, bevel=0.015)
    add_cyl(bm, (0.0, 6.26, 3.24), (0.0, 6.26, 3.40), 0.055, 0.04, segs=12, mat_idx=MAT_EMIT_RED)
    # Tail gearbox hub dome (wider radius 0.16..0.125 so TailRotor shaft r=0.075 fits cleanly inside)
    add_cyl(bm, (0.05, 5.95, 2.76), (0.29, 5.95, 2.76), 0.16, 0.125, segs=16, mat_idx=MAT_METAL)
    add_box(bm, (0.0, 5.75, 1.56), (0.12, 0.54, 0.42),
            rot_euler=(radians(-24), 0, 0), mat_idx=MAT_PAINT, bevel=0.015)
    add_cyl(bm, (0.0, 5.82, 1.42), (0.0, 6.28, 1.24), 0.025, 0.02, segs=8, mat_idx=MAT_METAL)

    # 6. Nose details: FLIR chin turret, searchlight mount boss, pitot tubes, low-profile wire cutters, beacons
    add_cyl(bm, (0.0, -4.18, 0.96), (0.0, -4.18, 0.72), 0.14, 0.14, segs=14, mat_idx=MAT_METAL)
    add_box(bm, (0.0, -4.22, 0.68), (0.28, 0.28, 0.24), mat_idx=MAT_RUBBER, bevel=0.04)
    add_cyl(bm, (0.0, -4.34, 0.68), (0.0, -4.40, 0.68), 0.075, 0.065, segs=14, mat_idx=MAT_GLASS)
    # Searchlight mounting boss (wider radius 0.115 ending at z=0.79; Heli_Searchlight collar r=0.078 enters cleanly)
    add_cyl(bm, (0.0, -3.45, 0.96), (0.0, -3.45, 0.79), 0.125, 0.115, segs=14, mat_idx=MAT_METAL)
    for sx in (-1, 1):
        add_cyl(bm, (sx * 0.44, -4.25, 1.26), (sx * 0.44, -4.78, 1.24), 0.016, 0.010, segs=8, mat_idx=MAT_METAL)
    # Sleek low-profile wire strike cutter blades
    add_box(bm, (0.0, -1.78, 2.60), (0.035, 0.30, 0.20),
            rot_euler=(radians(32), 0, 0), mat_idx=MAT_METAL, bevel=0.005)
    add_box(bm, (0.0, -3.02, 0.72), (0.035, 0.32, 0.18),
            rot_euler=(radians(-24), 0, 0), mat_idx=MAT_METAL, bevel=0.005)
    add_box(bm, (0.0, 2.50, 2.66), (0.03, 0.24, 0.42),
            rot_euler=(radians(-26), 0, 0), mat_idx=MAT_RUBBER, bevel=0.005)
    add_box(bm, (0.0, 3.85, 2.34), (0.03, 0.18, 0.36),
            rot_euler=(radians(-20), 0, 0), mat_idx=MAT_RUBBER, bevel=0.005)
    add_cyl(bm, (0.0, 1.85, 2.96), (0.0, 1.85, 3.12), 0.065, 0.048, segs=12, mat_idx=MAT_EMIT_RED)
    add_cyl(bm, (0.0, 0.50, 0.80), (0.0, 0.50, 0.68), 0.065, 0.048, segs=12, mat_idx=MAT_EMIT_RED)

    # 7. Tactical landing skids (skid shoes rest cleanly at Z=0.0, skid tube sits cleanly above at Z=0.075)
    skid_r = 0.055
    skid_z = 0.075
    for sx in (-1, 1):
        x_skid = sx * 1.24
        skid_pts = [
            (x_skid, -2.85, skid_z + 0.34),
            (x_skid, -2.52, skid_z + 0.12),
            (x_skid, -2.18, skid_z),
            (x_skid, 1.65, skid_z),
            (x_skid, 1.92, skid_z + 0.04),
        ]
        add_bent_tube(bm, skid_pts, skid_r, segs=12, mat_idx=MAT_METAL)
        # Heavy rubberized ground wear shoes resting flush at z=0.0..0.05
        for y_shoe in (-1.65, 0.95):
            add_box(bm, (x_skid, y_shoe, 0.028), (0.145, 0.55, 0.056), mat_idx=MAT_RUBBER, bevel=0.008)
        for y_strut in (-1.45, 0.88):
            add_cyl(bm, (x_skid, y_strut, skid_z + 0.02),
                    (sx * 0.72, y_strut + 0.08, 0.90), 0.046, 0.050, segs=12, mat_idx=MAT_METAL)
            add_box(bm, (sx * 0.80, y_strut + 0.06, 0.84), (0.18, 0.22, 0.16), mat_idx=MAT_PAINT, bevel=0.02)
        # Diagonal brace offset slightly in Y to avoid coplanar contact with main front strut
        add_cyl(bm, (x_skid, -1.32, skid_z + 0.04),
                (sx * 0.88, -0.45, 0.84), 0.030, 0.030, segs=10, mat_idx=MAT_METAL)

    # Cross-tubes suspended cleanly just below fuselage belly (z=0.71, well below belly z=0.78 -> zero grazing!)
    for y_cross in (-1.37, 0.96):
        add_cyl(bm, (-0.82, y_cross, 0.71), (0.82, y_cross, 0.71), 0.042, 0.042, segs=12, mat_idx=MAT_METAL)
        for sx in (-1, 1):
            add_box(bm, (sx * 0.62, y_cross, 0.77), (0.12, 0.12, 0.14), mat_idx=MAT_METAL, bevel=0.01)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0003, edges=bm.edges)
    fix_all_island_normals(bm)

    me = bpy.data.meshes.new("Heli_Fuselage_Mesh")
    bm.to_mesh(me)
    bm.free()
    return me


def build_main_rotor_mesh():
    """4-blade articulated main rotor at local (0,0,0), zero coplanar faces, outward normals."""
    bm = bmesh.new()

    # Single stepped rotor mast + swashplate + hub dome loft (zero overlapping cylinders!)
    segs = 20
    hub_prof = [
        (0.105, -0.14), (0.105, -0.05),
        (0.245, -0.04), (0.245, 0.01),
        (0.115, 0.02), (0.115, 0.07),
        (0.305, 0.08), (0.285, 0.20),
        (0.215, 0.23), (0.065, 0.28),
    ]
    hub_sections = [[(cos(2 * pi * s / segs) * r, sin(2 * pi * s / segs) * r, z) for s in range(segs)]
                    for r, z in hub_prof]
    add_loft(bm, hub_sections, mat_idx=MAT_METAL, cap_start=True, cap_end=True,
             face_mat_fn=lambda i, f: MAT_EXHAUST if i in (2, 3) else (MAT_PAINT if i >= 7 else MAT_METAL))

    for idx in range(4):
        ang = idx * (pi * 0.5) + radians(45)
        ca, sa = cos(ang), sin(ang)
        rot_z = Matrix.Rotation(ang, 4, "Z")

        # Blade grip yoke (embedded cleanly into hub)
        add_box(bm, (ca * 0.44, sa * 0.44, 0.14), (0.52, 0.19, 0.11),
                rot_euler=(0, 0, ang), mat_idx=MAT_METAL, bevel=0.014)
        # Pitch link control rod
        p_bot = rot_z @ Vector((0.20, 0.11, -0.01))
        p_top = rot_z @ Vector((0.36, 0.11, 0.14))
        add_cyl(bm, p_bot, p_top, 0.017, 0.017, segs=8, mat_idx=MAT_EXHAUST)

        # Single continuous 6-section airfoil blade (no split seam ring!)
        def airfoil_ring(r, chord, thick, droop_z):
            pts_local = [
                (r, -chord * 0.36, droop_z),
                (r, -chord * 0.10, droop_z + thick * 0.58),
                (r, chord * 0.26, droop_z + thick * 0.34),
                (r, chord * 0.64, droop_z + thick * 0.04),
                (r, chord * 0.22, droop_z - thick * 0.24),
                (r, -chord * 0.12, droop_z - thick * 0.36),
            ]
            return [rot_z @ Vector(p) for p in pts_local]

        blade_sections = [
            airfoil_ring(0.58, 0.22, 0.068, 0.14),
            airfoil_ring(0.98, 0.40, 0.066, 0.13),
            airfoil_ring(3.20, 0.42, 0.060, 0.08),
            airfoil_ring(4.95, 0.40, 0.054, 0.025),
            airfoil_ring(5.40, 0.38, 0.048, 0.005),
            airfoil_ring(5.68, 0.28, 0.036, -0.018),
        ]
        add_loft(bm, blade_sections, mat_idx=MAT_RUBBER, cap_start=True, cap_end=True,
                 face_mat_fn=lambda i, f: MAT_WARN if i >= 3 else MAT_RUBBER)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0002, edges=bm.edges)
    fix_all_island_normals(bm)

    me = bpy.data.meshes.new("Heli_MainRotor_Mesh")
    bm.to_mesh(me)
    bm.free()
    return me


def build_tail_rotor_mesh():
    """4-blade tail rotor at local (0,0,0), single-loft hub & blades."""
    bm = bmesh.new()
    segs = 14
    hub_prof = [(-0.08, 0.075), (0.09, 0.075), (0.14, 0.065), (0.19, 0.025)]
    hub_sections = [[(x, cos(2 * pi * s / segs) * r, sin(2 * pi * s / segs) * r) for s in range(segs)]
                    for x, r in hub_prof]
    add_loft(bm, hub_sections, mat_idx=MAT_METAL, cap_start=True, cap_end=True,
             face_mat_fn=lambda i, f: MAT_PAINT if i >= 2 else MAT_METAL)

    for idx in range(4):
        ang = idx * (pi * 0.5)
        rot_x = Matrix.Rotation(ang, 4, "X")

        def tail_ring(r, chord, thick):
            pts = [
                (0.055, -chord * 0.40, r),
                (0.055 + thick * 0.55, -chord * 0.08, r),
                (0.055 + thick * 0.15, chord * 0.60, r),
                (0.055 - thick * 0.45, -chord * 0.08, r),
            ]
            return [rot_x @ Vector(p) for p in pts]

        add_loft(bm, [
            tail_ring(0.055, 0.10, 0.036),
            tail_ring(0.75, 0.16, 0.030),
            tail_ring(1.04, 0.14, 0.024),
        ], mat_idx=MAT_RUBBER, cap_start=True, cap_end=True,
            face_mat_fn=lambda i, f: MAT_STRIPE if i >= 1 else MAT_RUBBER)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0002, edges=bm.edges)
    fix_all_island_normals(bm)

    me = bpy.data.meshes.new("Heli_TailRotor_Mesh")
    bm.to_mesh(me)
    bm.free()
    return me


def build_searchlight_mesh():
    """Steerable storm searchlight turret at local (0,0,0), stepped cleanly below fuselage boss."""
    bm = bmesh.new()
    # Gimbal collar (radius 0.078 enters cleanly into fuselage boss r=0.115 without coplanar overlap!)
    add_cyl(bm, (0, 0, 0.055), (0, 0, -0.025), 0.078, 0.078, segs=12, mat_idx=MAT_METAL)
    add_box(bm, (0, 0, -0.030), (0.30, 0.08, 0.04), mat_idx=MAT_METAL, bevel=0.006)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.135, 0, -0.10), (0.038, 0.08, 0.15), mat_idx=MAT_METAL, bevel=0.005)
    # Single stepped barrel + recessed glowing lens
    tilt = radians(-18)
    dir_v = Vector((0, -cos(tilt), sin(tilt)))
    c_mid = Vector((0, 0, -0.14))
    add_cyl(bm, c_mid - dir_v * 0.14, c_mid + dir_v * 0.16, 0.095, 0.142, segs=16, mat_idx=MAT_METAL)
    add_cyl(bm, c_mid + dir_v * 0.145, c_mid + dir_v * 0.185, 0.125, 0.120, segs=16, mat_idx=MAT_EMIT_WHITE)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0002, edges=bm.edges)
    fix_all_island_normals(bm)

    me = bpy.data.meshes.new("Heli_Searchlight_Mesh")
    bm.to_mesh(me)
    bm.free()
    return me


def make_procedural_mat(name, base_rgb, metallic, roughness, noise_scale=8.0,
                        grunge=0.14, bump_strength=0.15, emit_rgb=None, emit_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = noise_scale * 7.5
    fine.inputs["Detail"].default_value = 6.0
    nt.links.new(tex_coord.outputs["Object"], fine.inputs["Vector"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (*[max(0.01, c * (1.0 - grunge)) for c in base_rgb], 1.0)
    mix_col.inputs["B"].default_value = (*[min(0.95, c * (1.0 + grunge * 0.65)) for c in base_rgb], 1.0)
    nt.links.new(noise.outputs["Fac"], mix_col.inputs["Factor"])

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.34
    nt.links.new(mix_col.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = max(0.05, roughness - 0.14)
    map_r.inputs["To Max"].default_value = min(0.96, roughness + 0.14)
    nt.links.new(noise.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.008
        nt.links.new(fine.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if emit_rgb and emit_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit_rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    mat.diffuse_color = (*base_rgb, 1.0)
    return mat


def create_source_materials():
    return [
        make_procedural_mat("Src_Heli_Paint", (0.14, 0.17, 0.15), 0.12, 0.56, 3.2, 0.22, 0.14),
        make_procedural_mat("Src_Heli_Stripe", (0.72, 0.24, 0.05), 0.05, 0.46, 4.5, 0.18, 0.10),
        make_procedural_mat("Src_Heli_Metal", (0.28, 0.30, 0.32), 0.88, 0.38, 6.0, 0.20, 0.16),
        make_procedural_mat("Src_Heli_Exhaust", (0.12, 0.11, 0.10), 0.78, 0.52, 8.0, 0.25, 0.22),
        make_procedural_mat("Src_Heli_Rubber", (0.055, 0.058, 0.062), 0.0, 0.76, 9.0, 0.12, 0.18),
        make_procedural_mat("Src_Heli_Warn", (0.78, 0.58, 0.06), 0.05, 0.44, 5.0, 0.16, 0.08),
        make_procedural_mat("Src_Heli_EmitRed", (0.95, 0.08, 0.04), 0.0, 0.20, 4.0, 0.05, 0.0,
                            emit_rgb=(1.0, 0.10, 0.04), emit_strength=6.0),
        make_procedural_mat("Src_Heli_EmitWhite", (0.95, 0.92, 0.82), 0.0, 0.12, 4.0, 0.05, 0.0,
                            emit_rgb=(1.0, 0.94, 0.80), emit_strength=8.0),
        make_procedural_mat("M_HeroHeli_Glass", (0.03, 0.055, 0.075), 0.10, 0.09, 2.0, 0.05, 0.02, coat=0.65),
    ]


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
    bpy.ops.uv.smart_project(angle_limit=radians(62.0), island_margin=0.008, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=0.008, rotate=True, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def configure_cycles(scene, samples=12):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    print("[Cycles] Using CPU (deterministic bake)")


def bake_heli_textures(objs, res=2048):
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    configure_cycles(scene, samples=12)

    scene.render.bake.use_clear = True
    scene.render.bake.margin = 16
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True

    def make_target(name, colorspace):
        img = bpy.data.images.new(name, width=res, height=res, alpha=False, float_buffer=False)
        img.colorspace_settings.name = colorspace
        return img

    img_bc = make_target("T_HeroHeli_BaseColor", "sRGB")
    img_r = make_target("T_HeroHeli_Roughness_tmp", "Non-Color")
    img_m = make_target("T_HeroHeli_Metallic_tmp", "Non-Color")
    img_n = make_target("T_HeroHeli_Normal", "Non-Color")
    img_ao = make_target("T_HeroHeli_AO", "Non-Color")
    img_em = make_target("T_HeroHeli_Emission", "sRGB")

    mats = list({m for o in objs for m in o.data.materials if m is not None})
    bake_nodes = {}
    for m in mats:
        nt = m.node_tree
        node = nt.nodes.new("ShaderNodeTexImage")
        node.name = "__BAKE_TARGET__"
        nt.nodes.active = node
        bake_nodes[m] = node

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    def run_bake(bake_type, img, samples=8):
        scene.cycles.samples = samples
        for m, node in bake_nodes.items():
            node.image = img
            m.node_tree.nodes.active = node
        bpy.ops.object.bake(type=bake_type)

    def bake_bsdf_input_via_emit(input_name, img, samples=4, scalar=False):
        saved = {}
        for m in mats:
            nt = m.node_tree
            bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            out_node = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            em_node = nt.nodes.new("ShaderNodeEmission")
            inp = bsdf.inputs[input_name]
            if inp.is_linked:
                nt.links.new(inp.links[0].from_socket, em_node.inputs["Color"])
            elif scalar:
                v = inp.default_value
                em_node.inputs["Color"].default_value = (v, v, v, 1.0)
            else:
                em_node.inputs["Color"].default_value = tuple(inp.default_value)
            old_link = out_node.inputs["Surface"].links[0].from_socket
            saved[m] = (out_node, old_link, em_node)
            nt.links.new(em_node.outputs["Emission"], out_node.inputs["Surface"])
        run_bake("EMIT", img, samples=samples)
        for m, (out_node, old_link, em_node) in saved.items():
            m.node_tree.links.new(old_link, out_node.inputs["Surface"])
            m.node_tree.nodes.remove(em_node)

    # Bake BaseColor, Metallic & Roughness via Emission override (preserves metallic F0 albedo cleanly!)
    bake_bsdf_input_via_emit("Base Color", img_bc, samples=6, scalar=False)
    bake_bsdf_input_via_emit("Roughness", img_r, samples=4, scalar=True)
    bake_bsdf_input_via_emit("Metallic", img_m, samples=4, scalar=True)
    run_bake("NORMAL", img_n, samples=8)
    run_bake("EMIT", img_em, samples=6)
    run_bake("AO", img_ao, samples=20)

    for m, node in bake_nodes.items():
        m.node_tree.nodes.remove(node)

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

    img_ms = bpy.data.images.new("T_HeroHeli_MetallicSmoothness", width=res, height=res, alpha=True)
    img_ms.colorspace_settings.name = "Non-Color"
    img_ms.pixels.foreach_set(ms.ravel())

    paths = {}
    for img, fname in (
        (img_bc, "T_HeroHeli_BaseColor.png"),
        (img_n, "T_HeroHeli_Normal.png"),
        (img_ms, "T_HeroHeli_MetallicSmoothness.png"),
        (img_ao, "T_HeroHeli_AO.png"),
        (img_em, "T_HeroHeli_Emission.png"),
    ):
        fp = TEX_DIR / fname
        img.filepath_raw = str(fp)
        img.file_format = "PNG"
        img.save()
        paths[fname] = str(fp)

    bpy.data.images.remove(img_r)
    bpy.data.images.remove(img_m)
    return img_bc, img_n, img_ms, img_ao, img_em, paths


def assign_baked_materials(objs, img_bc, img_n, img_ms, img_em, glass_mat):
    body_mat = bpy.data.materials.new("M_HeroHeli_Body")
    nt = body_mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    tex_bc = nt.nodes.new("ShaderNodeTexImage")
    tex_bc.image = img_bc
    nt.links.new(tex_bc.outputs["Color"], bsdf.inputs["Base Color"])

    tex_ms = nt.nodes.new("ShaderNodeTexImage")
    tex_ms.image = img_ms
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex_ms.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Red"], bsdf.inputs["Metallic"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(tex_ms.outputs["Alpha"], inv.inputs[1])
    nt.links.new(inv.outputs["Value"], bsdf.inputs["Roughness"])

    tex_n = nt.nodes.new("ShaderNodeTexImage")
    tex_n.image = img_n
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    tex_em = nt.nodes.new("ShaderNodeTexImage")
    tex_em.image = img_em
    nt.links.new(tex_em.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.0

    for obj in objs:
        me = obj.data
        is_glass_face = [p.material_index == MAT_GLASS for p in me.polygons]
        has_glass = any(is_glass_face)
        me.materials.clear()
        me.materials.append(body_mat)
        if has_glass:
            me.materials.append(glass_mat)
        for p, g in zip(me.polygons, is_glass_face):
            p.material_index = 1 if g else 0


def render_pbr_beauty_shot(objs, out_path):
    """Render a quick Cycles CPU PBR studio preview so textures, metallic & glass are verified visually."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("BeautyWorld")
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.09, 0.12, 0.15, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    key_data = bpy.data.lights.new("KeySun", type="SUN")
    key_data.energy = 3.2
    key_data.color = (1.0, 0.94, 0.86)
    key = bpy.data.objects.new("KeySun", key_data)
    key.rotation_euler = Euler((radians(48), 0, radians(38)), "XYZ")
    scene.collection.objects.link(key)

    rim_data = bpy.data.lights.new("RimArea", type="AREA")
    rim_data.energy = 450.0
    rim_data.color = (0.45, 0.68, 1.0)
    rim_data.size = 5.0
    rim = bpy.data.objects.new("RimArea", rim_data)
    rim.location = Vector((-8.0, 6.0, 5.5))
    rim.rotation_euler = (Vector((0, 0.5, 1.8)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(rim)

    cam_data = bpy.data.cameras.new("BeautyCam")
    cam_data.lens = 42
    cam = bpy.data.objects.new("BeautyCam", cam_data)
    cam.location = Vector((8.6, -9.2, 4.4))
    cam.rotation_euler = (Vector((0.0, 0.4, 1.8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

    for tmp in (key, rim, cam):
        bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.worlds.remove(world)


def run():
    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Hero_InsertionHeli"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = "AgX"

    src_mats = create_source_materials()
    glass_mat = src_mats[MAT_GLASS]

    def spawn_part(name, mesh, location, parent=None):
        for m in src_mats:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        obj.location = Vector(location)
        if parent is not None:
            obj.parent = parent
            obj.matrix_parent_inverse = parent.matrix_world.inverted()
        return obj

    fuselage = spawn_part("Heli_Fuselage", build_fuselage_mesh(), (0.0, 0.0, 0.0))
    main_rotor = spawn_part("Heli_MainRotor", build_main_rotor_mesh(), (0.0, 0.25, 3.42), parent=fuselage)
    tail_rotor = spawn_part("Heli_TailRotor", build_tail_rotor_mesh(), (0.30, 5.95, 2.76), parent=fuselage)
    searchlight = spawn_part("Heli_Searchlight", build_searchlight_mesh(), (0.0, -3.45, 0.76), parent=fuselage)

    parts = [fuselage, main_rotor, tail_rotor, searchlight]
    bpy.context.view_layer.update()

    min_z = min((fuselage.matrix_world @ Vector(c)).z for c in fuselage.bound_box)
    if abs(min_z) > 1e-4:
        fuselage.location.z -= min_z
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        fuselage.select_set(True)
        bpy.context.view_layer.objects.active = fuselage
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

    setup_uvs_and_sharps(parts)
    img_bc, img_n, img_ms, img_ao, img_em, tex_paths = bake_heli_textures(parts, res=2048)
    assign_baked_materials(parts, img_bc, img_n, img_ms, img_em, glass_mat)

    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)

    import qa_check
    import review_shots
    import export_asset

    qa = qa_check.run(objects=[o.name for o in parts], profile="game", eps=0.001, tol=0.005)
    print("QA_REPORT:", json.dumps(qa, indent=2))

    sheet_mat = review_shots.run(
        objects=[o.name for o in parts],
        out=str(EVIDENCE_DIR / "Hero_InsertionHeli_material.png"),
        views=["three_quarter", "front", "right", "top"],
        mode="material",
        res=640,
    )
    beauty_path = EVIDENCE_DIR / "Hero_InsertionHeli_beauty.png"
    render_pbr_beauty_shot(parts, beauty_path)

    if not qa["pass"]:
        print("QA_FAILED_ERRORS:", qa["errors"])
        sys.exit(2)

    fbx_out = EXPORT_DIR / "Hero_InsertionHeli.fbx"
    exp = export_asset.run(preset="unity", objects=["Heli_Fuselage"], out=str(fbx_out), no_anim=True)
    print("EXPORT_REPORT:", json.dumps(exp, indent=2))
    print("SHEETS:", sheet_mat["sheet"], str(beauty_path))
    print("TEXTURES:", json.dumps(tex_paths))


if __name__ == "__main__":
    run()
