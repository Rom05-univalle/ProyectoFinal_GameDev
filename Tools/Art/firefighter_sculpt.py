"""Editable anatomy traced from the approved front, profile and back turnaround."""
import json
from math import asin, cos, exp, pi, sin

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from build_grenadier import make_lofted_tube


def reference_material(reference, name, roughness):
    """Retain fine colour variation while reducing the broad light gradient in the sheet."""
    photo = bpy.data.images.get("Bombero | pigmento de referencia")
    if photo is None:
        source = bpy.data.images.load(str(reference), check_existing=True)
        w, h = source.size
        pixels = np.empty(w * h * 4, dtype=np.float32)
        source.pixels.foreach_get(pixels)
        rgba = pixels.reshape(h, w, 4)
        luminance = rgba[:, :, :3] @ np.array((.2126, .7152, .0722), dtype=np.float32)
        radius = 15
        padded = np.pad(luminance, radius, mode="edge")
        table = np.pad(padded, ((1, 0), (1, 0))).cumsum(0, dtype="float64").cumsum(1)
        size = 2 * radius + 1
        broad = (table[size:, size:] - table[:-size, size:] -
                 table[size:, :-size] + table[:-size, :-size]) / size ** 2
        rgba[:, :, :3] *= np.clip((.09 / np.maximum(broad, .012)) ** .31, .67, 1.65)[:, :, None]
        photo = bpy.data.images.new("Bombero | pigmento de referencia", width=w, height=h)
        photo.pixels.foreach_set(np.clip(rgba, 0, 1).ravel())
        photo.pack()
    mat = bpy.data.materials.new(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (.13, .070, .045, 1)
    inputs = []
    for layer in ("FF_Frente", "FF_Espalda", "FF_Perfil"):
        uv = nodes.new("ShaderNodeUVMap")
        uv.uv_map = layer
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = photo
        links.new(uv.outputs[0], tex.inputs[0])
        inputs.append(tex.outputs[0])
    blend = nodes.new("ShaderNodeUVMap")
    blend.uv_map = "FF_Mezcla"
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(blend.outputs[0], split.inputs[0])
    for i in range(1, 3):
        mix = nodes.new("ShaderNodeMixRGB")
        links.new(split.outputs[i - 1], mix.inputs[0])
        links.new(inputs[i - 1], mix.inputs[1])
        links.new(inputs[i], mix.inputs[2])
        inputs[i] = mix.outputs[0]
    links.new(inputs[-1], bsdf.inputs["Base Color"])
    return mat


def interpolate(rows, height):
    for lower, upper in zip(rows, rows[1:]):
        if height <= upper[0]:
            t = max(0, (height - lower[0]) / (upper[0] - lower[0]))
            return tuple(a + t * (b - a) for a, b in zip(lower[1:], upper[1:]))
    return rows[-1][1:]


def ease(start, end, value):
    t = max(0, min(1, (value - start) / (end - start)))
    return t * t * (3 - 2 * t)


def oval_mesh(label, collection, material, rows, segments, sample):
    verts, projected, faces = [], [], []
    for level in rows:
        for i in range(segments):
            position, front, rear, side, mix = sample(level, i * 2 * pi / segments)
            verts.append(position)
            projected.append([(x / 1568, 1 - y / 1003) for x, y in (front, rear, side)] + [mix])
    for j in range(len(rows) - 1):
        for i in range(segments):
            a = j * segments + i
            b = j * segments + (i + 1) % segments
            faces.append((b, a, a + segments, b + segments))
    for offset, reverse in ((0, False), ((len(rows) - 1) * segments, True)):
        idx = len(verts)
        pts = verts[offset:offset + segments]
        verts.append(tuple(sum(p[k] for p in pts) / segments for k in range(3)))
        projected.append(projected[offset])
        for i in range(segments):
            face = (idx, offset + i, offset + (i + 1) % segments)
            faces.append(face[::-1] if reverse else face)
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    for poly in mesh.polygons:
        poly.use_smooth = True
    for k, layer in enumerate(("FF_Frente", "FF_Espalda", "FF_Perfil", "FF_Mezcla")):
        uv = mesh.uv_layers.new(name=layer)
        for loop in mesh.loops:
            uv.data[loop.index].uv = projected[loop.vertex_index][k]
    obj = bpy.data.objects.new(label, mesh)
    collection.objects.link(obj)
    return obj


# Scan-line landmarks in the author's profile. The third column excludes the
# projecting nose, lips and chin, which have distinct widths in the frontal view.
CRANIUM = (
    (22, 3, 654, 646), (25, 14, 672, 636), (33, 25, 689, 624),
    (44, 32, 701, 616), (57, 36, 707, 610), (68, 37, 708, 609),
    (76, 37, 707, 610), (82, 37, 703, 612), (88, 38, 705, 616),
    (96, 37, 707, 619), (103, 35, 706, 622), (111, 34, 708, 623),
    (119, 33, 706, 624), (128, 32, 707, 624), (135, 32, 711, 624),
    (138, 32, 708, 623), (140, 33, 698, 622), (143, 34, 690, 621),
    (149, 35, 686, 620), (157, 37, 684, 619), (166, 40, 686, 616),
    (177, 43, 689, 615), (185, 44, 690, 615), (195, 42, 690, 618),
)


def head_surface(row, a):
    width, front, back = interpolate(CRANIUM, row)
    u, v = sin(a), cos(a)
    x = width * u
    if row > 112:
        # The jaw tapers at the front while the nape continues into trapezius.
        x *= 1 - .27 * exp(-((row - 137) / 9) ** 2) * max(v, 0) ** 2
    depth = (front + back) / 2 + (front - back) / 2 * abs(v) ** .78 * (1 if v >= 0 else -1)

    def bump(cx, cy, sx, sy):
        return exp(-((abs(x) - cx) / sx) ** 2 - ((row - cy) / sy) ** 2)

    if v > 0:
        depth += v * (12 * bump(0, 87, 4, 14) + 14 * bump(0, 96, 6, 5) +
                      6 * bump(7, 98, 3, 3) + 3 * bump(11, 74, 8, 3) -
                      6 * bump(16, 82, 8, 4) + 3 * bump(23, 91, 8, 6) +
                      3 * bump(4, 112, 10, 2.2) + 4 * bump(2, 118, 10, 2.7) +
                      4 * bump(0, 132, 12, 6))
    # Helix, concha and lobe are continuous with the side of the skull.
    ear = exp(-((depth - 658) / 9) ** 2 - ((row - 87) / 13) ** 2)
    concha = exp(-((depth - 657) / 4) ** 2 - ((row - 85) / 6) ** 2)
    x += (1 if u > 0 else -1) * abs(u) ** 6 * (7.5 * ear - 3.0 * concha)
    scale = .00198
    pos = (x * scale, (663 - depth) * scale, 1.864 - (row - 20) * scale)
    front_row = min(row, 160)
    rear_row = min(row, 136)
    return (pos, (264 + max(-29, min(29, x)) if row > 149 else 264 + x * .985, front_row),
            (1112 - max(-27, min(27, x)) if row > 139 else 1112 - x * .98, rear_row),
            (max(631, min(680, depth)) if row > 141 else depth, min(row, 135)),
            (ease(.12, -.12, v), 1 - ease(.32, .72, abs(v))))


def make_head(collection, skin):
    rows = sorted(set([r[0] for r in CRANIUM] + list(range(24, 182, 3))))
    return oval_mesh("Rostro | Bombero", collection, skin, rows, 56, head_surface)


# Rest torso is tucked into the belt. Coordinates trace the change in chest
# depth independently from the frontal silhouette and the loose hem.
SHIRT = (
    (148, .084, .080, .100, 1.564), (155, .125, .083, .100, 1.547),
    (167, .177, .095, .102, 1.525), (180, .203, .103, .106, 1.498),
    (196, .216, .116, .117, 1.464), (222, .213, .128, .125, 1.414),
    (250, .197, .137, .129, 1.365), (275, .181, .130, .119, 1.317),
    (300, .163, .115, .112, 1.270), (330, .151, .108, .103, 1.204),
    (360, .153, .111, .108, 1.134), (378, .162, .116, .113, 1.096),
    (390, .159, .113, .109, 1.071), (398, .151, .106, .107, 1.053),
)


def shirt_surface(row, a):
    width, front, back, z = interpolate(SHIRT, row)
    u, v = sin(a), cos(a)
    x = width * u
    folds = ease(267, 382, row) * (.0035 * sin(row * .28 + 4 * u)
                                   + .002 * sin(row * .48 - 6 * u))
    chest = .012 * exp(-((abs(u) - .46) / .30) ** 2 - ((row - 235) / 28) ** 2)
    y = -(front + chest + folds) * v ** .76 if v > 0 else (back + folds) * abs(v) ** .84
    z += .008 * sin(a * 3 + .2) * ease(300, 390, row)
    z -= .016 * max(0, v) ** 2 * (1 - ease(148, 175, row))
    # The plain half of the shirt supplies cloth below the physical suspender.
    xref = 264 - abs(u) * min(85, width * 470) * .91
    xrear = 1112 + abs(u) * min(85, width * 470) * .90
    texrow = 174 + (row - 148) * .55 if row < 206 else row
    return ((x, y, z), (xref, texrow), (xrear, max(row, 147)), (xref, texrow),
            (ease(.12, -.12, v), 0))


def make_shirt(collection, cotton):
    rows = sorted(set([r[0] for r in SHIRT] + list(range(150, 397, 4))))
    return oval_mesh("Camiseta | torso azul", collection, cotton, rows, 40, shirt_surface)


def crew_collar(collection, mat):
    def sample(row, angle):
        pos, front, back, side, mix = shirt_surface(row, angle)
        x, y, z = pos
        ridge = .0025 * sin(pi * (row - 148) / 4)
        return ((x + sin(angle) * ridge, y - cos(angle) * ridge, z + .0015),
                front, back, side, mix)
    return oval_mesh("Camiseta | cuello de canalé", collection, mat, (148, 149, 150, 151, 152), 40, sample)


def make_arm(collection, rig, suffix, skin, cloth):
    side = "Left" if suffix == "L" else "Right"
    sign = 1 if suffix == "L" else -1
    shoulder, elbow, wrist = [rig.matrix_world @ rig.data.bones[side + n].head_local
                               for n in ("UpperArm", "LowerArm", "Hand")]
    # Width and depth change independently at deltoid insertion, biceps belly,
    # olecranon, brachioradialis and the two styloid processes.
    stations = ((-.19, .024, .035), (-.12, .051, .066), (.0, .068, .078),
                (.17, .074, .081), (.34, .062, .072), (.52, .057, .073),
                (.66, .058, .075), (.82, .049, .062), (.96, .041, .048),
                (1.04, .046, .049), (1.20, .054, .052), (1.38, .050, .047),
                (1.62, .040, .037), (1.85, .029, .030), (2.02, .026, .026))
    upper = elbow - shoulder
    forearm = wrist - elbow

    def sample(t, a, sleeve):
        w, d = interpolate(stations, t)
        axis = upper.normalized().lerp(forearm.normalized(), ease(.85, 1.15, t)).normalized()
        outside = Vector((-axis.z * sign, 0, axis.x * sign)).normalized()
        center = shoulder + upper * t if t <= 1 else elbow + forearm * (t - 1)
        u, v = sin(a), cos(a)
        if sleeve:
            hem = exp(-((t - .53) / .027) ** 2)
            w += .0055 + .002 * hem
            d += .0055 + .002 * hem
        biceps = .010 * exp(-((t - .65) / .24) ** 2) * max(v, 0) ** 2
        triceps = .008 * exp(-((t - .55) / .29) ** 2) * min(v, 0) ** 2
        p = center + outside * (w * u) + Vector((0, -(d + biceps + triceps) * v, 0))
        row = 212 + t * 112 if t < 1 else 324 + (t - 1) * 127
        if sleeve:
            row = min(264, max(203, row))
        else:
            row = max(278, row)
        x, rx = interpolate(((203, 165, 16), (230, 155, 19), (264, 147, 21),
                             (278, 145, 18), (307, 132, 17), (325, 120, 19),
                             (354, 109, 21), (390, 94, 17), (453, 66, 11)), row)
        return (tuple(p), (x - u * rx * .73, row),
                (848 + x - u * rx * .69, row),
                (x - u * rx * .73, row), (ease(.25, -.25, v), 0))

    for sleeve, label, rows, mat in (
        (False, "Brazo", [.47 + i * 1.55 / 40 for i in range(41)], skin),
        (True, "Camiseta | manga", [-.19 + i * .72 / 24 for i in range(25)] + [.54, .55], cloth),
    ):
        oval_mesh(label + "." + suffix, collection, mat, rows, 24,
                  lambda t, a: sample(t, a, sleeve))


def make_hand(collection, rig, suffix, skin):
    side = "Left" if suffix == "L" else "Right"
    chains = {}
    for finger in ("Index", "Middle", "Ring", "Little", "Thumb"):
        chain = [rig.data.bones[side + finger + joint] for joint in ("Proximal", "Intermediate", "Distal")]
        chains[finger] = [rig.matrix_world @ b.head_local for b in chain] + [rig.matrix_world @ chain[-1].tail_local]
    wrist = rig.matrix_world @ rig.data.bones[side + "Hand"].head_local
    knuckles = (chains["Index"][0] + chains["Little"][0]) / 2
    span = chains["Little"][0] - chains["Index"][0]
    width = span.normalized()
    palm_axis = (knuckles - wrist).normalized()
    normal = palm_axis.cross(width).normalized()
    path = [wrist.lerp(knuckles, t) for t in (-.18, .03, .23, .49, .76, 1, 1.11)]
    half = span.length * .5
    sizes = ((.022, .018), (.025, .020), (.030, .018), (half + .006, .016),
             (half + .008, .013), (half + .006, .011), (half + .001, .009))
    make_lofted_tube("Palma." + suffix, path, sizes, skin, collection, segments=18, up_hint=normal)
    for finger, joints in chains.items():
        path = []
        radii = []
        radius = {"Index": .0084, "Middle": .0086, "Ring": .0077,
                  "Little": .0064, "Thumb": .0105}[finger]
        for j, (start, end) in enumerate(zip(joints, joints[1:])):
            for t, factor in ((0, 1), (.32, .89), (.76, .83)):
                path.append(start.lerp(end, t))
                r = radius * factor * (1 - .125 * j)
                radii.append((r, .89 * r))
        path.append(joints[-1])
        radii.append((radius * .40, radius * .35))
        make_lofted_tube(f"Dedo | {finger}.{suffix}", path, radii, skin, collection,
                         segments=10, up_hint=normal)


def refit_hand_bones(rig):
    """Match the workman's palm breadth without moving wrists or the forearm chain."""
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        for side in ("Left", "Right"):
            bones = rig.data.edit_bones
            wrist = bones[side + "Hand"].head.copy()
            knuckles = (bones[side + "IndexProximal"].head + bones[side + "LittleProximal"].head) / 2
            longitudinal = (knuckles - wrist).normalized()
            across = bones[side + "LittleProximal"].head - bones[side + "IndexProximal"].head
            across = (across - longitudinal * longitudinal.dot(across)).normalized()
            fingers = [b for b in bones if b.name.startswith(tuple(side + f for f in
                       ("Index", "Middle", "Ring", "Little", "Thumb", "Hand")))]
            old = [(b.name, b.head.copy(), b.tail.copy()) for b in fingers]
            def fit(pos):
                delta = pos - wrist
                return pos + across * (.52 * delta.dot(across)) + longitudinal * (.13 * delta.dot(longitudinal))
            for name, head, tail in old:
                bones[name].head, bones[name].tail = fit(head), fit(tail)
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")


def sculpt_trousers(obj, cloth):
    """Give the continuous pelvis/leg mesh a loose workwear fit and compressed cuffs."""
    obj.data.materials.clear()
    obj.data.materials.append(cloth)
    inverse = obj.matrix_world.inverted()
    landmarks = ((.166, 876, 168, 31), (.24, 837, 171, 37), (.38, 766, 177, 38),
                 (.53, 694, 181, 36), (.61, 647, 188, 39), (.74, 583, 191, 42),
                 (.86, 517, 201, 43), (.97, 460, 208, 39), (1.12, 421, 215, 35))
    layers = [obj.data.uv_layers.new(name=n) for n in ("FF_Frente", "FF_Espalda", "FF_Perfil", "FF_Mezcla")]
    coords = []
    for vert in obj.data.vertices:
        p = obj.matrix_world @ vert.co
        side = 1 if p.x >= 0 else -1
        cx = side * (.178 - .065 * ease(.25, 1.01, p.z))
        dx, dy = p.x - cx, p.y - .024
        angle = np.arctan2(dx, -dy)
        amplitude = (1 - ease(.28, .94, p.z)) * (.010 + .012 * exp(-((p.z - .28) / .17) ** 2))
        fold = amplitude * (.42 + .58 * sin(71 * p.z + 2.6 * sin(angle) + .6 * side))
        fold += .007 * exp(-((p.z - .60) / .105) ** 2) * sin(75 * p.z - 1.7 * cos(angle))
        p.x += sin(angle) * fold
        p.y -= cos(angle) * fold
        p.z -= .024 * (1 - ease(.17, .24, p.z))
        vert.co = inverse @ p
        row, ref_x, half = interpolate(landmarks, p.z)
        x = ref_x + side * sin(angle) * half * .80
        if row < 515:
            # Sample plain fabric above the crotch, inside the diagonal thigh straps.
            x = 263 + (x - ref_x) * .5
            row = 443 + (row - 421) * .44
        v = cos(angle)
        coords.append(((x / 1568, 1 - row / 1003), ((848 + x) / 1568, 1 - row / 1003),
                       (x / 1568, 1 - row / 1003), (ease(.18, -.18, v), 0)))
    for loop in obj.data.loops:
        for i, layer in enumerate(layers):
            layer.data[loop.index].uv = coords[loop.vertex_index][i]
    obj.data.update()


def thigh_pocket(collection, trousers, side, cloth):
    """Trace the thigh surface so the bellows and flap bend with the garment."""
    sign = 1 if side == "L" else -1
    inverse = trousers.matrix_world.inverted()

    def trace(y, z):
        hit, loc, _, _ = trousers.ray_cast(inverse @ Vector((sign, y, z)),
                                            inverse.to_3x3() @ Vector((-sign, 0, 0)))
        return (trousers.matrix_world @ loc).x if hit else sign * .197

    for label, z_top, z_bottom, depth in (("bolsillo cargo", .877, .701, .026),
                                           ("solapa cargo", .890, .839, .034)):
        verts, faces = [], []
        for back in (False, True):
            for j in range(7):
                v = j / 6
                for i in range(9):
                    u = i / 4 - 1
                    y = .012 + u * (.052 - .008 * v)
                    z = z_top + (z_bottom - z_top) * v + .012 * u * u * v
                    lift = -.006 if back else .002 + depth * (.24 + .76 * (1 - u * u)) * (.7 + .3 * sin(v * pi))
                    if not back and label.startswith("bolsillo"):
                        lift -= .008 * exp(-((abs(u) - .49) / .13) ** 2) * sin(v * pi)
                    verts.append((trace(y, z) + sign * lift, y, z))
        for j in range(6):
            for i in range(8):
                k = j * 9 + i
                quad = (k, k + 1, k + 10, k + 9)
                faces.extend((quad, tuple(p + 63 for p in reversed(quad))))
        edge = list(range(9)) + list(range(17, 63, 9)) + list(range(61, 53, -1)) + list(range(45, 0, -9))
        for i, k in enumerate(edge):
            next_k = edge[(i + 1) % len(edge)]
            faces.append((next_k, k, k + 63, next_k + 63))
        name = "Pantalón | " + label + "." + side
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(cloth)
        for face in mesh.polygons:
            face.use_smooth = True
        collection.objects.link(bpy.data.objects.new(name, mesh))


def render_portraits(body, directory, axe=None):
    """Render the joined rest mesh in an isolated studio, including its material graph."""
    studio = bpy.data.scenes.new("Revisión de escultura")
    studio.collection.objects.link(body)
    rig = body.parent
    studio.collection.objects.link(rig)
    if axe:
        studio.collection.objects.link(axe)
        axe.hide_render = True
    studio.world = bpy.data.worlds.new("Luz de estudio")
    studio.world.color = (.25, .25, .25)
    studio.render.engine = "CYCLES"
    studio.cycles.samples = 16
    studio.cycles.use_denoising = True
    studio.render.resolution_x, studio.render.resolution_y = 480, 580
    studio.render.resolution_percentage = 100
    data = bpy.data.cameras.new("Cámara de revisión")
    camera = bpy.data.objects.new(data.name, data)
    studio.collection.objects.link(camera)
    data.type = "ORTHO"
    studio.camera = camera
    for loc, power, size in (((-2, -3, 3.6), 250, 2), ((2, -1.5, 2.5), 170, 2.5),
                             ((1, 2.2, 3), 280, 1.8)):
        lamp = bpy.data.lights.new("Luz de área", "AREA")
        obj = bpy.data.objects.new(lamp.name, lamp)
        studio.collection.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector((0, 0, 1.2)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        lamp.energy, lamp.shape, lamp.size = power, "DISK", size
    for label, target, offset, scale in (
        ("rostro", (0, 0, 1.68), (.35, -1, .025), .49),
        ("nuca", (0, 0, 1.68), (.75, 1, .04), .49),
        ("uniforme", (0, 0, .95), (.22, -1, .025), 2.04),
    ):
        camera.location = Vector(target) + Vector(offset)
        camera.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
        data.ortho_scale = scale
        studio.render.filepath = str(directory / (label + ".png"))
        bpy.ops.render.render(write_still=True, scene=studio.name)

    def point_bone(name, direction):
        bone = rig.pose.bones[name]
        at = bone.head.copy()
        vector = rig.matrix_world.to_3x3().inverted() @ Vector(direction)
        turn = (bone.tail - at).rotation_difference(vector)
        bone.matrix = Matrix.Translation(at) @ turn.to_matrix().to_4x4() @ Matrix.Translation(-at) @ bone.matrix
        bpy.context.view_layer.update()

    previous_pose = rig.data.pose_position
    basis = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
    original_location = rig.location.copy()
    rig.data.pose_position = "POSE"
    for pose in ("brazos-abajo", "agachado", "agarre"):
        rig.location = original_location
        for b in rig.pose.bones:
            b.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        for side, sign in (("Left", 1), ("Right", -1)):
            if pose == "agachado":
                point_bone(side + "UpperLeg", (sign * .13, -.74, -.55))
                point_bone(side + "LowerLeg", (sign * .06, .70, -.69))
                point_bone(side + "Foot", (0, -.85, -.43))
            raised = pose == "agarre"
            point_bone(side + "UpperArm", (sign * .23, -.44 if raised else .02, -.85))
            vertical = .86 if side == "Left" else -.28
            point_bone(side + "LowerArm", (-sign * .51 if raised else sign * .05,
                                           -.72 if raised else -.18, vertical if raised else -.95))
        if pose == "agachado":
            posed = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            rig.location.z -= min((posed.matrix_world @ v.co).z for v in posed.data.vertices)
            bpy.context.view_layer.update()
        if axe:
            axe.hide_render = pose != "agarre"
            if pose == "agarre":
                def joint(name):
                    return rig.matrix_world @ rig.pose.bones[name].head
                axis = (joint("LeftMiddleProximal") - joint("RightMiddleProximal")).normalized()
                centers = {}
                for side in ("Left", "Right"):
                    bone = rig.pose.bones[side + "Hand"]
                    across = (joint(side + "LittleProximal") - joint(side + "IndexProximal")).normalized()
                    fingers = joint(side + "MiddleProximal") - joint(side + "Hand")
                    fingers = (fingers - across * across.dot(fingers)).normalized()
                    target_across = axis if across.dot(axis) > 0 else -axis
                    target_fingers = (fingers - axis * axis.dot(fingers)).normalized()
                    old = Matrix((across, fingers, across.cross(fingers))).transposed()
                    new = Matrix((target_across, target_fingers, target_across.cross(target_fingers))).transposed()
                    turn = (new @ old.transposed()).to_4x4()
                    wrist = joint(side + "Hand")
                    world = Matrix.Translation(wrist) @ turn @ Matrix.Translation(-wrist)
                    bone.matrix = rig.matrix_world.inverted() @ world @ rig.matrix_world @ bone.matrix
                    bpy.context.view_layer.update()
                    palm = target_across.cross(target_fingers) * (1 if side == "Left" else -1)
                    centers[side] = joint(side + "MiddleProximal") + palm * .026
                rp = centers["Right"]
                axis = (centers["Left"] - rp).normalized()
                # Solve the arm to the yellow handle. Hand spacing must not move
                # the support contact toward the head of the axe.
                upper = joint("LeftUpperArm")
                elbow = joint("LeftLowerArm")
                hand = rig.pose.bones["LeftHand"]
                wrist = joint("LeftHand")
                wrist_rotation = hand.matrix.to_quaternion()
                target = wrist + rp + axis * .275 - centers["Left"]
                direction = (target - upper).normalized()
                a, b = (elbow - upper).length, (wrist - elbow).length
                span = min(a + b - .0001, max(abs(a-b) + .0001, (target - upper).length))
                along = (a*a - b*b + span*span) / (2*span)
                pole = elbow - upper
                pole = (pole - direction * pole.dot(direction)).normalized()
                new_elbow = upper + direction * along + pole * max(0, a*a-along*along)**.5
                point_bone("LeftUpperArm", new_elbow - upper)
                point_bone("LeftLowerArm", target - joint("LeftLowerArm"))
                hand.matrix = Matrix.LocRotScale(hand.head, wrist_rotation, hand.matrix.to_scale())
                bpy.context.view_layer.update()
                blade = Vector((0, -1, 0))
                blade = (blade - axis * blade.dot(axis)).normalized()
                axe.rotation_euler = Matrix((axis.cross(blade), -blade, axis)).transposed().to_euler()
                axe.location = rp + axis * .21
                for side in ("Left", "Right"):
                    for finger in ("Index", "Middle", "Ring", "Little", "Thumb"):
                        winding = None
                        for segment in ("Proximal", "Intermediate", "Distal"):
                            bone = rig.pose.bones[side + finger + segment]
                            begin = rig.matrix_world @ bone.head
                            end = rig.matrix_world @ bone.tail
                            line = rp + axis * (begin - rp).dot(axis)
                            radial = (begin - line).normalized()
                            if winding is None:
                                winding = 1 if axis.cross(radial).dot(end - begin) > 0 else -1
                            radius = .025 if side == "Right" else .021
                            angle = winding * 2 * asin(min(.96, (end - begin).length / (2 * radius)))
                            target = line + Quaternion(axis, angle) @ radial * radius
                            point_bone(bone.name, target - begin)
                bpy.context.view_layer.update()
                to_prop = axe.matrix_world.inverted()
                measures = {}
                for side in ("Left", "Right"):
                    measures[side] = {}
                    for finger in ("Thumb", "Index", "Middle", "Ring", "Little"):
                        b = rig.pose.bones[side + finger + "Proximal"]
                        p = to_prop @ (rig.matrix_world @ b.head)
                        measures[side][finger] = {"shaft_z_m": round(p.z, 4),
                                                  "axis_distance_m": round((p.x*p.x + p.y*p.y)**.5, 4)}
                (directory / "agarre.json").write_text(json.dumps(measures, indent=2) + "\n", encoding="utf-8")
        camera.location = Vector((1.05, -2.4, 1.22))
        camera.rotation_euler = (Vector((0, 0, 1.02)) - camera.location).to_track_quat("-Z", "Y").to_euler()
        data.ortho_scale = 2.02
        studio.render.filepath = str(directory / (pose + ".png"))
        bpy.ops.render.render(write_still=True, scene=studio.name)
        if pose == "agarre":
            for hand_side in ("Left", "Right"):
                anchor = rig.matrix_world @ rig.pose.bones[hand_side + "MiddleProximal"].head
                offset = Vector((.25 if hand_side == "Left" else -.25, -.65, .24))
                camera.location = anchor + offset
                camera.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
                data.ortho_scale = .26
                studio.render.filepath = str(directory / ("agarre-" + hand_side + ".png"))
                bpy.ops.render.render(write_still=True, scene=studio.name)
    for b in rig.pose.bones:
        b.matrix_basis = basis[b.name]
    rig.location = original_location
    rig.data.pose_position = previous_pose
    bpy.context.view_layer.update()
    helpers = [obj for obj in studio.objects if obj.type in {"LIGHT", "CAMERA"}]
    world = studio.world
    bpy.data.scenes.remove(studio)
    for obj in helpers:
        payload = obj.data
        bpy.data.objects.remove(obj)
        if isinstance(payload, bpy.types.Light):
            bpy.data.lights.remove(payload)
        else:
            bpy.data.cameras.remove(payload)
    bpy.data.worlds.remove(world)
