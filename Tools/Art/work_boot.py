"""Build editable work boots, in metres, around the firefighter's foot pivots."""
from math import cos, exp, pi, sin

import bmesh
from mathutils import Vector

from build_grenadier import create_closed_mesh_object, make_lofted_tube


# Each station traces the leather last from the welt to the padded collar.
# z, half-width, front, back, superellipse exponent
LAST = (
    (.029, .058, -.181, .088, .74), (.037, .061, -.184, .090, .72),
    (.048, .060, -.182, .089, .72), (.060, .058, -.174, .088, .74),
    (.071, .055, -.156, .086, .78), (.079, .054, -.125, .084, .82),
    (.090, .052, -.096, .082, .86), (.104, .051, -.076, .082, .90),
    (.122, .050, -.057, .083, .91), (.146, .051, -.045, .084, .91),
    (.173, .054, -.040, .087, .93), (.197, .056, -.038, .091, .94),
    (.211, .057, -.039, .093, .94), (.222, .053, -.036, .089, .95),
)


def build_work_boot(collection, side, ankle_x, leather, rubber, textile, metal):
    sign = 1 if side == "L" else -1

    def point(x, y, z):
        return Vector((ankle_x + sign * x, y, z))

    def name(label):
        return f"Bota | {label}.{side}"

    def surface(z, angle, offset=0):
        for a, b in zip(LAST, LAST[1:]):
            if z <= b[0]:
                t = max(0, (z - a[0]) / (b[0] - a[0]))
                width, front, back, power = [a[j] + t * (b[j] - a[j]) for j in range(1, 5)]
                break
        u, v = sin(angle), cos(angle)
        y = (back + front) / 2 - (back - front) / 2 * (abs(v) ** power) * (1 if v >= 0 else -1)
        width *= .82 + .19 * exp(-((y + .105) / .075) ** 2)
        x = width * (abs(u) ** power) * (1 if u >= 0 else -1)
        # The toe box follows the medial edge of the foot.
        x -= .005 * exp(-((y + .15) / .06) ** 2)
        return point(x + u * offset, y - v * offset, z)

    def shell(label, rings, mat, smooth=True):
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
        obj = create_closed_mesh_object(name(label), bm, mat, collection)
        if not smooth:
            for face in obj.data.polygons:
                face.use_smooth = False
        return obj

    angles = [2 * pi * i / 32 for i in range(32)]
    shell("cuero moldeado", [[surface(row[0], a) for a in angles] for row in LAST], leather)
    shell("cuello acolchado", [[surface(z, a, d) for a in angles]
                               for z, d in ((.197, -.001), (.200, .002), (.211, .003), (.219, 0))], textile)

    def arch(y):
        return .012 * exp(-((y - .001) / .035) ** 2) + .012 * max(0, (-y - .135) / .055) ** 2

    sole = []
    for z, dilation, arch_weight in ((.009, .002, 1), (.011, .004, 1), (.022, .004, .65),
                                     (.028, .0045, .40), (.034, .0045, .25), (.036, .0005, .2)):
        ring = []
        for a in angles:
            p = surface(.037, a, dilation)
            p.z = z + arch_weight * arch(p.y)
            ring.append(p)
        sole.append(ring)
    shell("piso y vira", sole, rubber)
    heel = ((-.037, .017), (-.045, .027), (-.044, .063), (-.037, .082), (-.025, .090),
            (.022, .090), (.037, .082), (.043, .065), (.044, .027), (.036, .017))
    shell("bloque de tacón", [[point(x * s, y, h) for x, y in heel]
                              for h, s in ((.005, .96), (.008, 1), (.020, .99))], rubber, False)

    # Separate heel block and opposing chevrons leave an actual open shank.
    for index, (y, width) in enumerate(((-.164, .030), (-.142, .046), (-.119, .052),
                                        (-.094, .053), (-.070, .050), (-.046, .046),
                                        (.031, .044), (.053, .044), (.074, .036))):
        for k in (-1, 1):
            outline = ((.004, -.006), (.015, -.010), (width, -.003),
                       (width, .006), (width - .007, .008), (.004, .002))
            rings = []
            for height, scale in ((0, .92), (.002, 1), (.014 + arch(y), 1)):
                rings.append([point(k * (.022 + (x - .022) * scale), y + dy * scale,
                                    height + (.003 if index == 0 else 0)) for x, dy in outline])
            shell(f"taco {index + 1}-{k}", rings, rubber, False)

    def panel(label, z_rows, half_angles, mat, offset):
        # Two skins share their perimeter to keep the stitched overlay watertight.
        rings = []
        for z, spread in zip(z_rows, half_angles):
            angles_row = [spread * i / 5 for i in range(-5, 6)]
            lift = Vector((0, 0, .0016))
            rings.append([surface(z, a, offset) + lift for a in angles_row] +
                         [surface(z + .0004, a, -.002) for a in reversed(angles_row)])
        shell(label, rings, mat)

    panel("puntera reforzada", (.036, .046, .058, .068, .073), (1.49, 1.42, 1.30, 1.08, .82), rubber, .0018)
    panel("lengüeta", (.075, .087, .104, .122, .146, .173, .198, .205),
          (.48, .50, .50, .52, .52, .53, .54, .49), textile, .0025)

    rows = (.088, .104, .121, .140, .160, .181)
    for row, z in enumerate(rows):
        for k in (-1, 1):
            a = k * .53
            center = surface(z, a, .0021)
            across = (surface(z, a + .03) - surface(z, a - .03)).normalized()
            slope = (surface(z + .001, a) - surface(z - .001, a)).normalized()
            normal = across.cross(slope).normalized() * sign
            loops = []
            for radius, lift in ((.0028, -.001), (.0041, .0002), (.0039, .0018),
                                 (.0027, .0017)):
                loops.append([center + normal * lift +
                              radius * (across * cos(i * pi / 5) + slope * sin(i * pi / 5))
                              for i in range(10)])
            bm = bmesh.new()
            eye = [[bm.verts.new(p) for p in loop] for loop in loops]
            for i in range(4):
                for j in range(10):
                    bm.faces.new((eye[i][j], eye[i][j-1], eye[i-1][j-1], eye[i-1][j]))
            create_closed_mesh_object(name(f"ojal {row + 1}-{k}"), bm, metal, collection)
            if row + 1 < len(rows):
                path = []
                for i in range(7):
                    t = i / 6
                    # Laces dip into the eyelets and cross at different heights.
                    d = .0005 + (.0045 + .0030 * (k == 1)) * sin(pi * t)
                    path.append(surface(z + t * (rows[row + 1] - z), a * (1 - 2 * t), d))
                make_lofted_tube(name(f"cordón {row + 1}-{k}"), path, [(.0021, .0018)] * 7,
                                 textile, collection, segments=6)
