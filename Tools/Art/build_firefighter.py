"""Build the Bombero from the project's humanoid anatomy and the approved visual reference."""
from pathlib import Path
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from build_grenadier import (
    clean_combined_mesh_for_qa, create_closed_mesh_object, extract_solid_shell_from_mesh,
    make_beveled_box, make_capped_cylinder, make_lofted_tube, make_procedural_material, smoothstep,
)

for skill in ("blender-asset-qa", "blender-export-pipelines", "blender-texture-baking"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))
import bake_maps
import export_asset
import qa_check
import review_shots

SOURCE = ROOT / "ArtSource/Characters/Firefighter"
ART = ROOT / "Game/Assets/_Project/Art/Characters/Firefighter"
EVIDENCE = ROOT / "Docs/Tests/Evidence/ART-FF-01"


def material(name, color, roughness, metallic=0, grain=0.13, weave=0):
    result = make_procedural_material(
        "FF_" + name, color, roughness, metallic, noise_scale=48,
        bump_strength=grain, color_var=0.10, wave_scale=weave,
    )
    result.diffuse_color = (*color, 1)
    return result


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def torso_surface(obj, x, z, side):
    inverse = obj.matrix_world.inverted()
    start = inverse @ Vector((x, side * 0.45, z))
    direction = inverse.to_3x3() @ Vector((0, -side, 0))
    ok, point, _, _ = obj.ray_cast(start, direction)
    return (obj.matrix_world @ point).y if ok else side * 0.076


def suspender(torso, collection, fabric, metal):
    points = []
    for side, order in ((-1, range(16)), (1, range(15, -1, -1))):
        for n in order:
            t = n / 15
            x = 0.067 + 0.078 * t
            z = 1.008 + 0.482 * t
            y = torso_surface(torso, x, z, side) + side * 0.007
            points.append(Vector((x, y, z)))
        if side == -1:
            points.extend([Vector((0.145, -0.047, 1.505)),
                           Vector((0.145, 0.016, 1.513)),
                           Vector((0.145, 0.063, 1.507))])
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


def collect_weights(base):
    names = [group.name for group in base.vertex_groups]
    weights = []
    tree = KDTree(len(base.data.vertices))
    for v in base.data.vertices:
        tree.insert(base.matrix_world @ v.co, v.index)
        weights.append({names[g.group]: g.weight for g in v.groups if g.weight > .0001})
    tree.balance()
    return names, tree, weights


def separate_surface_contacts(bm, clearance=.00033, passes=6):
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
            a, b, c = [coords[k] for k in t]
            n = normals[i]
            center = (a+b+c)/3
            for point in (center, center.lerp(a,.6), center.lerp(b,.6), center.lerp(c,.6)):
                for projected, _, j, _ in tree.find_nearest_range(point, clearance):
                    if j == i or shared[i] & shared[j] or n.dot(normals[j]) < .999:
                        continue
                    aa,bb,cc = [coords[k] for k in corners[j]]
                    nn = normals[j]
                    free = point - nn * nn.dot(point-aa)
                    if not all((v-u).cross(free-u).dot(nn) >= -1e-9 for u,v in ((aa,bb),(bb,cc),(cc,aa))):
                        continue
                    f, g = bm.faces[i], bm.faces[j]
                    chosen = f if f.calc_area() < g.calc_area() else g
                    for vertex in chosen.verts:
                        edits.setdefault(vertex, chosen.normal.copy())
        if not edits:
            return
        for v, n in edits.items():
            v.co += n * (clearance + .00019)


def combine(parts, collection, mesh_name):
    result = bmesh.new()
    slots = []
    tags = result.verts.layers.int.new("Part")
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
        evaluated.to_mesh_clear()
    bmesh.ops.triangulate(result, faces=list(result.faces))
    if mesh_name == "Firefighter_Body":
        clean_combined_mesh_for_qa(result)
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
    for name in names:
        body.vertex_groups.new(name=name)
    for vertex, category in zip(body.data.vertices, categories):
        part = parts[category].name
        coord = vertex.co
        if part.startswith(("Tirante", "Camiseta | pecho")):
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


def unwrap(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=.004, area_weight=.25)
    bpy.ops.object.mode_set(mode="OBJECT")


def atlas(obj, name, resolution, maps):
    output = bake_maps.run(low=obj.name, maps=maps, res=resolution, samples=3, margin_px=6,
                           out=str(ART), name=name, device="CPU")
    print("FIREFIGHTER_BAKE", json.dumps(output), flush=True)
    material = bpy.data.materials.new("M_" + name)
    nodes = material.node_tree.nodes
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = .54
    for key, socket in (("basecolor", "Base Color"), ("normal", "Normal")):
        if key not in maps:
            continue
        filename = bpy.path.abspath(output["maps"][key])
        image = bpy.data.images.load(filename, check_existing=False)
        if key == "basecolor":
            if max(image.pixels[0::3212], default=0) < .01:
                raise RuntimeError(f"Empty albedo atlas for {name}.")
        else:
            image.colorspace_settings.name = "Non-Color"
        image.pack()
        node = nodes.new("ShaderNodeTexImage")
        node.image = image
        if socket == "Normal":
            normal = nodes.new("ShaderNodeNormalMap")
            normal.inputs["Strength"].default_value = .62
            material.node_tree.links.new(node.outputs["Color"], normal.inputs["Color"])
            material.node_tree.links.new(normal.outputs["Normal"], shader.inputs["Normal"])
        else:
            material.node_tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
    assign(obj, material)


def axe_asset(collection):
    yellow = material("Yellow", (.63, .40, .024), .43, grain=.12)
    dark = material("Rubber", (.035, .038, .038), .72)
    red = material("Red", (.36, .042, .025), .44)
    silver = material("Steel", (.52, .55, .56), .36, metallic=1, grain=.09)
    points = [(0, 0, z) for z in (-.30, -.293, -.16, -.13, .25, .31, .335)]
    radii = [(.018,.014),(.021,.017),(.021,.016),(.017,.014),(.016,.013),(.022,.017),(.018,.014)]
    handle = make_lofted_tube("Hacha | mango", points, radii, yellow, collection, segments=20)
    handle.data.materials.append(dark)
    for face in handle.data.polygons:
        face.material_index = 1 if face.center.z < -.128 else 0

    # Low-poly closed silhouette with a separate material on the exposed cutting edge.
    profile = [(.033,.265),(.019,.256),(-.025,.262),(-.088,.227),(-.115,.219),
               (-.120,.350),(-.095,.342),(-.022,.326),(.034,.324)]
    bm = bmesh.new()
    sides = []
    for side in (-1, 1):
        sides.append([bm.verts.new((side * (.0055 if i in (4,5) else .017), y,z))
                      for i,(y,z) in enumerate(profile)])
    for side in sides:
        for ids in ((0,1,2,7,8), (2,3,6,7), (3,4,5,6)):
            face = bm.faces.new([side[i] for i in ids])
            face.material_index = int(ids[0] == 3)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        face = bm.faces.new((sides[0][i],sides[0][j],sides[1][j],sides[1][i]))
        face.material_index = int(i in (3,4,5))
    head = create_closed_mesh_object("Hacha | cabeza", bm, red, collection)
    head.data.materials.append(silver)
    for face in head.data.polygons:
        face.use_smooth = False
    bevel = head.modifiers.new("Cantos redondeados", "BEVEL")
    bevel.width, bevel.segments = .0018, 2
    head.modifiers.new("Normales ponderadas", "WEIGHTED_NORMAL")
    return [handle, head]


def main():
    for folder in (SOURCE, ART, EVIDENCE):
        folder.mkdir(parents=True, exist_ok=True)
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

    skin_mat = material("Skin", (.062, .029, .017), .49, grain=.13)
    hair = material("Hair", (.019, .014, .014), .64, grain=.11)
    cotton = material("Blue", (.041, .082, .203), .68, grain=.18, weave=82)
    seams = material("Blue_seams", (.029, .054, .123), .72, weave=66)
    trousers = material("Trousers", (.026, .029, .035), .72, weave=62)
    boots = material("Boots", (.026, .028, .032), .62)
    leather = material("Belt", (.121, .055, .025), .56)
    olive = material("Suspender", (.129, .126, .079), .68, weave=72)
    hardware = material("Buckle", (.19, .17, .16), .51, metallic=.65)
    torso = bpy.data.objects["Camisa | torso y faldón oliva"]
    for obj in list(model_source.objects):
        n = obj.name
        if n == torso.name:
            assign(obj, cotton)
        elif n.startswith("Camisa | manga"):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif n.startswith(("Camisa", "Barba |")):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif n.startswith(("Cordón", "Pantalón | costura", "Pantalón | pespunte")):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif n.startswith("Pantal"):
            assign(obj, trousers)
        elif n.startswith("Bota"):
            assign(obj, boots)
        elif n.startswith(("Pelo", "Ceja")):
            assign(obj, hair)
        elif n.startswith(("Rostro", "Cuello", "Oreja", "Brazo", "Guante", "Dedo", "Pulgar", "Abdomen")):
            assign(obj, skin_mat)
    torso.name = "Camiseta | torso azul"
    for obj in list(equipment_source.objects):
        if obj.name.startswith(("Cintur", "Cartuchera")):
            assign(obj, hardware if ("hebilla" in obj.name or "cierre" in obj.name) else leather)
        elif obj.name.startswith("Pantal"):
            assign(obj, trousers)
        else:
            bpy.data.objects.remove(obj, do_unlink=True)

    for suffix, bone in (("L", "LeftUpperArm"), ("R", "RightUpperArm")):
        arm = bpy.data.objects["Brazo completo." + suffix]
        joint = rig.data.bones[bone]
        origin = rig.matrix_world @ joint.head_local
        axis = (rig.matrix_world @ joint.tail_local - origin).normalized()
        select = lambda c, _n, o=origin, a=axis: -.062 <= (c - o).dot(a) <= .145
        extract_solid_shell_from_mesh("Camiseta | manga corta." + suffix, arm, select,
                                    lambda _co, _n: .0087, .0058, cotton, model_source)
        select_cuff = lambda c, _n, o=origin, a=axis: .123 <= (c - o).dot(a) <= .146
        extract_solid_shell_from_mesh("Camiseta | ribete." + suffix, arm, select_cuff,
                                    lambda _co, _n: .0102, .0015, seams, model_source)
    suspender(torso, equipment_source, olive, hardware)
    badge_x, badge_z = -.111, 1.367
    badge_y = torso_surface(torso, badge_x, badge_z, -1)
    make_capped_cylinder("Camiseta | pecho, parche liso", (badge_x, badge_y - .004, badge_z),
                         .026, .006, seams, model_source, rot_deg=(90,0,0), verts=24)
    make_capped_cylinder("Camiseta | pecho, borde del parche", (badge_x, badge_y -.007, badge_z),
                         .022, .002, cotton, model_source, rot_deg=(90,0,0), verts=24)

    parts = [o for col in (model_source, equipment_source) for o in col.objects if o.type in {"CURVE","MESH"}]
    body, categories = combine(parts, export_collection, "Firefighter_Body")
    skin(body, rig, names, tree, samples, categories, parts)
    for vertex, category in zip(body.data.vertices, categories):
        name = parts[category].name
        if not name.startswith(("Brazo completo", "Camiseta | manga", "Camiseta | ribete")):
            continue
        side = "Left" if name.endswith(".L") else "Right"
        upper = rig.data.bones[side + "UpperArm"]
        lower = rig.data.bones[side + "LowerArm"]
        shoulder, elbow, wrist = [rig.matrix_world @ p for p in (upper.head_local, lower.head_local, lower.tail_local)]
        upper_axis = (elbow - shoulder).normalized()
        fore_axis = (wrist - elbow).normalized()
        arm_position = (vertex.co - shoulder).dot(upper_axis) / (elbow - shoulder).length
        origin, axis, gain = (shoulder, upper_axis, .14) if arm_position < .92 else (elbow, fore_axis, .12)
        offset = vertex.co - origin
        radial = offset - axis * offset.dot(axis)
        end_weight = 1 - smoothstep(.82, 1.03, (vertex.co - elbow).dot(fore_axis) / (wrist - elbow).length)
        vertex.co += radial * gain * smoothstep(-.13, .23, arm_position) * end_weight
    unwrap(body)
    model_source.hide_viewport = model_source.hide_render = True
    equipment_source.hide_viewport = equipment_source.hide_render = True

    tool_source = bpy.data.collections.new("07 Hacha editable")
    bpy.context.scene.collection.children.link(tool_source)
    axe, _ = combine(axe_asset(tool_source), export_collection, "SM_RescueAxe")
    unwrap(axe)
    tool_source.hide_viewport = tool_source.hide_render = True

    for obj, ratio in ((body, .00025), (axe, .00009)):
        manifest = qa_check.run(objects=[obj.name], profile="game", eps=ratio, tol=.003)
        print("FIREFIGHTER_QA", obj.name, json.dumps({
            "pass": manifest["pass"], "errors": manifest.get("errors"),
            "warnings": manifest.get("warnings"), "objects": manifest["objects"]}, default=str), flush=True)
        if not manifest["pass"]:
            raise RuntimeError(f"Geometry QA failed for {obj.name}.")
    bpy.context.preferences.filepaths.save_version = 0
    axe.hide_render = True
    atlas(body, "Firefighter", 2048, ["basecolor","normal"])
    body.hide_render = True
    axe.hide_render = False
    atlas(axe, "RescueAxe", 512, ["basecolor"])
    body.hide_render = False

    print("FIREFIGHTER_REVIEW", review_shots.run(objects=[body.name], out=str(EVIDENCE / "angles.png"), mode="solid", res=480), flush=True)
    body_export = export_asset.run(preset="unity_skeletal", objects=[rig.name,body.name],
                                   out=str(ART / "Firefighter.fbx"), no_anim=True)
    axe_export = export_asset.run(preset="unity", objects=[axe.name], out=str(ART / "RescueAxe.fbx"), no_anim=True)
    print("FIREFIGHTER_EXPORT", body_export, axe_export, flush=True)
    if not body_export["ok"] or not axe_export["ok"]:
        raise RuntimeError("FBX export failed.")
    for obj in list(bpy.data.objects):
        if obj.type == "EMPTY" and obj.empty_display_type == "IMAGE":
            bpy.data.objects.remove(obj, do_unlink=True)
    reference = SOURCE / "References/Firefighter_Turnaround.png"
    if reference.exists():
        ref_collection = bpy.data.collections["01 Referencias"]
        drawing = bpy.data.objects.new("Referencia del Bombero", None)
        drawing.empty_display_type = "IMAGE"
        drawing.data = bpy.data.images.load(str(reference), check_existing=True)
        drawing.data.pack()
        drawing.empty_display_size = 4
        drawing.rotation_euler.x = math.pi / 2
        drawing.location = (2.15, .9, .95)
        ref_collection.objects.link(drawing)
        ref_collection.hide_viewport = True
    rig.data.pose_position = "POSE"
    axe.hide_set(True)
    axe.hide_render = True
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_location = (0,0,.91)
            area.spaces.active.region_3d.view_distance = 3.7
            area.spaces.active.region_3d.view_rotation = Vector((.52,-1,.14)).to_track_quat("Z","Y")
            area.spaces.active.shading.type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Firefighter.blend"), compress=True)


if __name__ == "__main__":
    main()
