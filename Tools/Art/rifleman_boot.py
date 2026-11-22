"""Build sculpted high-top tactical combat boots in meters around Rifleman's foot pivots.

Follows the Firefighter sculpted boot standard (work_boot.py), upgraded to Rifleman's tall
laced dark olive-charcoal military combat boots: lugged outsole with opposing chevron treads,
distinct heel block, open arch shank, reinforced stitched toe cap, heel counter, padded ankle
collar, sculpted bellows tongue, 7 eyelet pairs, and real criss-cross laces resting at Z = 0.
"""
from math import cos, exp, pi, sin

import bmesh
import bpy
from mathutils import Vector


# Stations tracing the high-top combat boot last from welt (0.030 m) up to tall collar (0.258 m).
# (z, half_width, front_y, back_y, superellipse_power)
COMBAT_LAST = (
    (0.030, 0.060, -0.188, 0.092, 0.74),
    (0.039, 0.063, -0.192, 0.094, 0.72),
    (0.050, 0.062, -0.189, 0.093, 0.72),
    (0.063, 0.059, -0.180, 0.091, 0.74),
    (0.075, 0.056, -0.160, 0.089, 0.78),
    (0.085, 0.054, -0.128, 0.087, 0.82),
    (0.098, 0.053, -0.098, 0.085, 0.86),
    (0.114, 0.052, -0.076, 0.084, 0.90),
    (0.135, 0.052, -0.058, 0.084, 0.91),
    (0.162, 0.053, -0.048, 0.085, 0.92),
    (0.192, 0.055, -0.045, 0.087, 0.93),
    (0.222, 0.058, -0.044, 0.090, 0.94),
    (0.244, 0.060, -0.044, 0.092, 0.95),
    (0.258, 0.056, -0.041, 0.089, 0.95),
)


def _create_closed_mesh(name: str, bm: bmesh.types.BMesh, mat: bpy.types.Material, collection: bpy.types.Collection, smooth: bool = True) -> bpy.types.Object:
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def _loft_tube(name: str, centers: list, radii_xy: list, mat: bpy.types.Material, collection: bpy.types.Collection, segments: int = 8) -> bpy.types.Object:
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


def build_combat_boot(
    collection: bpy.types.Collection,
    side: str,
    ankle_x: float,
    leather: bpy.types.Material,
    cordura: bpy.types.Material,
    rubber: bpy.types.Material,
    laces_mat: bpy.types.Material,
    eyelets_mat: bpy.types.Material,
) -> list:
    """Build all watertight sculpted parts of one high-top military combat boot."""
    sign = 1.0 if side == "L" else -1.0
    created = []

    def pt(x: float, y: float, z: float) -> Vector:
        return Vector((ankle_x + sign * x, y, z))

    def nm(label: str) -> str:
        return f"Bota | {label}.{side}"

    def surface(z: float, angle: float, offset: float = 0.0) -> Vector:
        width, front, back, power = COMBAT_LAST[-1][1:]
        for a, b in zip(COMBAT_LAST, COMBAT_LAST[1:]):
            if z <= b[0]:
                t = max(0.0, min(1.0, (z - a[0]) / (b[0] - a[0])))
                width, front, back, power = [a[j] + t * (b[j] - a[j]) for j in range(1, 5)]
                break
        u, v = sin(angle), cos(angle)
        y = (back + front) * 0.5 - (back - front) * 0.5 * (abs(v) ** power) * (1.0 if v >= 0.0 else -1.0)
        width *= 0.82 + 0.19 * exp(-((y + 0.108) / 0.078) ** 2)
        # Subtle ankle narrowing and calf flare for realistic combat boot silhouette
        width *= 1.0 - 0.06 * exp(-((z - 0.135) / 0.040) ** 2)
        x = width * (abs(u) ** power) * (1.0 if u >= 0.0 else -1.0)
        # Slight medial big-toe curve matching real human foot anatomy
        x -= 0.0055 * exp(-((y + 0.155) / 0.062) ** 2)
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

    # 1. Main leather vamp & tall cordura upper shaft
    upper_obj = shell("caña y empeine", [[surface(row[0], a) for a in angles] for row in COMBAT_LAST], leather, smooth=True)
    # Assign cordura canvas to mid-upper shaft side panels for authentic military combat boot texture contrast
    upper_obj.data.materials.append(cordura)
    for poly in upper_obj.data.polygons:
        if poly.center.z > 0.115 and poly.center.z < 0.236:
            poly.material_index = 1

    # 2. Padded collar rim at top of shaft
    shell(
        "cuello acolchado",
        [[surface(z, a, d) for a in angles] for z, d in ((0.234, -0.001), (0.240, 0.0028), (0.250, 0.0036), (0.257, 0.0004))],
        leather,
        smooth=True,
    )

    # 3. Sculpted sole & storm welt with open arch rise and subtle toe spring
    def arch(y: float) -> float:
        return 0.013 * exp(-((y - 0.002) / 0.036) ** 2) + 0.011 * max(0.0, (-y - 0.142) / 0.055) ** 2

    sole_rings = []
    for z, dilation, arch_w in (
        (0.010, 0.0025, 1.0),
        (0.013, 0.0052, 1.0),
        (0.023, 0.0055, 0.65),
        (0.030, 0.0058, 0.40),
        (0.036, 0.0052, 0.25),
        (0.038, 0.0008, 0.20),
    ):
        ring = []
        for a in angles:
            p = surface(0.039, a, dilation)
            p.z = z + arch_w * arch(p.y)
            ring.append(p)
        sole_rings.append(ring)
    shell("piso y vira", sole_rings, rubber, smooth=True)

    # 4. Separate solid heel block (defines true military arch notch)
    heel_poly = (
        (-0.040, 0.016), (-0.048, 0.028), (-0.047, 0.066), (-0.040, 0.086), (-0.026, 0.095),
        (0.024, 0.095), (0.039, 0.086), (0.046, 0.068), (0.047, 0.028), (0.038, 0.016),
    )
    shell(
        "bloque de tacón",
        [[pt(x * sc, y, h) for x, y in heel_poly] for h, sc in ((0.005, 0.96), (0.009, 1.0), (0.022, 0.99))],
        rubber,
        smooth=False,
    )

    # 5. Deep opposing chevron tread lugs across forefoot & heel (exact Z = 0.0000 m floor plane)
    lug_rows = (
        (-0.172, 0.030), (-0.149, 0.047), (-0.125, 0.054),
        (-0.100, 0.055), (-0.075, 0.052), (-0.050, 0.047),
        (0.032, 0.046), (0.056, 0.046), (0.078, 0.038),
    )
    for idx, (y_pos, w_lug) in enumerate(lug_rows):
        for k in (-1, 1):
            outline = (
                (0.004, -0.0065), (0.016, -0.0105), (w_lug, -0.003),
                (w_lug, 0.0065), (w_lug - 0.007, 0.0085), (0.004, 0.002),
            )
            rings = []
            for h, sc in ((0.0, 0.91), (0.0025, 1.0), (0.015 + arch(y_pos), 1.0)):
                rings.append([
                    pt(k * (0.023 + (x - 0.023) * sc), y_pos + dy * sc, h + (0.003 if idx == 0 else 0.0))
                    for x, dy in outline
                ])
            shell(f"taco {idx + 1}-{k}", rings, rubber, smooth=False)

    # 6. Stitched overlays: reinforced toe cap, heel counter, eyestay strips, bellows tongue
    def overlay_panel(label: str, z_rows: tuple, half_angles: tuple, mat: bpy.types.Material, offset: float, center_angle: float = 0.0):
        rings = []
        for z, spread in zip(z_rows, half_angles):
            a_row = [center_angle + spread * i / 5.0 for i in range(-5, 6)]
            lift = Vector((0.0, 0.0, 0.0014))
            rings.append(
                [surface(z, a, offset) + lift for a in a_row]
                + [surface(z + 0.0004, a, -0.0022) for a in reversed(a_row)]
            )
        shell(label, rings, mat, smooth=True)

    overlay_panel("puntera reforzada", (0.038, 0.048, 0.060, 0.072, 0.078), (1.48, 1.40, 1.28, 1.06, 0.80), leather, 0.0026)
    overlay_panel("contrafuerte talón", (0.036, 0.062, 0.095, 0.125, 0.140), (1.12, 1.08, 0.98, 0.80, 0.60), leather, 0.0024, center_angle=pi)
    overlay_panel(
        "lengüeta",
        (0.080, 0.096, 0.116, 0.140, 0.168, 0.198, 0.228, 0.242),
        (0.46, 0.48, 0.49, 0.50, 0.51, 0.52, 0.52, 0.46),
        cordura,
        0.0028,
    )

    # 7. Leather eyestay reinforcement strips flanking the tongue
    for k in (-1, 1):
        overlay_panel(
            f"ojalera-{k}",
            (0.085, 0.112, 0.142, 0.174, 0.206, 0.232),
            (0.14, 0.14, 0.13, 0.13, 0.13, 0.12),
            leather,
            0.0032,
            center_angle=k * 0.56,
        )

    # 8. Seven pairs of metal eyelets / speed hooks and real criss-cross woven laces up the tall shaft
    lace_zs = (0.092, 0.112, 0.133, 0.155, 0.178, 0.202, 0.224)
    for row, z in enumerate(lace_zs):
        for k in (-1, 1):
            a = k * 0.52
            center = surface(z, a, 0.0034)
            across = (surface(z, a + 0.03) - surface(z, a - 0.03)).normalized()
            slope = (surface(z + 0.001, a) - surface(z - 0.001, a)).normalized()
            normal = across.cross(slope).normalized() * sign
            loops = []
            for rad, lift in ((0.0026, -0.0010), (0.0040, 0.0002), (0.0038, 0.0019), (0.0025, 0.0018)):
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
                    d = 0.0016 + (0.0052 + 0.0030 * (k == 1)) * sin(pi * t)
                    path.append(surface(z + t * (lace_zs[row + 1] - z), a * (1.0 - 2.0 * t), d))
                created.append(_loft_tube(nm(f"cordón {row + 1}-{k}"), path, [(0.0022, 0.0019)] * 7, laces_mat, collection, segments=6))

    return created
