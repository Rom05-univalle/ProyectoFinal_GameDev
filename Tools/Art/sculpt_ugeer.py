"""Refine Ugeer's editable parts and assemble her weighted, pre-bake meshes."""

import argparse
from math import cos, exp, pi, sin
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from build_firefighter import collect_weights, separate_surface_contacts
from build_grenadier import create_closed_mesh_object, smoothstep
from ugeer_portrait import refine_portrait
from work_boot import build_work_boot


def resize_abdomen(collection, skin):
    # Width, front and back form the waist independently of the cloth and gear.
    profile = (
        (.957, .143, -.087, .111), (.985, .146, -.090, .113),
        (1.012, .132, -.085, .104), (1.037, .122, -.078, .090),
        (1.062, .118, -.071, .085), (1.085, .121, -.073, .087),
        (1.112, .130, -.076, .090), (1.137, .140, -.079, .099),
        (1.173, .145, -.093, .108),
    )
    mesh = bmesh.new()
    loops = []
    for z, width, front, back in profile:
        ring = []
        for i in range(40):
            angle = 2 * pi * i / 40
            x = width * sin(angle)
            y = (front + back) * .5 - (back - front) * .5 * cos(angle)
            if cos(angle) > 0:
                # Shallow navel and a soft transition across the obliques.
                y += .0045 * exp(-((x / .012) ** 2 + ((z - 1.035) / .012) ** 2))
                y -= .0028 * exp(-(((abs(x) - .060) / .028) ** 2 + ((z - 1.061) / .051) ** 2))
            ring.append(mesh.verts.new((x, y, z)))
        loops.append(ring)
    for lower, upper in zip(loops, loops[1:]):
        for i in range(40):
            j = (i + 1) % 40
            mesh.faces.new((lower[i], lower[j], upper[j], upper[i]))
    for ring in (loops[0], loops[-1]):
        center = mesh.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for i in range(40):
            mesh.faces.new((center, ring[i - 1], ring[i]))
    create_closed_mesh_object("Abdomen | cintura y flancos", mesh, skin, collection)


def crop_top_and_fit_trousers(collection):
    bpy.data.objects.remove(collection.objects["Abdomen"], do_unlink=True)
    resize_abdomen(collection, bpy.data.materials["Ugeer | Piel"])
    shirt = collection.objects["Camiseta sin mangas"]
    shirt.name = "Camiseta sin mangas | top corto"
    for vertex in shirt.data.vertices:
        point = vertex.co
        weight = 1 - smoothstep(1.0, 1.245, point.z)
        point.z += .077 * weight
        point.x *= 1 + .10 * weight
        point.y = .012 + (point.y - .012) * (1 + .12 * weight)
        tension = smoothstep(1.10, 1.23, point.z) * (1 - smoothstep(1.27, 1.423, point.z))
        point.y += .003 * sin(point.x * 48 + point.z * 96) * tension

    trousers = collection.objects["Pantalón | pelvis y piernas continuas"]
    for vertex in trousers.data.vertices:
        point = vertex.co
        # Tuck the high waistband under the belt; preserve space for the bare waist above.
        point.z -= .067 * smoothstep(.944, 1.0476, point.z)
        upper_leg = smoothstep(.57, .72, point.z) * (1 - smoothstep(.83, .95, point.z))
        lower_leg = smoothstep(.165, .26, point.z) * (1 - smoothstep(.47, .56, point.z))
        center_x = .16 - .051 * smoothstep(.25, .94, point.z)
        center_x *= 1 if point.x >= 0 else -1
        fold = sin(point.z * 92 + point.y * 21 + abs(point.x) * 39)
        point.x += (point.x - center_x) * (.050 * upper_leg + .042 * lower_leg + .042 * lower_leg * fold)
        point.y += (point.y - .02) * (.069 * upper_leg + .045 * lower_leg + .057 * lower_leg * fold)


def replace_boots(collection, rig):
    for part in list(collection.objects):
        if part.name.startswith(("Bota |", "Cordón ")):
            bpy.data.objects.remove(part, do_unlink=True)

    leather = bpy.data.materials["Ugeer | Cuero mate"]
    sole = bpy.data.materials["Ugeer | Suela"]
    laces = bpy.data.materials["Ugeer | Cinta coyote"]
    eyelets = bpy.data.materials["Ugeer | Acero oscuro"]
    toe_cap = leather.copy()
    toe_cap.name = "Ugeer | Puntera de cuero reforzado"
    tint_ramp(toe_cap, (.72, .69, .65))
    for suffix, side in (("L", "Left"), ("R", "Right")):
        ankle = rig.data.bones[side + "Foot"].head_local
        existing = set(collection.objects)
        build_work_boot(collection, suffix, ankle.x, leather, sole, laces, eyelets)
        # Keep the protective cap integrated into the toe box to avoid exposed intersections.
        overlay = collection.objects[f"Bota | puntera reforzada.{suffix}"]
        bpy.data.objects.remove(overlay, do_unlink=True)
        upper = collection.objects[f"Bota | cuero moldeado.{suffix}"].data
        upper.materials.append(toe_cap)
        for face in upper.polygons:
            if face.center.y < -.133 and face.center.z < .076:
                face.material_index = 1
        for vertex in upper.vertices:
            point = vertex.co
            tip = 1 - smoothstep(-.184, -.125, point.y)
            point.y -= .0023 * tip
            point.z += .0024 * tip * smoothstep(.035, .067, point.z)
        for part in set(collection.objects) - existing:
            # Refit the work-boot construction to Ugeer's shorter foot and existing ankle.
            for vertex in part.data.vertices:
                point = vertex.co
                point.x = ankle.x + (point.x - ankle.x) * .88
                point.y = ankle.y + point.y * .86
                point.z *= .90


def tint_ramp(material, multipliers):
    for node in material.node_tree.nodes:
        if node.type != "VALTORGB":
            continue
        for stop in node.color_ramp.elements:
            stop.color = (*(stop.color[i] * value for i, value in enumerate(multipliers)), stop.color[3])
    material.diffuse_color = (*(material.diffuse_color[i] * value for i, value in enumerate(multipliers)), 1)


def tune_skin_and_wraps():
    skin = bpy.data.materials["Ugeer | Piel"]
    tint_ramp(skin, (.87, .88, .90))
    tone = next(node for node in skin.node_tree.nodes if node.type == "MIX_RGB")
    tone.inputs[0].default_value *= .58
    for name in ("Canto de venda", "Lona de vendaje"):
        tint_ramp(bpy.data.materials[f"Ugeer | {name}"], (.60, .68, .52))


def adjust_equipment(collection):
    for part in list(collection.objects):
        name = part.name
        if name.startswith("Portacargador |"):
            if name.endswith(" 4"):
                bpy.data.objects.remove(part, do_unlink=True)
                continue
            part.location.x += .0285
            if "bolsa" in name:
                part.location.y += .003
            elif "solapa" in name:
                part.location.y += .0035
            elif "lengüeta" in name:
                part.location.y += .004
        elif name.startswith("Tijeras médicas |"):
            part.location.x += .014
            part.location.y += .022
            part.location.z -= .009
        elif name in {"Portaplacas | parche", "Portaplacas | cruz"}:
            part.location.y += .005
        elif name.startswith("Esterilla |"):
            part.location.y += .011
            part.location.z += .006
        elif name.startswith("Mochila médica |"):
            part.location.y -= .010
        elif name.startswith("MOLLE | pasador"):
            # These tabs sit inside the front plate and never reach its surface.
            bpy.data.objects.remove(part, do_unlink=True)


def fit_triangle_budget(parts):
    for part in parts:
        if part.type == "CURVE":
            dense = any(len(spline.bezier_points) >= 15 for spline in part.data.splines)
            part.data.resolution_u = min(part.data.resolution_u, 1 if dense else 3)
            part.data.bevel_resolution = 0
            part.data.use_fill_caps = True
        else:
            for modifier in part.modifiers:
                if modifier.type == "BEVEL":
                    detail = min(part.dimensions) < .025
                    modifier.segments = min(modifier.segments, 1 if detail else 2)
            if part.name.startswith(("Rostro", "Oreja", "Ojo ", "Iris", "Pupila", "Párpado",
                                     "Auricular", "Rodillera", "Pelo | mechón", "Guante | refuerzo",
                                     "Bota | ojal")):
                reduction = part.modifiers.new("Reducción de malla de juego", "DECIMATE")
                reduction.ratio = .29 if part.name.startswith("Rostro") else .43


def assemble(parts, collection, mesh_name, scale):
    combined = bmesh.new()
    slots = []
    part_ids = combined.verts.layers.int.new("Part")
    mask = combined.loops.layers.color.new("Tono anatómico")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part_index, part in enumerate(parts):
        evaluated = part.evaluated_get(depsgraph)
        source = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
        material_indices = []
        # Evaluated datablock references can expire when the temporary mesh is cleared.
        for material in part.data.materials:
            if material not in slots:
                slots.append(material)
            material_indices.append(slots.index(material))
        source_colors = next(iter(source.color_attributes), None)
        vertices = []
        for vertex in source.vertices:
            target = combined.verts.new((part.matrix_world @ vertex.co) * scale)
            target[part_ids] = part_index
            vertices.append(target)
        for polygon in source.polygons:
            face = combined.faces.new([vertices[i] for i in polygon.vertices])
            face.material_index = material_indices[polygon.material_index]
            face.smooth = polygon.use_smooth
            for loop, index in zip(face.loops, polygon.loop_indices):
                color_index = source.loops[index].vertex_index if source_colors and source_colors.domain == "POINT" else index
                loop[mask] = source_colors.data[color_index].color_srgb if source_colors else (1, 1, 1, 1)
        evaluated.to_mesh_clear()
        bmesh.ops.remove_doubles(combined, verts=vertices, dist=.00001)
    boundary = [edge for edge in combined.edges if edge.is_boundary]
    if boundary:
        bmesh.ops.holes_fill(combined, edges=boundary, sides=0)
    bmesh.ops.triangulate(combined, faces=list(combined.faces))
    bmesh.ops.dissolve_degenerate(combined, dist=.000009, edges=list(combined.edges))
    bmesh.ops.triangulate(combined, faces=list(combined.faces))
    bmesh.ops.recalc_face_normals(combined, faces=list(combined.faces))
    if mesh_name == "Ugeer_Body":
        separate_surface_contacts(combined, clearance=.0011, passes=12)
        floor = min(v.co.z for v in combined.verts)
        for vertex in combined.verts:
            vertex.co.z -= floor
    part_indices = [vertex[part_ids] for vertex in combined.verts]
    mesh = bpy.data.meshes.new(mesh_name)
    combined.to_mesh(mesh)
    combined.free()
    result = bpy.data.objects.new(mesh_name, mesh)
    collection.objects.link(result)
    for material in slots:
        mesh.materials.append(material)
    return result, part_indices


def torso_weights(z):
    spine_start = smoothstep(.922, 1.115, z)
    chest_start = smoothstep(1.059, 1.328, z)
    return {"Hips": 1 - spine_start, "Spine": spine_start * (1 - chest_start),
            "Chest": spine_start * chest_start}


def carry_old_weights(point, tree, reference_weights):
    weights = {}
    for _, index, distance in tree.find_n(point, 3):
        contribution = 1 / (.001 + distance) ** 2
        for bone, weight in reference_weights[index].items():
            weights[bone] = weights.get(bone, 0.0) + weight * contribution
    return weights


def skin_mesh(mesh, part_indices, parts, rig, tree, reference_weights, scale):
    for bone in rig.data.bones:
        if bone.use_deform:
            mesh.vertex_groups.new(name=bone.name)
    torso_parts = ("Abdomen", "Camiseta", "Chaleco", "Portaplacas", "MOLLE", "Portacargador",
                   "Tijeras", "Mochila", "Esterilla", "Cinturón")
    head_parts = ("Rostro", "Oreja", "Ojo", "Iris", "Pupila", "Ceja", "Párpado", "Labio",
                  "Línea de labios", "Pelo", "Casco", "Auricular", "Visor")
    for vertex, index in zip(mesh.data.vertices, part_indices):
        part = parts[index].name
        point = vertex.co / scale
        side = "Left" if point.x > 0 else "Right"
        if part.startswith(torso_parts):
            weights = torso_weights(point.z)
        elif part.startswith("Bota"):
            toes = 1 - smoothstep(-.108, -.056, point.y)
            shin = smoothstep(.122, .202, point.z)
            weights = {side + "Toes": toes, side + "LowerLeg": shin, side + "Foot": max(0, 1 - toes - shin)}
        elif part.startswith("Pantalón"):
            hip = smoothstep(.822, .965, point.z)
            shin = 1 - smoothstep(.50, .635, point.z)
            weights = {bone: hip * weight for bone, weight in torso_weights(point.z).items()}
            weights.update({side + "UpperLeg": max(0, 1 - hip - shin), side + "LowerLeg": shin})
        elif part in {"Rostro | volumen primario", "Casco | barbuquejo ajustado"} or part.startswith("Cuello"):
            chest = 1 - smoothstep(1.371, 1.454, point.z)
            head = smoothstep(1.487, 1.532, point.z)
            weights = {"Chest": chest, "Neck": max(0, 1 - chest - head), "Head": head}
        elif part.startswith(head_parts):
            weights = {"Head": 1.0}
        else:
            weights = carry_old_weights(point, tree, reference_weights)
        top = sorted(((name, w) for name, w in weights.items() if w > .0001 and name in mesh.vertex_groups),
                     key=lambda item: item[1], reverse=True)[:4]
        total = sum(weight for _, weight in top)
        if total == 0:
            raise ValueError(f"No skin weights for {part} at {point}")
        for name, weight in top:
            mesh.vertex_groups[name].add([vertex.index], weight / total, "REPLACE")
    mesh.parent = rig
    deform = mesh.modifiers.new("Deformación Humanoid", "ARMATURE")
    deform.object = rig
    deform.use_deform_preserve_volume = True


def make_sculpt(source, destination):
    bpy.ops.wm.open_mainfile(filepath=str(source))
    body = bpy.data.objects["Ugeer_Body"]
    rig = bpy.data.objects["Ugeer_Rig"]
    rig.data.pose_position = "REST"
    if rig.animation_data:
        action = rig.animation_data.action
        if action:
            action.use_fake_user = True
        rig.animation_data_clear()
    bpy.context.view_layer.update()
    _, tree, reference_weights = collect_weights(body)
    for name in ("Ugeer_Body", "Ugeer_Visor"):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

    anatomy = bpy.data.collections["02 Cuerpo"]
    gear = bpy.data.collections["03 Equipo"]
    game = bpy.data.collections["06 Malla de juego"]
    for collection in (anatomy, gear, game):
        collection.hide_viewport = collection.hide_render = False
        for part in collection.objects:
            part.hide_set(False)
            part.hide_viewport = part.hide_render = False
    crop_top_and_fit_trousers(anatomy)
    replace_boots(anatomy, rig)
    adjust_equipment(gear)
    refine_portrait(anatomy, gear)
    tune_skin_and_wraps()

    lens = gear.objects["Visor | lente gruesa"]
    parts = [p for collection in (anatomy, gear) for p in collection.objects
             if p.type in {"MESH", "CURVE"} and p != lens]
    fit_triangle_budget(parts)
    bpy.context.view_layer.update()
    helmet = gear.objects["Casco | carcasa moldeada"]
    scale = 1.767 / max((helmet.matrix_world @ Vector(corner)).z for corner in helmet.bound_box)
    for name, source_parts in (("Ugeer_Body", parts), ("Ugeer_Visor", [lens])):
        mesh, part_indices = assemble(source_parts, game, name, scale)
        skin_mesh(mesh, part_indices, source_parts, rig, tree, reference_weights, scale)

    rig.data.transform(Matrix.Scale(scale, 4))
    for collection in (anatomy, gear):
        for part in collection.objects:
            part.location *= scale
            part.scale *= scale
        collection.hide_render = collection.hide_viewport = True
    if default_scene := bpy.data.collections.get("Collection"):
        default_scene.hide_render = default_scene.hide_viewport = True
    bpy.context.scene.name = "Ugeer | escultura"
    bpy.context.scene.render.filepath = "//"
    for reference in bpy.data.collections["01 Referencias"].objects:
        if reference.type == "EMPTY" and reference.empty_display_type == "IMAGE":
            reference.data.filepath = f"//References/{reference.data.name}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True, relative_remap=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "ArtSource/Characters/Ugeer/Ugeer_Sculpt.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    make_sculpt(args.source.resolve(), args.out.resolve())
