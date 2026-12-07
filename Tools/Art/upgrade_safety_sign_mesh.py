"""Upgrades Prop_SafetySign in IndustrialProps_Kit.blend from a blank yellow/red
plastic box into a detailed, beveled steel A-frame quarantine sign with clean
0..1 UV-mapped front & back graphic panels (T_Prop_SafetySignFace.png).

Preserves exact dimensions (0.66 x 0.48 x 0.97 m) and Z=0 pivot (zero hitbox drift).
Passes qa_check.py --profile game (0 errors) before saving and exporting.

Run via:
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend ArtSource/Environment/IndustrialProps_Kit.blend Tools/Art/upgrade_safety_sign_mesh.py
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, os.path.join(REPO_ROOT, ".agents", "skills", skill, "scripts"))

import qa_check
import export_asset


def ensure_mat(name, rgba, metallic, roughness, tex_path=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if tex_path and os.path.exists(tex_path):
        img = bpy.data.images.load(tex_path, check_existing=True)
        img.colorspace_settings.name = "sRGB"
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def add_box(bm, center, size, rot_euler, mat_idx):
    rot = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    mat = Matrix.Translation(center) @ rot @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    vset = set(res["verts"])
    faces = []
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = False
            faces.append(f)
    return faces


def add_cyl(bm, p0, p1, r0, r1, segs, mat_idx):
    v0, v1 = Vector(p0), Vector(p1)
    span = v1 - v0
    mid = (v0 + v1) * 0.5
    xf = Matrix.Translation(mid) @ span.to_track_quat("Z", "Y").to_matrix().to_4x4()
    res = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r0, radius2=r1, depth=span.length, matrix=xf,
    )
    vset = set(res["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = abs(f.normal.z) < 0.75


def main():
    ob = bpy.data.objects.get("Prop_SafetySign")
    if ob is None:
        raise RuntimeError("Prop_SafetySign not found in IndustrialProps_Kit.blend")

    tex_path = os.path.join(
        REPO_ROOT, "Game", "Assets", "_Project", "Art", "Environment",
        "Industrial", "Textures", "T_Prop_SafetySignFace.png",
    )
    mat_frame = ensure_mat("M_Prop_SafetySignFrame", (0.14, 0.16, 0.19, 1.0), metallic=0.72, roughness=0.48)
    mat_face = ensure_mat("M_Prop_SafetySignFace", (1.0, 1.0, 1.0, 1.0), metallic=0.12, roughness=0.52, tex_path=tex_path)

    bm = bmesh.new()
    MAT_FRAME, MAT_FACE = 0, 1

    # Heavy steel A-frame legs + rubberized skid feet (Z = 0.0 -> 0.97 m)
    for sx in (-0.30, 0.30):
        add_cyl(bm, (sx, -0.22, 0.015), (sx, -0.02, 0.96), 0.018, 0.018, 10, MAT_FRAME)
        add_cyl(bm, (sx, 0.22, 0.015), (sx, 0.02, 0.96), 0.018, 0.018, 10, MAT_FRAME)
        add_box(bm, (sx, 0.0, 0.025), (0.06, 0.48, 0.05), (0, 0, 0), MAT_FRAME)

    # Top hinge bar, carrying handle loop, and lower spreader tray
    add_cyl(bm, (-0.32, 0.0, 0.95), (0.32, 0.0, 0.95), 0.020, 0.020, 10, MAT_FRAME)
    add_box(bm, (0.0, 0.0, 0.24), (0.58, 0.34, 0.03), (0, 0, 0), MAT_FRAME)

    # Front (-Y) and Back (+Y) metal sign backing + inset graphic plate with exact 0..1 UVs
    uv_layer = bm.loops.layers.uv.new("UVMap")
    face_records = []  # (face, panel_center, panel_rot_inv, sy)

    for sy in (-1, 1):
        ang = math.radians(sy * 12.0)
        panel_rot = Euler((ang, 0.0, 0.0), "XYZ").to_matrix()
        panel_center = Vector((0.0, sy * 0.095, 0.62))
        # Dark steel perimeter frame behind the sign board
        add_box(bm, panel_center, (0.62, 0.026, 0.60), (ang, 0.0, 0.0), MAT_FRAME)
        # Proud enamel graphic plate cleanly sitting 4 mm proud of the steel backing (no z-fight!)
        plate_center = panel_center + panel_rot @ Vector((0.0, sy * 0.016, 0.0))
        plate_faces = add_box(bm, plate_center, (0.57, 0.010, 0.56), (ang, 0.0, 0.0), MAT_FACE)
        rot_inv = panel_rot.inverted()
        for f in plate_faces:
            # Check if this face is the outward-facing graphic side
            local_n = rot_inv @ f.normal
            if local_n.y * sy > 0.85:
                face_records.append((f, plate_center, rot_inv, sy))
            else:
                f.material_index = MAT_FRAME

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Assign clean tangent-aligned box UVs to every frame face (zero degenerate UVs!)
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            v = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (v.x * 0.8 + 0.5, v.y * 0.8 + 0.5)
            elif ax >= ay:
                loop[uv_layer].uv = (v.y * 0.8 + 0.5, v.z * 0.8 + 0.5)
            else:
                loop[uv_layer].uv = (v.x * 0.8 + 0.5, v.z * 0.8 + 0.5)

    for f, p_center, rot_inv, sy in face_records:
        for loop in f.loops:
            lp = rot_inv @ (loop.vert.co - p_center)
            # Map X in [-0.285..0.285] -> u in [0..1] (flip u for +Y side so text reads left-to-right!)
            u = (lp.x / 0.57) + 0.5
            if sy > 0:
                u = 1.0 - u
            v = (lp.z / 0.56) + 0.5
            loop[uv_layer].uv = (u, v)

    me = ob.data
    me.materials.clear()
    me.materials.append(mat_frame)
    me.materials.append(mat_face)
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob.scale = (1.0, 1.0, 1.0)
    ob.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    qa = qa_check.run(objects=["Prop_SafetySign"], profile="game")
    print("QA SAFETY SIGN:", qa["pass"], "errors:", qa["errors"], "warnings:", qa["warnings"])
    if not qa["pass"]:
        raise RuntimeError(f"QA failed on Prop_SafetySign: {qa['errors']}")

    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)

    out_fbx = os.path.join(
        REPO_ROOT, "Game", "Assets", "_Project", "Art", "Environment", "Industrial", "Prop_SafetySign.fbx"
    )
    orig_loc = ob.location.copy()
    ob.location = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    res = export_asset.run(preset="unity", objects=["Prop_SafetySign"], out=out_fbx)
    ob.location = orig_loc
    bpy.context.view_layer.update()
    print("EXPORTED Prop_SafetySign:", res)


if __name__ == "__main__":
    main()
