"""Bake and stage Ugeer's reviewed sculpt for Unity without editing project assets."""

import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
import numpy as np

SKILLS = Path(__file__).resolve().parents[2] / ".agents" / "skills"
for skill in ("blender-asset-qa", "blender-export-pipelines", "blender-retopology-uv", "blender-texture-baking"):
    sys.path.insert(0, str(SKILLS / skill / "scripts"))

import bake_maps
import export_asset
import qa_check
import uv_pack


CHARACTER = "Ugeer_Medic"
RESOLUTION = 2048
UV_LAYER = "GameUV"
MAP_NAMES = {
    "basecolor": "Albedo",
    "normal": "Normal",
    "roughness": "Roughness",
    "ao": "AO",
    "metallic": "Metallic",
    "smoothness": "UnitySmoothness",
}


def write_json(path, report):
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def load_sculpt(source):
    bpy.ops.wm.open_mainfile(filepath=str(source))
    body = bpy.data.objects["Ugeer_Body"]
    visor = bpy.data.objects["Ugeer_Visor"]
    rig = bpy.data.objects["Ugeer_Rig"]
    for mesh in (body, visor):
        modifier = next((mod for mod in mesh.modifiers if mod.type == "ARMATURE"), None)
        if mesh.parent != rig or modifier is None or modifier.object != rig:
            raise ValueError(f"{mesh.name} must be bound to {rig.name}")
    extra_children = [child.name for child in rig.children_recursive if child not in (body, visor)]
    if extra_children:
        raise ValueError(f"Unexpected export children under {rig.name}: {extra_children}")
    if "Chest" not in rig.data.bones or any(abs(scale - 1) > 1e-4 for scale in rig.scale):
        raise ValueError(f"{rig.name} must have Chest and unit scale")
    return rig, body, visor


def unwrap_game_uv(mesh):
    layers = mesh.data.uv_layers
    layer = layers.get(UV_LAYER) or layers.new(name=UV_LAYER, do_init=False)
    layers.active = layer
    layer.active_render = True
    # A lower limit splits the curved plate-carrier straps before they fold over in UV space.
    uv_pack.run(objects=[mesh.name], method="smart", angle=60, res=RESOLUTION, margin_px=6)


def check_mesh(mesh, evidence, filename, require_ground=False):
    report = qa_check.run(objects=[mesh.name], profile="game")
    metrics = report["objects"][mesh.name]
    for metric in ("boundary_edges", "nonmanifold_edges", "wire_edges", "unweighted_verts",
                   "verts_over_4_influences", "uv_oob_pct", "uv_overlap_pct"):
        if metrics.get(metric) != 0:
            report["errors"].append(f"{mesh.name}: {metric}={metrics.get(metric)}; expected 0")
    if require_ground and report["ground_z"] != 0:
        report["errors"].append(f"{mesh.name}: ground_z={report['ground_z']}; expected 0")
    metrics["height_m"] = round(mesh.dimensions.z, 4)
    report["pass"] = not report["errors"]
    write_json(evidence / filename, report)
    if not report["pass"]:
        raise ValueError(f"{mesh.name}: QA failed. See {evidence / filename}")


def map_name(key):
    return f"T_Ugeer_{MAP_NAMES[key]}"


def rename_datablock(datablocks, datablock, name):
    existing = datablocks.get(name)
    if existing is not None and existing != datablock:
        existing.name = f"{name}_Source"
    datablock.name = name


def read_pixels(image):
    pixels = np.empty(RESOLUTION * RESOLUTION * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(-1, 4)


def pack_smoothness(images, work):
    pixels = read_pixels(images["metallic"])
    pixels[:, 3] = 1 - read_pixels(images["roughness"])[:, 0]
    smoothness = bpy.data.images.new(map_name("smoothness"), RESOLUTION, RESOLUTION,
                                     alpha=True, is_data=True)
    rename_datablock(bpy.data.images, smoothness, map_name("smoothness"))
    smoothness.pixels.foreach_set(pixels.ravel())
    smoothness.filepath_raw = str(work / f"{smoothness.name}.png")
    smoothness.file_format = "PNG"
    smoothness.save()
    return smoothness


def bake_atlas(body, work):
    baked_maps = tuple(key for key in MAP_NAMES if key != "smoothness")
    result = bake_maps.run(low=body.name, maps=baked_maps, res=RESOLUTION, samples=8,
                           margin_px=6, device="CPU", uv_layer=UV_LAYER, out=str(work), name="Ugeer")
    images = {}
    for key in baked_maps:
        baked = Path(bpy.path.abspath(result["maps"][key]))
        image = bpy.data.images[baked.stem]
        rename_datablock(bpy.data.images, image, map_name(key))
        destination = work / f"{image.name}.png"
        baked.replace(destination)
        image.filepath_raw = str(destination)
        images[key] = image
    albedo = read_pixels(images["basecolor"])[:, :3]
    if float(albedo.max()) < .01:
        raise ValueError("Cycles produced an empty Ugeer albedo atlas")
    images["smoothness"] = pack_smoothness(images, work)
    for image in images.values():
        image.pack()
        image.filepath = f"//../../../Game/Assets/_Project/Art/Characters/Ugeer/{image.name}.png"
    return images


def apply_atlas(body, visor, images):
    material = bpy.data.materials.new("M_Ugeer_Body_Baked")
    rename_datablock(bpy.data.materials, material, "M_Ugeer_Body")
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    sockets = {"basecolor": "Base Color", "roughness": "Roughness", "metallic": "Metallic"}
    uv = nodes.new("ShaderNodeUVMap")
    uv.uv_map = UV_LAYER
    for key, image in images.items():
        texture = nodes.new("ShaderNodeTexImage")
        texture.image = image
        texture.label = MAP_NAMES[key]
        links.new(uv.outputs["UV"], texture.inputs["Vector"])
        if key in sockets:
            links.new(texture.outputs["Color"], shader.inputs[sockets[key]])
        elif key == "normal":
            normal = nodes.new("ShaderNodeNormalMap")
            normal.uv_map = UV_LAYER
            links.new(texture.outputs["Color"], normal.inputs["Color"])
            links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    body.data.materials.clear()
    body.data.materials.append(material)
    for face in body.data.polygons:
        face.material_index = 0
    for layer in list(body.data.uv_layers):
        if layer.name != UV_LAYER:
            body.data.uv_layers.remove(layer)
    if len(visor.data.materials) != 1 or not visor.data.materials[0]:
        raise ValueError("Ugeer_Visor must have one authored lens material")
    rename_datablock(bpy.data.materials, visor.data.materials[0], "M_Ugeer_Visor")
    for layer in list(visor.data.uv_layers):
        if layer.name != UV_LAYER:
            visor.data.uv_layers.remove(layer)


def export_model(rig, body, visor, work):
    result = export_asset.run(preset="unity_skeletal",
                              objects=[rig.name, body.name, visor.name], no_anim=True,
                              out=str(work / f"{CHARACTER}.fbx"), set=["path_mode=STRIP"])
    if not result["ok"] or (work / f"{CHARACTER}.fbx").stat().st_size == 0:
        raise ValueError(f"Could not export {CHARACTER}.fbx: {result}")


def main(source, out, evidence, qa_only):
    if source == out / f"{CHARACTER}.blend":
        raise ValueError("Stage the output in a different directory from the sculpt source")
    rig, body, visor = load_sculpt(source)
    previous_pose = rig.data.pose_position
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    evidence.mkdir(parents=True, exist_ok=True)
    for mesh in (body, visor):
        unwrap_game_uv(mesh)
    check_mesh(body, evidence, "qa.json", require_ground=True)
    check_mesh(visor, evidence, "qa-visor.json")
    if qa_only:
        return

    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="ugeer-export-", dir=out.parent) as temporary:
        work = Path(temporary)
        images = bake_atlas(body, work)
        apply_atlas(body, visor, images)
        export_model(rig, body, visor, work)
        rig.data.pose_position = previous_pose
        bpy.context.preferences.filepaths.save_version = 0
        saved = bpy.ops.wm.save_as_mainfile(filepath=str(work / f"{CHARACTER}.blend"),
                                           compress=True, relative_remap=False)
        if saved != {"FINISHED"}:
            raise ValueError(f"Could not save {CHARACTER}.blend")
        out.mkdir(parents=True, exist_ok=True)
        for artifact in work.iterdir():
            artifact.replace(out / artifact.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--qa-only", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    main(args.source.resolve(), args.out.resolve(), args.evidence.resolve(), args.qa_only)
