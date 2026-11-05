"""Derive faceted test meshes from our editable manikins, preserving their export rigs.

Run in background through blender-core. Original Rigify sources remain untouched.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]


def reshape(position):
    position = position.copy()
    z = position.z
    # Shorten the long neck while keeping the feet fixed and original overall height.
    position.z = (z - max(0.0, min(z - 1.4, 0.2)) * 0.35) * (1.8 / 1.73)
    if abs(position.x) < 0.3 and 0.95 < z < 1.4:
        position.x *= 1.12
    return position


def main():
    if not bpy.app.background:
        raise RuntimeError("Use an isolated background process")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for directory in ["blender-export-pipelines", "blender-asset-qa", "blender-character-rigging"]:
        sys.path.insert(0, str(ROOT / ".agents/skills" / directory / "scripts"))
    import export_asset
    import qa_check
    import review_shots
    import rig_check
    reports = []
    evidence = ROOT / "Docs/Tests/Evidence/ART-LOWPOLY-01"
    evidence.mkdir(parents=True, exist_ok=True)
    for who in ["Player", "Enemy"]:
        source = ROOT / f"ArtSource/Characters/MVP_{who}_Mannequin.blend"
        with bpy.data.libraries.load(str(source), link=False) as (available, loaded):
            loaded.objects = [f"SK_MVP_{who}", f"SM_MVP_{who}_Body"]
        rig, mesh = loaded.objects
        for obj in [rig, mesh]:
            bpy.context.scene.collection.objects.link(obj)
            obj.hide_set(False)
            obj.hide_viewport = obj.hide_render = False
        rig.animation_data_clear()
        for bone in rig.pose.bones:
            for constraint in list(bone.constraints):
                bone.constraints.remove(constraint)
            bone.matrix_basis.identity()
        rig.data.pose_position = "REST"
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for bone in rig.data.edit_bones:
            bone.head = reshape(bone.head)
            bone.tail = reshape(bone.tail)
        bpy.ops.object.mode_set(mode="OBJECT")
        for vertex in mesh.data.vertices:
            vertex.co = reshape(vertex.co)
        bpy.context.view_layer.objects.active = mesh
        decimate = mesh.modifiers.new("FacetedTestMesh", "DECIMATE")
        decimate.ratio = 0.32
        decimate.use_collapse_triangulate = True
        # Apply in rest pose; the rig modifier remains available for deformation.
        bpy.ops.object.modifier_move_up(modifier=decimate.name)
        bpy.ops.object.modifier_apply(modifier=decimate.name)
        for polygon in mesh.data.polygons:
            polygon.use_smooth = False
        for vertex in mesh.data.vertices:
            weights = sorted([(g.group, g.weight) for g in vertex.groups if g.weight > 0.00001],
                             key=lambda item: item[1], reverse=True)[:4]
            total = sum(weight for _, weight in weights)
            for group in mesh.vertex_groups:
                group.remove([vertex.index])
            if not total:
                raise RuntimeError(f"Unweighted vertex {vertex.index} in {mesh.name}")
            for index, weight in weights:
                mesh.vertex_groups[index].add([vertex.index], weight / total, "REPLACE")
        rig.data.pose_position = "POSE"
        bpy.context.view_layer.update()
        record = {
            "name": who,
            "dimensions": list(mesh.dimensions),
            "geometry": qa_check.run(objects=[mesh.name], max_tris=15000),
            "rig": rig_check.run(armature=rig.name, meshes=[mesh.name], profile="unity"),
        }
        record["review"] = review_shots.run(objects=[mesh.name], out=str(evidence / f"{who}.png"),
                                            views=["front", "right", "back", "three_quarter"], res=512)
        output = ROOT / f"ArtSource/Characters/MVP_{who}_LowPoly.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(output))
        record["export"] = export_asset.run(
            preset="unity_skeletal", objects=[rig.name, mesh.name], no_anim=True,
            out=str(ROOT / f"ArtSource/Exports/MVP_{who}_LowPoly.fbx"))
        reports.append(record)
        for obj in [mesh, rig]:
            bpy.data.objects.remove(obj, do_unlink=True)
    (evidence / "qa.json").write_text(json.dumps(reports, indent=2), encoding="utf-8")
    print("@@JSON@@" + json.dumps([{"name": r["name"], "geometry_pass": r["geometry"]["pass"],
        "rig_pass": r["rig"].get("pass"), "export": r["export"]["ok"]} for r in reports]))


if __name__ == "__main__":
    main()
