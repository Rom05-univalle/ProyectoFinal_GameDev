"""Build the editable industrial portal trim and export it for Unity.

Run through blender-core/scripts/run_in_blender.py in background Blender.
"""
from pathlib import Path
import json
import sys

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[2]


def main():
    if not bpy.app.background:
        raise RuntimeError("Run in isolated background Blender")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.preferences.filepaths.save_version = 0
    outline = [(-2.55, 0), (-2.55, 4.05), (2.55, 4.05), (2.55, 0),
               (2.22, 0), (2.22, 3.67), (-2.22, 3.67), (-2.22, 0)]
    count = len(outline)
    vertices = [(x, y, z) for y in (-0.18, 0.18) for x, z in outline]
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((j, i, i + count, j + count))
    mesh = bpy.data.meshes.new("PortalTrim")
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=[face for face in bm.faces if len(face.verts) > 4])
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("SM_IndustrialPortal", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    bevel = obj.modifiers.new("Edge chamfer", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 2
    material = bpy.data.materials.new("M_PortalSteel")
    material.diffuse_color = (0.14, 0.19, 0.22, 1)
    mesh.materials.append(material)
    source = ROOT / "ArtSource/Environment/IndustrialPortal.blend"
    source.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(source))
    for skill in ("blender-asset-qa", "blender-export-pipelines"):
        sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))
    import export_asset
    import qa_check
    import review_shots
    qa = qa_check.run(objects=[obj.name], max_tris=1000)
    if not qa["pass"]:
        raise RuntimeError(json.dumps(qa))
    review_shots.run(objects=[obj.name], out=str(ROOT / "tmp/mvp/portal-review.png"),
                     views=["front", "three_quarter"], res=512)
    destination = ROOT / "Game/Assets/_Project/Art/Environment/IndustrialPortal.fbx"
    destination.parent.mkdir(parents=True, exist_ok=True)
    result = export_asset.run(preset="unity", objects=[obj.name], out=str(destination))
    print("@@JSON@@" + json.dumps({"qa": qa["pass"], "export": result["ok"]}))


if __name__ == "__main__":
    main()
