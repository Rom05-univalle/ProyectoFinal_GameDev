"""Build sculpted high-top coyote combat boots in meters around Ugeer's foot pivots.

Matches Ugeer_Turnaround_Ortho.jpg and Ugeer_Back3Q_Gear.jpg:
feminine proportioned matte coyote suede & Cordura high-top combat boots with deep
lugged earth-rubber outsole resting at Z = 0.0000 m, defined heel block and arch shank,
reinforced stitched suede toe cap, heel counter, rear heel backstay strap, padded collar,
bellows tongue, 8 pairs of gunmetal eyelets/speed-hooks and real criss-cross coyote laces.
"""
from math import cos, exp, pi, sin

import bmesh
import bpy
from mathutils import Vector


# Stations tracing Ugeer's feminine high-top combat boot last from welt (0.028 m) to collar (0.244 m).
# Foot length ~0.245 m (-0.168 .. +0.077 m + sole dilation), narrower feminine forefoot & heel.
# (z, half_width, front_y, back_y, superellipse_power)
UGEER_BOOT_LAST = (
    (0.028, 0.049, -0.166, 0.077, 0.75),
    (0.036, 0.052, -0.170, 0.079, 0.73),
    (0.046, 0.051, -0.167, 0.078, 0.73),
    (0.058, 0.048, -0.157, 0.076, 0.76),
    (0.070, 0.046, -0.136, 0.074, 0.80),
    (0.082, 0.044, -0.108, 0.072, 0.84),
    (0.096, 0.043, -0.082, 0.070, 0.87),
    (0.114, 0.042, -0.064, 0.069, 0.90),
    (0.136, 0.042, -0.050, 0.069, 0.91),
    (0.162, 0.043, -0.042, 0.070, 0.92),
    (0.190, 0.045, -0.039, 0.072, 0.93),
    (0.216, 0.048, -0.038, 0.075, 0.94),
    (0.232, 0.049, -0.038, 0.076, 0.95),
    (0.244, 0.046, -0.035, 0.074, 0.95),
)


def _create_closed_mesh(
    name: str,
    bm: bmesh.types.BMesh,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    smooth: bool = True,
) -> bpy.types.Object:
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def _loft_tube(
    name: str,
    centers: list,
    radii_xy: list,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    segments: int = 8,
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = []
    n = len(centers)
    up_hint = Vector((0.0, 1.0, 0.0))
    for i in range(n):
        c = Vector(centers[i])
        if i == 0:
            tangent = (Vector(centers[1]) - c).normalized()
        elif i == n - 1:
            tangent = (c - Vector(centers[i - 1])).normalized()
        else:
            tangent = (Vector(centers[i + 1]) - Vector(centers[i - 1])).normalized()
        side = tangent.cross(up_hint)
        if side.length < 1e-4:
            side = tangent.cross(Vector((1.0, 0.0, 0.0)))
        side.normalize()
        up = side.cross(tangent).normalized()
        rx, ry = radii_xy[i]
        ring = []
        for s in range(segments):
            ang = 2.0 * pi * s / segments
            ring.append(bm.verts.new(c + side * (cos(ang) * rx) + up * (sin(ang) * ry)))
        rings.append(ring)

    for r in range(n - 1):
        r0, r1 = rings[r], rings[r + 1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    v0 = bm.verts.new(sum((v.co for v in rings[0]), Vector()) / segments)
    for s in range(segments):
        sn = (s + 1) % segments
        bm.faces.new((rings[0][sn], rings[0][s], v0))

    v1 = bm.verts.new(sum((v.co for v in rings[-1]), Vector()) / segments)
    for s in range(segments):
        sn = (s + 1) % segments
        bm.faces.new((rings[-1][s], rings[-1][sn], v1))

    return _create_closed_mesh(name, bm, mat, collection, smooth=True)


def build_ugeer_boot(
    collection: bpy.types.Collection,
    side: str,
    ankle_x: float,
    suede_mat: bpy.types.Material,
    cordura_mat: bpy.types.Material,
    rubber_mat: bpy.types.Material,
    laces_mat: bpy.types.Material,
    eyelets_mat: bpy.types.Material,
) -> list:
    """Build all watertight sculpted parts of one high-top coyote combat boot."""
    sign = 1.0 if side == "L" else -1.0
    created = []

    def pt(x: float, y: float, z: float) -> Vector:
        return Vector((ankle_x + sign * x, y, z))

    def nm(label: str) -> str:
        return f"Bota | {label}.{side}"

    def surface(z: float, angle: float, offset: float = 0.0) -> Vector:
        width, front, back, power = UGEER_BOOT_LAST[-1][1:]
        for a, b in zip(UGEER_BOOT_LAST, UGEER_BOOT_LAST[1:]):
            if z <= b[0]:
                t = max(0.0, min(1.0, (z - a[0]) / (b[0] - a[0])))
                width, front, back, power = [a[j] + t * (b[j] - a[j]) for j in range(1, 5)]
                break
        u, v = sin(angle), cos(angle)
        y = (back + front) * 0.5 - (back - front) * 0.5 * (abs(v) ** power) * (1.0 if v >= 0.0 else -1.0)
        width *= 0.82 + 0.19 * exp(-((y + 0.095) / 0.070) ** 2)
        # Subtle feminine ankle taper & shaft contour
        width *= 1.0 - 0.070 * exp(-((z - 0.130) / 0.036) ** 2)
        x = width * (abs(u) ** power) * (1.0 if u >= 0.0 else -1.0)
        # Anatomical medial toe line
        x -= 0.0046 * exp(-((y + 0.136) / 0.054) ** 2)
        return pt(x + u * offset, y - v * offset, z)

    def shell(label: str, rings: list, mat: bpy.types.Material, smooth: bool = True) -> bpy.types.Object:
        bm = bmesh.new()
        loops = [[bm.verts.new(p) for p in ring] for ring in rings]
        count = len(loops[0])
        for lower, upper in zip(loops, loops[1:]):
            for i in range(count):
                j = (i + 1) % count
                bm.faces.new((lower[i], lower[j], upper[j], upper[i]))
        for ring in (loops[0], loops[-1]):
            center = bm.verts.new(sum((v.co for v in ring), Vector()) / count)
            for i in range(count):
                bm.faces.new((ring[i - 1], ring[i], center))
        obj = _create_closed_mesh(nm(label), bm, mat, collection, smooth=smooth)
        created.append(obj)
        return obj

    angles = [2.0 * pi * i / 30 for i in range(30)]

    # 1. Main matte coyote suede lower vamp & tall Cordura upper shaft
    upper_obj = shell("caña y empeine", [[surface(row[0], a) for a in angles] for row in UGEER_BOOT_LAST], suede_mat, smooth=True)
    upper_obj.data.materials.append(cordura_mat)
    for poly in upper_obj.data.polygons:
        if 0.114 < poly.center.z < 0.222:
            poly.material_index = 1

    # Stitched suede ankle seam welt bridging suede vamp to Cordura shaft
    shell(
        "costura tobillo",
        [[surface(z, a, d) for a in angles] for z, d in ((0.110, -0.001), (0.113, 0.0017), (0.118, 0.0017), (0.121, -0.001))],
        suede_mat,
        smooth=True,
    )

    # 2. Padded suede collar rim at top of tall shaft
    shell(
        "cuello acolchado",
        [[surface(z, a, d) for a in angles] for z, d in ((0.220, -0.001), (0.226, 0.0026), (0.236, 0.0033), (0.243, 0.0004))],
        suede_mat,
        smooth=True,
    )

    # 3. Sculpted storm welt & midsole with arch rise and subtle toe spring
    def arch(y: float) -> float:
        return 0.0125 * exp(-((y - 0.002) / 0.032) ** 2) + 0.010 * max(0.0, (-y - 0.128) / 0.050) ** 2

    sole_rings = []
    for z, dilation, arch_w in (
        (0.009, 0.0022, 1.0),
        (0.012, 0.0048, 1.0),
        (0.021, 0.0050, 0.65),
        (0.028, 0.0052, 0.40),
        (0.034, 0.0046, 0.25),
        (0.036, 0.0007, 0.20),
    ):
        ring = []
        for a in angles:
            p = surface(0.036, a, dilation)
            p.z = z + arch_w * arch(p.y)
            ring.append(p)
        sole_rings.append(ring)
    shell("piso y vira", sole_rings, rubber_mat, smooth=True)

    # 4. Separate solid heel block defining true tactical boot arch notch
    heel_poly = (
        (-0.033, 0.014), (-0.040, 0.024), (-0.039, 0.056), (-0.033, 0.072), (-0.021, 0.080),
        (0.020, 0.080), (0.032, 0.072), (0.038, 0.057), (0.039, 0.024), (0.031, 0.014),
    )
    shell(
        "bloque de tacón",
        [[pt(x * sc, y, h) for x, y in heel_poly] for h, sc in ((0.005, 0.96), (0.0085, 1.0), (0.020, 0.99))],
        rubber_mat,
        smooth=False,
    )

    # 5. Deep opposing chevron tread lugs across forefoot & heel (exact Z = 0.0000 m floor plane)
    lug_rows = (
        (-0.152, 0.024), (-0.132, 0.039), (-0.110, 0.045),
        (-0.088, 0.046), (-0.066, 0.044), (-0.044, 0.040),
        (0.027, 0.038), (0.047, 0.038), (0.066, 0.031),
    )
    for idx, (y_pos, w_lug) in enumerate(lug_rows):
        for k in (-1, 1):
            outline = (
                (0.0035, -0.0058), (0.0135, -0.0092), (w_lug, -0.0026),
                (w_lug, 0.0058), (w_lug - 0.006, 0.0074), (0.0035, 0.0018),
            )
            rings = []
            for h, sc in ((0.0, 0.91), (0.0022, 1.0), (0.0135 + arch(y_pos), 1.0)):
                rings.append([
                    pt(k * (0.019 + (x - 0.019) * sc), y_pos + dy * sc, h + (0.0028 if idx == 0 else 0.0))
                    for x, dy in outline
                ])
            shell(f"taco {idx + 1}-{k}", rings, rubber_mat, smooth=False)

    # 6. Stitched suede overlays: reinforced toe cap, heel counter, rear backstay, bellows tongue, eyestays
    def overlay_panel(
        label: str,
        z_rows: tuple,
        half_angles: tuple,
        mat: bpy.types.Material,
        offset: float,
        center_angle: float = 0.0,
    ):
        rings = []
        for z, spread in zip(z_rows, half_angles):
            a_row = [center_angle + spread * i / 5.0 for i in range(-5, 6)]
            lift = Vector((0.0, 0.0, 0.0013))
            rings.append(
                [surface(z, a, offset) + lift for a in a_row]
                + [surface(z + 0.0004, a, -0.0020) for a in reversed(a_row)]
            )
        shell(label, rings, mat, smooth=True)

    overlay_panel("puntera reforzada", (0.035, 0.044, 0.055, 0.066, 0.072), (1.44, 1.36, 1.24, 1.02, 0.76), suede_mat, 0.0024)
    overlay_panel("contrafuerte talón", (0.034, 0.058, 0.088, 0.115, 0.130), (1.08, 1.04, 0.94, 0.76, 0.56), suede_mat, 0.0023, center_angle=pi)
    overlay_panel("tira trasera", (0.124, 0.155, 0.190, 0.222, 0.236), (0.28, 0.26, 0.25, 0.25, 0.24), suede_mat, 0.0025, center_angle=pi)
    overlay_panel(
        "lengüeta",
        (0.074, 0.090, 0.112, 0.136, 0.162, 0.188, 0.214, 0.228),
        (0.44, 0.46, 0.47, 0.48, 0.49, 0.50, 0.50, 0.44),
        cordura_mat,
        0.0026,
    )

    # 7. Suede eyestay reinforcement strips flanking tongue
    for k in (-1, 1):
        overlay_panel(
            f"ojalera-{k}",
            (0.080, 0.106, 0.134, 0.164, 0.194, 0.220),
            (0.14, 0.14, 0.13, 0.13, 0.13, 0.12),
            suede_mat,
            0.0030,
            center_angle=k * 0.54,
        )

    # 8. Eight pairs of gunmetal eyelets/speed-hooks & real criss-cross coyote laces up the tall shaft
    lace_zs = (0.084, 0.102, 0.120, 0.139, 0.158, 0.177, 0.196, 0.215)
    for row, z in enumerate(lace_zs):
        for k in (-1, 1):
            a = k * 0.50
            center = surface(z, a, 0.0032)
            across = (surface(z, a + 0.03) - surface(z, a - 0.03)).normalized()
            slope = (surface(z + 0.001, a) - surface(z - 0.001, a)).normalized()
            normal = across.cross(slope).normalized() * sign
            loops = []
            for rad, lift in ((0.0022, -0.0009), (0.0034, 0.0002), (0.0032, 0.0016), (0.0021, 0.0015)):
                loops.append([
                    center + normal * lift + rad * (across * cos(i * pi / 4.0) + slope * sin(i * pi / 4.0))
                    for i in range(8)
                ])
            bm = bmesh.new()
            eye = [[bm.verts.new(p) for p in loop] for loop in loops]
            for i in range(4):
                for j in range(8):
                    bm.faces.new((eye[i][j], eye[i][j - 1], eye[i - 1][j - 1], eye[i - 1][j]))
            created.append(_create_closed_mesh(nm(f"ojal {row + 1}-{k}"), bm, eyelets_mat, collection, smooth=True))

            if row + 1 < len(lace_zs):
                path = []
                for i in range(7):
                    t = i / 6.0
                    d = 0.0015 + (0.0046 + 0.0024 * (k == 1)) * sin(pi * t)
                    path.append(surface(z + t * (lace_zs[row + 1] - z), a * (1.0 - 2.0 * t), d))
                created.append(_loft_tube(nm(f"cordón {row + 1}-{k}"), path, [(0.0019, 0.0016)] * 7, laces_mat, collection, segments=6))

    return created
