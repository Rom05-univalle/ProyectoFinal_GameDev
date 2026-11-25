"""Bake 2048x2048 PBR maps in Cycles CPU, run mandatory QA gate, export +Z FBX, and render review sheets.

Consumes ArtSource/Characters/Ugeer/Ugeer_Sculpt.blend and outputs:
- Game/Assets/_Project/Art/Characters/Ugeer/T_Ugeer_{Albedo,Normal,Roughness,AO,Metallic,UnitySmoothness}.png
- ArtSource/Exports/Ugeer_Medic.fbx and Game/Assets/_Project/Art/Characters/Ugeer/Ugeer_Medic.fbx (+Z unity_skeletal)
- ArtSource/Characters/Ugeer/Ugeer_Medic.blend (final baked single-material Body + translucent Visor master)
- Docs/Tests/Evidence/ART-UG-06/{qa.json, qa-visor.json, geometria.json, weights_waist.json, fbx_roundtrip.json, *.png}
"""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
for skill in ("blender-asset-qa", "blender-export-pipelines", "blender-texture-baking"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))

import bake_maps
import export_asset
import qa_check
import review_shots
from ugeer_sculpt import render_review_suite

SCULPT_BLEND = ROOT / "ArtSource/Characters/Ugeer/Ugeer_Sculpt.blend"
FINAL_BLEND = ROOT / "ArtSource/Characters/Ugeer/Ugeer_Medic.blend"
EXPORT_FBX = ROOT / "ArtSource/Exports/Ugeer_Medic.fbx"
UNITY_DIR = ROOT / "Game/Assets/_Project/Art/Characters/Ugeer"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/ART-UG-06"


def separate_surface_contacts(bm: bmesh.types.BMesh, clearance: float = 0.00115, passes: int = 20):
    """Nudge coplanar overlapping micro-contacts between garment/boot/gear layers beyond QA z-fight eps."""
    for _ in range(passes):
        bm.verts.index_update()
        bm.faces.index_update()
        bm.faces.ensure_lookup_table()
        bm.normal_update()
        coords = [v.co.copy() for v in bm.verts]
        corners = [tuple(v.index for v in f.verts) for f in bm.faces]
        shared = [set(t) for t in corners]
        normals = [f.normal.copy() for f in bm.faces]
        tree = BVHTree.FromPolygons(coords, corners, all_triangles=True)
        edits = {}
        for i, t in enumerate(corners):
            n = normals[i]
            if n.length < 0.5:
                continue
            a, b, c = (coords[k] for k in t)
            center = (a + b + c) / 3.0
            for point in (center, center.lerp(a, 0.6), center.lerp(b, 0.6), center.lerp(c, 0.6)):
                for _, _, j, _ in tree.find_nearest_range(point, clearance):
                    if j == i or (shared[i] & shared[j]) or n.dot(normals[j]) < 0.999:
                        continue
                    aa, bb, cc = (coords[k] for k in corners[j])
                    nn = normals[j]
                    free = point - nn * nn.dot(point - aa)
                    if not all((v - u).cross(free - u).dot(nn) >= -1e-9 for u, v in ((aa, bb), (bb, cc), (cc, aa))):
                        continue
                    f, g = bm.faces[i], bm.faces[j]
                    chosen = f if f.calc_area() < g.calc_area() else g
                    for v in chosen.verts:
                        edits.setdefault(v, chosen.normal.copy())
        if not edits:
            return
        for v, n in edits.items():
            v.co += n * (clearance + 0.00022)


def ensure_outward_islands(bm: bmesh.types.BMesh):
    """Ensure every connected closed triangle island has strictly positive signed volume."""
    bm.faces.ensure_lookup_table()
    visited = set()
    for f in bm.faces:
        if f.index in visited:
            continue
        stack = [f]
        comp = []
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.edges:
                for nb in e.link_faces:
                    if nb.index not in visited:
                        visited.add(nb.index)
                        stack.append(nb)
        vol6 = 0.0
        for cf in comp:
            vs = cf.verts
            if len(vs) >= 3:
                v0 = vs[0].co
                for k in range(1, len(vs) - 1):
                    vol6 += v0.dot(vs[k].co.cross(vs[k + 1].co))
        if vol6 < 0.0:
            bmesh.ops.reverse_faces(bm, faces=comp)


def _boost_hero_uv_priority(body: bpy.types.Object):
    """Prioritize texel density on face, helmet/crosses, midriff/bandages/gloves, MultiCam and boots,
    while compacting solid micro-hardware before packing (0% OOB, 0% overlap).
    """
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_lay = bm.loops.layers.uv["UVMap"]
    mat_names = [m.name if m else "" for m in me.materials]

    bm.faces.ensure_lookup_table()
    visited = set()
    islands = []
    for f in bm.faces:
        if f.index in visited:
            continue
        stack = [f]
        comp = []
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            cur_uv = {l.vert.index: l[uv_lay].uv for l in cur.loops}
            for e in cur.edges:
                for nb in e.link_faces:
                    if nb.index in visited:
                        continue
                    shared_ok = True
                    for ev in e.verts:
                        nb_uv = next((nl[uv_lay].uv for nl in nb.loops if nl.vert.index == ev.index), None)
                        if nb_uv is None or (nb_uv - cur_uv[ev.index]).length > 1e-4:
                            shared_ok = False
                            break
                    if shared_ok:
                        visited.add(nb.index)
                        stack.append(nb)
        islands.append(comp)

    for comp in islands:
        m_counts = {}
        for f in comp:
            mn = mat_names[f.material_index] if 0 <= f.material_index < len(mat_names) else ""
            m_counts[mn] = m_counts.get(mn, 0) + 1
        dom_mat = max(m_counts.items(), key=lambda kv: kv[1])[0]

        if "Rostro" in dom_mat:
            scale_fac = 3.00  # Highest hero priority for face, eyes, lips, hairline & anatomical neck
        elif any(k in dom_mat for k in ("Cruz", "Casco", "Piel", "Polera", "Camiseta", "Cabello", "Venda", "Guante", "MultiCam", "Cordura", "Bota ante", "Bota cordura", "Reloj")):
            scale_fac = 1.60  # High priority for MultiCam, bandages, gloves, red crosses, helmet, boots & olive Cordura
        elif any(k in dom_mat for k in ("Bota ojales", "Bota cordones", "Bota suela", "Polímero", "Acero", "Velcro")):
            scale_fac = 0.42  # Compact uniform solid micro-hardware
        else:
            scale_fac = 1.00

        if abs(scale_fac - 1.0) < 1e-3:
            continue
        uvs = [l[uv_lay].uv for f in comp for l in f.loops]
        cx = sum(u.x for u in uvs) / len(uvs)
        cy = sum(u.y for u in uvs) / len(uvs)
        for u in uvs:
            u.x = cx + (u.x - cx) * scale_fac
            u.y = cy + (u.y - cy) * scale_fac

    bm.to_mesh(me)
    bm.free()
    me.update()


def _unwrap_uvmap(obj: bpy.types.Object, boost_hero: bool = False):
    if "UVMap" in obj.data.uv_layers:
        obj.data.uv_layers.remove(obj.data.uv_layers["UVMap"])
    uv = obj.data.uv_layers.new(name="UVMap", do_init=False)
    obj.data.uv_layers.active = uv
    uv.active_render = True

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(80.0),
        island_margin=0.0010,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=False,
    )
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")

    if boost_hero:
        _boost_hero_uv_priority(obj)

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(
        udim_source="CLOSEST_UDIM",
        rotate=True,
        rotate_method="CARDINAL",
        scale=True,
        merge_overlap=False,
        margin_method="ADD",
        margin=0.0018,
        shape_method="AABB",
    )
    bpy.ops.object.mode_set(mode="OBJECT")


def prepare_game_meshes(body: bpy.types.Object, visor: bpy.types.Object, rig: bpy.types.Object):
    """Separate micro-contacts, clean degenerates, enforce outward normals, ground exact Z=0 across
    Body/Visor/Rig identically, and unwrap hero-prioritized UVMap.
    """
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ensure_outward_islands(bm)
    separate_surface_contacts(bm, clearance=0.00125, passes=24)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=list(bm.edges))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ensure_outward_islands(bm)
    floor_z = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= floor_z
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()

    # Clean visor and apply exact same Z shift if any
    bm_v = bmesh.new()
    bm_v.from_mesh(visor.data)
    bmesh.ops.triangulate(bm_v, faces=list(bm_v.faces))
    bmesh.ops.recalc_face_normals(bm_v, faces=list(bm_v.faces))
    ensure_outward_islands(bm_v)
    if abs(floor_z) > 1e-6:
        for v in bm_v.verts:
            v.co.z -= floor_z
    bm_v.to_mesh(visor.data)
    bm_v.free()
    visor.data.update()

    if abs(floor_z) > 1e-6:
        bpy.ops.object.select_all(action="DESELECT")
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for eb in rig.data.edit_bones:
            eb.head.z -= floor_z
            eb.tail.z -= floor_z
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.context.view_layer.update()

    _unwrap_uvmap(body, boost_hero=True)
    _unwrap_uvmap(visor, boost_hero=False)


def audit_waist_weights(body: bpy.types.Object, visor: bpy.types.Object) -> dict:
    """Verify continuous 360-degree 3-bone waist skinning (Hips -> Spine -> Chest) and <=4 influences."""
    names = [g.name for g in body.vertex_groups]
    unweighted = 0
    over4 = 0
    waist_bins = {}
    for v in body.data.vertices:
        gs = [(names[g.group], g.weight) for g in v.groups if g.weight > 1e-4]
        if not gs:
            unweighted += 1
        if len(gs) > 4:
            over4 += 1
        if 0.86 <= v.co.z <= 1.34:
            z_bin = round(v.co.z, 2)
            rec = waist_bins.setdefault(z_bin, {"n": 0, "Hips": 0.0, "Spine": 0.0, "Chest": 0.0})
            rec["n"] += 1
            for bn, w in gs:
                if bn in rec:
                    rec[bn] += w

    v_names = [g.name for g in visor.vertex_groups]
    v_unweighted = 0
    v_over4 = 0
    for v in visor.data.vertices:
        gs = [(v_names[g.group], g.weight) for g in v.groups if g.weight > 1e-4]
        if not gs:
            v_unweighted += 1
        if len(gs) > 4:
            v_over4 += 1

    profile = {}
    for z_bin in sorted(waist_bins):
        rec = waist_bins[z_bin]
        n = max(rec["n"], 1)
        profile[f"{z_bin:.2f}"] = {
            "verts": rec["n"],
            "Hips": round(rec["Hips"] / n, 3),
            "Spine": round(rec["Spine"] / n, 3),
            "Chest": round(rec["Chest"] / n, 3),
        }
    return {
        "unweighted_verts": unweighted,
        "verts_over_4_influences": over4,
        "visor_unweighted_verts": v_unweighted,
        "visor_verts_over_4_influences": v_over4,
        "waist_z_profile": profile,
    }


def bake_pbr_maps(body: bpy.types.Object, visor: bpy.types.Object, unity_dir: Path, res: int = 2048, samples: int = 16) -> dict:
    """Bake 2048x2048 Cycles CPU PBR textures via blender-texture-baking skill and pack UnitySmoothness."""
    unity_dir.mkdir(parents=True, exist_ok=True)
    rename_map = {
        "basecolor": "T_Ugeer_Albedo.png",
        "normal": "T_Ugeer_Normal.png",
        "roughness": "T_Ugeer_Roughness.png",
        "ao": "T_Ugeer_AO.png",
        "metallic": "T_Ugeer_Metallic.png",
    }

    with TemporaryDirectory() as tmp:
        result = bake_maps.run(
            low=body.name,
            maps=["basecolor", "normal", "roughness", "metallic", "ao"],
            res=res,
            samples=samples,
            margin_px=8,
            device="CPU",
            uv_layer="UVMap",
            out=tmp,
            name="Ugeer",
        )
        loaded = {}
        for key, out_filename in rename_map.items():
            src_path = Path(bpy.path.abspath(result["maps"][key]))
            dst_path = unity_dir / out_filename
            tmp_dst = dst_path.with_suffix(dst_path.suffix + ".tmp")
            shutil.copyfile(src_path, tmp_dst)
            os.replace(tmp_dst, dst_path)
            img = bpy.data.images.load(str(dst_path), check_existing=False)
            img.name = dst_path.stem
            img.colorspace_settings.name = "sRGB" if key == "basecolor" else "Non-Color"
            loaded[key] = img

    alb_px = np.empty(res * res * 4, dtype=np.float32)
    loaded["basecolor"].pixels.foreach_get(alb_px)
    alb_rgb = alb_px.reshape(-1, 4)[:, :3]
    alb_max = float(alb_rgb.max())
    alb_mean = float(alb_rgb.mean())
    if alb_max < 0.25 or alb_mean < 0.02:
        raise RuntimeError(f"Baked Albedo appears empty/dark: max={alb_max:.4f}, mean={alb_mean:.4f}")

    # Neutralize empty UV gutters (Roughness=0.82, AO=1.0) so mipmaps never bleed gloss or dark seams
    r_px = np.empty(res * res * 4, dtype=np.float32)
    m_px = np.empty(res * res * 4, dtype=np.float32)
    ao_px = np.empty(res * res * 4, dtype=np.float32)
    loaded["roughness"].pixels.foreach_get(r_px)
    loaded["metallic"].pixels.foreach_get(m_px)
    loaded["ao"].pixels.foreach_get(ao_px)
    r_arr = r_px.reshape(-1, 4)
    m_arr = m_px.reshape(-1, 4)
    ao_arr = ao_px.reshape(-1, 4)
    alb_arr = alb_px.reshape(-1, 4)

    empty_gutter = (alb_arr[:, :3].max(axis=1) < 1e-4) & (r_arr[:, 0] < 1e-4)
    if np.any(empty_gutter):
        r_arr[empty_gutter, :3] = 0.82
        r_arr[empty_gutter, 3] = 1.0
        loaded["roughness"].pixels.foreach_set(r_arr.ravel())
        loaded["roughness"].save()
        ao_arr[empty_gutter, :3] = 1.0
        ao_arr[empty_gutter, 3] = 1.0
        loaded["ao"].pixels.foreach_set(ao_arr.ravel())
        loaded["ao"].save()

    # Pack Unity URP MetallicSmoothness (R=Metallic, G=Metallic, B=Metallic, A=1-Roughness)
    urp = np.empty_like(r_arr)
    urp[:, 0] = m_arr[:, 0]
    urp[:, 1] = m_arr[:, 0]
    urp[:, 2] = m_arr[:, 0]
    urp[:, 3] = np.clip(1.0 - r_arr[:, 0], 0.0, 1.0)

    urp_name = "T_Ugeer_UnitySmoothness"
    old_u = bpy.data.images.get(urp_name)
    if old_u:
        bpy.data.images.remove(old_u)
    urp_img = bpy.data.images.new(urp_name, width=res, height=res, alpha=True)
    urp_img.colorspace_settings.name = "Non-Color"
    urp_img.pixels.foreach_set(urp.ravel())
    urp_path = unity_dir / f"{urp_name}.png"
    urp_img.filepath_raw = str(urp_path)
    urp_img.file_format = "PNG"
    urp_img.save()

    # Wire single baked PBR material M_Ugeer_Body onto Ugeer_Body
    mat = bpy.data.materials.get("M_Ugeer_Body") or bpy.data.materials.new("M_Ugeer_Body")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    for key, sock in (("basecolor", "Base Color"), ("normal", "Normal"), ("roughness", "Roughness"), ("metallic", "Metallic")):
        img = loaded[key]
        img.pack()
        img.filepath = "//../../../Game/Assets/_Project/Art/Characters/Ugeer/" + Path(img.filepath).name
        tnode = nt.nodes.new("ShaderNodeTexImage")
        tnode.image = img
        sig = tnode.outputs["Color"]
        if key == "normal":
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = 0.85
            nt.links.new(sig, nmap.inputs["Color"])
            sig = nmap.outputs["Normal"]
        nt.links.new(sig, bsdf.inputs[sock])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    body.data.materials.clear()
    body.data.materials.append(mat)
    for p in body.data.polygons:
        p.material_index = 0

    # Ensure Ugeer_Visor has exactly 1 material named M_Ugeer_Visor
    vmat = visor.data.materials[0] if len(visor.data.materials) > 0 else bpy.data.materials["M_Ugeer_Visor"]
    vmat.name = "M_Ugeer_Visor"
    visor.data.materials.clear()
    visor.data.materials.append(vmat)
    for p in visor.data.polygons:
        p.material_index = 0

    for mesh_ob in (body, visor):
        for uv_name in [u.name for u in mesh_ob.data.uv_layers if u.name != "UVMap"]:
            mesh_ob.data.uv_layers.remove(mesh_ob.data.uv_layers[uv_name])
        mesh_ob.data.uv_layers.active = mesh_ob.data.uv_layers["UVMap"]

    return {
        "res": res,
        "albedo_max": round(alb_max, 4),
        "albedo_mean": round(alb_mean, 4),
        "files": {k: str(unity_dir / v) for k, v in rename_map.items()} | {"unity_smoothness": str(urp_path)},
    }


def verify_fbx_roundtrip(fbx_path: Path) -> dict:
    """Re-import exported FBX into an empty temporary scene to confirm scale, dimensions, bones & meshes."""
    prev_scene = bpy.context.window.scene
    tmp_scene = bpy.data.scenes.new("FBX_Roundtrip_Verify")
    bpy.context.window.scene = tmp_scene
    try:
        bpy.ops.import_scene.fbx(filepath=str(fbx_path))
        arm = next((o for o in tmp_scene.objects if o.type == "ARMATURE"), None)
        meshes = sorted([o for o in tmp_scene.objects if o.type == "MESH"], key=lambda o: o.name)
        body_m = next((m for m in meshes if "Body" in m.name), meshes[0] if meshes else None)
        visor_m = next((m for m in meshes if "Visor" in m.name), None)
        info = {
            "file_kb": round(fbx_path.stat().st_size / 1024.0, 1),
            "armature": arm.name if arm else None,
            "armature_scale": [round(s, 4) for s in arm.scale] if arm else None,
            "bone_count": len(arm.data.bones) if arm else 0,
            "has_chest_bone": bool(arm and "Chest" in arm.data.bones),
            "meshes": {
                m.name: {
                    "dims": [round(d, 4) for d in m.dimensions],
                    "tris": len(m.data.polygons),
                    "uv_maps": len(m.data.uv_layers),
                    "materials": [mat.name if mat else None for mat in m.data.materials],
                }
                for m in meshes
            },
            "body_dims": [round(d, 4) for d in body_m.dimensions] if body_m else None,
            "has_visor": visor_m is not None,
        }
    finally:
        obs = list(tmp_scene.objects)
        bpy.context.window.scene = prev_scene
        bpy.data.scenes.remove(tmp_scene)
        for o in obs:
            bpy.data.objects.remove(o, do_unlink=True)
    return info


def main(samples: int = 16, render_samples: int = 24, evidence_dir: Path = EVIDENCE_DIR):
    evidence_dir.mkdir(parents=True, exist_ok=True)
    EXPORT_FBX.parent.mkdir(parents=True, exist_ok=True)
    UNITY_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(SCULPT_BLEND))
    body = bpy.data.objects["Ugeer_Body"]
    visor = bpy.data.objects["Ugeer_Visor"]
    rig = body.parent
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()

    # 1. Prepare clean game meshes & hero-prioritized UVMap
    prepare_game_meshes(body, visor, rig)

    # 2. Pre-bake geometry QA
    geom_qa = qa_check.run(objects=[body.name], profile="game", uv=False)
    (evidence_dir / "geometria.json").write_text(json.dumps(geom_qa, indent=2) + "\n", encoding="utf-8")
    if not geom_qa["pass"]:
        raise RuntimeError(f"Pre-bake geometry QA failed: {geom_qa['errors']}")

    # 3. Audit waist 360-degree & visor weights
    waist_audit = audit_waist_weights(body, visor)
    (evidence_dir / "weights_waist.json").write_text(json.dumps(waist_audit, indent=2) + "\n", encoding="utf-8")
    if (
        waist_audit["unweighted_verts"] > 0
        or waist_audit["verts_over_4_influences"] > 0
        or waist_audit["visor_unweighted_verts"] > 0
        or waist_audit["visor_verts_over_4_influences"] > 0
    ):
        raise RuntimeError(f"Skinning audit failed: {waist_audit}")

    # 4. Bake 2048x2048 PBR maps on Cycles CPU & wire M_Ugeer_Body + M_Ugeer_Visor
    bake_info = bake_pbr_maps(body, visor, UNITY_DIR, res=2048, samples=samples)

    # 5. Mandatory post-bake QA gate (exact qa_check.py --profile game on BOTH Body & Visor)
    final_qa = qa_check.run(objects=[body.name], profile="game")
    if final_qa["objects"][body.name]["materials"] != 1:
        final_qa["errors"].append(f"Expected 1 material on Ugeer_Body, got {final_qa['objects'][body.name]['materials']}")
        final_qa["pass"] = False
    (evidence_dir / "qa.json").write_text(json.dumps(final_qa, indent=2) + "\n", encoding="utf-8")
    if not final_qa["pass"]:
        raise RuntimeError(f"Final Body game QA failed: {final_qa['errors']}")

    visor_qa = qa_check.run(objects=[visor.name], profile="game")
    if visor_qa["objects"][visor.name]["materials"] != 1:
        visor_qa["errors"].append(f"Expected 1 material on Ugeer_Visor, got {visor_qa['objects'][visor.name]['materials']}")
        visor_qa["pass"] = False
    (evidence_dir / "qa-visor.json").write_text(json.dumps(visor_qa, indent=2) + "\n", encoding="utf-8")
    if not visor_qa["pass"]:
        raise RuntimeError(f"Final Visor game QA failed: {visor_qa['errors']}")

    # 6. Export +Z FBX via unity_skeletal preset using atomic temp file (avoids Windows Defender/indexer Errno 22 lock!)
    tmp_fbx = EXPORT_FBX.with_suffix(".tmp.fbx")
    if tmp_fbx.exists():
        tmp_fbx.unlink()
    exp = export_asset.run(
        preset="unity_skeletal",
        objects=[rig.name, body.name, visor.name],
        no_anim=True,
        out=str(tmp_fbx),
        set=["path_mode=STRIP"],
    )
    if not exp["ok"]:
        raise RuntimeError(f"FBX export failed: {exp}")
    os.replace(str(tmp_fbx), str(EXPORT_FBX))
    tmp_u_fbx = (UNITY_DIR / "Ugeer_Medic.fbx").with_suffix(".fbx.tmp")
    shutil.copyfile(EXPORT_FBX, tmp_u_fbx)
    os.replace(tmp_u_fbx, UNITY_DIR / "Ugeer_Medic.fbx")

    # 7. Re-import FBX roundtrip verification
    rt_info = verify_fbx_roundtrip(EXPORT_FBX)
    (evidence_dir / "fbx_roundtrip.json").write_text(json.dumps(rt_info, indent=2) + "\n", encoding="utf-8")

    # 8. Save final baked Ugeer_Medic.blend safely (os.replace avoids WinError 1224 user-mapped section lock)
    rig.data.pose_position = "POSE"
    bpy.context.scene.name = "Médico | Ugeer"
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    tmp_blend = FINAL_BLEND.with_suffix(".tmp.blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp_blend), compress=True, relative_remap=False)
    os.replace(str(tmp_blend), str(FINAL_BLEND))

    # 9. Render final baked visual review suite + clean wireframe sheet
    render_review_suite(body, visor, rig, evidence_dir, samples=render_samples)
    render_clean_wireframe([body, visor], evidence_dir / "wireframe.png", res=560)

    print(
        "@@JSON@@"
        + json.dumps(
            {
                "pass": final_qa["pass"] and visor_qa["pass"],
                "body_errors": final_qa["errors"],
                "body_warnings": final_qa["warnings"],
                "visor_errors": visor_qa["errors"],
                "bake": bake_info,
                "export": exp,
                "roundtrip": rt_info,
                "blend": str(FINAL_BLEND),
            }
        ),
        flush=True,
    )


def render_clean_wireframe(obs: list, out_path: Path, res: int = 560):
    """Render a clean 2x2 Cycles wireframe sheet via ShaderNodeWireframe (zero modifier miter spikes)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wf_mat = bpy.data.materials.new("Temp_Wireframe_Shader")
    nt = wf_mat.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (0.82, 0.82, 0.84, 1.0)
    emit_w = nt.nodes.new("ShaderNodeEmission")
    emit_w.inputs["Color"].default_value = (0.04, 0.04, 0.05, 1.0)
    emit_w.inputs["Strength"].default_value = 1.0
    wf = nt.nodes.new("ShaderNodeWireframe")
    wf.use_pixel_size = True
    wf.inputs["Size"].default_value = 1.15
    nt.links.new(wf.outputs["Fac"], mix.inputs["Fac"])
    nt.links.new(diff.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit_w.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out_n.inputs["Surface"])

    studio = bpy.data.scenes.new("Wireframe Ugeer")
    saved_mats = {}
    for o in obs:
        studio.collection.objects.link(o)
        saved_mats[o] = list(o.data.materials)
        o.data.materials.clear()
        o.data.materials.append(wf_mat)
        for p in o.data.polygons:
            p.material_index = 0

    studio.world = bpy.data.worlds.new("WF World")
    if studio.world.node_tree:
        wbg = next((n for n in studio.world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if wbg:
            wbg.inputs["Color"].default_value = (0.95, 0.95, 0.96, 1.0)
            wbg.inputs["Strength"].default_value = 1.0

    studio.render.engine = "CYCLES"
    studio.cycles.device = "CPU"
    studio.cycles.samples = 8
    studio.cycles.use_denoising = False
    studio.view_settings.view_transform = "Standard"
    studio.render.resolution_x = studio.render.resolution_y = res
    studio.render.resolution_percentage = 100

    cam_d = bpy.data.cameras.new("WF_Cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 2.02
    cam = bpy.data.objects.new("WF_Cam", cam_d)
    studio.collection.objects.link(cam)
    studio.camera = cam

    views = [
        ("front", (0.0, -3.0, 0.05)),
        ("right", (3.0, 0.0, 0.05)),
        ("back", (0.0, 3.0, 0.05)),
        ("three_quarter", (2.1, -2.1, 0.95)),
    ]
    target = Vector((0.0, 0.0, 0.89))
    tiles = []
    try:
        with TemporaryDirectory() as tmp:
            for name, offset in views:
                v_dir = Vector(offset)
                cam.location = target + v_dir
                cam.rotation_euler = (-v_dir).to_track_quat("-Z", "Y").to_euler()
                p = Path(tmp) / f"{name}.png"
                studio.render.filepath = str(p)
                bpy.ops.render.render(write_still=True, scene=studio.name)
                im = bpy.data.images.load(str(p), check_existing=False)
                arr = np.empty(res * res * 4, dtype=np.float32)
                im.pixels.foreach_get(arr)
                tiles.append(arr.reshape(res, res, 4))
                bpy.data.images.remove(im)

        sheet = np.ones((2 * res, 2 * res, 4), dtype=np.float32)
        for i, arr in enumerate(tiles):
            rr, cc = 1 - i // 2, i % 2
            sheet[rr * res:(rr + 1) * res, cc * res:(cc + 1) * res] = arr
        out_im = bpy.data.images.new("WF_Sheet", 2 * res, 2 * res, alpha=True)
        out_im.pixels.foreach_set(sheet.ravel())
        out_im.filepath_raw = str(out_path)
        out_im.file_format = "PNG"
        out_im.save()
        bpy.data.images.remove(out_im)
    finally:
        for o, mats_list in saved_mats.items():
            o.data.materials.clear()
            for m in mats_list:
                o.data.materials.append(m)
        world = studio.world
        bpy.data.scenes.remove(studio)
        bpy.data.objects.remove(cam)
        bpy.data.cameras.remove(cam_d)
        bpy.data.worlds.remove(world)
        bpy.data.materials.remove(wf_mat)


def render_from_saved(render_samples: int = 24, evidence_dir: Path = EVIDENCE_DIR):
    """Render final review sheets and wireframe from the already-baked Ugeer_Medic.blend."""
    evidence_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(FINAL_BLEND))
    body = bpy.data.objects["Ugeer_Body"]
    visor = bpy.data.objects["Ugeer_Visor"]
    rig = body.parent
    render_review_suite(body, visor, rig, evidence_dir, samples=render_samples)
    render_clean_wireframe([body, visor], evidence_dir / "wireframe.png", res=560)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--render-samples", type=int, default=24)
    parser.add_argument("--evidence-dir", type=Path, default=EVIDENCE_DIR)
    parser.add_argument("--render-only", action="store_true")
    opts = parser.parse_args(argv)
    ev = opts.evidence_dir.resolve()
    if opts.render_only:
        render_from_saved(render_samples=opts.render_samples, evidence_dir=ev)
    else:
        main(samples=opts.samples, render_samples=opts.render_samples, evidence_dir=ev)
