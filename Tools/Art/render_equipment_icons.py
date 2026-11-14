"""Render the four HUD icons from the original FieldEquipment collections.

Run Blender in background with ArtSource/Props/FieldEquipment.blend open:
blender -b ArtSource/Props/FieldEquipment.blend -P Tools/Art/render_equipment_icons.py -- Game/Assets/_Project/UI/Art/Equipment
"""

import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector


ICONS = {
    "pistol": "SM_Prop_Pistol",
    "rifle": "SM_Prop_Rifle",
    "machete": "SM_Prop_Machete",
    "bat": "SM_Prop_Bat",
}


def aim(obj, target):
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


def light(scene, name, offset, center, scale, power):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power * scale * scale
    data.shape = "DISK"
    data.size = scale * 1.3
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = center + Vector(offset) * scale
    aim(obj, center)
    return obj


def render_icons(output):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 384
    scene.render.resolution_y = 160
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.15
    scene.world = bpy.data.worlds.new("Icon studio")
    background = next(node for node in scene.world.node_tree.nodes if node.type == "BACKGROUND")
    background.inputs[0].default_value = (0.62, 0.65, 0.7, 1)
    background.inputs[1].default_value = 0.65

    camera_data = bpy.data.cameras.new("HUD camera")
    camera_data.type = "ORTHO"
    camera_data.clip_start = 0.001
    camera = bpy.data.objects.new("HUD camera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    props = {name: list(bpy.data.collections[collection].all_objects) for name, collection in ICONS.items()}
    for collection_name in ICONS.values():
        collection = bpy.data.collections[collection_name]
        if collection.name not in scene.collection.children:
            scene.collection.children.link(collection)
        collection.hide_render = False
    bpy.context.view_layer.update()
    equipment = [obj for obj in scene.objects if obj.type in ("MESH", "CURVE")]

    for name, objects in props.items():
        for obj in equipment:
            obj.hide_render = obj not in objects

        # The weapon collections share +Y as their forward axis.
        points = [obj.matrix_world @ vertex.co for obj in objects if obj.type == "MESH" for vertex in obj.data.vertices]
        rotation = Vector((1, -0.10, 0.22)).to_track_quat("Z", "Y")
        roll = 0.12 if name in ("machete", "bat") else 0
        rotation = rotation @ Quaternion((0, 0, 1), roll)
        projected = [rotation.inverted() @ point for point in points]
        low = Vector(tuple(min(point[axis] for point in projected) for axis in range(3)))
        high = Vector(tuple(max(point[axis] for point in projected) for axis in range(3)))
        center = rotation @ ((low + high) / 2)
        bounds = high - low
        scale = max(bounds.x, bounds.y)
        aspect = scene.render.resolution_x / scene.render.resolution_y
        camera_data.ortho_scale = max(bounds.x, bounds.y * aspect) / 0.84
        camera.location = center + rotation @ Vector((0, 0, 2 * scale))
        camera.rotation_euler = rotation.to_euler()
        lights = (
            light(scene, "Key", (1.6, 0.4, 1.8), center, scale, 330),
            light(scene, "Fill", (1.0, -1.0, -0.5), center, scale, 160),
            light(scene, "Rim", (-0.8, 0.6, 1.6), center, scale, 420),
        )
        scene.render.filepath = str(output / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        for obj in lights:
            bpy.data.objects.remove(obj, do_unlink=True)


if __name__ == "__main__":
    output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    render_icons(output)
