"""Refine the editable Ugeer portrait in the reference bind pose."""
from math import exp, floor

import bpy
from mathutils import Vector

from build_grenadier import make_beveled_box, make_lofted_tube


def _falloff(value, center, radius):
    return exp(-((value - center) / radius) ** 2)


def _ring_samples(mesh, count, ring):
    offset = count * ring
    return [mesh.vertices[offset + index].co.copy() for index in range(count)]


def _sample_neck_ring(mesh, ring):
    source = _ring_samples(mesh, 48, ring)
    samples = []
    for index in range(64):
        position = index * 48 / 64
        first = floor(position)
        samples.append(source[first].lerp(source[(first + 1) % 48], position - first))
    return samples


def _build_head_surface(face, neck):
    source = face.data
    tone = source.color_attributes["Tono anatómico"]
    rings = [_sample_neck_ring(neck.data, index) for index in range(6)]
    pigment = [[(1, 1, 1, 1)] * 64 for _ in rings]
    last_neck = rings[-1]
    for index in range(1, len(source.vertices) // 64):
        ring = _ring_samples(source, 64, index)
        # Carry the nape into the skull while preserving the original chin silhouette.
        nape = (.86, .73, .46, .22, .08)
        if index <= len(nape):
            for point, reference in zip(ring, last_neck):
                rear = max(0, (reference.y - .022) / .052)
                point.y += (reference.y - point.y) * rear * nape[index - 1]

        paint = [tuple(tone.data[index * 64 + sample].color) for sample in range(64)]
        if index <= 6:
            previous_ring, previous_tone = rings[-1], pigment[-1]
            cuts = 3 if 3 <= index <= 6 else 1
            for step in range(1, cuts + 1):
                factor = step / (cuts + 1)
                rings.append([a.lerp(b, factor) for a, b in zip(previous_ring, ring)])
                pigment.append([tuple(a + (b - a) * factor for a, b in zip(lower, upper))
                                for lower, upper in zip(previous_tone, paint)])
        rings.append(ring)
        pigment.append(paint)

    coordinates = [point for ring in rings for point in ring]
    polygons = []
    for offset in range(0, len(coordinates) - 64, 64):
        for sample in range(64):
            index = offset + sample
            adjacent = offset + (sample + 1) % 64
            polygons.append((index, adjacent, adjacent + 64, index + 64))

    for offset, reverse in ((0, True), (len(coordinates) - 64, False)):
        center = len(coordinates)
        coordinates.append(sum(coordinates[offset:offset + 64], Vector()) / 64)
        for sample in range(64):
            triangle = (center, offset + sample, offset + (sample + 1) % 64)
            polygons.append(triangle[::-1] if reverse else triangle)

    mesh = bpy.data.meshes.new(source.name + " continua")
    mesh.from_pydata(coordinates, [], polygons)
    mesh.materials.append(source.materials[0])
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    attribute = mesh.color_attributes.new(name=tone.name, type="FLOAT_COLOR", domain="POINT")
    colors = [color for ring in pigment for color in ring] + [(1, 1, 1, 1)] * 2
    for sample, color in zip(attribute.data, colors):
        sample.color = color
    mesh.update()
    face.data = mesh


def _sculpt_lips(vertex, tone):
    x, y, z = vertex.co
    if y > -.053 or abs(z - 1.550) > .014 or abs(x) > .039:
        return
    bow = .00135 * _falloff(abs(x), .010, .007) - .0008 * _falloff(x, 0, .005)
    distance = z - (1.550 + bow)
    outline = exp(-(x / .023) ** 4)
    upper = outline * _falloff(distance, .0030, .00275)
    lower = outline * _falloff(distance, -.0034, .00315)
    seam = outline * _falloff(distance, 0, .00115)
    vertex.co.y += -.0030 * upper - .0037 * lower + .0008 * seam

    color = tone.color
    stain = min(1, (upper + lower) * .88)
    tone.color = (color[0] * (1 - .18 * stain - .39 * seam),
                  color[1] * (1 - .46 * stain - .48 * seam),
                  color[2] * (1 - .48 * stain - .43 * seam), 1)


def _sculpt_face(face):
    tone = face.data.color_attributes["Tono anatómico"]
    for vertex in face.data.vertices:
        x, y, z = vertex.co
        half_width = abs(x)
        front = _falloff(y, -.062, .072)
        jaw = _falloff(z, 1.544, .026) * _falloff(half_width, .047, .021)
        vertex.co.x *= 1 - .066 * jaw

        cheek = _falloff(half_width, .052, .017) * _falloff(z, 1.598, .022)
        bridge = _falloff(half_width, .005, .016) * _falloff(z, 1.604, .024)
        tip = _falloff(half_width, 0, .014) * _falloff(z, 1.584, .008)
        ala = _falloff(half_width, .014, .006) * _falloff(z, 1.579, .006)
        philtrum = _falloff(half_width, 0, .004) * _falloff(z, 1.563, .009)
        chin = _falloff(half_width, 0, .022) * _falloff(z, 1.527, .012)
        vertex.co.y += front * (-.0040 * cheek + .0040 * bridge + .0025 * tip
                                - .0035 * ala + .0016 * philtrum - .0020 * chin)
        _sculpt_lips(vertex, tone.data[vertex.index])
    face.data.update()


def _reshape_curve(obj, transform):
    for spline in obj.data.splines:
        for point in spline.bezier_points:
            point.co = transform(point.co)
            point.handle_left = transform(point.handle_left)
            point.handle_right = transform(point.handle_right)


def _fit_eyes(collection):
    for side, sign in (("L", 1), ("R", -1)):
        center_z = 1.627
        for prefix in ("Ojo", "Iris", "Pupila"):
            mesh = collection.objects[f"{prefix} {side}"].data
            for vertex in mesh.vertices:
                vertex.co.x += sign * .0016
                vertex.co.y += .0038
                vertex.co.z = center_z + (vertex.co.z - center_z) * .87
            mesh.update()
        for lid in ("superior", "inferior"):
            mesh = collection.objects[f"Párpado | pliegue {lid}.{side}"].data
            for vertex in mesh.vertices:
                vertex.co.x += sign * .0016
                vertex.co.y += .0032
                vertex.co.z = center_z + (vertex.co.z - center_z) * .82
            mesh.update()

        lid = collection.objects[f"Párpado superior {side}"]
        _reshape_curve(lid, lambda p: Vector((p.x + sign * .0016, p.y + .0032,
                                              center_z + (p.z - center_z) * .84)))
        lid.data.bevel_depth = .00115
        brow = collection.objects[f"Ceja {side}"]
        _reshape_curve(brow, lambda p: Vector((p.x + sign * .0018, p.y + .0010,
                                               p.z - .0020 * _falloff(abs(p.x), .030, .012))))
        brow.data.bevel_depth = .00155


def _gather_hair(collection):
    for hair in collection.objects:
        if not hair.name.startswith("Pelo |"):
            continue
        for vertex in hair.data.vertices:
            x, y, z = vertex.co
            gather = _falloff(z, 1.534, .040) * _falloff(y, .091, .035)
            vertex.co.x = x * (1 - .11 * gather)
            vertex.co.y = y - .0055 * gather
            vertex.co.z = z + .011 * gather
        hair.data.update()


def _front_surface(face, x, z):
    hit, location, _, _ = face.ray_cast(Vector((x, -.2, z)), Vector((0, 1, 0)))
    if not hit:
        raise RuntimeError(f"Chin strap missed the sculpt at x={x:.4f}, z={z:.4f}")
    return location.y


def _fit_chin_strap(face, collection):
    bpy.context.view_layer.update()
    face = face.evaluated_get(bpy.context.evaluated_depsgraph_get())
    left = [(.089, .018, 1.602), (.081, -.001, 1.583), (.067, -.021, 1.558)]
    for x, z in ((.050, 1.543), (.041, 1.534), (.028, 1.524), (.014, 1.516)):
        left.append((x, _front_surface(face, x, z) - .0010, z))
    center = (0, _front_surface(face, 0, 1.513) - .0010, 1.513)
    right = [(-x, y, z) for x, y, z in reversed(left)]
    strap_material = collection.objects["Casco | correa barbilla.L"].data.materials[0]
    for side in ("L", "R"):
        bpy.data.objects.remove(collection.objects[f"Casco | correa barbilla.{side}"], do_unlink=True)
    path = left + [center] + right
    profile = [(.0020, .0048) if abs(x) < .051 else (.0020, .0040) for x, _, _ in path]
    make_lofted_tube("Casco | barbuquejo ajustado", path, profile, strap_material,
                     collection, segments=8, up_hint=Vector((0, 0, 1)))

    x, y, z = left[4]
    for side, sign in (("L", 1), ("R", -1)):
        buckle = collection.objects[f"Casco | hebilla barbilla.{side}"]
        buckle.location += Vector((sign * (x - .062), y - .002 + .047, z - 1.537))


def _shape_helmet(collection):
    shell = collection.objects["Casco | carcasa moldeada"]
    for vertex in shell.data.vertices:
        x, y, z = vertex.co
        lower_edge = _falloff(z, 1.657, .016) * _falloff(y, -.082, .042)
        vertex.co.y -= .0035 * lower_edge
        vertex.co.x *= 1 - .025 * _falloff(z, 1.742, .037)
    shell.data.update()

    rim = collection.objects["Casco | canto inferior"]
    _reshape_curve(rim, lambda p: Vector((p.x, p.y - .0035 * _falloff(p.z, 1.657, .016)
                                         * _falloff(p.y, -.082, .042), p.z)))
    rim.data.bevel_depth = .0043
    for name in ("Casco | pestaña soporte", "Casco | inserto lateral", "Casco | inserto lateral.001"):
        collection.objects[name].location += Vector((0, -.0015, .0035))
    base = collection.objects["Casco | base soporte frontal"]
    make_beveled_box("Casco | bisagra de montura NVG", (0, -.109, 1.702),
                     (.034, .019, .015), base.data.materials[0], collection,
                     rot_deg=(10, 0, 0), bevel_width=.0025, segments=2)


def _tint_visor(lens):
    material = lens.data.materials[0]
    shader = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    # A lighter amber tint lets the eyes read at the gameplay camera distance.
    shader.inputs["Base Color"].default_value = (.145, .039, .020, 1)
    shader.inputs["Roughness"].default_value = .28
    shader.inputs["Transmission Weight"].default_value = .12
    shader.inputs["Alpha"].default_value = .53
    material.diffuse_color = (.34, .136, .074, .53)


def refine_portrait(body_collection, gear_collection):
    """Refine head anatomy and equipment in Ugeer's original metre coordinates."""
    face = body_collection.objects["Rostro | volumen primario"]
    neck = body_collection.objects["Cuello | trapecio, garganta y nuca"]
    _build_head_surface(face, neck)
    for obsolete in (neck, body_collection.objects["Labio | volumen superior"],
                     body_collection.objects["Labio | volumen inferior"],
                     body_collection.objects["Línea de labios"]):
        bpy.data.objects.remove(obsolete, do_unlink=True)
    _sculpt_face(face)
    _fit_eyes(body_collection)
    _gather_hair(body_collection)
    _fit_chin_strap(face, gear_collection)
    _shape_helmet(gear_collection)
    _tint_visor(gear_collection.objects["Visor | lente gruesa"])
