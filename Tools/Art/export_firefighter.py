"""Bake the reviewed firefighter and export a staged Unity Humanoid asset."""
import argparse
import json
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from build_firefighter import assign, bake_maps, export_asset, qa_check, separate_surface_contacts, unwrap
from firefighter_sculpt import render_portraits


def game_mesh(body):
    bm = bmesh.new()
    bm.from_mesh(body.data)
    # The workwear overlays and boot details are closer than the game QA clearance.
    separate_surface_contacts(bm, clearance=.0011, passes=18)
    floor = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= floor
    bm.to_mesh(body.data)
    bm.free()
    uv = body.data.uv_layers.new(name="GameUV", do_init=False)
    body.data.uv_layers.active = uv
    uv.active_render = True
    unwrap(body)


def bake(body, out):
    result = bake_maps.run(low=body.name, maps=["basecolor", "normal", "roughness", "metallic", "ao"],
                           res=2048, samples=8, margin_px=6, device="CPU", uv_layer="GameUV",
                           out=str(out), name="Firefighter")
    maps = {}
    for key, filename in result["maps"].items():
        image = bpy.data.images.load(bpy.path.abspath(filename), check_existing=False)
        if key != "basecolor":
            image.colorspace_settings.name = "Non-Color"
        maps[key] = image
    pixels = np.empty(2048 * 2048 * 4, dtype=np.float32)
    maps["roughness"].pixels.foreach_get(pixels)
    alpha = 1 - pixels[::4].copy()
    maps["metallic"].pixels.foreach_get(pixels)
    pixels[3::4] = alpha
    packed = bpy.data.images.new("T_Firefighter_UnitySmoothness", width=2048, height=2048, alpha=True)
    packed.colorspace_settings.name = "Non-Color"
    packed.pixels.foreach_set(pixels)
    packed.filepath_raw = str(out / (packed.name + ".png"))
    packed.file_format = "PNG"
    packed.save()
    mat = bpy.data.materials.new("M_Firefighter_Body")
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    for key, socket in (("basecolor", "Base Color"), ("normal", "Normal"),
                        ("roughness", "Roughness"), ("metallic", "Metallic")):
        img = maps[key]
        img.pack()
        img.filepath = "//../../../Game/Assets/_Project/Art/Characters/Firefighter/" + Path(img.filepath).name
        node = nodes.new("ShaderNodeTexImage")
        node.image = img
        signal = node.outputs["Color"]
        if key == "normal":
            normal = nodes.new("ShaderNodeNormalMap")
            links.new(signal, normal.inputs["Color"])
            signal = normal.outputs["Normal"]
        links.new(signal, shader.inputs[socket])
    assign(body, mat)
    for name in [uv.name for uv in body.data.uv_layers if uv.name != "GameUV"]:
        body.data.uv_layers.remove(body.data.uv_layers[name])


def main(out, evidence):
    out.mkdir(parents=True, exist_ok=True)
    evidence.mkdir(parents=True, exist_ok=True)
    source = ROOT / "ArtSource/Characters/Firefighter/Firefighter_Sculpt.blend"
    bpy.ops.wm.open_mainfile(filepath=str(source))
    body = bpy.data.objects["Firefighter_Body"]
    rig, axe = body.parent, bpy.data.objects["SM_RescueAxe"]
    render_portraits(body, evidence, axe)
    axe.hide_render = True
    axe.location = (0, 0, 0)
    axe.rotation_euler = (0, 0, 0)
    rig.data.pose_position = "REST"
    game_mesh(body)
    geometry = qa_check.run(objects=[body.name], profile="game", uv=False)
    (evidence / "geometria.json").write_text(json.dumps(geometry, indent=2), encoding="utf-8")
    if not geometry["pass"]:
        raise ValueError(geometry["errors"])
    bake(body, out)
    result = qa_check.run(objects=[body.name], profile="game")
    (evidence / "qa.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    if not result["pass"]:
        raise ValueError(result["errors"])
    exported = export_asset.run(preset="unity_skeletal", objects=[rig.name, body.name], no_anim=True,
                                out=str(out / "Firefighter.fbx"), path_mode="STRIP")
    if not exported["ok"]:
        raise ValueError(exported)
    rig.data.pose_position = "POSE"
    bpy.context.scene.name = "Bombero"
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Firefighter.blend"), compress=True, relative_remap=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    main(args.out.resolve(), args.evidence.resolve())
