"""Build, bake 3x PBR 2048px atlases, QA-check (0 errors), and export LabInterior_Kit for Unity URP.

Produces:
  - ArtSource/Environment/LabInterior_Kit.blend
  - Game/Assets/_Project/Art/Environment/Lab/*.fbx (15 modular clinical/biolab/rooftop assets)
  - Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabArch_*.png (2048x2048)
  - Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabBioProps_*.png (2048x2048)
  - Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabRooftop_*.png (2048x2048)
  - Cycles beauty renders in Docs/Tests/Evidence/MISSION05/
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
BLEND_OUT = ROOT / "ArtSource/Environment/LabInterior_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Lab"
TEX_DIR = EXPORT_DIR / "Textures"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/MISSION05"

for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))


def fix_all_island_normals(bm):
    """Guarantee every closed connected mesh island has outward-facing normals."""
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


def add_cyl(bm, center, radius1, radius2, depth, segs=16, rot_euler=(0, 0, 0), mat_idx=0, smooth=True):
    mat = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius1, radius2=radius2, depth=depth, matrix=mat,
    )
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = smooth


def add_tube(bm, p0, p1, radius, segs=10, mat_idx=0):
    v0, v1 = Vector(p0), Vector(p1)
    d = v1 - v0
    length = d.length
    if length < 1e-4:
        return
    mid = (v0 + v1) * 0.5
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    mat = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius, radius2=radius, depth=length, matrix=mat,
    )
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = True


def add_sphere(bm, center, radius_xyz, segs=12, rings=8, mat_idx=0):
    rx, ry, rz = radius_xyz
    ret = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    cx, cy, cz = center
    for v in ret["verts"]:
        v.co = Vector((cx + v.co.x * rx, cy + v.co.y * ry, cz + v.co.z * rz))
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        f.material_index = mat_idx
        f.smooth = True


def finalize_mesh(bm, name, ground=True):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0004, edges=bm.edges)
    if ground and bm.verts:
        min_z = min(v.co.z for v in bm.verts)
        if abs(min_z) > 1e-5:
            bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0.0, 0.0, -min_z)))
    fix_all_island_normals(bm)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()

    # Vertex Color "Col" (R=wear/rust, G=moss/damp, B=spores) for EnvironmentWearLit
    col_attr = me.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
    verts = me.vertices
    max_z = max((v.co.z for v in verts), default=1.0)
    inv_z = 1.0 / max(max_z, 0.25)
    data = col_attr.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = verts[me.loops[li].vertex_index].co
            zn = max(0.0, min(1.0, v.z * inv_z))
            base_grime = max(0.0, 1.0 - zn * 3.0)
            r = 0.28 * base_grime
            g = 0.14 * base_grime
            b = 0.22 * base_grime if poly.material_index == 5 else 0.04 * base_grime
            data[li].color = (r, g, b, 1.0)
    me.update()
    return me


# ---------------------------------------------------------------------------
# Procedural Cycles PBR materials (baked to 3x 2048px atlases)
# ---------------------------------------------------------------------------

def _make_pbr_mat(name, base_col, dark_col, metallic=0.0, rough=0.55, noise_scale=10.0, bump=0.14, emission=(0, 0, 0), em_str=0.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    noise1 = nt.nodes.new("ShaderNodeTexNoise")
    noise1.inputs["Scale"].default_value = noise_scale
    noise1.inputs["Detail"].default_value = 8.0
    noise1.inputs["Roughness"].default_value = 0.62
    nt.links.new(texcoord.outputs["Object"], noise1.inputs["Vector"])

    noise2 = nt.nodes.new("ShaderNodeTexNoise")
    noise2.inputs["Scale"].default_value = noise_scale * 3.7
    noise2.inputs["Detail"].default_value = 5.0
    nt.links.new(texcoord.outputs["Object"], noise2.inputs["Vector"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (*base_col, 1.0)
    mix_col.inputs["B"].default_value = (*dark_col, 1.0)
    nt.links.new(noise1.outputs["Fac"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = metallic

    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = max(0.06, rough - 0.14)
    map_r.inputs["To Max"].default_value = min(0.96, rough + 0.14)
    nt.links.new(noise2.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])

    bump_n = nt.nodes.new("ShaderNodeBump")
    bump_n.inputs["Strength"].default_value = bump
    bump_n.inputs["Distance"].default_value = 0.015
    nt.links.new(noise2.outputs["Fac"], bump_n.inputs["Height"])
    nt.links.new(bump_n.outputs["Normal"], bsdf.inputs["Normal"])

    if em_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = em_str
    return mat


def create_arch_materials():
    # 0: Clinical wall off-white/slate ceramic, 1: Brutalist concrete plinth,
    # 2: Dark structural gunmetal steel, 3: Brushed stainless steel,
    # 4: Cleanroom LED white-cyan light, 5: Amber bio-hazard trim
    return [
        _make_pbr_mat("LA_ClinicalPanel", (0.74, 0.77, 0.78), (0.52, 0.56, 0.58), metallic=0.0, rough=0.38, noise_scale=7.0, bump=0.10),
        _make_pbr_mat("LA_BrutalistConcrete", (0.36, 0.38, 0.39), (0.22, 0.24, 0.25), metallic=0.0, rough=0.78, noise_scale=12.0, bump=0.22),
        _make_pbr_mat("LA_DarkSteel", (0.18, 0.21, 0.24), (0.10, 0.12, 0.14), metallic=0.82, rough=0.44, noise_scale=14.0, bump=0.14),
        _make_pbr_mat("LA_Stainless", (0.70, 0.74, 0.77), (0.48, 0.52, 0.56), metallic=0.92, rough=0.28, noise_scale=18.0, bump=0.08),
        _make_pbr_mat("LA_CleanLED", (0.86, 0.96, 1.0), (0.72, 0.88, 0.95), metallic=0.0, rough=0.18, noise_scale=4.0, bump=0.02, emission=(0.82, 0.96, 1.0), em_str=1.6),
        _make_pbr_mat("LA_HazardAmber", (0.68, 0.44, 0.14), (0.42, 0.25, 0.08), metallic=0.0, rough=0.48, noise_scale=11.0, bump=0.12),
    ]


def create_bioprops_materials():
    # 0: Cleanroom steel frame, 1: Dark graphite hardware, 2: Brushed stainless,
    # 3: Intact cyan bio-glass glow, 4: Breached amber bio-glow / screen,
    # 5: Organic fungal growth tissue, 6: Olive/slate cryo crate polymer
    return [
        _make_pbr_mat("LB_LabSteel", (0.62, 0.66, 0.68), (0.42, 0.46, 0.49), metallic=0.35, rough=0.40, noise_scale=10.0, bump=0.10),
        _make_pbr_mat("LB_Graphite", (0.15, 0.17, 0.20), (0.08, 0.10, 0.12), metallic=0.75, rough=0.46, noise_scale=14.0, bump=0.14),
        _make_pbr_mat("LB_Stainless", (0.74, 0.78, 0.80), (0.54, 0.58, 0.61), metallic=0.92, rough=0.25, noise_scale=18.0, bump=0.07),
        _make_pbr_mat("LB_CyanBioFluid", (0.18, 0.66, 0.72), (0.08, 0.42, 0.48), metallic=0.05, rough=0.14, noise_scale=6.0, bump=0.05, emission=(0.14, 0.82, 0.92), em_str=1.5),
        _make_pbr_mat("LB_AmberAlert", (0.86, 0.48, 0.12), (0.58, 0.24, 0.05), metallic=0.0, rough=0.22, noise_scale=7.0, bump=0.06, emission=(0.98, 0.46, 0.08), em_str=1.4),
        _make_pbr_mat("LB_FungalTissue", (0.40, 0.24, 0.14), (0.19, 0.11, 0.07), metallic=0.0, rough=0.74, noise_scale=16.0, bump=0.34),
        _make_pbr_mat("LB_CryoCase", (0.34, 0.40, 0.36), (0.21, 0.26, 0.23), metallic=0.0, rough=0.52, noise_scale=11.0, bump=0.14),
    ]


def create_rooftop_materials():
    # 0: Weathered rooftop concrete, 1: Heavy armored steel, 2: Galvanized lattice steel,
    # 3: Aviation safety yellow-ochre, 4: Beacon glass green/amber, 5: Dish off-white ceramic
    return [
        _make_pbr_mat("LR_Concrete", (0.42, 0.44, 0.45), (0.26, 0.28, 0.29), metallic=0.0, rough=0.80, noise_scale=10.0, bump=0.24),
        _make_pbr_mat("LR_ArmorSteel", (0.20, 0.23, 0.26), (0.11, 0.13, 0.15), metallic=0.84, rough=0.45, noise_scale=13.0, bump=0.15),
        _make_pbr_mat("LR_GalvSteel", (0.56, 0.59, 0.61), (0.38, 0.41, 0.43), metallic=0.88, rough=0.36, noise_scale=16.0, bump=0.10),
        _make_pbr_mat("LR_AviationOchre", (0.72, 0.54, 0.14), (0.46, 0.33, 0.08), metallic=0.0, rough=0.50, noise_scale=11.0, bump=0.14),
        _make_pbr_mat("LR_BeaconLens", (0.95, 0.62, 0.14), (0.65, 0.34, 0.06), metallic=0.0, rough=0.16, noise_scale=5.0, bump=0.03, emission=(1.0, 0.56, 0.10), em_str=1.8),
        _make_pbr_mat("LR_DishCeramic", (0.78, 0.80, 0.80), (0.58, 0.60, 0.61), metallic=0.0, rough=0.36, noise_scale=8.0, bump=0.08),
    ]


# ---------------------------------------------------------------------------
# Group 1: Architecture (5 meshes)
# ---------------------------------------------------------------------------

def build_wall_module():
    bm = bmesh.new()
    # Solid rear backing wall (y = -0.16 .. +0.18, x = -3.0 .. +3.0, z = 0.0 .. 4.80)
    add_box(bm, (0, 0.01, 2.40), (6.0, 0.34, 4.80), mat_idx=1, bevel=0.015)
    # Brutalist concrete base plinth (y = -0.25 .. +0.12, z = 0.02 .. 0.96, x clear of ribs)
    add_box(bm, (0, -0.065, 0.49), (5.84, 0.37, 0.94), mat_idx=1, bevel=0.02)
    # 3 recessed clinical cleanroom wall panels (y = -0.22 .. -0.11, well clear of -0.16)
    for x in (-1.92, 0.0, 1.92):
        add_box(bm, (x, -0.165, 2.56), (1.70, 0.11, 2.70), mat_idx=0, bevel=0.012)
        add_box(bm, (x, -0.20, 1.18), (1.74, 0.09, 0.09), mat_idx=3, bevel=0.008)
    # Vertical structural ribs between panels (y = -0.255 .. -0.10)
    for x in (-2.88, -0.96, 0.96, 2.88):
        add_box(bm, (x, -0.175, 2.58), (0.16, 0.16, 3.64), mat_idx=2, bevel=0.012)
    # Horizontal amber biohazard wainscot band (y = -0.275 .. -0.19)
    add_box(bm, (0, -0.232, 1.02), (5.86, 0.085, 0.14), mat_idx=5, bevel=0.006)
    # Upper conduit header (y = -0.28 .. -0.04, z = 4.00 .. 4.62) & light cove (y = -0.305 .. -0.22)
    add_box(bm, (0, -0.16, 4.31), (5.90, 0.24, 0.62), mat_idx=2, bevel=0.015)
    add_box(bm, (0, -0.262, 4.04), (4.60, 0.085, 0.12), mat_idx=4, bevel=0.006)
    for z in (4.24, 4.46):
        add_tube(bm, (-2.94, -0.31, z), (2.94, -0.31, z), 0.045, segs=10, mat_idx=3)
    return finalize_mesh(bm, "Lab_WallModule")


def build_decon_arch():
    bm = bmesh.new()
    # Two heavy armored concrete/steel side piers (opening clear width = 4.2 m, height = 3.55 m)
    for sx in (-1, 1):
        add_box(bm, (sx * 2.55, 0, 2.15), (0.90, 1.44, 4.30), mat_idx=1, bevel=0.025)
        add_box(bm, (sx * 2.12, 0, 1.94), (0.18, 1.18, 3.62), mat_idx=2, bevel=0.015)
        for z in (0.95, 1.85, 2.75):
            add_box(bm, (sx * 2.02, 0, z), (0.14, 0.84, 0.14), mat_idx=3, bevel=0.01)
            for y in (-0.28, 0.0, 0.28):
                add_cyl(bm, (sx * 1.94, y, z), 0.035, 0.022, 0.12, segs=8, rot_euler=(0, radians(90), 0), mat_idx=3)
        for sy in (-1, 1):
            add_box(bm, (sx * 2.48, sy * 0.725, 1.80), (0.20, 0.06, 2.60), mat_idx=5, bevel=0.006)
    # Heavy overhead lintel beam wider & thicker than piers to avoid coplanar overlap
    add_box(bm, (0, 0, 3.98), (6.12, 1.58, 0.86), mat_idx=2, bevel=0.025)
    add_box(bm, (0, 0, 3.52), (4.28, 0.90, 0.14), mat_idx=3, bevel=0.01)
    for y in (-0.34, 0.34):
        add_box(bm, (0, y, 3.45), (3.76, 0.12, 0.08), mat_idx=4, bevel=0.005)
    add_tube(bm, (-2.08, 0, 3.43), (2.08, 0, 3.43), 0.05, segs=10, mat_idx=3)
    return finalize_mesh(bm, "Lab_DeconArch")


def build_atrium_column():
    bm = bmesh.new()
    # Heavy chamfered concrete pedestal base (z = 0.00 .. 1.10, half = 0.65)
    add_box(bm, (0, 0, 0.55), (1.30, 1.30, 1.10), mat_idx=1, bevel=0.06)
    add_box(bm, (0, 0, 1.16), (1.16, 1.16, 0.22), mat_idx=5, bevel=0.02)
    # Main steel-clad structural core (z = 0.98 .. 9.10, half = 0.47)
    add_box(bm, (0, 0, 5.04), (0.94, 0.94, 8.12), mat_idx=0, bevel=0.03)
    # Four corner structural steel I-flanges (staggered z = 1.04 .. 9.02, outer = 0.535)
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (sx * 0.455, sy * 0.455, 5.03), (0.16, 0.16, 7.98), mat_idx=2, bevel=0.012)
    # Mid-level catwalk collar at Z=3.55 m (half = 0.68)
    add_box(bm, (0, 0, 3.55), (1.36, 1.36, 0.42), mat_idx=2, bevel=0.025)
    # Top capital collar at ceiling (z = 8.72 .. 9.20, half = 0.70)
    add_box(bm, (0, 0, 8.96), (1.40, 1.40, 0.48), mat_idx=2, bevel=0.025)
    # Vertical stainless conduit pair embedded cleanly
    for x in (-0.18, 0.18):
        add_tube(bm, (x, -0.51, 1.06), (x, -0.51, 8.98), 0.045, segs=10, mat_idx=3)
    # Vertical clinical accent light strips (y = 0.44 .. 0.51, clear of 0.47 and 0.535)
    add_box(bm, (0, 0.475, 2.40), (0.14, 0.07, 1.76), mat_idx=4, bevel=0.005)
    add_box(bm, (0, 0.475, 6.20), (0.14, 0.07, 2.36), mat_idx=4, bevel=0.005)
    return finalize_mesh(bm, "Lab_AtriumColumn")


def build_observation_rail():
    bm = bmesh.new()
    # Bottom steel floor kickplate (z = 0.02 .. 0.22, x clear of outer posts)
    add_box(bm, (0, 0, 0.12), (3.94, 0.16, 0.20), mat_idx=2, bevel=0.01)
    # Vertical stanchion posts (z = 0.03 .. 1.21) + floor mounting pads (z = 0.00 .. 0.085)
    for x in (-1.94, -0.65, 0.65, 1.94):
        add_box(bm, (x, 0, 0.042), (0.20, 0.24, 0.084), mat_idx=2, bevel=0.008)
        add_box(bm, (x, 0, 0.62), (0.10, 0.12, 1.18), mat_idx=2, bevel=0.01)
    # Top brushed stainless tubular handrail (Z = 1.21 m)
    add_tube(bm, (-2.00, 0, 1.21), (2.00, 0, 1.21), 0.040, segs=10, mat_idx=3)
    # Mid horizontal rail (z = 0.68 .. 0.76, y = -0.042 .. +0.042)
    add_box(bm, (0, 0, 0.72), (3.92, 0.084, 0.08), mat_idx=2, bevel=0.006)
    # Lower and upper framed panels (staggered in Y so zero coplanar faces with posts or each other)
    for x in (-1.295, 0.0, 1.295):
        add_box(bm, (x, 0, 0.46), (1.27, 0.044, 0.54), mat_idx=0, bevel=0.005)
        add_box(bm, (x, 0, 0.97), (1.27, 0.032, 0.50), mat_idx=3, bevel=0.004)
    return finalize_mesh(bm, "Lab_ObservationRail")


def build_ceiling_beam():
    bm = bmesh.new()
    # Main I-beam web & staggered-length top/bottom flanges (0 coplanar ends)
    add_box(bm, (0, 0, 0.43), (7.92, 0.18, 0.66), mat_idx=2, bevel=0.01)
    add_box(bm, (0, 0, 0.77), (8.00, 0.56, 0.12), mat_idx=2, bevel=0.012)
    add_box(bm, (0, 0, 0.11), (7.96, 0.50, 0.10), mat_idx=2, bevel=0.012)
    for x in (-3.2, -1.6, 0.0, 1.6, 3.2):
        add_box(bm, (x, 0, 0.43), (0.08, 0.46, 0.60), mat_idx=2, bevel=0.006)
    for x in (-2.0, 2.0):
        add_box(bm, (x, 0, 0.04), (2.60, 0.36, 0.08), mat_idx=3, bevel=0.008)
        add_box(bm, (x, 0, 0.00), (2.40, 0.24, 0.04), mat_idx=4, bevel=0.004)
    add_box(bm, (0, 0.36, 0.56), (7.84, 0.44, 0.36), mat_idx=3, bevel=0.015)
    return finalize_mesh(bm, "Lab_CeilingBeam")


# ---------------------------------------------------------------------------
# Group 2: Biocontainment & Clinical Props (6 meshes)
# ---------------------------------------------------------------------------

def _build_culture_tube_base(bm, breached=False):
    # Octagonal heavy stainless + graphite pedestal (Z = 0.0 .. 1.05)
    add_cyl(bm, (0, 0, 0.22), 1.38, 1.32, 0.44, segs=8, mat_idx=1, smooth=False)
    add_cyl(bm, (0, 0, 0.66), 1.24, 1.18, 0.48, segs=16, mat_idx=0, smooth=True)
    add_cyl(bm, (0, 0, 0.96), 1.16, 1.10, 0.16, segs=16, mat_idx=2, smooth=True)
    # Top ceiling anchor crown (Z = 5.65 .. 6.80)
    top_rot = (radians(7), radians(-5), 0) if breached else (0, 0, 0)
    add_cyl(bm, (0, 0, 5.82), 1.14, 1.22, 0.34, segs=16, rot_euler=top_rot, mat_idx=2, smooth=True)
    add_cyl(bm, (0, 0, 6.38), 1.28, 1.36, 0.84, segs=8, mat_idx=1, smooth=False)

    # Central specimen chamber cylinder (cyan fluid intact OR amber breached core)
    core_mat = 4 if breached else 3
    if not breached:
        add_cyl(bm, (0, 0, 3.38), 0.88, 0.88, 4.75, segs=24, mat_idx=core_mat, smooth=True)
        # Inner suspended biological specimen silhouette rings
        for z in (2.1, 3.2, 4.3):
            add_cyl(bm, (0, 0, z), 0.92, 0.92, 0.09, segs=24, mat_idx=2, smooth=True)
    else:
        # Shattered lower & upper glass cylinder remnants + glowing amber emergency core
        add_cyl(bm, (0, 0, 1.75), 0.86, 0.82, 1.55, segs=20, mat_idx=core_mat, smooth=True)
        add_cyl(bm, (0, 0, 5.05), 0.84, 0.88, 1.35, segs=20, mat_idx=core_mat, smooth=True)
        add_cyl(bm, (0, 0, 3.40), 0.56, 0.52, 2.90, segs=14, mat_idx=5, smooth=True)
        # Fungal pods & organic tendrils erupting outward from breached cylinder
        tendril_specs = [
            ((0.0, 0.0, 2.3), (1.05, 0.45, 1.85), 0.15),
            ((0.0, 0.0, 3.1), (-1.10, 0.30, 2.40), 0.17),
            ((0.0, 0.0, 3.6), (0.55, -1.05, 2.95), 0.14),
            ((0.0, 0.0, 2.7), (-0.45, -0.95, 1.45), 0.16),
            ((0.0, 0.0, 4.1), (0.90, -0.40, 4.55), 0.13),
            ((0.0, 0.0, 1.5), (0.95, 0.65, 0.45), 0.18),
            ((0.0, 0.0, 1.4), (-0.85, -0.70, 0.38), 0.19),
        ]
        for p0, p1, rad in tendril_specs:
            add_tube(bm, p0, p1, rad, segs=8, mat_idx=5)
            add_sphere(bm, p1, (rad * 1.45, rad * 1.35, rad * 1.15), segs=10, rings=7, mat_idx=5)
        # Fungal crust lumps anchored around base pedestal
        for a_deg in (20, 105, 195, 290):
            ang = radians(a_deg)
            add_sphere(bm, (cos(ang) * 1.02, sin(ang) * 1.02, 0.52), (0.38, 0.34, 0.28), segs=10, rings=7, mat_idx=5)

    # 4 external structural cage ribs connecting base to ceiling crown
    for k in range(4):
        ang = radians(45 + k * 90)
        x, y = cos(ang) * 1.06, sin(ang) * 1.06
        if breached and k == 1:
            # Bent/snapped structural rib on breached side
            add_tube(bm, (x, y, 0.70), (x * 1.18, y * 1.18, 2.65), 0.09, segs=8, mat_idx=1)
            add_tube(bm, (x, y, 5.95), (x * 1.14, y * 1.14, 4.35), 0.09, segs=8, mat_idx=1)
        else:
            add_box(bm, (x, y, 3.40), (0.16, 0.16, 5.30), rot_euler=(0, 0, ang), mat_idx=1, bevel=0.012)
            # Valve/gauge manifold mounted on rib
            add_cyl(bm, (x * 1.08, y * 1.08, 1.45), 0.09, 0.09, 0.14, segs=10, rot_euler=(radians(90), 0, ang), mat_idx=2)
    # Base status strip
    add_cyl(bm, (0, 0, 0.84), 1.22, 1.22, 0.08, segs=16, mat_idx=core_mat, smooth=True)


def build_culture_tube_hero():
    bm = bmesh.new()
    _build_culture_tube_base(bm, breached=False)
    return finalize_mesh(bm, "Lab_CultureTube_Hero")


def build_culture_tube_breached():
    bm = bmesh.new()
    _build_culture_tube_base(bm, breached=True)
    return finalize_mesh(bm, "Lab_CultureTube_Breached")


def build_med_workstation():
    bm = bmesh.new()
    # Heavy solid workbench base & cabinet plinth (2.4 x 1.06 x 0.94 m — waist cover)
    add_box(bm, (0, 0, 0.45), (2.36, 1.02, 0.90), mat_idx=0, bevel=0.018)
    # Countertop slab with lip (Z = 0.94 m)
    add_box(bm, (0, 0, 0.93), (2.42, 1.08, 0.08), mat_idx=2, bevel=0.012)
    # Cabinet drawer fronts + stainless handles on both sides
    for sy in (-1, 1):
        for x in (-0.75, 0.0, 0.75):
            add_box(bm, (x, sy * 0.52, 0.46), (0.64, 0.04, 0.72), mat_idx=1, bevel=0.008)
            add_box(bm, (x, sy * 0.55, 0.70), (0.34, 0.03, 0.04), mat_idx=2, bevel=0.004)
    # Upper scientific instrument deck (centrifuge + dual tilted clinical monitors, max Z = 1.38 m)
    add_box(bm, (-0.72, 0.16, 1.12), (0.62, 0.52, 0.34), mat_idx=1, bevel=0.018)
    add_cyl(bm, (-0.72, 0.16, 1.30), 0.20, 0.18, 0.08, segs=14, mat_idx=2)
    # Monitor stanchion + glowing clinical screen
    add_box(bm, (0.35, 0.20, 1.08), (0.14, 0.12, 0.26), mat_idx=1, bevel=0.008)
    add_box(bm, (0.35, 0.16, 1.24), (0.68, 0.08, 0.38), rot_euler=(radians(-12), 0, 0), mat_idx=1, bevel=0.01)
    add_box(bm, (0.35, 0.11, 1.24), (0.58, 0.03, 0.30), rot_euler=(radians(-12), 0, 0), mat_idx=3, bevel=0.004)
    # Sample vial rack on right end
    add_box(bm, (0.94, -0.14, 1.02), (0.34, 0.28, 0.12), mat_idx=2, bevel=0.008)
    for vx in (0.86, 0.94, 1.02):
        add_cyl(bm, (vx, -0.14, 1.12), 0.025, 0.025, 0.14, segs=8, mat_idx=4)
    return finalize_mesh(bm, "Lab_MedWorkstation")


def build_server_rack():
    bm = bmesh.new()
    # Heavy steel leveling plinth (z = 0.00 .. 0.14)
    add_box(bm, (0, 0, 0.07), (1.14, 1.06, 0.14), mat_idx=0, bevel=0.012)
    # Main armored server cabinet seated into plinth (z = 0.08 .. 2.32)
    add_box(bm, (0, 0, 1.20), (1.08, 1.00, 2.24), mat_idx=1, bevel=0.02)
    for i in range(6):
        z = 0.34 + i * 0.32
        add_box(bm, (0, -0.505, z), (0.88, 0.06, 0.24), mat_idx=0, bevel=0.008)
        add_box(bm, (-0.28, -0.54, z), (0.24, 0.025, 0.035), mat_idx=3 if i != 2 else 4, bevel=0.003)
        add_box(bm, (0.18, -0.54, z), (0.34, 0.025, 0.06), mat_idx=2, bevel=0.003)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.55, 0, 1.25), (0.04, 0.72, 1.80), mat_idx=0, bevel=0.006)
    add_box(bm, (0, 0, 2.37), (0.88, 0.78, 0.16), mat_idx=2, bevel=0.015)
    add_cyl(bm, (-0.22, 0.12, 2.47), 0.18, 0.18, 0.08, segs=12, mat_idx=1)
    add_cyl(bm, (0.22, 0.12, 2.47), 0.18, 0.18, 0.08, segs=12, mat_idx=1)
    return finalize_mesh(bm, "Lab_ServerRack")


def build_bio_crate_stack():
    bm = bmesh.new()
    # Aluminum lab skid pallet (z = 0.00 .. 0.14)
    add_box(bm, (0, 0, 0.07), (1.88, 1.28, 0.14), mat_idx=2, bevel=0.01)
    # Two large bottom cryo-transport cases (z = 0.12 .. 0.64)
    add_box(bm, (-0.44, 0.0, 0.38), (0.84, 1.14, 0.52), mat_idx=6, bevel=0.025)
    add_box(bm, (0.46, 0.0, 0.38), (0.84, 1.14, 0.52), mat_idx=6, bevel=0.025)
    for x in (-0.44, 0.46):
        add_box(bm, (x, 0.0, 0.64), (0.88, 1.18, 0.08), mat_idx=1, bevel=0.012)
        add_box(bm, (x, -0.585, 0.44), (0.14, 0.06, 0.24), mat_idx=2, bevel=0.006)
        add_box(bm, (x, 0.585, 0.44), (0.14, 0.06, 0.24), mat_idx=2, bevel=0.006)
    # Upper compact bio-case (z = 0.66 .. 0.98) + lid (z = 0.96 .. 1.02, exact top 1.02 m)
    add_box(bm, (-0.12, -0.06, 0.82), (1.06, 0.86, 0.32), mat_idx=0, bevel=0.02)
    add_box(bm, (-0.12, -0.06, 0.99), (1.10, 0.90, 0.06), mat_idx=1, bevel=0.01)
    add_box(bm, (0.58, 0.06, 0.81), (0.44, 0.54, 0.30), mat_idx=6, bevel=0.018)
    add_box(bm, (-0.12, -0.505, 0.82), (0.36, 0.035, 0.14), mat_idx=4, bevel=0.004)
    return finalize_mesh(bm, "Lab_BioCrateStack")


def build_bio_console_hero():
    bm = bmesh.new()
    # Heavy angled pedestal base (1.35 x 0.84 x 1.38 m)
    add_box(bm, (0, 0, 0.08), (1.36, 0.86, 0.16), mat_idx=1, bevel=0.015)
    add_box(bm, (0, 0.04, 0.54), (1.16, 0.68, 0.82), mat_idx=0, bevel=0.02)
    # Angled keyboard/lever control desk
    add_box(bm, (0, -0.10, 0.96), (1.28, 0.72, 0.16), rot_euler=(radians(18), 0, 0), mat_idx=1, bevel=0.015)
    # Armored monitor hood & dual display screen
    add_box(bm, (0, 0.16, 1.18), (1.26, 0.40, 0.42), mat_idx=1, bevel=0.02)
    add_box(bm, (-0.28, -0.03, 1.18), (0.54, 0.05, 0.28), rot_euler=(radians(-10), 0, 0), mat_idx=3, bevel=0.005)
    add_box(bm, (0.28, -0.03, 1.18), (0.48, 0.05, 0.28), rot_euler=(radians(-10), 0, 0), mat_idx=4, bevel=0.005)
    # Physical emergency purge handle on right side of console
    add_box(bm, (0.52, -0.32, 0.96), (0.14, 0.14, 0.14), mat_idx=2, bevel=0.008)
    add_tube(bm, (0.52, -0.32, 0.98), (0.52, -0.44, 1.14), 0.022, segs=8, mat_idx=2)
    add_cyl(bm, (0.52, -0.44, 1.14), 0.035, 0.035, 0.14, segs=10, rot_euler=(0, radians(90), 0), mat_idx=4)
    return finalize_mesh(bm, "Lab_BioConsole_Hero")


# ---------------------------------------------------------------------------
# Group 3: Rooftop & Extraction Finale (4 meshes)
# ---------------------------------------------------------------------------

def build_roof_comms_array_hero():
    bm = bmesh.new()
    # Reinforced concrete equipment pad + armored telemetry cabinet (Z = 0 .. 1.9 m)
    add_box(bm, (0, 0, 0.18), (3.40, 3.40, 0.36), mat_idx=0, bevel=0.03)
    add_box(bm, (0, 0.65, 1.05), (1.70, 1.10, 1.48), mat_idx=1, bevel=0.025)
    add_box(bm, (0, 0.08, 1.15), (1.30, 0.06, 0.72), mat_idx=2, bevel=0.01)
    # Triangular/square lattice communications mast (Z = 0.30 .. 7.2 m)
    corners = [(-0.85, -0.85), (0.85, -0.85), (0.85, 0.85), (-0.85, 0.85)]
    top_corners = [(-0.32, -0.32), (0.32, -0.32), (0.32, 0.32), (-0.32, 0.32)]
    for (x0, y0), (x1, y1) in zip(corners, top_corners):
        add_tube(bm, (x0, y0, 0.30), (x1, y1, 6.80), 0.065, segs=8, mat_idx=2)
    # Cross-bracing rings at 4 elevations
    for f in (0.22, 0.46, 0.70, 0.94):
        z = 0.30 + f * 6.50
        ring = [(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f) for (x0, y0), (x1, y1) in zip(corners, top_corners)]
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            add_tube(bm, (a[0], a[1], z), (b[0], b[1], z), 0.04, segs=8, mat_idx=2)
    # Tilted parabolic extraction comms dish at Z = 4.6 m
    add_box(bm, (0, -0.58, 4.55), (0.42, 0.42, 0.48), mat_idx=1, bevel=0.015)
    add_cyl(bm, (0, -0.98, 4.78), 1.08, 0.36, 0.34, segs=20, rot_euler=(radians(64), 0, 0), mat_idx=5, smooth=True)
    add_tube(bm, (0, -0.88, 4.74), (0, -1.52, 5.10), 0.045, segs=8, mat_idx=1)
    add_sphere(bm, (0, -1.54, 5.12), (0.11, 0.11, 0.11), segs=10, rings=7, mat_idx=1)
    # Top aviation warning mast & glowing beacon dome
    add_box(bm, (0, 0, 6.84), (0.82, 0.82, 0.16), mat_idx=1, bevel=0.015)
    add_tube(bm, (0, 0, 6.88), (0, 0, 7.52), 0.045, segs=10, mat_idx=2)
    add_sphere(bm, (0, 0, 7.56), (0.14, 0.14, 0.16), segs=12, rings=8, mat_idx=4)
    return finalize_mesh(bm, "Lab_RoofCommsArray_Hero")


def build_helipad_beacon():
    bm = bmesh.new()
    # Heavy low-profile bolted aviation landing pad light fixture (0.72 x 0.72 x 0.40 m)
    add_cyl(bm, (0, 0, 0.06), 0.36, 0.32, 0.12, segs=12, mat_idx=1, smooth=False)
    add_cyl(bm, (0, 0, 0.16), 0.26, 0.22, 0.10, segs=12, mat_idx=3, smooth=True)
    add_sphere(bm, (0, 0, 0.22), (0.16, 0.16, 0.13), segs=14, rings=8, mat_idx=4)
    # Protective steel guard cage ribs staggered in Z to avoid shared welded edges
    for a_deg, top_z in ((0, 0.39), (90, 0.355)):
        ang = radians(a_deg)
        c, s = cos(ang), sin(ang)
        add_tube(bm, (c * 0.22, s * 0.22, 0.12), (c * 0.14, s * 0.14, top_z), 0.020, segs=6, mat_idx=1)
        add_tube(bm, (-c * 0.22, -s * 0.22, 0.12), (-c * 0.14, -s * 0.14, top_z), 0.020, segs=6, mat_idx=1)
        add_tube(bm, (-c * 0.15, -s * 0.15, top_z), (c * 0.15, s * 0.15, top_z), 0.020, segs=6, mat_idx=1)
    return finalize_mesh(bm, "Lab_HelipadBeacon")


def build_helipad_blast_gate_frame():
    bm = bmesh.new()
    # Heavy rooftop helipad blast portal frame (clear opening width 6.4 m, height 4.1 m)
    for sx in (-1, 1):
        add_box(bm, (sx * 3.80, 0, 2.40), (1.20, 1.32, 4.80), mat_idx=0, bevel=0.03)
        add_box(bm, (sx * 3.24, 0, 2.24), (0.24, 1.02, 4.28), mat_idx=1, bevel=0.015)
        add_cyl(bm, (sx * 3.78, -0.64, 2.40), 0.12, 0.12, 4.10, segs=12, mat_idx=2)
        add_box(bm, (sx * 3.78, -0.74, 1.20), (0.28, 0.10, 1.80), mat_idx=3, bevel=0.008)
    # Armored overhead gantry lintel wider & deeper than piers (0 coplanar faces)
    add_box(bm, (0, 0, 4.68), (8.96, 1.48, 1.00), mat_idx=1, bevel=0.03)
    add_box(bm, (0, -0.755, 4.68), (7.20, 0.08, 0.22), mat_idx=3, bevel=0.008)
    for sx in (-1, 1):
        add_box(bm, (sx * 3.20, 0, 5.24), (0.46, 0.46, 0.18), mat_idx=1, bevel=0.012)
        add_sphere(bm, (sx * 3.20, 0, 5.38), (0.16, 0.16, 0.14), segs=12, rings=8, mat_idx=4)
    return finalize_mesh(bm, "Lab_HelipadBlastGate_Hero")


def build_helipad_blast_leaf():
    bm = bmesh.new()
    # Reinforced vertical-sliding helipad blast door leaf (6.40 x 0.44 x 4.25 m)
    add_box(bm, (0, 0, 2.125), (6.36, 0.38, 4.25), mat_idx=1, bevel=0.02)
    # Recessed armored horizontal stiffening ribs on both faces
    for z in (0.65, 1.55, 2.45, 3.35):
        add_box(bm, (0, 0, z), (6.16, 0.48, 0.20), mat_idx=2, bevel=0.012)
    # Vertical locking bars
    for x in (-2.2, 0.0, 2.2):
        add_box(bm, (x, 0, 2.125), (0.22, 0.46, 4.05), mat_idx=1, bevel=0.012)
    # Safety aviation ochre warning band along lower edge (both faces)
    add_box(bm, (0, 0, 0.24), (6.24, 0.44, 0.34), mat_idx=3, bevel=0.008)
    # Recessed observation slit window with steel mullions
    add_box(bm, (0, 0, 2.90), (2.40, 0.42, 0.34), mat_idx=5, bevel=0.008)
    return finalize_mesh(bm, "Lab_HelipadBlastLeaf")


# ---------------------------------------------------------------------------
# UV, Baking & Export pipeline (matching Mission04 / blender-asset-qa)
# ---------------------------------------------------------------------------

def setup_uvs_and_sharps(objs):
    for obj in objs:
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > radians(36.0):
                e.seam = True
                e.smooth = False
            else:
                e.smooth = True
        bm.to_mesh(me)
        bm.free()
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")

    # Pack group into shared 0..1 atlas UV layout cleanly
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=radians(60.0), island_margin=0.004, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=0.004, rotate=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")


def _new_img(name, res, colorspace="sRGB", alpha=False):
    img = bpy.data.images.new(name, width=res, height=res, alpha=alpha, float_buffer=False)
    img.colorspace_settings.name = colorspace
    return img


def _attach_bake_target(objs, img):
    nodes = []
    for o in objs:
        for slot in o.material_slots:
            mat = slot.material
            if not mat or not mat.node_tree:
                continue
            nt = mat.node_tree
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            nt.nodes.active = node
            nodes.append((nt, node))
    return nodes


def _cleanup_nodes(nodes):
    for nt, node in nodes:
        if node.name in nt.nodes:
            nt.nodes.remove(node)


def bake_atlas_group(objs, prefix, mat_name, res=2048):
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 16
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.use_clear = True
    scene.render.bake.use_selected_to_active = False

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    paths = {}

    # 1. BaseColor (sRGB, diffuse color only)
    img_bc = _new_img(f"{prefix}_BaseColor", res, "sRGB")
    nodes = _attach_bake_target(objs, img_bc)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    _cleanup_nodes(nodes)
    p_bc = TEX_DIR / f"{prefix}_BaseColor.png"
    img_bc.filepath_raw = str(p_bc)
    img_bc.file_format = "PNG"
    img_bc.save()
    paths["BaseColor"] = str(p_bc)

    # 2. Normal (Non-Color, OpenGL tangent space)
    img_n = _new_img(f"{prefix}_Normal", res, "Non-Color")
    nodes = _attach_bake_target(objs, img_n)
    bpy.ops.object.bake(type="NORMAL")
    _cleanup_nodes(nodes)
    p_n = TEX_DIR / f"{prefix}_Normal.png"
    img_n.filepath_raw = str(p_n)
    img_n.file_format = "PNG"
    img_n.save()
    paths["Normal"] = str(p_n)

    # 3. Roughness (Non-Color)
    img_r = _new_img(f"{prefix}_RoughTmp", res, "Non-Color")
    nodes = _attach_bake_target(objs, img_r)
    bpy.ops.object.bake(type="ROUGHNESS")
    _cleanup_nodes(nodes)
    rough_px = np.array(img_r.pixels[:], dtype=np.float32).reshape((res, res, 4))[:, :, 0]

    # 4. AO (Non-Color)
    scene.cycles.samples = 24
    img_ao = _new_img(f"{prefix}_AO", res, "Non-Color")
    nodes = _attach_bake_target(objs, img_ao)
    bpy.ops.object.bake(type="AO")
    _cleanup_nodes(nodes)
    p_ao = TEX_DIR / f"{prefix}_AO.png"
    img_ao.filepath_raw = str(p_ao)
    img_ao.file_format = "PNG"
    img_ao.save()
    paths["AO"] = str(p_ao)
    ao_px = np.array(img_ao.pixels[:], dtype=np.float32).reshape((res, res, 4))[:, :, 0]

    # 5. Emission (sRGB)
    scene.cycles.samples = 8
    img_em = _new_img(f"{prefix}_Emission", res, "sRGB")
    nodes = _attach_bake_target(objs, img_em)
    bpy.ops.object.bake(type="EMIT")
    _cleanup_nodes(nodes)
    p_em = TEX_DIR / f"{prefix}_Emission.png"
    img_em.filepath_raw = str(p_em)
    img_em.file_format = "PNG"
    img_em.save()
    paths["Emission"] = str(p_em)

    # 6. Metallic via temporary EMIT override
    saved_links = []
    for o in objs:
        for slot in o.material_slots:
            mat = slot.material
            if not mat or not mat.node_tree:
                continue
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            if not bsdf or not out:
                continue
            m_val = float(bsdf.inputs["Metallic"].default_value)
            em_node = nt.nodes.new("ShaderNodeEmission")
            em_node.inputs["Color"].default_value = (m_val, m_val, m_val, 1.0)
            em_node.inputs["Strength"].default_value = 1.0
            old_link = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
            nt.links.new(em_node.outputs["Emission"], out.inputs["Surface"])
            saved_links.append((nt, out, old_link, em_node))

    img_m = _new_img(f"{prefix}_MetalTmp", res, "Non-Color")
    nodes = _attach_bake_target(objs, img_m)
    bpy.ops.object.bake(type="EMIT")
    _cleanup_nodes(nodes)
    metal_px = np.array(img_m.pixels[:], dtype=np.float32).reshape((res, res, 4))[:, :, 0]

    for nt, out, old_link, em_node in saved_links:
        if old_link:
            nt.links.new(old_link, out.inputs["Surface"])
        if em_node.name in nt.nodes:
            nt.nodes.remove(em_node)

    # Pack URP MetallicSmoothness RGBA: R=Metallic, G=AO, B=0, A=Smoothness (1-Rough)
    packed = np.zeros((res, res, 4), dtype=np.float32)
    packed[:, :, 0] = np.clip(metal_px, 0.0, 1.0)
    packed[:, :, 1] = np.clip(ao_px, 0.0, 1.0)
    packed[:, :, 2] = 0.0
    packed[:, :, 3] = np.clip(1.0 - rough_px, 0.02, 0.96)

    img_ms = _new_img(f"{prefix}_MetallicSmoothness", res, "Non-Color", alpha=True)
    img_ms.pixels.foreach_set(packed.ravel())
    p_ms = TEX_DIR / f"{prefix}_MetallicSmoothness.png"
    img_ms.filepath_raw = str(p_ms)
    img_ms.file_format = "PNG"
    img_ms.save()
    paths["MetallicSmoothness"] = str(p_ms)

    bpy.data.images.remove(img_r)
    bpy.data.images.remove(img_m)

    # Wire final baked atlas material onto all objects in group
    mat = bpy.data.materials.new(mat_name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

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
    bsdf.inputs["Emission Strength"].default_value = 1.6

    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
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

    world = bpy.data.worlds.new("LabReviewWorld")
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.28, 0.34, 0.40, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    key_data = bpy.data.lights.new("LabKeySun", type="SUN")
    key_data.energy = 3.6
    key_data.color = (0.95, 0.97, 1.0)
    key = bpy.data.objects.new("LabKeySun", key_data)
    key.rotation_euler = Euler((radians(56), 0, radians(38)), "XYZ")
    scene.collection.objects.link(key)

    cam_data = bpy.data.cameras.new("LabCam")
    cam_data.lens = lens
    cam = bpy.data.objects.new("LabCam", cam_data)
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
    scene.name = "LabInterior_Kit"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = "AgX"

    arch_mats = create_arch_materials()
    bio_mats = create_bioprops_materials()
    roof_mats = create_rooftop_materials()

    arch_specs = [
        ("Lab_WallModule", build_wall_module, (-16.0, 16.0, 0.0)),
        ("Lab_DeconArch", build_decon_arch, (-7.0, 16.0, 0.0)),
        ("Lab_AtriumColumn", build_atrium_column, (0.0, 16.0, 0.0)),
        ("Lab_ObservationRail", build_observation_rail, (7.0, 16.0, 0.0)),
        ("Lab_CeilingBeam", build_ceiling_beam, (16.0, 16.0, 0.0)),
    ]

    bio_specs = [
        ("Lab_CultureTube_Hero", build_culture_tube_hero, (-12.0, 0.0, 0.0)),
        ("Lab_CultureTube_Breached", build_culture_tube_breached, (-6.0, 0.0, 0.0)),
        ("Lab_MedWorkstation", build_med_workstation, (0.0, 0.0, 0.0)),
        ("Lab_ServerRack", build_server_rack, (4.0, 0.0, 0.0)),
        ("Lab_BioCrateStack", build_bio_crate_stack, (8.0, 0.0, 0.0)),
        ("Lab_BioConsole_Hero", build_bio_console_hero, (12.0, 0.0, 0.0)),
    ]

    roof_specs = [
        ("Lab_RoofCommsArray_Hero", build_roof_comms_array_hero, (-12.0, -16.0, 0.0)),
        ("Lab_HelipadBeacon", build_helipad_beacon, (-4.0, -16.0, 0.0)),
        ("Lab_HelipadBlastGate_Hero", build_helipad_blast_gate_frame, (4.0, -16.0, 0.0)),
        ("Lab_HelipadBlastLeaf", build_helipad_blast_leaf, (15.0, -16.0, 0.0)),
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
    bio_objs = spawn_group(bio_specs, bio_mats)
    roof_objs = spawn_group(roof_specs, roof_mats)

    qa_only = "--qa-only" in sys.argv
    bpy.context.view_layer.update()
    setup_uvs_and_sharps(arch_objs)
    setup_uvs_and_sharps(bio_objs)
    setup_uvs_and_sharps(roof_objs)

    import qa_check
    import export_asset

    all_objs = arch_objs + bio_objs + roof_objs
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
        print(f"QA_ONLY_PASSED_{len(all_objs)}_OF_{len(all_objs)}")
        return

    tex_arch = bake_atlas_group(arch_objs, "T_LabArch", "M_LabArch_Atlas", res=2048)
    tex_bio = bake_atlas_group(bio_objs, "T_LabBioProps", "M_LabBioProps_Atlas", res=2048)
    tex_roof = bake_atlas_group(roof_objs, "T_LabRooftop", "M_LabRooftop_Atlas", res=2048)

    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)

    beauty_arch = EVIDENCE_DIR / "LabKit_Arch_beauty.png"
    beauty_bio = EVIDENCE_DIR / "LabKit_BioProps_beauty.png"
    beauty_roof = EVIDENCE_DIR / "LabKit_Rooftop_beauty.png"
    render_beauty_shot(beauty_arch, (2.0, -14.0, 12.0), (0.0, 16.0, 3.2), lens=24)
    render_beauty_shot(beauty_bio, (2.0, -18.0, 8.5), (0.0, 0.0, 2.4), lens=24)
    render_beauty_shot(beauty_roof, (2.0, -38.0, 11.0), (2.0, -16.0, 2.8), lens=24)

    exp = export_asset.run(
        preset="unity",
        objects=[o.name for o in all_objs],
        batch=True,
        out=str(EXPORT_DIR / "Lab.fbx"),
        no_anim=True,
    )
    print("EXPORT_REPORT:", json.dumps(exp, indent=2))
    print("BEAUTIES:", str(beauty_arch), str(beauty_bio), str(beauty_roof))
    print("TEXTURES_ARCH:", json.dumps(tex_arch))
    print("TEXTURES_BIO:", json.dumps(tex_bio))
    print("TEXTURES_ROOF:", json.dumps(tex_roof))


if __name__ == "__main__":
    run()
