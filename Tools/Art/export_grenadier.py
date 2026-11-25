"""Bake 2048x2048 PBR maps in Cycles CPU, run mandatory QA gate, export +Z FBX, and render review sheets.

Consumes ArtSource/Characters/Grenadier/Grenadier_Sculpt.blend and outputs:
- Game/Assets/_Project/Art/Characters/Grenadier/T_Grenadier_{Albedo,Normal,Roughness,AO,Metallic,UnitySmoothness}.png
- ArtSource/Exports/Grenadier.fbx and Game/Assets/_Project/Art/Characters/Grenadier/Grenadier.fbx (+Z unity_skeletal)
- ArtSource/Characters/Grenadier/Grenadier.blend (final baked single-material game master)
- Docs/Tests/Evidence/ART-GR-03/{qa.json, geometria.json, weights_waist.json, fbx_roundtrip.json, *.png}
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
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
for skill in ("blender-asset-qa", "blender-export-pipelines", "blender-texture-baking"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))

import bake_maps
import export_asset
import qa_check
import review_shots
from grenadier_sculpt import render_review_suite

SCULPT_BLEND = ROOT / "ArtSource/Characters/Grenadier/Grenadier_Sculpt.blend"
FINAL_BLEND = ROOT / "ArtSource/Characters/Grenadier/Grenadier.blend"
EXPORT_FBX = ROOT / "ArtSource/Exports/Grenadier.fbx"
UNITY_DIR = ROOT / "Game/Assets/_Project/Art/Characters/Grenadier"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/ART-GR-03"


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


def _boost_hero_uv_priority(body: bpy.types.Object):
    """Prioritize texel density on face/hair/beard, hands/gloves, 40mm bandolier and chest gear,
    while compacting uniform solid micro-hardware before packing (0% OOB, 0% overlap).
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
            scale_fac = 3.00  # Highest hero priority for face, eyes, military fade hair & beard
        elif any(k in dom_mat for k in ("Cabello", "Guante", "Piel", "Casquillo", "Granada acero", "Arnés", "Funda cuchillo", "Mango táctico", "Bota cuero", "Bota cordura")):
            scale_fac = 1.60  # High priority for sculpted hair, hands/gloves, 40mm bandolier, grenades, chest rig & combat boots
        elif any(k in dom_mat for k in ("Bota ojales", "Bota cordones", "Bota suela", "Polímero", "Acero", "Velcro")):
            scale_fac = 0.42  # Compact solid uniform micro-hardware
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


def ensure_outward_islands(bm: bmesh.types.BMesh):
    """Ensure every connected closed triangle island has strictly positive signed volume (outward normals)."""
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
        # Signed volume of closed triangulated island = (1/6) * sum(v0 . (v1 x v2))
        vol6 = 0.0
        for cf in comp:
            vs = cf.verts
            if len(vs) >= 3:
                v0 = vs[0].co
                for k in range(1, len(vs) - 1):
                    vol6 += v0.dot(vs[k].co.cross(vs[k + 1].co))
        if vol6 < 0.0:
            bmesh.ops.reverse_faces(bm, faces=comp)


def prepare_game_mesh(body: bpy.types.Object):
    """Separate micro-contacts, clean degenerates, ground exact Z=0, and unwrap hero-prioritized UVMap."""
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

    if "UVMap" in body.data.uv_layers:
        body.data.uv_layers.remove(body.data.uv_layers["UVMap"])
    uv = body.data.uv_layers.new(name="UVMap", do_init=False)
    body.data.uv_layers.active = uv
    uv.active_render = True

    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(66.0),
        island_margin=0.0010,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=False,
    )
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")

    _boost_hero_uv_priority(body)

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


def audit_waist_weights(body: bpy.types.Object) -> dict:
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
        if 0.92 <= v.co.z <= 1.38:
            z_bin = round(v.co.z, 2)
            rec = waist_bins.setdefault(z_bin, {"n": 0, "Hips": 0.0, "Spine": 0.0, "Chest": 0.0})
            rec["n"] += 1
            for bn, w in gs:
                if bn in rec:
                    rec[bn] += w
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
        "waist_z_profile": profile,
    }


def bake_pbr_maps(body: bpy.types.Object, unity_dir: Path, res: int = 2048, samples: int = 16) -> dict:
    """Bake 2048x2048 Cycles CPU PBR textures via blender-texture-baking skill and pack UnitySmoothness."""
    unity_dir.mkdir(parents=True, exist_ok=True)
    rename_map = {
        "basecolor": "T_Grenadier_Albedo.png",
        "normal": "T_Grenadier_Normal.png",
        "roughness": "T_Grenadier_Roughness.png",
        "ao": "T_Grenadier_AO.png",
        "metallic": "T_Grenadier_Metallic.png",
    }

    with TemporaryDirectory() as tmp:
        result = bake_maps.run(
            low=body.name,
            maps=["basecolor", "normal", "roughness", "metallic", "ao"],
            res=res,
            samples=samples,
            margin_px=3,
            device="CPU",
            uv_layer="UVMap",
            out=tmp,
            name="Grenadier",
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

    # Neutralize empty UV gutters (Roughness=0.82, AO=1.0) so mipmaps never bleed gloss or black seams!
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

    urp_name = "T_Grenadier_UnitySmoothness"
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

    # Wire single baked PBR material M_Grenadier_Body onto Grenadier_Body
    mat = bpy.data.materials.get("M_Grenadier_Body") or bpy.data.materials.new("M_Grenadier_Body")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    for key, sock in (("basecolor", "Base Color"), ("normal", "Normal"), ("roughness", "Roughness"), ("metallic", "Metallic")):
        img = loaded[key]
        img.pack()
        img.filepath = "//../../../Game/Assets/_Project/Art/Characters/Grenadier/" + Path(img.filepath).name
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

    for uv_name in [u.name for u in body.data.uv_layers if u.name != "UVMap"]:
        body.data.uv_layers.remove(body.data.uv_layers[uv_name])
    body.data.uv_layers.active = body.data.uv_layers["UVMap"]

    return {
        "res": res,
        "albedo_max": round(alb_max, 4),
        "albedo_mean": round(alb_mean, 4),
        "files": {k: str(unity_dir / v) for k, v in rename_map.items()} | {"unity_smoothness": str(urp_path)},
    }


def verify_fbx_roundtrip(fbx_path: Path) -> dict:
    """Re-import exported FBX into an empty temporary scene to confirm scale, dimensions & bones."""
    prev_scene = bpy.context.window.scene
    tmp_scene = bpy.data.scenes.new("FBX_Roundtrip_Verify")
    bpy.context.window.scene = tmp_scene
    try:
        bpy.ops.import_scene.fbx(filepath=str(fbx_path))
        arm = next((o for o in tmp_scene.objects if o.type == "ARMATURE"), None)
        mesh_ob = next((o for o in tmp_scene.objects if o.type == "MESH"), None)
        info = {
            "file_kb": round(fbx_path.stat().st_size / 1024.0, 1),
            "armature": arm.name if arm else None,
            "armature_scale": [round(s, 4) for s in arm.scale] if arm else None,
            "bone_count": len(arm.data.bones) if arm else 0,
            "has_chest_bone": bool(arm and "Chest" in arm.data.bones),
            "mesh": mesh_ob.name if mesh_ob else None,
            "mesh_dims": [round(d, 4) for d in mesh_ob.dimensions] if mesh_ob else None,
            "mesh_tris": len(mesh_ob.data.polygons) if mesh_ob else 0,
            "uv_maps": len(mesh_ob.data.uv_layers) if mesh_ob else 0,
            "materials": len(mesh_ob.data.materials) if mesh_ob else 0,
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
    body = bpy.data.objects["Grenadier_Body"]
    rig = body.parent
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()

    # 1. Prepare clean game mesh & hero-prioritized UVMap
    prepare_game_mesh(body)

    # 2. Pre-bake geometry QA
    geom_qa = qa_check.run(objects=[body.name], profile="game", uv=False)
    (evidence_dir / "geometria.json").write_text(json.dumps(geom_qa, indent=2) + "\n", encoding="utf-8")
    if not geom_qa["pass"]:
        raise RuntimeError(f"Pre-bake geometry QA failed: {geom_qa['errors']}")

    # 3. Audit waist 360-degree weights
    waist_audit = audit_waist_weights(body)
    (evidence_dir / "weights_waist.json").write_text(json.dumps(waist_audit, indent=2) + "\n", encoding="utf-8")
    if waist_audit["unweighted_verts"] > 0 or waist_audit["verts_over_4_influences"] > 0:
        raise RuntimeError(f"Skinning audit failed: {waist_audit}")

    # 4. Bake 2048x2048 PBR maps on Cycles CPU & wire M_Grenadier_Body
    bake_info = bake_pbr_maps(body, UNITY_DIR, res=2048, samples=samples)

    # 5. Mandatory post-bake QA gate (exact qa_check.py --profile game)
    final_qa = qa_check.run(objects=[body.name], profile="game")
    (evidence_dir / "qa.json").write_text(json.dumps(final_qa, indent=2) + "\n", encoding="utf-8")
    if not final_qa["pass"]:
        raise RuntimeError(f"Final game QA failed: {final_qa['errors']}")

    # 6. Export +Z FBX via unity_skeletal preset using atomic temp file (avoids Windows Errno 22 lock!)
    tmp_fbx = EXPORT_FBX.with_suffix(".tmp.fbx")
    if tmp_fbx.exists():
        tmp_fbx.unlink()
    exp = export_asset.run(
        preset="unity_skeletal",
        objects=[rig.name, body.name],
        no_anim=True,
        out=str(tmp_fbx),
        set=["path_mode=STRIP"],
    )
    if not exp["ok"]:
        raise RuntimeError(f"FBX export failed: {exp}")
    os.replace(str(tmp_fbx), str(EXPORT_FBX))
    tmp_u_fbx = (UNITY_DIR / "Grenadier.fbx").with_suffix(".fbx.tmp")
    shutil.copyfile(EXPORT_FBX, tmp_u_fbx)
    os.replace(tmp_u_fbx, UNITY_DIR / "Grenadier.fbx")

    # 7. Re-import FBX roundtrip verification
    rt_info = verify_fbx_roundtrip(EXPORT_FBX)
    (evidence_dir / "fbx_roundtrip.json").write_text(json.dumps(rt_info, indent=2) + "\n", encoding="utf-8")

    # 8. Save final baked Grenadier.blend safely (os.replace avoids WinError 1224 user-mapped section lock)
    rig.data.pose_position = "POSE"
    bpy.context.scene.name = "Granadero"
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    tmp_blend = FINAL_BLEND.with_suffix(".tmp.blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp_blend), compress=True, relative_remap=False)
    os.replace(str(tmp_blend), str(FINAL_BLEND))

    # 9. Render final baked visual review suite + wireframe sheet
    render_review_suite(body, rig, evidence_dir, samples=render_samples)
    review_shots.run(
        objects=[body.name],
        out=str(evidence_dir / "wireframe.png"),
        views=["front", "right", "back", "three_quarter"],
        mode="wire",
        res=560,
    )
    for extra in ("wireframe_front.png", "wireframe_right.png", "wireframe_back.png", "wireframe_three_quarter.png"):
        ep = evidence_dir / extra
        if ep.exists():
            ep.unlink()

    print(
        "@@JSON@@"
        + json.dumps(
            {
                "pass": final_qa["pass"],
                "errors": final_qa["errors"],
                "warnings": final_qa["warnings"],
                "bake": bake_info,
                "export": exp,
                "roundtrip": rt_info,
                "blend": str(FINAL_BLEND),
            }
        ),
        flush=True,
    )


def render_from_saved(render_samples: int = 24, evidence_dir: Path = EVIDENCE_DIR):
    """Render final review sheets and wireframe from the already-baked Grenadier.blend."""
    evidence_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(FINAL_BLEND))
    body = bpy.data.objects["Grenadier_Body"]
    rig = body.parent
    render_review_suite(body, rig, evidence_dir, samples=render_samples)
    review_shots.run(
        objects=[body.name],
        out=str(evidence_dir / "wireframe.png"),
        views=["front", "right", "back", "three_quarter"],
        mode="wire",
        res=560,
    )
    for extra in ("wireframe_front.png", "wireframe_right.png", "wireframe_back.png", "wireframe_three_quarter.png"):
        ep = evidence_dir / extra
        if ep.exists():
            ep.unlink()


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
