"""Generate the Bombero sculpt and pre-bake review sheets in Blender 5.2."""
import argparse
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / ".agents/skills/blender-asset-qa/scripts"))
import review_shots
from build_firefighter import (assign, axe_asset, collect_weights, material, separate_surface_contacts,
                               torso_surface)
from build_grenadier import create_closed_mesh_object, make_beveled_box, make_lofted_tube, smoothstep
from firefighter_sculpt import (crew_collar, make_arm, make_hand, make_head, make_shirt, reference_material,
                                refit_hand_bones, render_portraits, sculpt_trousers, thigh_pocket)
from work_boot import build_work_boot

SOURCE = ROOT / "ArtSource/Characters/Firefighter"
EVIDENCE = ROOT / "Docs/Tests/Evidence/ART-FF-02"


def suspender(torso, collection, fabric, metal):
    points = []
    for side, order in ((-1, range(16)), (1, range(15, -1, -1))):
        for n in order:
            t = n / 15
            x = 0.057 + 0.075 * t
            z = 1.029 + 0.479 * t
            y = torso_surface(torso, x, max(z, 1.065), side) + side * 0.006
            points.append(Vector((x, y, z)))
        if side == -1:
            for y in (-.050, -.025, 0, .025, .050):
                hit, top, _, _ = torso.ray_cast(Vector((.132, y, 1.70)), Vector((0, 0, -1)))
                if hit:
                    points.append(top + Vector((0, 0, .004)))
    bm = bmesh.new()
    rings = []
    for i, point in enumerate(points):
        tangent = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        across = (Vector((1, 0, 0)) - tangent * tangent.x).normalized() * .022
        depth = tangent.cross(across).normalized() * .0034
        rings.append([bm.verts.new(point + sx * across + sy * depth)
                      for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for lower, upper in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((lower[i], lower[j], upper[j], upper[i]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    create_closed_mesh_object("Tirante | cinta oliva", bm, fabric, collection)
    x, z = 0.095, 1.19
    y = torso_surface(torso, x, z, -1)
    make_beveled_box("Tirante | ajustador", (x, y - .011, z), (.052, .014, .032),
                     metal, collection, rot_deg=(0, 9, 0), bevel_width=.004)


def belt_details(collection, leather, metal):
    for i, a in enumerate((-.95, -.47, .47, .95, 2.42, -2.42)):
        x, y = .181 * math.sin(a), .009 - .119 * math.cos(a)
        make_beveled_box(f"Cinturón | trabilla {i+1}", (x, y, 1.044), (.023, .012, .050),
                         leather, collection, rot_deg=(0, 0, math.degrees(a)), bevel_width=.003)
    # Bent oval ring lies against the outside of the belt.
    path = [Vector((.180 + .012 * math.cos(i * math.tau / 20), .024 * math.sin(i * math.tau / 20),
                    .990 + .044 * math.cos(i * math.tau / 20))) for i in range(21)]
    make_lofted_tube("Cinturón | mosquetón", path[:-1], [(.004, .004)] * 20, metal, collection, segments=8)
    make_lofted_tube("Cinturón | cierre mosquetón", path[-4:] + [path[1]],
                     [(.005, .005)] * 5, metal, collection, segments=8)


def combine(parts, collection, mesh_name):
    result = bmesh.new()
    slots = []
    tags = result.verts.layers.int.new("Part")
    photo_layers = {name: result.loops.layers.uv.new(name)
                    for name in ("FF_Frente", "FF_Espalda", "FF_Perfil", "FF_Mezcla")}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_number, obj in enumerate(parts):
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        indices = []
        for slot in obj.data.materials:
            if slot not in slots:
                slots.append(slot)
            indices.append(slots.index(slot))
        vertices = []
        source_uv = [(mesh.uv_layers.get(name), dest) for name, dest in photo_layers.items()
                     if mesh.uv_layers.get(name)]
        for vertex in mesh.vertices:
            v = result.verts.new(obj.matrix_world @ vertex.co)
            v[tags] = part_number
            vertices.append(v)
        for polygon in mesh.polygons:
            try:
                face = result.faces.new([vertices[i] for i in polygon.vertices])
            except ValueError:
                continue
            face.material_index = indices[polygon.material_index] if indices else 0
            face.smooth = polygon.use_smooth
            for uv_map, dest in source_uv:
                for loop, index in zip(face.loops, polygon.loop_indices):
                    loop[dest].uv = uv_map.data[index].uv
        evaluated.to_mesh_clear()
    bmesh.ops.triangulate(result, faces=list(result.faces))
    if mesh_name == "Firefighter_Body":
        separate_surface_contacts(result)
    bmesh.ops.dissolve_degenerate(result, dist=.00002, edges=list(result.edges))
    bmesh.ops.triangulate(result, faces=list(result.faces))
    bmesh.ops.recalc_face_normals(result, faces=list(result.faces))
    result.verts.ensure_lookup_table()
    categories = [v[tags] for v in result.verts]
    mesh = bpy.data.meshes.new(mesh_name)
    result.to_mesh(mesh)
    result.free()
    obj = bpy.data.objects.new(mesh_name, mesh)
    collection.objects.link(obj)
    for mat in slots:
        mesh.materials.append(mat)
    return obj, categories


def skin(body, rig, names, tree, samples, categories, parts):
    for name in dict.fromkeys([*names, *(b.name for b in rig.data.bones if b.use_deform)]):
        body.vertex_groups.new(name=name)
    joints = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}
    for vertex, category in zip(body.data.vertices, categories):
        part = parts[category].name
        coord = vertex.co
        side = "Left" if part.endswith(".L") else "Right"
        if part.startswith("Bota"):
            # Keep the lug contact plane rigid at the heel and flex through the ball of the foot.
            toe = 1 - smoothstep(-.124, -.067, coord.y)
            shin = smoothstep(.12, .218, coord.z) * .86
            weights = {side + "Toes": toe, side + "LowerLeg": shin,
                       side + "Foot": max(0, 1 - toe - shin)}
        elif part.startswith("Pantalón"):
            side = "Left" if coord.x > 0 else "Right"
            hip = smoothstep(.86, 1.035, coord.z)
            shin = 1 - smoothstep(.525, .681, coord.z)
            weights = {"Hips": hip, side + "UpperLeg": 1 - hip - shin, side + "LowerLeg": shin}
        elif part.startswith(("Brazo.", "Camiseta | manga", "Palma.")):
            shoulder, elbow, wrist = [joints[side + key] for key in ("UpperArm", "LowerArm", "Hand")]
            upper = (elbow - shoulder).normalized()
            lower = (wrist - elbow).normalized()
            clavicle = 1 - smoothstep(-.052, .065, (coord - shoulder).dot(upper))
            forearm = smoothstep(-.054, .058, (coord - elbow).dot(upper))
            hand = smoothstep(-.032, .025, (coord - wrist).dot(lower))
            weights = {side + "Shoulder": clavicle, side + "UpperArm": max(0, 1 - forearm - clavicle),
                       side + "LowerArm": max(0, forearm - hand), side + "Hand": hand}
        elif part.startswith("Dedo | "):
            finger = part.split(" | ")[1].split(".")[0]
            joints_named = [side + finger + j for j in ("Proximal", "Intermediate", "Distal")]
            weights = {name: 1 / (.003 + (coord - joints[name]).length) ** 4 for name in joints_named}
        elif part.startswith("Rostro | Bombero"):
            head = smoothstep(1.572, 1.644, coord.z)
            neck = smoothstep(1.506, 1.558, coord.z)
            weights = {"Head": head, "Neck": (1 - head) * neck, "Chest": (1 - head) * (1 - neck)}
        elif part.startswith(("Tirante", "Camiseta | pecho")):
            factor = smoothstep(1.02, 1.25, coord.z)
            weights = {"Chest": factor, "Spine": 1 - factor}
        else:
            weights = {}
            for _, index, distance in tree.find_n(coord, 3):
                factor = 1 / (.002 + distance) ** 2
                for bone, weight in samples[index].items():
                    weights[bone] = weights.get(bone, 0.0) + weight * factor
        top = sorted(weights.items(), key=lambda item: item[1], reverse=True)[:4]
        total = sum(value for _, value in top)
        for name, value in top:
            if value > 0:
                body.vertex_groups[name].add([vertex.index], value / total, "REPLACE")
    body.parent = rig
    deform = body.modifiers.new("Deformación Humanoid", "ARMATURE")
    deform.object = rig
    deform.use_deform_preserve_volume = True


def main(review_dir, out_blend):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "ArtSource/Characters/Grenadier/Grenadier.blend"))
    base = bpy.data.objects["Grenadier_Body"]
    rig = bpy.data.objects["Grenadier_Rig"]
    rig.data.pose_position = "REST"
    if rig.animation_data:
        rig.animation_data_clear()
    model_source = bpy.data.collections["02 Cuerpo"]
    equipment_source = bpy.data.collections["03 Equipo"]
    export_collection = bpy.data.collections["06 Malla de juego"]
    for collection in (model_source, equipment_source, export_collection):
        collection.hide_viewport = collection.hide_render = False
        for obj in collection.objects:
            obj.hide_viewport = obj.hide_render = False
            obj.hide_set(False)
    bpy.context.view_layer.update()
    names, tree, samples = collect_weights(base)
    bpy.data.objects.remove(base, do_unlink=True)
    rig.name = rig.data.name = "Firefighter_Rig"
    refit_hand_bones(rig)

    skin_mat = material("Skin", (.062, .029, .017), .49, grain=.13)
    trousers = material("Trousers", (.026, .029, .035), .72, weave=62)
    boots = material("Boots", (.029, .025, .024), .48)
    sole = material("Outsole", (.016, .018, .020), .77)
    laces = material("Laces", (.044, .039, .034), .89, weave=90)
    eyelets = material("Eyelets", (.14, .13, .115), .38, metallic=1)
    leather = material("Belt", (.121, .055, .025), .56)
    olive = material("Suspender", (.129, .126, .079), .68, weave=72)
    hardware = material("Buckle", (.19, .17, .16), .51, metallic=.65)
    reference = SOURCE / "References/Firefighter_Turnaround.png"
    skin_detail = reference_material(reference, "FF_Piel_Bombero", .64)
    shirt_detail = reference_material(reference, "FF_Algodon_Bombero", .83)
    cargo_detail = reference_material(reference, "FF_Cargo_Bombero", .84)
    cargo_detail.diffuse_color = (.032, .030, .033, 1)
    shirt_detail.diffuse_color = (.049, .066, .132, 1)
    for obj in list(model_source.objects):
        n = obj.name
        if n.startswith(("Camisa | torso", "Rostro", "Pelo", "Ceja", "Ojo", "Iris", "Pupila",
                         "Oreja", "Labio", "Línea de labios", "Párpado", "Brazo completo", "Cuello",
                         "Guante", "Dedo", "Pulgar")):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif n.startswith(("Camisa", "Barba |")):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif n.startswith(("Cordón", "Pantalón | costura", "Pantalón | pespunte")):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif n.startswith("Pantalón | pelvis"):
            sculpt_trousers(obj, cargo_detail)
        elif n.startswith("Bota"):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif n.startswith("Abdomen"):
            assign(obj, skin_mat)
    make_head(model_source, skin_detail)
    torso = make_shirt(model_source, shirt_detail)
    crew_collar(model_source, material("Cuello_canalé", (.028, .038, .068), .86, weave=110))
    bpy.context.view_layer.update()
    for suffix, foot in (("L", "LeftFoot"), ("R", "RightFoot")):
        pivot = rig.matrix_world @ rig.data.bones[foot].head_local
        build_work_boot(model_source, suffix, pivot.x, boots, sole, laces, eyelets)
    for obj in list(equipment_source.objects):
        if obj.name.startswith("Cintur"):
            assign(obj, hardware if ("hebilla" in obj.name or "cierre" in obj.name) else leather)
        else:
            bpy.data.objects.remove(obj, do_unlink=True)

    for suffix in ("L", "R"):
        make_arm(model_source, rig, suffix, skin_detail, shirt_detail)
        make_hand(model_source, rig, suffix, skin_mat)
        thigh_pocket(equipment_source, bpy.data.objects["Pantalón | pelvis y piernas continuas"], suffix, trousers)
    suspender(torso, equipment_source, olive, hardware)
    belt_details(equipment_source, leather, hardware)

    parts = [o for col in (model_source, equipment_source) for o in col.objects if o.type in {"CURVE","MESH"}]
    body, categories = combine(parts, export_collection, "Firefighter_Body")
    skin(body, rig, names, tree, samples, categories, parts)
    review_dir.mkdir(parents=True, exist_ok=True)
    boot_parts = [p.name for p in parts if p.name.startswith("Bota") and p.name.endswith(".L")]
    with TemporaryDirectory(dir=review_dir) as temporary:
        for filename, objects, views, size in (
            ("boot.png", boot_parts, ["three_quarter", "right", "back", "bottom"], 480),
            ("body.png", [body.name], ["front", "right", "back", "three_quarter"], 500),
        ):
            sheet = Path(temporary) / filename
            review_shots.run(objects=objects, out=str(sheet), views=views, mode="material", res=size)
            sheet.replace(review_dir / filename)
    model_source.hide_viewport = model_source.hide_render = True
    equipment_source.hide_viewport = equipment_source.hide_render = True
    preview_parts = bpy.data.collections.new("07 Hacha editable")
    bpy.context.scene.collection.children.link(preview_parts)
    axe, _ = combine(axe_asset(preview_parts), export_collection, "SM_RescueAxe")
    preview_parts.hide_viewport = preview_parts.hide_render = True
    render_portraits(body, review_dir, axe)
    axe.location = (0, 0, 0)
    axe.rotation_euler = (0, 0, 0)
    axe.hide_render = True
    axe.hide_set(True)
    for obj in list(bpy.data.objects):
        if obj.type == "EMPTY" and obj.empty_display_type == "IMAGE":
            bpy.data.objects.remove(obj, do_unlink=True)
    references = bpy.data.collections["01 Referencias"]
    sheet = bpy.data.objects.new("Referencia | Bombero", None)
    sheet.empty_display_type = "IMAGE"
    sheet.data = bpy.data.images.load(str(reference), check_existing=True)
    sheet.data.pack()
    sheet.data.filepath = "//" + Path(os.path.relpath(reference, out_blend.parent)).as_posix()
    sheet.empty_display_size = 3.15
    sheet.rotation_euler.x = math.pi / 2
    sheet.location = (2, .8, .94)
    references.objects.link(sheet)
    references.hide_viewport = True
    bpy.context.scene.name = "Bombero | revisión previa al horneado"
    bpy.context.scene.render.filepath = "//"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.region_3d.view_location = (0, 0, .95)
            view.region_3d.view_distance = 3.4
            view.region_3d.view_rotation = Vector((.33, -1, .09)).to_track_quat("Z", "Y")
            view.shading.type = "MATERIAL"
    bpy.data.orphans_purge(do_recursive=True)
    out_blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True, relative_remap=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--review-dir", type=Path, default=EVIDENCE)
    parser.add_argument("--out-blend", type=Path, default=SOURCE / "Firefighter_Sculpt.blend")
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    main(options.review_dir.resolve(), options.out_blend.resolve())
