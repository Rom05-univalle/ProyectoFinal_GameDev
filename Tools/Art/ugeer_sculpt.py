"""Build the sculpted Ugeer (Médico) editable master (.blend) and pre-bake review renders from scratch.

Zero dependency on legacy Ugeer_Medic.blend meshes or past commits (ART-UG-06):
- Constructs the canonical 52-bone Unity Humanoid Ugeer_Rig purely in Python
  (facing -Y in Blender -> +Z on unity_skeletal export, Chest present, widened feminine gloved hands).
- Sculpts all anatomy, East-Asian facial features, de-tinted portrait projection + RestMask UV,
  smooth continuous neck/clavicles/trapezius/deltoids, gathered dark hair bun, high-density FAST helmet
  with NVG shroud/ARC rails/rear cross counterweight, headset + thin mic boom + snug chinstrap,
  SINGLE slim brow frame + separate translucent amber Ugeer_Visor mesh, dark charcoal crop top over
  sculpted midriff, 3D overlapping olive forearm bandages, lime/black left wrist tactical watch,
  gloves, rich coyote Cordura plate carrier + 3D MOLLE + red crosses + 3x 5.56 STANAG mags + trauma shears
  + tourniquet, compact rear medical backpack + strapped olive bedroll, tactical belt + right hip holster
  + left hip pouches + left thigh drop-leg IFAK with dual straps/buckles, crisp 2048px MultiCam cargo
  trousers + coyote knee pads, and sculpted coyote combat boots (Tools/Art/ugeer_boot.py) from scratch.
- Enforces continuous 360-degree 3-bone waist skinning (Hips -> Spine -> Chest) and <=4 influences.
"""
import argparse
import json
import math
from math import atan2, cos, exp, pi, sin
import os
from pathlib import Path
import shutil
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from ugeer_boot import build_ugeer_boot

REF_DIR = ROOT / "ArtSource/Characters/Ugeer/References"
REF_PORTRAIT = ROOT / "Game/Assets/_Project/UI/Art/Especialidades/operador-1.jpg"
REF_ORTHO = REF_DIR / "Ugeer_Turnaround_Ortho.jpg"
REF_FRONT3Q = REF_DIR / "Ugeer_Front3Q_Detail.jpg"
REF_BACK3Q = REF_DIR / "Ugeer_Back3Q_Gear.jpg"
DEFAULT_SCULPT_BLEND = ROOT / "ArtSource/Characters/Ugeer/Ugeer_Sculpt.blend"
DEFAULT_REVIEW_DIR = ROOT / "Docs/Tests/Evidence/ART-UG-06/prebake"


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else hi if v > hi else v


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if abs(edge1 - edge0) < 1e-9:
        return 1.0 if x >= edge1 else 0.0
    t = clamp((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def interpolate(rows: tuple, key: float) -> tuple:
    if rows[0][0] > rows[-1][0]:
        rows = tuple(reversed(rows))
    if key <= rows[0][0]:
        return rows[0][1:]
    for lo, hi in zip(rows, rows[1:]):
        if key <= hi[0]:
            t = clamp((key - lo[0]) / max(hi[0] - lo[0], 1e-9))
            return tuple(a + t * (b - a) for a, b in zip(lo[1:], hi[1:]))
    return rows[-1][1:]


def interpolate_smooth(rows: tuple, key: float) -> tuple:
    """C1-continuous monotone cubic Hermite (PCHIP) interpolation: zero slope kinks, zero overshoot."""
    if rows[0][0] > rows[-1][0]:
        rows = tuple(reversed(rows))
    n = len(rows)
    if key <= rows[0][0]:
        return rows[0][1:]
    if key >= rows[-1][0]:
        return rows[-1][1:]
    idx = 0
    for i in range(n - 1):
        if key <= rows[i + 1][0]:
            idx = i
            break
    x0, x1 = rows[idx][0], rows[idx + 1][0]
    h = max(x1 - x0, 1e-9)
    t = clamp((key - x0) / h)
    t2 = t * t
    t3 = t2 * t
    h00 = 2.0 * t3 - 3.0 * t2 + 1.0
    h10 = t3 - 2.0 * t2 + t
    h01 = -2.0 * t3 + 3.0 * t2
    h11 = t3 - t2
    ncols = len(rows[0]) - 1
    out = []
    for c in range(1, ncols + 1):
        y0 = rows[idx][c]
        y1 = rows[idx + 1][c]
        d_cur = (y1 - y0) / h
        if idx > 0:
            d_prev = (y0 - rows[idx - 1][c]) / max(x0 - rows[idx - 1][0], 1e-9)
            m0 = 0.0 if d_prev * d_cur <= 0.0 else (2.0 * d_prev * d_cur) / (d_prev + d_cur)
        else:
            m0 = d_cur
        if idx + 2 < n:
            d_next = (rows[idx + 2][c] - y1) / max(rows[idx + 2][0] - x1, 1e-9)
            m1 = 0.0 if d_cur * d_next <= 0.0 else (2.0 * d_cur * d_next) / (d_cur + d_next)
        else:
            m1 = d_cur
        out.append(h00 * y0 + h10 * h * m0 + h01 * y1 + h11 * h * m1)
    return tuple(out)


# ---------------------------------------------------------------------------
# Mesh Builders (Watertight Closed Geometry, Smooth Shading, Outward Normals)
# ---------------------------------------------------------------------------

def create_closed_mesh(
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
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def make_beveled_box(
    name: str,
    center: tuple,
    size: tuple,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    rot_deg: tuple = (0.0, 0.0, 0.0),
    bevel_width: float = 0.003,
    segments: int = 2,
    smooth: bool = True,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel_width > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(bevel_width, min(sx, sy, sz) * 0.34),
            segments=segments,
            profile=0.5,
            affect="EDGES",
        )
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ rot, verts=bm.verts)
    return create_closed_mesh(name, bm, mat, collection, smooth=smooth)


def make_capped_cylinder(
    name: str,
    center: tuple,
    radius: float,
    depth: float,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    rot_deg: tuple = (0.0, 0.0, 0.0),
    verts: int = 20,
    bevel_width: float = 0.0018,
    smooth: bool = True,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=verts,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    if bevel_width > 0.0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        if cap_edges:
            bmesh.ops.bevel(
                bm,
                geom=cap_edges,
                offset=min(bevel_width, radius * 0.28, depth * 0.28),
                segments=2,
                profile=0.5,
                affect="EDGES",
            )
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ rot, verts=bm.verts)
    return create_closed_mesh(name, bm, mat, collection, smooth=smooth)


def make_lofted_tube(
    name: str,
    centers: list,
    radii_xy: list,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    segments: int = 16,
    up_hint: Vector = Vector((0.0, 1.0, 0.0)),
    smooth: bool = True,
    closed: bool = False,
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = []
    n = len(centers)
    for i in range(n):
        c = Vector(centers[i])
        if closed:
            tangent = (Vector(centers[(i + 1) % n]) - Vector(centers[(i - 1) % n])).normalized()
        elif i == 0:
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

    step_count = n if closed else n - 1
    for r in range(step_count):
        r0, r1 = rings[r], rings[(r + 1) % n]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if not closed:
        v0 = bm.verts.new(sum((v.co for v in rings[0]), Vector()) / segments)
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((rings[0][sn], rings[0][s], v0))

        v1 = bm.verts.new(sum((v.co for v in rings[-1]), Vector()) / segments)
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((rings[-1][s], rings[-1][sn], v1))

    return create_closed_mesh(name, bm, mat, collection, smooth=smooth)


def make_ring_shell(
    name: str,
    rings: list,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    smooth: bool = True,
    uv_layers: dict = None,
) -> bpy.types.Object:
    """Build a closed watertight mesh from N rings of M vertices, with optional vertex UV layers."""
    n_rings = len(rings)
    segs = len(rings[0])
    verts = []
    for ring in rings:
        verts.extend(ring)
    faces = []
    for j in range(n_rings - 1):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            faces.append((a, b, b + segs, a + segs))

    cap_uv_src = []
    for offset, reverse in ((0, True), ((n_rings - 1) * segs, False)):
        idx = len(verts)
        pts = verts[offset:offset + segs]
        verts.append(tuple(sum(p[k] for p in pts) / segs for k in range(3)))
        cap_uv_src.append(offset)
        for i in range(segs):
            tri = (idx, offset + i, offset + (i + 1) % segs)
            faces.append(tri[::-1] if reverse else tri)

    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if mat is not None:
        me.materials.append(mat)

    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()

    for p in me.polygons:
        p.use_smooth = smooth

    if uv_layers:
        for lname, coords in uv_layers.items():
            ext = list(coords) + [coords[cap_uv_src[0]], coords[cap_uv_src[1]]]
            uv = me.uv_layers.new(name=lname)
            for loop in me.loops:
                uv.data[loop.index].uv = ext[loop.vertex_index]

    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# Pure-Python Canonical 52-Bone Ugeer_Rig (Unity Humanoid +Z on export)
# ---------------------------------------------------------------------------

# Verified canonical Ugeer_Rig rest skeleton facing -Y in Blender (unity_skeletal -> +Z in Unity)
UGEER_BASE_BONES = (
    ("Root", [0.0, 0.0, 0.0], [0.0, 0.12833, 0.0], None, False, False),
    ("Hips", [0.0, 0.00888, 0.90324], [0.0, 0.00790, 0.99702], "Root", False, True),
    ("Spine", [0.0, 0.00790, 0.99702], [0.0, 0.00790, 1.19741], "Hips", True, True),
    ("Chest", [0.0, 0.00790, 1.19741], [0.0, 0.00790, 1.37905], "Spine", True, True),
    ("Neck", [0.0, 0.00790, 1.37905], [0.0, 0.00691, 1.47561], "Chest", True, True),
    ("Head", [0.0, 0.00691, 1.47561], [0.0, 0.01876, 1.69377], "Neck", True, True),
    ("LeftShoulder", [0.05034, 0.00790, 1.35042], [0.16683, 0.00395, 1.36720], "Chest", False, True),
    ("LeftUpperArm", [0.16683, 0.00395, 1.36720], [0.33168, 0.02567, 1.18359], "LeftShoulder", True, True),
    ("LeftLowerArm", [0.33168, 0.02567, 1.18359], [0.47679, -0.00395, 1.02170], "LeftUpperArm", True, True),
    ("LeftHand", [0.47679, -0.00395, 1.02170], [0.51431, -0.01876, 0.96642], "LeftLowerArm", True, True),
    ("LeftIndexProximal", [0.50049, -0.02172, 0.97333], [0.50838, -0.02468, 0.95017], "LeftHand", False, True),
    ("LeftIndexIntermediate", [0.50838, -0.02468, 0.95017], [0.51036, -0.02863, 0.93406], "LeftIndexProximal", True, True),
    ("LeftIndexDistal", [0.51036, -0.02863, 0.93406], [0.50838, -0.03455, 0.92299], "LeftIndexIntermediate", True, True),
    ("LeftMiddleProximal", [0.51036, -0.01678, 0.97531], [0.51825, -0.01974, 0.94806], "LeftHand", False, True),
    ("LeftMiddleIntermediate", [0.51825, -0.01974, 0.94806], [0.52023, -0.02369, 0.92911], "LeftMiddleProximal", True, True),
    ("LeftMiddleDistal", [0.52023, -0.02369, 0.92911], [0.51825, -0.02961, 0.91608], "LeftMiddleIntermediate", True, True),
    ("LeftRingProximal", [0.52023, -0.01185, 0.97728], [0.52813, -0.01481, 0.95276], "LeftHand", False, True),
    ("LeftRingIntermediate", [0.52813, -0.01481, 0.95276], [0.53010, -0.01876, 0.93570], "LeftRingProximal", True, True),
    ("LeftRingDistal", [0.53010, -0.01876, 0.93570], [0.52813, -0.02468, 0.92397], "LeftRingIntermediate", True, True),
    ("LeftLittleProximal", [0.53010, -0.00691, 0.97925], [0.53800, -0.00987, 0.96018], "LeftHand", False, True),
    ("LeftLittleIntermediate", [0.53800, -0.00987, 0.96018], [0.53997, -0.01382, 0.94691], "LeftLittleProximal", True, True),
    ("LeftLittleDistal", [0.53997, -0.01382, 0.94691], [0.53800, -0.01974, 0.93779], "LeftLittleIntermediate", True, True),
    ("LeftThumbProximal", [0.48173, -0.01086, 0.99900], [0.47679, -0.02270, 0.97925], "LeftHand", False, True),
    ("LeftThumbIntermediate", [0.47679, -0.02270, 0.97925], [0.48173, -0.03159, 0.96050], "LeftThumbProximal", True, True),
    ("LeftThumbDistal", [0.48173, -0.03159, 0.96050], [0.48667, -0.03850, 0.95556], "LeftThumbIntermediate", True, True),
    ("RightShoulder", [-0.05034, 0.00790, 1.35042], [-0.16683, 0.00395, 1.36720], "Chest", False, True),
    ("RightUpperArm", [-0.16683, 0.00395, 1.36720], [-0.33168, 0.02567, 1.18359], "RightShoulder", True, True),
    ("RightLowerArm", [-0.33168, 0.02567, 1.18359], [-0.47679, -0.00395, 1.02170], "RightUpperArm", True, True),
    ("RightHand", [-0.47679, -0.00395, 1.02170], [-0.51431, -0.01876, 0.96642], "RightLowerArm", True, True),
    ("RightIndexProximal", [-0.50049, -0.02172, 0.97333], [-0.50838, -0.02468, 0.95017], "RightHand", False, True),
    ("RightIndexIntermediate", [-0.50838, -0.02468, 0.95017], [-0.51036, -0.02863, 0.93406], "RightIndexProximal", True, True),
    ("RightIndexDistal", [-0.51036, -0.02863, 0.93406], [-0.50838, -0.03455, 0.92299], "RightIndexIntermediate", True, True),
    ("RightMiddleProximal", [-0.51036, -0.01678, 0.97531], [-0.51825, -0.01974, 0.94806], "RightHand", False, True),
    ("RightMiddleIntermediate", [-0.51825, -0.01974, 0.94806], [-0.52023, -0.02369, 0.92911], "RightMiddleProximal", True, True),
    ("RightMiddleDistal", [-0.52023, -0.02369, 0.92911], [-0.51825, -0.02961, 0.91608], "RightMiddleIntermediate", True, True),
    ("RightRingProximal", [-0.52023, -0.01185, 0.97728], [-0.52813, -0.01481, 0.95276], "RightHand", False, True),
    ("RightRingIntermediate", [-0.52813, -0.01481, 0.95276], [-0.53010, -0.01876, 0.93570], "RightRingProximal", True, True),
    ("RightRingDistal", [-0.53010, -0.01876, 0.93570], [-0.52813, -0.02468, 0.92397], "RightRingIntermediate", True, True),
    ("RightLittleProximal", [-0.53010, -0.00691, 0.97925], [-0.53800, -0.00987, 0.96018], "RightHand", False, True),
    ("RightLittleIntermediate", [-0.53800, -0.00987, 0.96018], [-0.53997, -0.01382, 0.94691], "RightLittleProximal", True, True),
    ("RightLittleDistal", [-0.53997, -0.01382, 0.94691], [-0.53800, -0.01974, 0.93779], "RightLittleIntermediate", True, True),
    ("RightThumbProximal", [-0.48173, -0.01086, 0.99900], [-0.47679, -0.02270, 0.97925], "RightHand", False, True),
    ("RightThumbIntermediate", [-0.47679, -0.02270, 0.97925], [-0.48173, -0.03159, 0.96050], "RightThumbProximal", True, True),
    ("RightThumbDistal", [-0.48173, -0.03159, 0.96050], [-0.48667, -0.03850, 0.95556], "RightThumbIntermediate", True, True),
    ("LeftUpperLeg", [0.10168, 0.01382, 0.90423], [0.13820, 0.00987, 0.55577], "Hips", False, True),
    ("LeftLowerLeg", [0.13820, 0.00987, 0.55577], [0.15794, 0.02567, 0.12043], "LeftUpperLeg", True, True),
    ("LeftFoot", [0.15794, 0.02567, 0.12043], [0.15992, -0.07798, 0.04541], "LeftLowerLeg", True, True),
    ("LeftToes", [0.15992, -0.07798, 0.04541], [0.15992, -0.13129, 0.03850], "LeftFoot", True, True),
    ("RightUpperLeg", [-0.10168, 0.01382, 0.90423], [-0.13820, 0.00987, 0.55577], "Hips", False, True),
    ("RightLowerLeg", [-0.13820, 0.00987, 0.55577], [-0.15794, 0.02567, 0.12043], "RightUpperLeg", True, True),
    ("RightFoot", [-0.15794, 0.02567, 0.12043], [-0.15992, -0.07798, 0.04541], "RightLowerLeg", True, True),
    ("RightToes", [-0.15992, -0.07798, 0.04541], [-0.15992, -0.13129, 0.03850], "RightFoot", True, True),
)


def build_ugeer_rig(collection: bpy.types.Collection) -> bpy.types.Object:
    """Create the 52-bone Unity Humanoid Ugeer_Rig purely in Python and fit proportional feminine gloved hands."""
    arm_data = bpy.data.armatures.new("Ugeer_Rig")
    rig = bpy.data.objects.new("Ugeer_Rig", arm_data)
    collection.objects.link(rig)

    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        ebones = arm_data.edit_bones
        created_b = {}
        for name, head, tail, parent_name, connected, deform in UGEER_BASE_BONES:
            b = ebones.new(name)
            b.head = Vector(head)
            b.tail = Vector(tail)
            b.roll = 0.0
            b.use_deform = deform
            if parent_name:
                b.parent = created_b[parent_name]
                b.use_connect = connected
            created_b[name] = b

        # Widen legacy narrow hand/finger bones ~34% across palm width (knuckle span 3.36 cm -> ~4.5 cm feminine glove)
        for side in ("Left", "Right"):
            wrist = ebones[side + "Hand"].head.copy()
            knuckles = (ebones[side + "IndexProximal"].head + ebones[side + "LittleProximal"].head) * 0.5
            long_axis = (knuckles - wrist).normalized()
            across = ebones[side + "LittleProximal"].head - ebones[side + "IndexProximal"].head
            across = (across - long_axis * long_axis.dot(across)).normalized()
            prefixes = tuple(side + f for f in ("Index", "Middle", "Ring", "Little", "Thumb", "Hand"))
            fingers = [b for b in ebones if b.name.startswith(prefixes)]
            snapshot = [(b.name, b.head.copy(), b.tail.copy()) for b in fingers]

            def fit(pos: Vector) -> Vector:
                d = pos - wrist
                return pos + across * (0.34 * d.dot(across)) + long_axis * (0.08 * d.dot(long_axis))

            for bname, h, t in snapshot:
                ebones[bname].head = fit(h)
                ebones[bname].tail = fit(t)
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")

    rig.data.pose_position = "REST"
    return rig


# ---------------------------------------------------------------------------
# Materials, Reference-Calibrated East-Asian Portrait & Crisp 2048px MultiCam
# ---------------------------------------------------------------------------

def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _load_rgba_topdown(path: Path) -> np.ndarray:
    img = bpy.data.images.load(str(path), check_existing=True)
    w, h = img.size
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    return buf.reshape(h, w, 4)[::-1].copy()


def _pack_np_image(name: str, arr_topdown: np.ndarray, colorspace: str = "sRGB") -> bpy.types.Image:
    h, w, c = arr_topdown.shape
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    im = bpy.data.images.new(name, width=w, height=h, alpha=True)
    im.colorspace_settings.name = colorspace
    if c == 3:
        rgba = np.ones((h, w, 4), dtype=np.float32)
        rgba[:, :, :3] = arr_topdown
    else:
        rgba = arr_topdown
    im.pixels.foreach_set(rgba[::-1].ravel())
    im.pack()
    return im


def make_procedural_material(
    name: str,
    base_rgb: tuple,
    roughness: float,
    metallic: float = 0.0,
    noise_scale: float = 36.0,
    bump_strength: float = 0.14,
    color_var: float = 0.12,
    fabric_grain: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*base_rgb, 1.0)

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c0 = [clamp(c * (1.0 - color_var)) for c in base_rgb]
    c1 = [clamp(c * (1.0 + color_var)) for c in base_rgb]
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = (*c0, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*c1, 1.0)

    mrange = nt.nodes.new("ShaderNodeMapRange")
    mrange.inputs["To Min"].default_value = max(0.05, roughness - 0.08)
    mrange.inputs["To Max"].default_value = min(0.98, roughness + 0.08)

    micro = nt.nodes.new("ShaderNodeTexNoise")
    micro.inputs["Scale"].default_value = 460.0
    micro.inputs["Detail"].default_value = 3.0

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.001

    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], mrange.inputs["Value"])
    nt.links.new(mrange.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(geom.outputs["Position"], micro.inputs["Vector"])

    if fabric_grain > 0.0:
        # Isotropic ripstop/Cordura micro-grain (avoids diagonal stripes per Docs/PRODUCTION_REVIEW.md)
        weave_n = nt.nodes.new("ShaderNodeTexNoise")
        weave_n.inputs["Scale"].default_value = fabric_grain * 2.4
        weave_n.inputs["Detail"].default_value = 6.0
        weave_n.inputs["Roughness"].default_value = 0.72
        m_add = nt.nodes.new("ShaderNodeMath")
        m_add.operation = "MULTIPLY_ADD"
        m_add.inputs[1].default_value = 0.50
        nt.links.new(geom.outputs["Position"], weave_n.inputs["Vector"])
        nt.links.new(weave_n.outputs["Fac"], m_add.inputs[0])
        nt.links.new(micro.outputs["Fac"], m_add.inputs[2])
        nt.links.new(m_add.outputs["Value"], bump.inputs["Height"])
    else:
        nt.links.new(micro.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def generate_ugeer_face_atlas(skin_srgb: tuple, res: int = 1024) -> bpy.types.Image:
    """Synthesize a high-craft realistic East-Asian female portrait atlas (sRGB) calibrated directly
    to Game/Assets/_Project/UI/Art/Especialidades/operador-1.jpg:
    warm olive-tan skin tone, natural walnut-brown almond eyes, realistic double-eyelid fold,
    feathered dark-espresso arched brows, refined nose/nostril shading, muted dusty-rose full lips,
    and clean tucked dark hairline strictly under the FAST helmet.
    """
    yy, xx = np.mgrid[0:res, 0:res].astype(np.float32)
    # Frontal metric face box: X in [-0.105 .. +0.105], Z in [1.451 .. 1.711]
    fx = (xx / (res - 1) - 0.5) * 0.210
    fz = 1.711 - (yy / (res - 1)) * 0.260

    img = np.empty((res, res, 3), dtype=np.float32)
    base = np.array(skin_srgb, dtype=np.float32)
    img[:, :] = base[None, None, :]

    # Multi-scale bilinear dermal micro-variation (zero blocky artifacts, natural skin texture)
    rng = np.random.default_rng(2026)
    for g_n, amp in ((24, 0.011), (64, 0.007)):
        grid = rng.normal(0.0, amp, (g_n, g_n)).astype(np.float32)
        cy_i = np.linspace(0, g_n - 1, res)
        cx_i = np.linspace(0, g_n - 1, res)
        y0 = np.floor(cy_i).astype(np.int32)
        x0 = np.floor(cx_i).astype(np.int32)
        y1 = np.minimum(y0 + 1, g_n - 1)
        x1 = np.minimum(x0 + 1, g_n - 1)
        wy = (cy_i - y0)[:, None]
        wx = (cx_i - x0)[None, :]
        up = (
            grid[y0[:, None], x0[None, :]] * (1.0 - wy) * (1.0 - wx)
            + grid[y0[:, None], x1[None, :]] * (1.0 - wy) * wx
            + grid[y1[:, None], x0[None, :]] * wy * (1.0 - wx)
            + grid[y1[:, None], x1[None, :]] * wy * wx
        )[:, :, None]
        img += up
    img += rng.normal(0.0, 0.0040, (res, res, 1)).astype(np.float32)

    # Natural facial color zones (matches operador-1.jpg realistic complexion, not flat plastic)
    forehead_lit = np.exp(-(fx / 0.046) ** 2 - ((fz - 1.642) / 0.018) ** 2)
    cheek_warm = np.exp(-((np.abs(fx) - 0.036) / 0.022) ** 2 - ((fz - 1.580) / 0.016) ** 2)
    nose_tip_warm = np.exp(-(fx / 0.010) ** 2 - ((fz - 1.573) / 0.014) ** 2)
    nose_bridge_hi = np.exp(-(fx / 0.0055) ** 2 - ((fz - 1.592) / 0.020) ** 2)
    cheek_hi = np.exp(-((np.abs(fx) - 0.034) / 0.016) ** 2 - ((fz - 1.587) / 0.011) ** 2)
    jaw_cool = np.exp(-((np.abs(fx) - 0.044) / 0.024) ** 2 - ((fz - 1.530) / 0.020) ** 2)
    chin_hi = np.exp(-(fx / 0.012) ** 2 - ((fz - 1.514) / 0.009) ** 2)

    img[:, :, 0] += 0.034 * cheek_warm + 0.026 * nose_tip_warm + 0.020 * nose_bridge_hi + 0.018 * cheek_hi + 0.016 * forehead_lit + 0.014 * chin_hi
    img[:, :, 1] += 0.006 * cheek_warm + 0.008 * nose_tip_warm + 0.018 * nose_bridge_hi + 0.015 * cheek_hi + 0.015 * forehead_lit + 0.012 * chin_hi
    img[:, :, 2] -= 0.008 * cheek_warm - 0.012 * nose_bridge_hi - 0.010 * cheek_hi - 0.010 * forehead_lit
    img *= (1.0 - 0.045 * jaw_cool)[:, :, None]

    # Refined anatomical nose & philtrum micro-shading
    nose_side = np.exp(-((np.abs(fx) - 0.0115) / 0.0055) ** 2 - ((fz - 1.588) / 0.016) ** 2)
    nostril_hole = np.exp(-((np.abs(fx) - 0.0068) / 0.0026) ** 2 - ((fz - 1.5645) / 0.0018) ** 2)
    under_nose = np.exp(-(fx / 0.011) ** 2 - ((fz - 1.5630) / 0.0026) ** 2)
    alar_fold = np.exp(-((np.abs(fx) - 0.0128) / 0.0028) ** 2 - ((fz - 1.568) / 0.0050) ** 2)
    philtrum_s = np.exp(-(fx / 0.0024) ** 2 - ((fz - 1.552) / 0.0055) ** 2)
    sublabial_sh = np.exp(-(fx / 0.015) ** 2 - ((fz - 1.525) / 0.0042) ** 2)
    img *= (
        1.0
        - 0.055 * nose_side
        - 0.24 * nostril_hole
        - 0.08 * under_nose
        - 0.05 * alar_fold
        - 0.032 * philtrum_s
        - 0.045 * sublabial_sh
    )[:, :, None]

    # Focused, realistic East-Asian Almond Eyes matching operador-1.jpg (calm narrowed gaze, not wide-eyed!)
    ex = np.abs(fx) - 0.0272
    ez = fz - 1.6068
    ez_tilt = ez - 0.0022 * (ex / 0.0175)
    upper_arc = 0.0053 * np.cos(np.clip(ex / 0.0178, -1.0, 1.0) * (pi * 0.5)) - 0.0003 * (ex / 0.0175)
    lower_arc = -0.0042 * np.cos(np.clip(ex / 0.0178, -1.0, 1.0) * (pi * 0.5))
    eye_soft = np.clip((upper_arc - ez_tilt) / 0.0011, 0.0, 1.0) * np.clip((ez_tilt - lower_arc) / 0.0011, 0.0, 1.0)
    eye_soft *= np.clip((0.0178 - np.abs(ex)) / 0.0026, 0.0, 1.0)

    # Realistic soft orbital contour & under-eye tear trough (gives depth under studio & URP lights)
    orbit_upper = np.exp(-(ex / 0.021) ** 2 - ((ez - 0.0065) / 0.0095) ** 2)
    under_eye = np.exp(-((ex + 0.002) / 0.019) ** 2 - ((ez + 0.0085) / 0.0052) ** 2)
    img *= (1.0 - 0.19 * orbit_upper - 0.095 * under_eye)[:, :, None]

    # Natural shaded sclera + subtle rosy inner caruncle
    sclera = np.array([0.84, 0.81, 0.79], dtype=np.float32)[None, None, :] * (
        1.0 - 0.28 * np.clip((ez_tilt - 0.0010) / 0.0045, 0.0, 1.0)
    )[:, :, None]
    caruncle = np.exp(-((ex + 0.0150) / 0.0030) ** 2 - (ez_tilt / 0.0024) ** 2)
    sclera = sclera * (1.0 - 0.50 * caruncle[:, :, None]) + np.array([0.58, 0.34, 0.32], dtype=np.float32) * (0.50 * caruncle[:, :, None])

    # Rich dark walnut-brown iris with subtle warm amber-hazel inner ring & crisp limbal ring
    r_iris = np.sqrt(ex * ex + (ez_tilt - 0.0004) ** 2)
    ang_iris = np.arctan2(ez_tilt - 0.0004, ex)
    iris_fibers = 0.86 + 0.14 * np.sin(ang_iris * 26.0 + r_iris * 500.0)
    iris_mask = np.clip((0.0067 - r_iris) / 0.00065, 0.0, 1.0)
    pupil_mask = np.clip((0.0030 - r_iris) / 0.00045, 0.0, 1.0)
    limbal = np.exp(-((r_iris - 0.0059) / 0.00070) ** 2)
    iris_base = np.array([0.145, 0.082, 0.052], dtype=np.float32)[None, None, :] * iris_fibers[:, :, None]
    iris_col = iris_base * (1.0 - 0.62 * limbal)[:, :, None]
    pupil_col = np.array([0.014, 0.010, 0.009], dtype=np.float32)[None, None, :]
    spec_d = np.sqrt((ex - 0.0020) ** 2 + (ez_tilt - 0.0021) ** 2)
    spec_mask = np.clip((0.0014 - spec_d) / 0.00055, 0.0, 1.0) * 0.72

    eyeball = sclera * (1.0 - iris_mask[:, :, None]) + iris_col * iris_mask[:, :, None]
    eyeball = eyeball * (1.0 - pupil_mask[:, :, None]) + pupil_col * pupil_mask[:, :, None]
    eyeball = np.clip(eyeball + spec_mask[:, :, None], 0.0, 0.96)
    img = img * (1.0 - eye_soft[:, :, None]) + eyeball * eye_soft[:, :, None]

    # Crisp natural upper lash line, double-eyelid crease & soft lower lid line
    lash_dist = np.abs(ez_tilt - (upper_arc + 0.0005))
    lash_line = np.exp(-(lash_dist / 0.00125) ** 2) * np.clip((0.0192 - np.abs(ex)) / 0.0024, 0.0, 1.0)
    crease_dist = np.abs(ez_tilt - (upper_arc + 0.0036))
    lid_crease = np.exp(-(crease_dist / 0.0011) ** 2) * np.clip((0.0172 - np.abs(ex)) / 0.0030, 0.0, 1.0)
    lower_lash = np.exp(-(np.abs(ez_tilt - (lower_arc - 0.0005)) / 0.00105) ** 2) * np.clip((0.0160 - np.abs(ex)) / 0.0030, 0.0, 1.0)
    dark_lash = np.array([0.028, 0.020, 0.018], dtype=np.float32)
    img = img * (1.0 - 0.92 * lash_line[:, :, None]) + dark_lash * (0.92 * lash_line[:, :, None])
    img *= (1.0 - 0.30 * lid_crease - 0.26 * lower_lash)[:, :, None]

    # Natural feathered dark-espresso arched eyebrows cleanly visible right under glasses brow frame (z ~ 1.6215)
    bx = np.abs(fx) - 0.0285
    brow_arch = 1.6208 + 0.0036 * np.cos(np.clip((bx - 0.003) / 0.022, -1.0, 1.0) * (pi * 0.5)) - 0.0020 * np.maximum(0.0, bx - 0.003) / 0.018
    inner_soft = np.clip((np.abs(fx) - 0.0080) / 0.0072, 0.0, 1.0)
    outer_taper = np.clip((0.0515 - np.abs(fx)) / 0.012, 0.0, 1.0)
    brow_taper = inner_soft * (outer_taper ** 0.82)
    brow_h = 0.0032 * (0.45 + 0.55 * brow_taper)
    brow_m = np.exp(-((fz - brow_arch) / np.maximum(brow_h, 0.0008)) ** 2) * brow_taper
    hair_grain = 0.72 + 0.28 * np.sin(xx * 0.95 + yy * 0.28)
    brow_m = np.clip(brow_m * 0.90 * hair_grain, 0.0, 0.90)
    brow_col = np.array([0.052, 0.038, 0.032], dtype=np.float32)
    img = img * (1.0 - brow_m[:, :, None]) + brow_col * brow_m[:, :, None]

    # Natural fuller muted dusty-rose lips matching operador-1.jpg
    lip_x = fx / 0.0230
    cupid = 0.0022 * np.exp(-((np.abs(fx) - 0.0065) / 0.0046) ** 2) - 0.0013 * np.exp(-(fx / 0.0034) ** 2)
    lip_center_z = 1.5425 - 0.0005 * (lip_x ** 2)
    up_h = 0.0052 * np.clip(1.0 - lip_x ** 2, 0.0, 1.0) ** 0.60 + cupid * 0.85
    lo_h = 0.0066 * np.clip(1.0 - (lip_x * 1.02) ** 2, 0.0, 1.0) ** 0.55
    dz_lip = fz - lip_center_z
    up_mask = np.where((dz_lip >= 0.0) & (np.abs(lip_x) < 1.0), np.exp(-((np.abs(dz_lip) / np.maximum(up_h, 1e-4)) ** 2.2)), 0.0)
    lo_mask = np.where((dz_lip < 0.0) & (np.abs(lip_x) < 1.0), np.exp(-((np.abs(dz_lip) / np.maximum(lo_h, 1e-4)) ** 2.2)), 0.0)
    lip_upper = up_mask * np.clip(1.0 - (lip_x ** 4), 0.0, 1.0)
    lip_lower = lo_mask * np.clip(1.0 - (lip_x ** 4), 0.0, 1.0)
    up_col = np.array([0.41, 0.22, 0.21], dtype=np.float32)
    lo_col = np.array([0.50, 0.29, 0.27], dtype=np.float32)
    lip_shine = np.exp(-(fx / 0.0095) ** 2 - ((fz - (lip_center_z - 0.0032)) / 0.0020) ** 2) * lip_lower
    seam_sh = np.exp(-(dz_lip / 0.0012) ** 2) * np.clip(1.0 - (lip_x ** 2), 0.0, 1.0)
    corner_sh = np.exp(-((np.abs(fx) - 0.0220) / 0.0034) ** 2 - (dz_lip / 0.0022) ** 2)
    img = img * (1.0 - 0.86 * lip_upper[:, :, None]) + up_col[None, None, :] * (0.86 * lip_upper[:, :, None])
    img = img * (1.0 - 0.86 * lip_lower[:, :, None]) + lo_col[None, None, :] * (0.86 * lip_lower[:, :, None])
    img = np.clip(img + 0.065 * lip_shine[:, :, None], 0.0, 1.0)
    img *= (1.0 - 0.36 * seam_sh - 0.16 * corner_sh)[:, :, None]

    # Soft dark tucked hairline strictly at upper forehead beneath FAST helmet rim (no boxy cheek blocks!)
    hairline_z = 1.650 + 0.008 * np.cos(np.clip(fx / 0.068, -1.0, 1.0) * pi) - 0.008 * np.clip((np.abs(fx) - 0.060) / 0.022, 0.0, 1.0)
    hair_m = np.clip((fz - hairline_z) / 0.012, 0.0, 1.0)
    hair_col = np.array([0.068, 0.055, 0.050], dtype=np.float32) * (0.85 + 0.15 * np.sin(xx * 0.65 + yy * 0.05))[:, :, None]
    img = img * (1.0 - hair_m[:, :, None]) + hair_col * hair_m[:, :, None]

    img = np.clip(img, 0.0, 1.0)
    return _pack_np_image("T_UG_FaceFront_Atlas", img, colorspace="sRGB")


def generate_multicam_image(name: str = "T_UG_MultiCam", res: int = 2048) -> bpy.types.Image:
    """Generate a crisp, authentic seamless 2048x2048 MultiCam camouflage + micro ripstop texture."""
    # Synthesize on 1024 grid with sharp organic splines/masks then upsample crisp to 2048
    n = 1024
    rng = np.random.default_rng(7719)

    def smooth_field(grid_n: int, seed_offset: int) -> np.ndarray:
        r_loc = np.random.default_rng(7719 + seed_offset)
        small = r_loc.random((grid_n, grid_n), dtype=np.float32)
        # Periodic bilinear upsample so MultiCam tiles seamlessly around trousers!
        y_idx = np.linspace(0, grid_n, n, endpoint=False)
        x_idx = np.linspace(0, grid_n, n, endpoint=False)
        y0 = np.floor(y_idx).astype(np.int32) % grid_n
        x0 = np.floor(x_idx).astype(np.int32) % grid_n
        y1 = (y0 + 1) % grid_n
        x1 = (x0 + 1) % grid_n
        fy = (y_idx - np.floor(y_idx))[:, None]
        fx = (x_idx - np.floor(x_idx))[None, :]
        fy = fy * fy * (3.0 - 2.0 * fy)
        fx = fx * fx * (3.0 - 2.0 * fx)
        top = small[y0[:, None], x0[None, :]] * (1.0 - fx) + small[y0[:, None], x1[None, :]] * fx
        bot = small[y1[:, None], x0[None, :]] * (1.0 - fx) + small[y1[:, None], x1[None, :]] * fx
        return top * (1.0 - fy) + bot * fy

    # Multi-octave anisotropic organic camo fields (wider horizontally like authentic MultiCam!)
    f_macro = 0.65 * smooth_field(14, 1) + 0.35 * smooth_field(28, 2)
    f_olive = 0.60 * smooth_field(18, 3) + 0.40 * smooth_field(38, 4)
    f_brown = 0.62 * smooth_field(16, 5) + 0.38 * smooth_field(34, 6)
    f_dark = 0.55 * smooth_field(26, 7) + 0.45 * smooth_field(54, 8)
    f_light = 0.60 * smooth_field(24, 9) + 0.40 * smooth_field(48, 10)

    # Rich cohesive MultiCam sRGB palette (authentic Crye MultiCam tones matching Ugeer_Turnaround_Ortho & Front3Q)
    c_tan = np.array([0.39, 0.36, 0.26], dtype=np.float32)       # authentic warm olive-khaki base
    c_sage = np.array([0.34, 0.38, 0.24], dtype=np.float32)      # muted sage-green gradient
    c_olive = np.array([0.21, 0.26, 0.14], dtype=np.float32)     # crisp medium tactical olive
    c_brown = np.array([0.26, 0.20, 0.13], dtype=np.float32)     # warm coyote earth brown
    c_dark = np.array([0.10, 0.09, 0.07], dtype=np.float32)      # crisp dark espresso/charcoal flecks
    c_cream = np.array([0.49, 0.45, 0.34], dtype=np.float32)     # natural sand highlight flecks (not harsh white!)

    tex = np.empty((n, n, 3), dtype=np.float32)
    sage_blend = np.clip((f_macro - 0.36) / 0.26, 0.0, 1.0)[:, :, None]
    tex[:] = c_tan * (1.0 - sage_blend) + c_sage * sage_blend

    # Crisp organic MultiCam shapes with subtle anti-aliased transitions
    def crisp_mask(field: np.ndarray, thresh: float) -> np.ndarray:
        return np.clip((field - thresh) / 0.026, 0.0, 1.0)[:, :, None]

    m_olive = crisp_mask(f_olive, 0.525)
    m_brown = crisp_mask(f_brown, 0.545)
    m_cream = crisp_mask(f_light, 0.655)
    m_dark = crisp_mask(f_dark, 0.665)

    tex = tex * (1.0 - m_olive) + c_olive * m_olive
    tex = tex * (1.0 - m_brown) + c_brown * m_brown
    tex = tex * (1.0 - m_cream) + c_cream * m_cream
    tex = tex * (1.0 - m_dark) + c_dark * m_dark

    # Upsample 2x to 2048x2048 + add fine ripstop cotton-nylon weave variation
    tex2k = np.repeat(np.repeat(tex, 2, axis=0), 2, axis=1)
    weave = rng.normal(0.0, 0.012, (res, res, 1)).astype(np.float32)
    tex2k = np.clip(tex2k + weave, 0.0, 1.0)
    return _pack_np_image(name, tex2k, colorspace="sRGB")


def build_head_portrait_material() -> tuple:
    """Create pose-immune seamless East-Asian face + tucked dark hair + clean neck/clavicle shader
    calibrated directly to Game/Assets/_Project/UI/Art/Especialidades/operador-1.jpg.
    """
    # Calibrated warm olive-tan East-Asian skin tone matching operador-1.jpg (rich realistic value, not washed pale!)
    skin_srgb = (0.558, 0.432, 0.368)
    skin_lin = tuple(_srgb_to_linear(c) for c in skin_srgb)
    hair_lin = tuple(_srgb_to_linear(c) for c in (0.068, 0.055, 0.050))

    img_front = generate_ugeer_face_atlas(skin_srgb, res=1024)

    mat = bpy.data.materials.new("Ugeer | Rostro y cabello")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    mat.diffuse_color = (*skin_lin, 1.0)

    uv_f = nt.nodes.new("ShaderNodeUVMap")
    uv_f.uv_map = "UG_Frente"
    tex_f = nt.nodes.new("ShaderNodeTexImage")
    tex_f.image = img_front
    tex_f.extension = "EXTEND"
    nt.links.new(uv_f.outputs["UV"], tex_f.inputs["Vector"])

    # Pose-immune UV masks: UG_RestMask.x = face_front_weight (1 front face -> 0 sides/back/neck),
    # UG_RestMask.y = hair_mask (0 clean skin -> 1 dark hair crown/nape/sides)
    uv_rm = nt.nodes.new("ShaderNodeUVMap")
    uv_rm.uv_map = "UG_RestMask"
    sep_rm = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv_rm.outputs["UV"], sep_rm.inputs["Vector"])

    tcoord = nt.nodes.new("ShaderNodeTexCoord")
    skin_noise = nt.nodes.new("ShaderNodeTexNoise")
    skin_noise.inputs["Scale"].default_value = 46.0
    skin_noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tcoord.outputs["Object"], skin_noise.inputs["Vector"])
    skin_ramp = nt.nodes.new("ShaderNodeValToRGB")
    skin_ramp.color_ramp.elements[0].position = 0.24
    skin_ramp.color_ramp.elements[0].color = (skin_lin[0] * 0.88, skin_lin[1] * 0.86, skin_lin[2] * 0.85, 1.0)
    skin_ramp.color_ramp.elements[1].position = 0.76
    skin_ramp.color_ramp.elements[1].color = (skin_lin[0] * 1.04, skin_lin[1] * 1.02, skin_lin[2] * 1.00, 1.0)
    nt.links.new(skin_noise.outputs["Fac"], skin_ramp.inputs["Fac"])

    hair_map = nt.nodes.new("ShaderNodeMapping")
    hair_map.inputs["Scale"].default_value = (120.0, 32.0, 95.0)
    nt.links.new(tcoord.outputs["Object"], hair_map.inputs["Vector"])
    hair_noise = nt.nodes.new("ShaderNodeTexNoise")
    hair_noise.inputs["Scale"].default_value = 2.0
    hair_noise.inputs["Detail"].default_value = 6.0
    hair_noise.inputs["Roughness"].default_value = 0.72
    nt.links.new(hair_map.outputs["Vector"], hair_noise.inputs["Vector"])
    hair_ramp = nt.nodes.new("ShaderNodeValToRGB")
    hair_ramp.color_ramp.elements[0].position = 0.25
    hair_ramp.color_ramp.elements[0].color = (hair_lin[0] * 0.78, hair_lin[1] * 0.76, hair_lin[2] * 0.74, 1.0)
    hair_ramp.color_ramp.elements[1].position = 0.78
    hair_ramp.color_ramp.elements[1].color = (hair_lin[0] * 1.45, hair_lin[1] * 1.40, hair_lin[2] * 1.35, 1.0)
    nt.links.new(hair_noise.outputs["Fac"], hair_ramp.inputs["Fac"])

    mix_face = nt.nodes.new("ShaderNodeMix")
    mix_face.data_type = "RGBA"
    nt.links.new(sep_rm.outputs["X"], mix_face.inputs["Factor"])
    nt.links.new(skin_ramp.outputs["Color"], mix_face.inputs["A"])
    nt.links.new(tex_f.outputs["Color"], mix_face.inputs["B"])

    mix_hair = nt.nodes.new("ShaderNodeMix")
    mix_hair.data_type = "RGBA"
    nt.links.new(sep_rm.outputs["Y"], mix_hair.inputs["Factor"])
    nt.links.new(mix_face.outputs["Result"], mix_hair.inputs["A"])
    nt.links.new(hair_ramp.outputs["Color"], mix_hair.inputs["B"])
    nt.links.new(mix_hair.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness & micro-normal split: matte hair (~0.84) vs smooth healthy skin (~0.48)
    rgb2bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(mix_hair.outputs["Result"], rgb2bw.inputs["Color"])
    dark_mask = nt.nodes.new("ShaderNodeMapRange")
    dark_mask.inputs["From Min"].default_value = 0.03
    dark_mask.inputs["From Max"].default_value = 0.14
    dark_mask.inputs["To Min"].default_value = 1.0
    dark_mask.inputs["To Max"].default_value = 0.0
    nt.links.new(rgb2bw.outputs["Val"], dark_mask.inputs["Value"])

    pores = nt.nodes.new("ShaderNodeTexNoise")
    pores.inputs["Scale"].default_value = 460.0
    pores.inputs["Detail"].default_value = 4.0
    nt.links.new(tcoord.outputs["Object"], pores.inputs["Vector"])

    r_mix = nt.nodes.new("ShaderNodeMapRange")
    r_mix.inputs["To Min"].default_value = 0.47
    r_mix.inputs["To Max"].default_value = 0.84
    nt.links.new(dark_mask.outputs["Result"], r_mix.inputs["Value"])
    nt.links.new(r_mix.outputs["Result"], bsdf.inputs["Roughness"])

    h_mix = nt.nodes.new("ShaderNodeMix")
    h_mix.data_type = "FLOAT"
    nt.links.new(dark_mask.outputs["Result"], h_mix.inputs["Factor"])
    nt.links.new(pores.outputs["Fac"], h_mix.inputs["A"])
    nt.links.new(hair_noise.outputs["Fac"], h_mix.inputs["B"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.11
    bump.inputs["Distance"].default_value = 0.0009
    nt.links.new(h_mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, skin_srgb, skin_lin, hair_lin


def make_multicam_material(camo_img: bpy.types.Image) -> bpy.types.Material:
    mat = bpy.data.materials.new("Ugeer | Pantalón MultiCam")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.84
    mat.diffuse_color = (0.14, 0.14, 0.09, 1.0)

    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UG_Camo"
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = camo_img
    tex.extension = "REPEAT"
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    tcoord = nt.nodes.new("ShaderNodeTexCoord")
    weave = nt.nodes.new("ShaderNodeTexNoise")
    weave.inputs["Scale"].default_value = 250.0
    weave.inputs["Detail"].default_value = 5.0
    weave.inputs["Roughness"].default_value = 0.70
    nt.links.new(tcoord.outputs["Object"], weave.inputs["Vector"])

    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["To Min"].default_value = 0.78
    r_map.inputs["To Max"].default_value = 0.90
    nt.links.new(weave.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.001
    nt.links.new(weave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials() -> dict:
    """Create rich PBR materials matched to Ugeer's 3 reference sheets and cast cohesion."""
    head_mat, _, skin_lin, hair_lin = build_head_portrait_material()
    camo_img = generate_multicam_image("T_UG_MultiCam", res=2048)

    # Crystal-clear / ultra-light warm-smoke ballistic polycarbonate safety glasses (dark-neutral tint prevents milky haze over eyes!)
    visor_mat = bpy.data.materials.new("M_Ugeer_Visor")
    vnt = visor_mat.node_tree
    vnt.nodes.clear()
    vout = vnt.nodes.new("ShaderNodeOutputMaterial")
    vbsdf = vnt.nodes.new("ShaderNodeBsdfPrincipled")
    vbsdf.inputs["Base Color"].default_value = (0.16, 0.12, 0.11, 1.0)
    vbsdf.inputs["Metallic"].default_value = 0.0
    vbsdf.inputs["Roughness"].default_value = 0.04
    vbsdf.inputs["IOR"].default_value = 1.52
    vbsdf.inputs["Alpha"].default_value = 0.14
    vbsdf.inputs["Transmission Weight"].default_value = 0.10
    vnt.links.new(vbsdf.outputs["BSDF"], vout.inputs["Surface"])
    visor_mat.surface_render_method = "BLENDED"
    visor_mat.diffuse_color = (0.16, 0.12, 0.11, 0.14)

    return {
        "rostro": head_mat,
        "visor": visor_mat,
        "pelo": make_procedural_material(
            "Ugeer | Cabello largo espresso", (0.014, 0.011, 0.010), roughness=0.68,
            noise_scale=92.0, bump_strength=0.18, color_var=0.12,
        ),
        "piel": make_procedural_material(
            "Ugeer | Piel cuerpo y brazos", skin_lin, roughness=0.51,
            noise_scale=42.0, bump_strength=0.08, color_var=0.05,
        ),
        "pantalon_camo": make_multicam_material(camo_img),
        "top_oscuro": make_procedural_material(
            "Ugeer | Polera táctica gris pizarra", (0.058, 0.066, 0.078), roughness=0.86,
            noise_scale=42.0, bump_strength=0.18, color_var=0.10, fabric_grain=155.0,
        ),
        "casco_oliva": make_procedural_material(
            "Ugeer | Casco FAST oliva coyote", (0.115, 0.112, 0.082), roughness=0.66,
            noise_scale=44.0, bump_strength=0.12, color_var=0.11,
        ),
        "chaleco_coyote": make_procedural_material(
            "Ugeer | Cordura coyote", (0.098, 0.075, 0.045), roughness=0.83,
            noise_scale=36.0, bump_strength=0.20, color_var=0.13, fabric_grain=120.0,
        ),
        "cincha_coyote": make_procedural_material(
            "Ugeer | Cincha y MOLLE coyote", (0.075, 0.057, 0.034), roughness=0.82,
            noise_scale=46.0, bump_strength=0.20, color_var=0.10, fabric_grain=140.0,
        ),
        "velcro_coyote": make_procedural_material(
            "Ugeer | Velcro coyote oscuro", (0.054, 0.043, 0.027), roughness=0.92,
            noise_scale=95.0, bump_strength=0.24, color_var=0.08,
        ),
        "cruz_roja": make_procedural_material(
            "Ugeer | Parche cruz roja", (0.175, 0.022, 0.022), roughness=0.85,
            noise_scale=64.0, bump_strength=0.16, color_var=0.10, fabric_grain=130.0,
        ),
        "venda_oliva": make_procedural_material(
            "Ugeer | Venda antebrazo oliva", (0.102, 0.105, 0.086), roughness=0.89,
            noise_scale=52.0, bump_strength=0.22, color_var=0.12, fabric_grain=150.0,
        ),
        "esterilla_oliva": make_procedural_material(
            "Ugeer | Esterilla oliva", (0.046, 0.056, 0.034), roughness=0.86,
            noise_scale=38.0, bump_strength=0.18, color_var=0.12, fabric_grain=110.0,
        ),
        "cinturon_cuero": make_procedural_material(
            "Ugeer | Cinturón marrón oscuro", (0.052, 0.030, 0.022), roughness=0.72,
            noise_scale=48.0, bump_strength=0.14, color_var=0.12,
        ),
        "rodillera_coyote": make_procedural_material(
            "Ugeer | Rodillera rígida coyote", (0.086, 0.068, 0.042), roughness=0.52,
            noise_scale=52.0, bump_strength=0.11, color_var=0.10,
        ),
        "guante_tela": make_procedural_material(
            "Ugeer | Guante táctico oscuro", (0.028, 0.031, 0.027), roughness=0.78,
            noise_scale=56.0, bump_strength=0.19, color_var=0.10, fabric_grain=140.0,
        ),
        "guante_nudillos": make_procedural_material(
            "Ugeer | Polímero guante y funda", (0.017, 0.018, 0.019), roughness=0.44,
            noise_scale=64.0, bump_strength=0.10, color_var=0.07,
        ),
        "polimero_negro": make_procedural_material(
            "Ugeer | Polímero táctico negro", (0.015, 0.016, 0.017), roughness=0.46,
            noise_scale=56.0, bump_strength=0.11, color_var=0.08,
        ),
        "cargador_556": make_procedural_material(
            "Ugeer | Cargador 5.56", (0.034, 0.036, 0.038), roughness=0.48, metallic=0.25,
            noise_scale=60.0, bump_strength=0.10, color_var=0.09,
        ),
        "acero_oscuro": make_procedural_material(
            "Ugeer | Acero pavonado", (0.110, 0.115, 0.120), roughness=0.34, metallic=0.92,
            noise_scale=68.0, bump_strength=0.06, color_var=0.07,
        ),
        "reloj_lima": make_procedural_material(
            "Ugeer | Reloj táctico verde lima", (0.34, 0.42, 0.045), roughness=0.44,
            noise_scale=72.0, bump_strength=0.08, color_var=0.08,
        ),
        "bota_cuero": make_procedural_material(
            "Ugeer | Bota ante coyote", (0.088, 0.068, 0.046), roughness=0.84,
            noise_scale=42.0, bump_strength=0.18, color_var=0.14,
        ),
        "bota_cordura": make_procedural_material(
            "Ugeer | Bota cordura coyote", (0.082, 0.064, 0.044), roughness=0.86,
            noise_scale=48.0, bump_strength=0.20, color_var=0.12, fabric_grain=125.0,
        ),
        "bota_suela": make_procedural_material(
            "Ugeer | Bota suela caucho tierra", (0.032, 0.027, 0.022), roughness=0.86,
            noise_scale=52.0, bump_strength=0.22, color_var=0.08,
        ),
        "bota_cordones": make_procedural_material(
            "Ugeer | Bota cordones coyote", (0.070, 0.056, 0.038), roughness=0.88,
            noise_scale=62.0, bump_strength=0.22, color_var=0.09, fabric_grain=140.0,
        ),
        "bota_ojales": make_procedural_material(
            "Ugeer | Bota ojales pavonados", (0.062, 0.064, 0.066), roughness=0.38, metallic=0.92,
            noise_scale=66.0, bump_strength=0.05, color_var=0.05,
        ),
    }


# ---------------------------------------------------------------------------
# 1. Head, East-Asian Feminine Features, Anatomical Neck/Clavicles & Hair Bun
# ---------------------------------------------------------------------------

# (z_m, half_width_m, front_y_neg_m, back_y_pos_m)
# Refined East-Asian oval jaw & slender graceful feminine neck flowing smoothly inside crew-neck polera collar!
HEAD_PROFILE = (
    (1.714, 0.006, 0.008, 0.012),  # skull apex
    (1.706, 0.036, 0.044, 0.050),
    (1.692, 0.056, 0.068, 0.078),
    (1.672, 0.068, 0.083, 0.094),  # upper forehead / hair crown
    (1.648, 0.073, 0.090, 0.100),  # brow / upper temples
    (1.624, 0.074, 0.091, 0.100),  # eyebrow ridge
    (1.608, 0.073, 0.088, 0.098),  # eye line
    (1.584, 0.071, 0.088, 0.092),  # soft realistic cheekbones
    (1.562, 0.065, 0.087, 0.083),  # natural tapered mid-cheek
    (1.540, 0.057, 0.085, 0.074),  # mouth / delicate lower cheek
    (1.522, 0.047, 0.080, 0.066),  # slender oval feminine jaw
    (1.506, 0.038, 0.074, 0.062),  # soft oval chin
    (1.492, 0.041, 0.048, 0.058),  # graceful slender submental throat curve
    (1.474, 0.041, 0.044, 0.056),  # slender feminine upper neck (~8.2 cm)
    (1.452, 0.042, 0.044, 0.057),  # slender feminine mid neck (~8.4 cm, zero thick masculine neck!)
    (1.430, 0.049, 0.048, 0.062),  # delicate lower neck flare into clavicles
    (1.406, 0.066, 0.058, 0.070),  # slender clavicle base tucked cleanly inside polera crew collar
    (1.380, 0.078, 0.066, 0.076),  # continuous blend hidden cleanly inside torso chest
)


def head_surface_sample(z: float, a: float) -> tuple:
    """Evaluate sculpted East-Asian female head, slender feminine neck, and pose-immune UVs (C1 smooth)."""
    w, front, back = interpolate_smooth(HEAD_PROFILE, z)
    u, v = sin(a), cos(a)  # u = +X (left), v = +1 front (-Y)

    crown_round = smoothstep(1.651, 1.701, z)
    jaw_oval = smoothstep(1.585, 1.504, z) * smoothstep(1.460, 1.504, z)
    sq_pow = 0.94 + 0.06 * crown_round + 0.14 * jaw_oval
    x = w * (abs(u) ** sq_pow) * (1.0 if u >= 0.0 else -1.0)

    p_f = 0.88 + 0.10 * crown_round + 0.24 * jaw_oval
    p_b = 0.86 + 0.12 * crown_round
    y = -(front * (abs(v) ** p_f)) if v >= 0.0 else (back * (abs(v) ** p_b))

    def bump(cx: float, cz: float, sx: float, sz: float) -> float:
        return exp(-((abs(x) - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)

    if v > 0.0:
        # Refined feminine East-Asian facial planes (aligned 1:1 with T_UG_FaceFront_Atlas!)
        nose_bridge = 0.0105 * bump(0.0, 1.596, 0.0068, 0.022)
        nose_tip = 0.0135 * bump(0.0, 1.573, 0.0085, 0.0098)
        nostrils = 0.0044 * bump(0.0095, 1.566, 0.0052, 0.0050)
        brow_arch = 0.0048 * bump(0.024, 1.624, 0.019, 0.0068)
        orbital = -0.0080 * bump(0.0272, 1.6085, 0.0160, 0.0095)
        eyeball_globe = 0.0046 * bump(0.0272, 1.6085, 0.0110, 0.0058)
        upper_lid = 0.0020 * bump(0.0272, 1.6130, 0.0130, 0.0025)
        cheekbone = 0.0068 * bump(0.039, 1.586, 0.019, 0.015)
        cheek_hollow = -0.0022 * bump(0.046, 1.552, 0.016, 0.018)
        philtrum = 0.0012 * bump(0.0, 1.551, 0.0032, 0.007)
        upper_lip = 0.0066 * bump(0.0058, 1.5442, 0.014, 0.0044)
        lip_part = -0.0030 * bump(0.0055, 1.5405, 0.015, 0.0018)
        lower_lip = 0.0074 * bump(0.0055, 1.5355, 0.0135, 0.0048)
        sublabial = -0.0024 * bump(0.0, 1.524, 0.014, 0.0065)
        chin_pad = 0.0046 * bump(0.0, 1.511, 0.014, 0.010)
        y -= v * (
            nose_bridge + nose_tip + nostrils + brow_arch + orbital + eyeball_globe + upper_lid
            + cheekbone + cheek_hollow + philtrum + upper_lip + lip_part + lower_lip + sublabial + chin_pad
        )
    else:
        occiput = 0.0055 * bump(0.0, 1.601, 0.042, 0.032)
        nape_col = 0.0022 * bump(0.015, 1.461, 0.014, 0.040)
        y += (-v) * (occiput + nape_col)

    # Delicate feminine neck contours
    if 1.385 < z < 1.490:
        scm = 0.0014 * exp(-((abs(a) - 0.95) / 0.34) ** 2) * exp(-((z - 1.448) / 0.034) ** 2)
        x += (1.0 if u >= 0.0 else -1.0) * scm
    if 1.375 < z < 1.425 and v > 0.2:
        clav = 0.0030 * exp(-((abs(x) - 0.048) / 0.030) ** 2) * exp(-((z - 1.404) / 0.009) ** 2)
        y -= v * clav

    # Sculpted 3D anatomical ears tucked neatly under headset ear cups
    ear_outer = exp(-((y - 0.022) / 0.014) ** 2 - ((z - 1.594) / 0.024) ** 2)
    ear_concha = exp(-((y - 0.018) / 0.008) ** 2 - ((z - 1.592) / 0.012) ** 2)
    x += (1.0 if u >= 0.0 else -1.0) * (abs(u) ** 5) * (0.0125 * ear_outer - 0.0055 * ear_concha)

    # Exact frontal atlas UVs matching generate_ugeer_face_atlas (X in [-0.105..0.105], Z in [1.451..1.711])
    uv_f = (clamp(x / 0.210 + 0.5), clamp((z - 1.451) / 0.260))

    # Pose-immune UV masks:
    face_front = smoothstep(0.15, 0.48, v) * smoothstep(1.491, 1.521, z)
    nape_line = 1.508 + 0.024 * smoothstep(0.35, -0.35, v)
    hair_z_cut = 1.661 - 0.145 * smoothstep(0.42, -0.25, v)
    hair_w = smoothstep(hair_z_cut, hair_z_cut + 0.020, z) * smoothstep(nape_line - 0.012, nape_line + 0.012, z)
    if v > 0.35 and z < 1.658:
        hair_w = 0.0

    return (x, y, z), uv_f, (face_front, hair_w)


def build_head_and_hair(collection: bpy.types.Collection, mats: dict) -> tuple:
    """Build high-res sculpted East-Asian female head, slender feminine neck, and sleek medium-short
    layered dark-espresso hair emerging naturally under the rear/side FAST helmet rim down to lower neck.
    """
    zs = [1.380 + i * (1.714 - 1.380) / 72.0 for i in range(73)]
    segs = 68
    rings = []
    uv_f, uv_rm = [], []
    for z in zs:
        ring = []
        for i in range(segs):
            a = 2.0 * pi * i / segs
            pos, uf, rm = head_surface_sample(z, a)
            ring.append(pos)
            uv_f.append(uf)
            uv_rm.append(rm)
        rings.append(ring)

    head_ob = make_ring_shell(
        "Rostro | Ugeer",
        rings,
        mats["rostro"],
        collection,
        smooth=True,
        uv_layers={"UG_Frente": uv_f, "UG_RestMask": uv_rm},
    )
    created = [head_ob]

    # Sleek feminine medium-short layered dark hair curving softly under rear FAST helmet rim down to lower nape
    # (~7 cm longer than the tight bun, stopping cleanly above backpack & shoulders so zero clipping or stiff rods!)
    veil_zs = [1.616, 1.592, 1.566, 1.540, 1.514, 1.490, 1.470, 1.454]
    veil_rings = []
    for idx_v, zv in enumerate(veil_zs):
        t_v = idx_v / (len(veil_zs) - 1)
        taper_end = 1.0 - 0.24 * smoothstep(0.68, 1.0, t_v)
        swell = 0.011 * sin(t_v * pi * 0.85)
        outer_r, inner_r = [], []
        for k in range(15):
            tk = (k / 14.0) * 2.0 - 1.0  # -1..+1 around rear & sides behind headset
            ang = pi + tk * 1.24
            u_h, v_h = sin(ang), cos(ang)
            w_h, _, b_h = interpolate_smooth(HEAD_PROFILE, clamp(zv, 1.450, 1.648))
            strand_wave = 0.0022 * sin(tk * 9.0 + t_v * 3.5) * (0.4 + 0.6 * sin(t_v * pi))
            rx = (max(w_h, 0.062) + 0.009 + swell * 0.6) * taper_end
            by = (max(b_h + 0.011, 0.078) + swell) * (1.0 - 0.14 * (tk ** 2))
            z_cur = zv + 0.016 * (tk ** 2) * smoothstep(0.45, 1.0, t_v)
            px = rx * u_h
            py = by * (abs(v_h) ** 0.78) + strand_wave if v_h <= 0 else -0.008 * v_h
            thick = 0.0085 * (1.0 - 0.45 * smoothstep(0.75, 1.0, t_v))
            outer_r.append((px, py, z_cur))
            inner_r.append((px * 0.88, py - thick, z_cur))
        veil_rings.append(outer_r + list(reversed(inner_r)))
    created.append(make_ring_shell("Pelo | melena corta", veil_rings, mats["pelo"], collection, smooth=True))

    # Soft layered tapered rear strands resting flush on the outer bob for organic feminine texture
    n_locks = 7
    for idx_l in range(n_locks):
        s = (idx_l / (n_locks - 1)) * 2.0 - 1.0
        ang0 = pi + s * 1.08
        z_root = 1.602 + 0.003 * (idx_l % 2)
        len_var = 0.016 * ((idx_l % 2) - 0.5)
        edge_lift = 0.016 * (abs(s) ** 1.6)
        swirl = 0.004 * sin(idx_l * 2.1)
        p0 = Vector((0.064 * sin(ang0), 0.082 * abs(cos(ang0)) ** 0.72, z_root))
        p1 = Vector((0.072 * sin(ang0) + swirl * 0.5, 0.092 * (1.0 - 0.22 * abs(s)), 1.548))
        p2 = Vector((0.070 * sin(ang0) + swirl, 0.094 * (1.0 - 0.24 * abs(s)), 1.500 + len_var * 0.4 + edge_lift * 0.5))
        p3 = Vector((0.062 * sin(ang0) + swirl * 0.7, 0.086 * (1.0 - 0.28 * abs(s)), 1.452 + len_var + edge_lift))
        radii = [(0.006, 0.0032), (0.014, 0.0048), (0.012, 0.0040), (0.0030, 0.0016)]
        created.append(
            make_lofted_tube(
                f"Pelo | mechón espalda {idx_l + 1}",
                [p0, p1, p2, p3],
                radii,
                mats["pelo"],
                collection,
                segments=8,
                up_hint=Vector((0.0, 1.0, 0.0)),
            )
        )

    # Subtle feminine jaw-framing side wisps tucking neatly in front of earcups down to jawline
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        fl_pts = [
            Vector((sgn * 0.066, -0.032, 1.622)),
            Vector((sgn * 0.070, -0.034, 1.576)),
            Vector((sgn * 0.062, -0.032, 1.532)),
            Vector((sgn * 0.052, -0.024, 1.496)),
        ]
        fl_rad = [(0.0042, 0.0024), (0.0068, 0.0032), (0.0054, 0.0026), (0.0018, 0.0012)]
        created.append(
            make_lofted_tube(
                f"Pelo | mechón lateral.{side}",
                fl_pts,
                fl_rad,
                mats["pelo"],
                collection,
                segments=8,
                up_hint=Vector((0.0, -1.0, 0.0)),
            )
        )

    return head_ob, created


# ---------------------------------------------------------------------------
# 2. High-Density FAST Helmet, NVG Mount, Headset, Mic, Chinstrap & Ugeer_Visor
# ---------------------------------------------------------------------------

def build_helmet_and_visor(collection: bpy.types.Collection, head_ob: bpy.types.Object, mats: dict) -> tuple:
    """Build smooth high-density FAST helmet with high-cut ear arches, ARC rails, NVG shroud,
    rear counterweight with red cross, tactical headset + thin mic, snug chinstrap,
    ONE slim brow frame, and separate translucent amber Ugeer_Visor lens.
    Returns (helmet_body_parts, visor_mesh_ob).
    """
    created = []

    # 1. Smooth High-Density FAST Helmet Outer+Inner Closed Shell (zero crown facets!)
    # Dome center around (0, 0.008, 1.632), radius ~0.095 X, 0.114 Y, 0.136 top Z (= 1.768 m!)
    n_az = 48
    n_el = 14
    outer_pts = []
    inner_pts = []

    def helmet_rim_z(a: float) -> float:
        u, v = sin(a), cos(a)
        # Front brow rim sits at z=1.640, rises into high-cut arch z=1.664 over ears (|u|~1), drops to 1.591 at nape
        ear_cut = 0.028 * exp(-((abs(u) - 0.94) / 0.28) ** 2) * (1.0 - 0.5 * max(0.0, -v))
        nape_drop = 0.052 * smoothstep(0.10, -0.55, v)
        return 1.642 + ear_cut - nape_drop

    def helmet_point(a: float, t_el: float, thick: float) -> Vector:
        # t_el = 0 at rim -> 1 at crown apex (z=1.760)
        u, v = sin(a), cos(a)
        z_rim = helmet_rim_z(a)
        z_apex = 1.760
        # Spherical dome profile from rim up to apex
        ang_el = t_el * (pi * 0.5)
        r_scale = cos(ang_el) ** 0.72
        # Slight horizontal flare at rim edge
        rx = (0.098 + thick) * (0.30 + 0.70 * r_scale) if t_el < 0.98 else (0.005 + thick * 0.4)
        ry_f = (0.114 + thick) * (0.30 + 0.70 * r_scale) if t_el < 0.98 else (0.005 + thick * 0.4)
        ry_b = (0.120 + thick) * (0.30 + 0.70 * r_scale) if t_el < 0.98 else (0.005 + thick * 0.4)
        if t_el >= 0.98:
            r_x = 0.004 + thick * 0.3
            r_yf = 0.004 + thick * 0.3
            r_yb = 0.004 + thick * 0.3
        else:
            r_x = (0.098 + thick) * r_scale
            r_yf = (0.114 + thick) * r_scale
            r_yb = (0.120 + thick) * r_scale
        x = r_x * (abs(u) ** 0.96) * (1.0 if u >= 0 else -1.0)
        y = -(r_yf * (abs(v) ** 0.94)) if v >= 0 else (r_yb * (abs(v) ** 0.94))
        y += 0.008 * (1.0 - t_el)
        # Smooth spherical height dome
        z = z_rim + (z_apex - z_rim) * (sin(ang_el) ** 0.86) + thick * sin(ang_el)
        return Vector((x, y, z))

    for j in range(n_el):
        t_el = j / (n_el - 1)
        out_r = [tuple(helmet_point(2.0 * pi * i / n_az, t_el, 0.0)) for i in range(n_az)]
        in_r = [tuple(helmet_point(2.0 * pi * i / n_az, t_el, -0.0075)) for i in range(n_az)]
        outer_pts.append(out_r)
        inner_pts.append(in_r)

    # Stitch closed shell: outer rings -> crown cap -> inner rings -> rim lip loop
    bm_h = bmesh.new()
    out_v = [[bm_h.verts.new(p) for p in r] for r in outer_pts[:-1]]
    in_v = [[bm_h.verts.new(p) for p in r] for r in inner_pts[:-1]]
    out_top = bm_h.verts.new((0.0, 0.004, 1.760))
    in_top = bm_h.verts.new((0.0, 0.004, 1.752))
    for j in range(len(out_v) - 1):
        for i in range(n_az):
            ni = (i + 1) % n_az
            bm_h.faces.new((out_v[j][i], out_v[j][ni], out_v[j + 1][ni], out_v[j + 1][i]))
            bm_h.faces.new((in_v[j][ni], in_v[j][i], in_v[j + 1][i], in_v[j + 1][ni]))
    for i in range(n_az):
        ni = (i + 1) % n_az
        bm_h.faces.new((out_v[-1][i], out_v[-1][ni], out_top))
        bm_h.faces.new((in_v[-1][ni], in_v[-1][i], in_top))
        # Rim bottom closure
        bm_h.faces.new((in_v[0][i], in_v[0][ni], out_v[0][ni], out_v[0][i]))
    created.append(create_closed_mesh("Casco | carcasa FAST", bm_h, mats["casco_oliva"], collection, smooth=True))

    # Molded rubber rim trim hugging lower helmet edge cleanly
    rim_pts = [helmet_point(2.0 * pi * i / n_az, 0.0, -0.001) for i in range(n_az)]
    created.append(
        make_lofted_tube(
            "Casco | borde goma",
            rim_pts,
            [(0.0052, 0.0048)] * len(rim_pts),
            mats["polimero_negro"],
            collection,
            segments=8,
            up_hint=Vector((0.0, 0.0, 1.0)),
            closed=True,
        )
    )

    # 2. Prominent Stepped Wilcox-Style Frontal NVG Shroud & Vertical Mount (matches operador-1.jpg!)
    created.append(
        make_beveled_box(
            "Casco | placa NVG",
            (0.0, -0.105, 1.688),
            (0.048, 0.018, 0.062),
            mats["polimero_negro"],
            collection,
            rot_deg=(-18.0, 0.0, 0.0),
            bevel_width=0.0032,
        )
    )
    created.append(
        make_beveled_box(
            "Casco | base NVG",
            (0.0, -0.114, 1.696),
            (0.032, 0.022, 0.050),
            mats["guante_nudillos"],
            collection,
            rot_deg=(-18.0, 0.0, 0.0),
            bevel_width=0.0025,
            smooth=False,
        )
    )
    created.append(
        make_beveled_box(
            "Casco | brazo NVG",
            (0.0, -0.114, 1.734),
            (0.036, 0.028, 0.044),
            mats["polimero_negro"],
            collection,
            rot_deg=(-28.0, 0.0, 0.0),
            bevel_width=0.0028,
            smooth=False,
        )
    )

    # 3. Side ARC Rails (surface-conformed strips, zero protruding wings!), Velcro Panels & Right Mini-Light
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        rail_rings = []
        t_el_rows = (0.06, 0.11, 0.16, 0.21)
        a_steps = [sgn * (0.76 + (i / 10.0) * (2.15 - 0.76)) for i in range(11)]
        for t_r in t_el_rows:
            edge_w = 1.0 - 0.25 * abs((t_r - 0.135) / 0.075)
            lift = 0.0065 * edge_w
            outer_r = [tuple(helmet_point(ang, t_r, lift)) for ang in a_steps]
            inner_r = [tuple(helmet_point(ang, t_r, -0.0020)) for ang in reversed(a_steps)]
            rail_rings.append(outer_r + inner_r)
        created.append(make_ring_shell(f"Casco | riel ARC.{side}", rail_rings, mats["velcro_coyote"], collection, smooth=True))

        # Side Velcro loop panel curved snugly above ARC rail
        vp_rings = []
        for t_v in (0.28, 0.34, 0.40, 0.46):
            va_steps = [sgn * (1.22 + (i / 7.0) * (1.88 - 1.22)) for i in range(8)]
            outer_v = [tuple(helmet_point(ang, t_v, 0.0038)) for ang in va_steps]
            inner_v = [tuple(helmet_point(ang, t_v, -0.0020)) for ang in reversed(va_steps)]
            vp_rings.append(outer_v + inner_v)
        created.append(make_ring_shell(f"Casco | velcro lateral.{side}", vp_rings, mats["velcro_coyote"], collection, smooth=True))
    # Right rail mini tactical strobe/light
    st_p = helmet_point(-1.35, 0.135, 0.011)
    created.append(
        make_capped_cylinder(
            "Casco | linterna riel.R",
            tuple(st_p),
            radius=0.0085,
            depth=0.042,
            mat=mats["polimero_negro"],
            collection=collection,
            rot_deg=(90.0, 0.0, -8.0),
            verts=14,
        )
    )
    # Top crown Velcro strip
    created.append(
        make_beveled_box(
            "Casco | velcro superior",
            (0.0, 0.015, 1.754),
            (0.052, 0.088, 0.008),
            mats["velcro_coyote"],
            collection,
            bevel_width=0.002,
        )
    )

    # 4. Rear Counterweight Pouch with 3D Dark Red Cross (matches Turnaround_Ortho & Back3Q!)
    cw_p = helmet_point(pi, 0.20, 0.008)
    created.append(
        make_beveled_box(
            "Casco | contrapeso trasero",
            (0.0, cw_p.y + 0.004, cw_p.z),
            (0.072, 0.026, 0.046),
            mats["chaleco_coyote"],
            collection,
            rot_deg=(12.0, 0.0, 0.0),
            bevel_width=0.004,
        )
    )
    created.append(
        make_beveled_box(
            "Casco | velcro contrapeso",
            (0.0, cw_p.y + 0.017, cw_p.z + 0.002),
            (0.044, 0.006, 0.036),
            mats["velcro_coyote"],
            collection,
            rot_deg=(12.0, 0.0, 0.0),
            bevel_width=0.0015,
        )
    )
    created.append(
        make_beveled_box(
            "Casco | cruz trasera V",
            (0.0, cw_p.y + 0.020, cw_p.z + 0.002),
            (0.011, 0.004, 0.028),
            mats["cruz_roja"],
            collection,
            rot_deg=(12.0, 0.0, 0.0),
            bevel_width=0.001,
        )
    )
    created.append(
        make_beveled_box(
            "Casco | cruz trasera H",
            (0.0, cw_p.y + 0.020, cw_p.z + 0.002),
            (0.028, 0.004, 0.011),
            mats["cruz_roja"],
            collection,
            rot_deg=(12.0, 0.0, 0.0),
            bevel_width=0.001,
        )
    )

    # 5. Low-Profile Tactical Headset Cups + Slim Curved Boom Mic + Snug Chinstrap
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        # Padded ear seal ring hugging temple/ear
        created.append(
            make_capped_cylinder(
                f"Auricular | almohadilla.{side}",
                (sgn * 0.083, 0.018, 1.596),
                radius=0.031,
                depth=0.014,
                mat=mats["polimero_negro"],
                collection=collection,
                rot_deg=(0.0, sgn * 90.0, 0.0),
                verts=20,
                bevel_width=0.004,
            )
        )
        # Sculpted tactical ear cup dome in coyote-olive
        created.append(
            make_capped_cylinder(
                f"Auricular | copa.{side}",
                (sgn * 0.095, 0.018, 1.596),
                radius=0.028,
                depth=0.020,
                mat=mats["casco_oliva"],
                collection=collection,
                rot_deg=(0.0, sgn * 90.0, 0.0),
                verts=20,
                bevel_width=0.006,
            )
        )
        # Dual slim steel suspension arms linking ear cup up into ARC rail mount
        for dy in (-0.016, 0.016):
            arm_pts = [
                (sgn * 0.104, 0.018 + dy, 1.604),
                (sgn * 0.104, 0.018 + dy * 0.8, 1.632),
                (sgn * 0.098, 0.018 + dy * 0.5, 1.654),
            ]
            created.append(
                make_lofted_tube(f"Auricular | varilla.{side}.{int(dy*1000)}", arm_pts, [(0.0022, 0.0022)] * 3, mats["acero_oscuro"], collection, segments=6)
            )

    # Slim curved boom microphone from LEFT (+X) headset routed neatly along jaw toward chin/mouth corner (operador-1.jpg)
    mic_pts = [
        (0.094, -0.004, 1.576),
        (0.088, -0.034, 1.548),
        (0.070, -0.062, 1.526),
        (0.046, -0.080, 1.518),
        (0.030, -0.086, 1.518),
    ]
    created.append(make_lofted_tube("Auricular | micro brazo", mic_pts, [(0.0018, 0.0018)] * len(mic_pts), mats["polimero_negro"], collection, segments=8))
    created.append(
        make_lofted_tube(
            "Auricular | micro espuma",
            [(0.030, -0.086, 1.518), (0.022, -0.088, 1.519), (0.015, -0.089, 1.519)],
            [(0.0042, 0.0038), (0.0052, 0.0046), (0.0036, 0.0032)],
            mats["polimero_negro"],
            collection,
            segments=10,
        )
    )

    # Snug Contoured Chinstrap hugging slender jaw & submental chin cleanly (raycasted to head_ob, NO floating blocks!)
    bpy.context.view_layer.update()
    inv_h = head_ob.matrix_world.inverted()

    def face_surf(x: float, z: float) -> Vector:
        hit, loc, _, _ = head_ob.ray_cast(inv_h @ Vector((x, -0.22, z)), inv_h.to_3x3() @ Vector((0.0, 1.0, 0.0)))
        return (head_ob.matrix_world @ loc) if hit else Vector((x, -0.068, z))

    chin_pts = [
        Vector((0.073, 0.004, 1.588)),
        Vector((0.064, -0.020, 1.558)),
        Vector((0.044, -0.044, 1.532)),
    ]
    for xc, zc in ((0.032, 1.514), (0.018, 1.505), (0.000, 1.502), (-0.018, 1.505), (-0.032, 1.514)):
        p = face_surf(xc, zc)
        chin_pts.append(Vector((xc, p.y - 0.0014, zc)))
    chin_pts.extend([
        Vector((-0.044, -0.044, 1.532)),
        Vector((-0.064, -0.020, 1.558)),
        Vector((-0.073, 0.004, 1.588)),
    ])
    created.append(
        make_lofted_tube(
            "Casco | barbuquejo",
            chin_pts,
            [(0.0017, 0.0038)] * len(chin_pts),
            mats["cincha_coyote"],
            collection,
            segments=8,
            up_hint=Vector((0.0, 0.0, 1.0)),
        )
    )
    # Sleek low-profile lateral chin-cup keeper sliders tucked tight against slender jaw strap
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        ps = face_surf(sgn * 0.040, 1.522)
        created.append(
            make_beveled_box(
                f"Casco | ajuste barbuquejo.{side}",
                (sgn * 0.040, ps.y - 0.0025, 1.522),
                (0.009, 0.005, 0.010),
                mats["polimero_negro"],
                collection,
                rot_deg=(18.0, 0.0, sgn * 36.0),
                bevel_width=0.0012,
            )
        )

    # 6. Sleek Thin-Frame Ballistic Safety Glasses (clear/light-smoke lens + inverted-V black nosepiece, operador-1.jpg!)
    def visor_arc(x: float, extra_out: float = 0.0) -> tuple:
        rx = 0.081 + extra_out
        ry = 0.104 + extra_out
        t = clamp(abs(x) / rx, 0.0, 0.992)
        y = -ry * math.sqrt(max(1e-4, 1.0 - t * t)) + 0.004
        return x, y

    frame_pts = []
    n_fr = 25
    for i in range(n_fr):
        s = (i / (n_fr - 1)) * 2.0 - 1.0
        vx, vy = visor_arc(s * 0.077, extra_out=0.0016)
        # Raised cleanly to z=1.6325 so eyebrows & almond eyes are BOTH clearly visible through crystal lens!
        vz = 1.6325 - 0.0028 * exp(-(s / 0.22) ** 2) - 0.0032 * (s ** 2)
        frame_pts.append((vx, vy, vz))
    created.append(
        make_lofted_tube(
            "Visor | marco único",
            frame_pts,
            [(0.0019, 0.0020)] * n_fr,
            mats["polimero_negro"],
            collection,
            segments=8,
            up_hint=Vector((0.0, 0.0, 1.0)),
        )
    )
    # Sleek black side temples curving cleanly back beneath the headset ear cushions
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        vx0, vy0 = visor_arc(sgn * 0.077, extra_out=0.0016)
        t_pts = [
            (vx0, vy0, 1.629),
            (sgn * 0.079, vy0 + 0.016, 1.626),
            (sgn * 0.078, vy0 + 0.036, 1.620),
            (sgn * 0.076, vy0 + 0.056, 1.614),
        ]
        created.append(
            make_lofted_tube(
                f"Visor | patilla.{side}",
                t_pts,
                [(0.0018, 0.0024)] * len(t_pts),
                mats["polimero_negro"],
                collection,
                segments=8,
                up_hint=Vector((0.0, 0.0, 1.0)),
            )
        )

    # Signature black rubber inverted-V nose bridge piece gripping the nose bridge cleanly (operador-1.jpg!)
    nb_pts = [
        (0.0112, visor_arc(0.0112, 0.0005)[1] + 0.004, 1.588),
        (0.0072, visor_arc(0.0072, 0.0012)[1] + 0.002, 1.598),
        (0.0000, visor_arc(0.0000, 0.0016)[1] + 0.001, 1.605),
        (-0.0072, visor_arc(-0.0072, 0.0012)[1] + 0.002, 1.598),
        (-0.0112, visor_arc(-0.0112, 0.0005)[1] + 0.004, 1.588),
    ]
    created.append(
        make_lofted_tube(
            "Visor | puente nasal",
            nb_pts,
            [(0.0018, 0.0022)] * len(nb_pts),
            mats["polimero_negro"],
            collection,
            segments=8,
            up_hint=Vector((0.0, -1.0, 0.0)),
        )
    )

    # Separate doubly-curved clear/light-smoke polycarbonate ballistic glasses lens (Ugeer_Visor, M_Ugeer_Visor)
    bm_v = bmesh.new()
    nx_v, nz_v = 29, 9
    f_grid, b_grid = [], []
    for j in range(nz_v):
        tv = j / (nz_v - 1)  # 0 bottom -> 1 top (seated in marco único!)
        fr, br = [], []
        for i in range(nx_v):
            tu = (i / (nx_v - 1)) * 2.0 - 1.0  # -1 .. +1
            vx = tu * 0.075
            z_top = 1.6325 - 0.0028 * exp(-(tu / 0.22) ** 2) - 0.0032 * (tu ** 2)
            # Crisp anatomical nose cutout matching inverted-V bridge + sleek curved lower eye shield
            nose_cut = 0.019 * exp(-(tu / 0.145) ** 2)
            wing_raise = 0.013 * (abs(tu) ** 2.3)
            z_bot = 1.584 + nose_cut + wing_raise
            vz = z_bot + tv * (z_top - z_bot)
            out_f = 0.0018 + 0.0016 * (1.0 - tv)
            out_b = out_f - 0.0018
            xf, yf = visor_arc(vx, extra_out=out_f)
            xb, yb = visor_arc(vx, extra_out=out_b)
            fr.append(bm_v.verts.new((xf, yf, vz)))
            br.append(bm_v.verts.new((xb, yb, vz)))
        f_grid.append(fr)
        b_grid.append(br)

    for j in range(nz_v - 1):
        for i in range(nx_v - 1):
            bm_v.faces.new((f_grid[j][i], f_grid[j][i + 1], f_grid[j + 1][i + 1], f_grid[j + 1][i]))
            bm_v.faces.new((b_grid[j][i], b_grid[j + 1][i], b_grid[j + 1][i + 1], b_grid[j][i + 1]))
    for i in range(nx_v - 1):
        bm_v.faces.new((f_grid[0][i], b_grid[0][i], b_grid[0][i + 1], f_grid[0][i + 1]))
        bm_v.faces.new((f_grid[-1][i], f_grid[-1][i + 1], b_grid[-1][i + 1], b_grid[-1][i]))
    for j in range(nz_v - 1):
        bm_v.faces.new((f_grid[j][0], f_grid[j + 1][0], b_grid[j + 1][0], b_grid[j][0]))
        bm_v.faces.new((f_grid[j][-1], b_grid[j][-1], b_grid[j + 1][-1], f_grid[j + 1][-1]))

    visor_ob = create_closed_mesh("Visor | Ugeer", bm_v, mats["visor"], collection, smooth=True)
    return created, visor_ob


# ---------------------------------------------------------------------------
# 3. Athletic Female Torso, Exposed Sculpted Abdomen & Fitted Tactical Polera
# ---------------------------------------------------------------------------

# (z_m, half_width_m, front_y_neg_m, back_y_pos_m)
# Authentic feminine athletic silhouette: slender neck base, soft sloping shoulders, defined bust, narrow tapered waist!
FEMALE_TORSO_PROFILE = (
    (1.428, 0.036, 0.036, 0.048),   # strictly inside slender neck core (zero double-neck seam!)
    (1.406, 0.052, 0.046, 0.058),   # smooth neck-to-clavicle base strictly inside HEAD_PROFILE & crew collar
    (1.390, 0.096, 0.066, 0.074),   # delicate sloping feminine trapezius / collarbones
    (1.374, 0.138, 0.087, 0.092),   # smooth feminine shoulder line (never wide/boxy!)
    (1.350, 0.155, 0.097, 0.097),   # upper chest / shoulder join into short polera sleeve
    (1.316, 0.156, 0.112, 0.100),   # upper bust / back lats
    (1.242, 0.146, 0.123, 0.096),   # sculpted feminine bust peak
    (1.175, 0.132, 0.102, 0.089),   # tapered underbust / ribcage
    (1.115, 0.122, 0.094, 0.085),   # slender upper waist (polera hem at z=1.058)
    (1.045, 0.119, 0.089, 0.084),   # sculpted narrow feminine waist (bare midriff strip!)
    (1.010, 0.134, 0.092, 0.091),   # feminine hip flare entering trouser waistband cleanly
    (0.985, 0.128, 0.084, 0.086),   # strictly tucked inside MultiCam trouser waistband (z=1.004)
    (0.920, 0.120, 0.078, 0.082),   # hidden pelvis base inside trousers
)


def female_torso_point(z: float, a: float, crop_top: bool = False) -> tuple:
    """Evaluate athletic female torso skin surface or fitted tactical short-sleeve polera overlay."""
    w, front, back = interpolate_smooth(FEMALE_TORSO_PROFILE, z)
    u, v = sin(a), cos(a)  # u = +X (left), v = +1 front (-Y)

    x = w * (abs(u) ** 0.92) * (1.0 if u >= 0 else -1.0)
    # Sculpted feminine anatomy: defined bust contour, sternum hollow, sleek narrow waist, subtle navel
    bust = 0.019 * exp(-((abs(u) - 0.42) / 0.25) ** 2 - ((z - 1.246) / 0.048) ** 2)
    sternum = -0.0055 * exp(-(u / 0.14) ** 2 - ((z - 1.250) / 0.055) ** 2)
    lats = 0.005 * exp(-((abs(u) - 0.50) / 0.28) ** 2 - ((z - 1.250) / 0.085) ** 2)
    spine_g = -0.0055 * exp(-(u / 0.14) ** 2 - ((z - 1.155) / 0.145) ** 2)
    oblique = -0.0032 * exp(-((abs(x) - 0.054) / 0.025) ** 2 - ((z - 1.042) / 0.048) ** 2) if v > 0.2 else 0.0
    navel = 0.0042 * exp(-(x / 0.0095) ** 2 - ((z - 1.028) / 0.010) ** 2) if v > 0.5 else 0.0  # recessed (+Y)

    if crop_top:
        # Fitted tactical crew-neck polera completely enclosing upper torso & shoulder slope (zero skin poke-through)
        fold = 0.0014 * sin(6.0 * a + 28.0 * z) * exp(-((z - 1.13) / 0.06) ** 2)
        thick = 0.0046
        x *= 1.032
        if v >= 0.0:
            y = -(front + bust + sternum + fold + thick) * (abs(v) ** 0.84)
        else:
            y = (back + lats + spine_g + fold + thick) * (abs(v) ** 0.86)
        return x, y, z

    if v >= 0.0:
        y = -(front + bust + sternum + oblique - navel) * (abs(v) ** 0.84)
    else:
        y = (back + lats + spine_g) * (abs(v) ** 0.86)

    if z > 1.24:
        # Sink bare outer shoulder torso skin cleanly inside polera/sleeves so zero skin rim shows in any arm pose
        sh_in = smoothstep(1.26, 1.36, z) * smoothstep(0.65, 0.95, abs(u))
        if sh_in > 0.0:
            x *= (1.0 - 0.055 * sh_in)
            y -= (0.0060 * sh_in) * (1.0 if y > 0 else -1.0)
    return x, y, z


def build_torso_and_croptop(collection: bpy.types.Collection, mats: dict) -> tuple:
    """Build sculpted feminine torso/midriff and clearly visible fitted slate-grey crew-neck tactical polera."""
    zs = [0.920 + i * (1.428 - 0.920) / 48.0 for i in range(49)]
    segs = 48
    skin_rings = [[female_torso_point(z, 2.0 * pi * i / segs, crop_top=False) for i in range(segs)] for z in zs]
    torso_ob = make_ring_shell("Torso | abdomen y cintura", skin_rings, mats["piel"], collection, smooth=True)
    created = [torso_ob]

    def neckline_z(a: float) -> float:
        v = cos(a)
        # Clean tailored crew neckline z=1.392 front, z=1.412 side traps, z=1.404 back nape
        return 1.412 - 0.020 * max(0.0, v) - 0.008 * max(0.0, -v)

    # Fitted tactical short-sleeve polera body (bottom hem z=1.058 up to crew neckline around entire shoulder/chest)
    n_v = 26
    crop_rings = []
    for j in range(n_v):
        ring = []
        for i in range(segs):
            a = 2.0 * pi * i / segs
            z_top = neckline_z(a)
            z_bot = 1.058
            if j == 0:
                px, py, _ = female_torso_point(z_bot + 0.005, a, crop_top=False)
                ring.append((px * 0.93, py * 0.93, z_bot + 0.005))
            elif j == n_v - 1:
                px, py, _ = female_torso_point(z_top - 0.005, a, crop_top=False)
                ring.append((px * 0.80, py * 0.80, z_top - 0.005))
            else:
                tz = (j - 1) / (n_v - 3)
                z = z_bot + tz * (z_top - z_bot)
                px, py, _ = female_torso_point(z, a, crop_top=True)
                if tz < 0.08:
                    px *= 1.012
                    py *= 1.014
                ring.append((px, py, z))
        crop_rings.append(ring)
    crop_ob = make_ring_shell("Top | polera táctica", crop_rings, mats["top_oscuro"], collection, smooth=True)
    created.append(crop_ob)

    # Crisp ribbed crew-neck collar ring and stitched bottom waist hem band (clearly readable tactical polera!)
    collar_pts = []
    hem_pts = []
    for i in range(36):
        a = 2.0 * pi * i / 36
        z_c = neckline_z(a)
        px_c, py_c, _ = female_torso_point(z_c, a, crop_top=True)
        collar_pts.append((px_c * 1.012, py_c * 1.012, z_c))
        px_h, py_h, _ = female_torso_point(1.058, a, crop_top=True)
        hem_pts.append((px_h * 1.012, py_h * 1.014, 1.058))

    created.append(
        make_lofted_tube(
            "Top | cuello polera",
            collar_pts,
            [(0.0046, 0.0058)] * len(collar_pts),
            mats["top_oscuro"],
            collection,
            segments=10,
            closed=True,
            up_hint=Vector((0.0, 0.0, 1.0)),
        )
    )
    created.append(
        make_lofted_tube(
            "Top | dobladillo polera",
            hem_pts,
            [(0.0028, 0.0044)] * len(hem_pts),
            mats["top_oscuro"],
            collection,
            segments=8,
            closed=True,
            up_hint=Vector((0.0, 0.0, 1.0)),
        )
    )

    return torso_ob, crop_ob, created


# ---------------------------------------------------------------------------
# 4. Organic Arms (Smooth Deltoid Join), 3D Forearm Bandages, Watch & Gloves
# ---------------------------------------------------------------------------

def build_arms_bandages_gloves(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    mats: dict,
) -> list:
    """Build smooth rounded deltoid/arm anatomy (zero shoulder step), 3D overlapping olive forearm
    bandages, lime/black tactical watch on left wrist, and dark tactical gloves.
    """
    created = []

    for side, sgn in (("L", 1.0), ("R", -1.0)):
        pref = "Left" if side == "L" else "Right"
        sh = rig.matrix_world @ rig.data.bones[pref + "UpperArm"].head_local
        el = rig.matrix_world @ rig.data.bones[pref + "LowerArm"].head_local
        wr = rig.matrix_world @ rig.data.bones[pref + "Hand"].head_local
        upper = el - sh
        fore = wr - el

        # Feminine toned athletic arm stations (smooth rounded deltoid cap covered cleanly by short polera sleeve!)
        arm_stations = (
            (-0.22, 0.022, 0.030),  # embedded deeply inside torso core below collarbone slope
            (-0.08, 0.036, 0.043),  # smooth deltoid-trapezius bridge
            (0.04, 0.045, 0.049),   # softly rounded lateral deltoid cap
            (0.18, 0.046, 0.050),   # deltoid insertion taper
            (0.42, 0.043, 0.047),   # toned bicep/tricep curve
            (0.68, 0.040, 0.044),   # lower upper arm
            (0.94, 0.036, 0.038),   # sculpted elbow joint
            (1.12, 0.040, 0.040),   # upper forearm brachioradialis
            (1.32, 0.041, 0.039),   # mid forearm muscle curve
            (1.56, 0.035, 0.033),   # lower forearm taper
            (1.80, 0.029, 0.027),   # slim wrist under bandage/watch
            (1.94, 0.027, 0.024),   # wrist inside glove cuff
            (2.04, 0.026, 0.021),   # inside palm
        )

        def eval_arm_pt(t: float, a: float, extra: float = 0.0) -> Vector:
            w, d = interpolate_smooth(arm_stations, t)
            axis = upper.normalized().lerp(fore.normalized(), smoothstep(0.84, 1.16, t)).normalized()
            outside = Vector((-axis.z * sgn, 0.0, axis.x * sgn)).normalized()
            center = sh + upper * t if t <= 1.0 else el + fore * (t - 1.0)
            u, v = sin(a), cos(a)
            deltoid = 0.0040 * exp(-((t - 0.09) / 0.16) ** 2) * max(u, 0.0)
            bicep = 0.0032 * exp(-((t - 0.45) / 0.22) ** 2) * max(v, 0.0)
            tricep = 0.0028 * exp(-((t - 0.48) / 0.22) ** 2) * max(-v, 0.0)
            brachio = 0.0030 * exp(-((t - 1.24) / 0.20) ** 2) * max(u, 0.0)
            rw = w + deltoid + brachio + extra
            rd = d + bicep + tricep + extra
            p = center + outside * (rw * u) + Vector((0.0, -rd * v, 0.0))
            if t < 0.06:
                p.z -= 0.022 * smoothstep(0.06, -0.26, t)
            return p

        # A. Continuous Anatomical Bare Arm (starts cleanly inside mid-bicep short sleeve cuff t=0.20!)
        arm_ts = [0.20 + i * (2.04 - 0.20) / 30.0 for i in range(31)]
        arm_rings = [[tuple(eval_arm_pt(t, 2.0 * pi * i / 24)) for i in range(24)] for t in arm_ts]
        created.append(make_ring_shell(f"Brazo.{side}", arm_rings, mats["piel"], collection, smooth=True))

        # A2. Fitted Short Tactical Polera Sleeve (encloses full arm socket & deltoid cap cleanly!)
        sleeve_specs = [
            (-0.27, -0.0035),
            (-0.20, 0.0058),
            (-0.12, 0.0062),
            (-0.04, 0.0064),
            (0.04, 0.0064),
            (0.12, 0.0063),
            (0.21, 0.0065),
            (0.30, 0.0068),
            (0.37, 0.0072),
            (0.382, 0.0066),
            (0.372, -0.0040),
        ]
        sleeve_rings = []
        for ts, ex in sleeve_specs:
            ring = []
            for i in range(24):
                a_s = 2.0 * pi * i / 24
                drape = 0.0014 * max(0.0, -sin(a_s)) * smoothstep(0.10, 0.37, ts) if ex > 0 else 0.0
                pt_s = eval_arm_pt(ts, a_s, extra=ex + drape)
                if ex > 0 and -0.22 <= ts <= 0.12:
                    pt_s.z += 0.0032 * max(0.0, sin(a_s))
                ring.append(tuple(pt_s))
            sleeve_rings.append(ring)
        created.append(make_ring_shell(f"Manga | polera.{side}", sleeve_rings, mats["top_oscuro"], collection, smooth=True))
        cuff_pts = [
            tuple(eval_arm_pt(0.368, 2.0 * pi * i / 24, extra=0.0062 + 0.0014 * max(0.0, -sin(2.0 * pi * i / 24))))
            for i in range(24)
        ]
        created.append(
            make_lofted_tube(
                f"Manga | puño.{side}",
                cuff_pts,
                [(0.0024, 0.0040)] * len(cuff_pts),
                mats["top_oscuro"],
                collection,
                segments=8,
                closed=True,
                up_hint=upper.normalized(),
            )
        )

        # B. 3D Overlapping Olive Forearm Bandages (10 individual staggered canted cloth wrap layers!)
        # Matches Ugeer_Turnaround_Ortho & Front3Q_Detail: true overlapping 3D bandage wraps from just below elbow to wrist
        t_start_b = 1.15
        t_end_b = 1.85 if side == "L" else 1.88  # leave clean room for tactical watch on left wrist!
        n_wraps = 10
        for w_idx in range(n_wraps):
            t0 = t_start_b + w_idx * (t_end_b - t_start_b) / n_wraps
            t1 = t0 + (t_end_b - t_start_b) / n_wraps * 1.38  # 38% overlap over adjacent wrap!
            bm_w = bmesh.new()
            w_segs = 22
            # 5 stations across each bandage strip: tucked edge -> raised lapped edge -> beveled outer overlap
            prof_w = ((0.0, -0.0005), (0.18, 0.0022), (0.55, 0.0029), (0.88, 0.0038), (1.0, 0.0012))
            w_rings = []
            for tf, d_off in prof_w:
                t_val = t0 + tf * (t1 - t0)
                ring = []
                for i in range(w_segs):
                    ang = 2.0 * pi * i / w_segs
                    # Slight diagonal helical slant per wrap so each layer visually crosses the next!
                    slant = 0.022 * sin(ang + w_idx * 1.15)
                    t_s = clamp(t_val + slant, 1.12, 1.92)
                    # Alternate slight overlap ridge on top vs bottom
                    lap = 0.0012 * tf * (0.65 + 0.35 * cos(ang + w_idx * 0.9))
                    ring.append(bm_w.verts.new(eval_arm_pt(t_s, ang, extra=d_off + lap)))
                w_rings.append(ring)
            for r0, r1 in zip(w_rings, w_rings[1:]):
                for i in range(w_segs):
                    ni = (i + 1) % w_segs
                    bm_w.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            for ring, rev in ((w_rings[0], True), (w_rings[-1], False)):
                c_v = bm_w.verts.new(sum((v.co for v in ring), Vector()) / w_segs)
                for i in range(w_segs):
                    ni = (i + 1) % w_segs
                    tri = (c_v, ring[i], ring[ni])
                    bm_w.faces.new(tri[::-1] if rev else tri)
            created.append(create_closed_mesh(f"Venda | capa {w_idx + 1}.{side}", bm_w, mats["venda_oliva"], collection, smooth=True))

        # C. Tactical Watch on Left Wrist (between bandage end and glove cuff, vivid lime-green/black!)
        chains = {}
        for finger in ("Index", "Middle", "Ring", "Little", "Thumb"):
            chain = [rig.data.bones[pref + finger + j] for j in ("Proximal", "Intermediate", "Distal")]
            chains[finger] = [rig.matrix_world @ b.head_local for b in chain] + [rig.matrix_world @ chain[-1].tail_local]

        wrist = rig.matrix_world @ rig.data.bones[pref + "Hand"].head_local
        knuckles = (chains["Index"][0] + chains["Little"][0]) * 0.5
        span = chains["Little"][0] - chains["Index"][0]
        width_dir = span.normalized()
        palm_axis = (knuckles - wrist).normalized()
        normal = palm_axis.cross(width_dir).normalized()
        dorsal = normal if normal.z > 0 else -normal
        half = span.length * 0.5

        if side == "L":
            watch_c = el.lerp(wr, 0.90)
            # Watch strap hugging left wrist
            w_ring_pts = [eval_arm_pt(1.90, 2.0 * pi * i / 20, extra=0.0040) for i in range(20)]
            created.append(
                make_lofted_tube(
                    "Reloj | correa.L",
                    w_ring_pts,
                    [(0.0032, 0.0095)] * len(w_ring_pts),
                    mats["polimero_negro"],
                    collection,
                    segments=8,
                    up_hint=fore.normalized(),
                    closed=True,
                )
            )
            w_rot = Matrix((width_dir, palm_axis, dorsal)).transposed().to_euler("XYZ")
            w_pos = watch_c + dorsal * 0.029
            created.append(
                make_beveled_box(
                    "Reloj | caja lima.L",
                    tuple(w_pos),
                    (0.032, 0.036, 0.011),
                    mats["reloj_lima"],
                    collection,
                    rot_deg=tuple(math.degrees(a) for a in w_rot),
                    bevel_width=0.003,
                )
            )
            created.append(
                make_beveled_box(
                    "Reloj | esfera.L",
                    tuple(w_pos + dorsal * 0.0045),
                    (0.022, 0.026, 0.005),
                    mats["polimero_negro"],
                    collection,
                    rot_deg=tuple(math.degrees(a) for a in w_rot),
                    bevel_width=0.0015,
                    smooth=False,
                )
            )

        # D. Proportional Feminine Dark Tactical Gloves (full finger coverage matching Front3Q & Turnaround!)
        cuff_pts = [wrist - palm_axis * 0.022, wrist - palm_axis * 0.008, wrist + palm_axis * 0.010]
        created.append(
            make_lofted_tube(
                f"Guante | puño.{side}",
                cuff_pts,
                [(0.030, 0.027), (0.031, 0.027), (0.030, 0.025)],
                mats["guante_tela"],
                collection,
                segments=18,
                up_hint=dorsal,
            )
        )
        strap_pos = wrist - palm_axis * 0.010 + dorsal * 0.023
        strap_rot = Matrix((width_dir, palm_axis, dorsal)).transposed().to_euler("XYZ")
        created.append(
            make_beveled_box(
                f"Guante | correa.{side}",
                tuple(strap_pos),
                (0.042, 0.016, 0.006),
                mats["guante_nudillos"],
                collection,
                rot_deg=tuple(math.degrees(a) for a in strap_rot),
                bevel_width=0.0018,
            )
        )

        palm_path = [wrist.lerp(knuckles, t) for t in (-0.12, 0.06, 0.30, 0.58, 0.84, 1.02, 1.13)]
        palm_sizes = (
            (0.028, 0.023),
            (0.030, 0.021),
            (0.034, 0.019),
            (half + 0.0095, 0.0168),
            (half + 0.0110, 0.0148),
            (half + 0.0088, 0.0125),
            (half + 0.0025, 0.0098),
        )
        created.append(
            make_lofted_tube(f"Guante | palma.{side}", palm_path, palm_sizes, mats["guante_tela"], collection, segments=20, up_hint=dorsal)
        )

        thumb_pad_pts = [
            wrist.lerp(chains["Thumb"][0], 0.16) - dorsal * 0.003,
            wrist.lerp(chains["Thumb"][0], 0.62) - dorsal * 0.004,
            chains["Thumb"][0].lerp(chains["Thumb"][1], 0.42),
        ]
        created.append(
            make_lofted_tube(
                f"Guante | tenar.{side}",
                thumb_pad_pts,
                [(0.0165, 0.0130), (0.0175, 0.0140), (0.0125, 0.0105)],
                mats["guante_tela"],
                collection,
                segments=12,
                up_hint=dorsal,
            )
        )

        # Molded dark protective knuckle guard across 4 dorsal knuckles
        knuckle_pts = [
            chains["Index"][0] + dorsal * 0.0085 - width_dir * 0.0025,
            chains["Middle"][0] + dorsal * 0.0098,
            chains["Ring"][0] + dorsal * 0.0094,
            chains["Little"][0] + dorsal * 0.0078 + width_dir * 0.0025,
        ]
        created.append(
            make_lofted_tube(
                f"Guante | nudillos.{side}",
                knuckle_pts,
                [(0.0068, 0.0046), (0.0076, 0.0052), (0.0072, 0.0048), (0.0064, 0.0042)],
                mats["guante_nudillos"],
                collection,
                segments=10,
                up_hint=dorsal,
            )
        )

        # Full-finger tactical gloves matching widened feminine finger chains
        for finger, joints in chains.items():
            r_base = {"Index": 0.0084, "Middle": 0.0087, "Ring": 0.0079, "Little": 0.0068, "Thumb": 0.0102}[finger]
            f_path = []
            f_radii = []
            for j, (st, en) in enumerate(zip(joints, joints[1:])):
                t_samples = ((0.0, 1.05), (0.45, 0.96), (0.82, 0.90)) if j == 0 else ((0.0, 0.94), (0.42, 0.87), (0.82, 0.82))
                for t_loc, fac in t_samples:
                    f_path.append(st.lerp(en, t_loc))
                    r = r_base * fac * (1.0 - 0.12 * j)
                    f_radii.append((r, 0.90 * r))
            f_path.append(joints[-1])
            f_radii.append((r_base * 0.45, r_base * 0.40))
            created.append(
                make_lofted_tube(f"Guante | dedo {finger}.{side}", f_path, f_radii, mats["guante_tela"], collection, segments=10, up_hint=dorsal)
            )

    return created


# ---------------------------------------------------------------------------
# 5. Crisp MultiCam Cargo Trousers, Bloused Hem & Coyote Hard-Shell Knee Pads
# ---------------------------------------------------------------------------

def _leg_center_and_radii(rig: bpy.types.Object, side: str, z: float) -> tuple:
    """Compute leg bone centerline and feminine cargo trouser radii at height z."""
    pref = "Left" if side == "L" else "Right"
    hip = rig.matrix_world @ rig.data.bones[pref + "UpperLeg"].head_local
    knee = rig.matrix_world @ rig.data.bones[pref + "LowerLeg"].head_local
    ankle = rig.matrix_world @ rig.data.bones[pref + "Foot"].head_local

    if z >= knee.z:
        t = clamp((z - knee.z) / max(hip.z - knee.z, 1e-4))
        c = knee.lerp(hip, t)
    else:
        t = clamp((z - ankle.z) / max(knee.z - ankle.z, 1e-4))
        c = ankle.lerp(knee, t)

    # Athletic feminine cargo trousers tucked cleanly INSIDE boot collar (z=0.244) with slightly fuller athletic thighs/calves
    stations = (
        (0.185, 0.034, 0.042),  # tucked strictly inside coyote boot inner cavity (zero lace poke-through!)
        (0.228, 0.036, 0.044),  # hidden inside upper shaft below top eyelets
        (0.244, 0.042, 0.048),  # passes cleanly inside padded boot collar rim (z=0.244)
        (0.256, 0.064, 0.070),  # gathers softly immediately above collar rim
        (0.278, 0.075, 0.079),  # natural bloused fabric puff
        (0.308, 0.077, 0.081),  # fuller athletic lower calf
        (0.345, 0.075, 0.079),  # lower calf
        (0.425, 0.074, 0.079),  # fuller mid calf
        (0.505, 0.073, 0.079),  # below knee
        (0.568, 0.077, 0.082),  # knee joint
        (0.655, 0.089, 0.094),  # fuller lower thigh
        (0.755, 0.100, 0.106),  # fuller shapely athletic feminine thigh
        (0.845, 0.106, 0.114),  # fuller upper thigh at hip/crotch junction
    )
    rx, ry = interpolate_smooth(stations, z)
    return c, rx, ry


def build_trousers_and_kneepads(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    mats: dict,
) -> tuple:
    """Build watertight MultiCam cargo trousers (with UG_Camo UVs), bellows pockets,
    and coyote hard-shell knee pads with dual rear retention straps.
    """
    bm = bmesh.new()
    uv_camo = bm.loops.layers.uv.new("UG_Camo")

    # Level trouser waistband at z=1.004 m cleanly under belt with shapely feminine hip/glute curve tapering to slender waist!
    pelvis_zs = [1.004, 0.976, 0.944, 0.910, 0.876, 0.845]
    n_pelv = 48
    pelv_rings = []

    for z in pelvis_zs:
        t_c = clamp((z - 0.845) / (1.004 - 0.845))
        rx = 0.178 - 0.036 * t_c
        ry_f = 0.114 - 0.018 * t_c
        ry_b = 0.129 - 0.025 * t_c
        ring = []
        for i in range(n_pelv):
            a = 2.0 * pi * i / n_pelv
            u, v = sin(a), cos(a)
            x = rx * (abs(u) ** 0.88) * (1.0 if u >= 0 else -1.0)
            glute = 0.015 * exp(-((abs(u) - 0.42) / 0.28) ** 2) * (1.0 - t_c) if v < 0 else 0.0
            crease = 0.0028 * sin(6.0 * a + 22.0 * z) * (1.0 - t_c)
            y = -(ry_f + crease) * (abs(v) ** 0.80) if v >= 0 else (ry_b + glute + crease) * (abs(v) ** 0.82)
            # Keep top waistband ring completely flat & level inside belt; subtle dip only near crotch
            dip_w = (1.0 - smoothstep(0.0, 0.60, t_c)) * 0.012 * exp(-(abs(u) / 0.16) ** 2)
            z_loc = z - dip_w
            ring.append(bm.verts.new((x, y, z_loc)))
        pelv_rings.append(ring)

    for r0, r1 in zip(pelv_rings, pelv_rings[1:]):
        for i in range(n_pelv):
            j = (i + 1) % n_pelv
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    top_c = bm.verts.new(sum((v.co for v in pelv_rings[0]), Vector()) / n_pelv)
    for i in range(n_pelv):
        j = (i + 1) % n_pelv
        bm.faces.new((pelv_rings[0][j], pelv_rings[0][i], top_c))

    bottom_ring = pelv_rings[-1]
    v_front = bottom_ring[0]
    v_back = bottom_ring[24]
    saddle = []
    n_sad = 3
    for k in range(1, n_sad + 1):
        tk = k / (n_sad + 1)
        p = v_front.co.lerp(v_back.co, tk)
        p.x = 0.0
        p.z = 0.816 + 0.014 * ((tk - 0.5) * 2.0) ** 2
        saddle.append(bm.verts.new(p))

    left_top = [bottom_ring[i] for i in range(25)] + list(reversed(saddle))
    right_top = [bottom_ring[i % n_pelv] for i in range(24, 49)] + list(saddle)

    leg_zs = [
        0.818, 0.785, 0.750, 0.715, 0.680, 0.644, 0.610, 0.576, 0.544,
        0.512, 0.480, 0.445, 0.408, 0.370, 0.334, 0.304, 0.282, 0.264,
        0.250, 0.240, 0.224, 0.204, 0.185,
    ]

    for side, sgn, start_loop in (("L", 1.0, left_top), ("R", -1.0, right_top)):
        n_loop = len(start_loop)
        c0, _, _ = _leg_center_and_radii(rig, side, 0.835)
        loop_angles = [atan2(v.co.x - c0.x, -(v.co.y - c0.y)) for v in start_loop]

        prev_loop = start_loop
        for z in leg_zs:
            c, rx, ry = _leg_center_and_radii(rig, side, z)
            new_loop = []
            knee_fold = exp(-((z - 0.556) / 0.080) ** 2)
            blouse_fold = exp(-((z - 0.282) / 0.048) ** 2) * smoothstep(0.246, 0.262, z)
            thigh_fold = exp(-((z - 0.725) / 0.090) ** 2)
            for ang in loop_angles:
                u, v = sin(ang), cos(ang)
                f_val = (
                    0.0046 * knee_fold * sin(58.0 * z + 2.0 * u - 1.2 * v)
                    + 0.0065 * blouse_fold * (0.45 + 0.55 * sin(64.0 * z + 2.8 * sin(ang) + 0.7 * sgn))
                    + 0.0036 * thigh_fold * sin(42.0 * z - 1.8 * v)
                )
                px = c.x + (rx + f_val) * u
                py = c.y - (ry + f_val) * v
                if sgn > 0:
                    px = max(0.005, px)
                else:
                    px = min(-0.005, px)
                pz = z - 0.0055 * blouse_fold * (0.5 + 0.5 * cos(ang * 2.0 + sgn))
                new_loop.append(bm.verts.new((px, py, pz)))

            for i in range(n_loop):
                j = (i + 1) % n_loop
                bm.faces.new((prev_loop[i], prev_loop[j], new_loop[j], new_loop[i]))
            prev_loop = new_loop

        bot_c = bm.verts.new(sum((v.co for v in prev_loop), Vector()) / n_loop)
        for i in range(n_loop):
            j = (i + 1) % n_loop
            bm.faces.new((prev_loop[i], prev_loop[j], bot_c))

    # Assign continuous cylindrical/wrap UG_Camo UV mapping with per-face atan2 seam unwrapping
    for f in bm.faces:
        fc = f.calc_center_median()
        cx = 0.0 if fc.z > 0.83 else (0.14 if fc.x >= 0 else -0.14)
        base_ang = atan2(fc.x - cx, -(fc.y - 0.01))
        for l in f.loops:
            p = l.vert.co
            ang = atan2(p.x - cx, -(p.y - 0.01))
            if ang - base_ang > pi:
                ang -= 2.0 * pi
            elif base_ang - ang > pi:
                ang += 2.0 * pi
            u_c = (ang / (2.0 * pi) + 0.5) * 1.35 + (0.45 if fc.x < 0 else 0.0)
            v_c = (p.z - 0.18) * 1.45
            l[uv_camo].uv = (u_c, v_c)

    trousers_ob = create_closed_mesh("Pantalón | MultiCam piernas", bm, mats["pantalon_camo"], collection, smooth=True)
    created = [trousers_ob]

    bpy.context.view_layer.update()
    inv_tr = trousers_ob.matrix_world.inverted()

    def trace_thigh(side_sgn: float, y: float, z: float) -> float:
        hit, loc, _, _ = trousers_ob.ray_cast(
            inv_tr @ Vector((side_sgn * 0.55, y, z)),
            inv_tr.to_3x3() @ Vector((-side_sgn, 0.0, 0.0)),
        )
        return (trousers_ob.matrix_world @ loc).x if hit else side_sgn * 0.198

    def trace_leg_radial(leg_c: Vector, ang: float, z: float, side_sgn: float) -> Vector:
        d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        ray_dist = 0.145
        if d.x * side_sgn < -0.05:
            max_x_dist = max(0.085, (abs(leg_c.x) - 0.008) / abs(d.x))
            ray_dist = min(ray_dist, max_x_dist)
        origin = Vector((leg_c.x, leg_c.y, z)) + d * ray_dist
        hit, loc, _, _ = trousers_ob.ray_cast(inv_tr @ origin, inv_tr.to_3x3() @ (-d), distance=ray_dist)
        if hit:
            wloc = trousers_ob.matrix_world @ loc
            if wloc.x * side_sgn > 0.002 and (wloc - Vector((leg_c.x, leg_c.y, z))).length < 0.135:
                return wloc
        _, rx, ry = _leg_center_and_radii(rig, "L" if side_sgn > 0 else "R", z)
        return Vector((leg_c.x + rx * sin(ang), leg_c.y - ry * cos(ang), z))

    for side, sgn in (("L", 1.0), ("R", -1.0)):
        # 1. Sculpted MultiCam Bellows Cargo Pockets + Angled Flaps on outer thighs
        for label, z_top, z_bot, depth in (("bolsillo cargo", 0.822, 0.658, 0.019), ("solapa cargo", 0.836, 0.788, 0.025)):
            verts, faces = [], []
            for back in (False, True):
                for j in range(7):
                    vf = j / 6.0
                    for i in range(9):
                        uf = i / 4.0 - 1.0
                        y = 0.008 + uf * (0.052 - 0.004 * vf)
                        z = z_top + (z_bot - z_top) * vf + 0.008 * uf * uf * vf
                        lift = -0.007 if back else 0.003 + depth * (0.28 + 0.72 * (1.0 - uf * uf)) * (0.72 + 0.28 * sin(vf * pi))
                        if not back and label.startswith("bolsillo"):
                            lift -= 0.0055 * exp(-((abs(uf) - 0.45) / 0.14) ** 2) * sin(vf * pi)
                        verts.append((trace_thigh(sgn, y, z) + sgn * lift, y, z))
            for j in range(6):
                for i in range(8):
                    k = j * 9 + i
                    quad = (k, k + 1, k + 10, k + 9)
                    faces.extend((quad, tuple(p + 63 for p in reversed(quad))))
            edge = list(range(9)) + list(range(17, 63, 9)) + list(range(61, 53, -1)) + list(range(45, 0, -9))
            for i, k in enumerate(edge):
                nk = edge[(i + 1) % len(edge)]
                faces.append((nk, k, k + 63, nk + 63))
            p_bm = bmesh.new()
            p_uv = p_bm.loops.layers.uv.new("UG_Camo")
            p_vs = [p_bm.verts.new(v) for v in verts]
            for f in faces:
                nf = p_bm.faces.new([p_vs[idx] for idx in f])
                for l in nf.loops:
                    co = l.vert.co
                    l[p_uv].uv = ((co.y + 0.15) * 1.4, (co.z - 0.18) * 1.45)
            created.append(create_closed_mesh(f"Pantalón | {label}.{side}", p_bm, mats["pantalon_camo"], collection, smooth=True))

        # 2. Coyote Hard-Shell Knee Pads + Cushion Base + 4 Rivets + Dual Rear Straps
        pad_zs = [0.478, 0.502, 0.530, 0.560, 0.590, 0.614, 0.630]
        pad_rings = []
        for idx_z, z in enumerate(pad_zs):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z)
            t_v = sin(pi * (idx_z + 0.25) / (len(pad_zs) - 0.40))
            spread = 1.15 * (0.52 + 0.48 * t_v)
            a_row = [spread * i / 6.0 for i in range(-6, 7)]
            outer_pts, inner_pts = [], []
            for a in a_row:
                surf = trace_leg_radial(c_leg, a, z, sgn)
                out_dir = Vector((sin(a), -cos(a), 0.0)).normalized()
                edge_t = math.sqrt(max(0.0, 1.0 - (a / max(spread, 1e-4)) ** 2))
                lift = 0.0035 + 0.0075 * edge_t * (0.45 + 0.55 * t_v)
                outer_pts.append(tuple(surf + out_dir * lift))
                inner_pts.append(tuple(surf - out_dir * 0.004))
            pad_rings.append(outer_pts + list(reversed(inner_pts)))
        created.append(make_ring_shell(f"Pantalón | base rodillera.{side}", pad_rings, mats["cincha_coyote"], collection, smooth=True))

        cap_zs = [0.490, 0.510, 0.534, 0.560, 0.585, 0.605, 0.620]
        cap_rings = []
        for idx_z, z in enumerate(cap_zs):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z)
            t_v = sin(pi * (idx_z + 0.22) / (len(cap_zs) - 0.44))
            spread = 0.86 * (0.48 + 0.52 * t_v)
            a_row = [spread * i / 6.0 for i in range(-6, 7)]
            outer_pts, inner_pts = [], []
            for a in a_row:
                surf = trace_leg_radial(c_leg, a, z, sgn)
                out_dir = Vector((sin(a), -cos(a), 0.0)).normalized()
                edge_t = math.sqrt(max(0.0, 1.0 - (a / max(spread, 1e-4)) ** 2))
                dome = 0.0085 + 0.0105 * (edge_t ** 0.7) * (0.40 + 0.60 * t_v)
                outer_pts.append(tuple(surf + out_dir * dome))
                inner_pts.append(tuple(surf + out_dir * 0.002))
            cap_rings.append(outer_pts + list(reversed(inner_pts)))
        created.append(make_ring_shell(f"Pantalón | rodillera rígida.{side}", cap_rings, mats["rodillera_coyote"], collection, smooth=True))

        for r_idx, (r_ang, r_z) in enumerate(((-0.54, 0.590), (0.54, 0.590), (-0.52, 0.520), (0.52, 0.520))):
            c_leg, _, _ = _leg_center_and_radii(rig, side, r_z)
            surf_r = trace_leg_radial(c_leg, r_ang, r_z, sgn)
            out_r = Vector((sin(r_ang), -cos(r_ang), 0.0)).normalized()
            r_rot = out_r.to_track_quat("Z", "Y").to_euler("XYZ")
            created.append(
                make_capped_cylinder(
                    f"Pantalón | remache rodillera {r_idx + 1}.{side}",
                    tuple(surf_r + out_r * 0.014),
                    radius=0.0040,
                    depth=0.005,
                    mat=mats["acero_oscuro"],
                    collection=collection,
                    rot_deg=tuple(math.degrees(a) for a in r_rot),
                    verts=10,
                    bevel_width=0.0009,
                    smooth=False,
                )
            )

        for strap_idx, z_mid in ((1, 0.585), (2, 0.506)):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z_mid)
            s_pts = []
            n_st = 22
            for i in range(n_st):
                tf = i / (n_st - 1)
                ang = 1.05 + tf * (2.0 * pi - 2.10)
                surf = trace_leg_radial(c_leg, ang, z_mid, sgn)
                out_dir = Vector((sin(ang), -cos(ang), 0.0)).normalized()
                s_pts.append(surf + out_dir * 0.0036)
            created.append(
                make_lofted_tube(
                    f"Pantalón | correa rodilla {strap_idx}.{side}",
                    s_pts,
                    [(0.0034, 0.0105)] * n_st,
                    mats["cincha_coyote"],
                    collection,
                    segments=8,
                    up_hint=Vector((0.0, 0.0, 1.0)),
                )
            )
            ang_b = sgn * 1.48
            surf_b = trace_leg_radial(c_leg, ang_b, z_mid, sgn)
            out_b = Vector((sin(ang_b), -cos(ang_b), 0.0)).normalized()
            created.append(
                make_beveled_box(
                    f"Pantalón | pasador rodilla {strap_idx}.{side}",
                    tuple(surf_b + out_b * 0.0052),
                    (0.009, 0.020, 0.024),
                    mats["polimero_negro"],
                    collection,
                    bevel_width=0.0018,
                )
            )

    return trousers_ob, created


# ---------------------------------------------------------------------------
# 6. Plate Carrier, 3D MOLLE, Red Crosses, 3x Mags, Trauma Shears, Tourniquet,
#    Compact Backpack + Bedroll, Belt, Holster & Left Thigh IFAK
# ---------------------------------------------------------------------------

def _torso_ray(torso_ob: bpy.types.Object, ang: float, z: float) -> Vector:
    inv = torso_ob.matrix_world.inverted()
    d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
    origin = Vector((0.0, 0.0, z)) + d * 0.55
    hit, loc, _, _ = torso_ob.ray_cast(inv @ origin, inv.to_3x3() @ (-d))
    if hit:
        return torso_ob.matrix_world @ loc
    return Vector(female_torso_point(z, ang, crop_top=True))


def _torso_ray_x(torso_ob: bpy.types.Object, x: float, z: float, front: bool = True) -> Vector:
    inv = torso_ob.matrix_world.inverted()
    y_start = -0.50 if front else 0.50
    d = Vector((0.0, 1.0 if front else -1.0, 0.0))
    hit, loc, _, _ = torso_ob.ray_cast(inv @ Vector((x, y_start, z)), inv.to_3x3() @ d)
    if hit:
        return torso_ob.matrix_world @ loc
    ang = atan2(x, 0.12 if front else -0.12)
    return _torso_ray(torso_ob, ang, z)


def build_curved_stanag_mag(
    name: str,
    base_pos: Vector,
    yaw_deg: float,
    tilt_deg: float,
    mat_body: bpy.types.Material,
    mat_base: bpy.types.Material,
    collection: bpy.types.Collection,
) -> list:
    """Build a realistic curved 30-round 5.56 STANAG rifle magazine with ribs & baseplate."""
    rot_yaw = Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
    rot_tilt = Matrix.Rotation(math.radians(tilt_deg), 4, "X")
    xf = Matrix.Translation(base_pos) @ rot_yaw @ rot_tilt

    n_h = 9
    rings = []
    for j in range(n_h):
        t = j / (n_h - 1)
        lz = t * 0.105
        ly_curve = -0.011 * (t ** 1.8)
        hw = 0.0125
        hd = 0.0265
        prof = [
            (-hw, -hd), (hw, -hd),
            (hw, -hd * 0.45), (hw + 0.0016, -hd * 0.35), (hw + 0.0016, -hd * 0.15), (hw, -hd * 0.05),
            (hw, hd * 0.25), (hw + 0.0016, hd * 0.35), (hw + 0.0016, hd * 0.55), (hw, hd * 0.65),
            (hw, hd), (-hw, hd),
            (-hw, hd * 0.65), (-hw - 0.0016, hd * 0.55), (-hw - 0.0016, hd * 0.35), (-hw, hd * 0.25),
            (-hw, -hd * 0.05), (-hw - 0.0016, -hd * 0.15), (-hw - 0.0016, -hd * 0.35), (-hw, -hd * 0.45),
        ]
        rings.append([tuple(xf @ Vector((px, py + ly_curve, lz))) for px, py in prof])
    mag_body = make_ring_shell(name, rings, mat_body, collection, smooth=False)

    top_pos = xf @ Vector((0.0, -0.011, 0.106))
    plate = make_beveled_box(
        name + " | base",
        tuple(top_pos),
        (0.029, 0.058, 0.009),
        mat_base,
        collection,
        rot_deg=(tilt_deg + 8.0, 0.0, yaw_deg),
        bevel_width=0.0018,
        smooth=False,
    )
    return [mag_body, plate]


def build_tactical_gear(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    torso_ob: bpy.types.Object,
    trousers_ob: bpy.types.Object,
    mats: dict,
) -> tuple:
    """Build Ugeer's coyote plate carrier, 3x mag pouches + 5.56 mags, trauma shears, tourniquet,
    compact medical backpack + red cross + strapped olive bedroll, tactical belt + holster + pouches,
    and left thigh drop-leg IFAK with dual retention straps & buckles.
    """
    created = []
    anchor_z = {}
    belt_z = 0.982

    def add_obj(ob: bpy.types.Object, az: float = None):
        created.append(ob)
        if az is not None:
            anchor_z[ob.name] = az

    def add_list(obs: list, az: float = None):
        for o in obs:
            add_obj(o, az)

    inv_tor = torso_ob.matrix_world.inverted()
    inv_tr = trousers_ob.matrix_world.inverted()

    def shoulder_top_ray(x: float, y: float) -> float:
        hit, loc, _, _ = torso_ob.ray_cast(inv_tor @ Vector((x, y, 1.75)), inv_tor.to_3x3() @ Vector((0.0, 0.0, -1.0)))
        return (torso_ob.matrix_world @ loc).z if hit else 1.415

    def _waist_ray(ang: float, z: float) -> Vector:
        d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        best = _torso_ray(torso_ob, ang, z)
        origin = Vector((0.0, 0.0, z)) + d * 0.55
        hit, loc, _, _ = trousers_ob.ray_cast(inv_tr @ origin, inv_tr.to_3x3() @ (-d))
        if hit:
            wloc = trousers_ob.matrix_world @ loc
            if wloc.xy.length > best.xy.length:
                best = wloc
        return best

    # ------------------------------------------------------------------
    # A. Contoured Coyote Plate Carrier (Front & Back Plates + Shoulder Straps + Cummerbund)
    # ------------------------------------------------------------------
    def build_plate_bag(name: str, front: bool, z_lo: float, z_hi: float, hw_top: float, hw_bot: float, depth: float):
        rings = []
        n_z = 9
        n_x = 9
        for j in range(n_z):
            tz = j / (n_z - 1)
            z = z_lo + tz * (z_hi - z_lo)
            # Taper shoulders cleanly at top of plate bag
            hw = hw_bot + (hw_top - hw_bot) * smoothstep(0.45, 1.0, tz)
            outer_r, inner_r = [], []
            for i in range(n_x):
                tx = (i / (n_x - 1)) * 2.0 - 1.0
                px = tx * hw
                surf = _torso_ray_x(torso_ob, px, z, front=front)
                dir_y = -1.0 if front else 1.0
                edge = math.sqrt(max(0.18, 1.0 - 0.55 * (tx ** 2))) * math.sqrt(max(0.25, 1.0 - 0.65 * ((tz * 2.0 - 1.0) ** 4)))
                lift = 0.005 + depth * edge
                outer_r.append((px, surf.y + dir_y * lift, z))
                inner_r.append((px, surf.y - dir_y * 0.004, z))
            rings.append(outer_r + list(reversed(inner_r)))
        az = 0.5 * (z_lo + z_hi)
        add_obj(make_ring_shell(name, rings, mats["chaleco_coyote"], collection, smooth=True), az=None)
        return az

    build_plate_bag("Portaplacas | placa frontal", True, 1.116, 1.356, 0.095, 0.118, 0.020)
    build_plate_bag("Portaplacas | placa trasera", False, 1.132, 1.372, 0.092, 0.112, 0.016)

    # Padded shoulder straps + routing loops over shoulders
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        strap_pts = []
        for z_f in (1.330, 1.365, 1.392):
            xf = sgn * (0.088 + 0.008 * smoothstep(1.33, 1.40, z_f))
            p = _torso_ray_x(torso_ob, xf, z_f, front=True)
            strap_pts.append(Vector((xf, p.y - 0.011, z_f)))
        sh_x = sgn * 0.096
        for sy in (-0.055, -0.020, 0.015, 0.052):
            sz = shoulder_top_ray(sh_x, sy)
            strap_pts.append(Vector((sh_x, sy, sz + 0.010)))
        for z_b in (1.396, 1.368, 1.338):
            xb = sgn * 0.088
            p = _torso_ray_x(torso_ob, xb, z_b, front=False)
            strap_pts.append(Vector((xb, p.y + 0.010, z_b)))

        add_obj(
            make_lofted_tube(
                f"Portaplacas | tirante.{side}",
                strap_pts,
                [(0.006, 0.022)] * len(strap_pts),
                mats["chaleco_coyote"],
                collection,
                segments=10,
                up_hint=Vector((1.0, 0.0, 0.0)),
            )
        )
        # Shoulder sleeve pad
        pad_pts = strap_pts[2:7]
        add_obj(
            make_lofted_tube(
                f"Portaplacas | hombrera.{side}",
                pad_pts,
                [(0.009, 0.026)] * len(pad_pts),
                mats["cincha_coyote"],
                collection,
                segments=10,
                up_hint=Vector((1.0, 0.0, 0.0)),
            )
        )

        # Side cummerbund wrapping ribs between front & back plates (z = 1.128 .. 1.226)
        cumb_rings = []
        for zc in (1.128, 1.158, 1.192, 1.224):
            outer_c, inner_c = [], []
            for i in range(11):
                tf = i / 10.0
                ang = sgn * (0.62 + tf * 1.85)
                surf = _torso_ray(torso_ob, ang, zc)
                out = Vector((sin(ang), -cos(ang), 0.0)).normalized()
                outer_c.append(tuple(surf + out * 0.009))
                inner_c.append(tuple(surf - out * 0.004))
            cumb_rings.append(outer_c + list(reversed(inner_c)))
        add_obj(make_ring_shell(f"Portaplacas | faja lateral.{side}", cumb_rings, mats["chaleco_coyote"], collection, smooth=True))

        # Horizontal MOLLE webbing rows along side cummerbund
        for mz in (1.148, 1.198):
            m_pts = []
            for i in range(9):
                ang = sgn * (0.78 + (i / 8.0) * 1.48)
                surf = _torso_ray(torso_ob, ang, mz)
                out = Vector((sin(ang), -cos(ang), 0.0)).normalized()
                m_pts.append(surf + out * 0.0115)
            add_obj(make_lofted_tube(f"MOLLE | lateral {int(mz*1000)}.{side}", m_pts, [(0.0032, 0.009)] * len(m_pts), mats["cincha_coyote"], collection, segments=6, up_hint=Vector((0.0, 0.0, 1.0))))

    # 3D Horizontal MOLLE Webbing across Front Chest Plate + Original Coyote Velcro & Red Cross Medic Patch!
    for mz in (1.280, 1.318):
        m_pts = []
        for i in range(9):
            px = -0.088 + 0.176 * (i / 8.0)
            p = _torso_ray_x(torso_ob, px, mz, front=True)
            m_pts.append(Vector((px, p.y - 0.024, mz)))
        add_obj(make_lofted_tube(f"MOLLE | pecho {int(mz*1000)}", m_pts, [(0.0032, 0.0085)] * len(m_pts), mats["cincha_coyote"], collection, segments=6, up_hint=Vector((0.0, 0.0, 1.0))))

    front_c = _torso_ray_x(torso_ob, 0.0, 1.300, front=True)
    add_obj(make_beveled_box("Portaplacas | velcro pecho", (0.0, front_c.y - 0.025, 1.300), (0.072, 0.008, 0.056), mats["velcro_coyote"], collection, rot_deg=(12.0, 0.0, 0.0), bevel_width=0.002), az=1.300)
    add_obj(make_beveled_box("Portaplacas | cruz pecho V", (0.0, front_c.y - 0.029, 1.300), (0.014, 0.005, 0.038), mats["cruz_roja"], collection, rot_deg=(12.0, 0.0, 0.0), bevel_width=0.0012), az=1.300)
    add_obj(make_beveled_box("Portaplacas | cruz pecho H", (0.0, front_c.y - 0.029, 1.300), (0.038, 0.005, 0.014), mats["cruz_roja"], collection, rot_deg=(12.0, 0.0, 0.0), bevel_width=0.0012), az=1.300)

    # 3 Front Coyote Mag Pouches with Velcro Squares & Curved Ribbed 5.56 Magazines (original clean vest silhouette!)
    for idx_m, mx in enumerate((-0.070, 0.0, 0.070)):
        pm = _torso_ray_x(torso_ob, mx, 1.168, front=True)
        yaw_m = -mx * 85.0
        add_obj(
            make_beveled_box(
                f"Portacargador | bolsa {idx_m + 1}",
                (mx, pm.y - 0.032, 1.168),
                (0.062, 0.038, 0.106),
                mats["chaleco_coyote"],
                collection,
                rot_deg=(-4.0, 0.0, yaw_m),
                bevel_width=0.005,
            ),
            az=1.168,
        )
        add_obj(
            make_beveled_box(
                f"Portacargador | velcro {idx_m + 1}",
                (mx, pm.y - 0.050, 1.178),
                (0.048, 0.007, 0.052),
                mats["velcro_coyote"],
                collection,
                rot_deg=(-4.0, 0.0, yaw_m),
                bevel_width=0.0018,
            ),
            az=1.168,
        )
        # Ribbed curved 5.56 STANAG magazine rising cleanly out of pouch top
        add_list(
            build_curved_stanag_mag(
                f"Cargador 5.56 {idx_m + 1}",
                Vector((mx, pm.y - 0.032, 1.165)),
                yaw_deg=yaw_m,
                tilt_deg=-5.0,
                mat_body=mats["cargador_556"],
                mat_base=mats["polimero_negro"],
                collection=collection,
            ),
            az=1.190,
        )

    # 3D Medical Trauma Shears tucked at Left-Upper Chest (per Ugeer_Front3Q_Detail!)
    sh_p = _torso_ray_x(torso_ob, 0.064, 1.248, front=True)
    # Angled metallic blade shaft tucked cleanly inside MOLLE behind third mag pouch
    add_obj(
        make_beveled_box(
            "Tijeras | hojas",
            (0.066, sh_p.y - 0.022, 1.246),
            (0.016, 0.007, 0.088),
            mats["acero_oscuro"],
            collection,
            rot_deg=(-10.0, -24.0, 8.0),
            bevel_width=0.0015,
            smooth=False,
        ),
        az=1.26,
    )
    # Twin black polymer finger-ring handles rising clearly beside chest cross
    for h_off_x, h_off_z, rad_h in ((-0.010, 0.042, 0.013), (0.015, 0.032, 0.015)):
        ring_pts = []
        base_r = Vector((0.080 + h_off_x, sh_p.y - 0.042, 1.258 + h_off_z))
        for k in range(12):
            th = 2.0 * pi * k / 12.0
            ring_pts.append(base_r + Vector((rad_h * cos(th), 0.004 * sin(th), rad_h * 1.15 * sin(th))))
        add_obj(make_lofted_tube(f"Tijeras | aro.{int(rad_h*1000)}", ring_pts, [(0.0032, 0.0032)] * len(ring_pts), mats["polimero_negro"], collection, segments=8, up_hint=Vector((0.0, -1.0, 0.0)), closed=True), az=1.28)

    # Left Flank CAT Tourniquet & Side Pouch (+X side, ang = +1.15 rad)
    ang_tq = 1.12
    surf_tq = _torso_ray(torso_ob, ang_tq, 1.175)
    out_tq = Vector((sin(ang_tq), -cos(ang_tq), 0.0)).normalized()
    add_obj(make_beveled_box("Torniquete | cuerpo.L", tuple(surf_tq + out_tq * 0.022), (0.034, 0.028, 0.092), mats["polimero_negro"], collection, rot_deg=(0.0, 0.0, math.degrees(ang_tq)), bevel_width=0.005), az=1.175)
    add_obj(make_beveled_box("Torniquete | tira roja.L", tuple(surf_tq + out_tq * 0.036 + Vector((0.0, 0.0, 0.034))), (0.024, 0.010, 0.018), mats["cruz_roja"], collection, rot_deg=(0.0, 0.0, math.degrees(ang_tq)), bevel_width=0.002), az=1.175)

    # ------------------------------------------------------------------
    # B. Compact Rear Medical Backpack + Red Cross + Strapped Rolled Olive Bedroll
    #    (Snug depth 0.084 m, narrower than shoulders so OTS reticle stays 100% clear!)
    # ------------------------------------------------------------------
    back_mid = _torso_ray(torso_ob, pi, 1.25)
    pack_y0 = back_mid.y - 0.008
    pk_lo, pk_hi = 1.132, 1.396
    pk_mid = 0.5 * (pk_lo + pk_hi)
    pk_depth = 0.084

    pk_zs = [pk_lo + i * (pk_hi - pk_lo) / 10.0 for i in range(11)]
    pk_rings = []
    for zp in pk_zs:
        tn = (zp - pk_mid) / (0.5 * (pk_hi - pk_lo))
        top_taper = 1.0 - 0.14 * max(0.0, tn) ** 2
        bulge = math.sqrt(max(0.20, 1.0 - 0.72 * (tn ** 4)))
        hw = 0.098 * top_taper * (0.90 + 0.10 * bulge)
        dp = pk_depth * (0.76 + 0.24 * bulge)
        ring = []
        for i in range(28):
            a = 2.0 * pi * i / 28
            u, v = sin(a), cos(a)
            lx = hw * (abs(u) ** 0.54) * (1.0 if u >= 0 else -1.0)
            crease = 0.0020 * sin(6.0 * a + 20.0 * zp) * bulge if v > 0.2 else 0.0
            ly = pack_y0 + dp * (0.5 + 0.5 * (abs(v) ** 0.54) * (1.0 if v >= 0 else -1.0)) + crease
            ring.append((lx, ly, zp))
        pk_rings.append(ring)
    add_obj(make_ring_shell("Mochila | cuerpo principal", pk_rings, mats["chaleco_coyote"], collection, smooth=True), az=pk_mid)

    # Secondary outer pocket on backpack lower half + 3D MOLLE strips + upper Velcro & Red Cross!
    op_y = pack_y0 + pk_depth + 0.010
    add_obj(make_beveled_box("Mochila | bolsillo frontal", (0.0, op_y, 1.224), (0.160, 0.036, 0.140), mats["chaleco_coyote"], collection, bevel_width=0.009), az=pk_mid)
    for zm in (1.176, 1.208, 1.240, 1.272):
        add_obj(make_beveled_box(f"Mochila | MOLLE {int(zm*1000)}", (0.0, op_y + 0.017, zm), (0.144, 0.008, 0.014), mats["cincha_coyote"], collection, bevel_width=0.002), az=pk_mid)

    add_obj(make_beveled_box("Mochila | velcro cruz", (0.0, pack_y0 + pk_depth + 0.003, 1.335), (0.068, 0.008, 0.056), mats["velcro_coyote"], collection, rot_deg=(-4.0, 0.0, 0.0), bevel_width=0.002), az=pk_mid)
    add_obj(make_beveled_box("Mochila | cruz V", (0.0, pack_y0 + pk_depth + 0.007, 1.335), (0.014, 0.005, 0.038), mats["cruz_roja"], collection, rot_deg=(-4.0, 0.0, 0.0), bevel_width=0.0012), az=pk_mid)
    add_obj(make_beveled_box("Mochila | cruz H", (0.0, pack_y0 + pk_depth + 0.007, 1.335), (0.038, 0.005, 0.014), mats["cruz_roja"], collection, rot_deg=(-4.0, 0.0, 0.0), bevel_width=0.0012), az=pk_mid)

    # Top handle & side compression straps
    hdl_pts = [(-0.036, pack_y0 + 0.030, pk_hi - 0.006), (-0.028, pack_y0 + 0.034, pk_hi + 0.020), (0.0, pack_y0 + 0.036, pk_hi + 0.026), (0.028, pack_y0 + 0.034, pk_hi + 0.020), (0.036, pack_y0 + 0.030, pk_hi - 0.006)]
    add_obj(make_lofted_tube("Mochila | asa superior", hdl_pts, [(0.008, 0.0035)] * len(hdl_pts), mats["cincha_coyote"], collection, segments=8, up_hint=Vector((0.0, 1.0, 0.0))), az=pk_hi - 0.03)

    # Rolled Olive Blanket / Bedroll strapped underneath backpack (z = 1.088 m)
    roll_y = pack_y0 + 0.048
    roll_z = 1.088
    roll_r = 0.035
    add_obj(make_capped_cylinder("Esterilla | rollo oliva", (0.0, roll_y, roll_z), radius=roll_r, depth=0.196, mat=mats["esterilla_oliva"], collection=collection, rot_deg=(0.0, 90.0, 0.0), verts=22, bevel_width=0.006), az=roll_z)
    # Recessed inner roll spiral detail rings at both ends + 2 vertical coyote retention straps & buckles!
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        add_obj(make_capped_cylinder(f"Esterilla | núcleo.{side}", (sgn * 0.097, roll_y, roll_z), radius=0.020, depth=0.006, mat=mats["velcro_coyote"], collection=collection, rot_deg=(0.0, 90.0, 0.0), verts=14, bevel_width=0.001), az=roll_z)
        st_x = sgn * 0.062
        st_pts = []
        for k in range(13):
            th = -pi * 0.55 + (k / 12.0) * (pi * 1.45)
            st_pts.append(Vector((st_x, roll_y + (roll_r + 0.0035) * cos(th), roll_z + (roll_r + 0.0035) * sin(th))))
        add_obj(make_lofted_tube(f"Esterilla | cinta.{side}", st_pts, [(0.0095, 0.0035)] * len(st_pts), mats["cincha_coyote"], collection, segments=8, up_hint=Vector((1.0, 0.0, 0.0))), az=roll_z + 0.02)
        add_obj(make_beveled_box(f"Esterilla | hebilla.{side}", (st_x, roll_y + roll_r + 0.005, roll_z + 0.010), (0.024, 0.010, 0.026), mats["polimero_negro"], collection, bevel_width=0.002, smooth=False), az=roll_z + 0.02)

    # ------------------------------------------------------------------
    # C. Tactical Belt, Right Hip Pistol Holster, Left Hip Pouches & Left Thigh IFAK
    # ------------------------------------------------------------------
    bm_belt = bmesh.new()
    segs_b = 48
    belt_loops = []
    for z_off, rad_off in (
        (-0.022, -0.004), (-0.022, 0.0065), (-0.018, 0.0092),
        (0.018, 0.0092), (0.022, 0.0065), (0.022, -0.004),
    ):
        lp = []
        for i in range(segs_b):
            a = 2.0 * pi * i / segs_b
            surf = _waist_ray(a, belt_z + z_off)
            out = Vector((sin(a), -cos(a), 0.0)).normalized()
            lp.append(bm_belt.verts.new(surf + out * rad_off))
        belt_loops.append(lp)
    for j in range(len(belt_loops)):
        l0 = belt_loops[j]
        l1 = belt_loops[(j + 1) % len(belt_loops)]
        for i in range(segs_b):
            ni = (i + 1) % segs_b
            bm_belt.faces.new((l0[i], l0[ni], l1[ni], l1[i]))
    add_obj(create_closed_mesh("Cinturón | cuero táctico", bm_belt, mats["cinturon_cuero"], collection, smooth=True))

    front_b = _waist_ray(0.0, belt_z)
    add_obj(make_beveled_box("Cinturón | hebilla", (0.0, front_b.y - 0.010, belt_z), (0.054, 0.014, 0.048), mats["acero_oscuro"], collection, bevel_width=0.0025, smooth=False), az=belt_z)

    # Right Hip (-X, ang = -1.42) Molded Polymer Pistol Holster + Holstered Sidearm Grip
    ang_hol = -1.42
    surf_hol = _waist_ray(ang_hol, belt_z - 0.055)
    out_hol = Vector((sin(ang_hol), -cos(ang_hol), 0.0)).normalized()
    yaw_hol = math.degrees(ang_hol)
    add_obj(make_beveled_box("Funda | plataforma.R", tuple(surf_hol + out_hol * 0.012), (0.058, 0.016, 0.095), mats["polimero_negro"], collection, rot_deg=(0.0, 0.0, yaw_hol), bevel_width=0.003), az=belt_z - 0.04)
    add_obj(make_beveled_box("Funda | cuerpo pistola.R", tuple(surf_hol + out_hol * 0.028), (0.034, 0.074, 0.128), mats["guante_nudillos"], collection, rot_deg=(-8.0, 0.0, yaw_hol), bevel_width=0.005), az=belt_z - 0.05)
    add_obj(make_beveled_box("Funda | empuñadura.R", tuple(surf_hol + out_hol * 0.028 + Vector((0.0, 0.032, 0.068))), (0.028, 0.042, 0.066), mats["polimero_negro"], collection, rot_deg=(-22.0, 0.0, yaw_hol), bevel_width=0.004), az=belt_z - 0.02)

    # Left Hip (+X, ang = +1.36) Double Dark Utility Pouches
    for p_idx, ang_hp in enumerate((1.16, 1.56)):
        surf_hp = _waist_ray(ang_hp, belt_z - 0.008)
        out_hp = Vector((sin(ang_hp), -cos(ang_hp), 0.0)).normalized()
        add_obj(make_beveled_box(f"Estuche cadera | bolsa {p_idx + 1}.L", tuple(surf_hp + out_hp * 0.020), (0.044, 0.036, 0.084), mats["cinturon_cuero"], collection, rot_deg=(0.0, 0.0, math.degrees(ang_hp)), bevel_width=0.005), az=belt_z)

    # Left Thigh Drop-Leg IFAK Medical Bag + Belt Hanger + Dual Horizontal Thigh Straps & Buckles (+X)
    # Raycast directly onto left outer trouser thigh so IFAK & straps hug leg cleanly!
    def thigh_ray(ang: float, z: float) -> Vector:
        c_leg, rx, ry = _leg_center_and_radii(rig, "L", z)
        d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        ray_dist = 0.145
        if d.x < -0.05:
            # Never cross midline onto Right leg when raycasting inner side of Left thigh!
            ray_dist = min(ray_dist, max(0.072, (c_leg.x - 0.008) / (-d.x)))
        origin = Vector((c_leg.x, c_leg.y, z)) + d * ray_dist
        hit, loc, _, _ = trousers_ob.ray_cast(inv_tr @ origin, inv_tr.to_3x3() @ (-d), distance=ray_dist)
        if hit:
            wloc = trousers_ob.matrix_world @ loc
            if wloc.x >= 0.006 and (wloc - Vector((c_leg.x, c_leg.y, z))).length < 0.130:
                return wloc
        return Vector((c_leg.x + rx * sin(ang), c_leg.y - ry * cos(ang), z))

    ifak_z = 0.748
    ifak_surf = thigh_ray(pi * 0.50, ifak_z)
    # Vertical hanger strap descending from belt to thigh IFAK
    hang_pts = [
        _waist_ray(1.55, belt_z - 0.010) + Vector((0.012, 0.0, 0.0)),
        thigh_ray(pi * 0.50, 0.875) + Vector((0.010, 0.0, 0.0)),
        ifak_surf + Vector((0.014, 0.0, 0.048)),
    ]
    add_obj(make_lofted_tube("Bolso muslo | tirante.L", hang_pts, [(0.0045, 0.016)] * 3, mats["cincha_coyote"], collection, segments=8, up_hint=Vector((0.0, 1.0, 0.0))), az=0.86)
    add_obj(make_beveled_box("Bolso muslo | hebilla tirante.L", tuple(hang_pts[1] + Vector((0.004, 0.0, 0.0))), (0.010, 0.036, 0.026), mats["polimero_negro"], collection, bevel_width=0.002, smooth=False), az=0.84)

    # Rounded zippered coyote Cordura IFAK body + clasp strap + dark red cross patch
    ifak_c = ifak_surf + Vector((0.016, 0.0, 0.0))
    add_obj(make_beveled_box("Bolso muslo | cuerpo IFAK.L", tuple(ifak_c), (0.056, 0.112, 0.132), mats["chaleco_coyote"], collection, bevel_width=0.012), az=ifak_z)
    add_obj(make_beveled_box("Bolso muslo | tapa frontal.L", tuple(ifak_c + Vector((0.022, 0.0, -0.004))), (0.018, 0.092, 0.106), mats["cincha_coyote"], collection, bevel_width=0.005), az=ifak_z)
    add_obj(make_beveled_box("Bolso muslo | cierre vertical.L", tuple(ifak_c + Vector((0.030, 0.0, 0.002))), (0.012, 0.026, 0.114), mats["polimero_negro"], collection, bevel_width=0.003), az=ifak_z)
    add_obj(make_beveled_box("Bolso muslo | cruz V.L", tuple(ifak_c + Vector((0.032, 0.0, 0.026))), (0.006, 0.011, 0.032), mats["cruz_roja"], collection, bevel_width=0.0012), az=ifak_z)
    add_obj(make_beveled_box("Bolso muslo | cruz H.L", tuple(ifak_c + Vector((0.032, 0.0, 0.026))), (0.006, 0.032, 0.011), mats["cruz_roja"], collection, bevel_width=0.0012), az=ifak_z)

    # Dual horizontal thigh retention straps wrapping 360 deg around left thigh + side-release buckles!
    for s_idx, zs in ((1, 0.785), (2, 0.712)):
        ts_pts = []
        n_ts = 26
        c_leg, _, _ = _leg_center_and_radii(rig, "L", zs)
        for i in range(n_ts):
            ang = 2.0 * pi * i / n_ts
            surf = thigh_ray(ang, zs)
            out_d = Vector((surf.x - c_leg.x, surf.y - c_leg.y, 0.0)).normalized()
            ts_pts.append(surf + out_d * 0.0042)
        add_obj(make_lofted_tube(f"Bolso muslo | correa {s_idx}.L", ts_pts, [(0.0040, 0.012)] * len(ts_pts), mats["cincha_coyote"], collection, segments=8, up_hint=Vector((0.0, 0.0, 1.0)), closed=True), az=zs)
        b_surf = thigh_ray(0.35, zs)
        add_obj(make_beveled_box(f"Bolso muslo | hebilla {s_idx}.L", tuple(b_surf + Vector((0.005, -0.006, 0.0))), (0.028, 0.014, 0.028), mats["polimero_negro"], collection, rot_deg=(0.0, 0.0, 20.0), bevel_width=0.0025, smooth=False), az=zs)

    return created, anchor_z


# ---------------------------------------------------------------------------
# 7. Combine & Continuous 360-Degree Waist/Thigh Skinning (<=4 Influences)
# ---------------------------------------------------------------------------

def waist_torso_weights(z: float) -> dict:
    """Continuous 360-degree 3-bone waist gradient (Hips -> Spine -> Chest) with zero abrupt cuts.

    Shared identically across sculpted midriff, crop top, plate carrier, pouches, shears,
    tourniquet, backpack, bedroll, and tactical belt.
    """
    w_hips = 1.0 - smoothstep(0.87, 1.13, z)
    w_chest = smoothstep(1.06, 1.32, z)
    w_spine = max(0.0, 1.0 - w_hips - w_chest)
    return {"Hips": w_hips, "Spine": w_spine, "Chest": w_chest}


def combine_parts(parts: list, collection: bpy.types.Collection, mesh_name: str) -> tuple:
    """Merge editable sculpted parts into one triangulated game mesh preserving custom UV layers."""
    result = bmesh.new()
    slots = []
    part_tag = result.verts.layers.int.new("Part")
    uv_names = ("UG_Frente", "UG_RestMask", "UG_Camo")
    uv_dests = {n: result.loops.layers.uv.new(n) for n in uv_names}
    depsgraph = bpy.context.evaluated_depsgraph_get()

    for idx, obj in enumerate(parts):
        if obj.type not in {"MESH", "CURVE"}:
            continue
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        if not me or len(me.polygons) == 0:
            ev.to_mesh_clear()
            continue
        mat_indices = []
        for m in obj.data.materials:
            if m not in slots:
                slots.append(m)
            mat_indices.append(slots.index(m))

        src_uvs = [(me.uv_layers.get(n), uv_dests[n]) for n in uv_names if me.uv_layers.get(n)]
        v_map = []
        for v in me.vertices:
            nv = result.verts.new(obj.matrix_world @ v.co)
            nv[part_tag] = idx
            v_map.append(nv)
        for poly in me.polygons:
            try:
                f = result.faces.new([v_map[vi] for vi in poly.vertices])
            except ValueError:
                continue
            f.material_index = mat_indices[poly.material_index] if mat_indices else 0
            f.smooth = poly.use_smooth
            for src_uv, dst_uv in src_uvs:
                for loop, li in zip(f.loops, poly.loop_indices):
                    loop[dst_uv].uv = src_uv.data[li].uv
        ev.to_mesh_clear()

    bmesh.ops.triangulate(result, faces=list(result.faces))
    bmesh.ops.dissolve_degenerate(result, dist=1e-5, edges=list(result.edges))
    bmesh.ops.triangulate(result, faces=list(result.faces))
    bmesh.ops.recalc_face_normals(result, faces=list(result.faces))
    result.verts.ensure_lookup_table()
    categories = [v[part_tag] for v in result.verts]

    me = bpy.data.meshes.new(mesh_name)
    result.to_mesh(me)
    result.free()
    for m in slots:
        me.materials.append(m)
    ob = bpy.data.objects.new(mesh_name, me)
    collection.objects.link(ob)
    return ob, categories


def skin_ugeer(
    mesh_ob: bpy.types.Object,
    rig: bpy.types.Object,
    categories: list,
    parts: list,
    anchor_z: dict,
):
    """Assign normalized <=4-influence Humanoid vertex weights with continuous waist & shoulder blending."""
    deform_bones = [b.name for b in rig.data.bones if b.use_deform]
    for bname in deform_bones:
        mesh_ob.vertex_groups.new(name=bname)

    joints = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}
    belt_z = 0.982

    for vert, cat in zip(mesh_ob.data.vertices, categories):
        part = parts[cat].name
        co = vert.co
        side = "Left" if part.endswith(".L") else "Right" if part.endswith(".R") else ("Left" if co.x >= 0.0 else "Right")
        weights = {}

        if part.startswith(("Casco |", "Auricular |", "Visor |")):
            if part.startswith("Casco | barbuquejo") or part.startswith("Casco | ajuste"):
                w_h = smoothstep(1.481, 1.531, co.z)
                weights = {"Head": w_h, "Neck": 1.0 - w_h}
            else:
                weights = {"Head": 1.0}
        elif part.startswith("Pelo |"):
            # Sleek medium-short layered hair follows Head cleanly with smooth lower-nape Neck blend
            w_h = smoothstep(1.475, 1.545, co.z)
            w_c = (1.0 - smoothstep(1.430, 1.485, co.z)) * 0.25
            w_n = max(0.0, 1.0 - w_h - w_c)
            weights = {"Head": w_h, "Neck": w_n, "Chest": w_c}
        elif part.startswith("Rostro"):
            # Smooth continuous Chest -> Neck -> Head gradient across clavicles/trapezius/jawline
            w_h = smoothstep(1.468, 1.522, co.z)
            w_n = smoothstep(1.375, 1.448, co.z)
            weights = {"Head": w_h, "Neck": (1.0 - w_h) * w_n, "Chest": (1.0 - w_h) * (1.0 - w_n)}
        elif part.startswith(("Torso |", "Top |")):
            w_base = waist_torso_weights(co.z)
            if co.z > 1.31 and abs(co.x) > 0.118:
                s_side = "Left" if co.x >= 0.0 else "Right"
                t_sh = smoothstep(0.118, 0.175, abs(co.x)) * smoothstep(1.31, 1.41, co.z)
                w_sh = 0.55 * t_sh
                w_ua = 0.22 * t_sh * smoothstep(0.150, 0.180, abs(co.x))
                rem = max(0.0, 1.0 - w_sh - w_ua)
                weights = {k: v * rem for k, v in w_base.items()}
                weights[s_side + "Shoulder"] = w_sh
                if w_ua > 0.01:
                    weights[s_side + "UpperArm"] = w_ua
            elif co.z > 1.385:
                t_n = smoothstep(1.385, 1.435, co.z) * (1.0 - smoothstep(0.065, 0.130, abs(co.x)))
                weights = {"Neck": 0.48 * t_n, "Chest": 1.0 - 0.48 * t_n}
            else:
                weights = w_base
        elif part.startswith(("Portaplacas |", "MOLLE |", "Cinturón |")):
            w_base = waist_torso_weights(co.z)
            if part.startswith(("Portaplacas | tirante", "Portaplacas | hombrera")) and co.z > 1.36:
                s_side = "Left" if co.x >= 0.0 else "Right"
                t_sh = smoothstep(1.36, 1.43, co.z) * 0.22
                weights = {k: v * (1.0 - t_sh) for k, v in w_base.items()}
                weights[s_side + "Shoulder"] = t_sh
            else:
                weights = w_base
        elif part.startswith(("Portacargador |", "Cargador", "Estuche médico |", "Tijeras |", "Torniquete |", "Mochila |", "Esterilla |", "Funda |", "Estuche cadera |")):
            az = anchor_z.get(part, belt_z)
            z_eff = 0.25 * co.z + 0.75 * az
            weights = waist_torso_weights(z_eff)
        elif part.startswith("Bolso muslo |"):
            if "tirante" in part and co.z > 0.85:
                w_hip = smoothstep(0.85, 0.96, co.z)
                weights = {"Hips": w_hip, "LeftUpperLeg": 1.0 - w_hip}
            else:
                weights = {"LeftUpperLeg": 1.0}
        elif part.startswith(("Brazo.", "Manga |", "Venda |", "Reloj |", "Guante |")):
            if part.startswith("Guante | dedo "):
                finger = part.split("dedo ")[1].split(".")[0]
                jnames = [side + finger + j for j in ("Proximal", "Intermediate", "Distal")]
                weights = {jn: 1.0 / (0.003 + (co - joints[jn]).length) ** 4 for jn in jnames}
            elif part.startswith(("Guante | palma", "Guante | nudillos", "Guante | tenar")):
                wr = joints[side + "Hand"]
                el = joints[side + "LowerArm"]
                lower = (wr - el).normalized()
                t_wr = smoothstep(-0.022, 0.015, (co - wr).dot(lower))
                weights = {side + "Hand": t_wr, side + "LowerArm": 1.0 - t_wr}
            elif part.startswith(("Guante | puño", "Guante | correa", "Reloj |")):
                wr = joints[side + "Hand"]
                el = joints[side + "LowerArm"]
                lower = (wr - el).normalized()
                t_wr = smoothstep(-0.028, 0.018, (co - wr).dot(lower))
                weights = {side + "Hand": 0.45 * t_wr, side + "LowerArm": 1.0 - 0.45 * t_wr}
            else:
                sh, el, wr = [joints[side + k] for k in ("UpperArm", "LowerArm", "Hand")]
                upper = (el - sh).normalized()
                lower = (wr - el).normalized()
                sgn_s = 1.0 if side == "Left" else -1.0
                # Anatomical spherical deltoid-cap skinning: measure progression primarily along the lateral
                # clavicle-to-deltoid axis (not steep 45-deg downward A-pose upper-arm vector!) so the top
                # of the bare deltoid rotates smoothly as a round ball during 80-deg forward arm flexion
                # instead of pinning flat to Shoulder/Chest and creating a square corner kink!
                sh_axis = Vector((sgn_s * 0.94, 0.0, -0.34)).normalized()
                s_proj = (co - sh).dot(sh_axis)
                t_sh = 1.0 - smoothstep(-0.048, 0.026, s_proj)
                t_chest = 1.0 - smoothstep(-0.082, -0.012, s_proj)
                t_el = smoothstep(-0.052, 0.052, (co - el).dot(upper))
                t_wr = smoothstep(-0.028, 0.020, (co - wr).dot(lower))
                w_ch = 0.50 * t_chest
                w_clav = max(0.0, t_sh - w_ch)
                w_ua = max(0.0, 1.0 - t_sh - t_el)
                w_la = max(0.0, t_el - t_wr)
                w_ha = t_wr
                weights = {
                    "Chest": w_ch,
                    side + "Shoulder": w_clav,
                    side + "UpperArm": w_ua,
                    side + "LowerArm": w_la,
                    side + "Hand": w_ha,
                }
        elif part.startswith("Bota |"):
            toe = 1.0 - smoothstep(-0.114, -0.058, co.y)
            shin = smoothstep(0.116, 0.222, co.z) * 0.88
            weights = {
                side + "Toes": toe,
                side + "LowerLeg": shin,
                side + "Foot": max(0.0, 1.0 - toe - shin),
            }
        elif part.startswith("Pantalón |"):
            s_leg = "Left" if co.x >= 0.0 else "Right"
            w_hip = smoothstep(0.818, 0.960, co.z)
            w_wt = waist_torso_weights(co.z)
            w_shin = 1.0 - smoothstep(0.495, 0.640, co.z)
            w_thigh = max(0.0, 1.0 - w_hip - w_shin)
            weights = {
                "Hips": w_hip * (w_wt["Hips"] if co.z > 0.90 else 1.0),
                "Spine": w_hip * (w_wt["Spine"] if co.z > 0.90 else 0.0),
                s_leg + "UpperLeg": w_thigh,
                s_leg + "LowerLeg": w_shin,
            }
            if 0.77 < co.z < 0.93 and abs(co.x) < 0.042:
                opp = "Right" if s_leg == "Left" else "Left"
                cf = 0.5 * (1.0 - smoothstep(0.0, 0.042, abs(co.x)))
                t_val = weights[s_leg + "UpperLeg"]
                weights[s_leg + "UpperLeg"] = t_val * (1.0 - cf)
                weights[opp + "UpperLeg"] = t_val * cf
        else:
            weights = waist_torso_weights(co.z)

        clean = [(k, v) for k, v in weights.items() if v >= 0.01 and k in mesh_ob.vertex_groups]
        clean.sort(key=lambda item: item[1], reverse=True)
        clean = clean[:4]
        if not clean:
            clean = [("Spine", 1.0)]
        total = sum(v for _, v in clean)
        for bname, val in clean:
            mesh_ob.vertex_groups[bname].add([vert.index], val / total, "REPLACE")

    mesh_ob.parent = rig
    mod = mesh_ob.modifiers.new("Deformación Humanoid", "ARMATURE")
    mod.object = rig
    mod.use_deform_preserve_volume = True


# ---------------------------------------------------------------------------
# 8. Studio Multi-Angle & Stress-Pose Review Renders (Cycles CPU)
# ---------------------------------------------------------------------------

def render_review_suite(body: bpy.types.Object, visor: bpy.types.Object, rig: bpy.types.Object, out_dir: Path, samples: int = 24):
    """Render full diagnostic sheets including both Ugeer_Body and Ugeer_Visor."""
    out_dir.mkdir(parents=True, exist_ok=True)
    studio = bpy.data.scenes.new("Revisión Ugeer")
    studio.collection.objects.link(body)
    studio.collection.objects.link(visor)
    studio.collection.objects.link(rig)

    studio.world = bpy.data.worlds.new("Estudio Ugeer")
    if studio.world.node_tree:
        wnt = studio.world.node_tree
        wbg = next((n for n in wnt.nodes if n.type == "BACKGROUND"), None)
        if wbg:
            wbg.inputs["Color"].default_value = (0.10, 0.105, 0.115, 1.0)
            wbg.inputs["Strength"].default_value = 0.78
    else:
        studio.world.color = (0.10, 0.105, 0.115)

    studio.render.engine = "CYCLES"
    studio.cycles.device = "CPU"
    studio.cycles.samples = samples
    studio.cycles.use_denoising = True
    studio.view_settings.view_transform = "Khronos PBR Neutral"
    studio.render.resolution_percentage = 100

    cam_data = bpy.data.cameras.new("Camara Revision")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("Camara Revision", cam_data)
    studio.collection.objects.link(cam)
    studio.camera = cam

    for loc, energy, size, color in (
        ((-2.2, -3.2, 3.2), 360.0, 2.2, (1.0, 0.98, 0.95)),
        ((2.5, -2.0, 2.2), 220.0, 2.6, (0.90, 0.94, 1.0)),
        ((0.4, 3.0, 2.8), 330.0, 2.0, (0.96, 0.98, 1.0)),
        ((0.0, -2.5, 0.45), 115.0, 2.0, (1.0, 0.99, 0.97)),
    ):
        ldata = bpy.data.lights.new("Luz Estudio", "AREA")
        ldata.energy, ldata.shape, ldata.size, ldata.color = energy, "DISK", size, color
        lob = bpy.data.objects.new("Luz Estudio", ldata)
        lob.location = loc
        lob.rotation_euler = (Vector((0.0, 0.0, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        studio.collection.objects.link(lob)

    def shoot(filename: str, target: tuple, offset: tuple, ortho_scale: float, res_x: int = 768, res_y: int = 960):
        studio.render.resolution_x = res_x
        studio.render.resolution_y = res_y
        cam.location = Vector(target) + Vector(offset)
        cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
        cam_data.ortho_scale = ortho_scale
        studio.render.filepath = str(out_dir / filename)
        bpy.ops.render.render(write_still=True, scene=studio.name)

    prev_pose = rig.data.pose_position
    saved_basis = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
    saved_loc = rig.location.copy()

    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()

    shoot("frente.png", (0.0, 0.0, 0.90), (0.0, -3.0, 0.04), 1.96, 768, 960)
    shoot("perfil.png", (0.0, 0.0, 0.90), (-3.0, 0.0, 0.04), 1.96, 768, 960)
    shoot("espalda.png", (0.0, 0.0, 0.90), (0.0, 3.0, 0.04), 1.96, 768, 960)
    shoot("rostro-casco-visor.png", (0.0, -0.02, 1.61), (0.42, -1.5, 0.05), 0.44, 768, 768)
    shoot("nuca-hombros.png", (0.0, 0.02, 1.48), (-1.40, 1.25, 0.14), 0.62, 768, 768)
    shoot("equipo-mochila.png", (0.0, 0.06, 1.15), (-0.95, 1.85, 0.12), 0.92, 768, 768)
    shoot("botas-frente.png", (0.0, -0.04, 0.16), (0.40, -1.5, 0.15), 0.56, 768, 640)
    shoot("botas-perfil-suela.png", (0.158, -0.04, 0.12), (1.35, -0.35, -0.24), 0.40, 768, 640)

    def point_bone(bname: str, direction: tuple):
        bone = rig.pose.bones[bname]
        at = bone.head.copy()
        vec = rig.matrix_world.to_3x3().inverted() @ Vector(direction)
        turn = (bone.tail - at).rotation_difference(vec)
        bone.matrix = Matrix.Translation(at) @ turn.to_matrix().to_4x4() @ Matrix.Translation(-at) @ bone.matrix
        bpy.context.view_layer.update()

    rig.data.pose_position = "POSE"

    # 1. Arms down natural stance
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for side, sgn in (("Left", 1.0), ("Right", -1.0)):
        point_bone(side + "UpperArm", (sgn * 0.18, 0.02, -0.92))
        point_bone(side + "LowerArm", (sgn * 0.06, -0.20, -0.96))
    bpy.context.view_layer.update()
    shoot("brazos-abajo.png", (0.0, 0.0, 0.96), (0.65, -2.6, 0.10), 1.88, 768, 960)

    # 2. Deep tactical crouch (checking 360-deg waist, bare midriff, crop top, plate carrier, backpack, IFAK, pose-immune face!)
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for bname, deg_x in (("Spine", 16.0), ("Chest", 14.0), ("Neck", -14.0), ("Head", -12.0)):
        pb = rig.pose.bones[bname]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = Euler((math.radians(deg_x), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.update()
    point_bone("LeftUpperLeg", (0.16, -0.82, -0.35))
    point_bone("LeftLowerLeg", (0.06, 0.30, -0.92))
    point_bone("LeftFoot", (0.0, -0.92, -0.25))
    point_bone("RightUpperLeg", (-0.14, -0.30, -0.92))
    point_bone("RightLowerLeg", (-0.08, 0.88, -0.30))
    point_bone("RightFoot", (0.0, -0.55, -0.82))
    for side, sgn in (("Left", 1.0), ("Right", -1.0)):
        point_bone(side + "UpperArm", (sgn * 0.25, -0.55, -0.72))
        point_bone(side + "LowerArm", (-sgn * 0.35, -0.85, 0.10))
    bpy.context.view_layer.update()
    ev_body = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    ev_me = ev_body.to_mesh()
    min_z_pose = min((ev_body.matrix_world @ v.co).z for v in ev_me.vertices)
    ev_body.to_mesh_clear()
    rig.location.z -= min_z_pose
    bpy.context.view_layer.update()
    shoot("agachado-frente.png", (0.0, -0.05, 0.76), (1.15, -2.35, 0.24), 1.78, 768, 860)
    shoot("agachado-espalda.png", (0.0, 0.05, 0.78), (-1.30, 2.15, 0.24), 1.74, 768, 860)

    # Restore exact rest pose & cleanup studio scene
    for b in rig.pose.bones:
        b.matrix_basis = saved_basis[b.name]
    rig.location = saved_loc
    rig.data.pose_position = prev_pose
    bpy.context.view_layer.update()

    helpers = [o for o in studio.objects if o.type in {"LIGHT", "CAMERA"}]
    world = studio.world
    bpy.data.scenes.remove(studio)
    for o in helpers:
        d = o.data
        bpy.data.objects.remove(o)
        if isinstance(d, bpy.types.Light):
            bpy.data.lights.remove(d)
        else:
            bpy.data.cameras.remove(d)
    bpy.data.worlds.remove(world)


# ---------------------------------------------------------------------------
# Main Build Entry Point (100% Standalone From Scratch)
# ---------------------------------------------------------------------------

def main(out_blend: Path, review_dir: Path, skip_renders: bool = False):
    out_blend.parent.mkdir(parents=True, exist_ok=True)
    review_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Ugeer | Escultura"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    def new_col(cname: str) -> bpy.types.Collection:
        c = bpy.data.collections.new(cname)
        scene.collection.children.link(c)
        return c

    col_ref = new_col("01 Referencias")
    col_body = new_col("02 Cuerpo")
    col_gear = new_col("03 Equipo")
    col_rig = new_col("04 Rig")
    col_game = new_col("06 Malla de juego")

    rig = build_ugeer_rig(col_rig)
    bpy.context.view_layer.update()

    # Link reference sheets as packed empties in 01 Referencias (hidden in render)
    for label, path, loc in (
        ("Ref | Retrato InGame", REF_PORTRAIT, (2.2, -0.6, 0.90)),
        ("Ref | Turnaround Ortho", REF_ORTHO, (2.2, 0.8, 0.90)),
        ("Ref | Front3Q Detail", REF_FRONT3Q, (2.2, 2.2, 0.90)),
        ("Ref | Back3Q Gear", REF_BACK3Q, (2.2, 3.6, 0.90)),
    ):
        if path.exists():
            emp = bpy.data.objects.new(label, None)
            emp.empty_display_type = "IMAGE"
            emp.data = bpy.data.images.load(str(path), check_existing=True)
            emp.data.pack()
            emp.data.filepath = "//" + Path(os.path.relpath(path, out_blend.parent)).as_posix()
            emp.empty_display_size = 2.6
            emp.rotation_euler.x = pi * 0.5
            emp.location = loc
            col_ref.objects.link(emp)
    col_ref.hide_viewport = True
    col_ref.hide_render = True

    mats = build_materials()

    # Sculpt every anatomical & gear component from scratch
    head_ob, _ = build_head_and_hair(col_body, mats)
    _, visor_src = build_helmet_and_visor(col_gear, head_ob, mats)
    torso_ob, _, _ = build_torso_and_croptop(col_body, mats)
    build_arms_bandages_gloves(col_body, rig, mats)
    trousers_ob, _ = build_trousers_and_kneepads(col_body, rig, mats)

    for side, foot_bone in (("L", "LeftFoot"), ("R", "RightFoot")):
        pivot = rig.matrix_world @ rig.data.bones[foot_bone].head_local
        build_ugeer_boot(
            col_body,
            side,
            pivot.x,
            mats["bota_cuero"],
            mats["bota_cordura"],
            mats["bota_suela"],
            mats["bota_cordones"],
            mats["bota_ojales"],
        )

    _, anchor_z = build_tactical_gear(col_gear, rig, torso_ob, trousers_ob, mats)
    bpy.context.view_layer.update()

    # Combine opaque parts into Ugeer_Body, and translucent visor separately into Ugeer_Visor
    body_parts = [
        o for col in (col_body, col_gear)
        for o in col.objects
        if o.type in {"MESH", "CURVE"} and o != visor_src
    ]
    body, body_cats = combine_parts(body_parts, col_game, "Ugeer_Body")
    visor, visor_cats = combine_parts([visor_src], col_game, "Ugeer_Visor")

    # Align exact ground plane Z = 0.0000 m across Body, Visor and Rig identically!
    min_z = min(v.co.z for v in body.data.vertices)
    if abs(min_z) > 1e-6:
        for mesh_obj in (body, visor):
            for v in mesh_obj.data.vertices:
                v.co.z -= min_z
            mesh_obj.data.update()
        # Shift rig bones identically so rest alignment remains exact
        bpy.ops.object.select_all(action="DESELECT")
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for eb in rig.data.edit_bones:
            eb.head.z -= min_z
            eb.tail.z -= min_z
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.context.view_layer.update()

    skin_ugeer(body, rig, body_cats, body_parts, anchor_z)
    skin_ugeer(visor, rig, visor_cats, [visor_src], {})

    col_body.hide_viewport = True
    col_body.hide_render = True
    col_gear.hide_viewport = True
    col_gear.hide_render = True

    if not skip_renders:
        render_review_suite(body, visor, rig, review_dir, samples=18)

    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    tmp_blend = out_blend.with_suffix(".tmp.blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp_blend), compress=True, relative_remap=False)
    shutil.move(str(tmp_blend), str(out_blend))

    print(
        "@@JSON@@"
        + json.dumps(
            {
                "sculpt_blend": str(out_blend),
                "parts": len(body_parts),
                "body_verts": len(body.data.vertices),
                "body_tris": len(body.data.polygons),
                "visor_tris": len(visor.data.polygons),
                "dimensions": [round(v, 4) for v in body.dimensions],
                "min_z": round(min(v.co.z for v in body.data.vertices), 5),
                "max_z": round(max(v.co.z for v in body.data.vertices), 5),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-blend", type=Path, default=DEFAULT_SCULPT_BLEND)
    parser.add_argument("--review-dir", type=Path, default=DEFAULT_REVIEW_DIR)
    parser.add_argument("--skip-renders", action="store_true")
    opts = parser.parse_args(argv)
    main(opts.out_blend.resolve(), opts.review_dir.resolve(), opts.skip_renders)
