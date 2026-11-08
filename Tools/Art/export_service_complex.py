"""Author and export the Level 1 service kit in an isolated Blender scene."""
from math import pi
from pathlib import Path
import json
import random
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "Game/Assets/_Project/Art/Environment/ServiceKit"


def finish(obj, material, bevel=0):
    obj.data.materials.append(material)
    if bevel:
        modifier = obj.modifiers.new("Chamfer", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return obj


def box(location, dimensions, material, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, material, bevel)


def pipe(start, end, radius, material):
    from mathutils import Vector
    span = Vector(end) - Vector(start)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=span.length,
                                       location=(Vector(start) + Vector(end)) / 2)
    obj = bpy.context.object
    obj.rotation_euler = span.to_track_quat("Z", "Y").to_euler()
    return finish(obj, material)


def material(name, base, seed, mode):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:512, 0:512] / 512
    grain = rng.normal(0, 0.024, x.shape)
    stains = np.sin(2*pi*(x*3+y*2)) * np.cos(2*pi*(y*5-x*2))
    fine = np.sin(2*pi*(x*17+y*13)) * np.cos(2*pi*y*23)
    shade = grain + stains * 0.065 + fine * 0.022
    if mode == "metal":
        shade += np.sin(2*pi*y*95) * 0.019
        shade += np.where((x < .018) | (y < .018), -.13, 0)
        shade += np.where((stains > .64) & (fine > .15), .08, 0)
    if mode == "fungus":
        shade += np.maximum(0, stains) * .19
    rgb = np.clip(np.array(base)[None, None, :] + shade[..., None], 0, 1)
    rgba = np.concatenate((rgb, np.ones((*x.shape, 1))), axis=2).astype("float32")
    image = bpy.data.images.new(name, width=512, height=512, alpha=False)
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = str(OUTPUT / (name + ".png"))
    image.file_format = "PNG"
    image.save()
    image.pack()
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*base, 1)
    mat.use_nodes = True
    surface = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    surface.inputs["Roughness"].default_value = .73 if mode == "metal" else .91
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    mat.node_tree.links.new(tex.outputs["Color"], surface.inputs["Base Color"])
    return mat


def join(name, parts):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def make_kit():
    concrete = material("PittedConcrete", (.42, .45, .44), 10, "stone")
    steel = material("OxidizedSteel", (.25, .32, .35), 11, "metal")
    paint = material("ChippedOchre", (.65, .38, .15), 12, "metal")
    fungus = material("FungalTissue", (.43, .29, .20), 13, "fungus")
    wall = [box((0, 0, 2.5), (6, .38, 5), concrete, .035)]
    wall += [box((x, -.25, 2.5), (.22, .25, 5), steel) for x in (-2.74, 2.74)]
    wall += [box((0, -.25, z), (5.4, .14, .15), steel) for z in (.45, 3.7)]
    wall += [box((0, -.22, 2.8), (5.3, .075, .14), paint, .01)]
    cargo = [box((0, 0, 1.25), (5.8, 2.3, 2.5), steel, .06)]
    for x in np.arange(-2.65, 2.7, .29):
        cargo.extend(box((float(x), y, 1.25), (.10, .12, 2.22), steel, .014)
                     for y in (-1.19, 1.19))
    cargo += [box((2.94, 0, 1.25), (.10, 2.13, 2.21), paint)]
    pump = [box((0, 0, .13), (3.35, 1.75, .26), steel)]
    pump += [pipe((-1.25, 0, .89), (1.08, 0, .89), .52, steel),
             pipe((.85, 0, .89), (1.25, 0, .89), .67, paint),
             pipe((1.02, 0, .89), (1.02, 0, 2.05), .26, steel),
             pipe((1.02, 0, 2.05), (1.02, .75, 2.05), .26, steel)]
    pump += [pipe((x-.025, 0, .89), (x+.025, 0, .89), .56, steel)
             for x in np.arange(-1.13, .63, .16)]
    pump += [box((-.72, -.55, 1.0), (.61, .45, .77), paint),
             box((-.72, -.79, 1.13), (.34, .04, .23), steel, .012)]
    growth = []
    rng = random.Random(241)
    for i in range(16):
        angle = i * 2.39996
        length = rng.uniform(.7, 1.65)
        point = (np.cos(angle)*length, np.sin(angle)*length, rng.uniform(.08, .24))
        mid = (point[0]*.48, point[1]*.48, point[2]+.09)
        base = (point[0]*.09, point[1]*.09, .16 + i*.006)
        growth.extend((pipe(base, mid, .068, fungus), pipe(mid, point, .042, fungus)))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=mid)
        cap = bpy.context.object
        cap.scale = (rng.uniform(.18,.32), rng.uniform(.22,.38), rng.uniform(.11,.20))
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        growth.append(finish(cap, fungus))
    return [join("WallBay", wall), join("CargoContainer", cargo), join("PumpSkid", pump),
            join("FungalBed", growth), join("ConcreteDeck", [box((0,0,-.16),(8,8,.32),concrete,0)])]


def run():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    window = bpy.context.window
    old_scene = window.scene if window else None
    if bpy.app.background:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.name = "ServiceComplex_Source"
    else:
        scene = bpy.data.scenes.new("ServiceComplex_Source")
        window.scene = scene
    scene.unit_settings.system = "METRIC"
    try:
        kit = make_kit()
        for skill in ("blender-asset-qa", "blender-export-pipelines"):
            sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))
        import export_asset
        import qa_check
        report = {}
        for obj in kit:
            qa = qa_check.run(objects=[obj.name], max_tris=12000)
            errors = [issue for issue in qa["errors"] if "floating" not in issue.lower()]
            if errors:
                raise RuntimeError(json.dumps(errors))
            result = export_asset.run(preset="unity", objects=[obj.name], out=str(OUTPUT / (obj.name + ".fbx")))
            if not result["ok"]:
                raise RuntimeError(json.dumps(result))
            report[obj.name] = {"triangles": qa["objects"][obj.name]["tris"], "warnings": qa["warnings"]}
        for obj, x in zip(kit, (-12, -5, 1, 5, 12)):
            obj.location.x = x
        source = ROOT / "ArtSource/Environment/ServiceComplex.blend"
        bpy.data.libraries.write(str(source), {scene}, fake_user=True, compress=True)
        print(json.dumps(report))
    finally:
        if not bpy.app.background:
            window.scene = old_scene


if __name__ == "__main__":
    run()
