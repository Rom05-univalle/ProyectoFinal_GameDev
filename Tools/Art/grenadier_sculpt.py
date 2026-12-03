"""Build the sculpted Grenadier (Granadero) editable master (.blend) and pre-bake review renders.

Follows the ART-FF-03 / ART-RF-02 character pipeline (Docs/CHARACTER_PIPELINE.md):
- Keeps Grenadier_Rig (52 Unity Humanoid bones, facing -Y in Blender -> +Z on unity_skeletal export)
  with widened masculine hands matching fingerless tactical gloves.
- Sculpts all anatomy, military fade hair & beard, throat mic, rolled-sleeve olive field shirt,
  white ribbed undershirt, coyote H-harness, 6x 40mm brass/olive bandolier, vertical chest knife,
  PTT, tactical belt with Mk2 pineapple + 2x M67 grenades, compact olive assault backpack with 2x M67
  grenades + left side pouch + lumbar pouch, olive cargo trousers, hard-shell knee pads with dual rear
  straps, and tall lugged combat boots from scratch to match:
    ArtSource/Characters/Grenadier/References/Grenadier_Turnaround_Ortho.jpg
    ArtSource/Characters/Grenadier/References/Grenadier_Front3Q_Detail.jpg
    ArtSource/Characters/Grenadier/References/Grenadier_Back3Q_Gear.jpg
- Enforces continuous 360-degree 3-bone waist skinning (Hips -> Spine -> Chest) across shirt,
  H-harness, 40mm bandolier, chest knife, belt, grenades, lumbar pouch and assault backpack.
"""
import argparse
import json
import math
from math import atan2, cos, exp, pi, sin
import os
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from grenadier_boot import build_grenadier_boot

REF_DIR = ROOT / "ArtSource/Characters/Grenadier/References"
REF_PORTRAIT = ROOT / "Game/Assets/_Project/UI/Art/Especialidades/operador-0.jpg"
REF_ORTHO = REF_DIR / "Grenadier_Turnaround_Ortho.jpg"
REF_FRONT3Q = REF_DIR / "Grenadier_Front3Q_Detail.jpg"
REF_BACK3Q = REF_DIR / "Grenadier_Back3Q_Gear.jpg"
RIG_SOURCE_BLEND = ROOT / "ArtSource/Characters/Grenadier/Grenadier.blend"
DEFAULT_SCULPT_BLEND = ROOT / "ArtSource/Characters/Grenadier/Grenadier_Sculpt.blend"
DEFAULT_REVIEW_DIR = ROOT / "Docs/Tests/Evidence/ART-GR-03/prebake"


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
# Mesh builders (watertight closed geometry, smooth shading, consistent normals)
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
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = []
    n = len(centers)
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


def make_torus_ring(
    name: str,
    center: Vector,
    axis_n: Vector,
    major_r: float,
    minor_r: float,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    n_major: int = 16,
    n_minor: int = 7,
) -> bpy.types.Object:
    """Closed watertight ring (used for grenade pull pins)."""
    n_ax = axis_n.normalized()
    u = n_ax.cross(Vector((0.0, 0.0, 1.0)))
    if u.length < 1e-4:
        u = n_ax.cross(Vector((1.0, 0.0, 0.0)))
    u.normalize()
    v = n_ax.cross(u).normalized()

    bm = bmesh.new()
    loops = []
    for i in range(n_major):
        th = 2.0 * pi * i / n_major
        rad_dir = u * cos(th) + v * sin(th)
        ring_c = center + rad_dir * major_r
        lp = []
        for j in range(n_minor):
            ph = 2.0 * pi * j / n_minor
            lp.append(bm.verts.new(ring_c + rad_dir * (minor_r * cos(ph)) + n_ax * (minor_r * sin(ph))))
        loops.append(lp)
    for i in range(n_major):
        l0 = loops[i]
        l1 = loops[(i + 1) % n_major]
        for j in range(n_minor):
            nj = (j + 1) % n_minor
            bm.faces.new((l0[j], l0[nj], l1[nj], l1[j]))
    return create_closed_mesh(name, bm, mat, collection, smooth=True)


# ---------------------------------------------------------------------------
# Materials & Reference-Projected Portrait Shader
# ---------------------------------------------------------------------------

def make_procedural_material(
    name: str,
    base_rgb: tuple,
    roughness: float,
    metallic: float = 0.0,
    noise_scale: float = 36.0,
    bump_strength: float = 0.14,
    color_var: float = 0.12,
    fabric_grain: float = 0.0,
    ribbed_scale: float = 0.0,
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

    if ribbed_scale > 0.0:
        # Fine vertical cotton knit ribbing for Grenadier's white crew-neck undershirt
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = ribbed_scale
        nt.links.new(sep.outputs["X"], mul.inputs[0])
        s_node = nt.nodes.new("ShaderNodeMath")
        s_node.operation = "SINE"
        nt.links.new(mul.outputs["Value"], s_node.inputs[0])
        m_add = nt.nodes.new("ShaderNodeMath")
        m_add.operation = "MULTIPLY_ADD"
        m_add.inputs[1].default_value = 0.35
        nt.links.new(s_node.outputs["Value"], m_add.inputs[0])
        nt.links.new(micro.outputs["Fac"], m_add.inputs[2])
        nt.links.new(m_add.outputs["Value"], bump.inputs["Height"])
    elif fabric_grain > 0.0:
        # Isotropic ripstop/twill micro-grain (avoids diagonal striping per Docs/PRODUCTION_REVIEW.md)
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


def _load_rgba_topdown(path: Path) -> np.ndarray:
    img = bpy.data.images.load(str(path), check_existing=True)
    w, h = img.size
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    return buf.reshape(h, w, 4)[::-1].copy()


def _flatten_broad_lighting(rgba: np.ndarray, target_lum: float = 0.24, radius: int = 24, strength: float = 0.26) -> np.ndarray:
    """Gently even broad studio key-light falloff while preserving eyes, stubble, beard and hair fade."""
    out = rgba.copy()
    lum = out[:, :, :3] @ np.array((0.2126, 0.7152, 0.0722), dtype=np.float32)
    padded = np.pad(lum, radius, mode="edge")
    cs = np.pad(padded, ((1, 0), (1, 0))).cumsum(0, dtype=np.float64).cumsum(1)
    s = 2 * radius + 1
    broad = (cs[s:, s:] - cs[:-s, s:] - cs[s:, :-s] + cs[:-s, :-s]) / (s * s)
    gain = np.clip((target_lum / np.maximum(broad, 0.025)) ** strength, 0.76, 1.38).astype(np.float32)
    out[:, :, :3] = np.clip(out[:, :, :3] * gain[:, :, None], 0.0, 1.0)
    return out


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def generate_grenadier_head_atlas(skin_srgb: tuple, w_res: int = 2048, h_res: int = 1024) -> bpy.types.Image:
    """Synthesize a seamless 360-degree 2048x1024 masculine face, groomed short beard, and military
    skin-fade atlas (sRGB) calibrated directly to Game/Assets/_Project/UI/Art/Especialidades/operador-0.jpg.

    UV mapping matches head_surface_sample 1:1:
      u in [0..1] -> azimuth angle a in [-pi .. +pi] (u=0.5 is dead-center front a=0, u=0/1 is rear nape)
      v in [0..1] -> rest Z in [1.484 .. 1.836] m
    """
    yy, xx = np.mgrid[0:h_res, 0:w_res].astype(np.float32)
    u_grid = xx / (w_res - 1)
    v_grid = 1.0 - yy / (h_res - 1)

    ang = (u_grid - 0.5) * (2.0 * pi)  # -pi .. +pi (0 = front face)
    fz = 1.484 + v_grid * (1.856 - 1.484)
    sin_a = np.sin(ang)
    cos_a = np.cos(ang)  # +1 front, 0 sides, -1 back

    fx = 0.082 * sin_a
    front_m = np.clip((cos_a - 0.05) / 0.35, 0.0, 1.0)

    base = np.array(skin_srgb, dtype=np.float32)
    img = np.empty((h_res, w_res, 3), dtype=np.float32)
    img[:, :] = base[None, None, :]

    rng = np.random.default_rng(4026)

    def periodic_noise(gy: int, gx: int, amp: float, seed_off: int) -> np.ndarray:
        r_loc = np.random.default_rng(4026 + seed_off)
        grid = r_loc.normal(0.0, amp, (gy, gx)).astype(np.float32)
        yi = np.linspace(0, gy - 1, h_res)
        xi = np.linspace(0, gx, w_res, endpoint=False)
        y0 = np.floor(yi).astype(np.int32)
        x0 = np.floor(xi).astype(np.int32) % gx
        y1 = np.minimum(y0 + 1, gy - 1)
        x1 = (x0 + 1) % gx
        wy = (yi - y0)[:, None]
        wx = (xi - np.floor(xi))[None, :]
        return (
            grid[y0[:, None], x0[None, :]] * (1.0 - wy) * (1.0 - wx)
            + grid[y0[:, None], x1[None, :]] * (1.0 - wy) * wx
            + grid[y1[:, None], x0[None, :]] * wy * (1.0 - wx)
            + grid[y1[:, None], x1[None, :]] * wy * wx
        )

    img += periodic_noise(28, 56, 0.012, 1)[:, :, None]
    img += periodic_noise(72, 144, 0.007, 2)[:, :, None]
    img += rng.normal(0.0, 0.0040, (h_res, w_res, 1)).astype(np.float32)

    # Masculine weathered complexion zones (warm forehead/nose/cheekbones, subtle submental shadow ONLY under chin!)
    forehead_hi = np.exp(-(fx / 0.048) ** 2 - ((fz - 1.762) / 0.018) ** 2) * front_m
    cheek_warm = np.exp(-((np.abs(fx) - 0.040) / 0.025) ** 2 - ((fz - 1.712) / 0.018) ** 2) * front_m
    nose_warm = np.exp(-(fx / 0.011) ** 2 - ((fz - 1.710) / 0.020) ** 2) * front_m
    nose_hi = np.exp(-(fx / 0.0055) ** 2 - ((fz - 1.720) / 0.018) ** 2) * front_m
    submental_sh = np.exp(-((fz - 1.608) / 0.013) ** 2) * np.clip((cos_a - 0.35) / 0.55, 0.0, 1.0)
    img[:, :, 0] += 0.032 * cheek_warm + 0.030 * nose_warm + 0.020 * nose_hi + 0.016 * forehead_hi
    img[:, :, 1] += 0.006 * cheek_warm + 0.007 * nose_warm + 0.015 * nose_hi + 0.013 * forehead_hi
    img[:, :, 2] -= 0.009 * cheek_warm + 0.009 * nose_warm - 0.010 * nose_hi - 0.008 * forehead_hi
    img *= (1.0 - 0.10 * submental_sh)[:, :, None]

    # Subtle masculine expression creases (forehead lines, furrowed glabella, nasolabial folds — operador-0.jpg!)
    fh_line1 = np.exp(-(fx / 0.038) ** 2 - ((fz - 1.766) / 0.0014) ** 2) * front_m
    fh_line2 = np.exp(-(fx / 0.032) ** 2 - ((fz - 1.756) / 0.0014) ** 2) * front_m
    glab_v = np.exp(-((np.abs(fx) - 0.0045) / 0.0022) ** 2 - ((fz - 1.741) / 0.0080) ** 2) * front_m
    nasolab = np.exp(-((np.abs(fx) - (0.017 + 0.016 * np.clip((1.702 - fz) / 0.032, 0.0, 1.0))) / 0.0044) ** 2)
    nasolab *= np.clip((1.704 - fz) / 0.008, 0.0, 1.0) * np.clip((fz - 1.672) / 0.008, 0.0, 1.0) * front_m
    img *= (1.0 - 0.065 * fh_line1 - 0.055 * fh_line2 - 0.14 * glab_v - 0.08 * nasolab)[:, :, None]

    # Masculine nose shading & realistic dark recessed nostrils
    nose_side = np.exp(-((np.abs(fx) - 0.0132) / 0.0055) ** 2 - ((fz - 1.716) / 0.017) ** 2) * front_m
    nostril = np.exp(-((np.abs(fx) - 0.0082) / 0.0030) ** 2 - ((fz - 1.694) / 0.0020) ** 2) * front_m
    under_nose = np.exp(-(fx / 0.0135) ** 2 - ((fz - 1.692) / 0.0030) ** 2) * front_m
    img *= (1.0 - 0.08 * nose_side - 0.28 * nostril - 0.11 * under_nose)[:, :, None]

    # Focused Deep-Set Masculine Eyes matching operador-0.jpg (|x| = 0.0305 m, z = 1.7295 m)
    ex = np.abs(fx) - 0.0305
    ez = fz - 1.7295
    upper_arc = 0.0049 * np.cos(np.clip(ex / 0.0162, -1.0, 1.0) * (pi * 0.5)) - 0.0004 * (ex / 0.0155)
    lower_arc = -0.0039 * np.cos(np.clip(ex / 0.0162, -1.0, 1.0) * (pi * 0.5))
    eye_soft = np.clip((upper_arc - ez) / 0.0012, 0.0, 1.0) * np.clip((ez - lower_arc) / 0.0012, 0.0, 1.0)
    eye_soft *= np.clip((0.0162 - np.abs(ex)) / 0.0028, 0.0, 1.0) * front_m

    # Deep masculine orbital shadow under prominent brow ridge + realistic lower-eye contour
    orbit_sh = np.exp(-(ex / 0.022) ** 2 - ((ez - 0.0062) / 0.0105) ** 2) * front_m
    lower_bag = np.exp(-((ex + 0.002) / 0.019) ** 2 - ((ez + 0.0076) / 0.0048) ** 2) * front_m
    img *= (1.0 - 0.28 * orbit_sh - 0.11 * lower_bag)[:, :, None]

    sclera = np.array([0.72, 0.69, 0.67], dtype=np.float32)[None, None, :] * (
        1.0 - 0.34 * np.clip((ez - 0.0004) / 0.0044, 0.0, 1.0)
    )[:, :, None]
    caruncle = np.exp(-((ex + 0.0132) / 0.0028) ** 2 - (ez / 0.0022) ** 2)
    sclera = sclera * (1.0 - 0.50 * caruncle[:, :, None]) + np.array([0.52, 0.32, 0.29], dtype=np.float32) * (0.50 * caruncle[:, :, None])
    r_iris = np.sqrt(ex * ex + (ez - 0.0002) ** 2)
    ang_iris = np.arctan2(ez - 0.0002, ex)
    iris_fib = 0.84 + 0.16 * np.sin(ang_iris * 24.0 + r_iris * 450.0)
    iris_mask = np.clip((0.0056 - r_iris) / 0.0006, 0.0, 1.0)
    pupil_mask = np.clip((0.0024 - r_iris) / 0.00045, 0.0, 1.0)
    limbal = np.exp(-((r_iris - 0.0050) / 0.0006) ** 2)
    iris_col = np.array([0.20, 0.155, 0.095], dtype=np.float32)[None, None, :] * iris_fib[:, :, None] * (1.0 - 0.60 * limbal)[:, :, None]
    pupil_col = np.array([0.015, 0.012, 0.011], dtype=np.float32)[None, None, :]
    spec_d = np.sqrt((ex - 0.0017) ** 2 + (ez - 0.0016) ** 2)
    spec_mask = np.clip((0.0012 - spec_d) / 0.0005, 0.0, 1.0) * 0.62

    eyeball = sclera * (1.0 - iris_mask[:, :, None]) + iris_col * iris_mask[:, :, None]
    eyeball = eyeball * (1.0 - pupil_mask[:, :, None]) + pupil_col * pupil_mask[:, :, None]
    eyeball = np.clip(eyeball + spec_mask[:, :, None], 0.0, 0.94)
    img = img * (1.0 - eye_soft[:, :, None]) + eyeball * eye_soft[:, :, None]

    lash_line = np.exp(-(np.abs(ez - (upper_arc + 0.0005)) / 0.0012) ** 2) * np.clip((0.0168 - np.abs(ex)) / 0.0026, 0.0, 1.0) * front_m
    lower_rim = np.exp(-(np.abs(ez - (lower_arc - 0.0006)) / 0.0011) ** 2) * np.clip((0.0152 - np.abs(ex)) / 0.0026, 0.0, 1.0) * front_m
    img *= (1.0 - 0.68 * lash_line - 0.25 * lower_rim)[:, :, None]

    # Thick natural dark-brown masculine eyebrows (organic fine noise grain — ZERO periodic comb stripes!)
    brow_noise = np.clip(0.55 + 0.45 * periodic_noise(220, 440, 0.55, 33), 0.35, 1.0)
    bx = np.abs(fx) - 0.0305
    brow_z = 1.7435 + 0.0020 * np.clip((bx + 0.016) / 0.024, 0.0, 1.0) - 0.0026 * np.clip((bx - 0.012) / 0.015, 0.0, 1.0)
    inner_b = np.clip((np.abs(fx) - 0.0080) / 0.0065, 0.0, 1.0)
    outer_b = np.clip((0.0550 - np.abs(fx)) / 0.012, 0.0, 1.0)
    brow_taper = inner_b * (outer_b ** 0.80)
    brow_h = 0.0044 * (0.48 + 0.52 * brow_taper)
    brow_m = np.exp(-((fz - brow_z) / np.maximum(brow_h, 0.0010)) ** 2) * brow_taper * front_m
    brow_m = np.clip(brow_m * 0.88 * brow_noise, 0.0, 0.86)
    hair_dark = np.array([0.082, 0.064, 0.052], dtype=np.float32)
    hair_mid = np.array([0.138, 0.106, 0.082], dtype=np.float32)
    img = img * (1.0 - brow_m[:, :, None]) + hair_dark[None, None, :] * brow_m[:, :, None]

    # Grounded masculine lips framed naturally by groomed mustache & beard
    lip_x = fx / 0.0235
    lip_cz = 1.6625 - 0.0008 * (lip_x ** 2)
    dz_l = fz - lip_cz
    up_h = 0.0040 * np.clip(1.0 - lip_x ** 2, 0.0, 1.0) ** 0.65
    lo_h = 0.0054 * np.clip(1.0 - lip_x ** 2, 0.0, 1.0) ** 0.58
    up_m = np.where((dz_l >= 0.0) & (np.abs(lip_x) < 1.0), np.exp(-((np.abs(dz_l) / np.maximum(up_h, 1e-4)) ** 2.2)), 0.0) * front_m
    lo_m = np.where((dz_l < 0.0) & (np.abs(lip_x) < 1.0), np.exp(-((np.abs(dz_l) / np.maximum(lo_h, 1e-4)) ** 2.2)), 0.0) * front_m
    up_col = np.array([0.39, 0.24, 0.21], dtype=np.float32)
    lo_col = np.array([0.48, 0.30, 0.26], dtype=np.float32)
    seam_m = np.exp(-(dz_l / 0.0011) ** 2) * np.clip(1.0 - lip_x ** 2, 0.0, 1.0) * front_m
    img = img * (1.0 - 0.82 * up_m[:, :, None]) + up_col[None, None, :] * (0.82 * up_m[:, :, None])
    img = img * (1.0 - 0.82 * lo_m[:, :, None]) + lo_col[None, None, :] * (0.82 * lo_m[:, :, None])
    img *= (1.0 - 0.36 * seam_m)[:, :, None]

    # ------------------------------------------------------------------
    # Seamless Groomed Short Full Beard, Connected Mustache & Organic Cheek/Jaw Stubble Fade (operador-0.jpg!)
    # ------------------------------------------------------------------
    bristle_fine = periodic_noise(280, 560, 0.58, 11)
    bristle_med = periodic_noise(130, 260, 0.36, 12)
    bristle_tex = np.clip(0.50 + 0.40 * bristle_fine + 0.26 * bristle_med, 0.0, 1.0)
    # Rich textured dark-brown masculine beard (not flat crushed black so URP reveals sculpted jawline!)
    beard_base = np.array([0.118, 0.092, 0.074], dtype=np.float32)
    beard_hi = np.array([0.195, 0.152, 0.118], dtype=np.float32)
    beard_col = (
        beard_base[None, None, :] * (0.68 + 0.32 * bristle_tex[:, :, None])
        + beard_hi[None, None, :] * (0.34 * np.clip(bristle_tex - 0.38, 0.0, 1.0)[:, :, None])
    )

    abs_a = np.abs(ang)
    # Authentic dipped masculine cheek line (sits LOW across mid-cheeks ~1.662 exposing warm cheekbones,
    # curves smoothly up along outer jaw/sideburn toward front of ear at ~1.714 — zero horizontal cheek mask!)
    cheek_top_z = 1.662 + 0.052 * (np.clip((abs_a - 0.42) / 0.94, 0.0, 1.0) ** 1.85)
    # Natural curved submental jawline fade (wraps under chin at 1.608, rises smoothly toward ear lobe at 1.648)
    neck_bot_z = 1.608 + 0.038 * (np.clip((abs_a - 0.48) / 0.95, 0.0, 1.0) ** 1.4)

    # Organic feathered stubble transition on cheeks (2.6 cm) & under jaw (2.2 cm) -> zero sharp mask edge!
    beard_top_w = np.clip((cheek_top_z - fz) / 0.026, 0.0, 1.0)
    beard_bot_w = np.clip((fz - neck_bot_z) / 0.022, 0.0, 1.0)
    # Taper smoothly right up to the front of the ear (|a| ~ 1.46)
    beard_side_w = np.clip((1.48 - abs_a) / 0.22, 0.0, 1.0)

    mouth_hole = np.exp(-(fx / 0.0245) ** 2 - ((fz - 1.6615) / 0.0110) ** 2) * front_m
    soul_patch = np.exp(-(fx / 0.0088) ** 2 - ((fz - 1.6505) / 0.0056) ** 2) * front_m
    must_arch_z = 1.6755 - 0.0095 * (np.clip((np.abs(fx) - 0.012) / 0.018, 0.0, 1.0) ** 1.35)
    mustache = np.exp(-((fz - must_arch_z) / 0.0062) ** 2) * np.clip((0.034 - np.abs(fx)) / 0.006, 0.0, 1.0) * front_m
    phil_clear = np.exp(-(fx / 0.008) ** 2 - ((fz - 1.686) / 0.0045) ** 2) * front_m
    mustache = np.clip(mustache * (1.0 - 0.72 * phil_clear), 0.0, 1.0)

    beard_env = beard_top_w * beard_bot_w * beard_side_w
    beard_env = np.clip(beard_env * (1.0 - 0.94 * mouth_hole) + 0.85 * mustache + 0.72 * soul_patch, 0.0, 1.0)
    stubble_glow = (
        np.clip((cheek_top_z + 0.010 - fz) / 0.022, 0.0, 1.0)
        * np.clip((fz - (neck_bot_z - 0.012)) / 0.022, 0.0, 1.0)
        * beard_side_w
        * (1.0 - 0.90 * mouth_hole)
    )
    beard_density = np.clip((beard_env ** 1.15) * (0.68 + 0.30 * bristle_tex), 0.0, 0.84)
    img *= (1.0 - 0.13 * stubble_glow * (0.65 + 0.35 * bristle_tex))[:, :, None]
    img = img * (1.0 - beard_density[:, :, None]) + beard_col * beard_density[:, :, None]

    # ------------------------------------------------------------------
    # Seamless 360-Degree Military Skin-Fade (Forehead Hairline, Blended Temples & Nape)
    # Zero disconnected vertical sideburn stripes; blends seamlessly into beard & 3D swept top hair!
    # ------------------------------------------------------------------
    # Natural masculine hairline with subtle organic micro-variation (zero comb/sawtooth scallops!)
    hairline_jitter = 0.0018 * periodic_noise(40, 160, 1.0, 44)
    front_hair_z = 1.778 + 0.007 * np.exp(-((abs_a - 0.56) / 0.24) ** 2) - 0.044 * np.clip((abs_a - 0.78) / 0.52, 0.0, 1.0) + hairline_jitter
    nape_curve_z = 1.734 - 0.088 * np.clip((abs_a - 1.50) / 0.65, 0.0, 1.0)
    base_hair_z = np.where(abs_a < 1.42, front_hair_z, nape_curve_z)
    fade_band = np.where(abs_a < 0.85, 0.012, 0.052)
    hair_w = np.clip((fz - base_hair_z) / fade_band, 0.0, 1.0)

    # Smooth natural temple sideburn taper bridging temple fade down into cheek beard in front of ear!
    sideburn_bridge = (
        np.clip((1.42 - abs_a) / 0.16, 0.0, 1.0)
        * np.clip((abs_a - 1.06) / 0.22, 0.0, 1.0)
        * np.clip((fz - 1.695) / 0.025, 0.0, 1.0)
        * np.clip((1.775 - fz) / 0.022, 0.0, 1.0)
    )
    hair_w = np.clip(hair_w + 0.45 * sideburn_bridge, 0.0, 1.0)

    # Clear around ear base (|a| ~ 1.46..1.86, z < 1.748) so skin around separate 3D ear stays clean warm skin
    ear_clear = np.exp(-((abs_a - 1.64) / 0.18) ** 2) * np.clip((1.748 - fz) / 0.016, 0.0, 1.0)
    hair_w = np.clip(hair_w * (1.0 - 0.90 * ear_clear), 0.0, 1.0)

    hair_grain = periodic_noise(180, 420, 0.40, 21)
    # Fine anisotropic combed hair strand noise (NO zebra sine bands!) matching operador-0.jpg
    top_crown_m = np.clip((fz - 1.784) / 0.022, 0.0, 1.0)
    strand_noise = np.clip(0.50 + 0.34 * periodic_noise(56, 360, 1.0, 22) + 0.22 * periodic_noise(110, 520, 1.0, 23), 0.0, 1.0)
    fade_col = beard_base[None, None, :] * (0.72 + 0.34 * np.clip(0.5 + hair_grain, 0.0, 1.0)[:, :, None])
    top_col = (
        hair_dark[None, None, :] * (0.68 + 0.30 * strand_noise[:, :, None])
        + beard_hi[None, None, :] * (0.32 * np.clip(strand_noise - 0.35, 0.0, 1.0)[:, :, None])
    )
    hair_col_mix = fade_col * (1.0 - top_crown_m[:, :, None]) + top_col * top_crown_m[:, :, None]
    hair_alpha = np.clip((hair_w ** 1.15) * (0.85 + 0.15 * np.clip(0.5 + hair_grain, 0.0, 1.0)), 0.0, 0.98)
    hair_alpha = np.maximum(hair_alpha, top_crown_m * 0.98)
    img = img * (1.0 - hair_alpha[:, :, None]) + hair_col_mix * hair_alpha[:, :, None]

    # Subtle small mole on outer left cheekbone matching operador-0.jpg
    mole = np.exp(-((fx - 0.042) / 0.0018) ** 2 - ((fz - 1.714) / 0.0018) ** 2) * front_m
    img *= (1.0 - 0.40 * mole)[:, :, None]

    img = np.clip(img, 0.0, 1.0)
    rgba = np.ones((h_res, w_res, 4), dtype=np.float32)
    rgba[:, :, :3] = img

    name = "T_GR_HeadFull_Atlas"
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    im = bpy.data.images.new(name, width=w_res, height=h_res, alpha=True)
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(rgba[::-1].ravel())
    im.pack()
    return im


def build_head_portrait_material() -> tuple:
    """Create seamless 360-degree masculine face, trimmed beard, and military fade shader
    calibrated directly to Game/Assets/_Project/UI/Art/Especialidades/operador-0.jpg.
    """
    # Calibrated warm weathered tanned skin tone matching operador-0.jpg (rich natural tone, zero neon peach!)
    matched_skin_srgb = (0.565, 0.422, 0.348)
    matched_skin_lin = tuple(_srgb_to_linear(v) for v in matched_skin_srgb)
    matched_hair_srgb = (0.095, 0.074, 0.060)
    matched_hair_lin = tuple(_srgb_to_linear(v) for v in matched_hair_srgb)

    img_full = generate_grenadier_head_atlas(matched_skin_srgb, w_res=2048, h_res=1024)

    mat = bpy.data.materials.new("Granadero | Rostro, pelo y barba")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    mat.diffuse_color = (*matched_skin_lin, 1.0)

    uv_f = nt.nodes.new("ShaderNodeUVMap")
    uv_f.uv_map = "GR_Frente"
    tex_f = nt.nodes.new("ShaderNodeTexImage")
    tex_f.image = img_full
    tex_f.extension = "REPEAT"
    nt.links.new(uv_f.outputs["UV"], tex_f.inputs["Vector"])
    nt.links.new(tex_f.outputs["Color"], bsdf.inputs["Base Color"])

    # Smart roughness & micro-normal split: dark beard/fade is matte & fibrous; skin has subtle pores
    tcoord = nt.nodes.new("ShaderNodeTexCoord")
    rgb2bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(tex_f.outputs["Color"], rgb2bw.inputs["Color"])
    hair_mask = nt.nodes.new("ShaderNodeMapRange")
    hair_mask.inputs["From Min"].default_value = 0.032
    hair_mask.inputs["From Max"].default_value = 0.145
    hair_mask.inputs["To Min"].default_value = 1.0  # dark -> beard/fade hair
    hair_mask.inputs["To Max"].default_value = 0.0  # bright -> skin
    nt.links.new(rgb2bw.outputs["Val"], hair_mask.inputs["Value"])

    pores = nt.nodes.new("ShaderNodeTexNoise")
    pores.inputs["Scale"].default_value = 420.0
    pores.inputs["Detail"].default_value = 4.0
    nt.links.new(tcoord.outputs["Object"], pores.inputs["Vector"])

    hair_map = nt.nodes.new("ShaderNodeMapping")
    hair_map.inputs["Scale"].default_value = (140.0, 48.0, 110.0)
    nt.links.new(tcoord.outputs["Object"], hair_map.inputs["Vector"])
    hair_noise = nt.nodes.new("ShaderNodeTexNoise")
    hair_noise.inputs["Scale"].default_value = 2.2
    hair_noise.inputs["Detail"].default_value = 6.0
    hair_noise.inputs["Roughness"].default_value = 0.72
    nt.links.new(hair_map.outputs["Vector"], hair_noise.inputs["Vector"])

    r_mix = nt.nodes.new("ShaderNodeMapRange")
    r_mix.inputs["To Min"].default_value = 0.49
    r_mix.inputs["To Max"].default_value = 0.85
    nt.links.new(hair_mask.outputs["Result"], r_mix.inputs["Value"])
    nt.links.new(r_mix.outputs["Result"], bsdf.inputs["Roughness"])

    h_mix = nt.nodes.new("ShaderNodeMix")
    h_mix.data_type = "FLOAT"
    nt.links.new(hair_mask.outputs["Result"], h_mix.inputs["Factor"])
    nt.links.new(pores.outputs["Fac"], h_mix.inputs["A"])
    nt.links.new(hair_noise.outputs["Fac"], h_mix.inputs["B"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.0011
    nt.links.new(h_mix.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, matched_skin_srgb, matched_skin_lin, matched_hair_lin


def build_materials() -> dict:
    """Create physically calibrated PBR materials matching operador-0.jpg and Grenadier gear sheets."""
    head_mat, skin_srgb, skin_lin, hair_lin = build_head_portrait_material()

    # Exact linear skin match for bare forearms, ears and fingerless-glove fingers
    arm_skin_lin = tuple(_srgb_to_linear(clamp(v * 0.96, 0.05, 0.85)) for v in skin_srgb)

    return {
        "rostro": head_mat,
        "cabello": make_procedural_material(
            "Granadero | Cabello castaño oscuro",
            (hair_lin[0] * 0.78, hair_lin[1] * 0.74, hair_lin[2] * 0.70),
            roughness=0.80,
            noise_scale=135.0,
            bump_strength=0.22,
            color_var=0.16,
            ribbed_scale=360.0,
        ),
        "piel": make_procedural_material(
            "Granadero | Piel brazos y dedos", arm_skin_lin, roughness=0.52,
            noise_scale=38.0, bump_strength=0.10, color_var=0.07,
        ),
        # Olive drab military field shirt & cargo trousers (weathered military olive matching Front3Q/Ortho)
        "camisa_oliva": make_procedural_material(
            "Granadero | Camisa militar oliva", (0.049, 0.058, 0.032), roughness=0.83,
            noise_scale=30.0, bump_strength=0.19, color_var=0.15, fabric_grain=105.0,
        ),
        "pantalon_oliva": make_procedural_material(
            "Granadero | Cargo militar oliva", (0.044, 0.053, 0.029), roughness=0.85,
            noise_scale=28.0, bump_strength=0.20, color_var=0.16, fabric_grain=98.0,
        ),
        # White ribbed crew-neck undershirt
        "camiseta_blanca": make_procedural_material(
            "Granadero | Camiseta blanca acanalada", (0.64, 0.62, 0.58), roughness=0.86,
            noise_scale=36.0, bump_strength=0.18, color_var=0.06, ribbed_scale=620.0,
        ),
        # Coyote/tan H-harness, bandolier strap, side cummerbund & right hip pouch
        "arnes_coyote": make_procedural_material(
            "Granadero | Arnés táctico coyote", (0.128, 0.095, 0.056), roughness=0.81,
            noise_scale=36.0, bump_strength=0.20, color_var=0.14, fabric_grain=120.0,
        ),
        "cincha_coyote": make_procedural_material(
            "Granadero | Cincha coyote", (0.102, 0.077, 0.046), roughness=0.82,
            noise_scale=44.0, bump_strength=0.21, color_var=0.10, fabric_grain=140.0,
        ),
        # Olive tactical Cordura backpack, belt webbing, Velcro & pouches
        "mochila_oliva": make_procedural_material(
            "Granadero | Mochila Cordura oliva", (0.042, 0.049, 0.028), roughness=0.82,
            noise_scale=34.0, bump_strength=0.20, color_var=0.14, fabric_grain=115.0,
        ),
        "cincha_oliva": make_procedural_material(
            "Granadero | Cincha táctica oliva", (0.036, 0.042, 0.024), roughness=0.80,
            noise_scale=44.0, bump_strength=0.21, color_var=0.10, fabric_grain=135.0,
        ),
        "velcro_oliva": make_procedural_material(
            "Granadero | Velcro mochila", (0.030, 0.036, 0.021), roughness=0.92,
            noise_scale=95.0, bump_strength=0.26, color_var=0.08,
        ),
        # Molded olive polymer hard-shell knee pads (distinct semi-matte polymer sheen vs matte cloth)
        "rodillera_oliva": make_procedural_material(
            "Granadero | Rodillera rígida oliva", (0.048, 0.056, 0.028), roughness=0.52,
            noise_scale=48.0, bump_strength=0.11, color_var=0.12,
        ),
        # Olive painted steel grenade bodies (Mk2 pineapple, M67 spheres, 40mm warhead domes)
        "granada_oliva": make_procedural_material(
            "Granadero | Granada acero oliva", (0.039, 0.052, 0.024), roughness=0.42, metallic=0.18,
            noise_scale=54.0, bump_strength=0.11, color_var=0.12,
        ),
        # Machined brass 40mm grenade casings (hero metallic specular accent!)
        "laton_40mm": make_procedural_material(
            "Granadero | Casquillo latón 40mm", (0.64, 0.48, 0.17), roughness=0.26, metallic=0.95,
            noise_scale=72.0, bump_strength=0.06, color_var=0.08,
        ),
        # Dark tactical polymers, sheath, buckles, PTT, throat mic
        "polimero_negro": make_procedural_material(
            "Granadero | Polímero táctico negro", (0.015, 0.016, 0.017), roughness=0.46,
            noise_scale=56.0, bump_strength=0.11, color_var=0.08,
        ),
        "funda_cuchillo": make_procedural_material(
            "Granadero | Funda cuchillo oscura", (0.024, 0.027, 0.024), roughness=0.56,
            noise_scale=48.0, bump_strength=0.13, color_var=0.10,
        ),
        "cuchillo_mango": make_procedural_material(
            "Granadero | Mango táctico cuchillo", (0.016, 0.017, 0.016), roughness=0.62,
            noise_scale=62.0, bump_strength=0.16, color_var=0.08,
        ),
        # Black fingerless tactical gloves (fabric + molded carbon/polymer knuckle guards)
        "guante_tela": make_procedural_material(
            "Granadero | Guante táctico negro", (0.017, 0.018, 0.019), roughness=0.76,
            noise_scale=52.0, bump_strength=0.20, color_var=0.10, fabric_grain=140.0,
        ),
        "guante_nudillos": make_procedural_material(
            "Granadero | Nudillos guante", (0.012, 0.013, 0.014), roughness=0.38,
            noise_scale=64.0, bump_strength=0.10, color_var=0.06,
        ),
        # Steels (grenade fuze/spoons/pins, belt buckle, hardware)
        "acero_oscuro": make_procedural_material(
            "Granadero | Acero pavonado", (0.095, 0.100, 0.105), roughness=0.36, metallic=0.92,
            noise_scale=65.0, bump_strength=0.08, color_var=0.08,
        ),
        "acero_anilla": make_procedural_material(
            "Granadero | Acero espoleta y anilla", (0.46, 0.48, 0.50), roughness=0.28, metallic=0.96,
            noise_scale=75.0, bump_strength=0.05, color_var=0.06,
        ),
        # Tall charcoal-black weathered military combat boots
        "bota_cuero": make_procedural_material(
            "Granadero | Bota cuero carbón", (0.022, 0.023, 0.022), roughness=0.58,
            noise_scale=38.0, bump_strength=0.16, color_var=0.13,
        ),
        "bota_cordura": make_procedural_material(
            "Granadero | Bota cordura carbón", (0.021, 0.022, 0.021), roughness=0.78,
            noise_scale=46.0, bump_strength=0.20, color_var=0.11, fabric_grain=120.0,
        ),
        "bota_suela": make_procedural_material(
            "Granadero | Bota suela caucho", (0.012, 0.013, 0.013), roughness=0.84,
            noise_scale=48.0, bump_strength=0.22, color_var=0.07,
        ),
        "bota_cordones": make_procedural_material(
            "Granadero | Bota cordones", (0.018, 0.019, 0.018), roughness=0.88,
            noise_scale=60.0, bump_strength=0.22, color_var=0.08, fabric_grain=140.0,
        ),
        "bota_ojales": make_procedural_material(
            "Granadero | Bota ojales metal", (0.065, 0.068, 0.070), roughness=0.36, metallic=0.95,
            noise_scale=65.0, bump_strength=0.05, color_var=0.05,
        ),
    }


# ---------------------------------------------------------------------------
# Rig refit (masculine sturdy hands proportional to Grenadier's athletic build)
# ---------------------------------------------------------------------------

def refit_hand_bones(rig: bpy.types.Object):
    """Widen legacy narrow mannequin hand/finger bones once to match Grenadier's gloved hands."""
    li = rig.data.bones["LeftIndexProximal"].head_local
    ll = rig.data.bones["LeftLittleProximal"].head_local
    if (ll - li).length >= 0.051:
        return

    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        bones = rig.data.edit_bones
        for side in ("Left", "Right"):
            wrist = bones[side + "Hand"].head.copy()
            knuckles = (bones[side + "IndexProximal"].head + bones[side + "LittleProximal"].head) * 0.5
            long_axis = (knuckles - wrist).normalized()
            across = bones[side + "LittleProximal"].head - bones[side + "IndexProximal"].head
            across = (across - long_axis * long_axis.dot(across)).normalized()
            prefixes = tuple(side + f for f in ("Index", "Middle", "Ring", "Little", "Thumb", "Hand"))
            fingers = [b for b in bones if b.name.startswith(prefixes)]
            snapshot = [(b.name, b.head.copy(), b.tail.copy()) for b in fingers]

            def fit(pos: Vector) -> Vector:
                d = pos - wrist
                return pos + across * (0.48 * d.dot(across)) + long_axis * (0.12 * d.dot(long_axis))

            for name, head, tail in snapshot:
                bones[name].head = fit(head)
                bones[name].tail = fit(tail)
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")


# ---------------------------------------------------------------------------
# 1. Head, Military Fade Hair, Integrated Beard, Ears, Neck & Throat Mic
# ---------------------------------------------------------------------------

# (z_m, half_width_m, front_y_neg_m, back_y_pos_m) calibrated to operador-0.jpg
# Authentic realistic athletic masculine proportions (smooth rounded parietal dome, zero blocky top bevel!)
HEAD_PROFILE = (
    (1.856, 0.006, 0.008, 0.012),  # smooth rounded hair crown apex
    (1.849, 0.042, 0.052, 0.062),  # fuller natural rounded crown dome
    (1.836, 0.064, 0.080, 0.094),  # full tactical swept top hair
    (1.816, 0.077, 0.095, 0.108),  # upper swept quiff / parietal volume
    (1.795, 0.080, 0.100, 0.112),  # hairline / upper temples
    (1.774, 0.080, 0.098, 0.111),  # forehead / faded temples
    (1.750, 0.082, 0.100, 0.112),  # strong supraorbital brow ridge
    (1.729, 0.083, 0.098, 0.109),  # deep-set masculine eyes / temples
    (1.708, 0.083, 0.100, 0.102),  # prominent masculine cheekbones
    (1.686, 0.078, 0.100, 0.094),  # sculpted mid-cheek taper
    (1.662, 0.072, 0.098, 0.087),  # mouth / angled mandible
    (1.644, 0.066, 0.094, 0.084),  # strong smooth masculine jaw
    (1.628, 0.061, 0.086, 0.082),  # sculpted chin smoothly transitioning into lateral neck
    (1.615, 0.060, 0.072, 0.082),  # smooth submental curve
    (1.602, 0.061, 0.061, 0.082),  # clean continuous jaw-to-throat curve
    (1.588, 0.063, 0.059, 0.082),  # muscular upper neck / smooth nape
    (1.572, 0.066, 0.058, 0.083),  # mid throat (throat mic sits here!)
    (1.546, 0.075, 0.062, 0.088),  # lower neck / traps flare
    (1.516, 0.098, 0.070, 0.095),  # trapezius slope into open shirt collar
    (1.484, 0.118, 0.078, 0.100),  # tucked cleanly inside ribbed undershirt
)


def head_surface_sample(z: float, a: float) -> tuple:
    """Evaluate 3D sculpted masculine head + seamless integrated swept-back hair volume + beard + neck."""
    w, front, back = interpolate_smooth(HEAD_PROFILE, z)
    u, v = sin(a), cos(a)  # u = +X (left), v = +1 at front (-Y)
    a_wrap = ((a + pi) % (2.0 * pi)) - pi
    abs_a = abs(a_wrap)

    crown_round = smoothstep(1.775, 1.842, z)
    jaw_taper = smoothstep(1.685, 1.622, z) * smoothstep(1.595, 1.622, z)
    sq_pow = 0.92 + 0.08 * crown_round + 0.08 * jaw_taper
    x = w * (abs(u) ** sq_pow) * (1.0 if u >= 0.0 else -1.0)

    # Subtle temple hollowing (enhances cheekbone & brow ridge silhouette per operador-0.jpg!)
    temple_in = -0.0028 * exp(-((z - 1.756) / 0.024) ** 2) * exp(-((abs(u) - 0.82) / 0.22) ** 2) * smoothstep(-0.1, 0.5, v)
    x += (1.0 if u >= 0.0 else -1.0) * temple_in

    # Integrated 3D swept-back tactical hair volume directly on the single continuous skull mesh!
    # Zero separate hair shell => zero separate_surface_contacts forehead artifacts, 100% seamless into skin fade!
    z_hairline = 1.778 + 0.007 * exp(-((abs_a - 0.56) / 0.24) ** 2) - 0.044 * ((abs_a / pi) ** 1.35)
    hair_env = smoothstep(z_hairline, z_hairline + 0.028, z) * (1.0 - smoothstep(1.845, 1.856, z))
    quiff_front = 0.0085 * exp(-((z - 1.816) / 0.024) ** 2) * (max(0.0, v) ** 1.4) * (0.72 + 0.28 * smoothstep(-0.6, 0.5, u)) * hair_env
    sweep_ph = 9.0 * (u * 0.85 + v * 0.35) + 52.0 * (z - 1.78)
    hair_wave = (0.0018 * sin(sweep_ph) + 0.0009 * cos(sweep_ph * 2.0 - 2.5 * u)) * hair_env
    x += (1.0 if u >= 0.0 else -1.0) * (hair_wave * 0.65 * abs(u))

    beard_band = exp(-((z - 1.644) / 0.026) ** 2) * smoothstep(-0.12, 0.35, v)
    beard_full = 0.0024 * beard_band

    p_f = 0.84 + 0.14 * crown_round + 0.14 * jaw_taper
    p_b = 0.86 + 0.12 * crown_round
    depth_f = (front + quiff_front + hair_wave + beard_full) * (abs(v) ** p_f) if v >= 0.0 else 0.0
    depth_b = (back + hair_wave * 0.6) * (abs(v) ** p_b) if v < 0.0 else 0.0
    y = -depth_f if v >= 0.0 else depth_b

    def bump(cx: float, cz: float, sx: float, sz: float) -> float:
        return exp(-((abs(x) - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)

    if v > 0.0:
        nose_bridge = 0.0155 * bump(0.0, 1.722, 0.0092, 0.023)
        nose_tip = 0.0215 * bump(0.0, 1.699, 0.0118, 0.0110)
        nostrils = 0.0074 * bump(0.0130, 1.695, 0.0072, 0.0058)
        brow_ridge = 0.0122 * bump(0.026, 1.745, 0.023, 0.0080)
        glabella = -0.0046 * bump(0.0, 1.741, 0.0075, 0.0068)
        eye_socket = -0.0135 * bump(0.0305, 1.7295, 0.0175, 0.0108)
        eyeball_globe = 0.0054 * bump(0.0305, 1.7295, 0.0112, 0.0058)
        upper_lid = 0.0024 * bump(0.0305, 1.7335, 0.0135, 0.0026)
        cheekbone = 0.0088 * bump(0.047, 1.709, 0.021, 0.015)
        cheek_hollow = -0.0042 * bump(0.050, 1.674, 0.018, 0.018)
        mustache_ridge = 0.0054 * bump(0.012, 1.676, 0.024, 0.0062)
        upper_lip = 0.0066 * bump(0.008, 1.6660, 0.018, 0.0045)
        lip_part = -0.0042 * bump(0.007, 1.6620, 0.019, 0.0022)
        lower_lip = 0.0074 * bump(0.007, 1.6565, 0.017, 0.0052)
        sublabial = -0.0038 * bump(0.0, 1.646, 0.015, 0.0065)
        chin_pad = 0.0098 * bump(0.0, 1.630, 0.021, 0.013)
        y -= v * (
            nose_bridge + nose_tip + nostrils + brow_ridge + glabella
            + eye_socket + eyeball_globe + upper_lid + cheekbone + cheek_hollow
            + mustache_ridge + upper_lip + lip_part + lower_lip + sublabial + chin_pad
        )
    else:
        occiput = 0.0065 * bump(0.0, 1.716, 0.046, 0.034)
        nape_col = 0.0042 * bump(0.024, 1.595, 0.020, 0.042)
        y += (-v) * (occiput + nape_col)

    if 1.525 < z < 1.608:
        scm = 0.0042 * exp(-((abs(a) - 1.08) / 0.34) ** 2) * exp(-((z - 1.572) / 0.030) ** 2)
        x += (1.0 if u >= 0.0 else -1.0) * scm

    # Subtle crown vertical sweep lift on top quiff
    z_out = z + 0.0055 * exp(-((z - 1.834) / 0.022) ** 2) * (max(0.0, v) ** 1.3) * (0.72 + 0.28 * smoothstep(-0.6, 0.5, u))

    # Seamless 360-degree cylindrical UV matching generate_grenadier_head_atlas 1:1
    u_tex = a_wrap / (2.0 * pi) + 0.5
    v_tex = clamp((z - 1.484) / (1.856 - 1.484))
    return (x, y, z_out), (u_tex, v_tex)


def build_sculpted_ear(collection: bpy.types.Collection, side: str, sgn: float, mat: bpy.types.Material) -> list:
    """Build crisp anatomical watertight 3D ear sitting proudly outside skull side (C-shaped helix rim,
    antihelix contour, recessed concha shell & smooth rounded earlobe matching operador-0.jpg)."""
    parts = []
    bm = bmesh.new()
    n_u, n_v = 14, 14
    outer_g, inner_g = [], []
    # Anchored cleanly at the outer skull wall (|x|=0.0815 m) so the entire sculpted ear projects naturally (~1.4 cm)!
    base = Vector((sgn * 0.0805, 0.008, 1.718))
    for j in range(n_v):
        tv = j / (n_v - 1)  # 0 bottom lobe -> 1 upper helix
        round_v = math.sqrt(max(0.06, sin(tv * pi)))
        orow, irow = [], []
        for i in range(n_u):
            tu = i / (n_u - 1)  # 0 front attachment -> 1 rear helix rim
            h_span = 0.030 * (2.0 * tv - 1.0)
            w_ear = (0.016 + 0.011 * round_v + 0.004 * smoothstep(0.45, 0.88, tv)) * sin(tu * pi * 0.52 + 0.18)
            helix = 0.0048 * smoothstep(0.52, 0.94, tu) * round_v
            antihelix = 0.0024 * exp(-((tu - 0.62) / 0.14) ** 2 - ((tv - 0.56) / 0.28) ** 2)
            concha = -0.0046 * exp(-((tu - 0.36) / 0.22) ** 2 - ((tv - 0.44) / 0.22) ** 2)
            out_flare = (-0.003 + 0.0155 * (tu ** 0.92)) * (0.52 + 0.48 * round_v)
            thick = 0.0052 * (0.55 + 0.45 * sin(tu * pi)) * (0.48 + 0.52 * round_v)
            ly = w_ear * (0.88 + 0.12 * round_v)
            lz = h_span + 0.0030 * tu * (2.0 * tv - 1.0)
            lx_out = out_flare + helix + antihelix + concha
            lx_in = lx_out - thick
            orow.append(bm.verts.new(base + Vector((sgn * lx_out, ly, lz))))
            irow.append(bm.verts.new(base + Vector((sgn * lx_in, ly * 0.94, lz * 0.96))))
        outer_g.append(orow)
        inner_g.append(irow)

    for j in range(n_v - 1):
        for i in range(n_u - 1):
            bm.faces.new((outer_g[j][i], outer_g[j][i + 1], outer_g[j + 1][i + 1], outer_g[j + 1][i]))
            bm.faces.new((inner_g[j][i], inner_g[j + 1][i], inner_g[j + 1][i + 1], inner_g[j][i + 1]))
    for i in range(n_u - 1):
        bm.faces.new((outer_g[0][i], inner_g[0][i], inner_g[0][i + 1], outer_g[0][i + 1]))
        bm.faces.new((outer_g[-1][i], outer_g[-1][i + 1], inner_g[-1][i + 1], inner_g[-1][i]))
    for j in range(n_v - 1):
        bm.faces.new((outer_g[j][0], outer_g[j + 1][0], inner_g[j + 1][0], inner_g[j][0]))
        bm.faces.new((outer_g[j][-1], inner_g[j][-1], inner_g[j + 1][-1], outer_g[j + 1][-1]))
    parts.append(create_closed_mesh(f"Oreja | pabellón.{side}", bm, mat, collection, smooth=True))
    return parts


def build_head_ears_throatmic(collection: bpy.types.Collection, mats: dict) -> list:
    """Build sculpted masculine head with seamless integrated swept-back 3D hair, 360-deg face/beard/fade UV,
    crisp 3D sculpted ears, and throat mic (zero separate hair-shell z-fight or forehead artifacts!).
    """
    # Strictly uniform Z rings (84 rings, zero hair-thin sliver rings!) evaluated via C1 smooth cubic spline!
    zs = [1.484 + i * (1.856 - 1.484) / 84.0 for i in range(85)]
    segs = 72
    rings = []
    uv_f = []
    for z in zs:
        ring = []
        for i in range(segs):
            a = 2.0 * pi * i / segs
            pos, uf = head_surface_sample(z, a)
            ring.append(pos)
            uv_f.append(uf)
        rings.append(ring)

    head_ob = make_ring_shell(
        "Rostro | Granadero",
        rings,
        mats["rostro"],
        collection,
        smooth=True,
        uv_layers={"GR_Frente": uv_f},
    )
    uv_lay = head_ob.data.uv_layers["GR_Frente"]
    for poly in head_ob.data.polygons:
        us = [uv_lay.data[li].uv[0] for li in poly.loop_indices]
        if max(us) - min(us) > 0.5:
            for li in poly.loop_indices:
                if uv_lay.data[li].uv[0] < 0.5:
                    uv_lay.data[li].uv[0] += 1.0
    head_ob.data.update()
    created = [head_ob]

    # Crisp separate anatomical 3D sculpted ears!
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        created.extend(build_sculpted_ear(collection, side, sgn, mats["piel"]))

    # Tactical Throat Mic / Laryngophone hugging mid-throat snugly (z = 1.572 m, matches operador-0.jpg!)
    bpy.context.view_layer.update()
    inv_h = head_ob.matrix_world.inverted()

    def neck_ray(ang: float, z: float) -> Vector:
        d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        origin = Vector((0.0, 0.0, z)) + d * 0.30
        hit, loc, _, _ = head_ob.ray_cast(inv_h @ origin, inv_h.to_3x3() @ (-d))
        if hit:
            return head_ob.matrix_world @ loc
        pos, _ = head_surface_sample(z, ang)
        return Vector(pos)

    bm_tm = bmesh.new()
    tm_segs = 36
    tm_loops = []
    tm_z = 1.572
    for dz, dr in ((-0.010, -0.003), (-0.010, 0.0035), (-0.007, 0.0052), (0.007, 0.0052), (0.010, 0.0035), (0.010, -0.003)):
        lp = []
        for i in range(tm_segs):
            a = 2.0 * pi * i / tm_segs
            surf = neck_ray(a, tm_z + dz)
            out = Vector((sin(a), -cos(a), 0.0)).normalized()
            lp.append(bm_tm.verts.new(surf + out * dr))
        tm_loops.append(lp)
    for j in range(len(tm_loops)):
        l0 = tm_loops[j]
        l1 = tm_loops[(j + 1) % len(tm_loops)]
        for i in range(tm_segs):
            ni = (i + 1) % tm_segs
            bm_tm.faces.new((l0[i], l0[ni], l1[ni], l1[i]))
    created.append(create_closed_mesh("Laringófono | collar", bm_tm, mats["cincha_oliva"], collection, smooth=True))

    # Twin matte-black acoustic transducer pods flanking front throat
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        ang_p = sgn * 0.44
        surf_p = neck_ray(ang_p, tm_z)
        out_p = Vector((sin(ang_p), -cos(ang_p), 0.0)).normalized()
        created.append(
            make_beveled_box(
                f"Laringófono | transductor.{side}",
                tuple(surf_p + out_p * 0.0065),
                (0.022, 0.013, 0.026),
                mats["polimero_negro"],
                collection,
                rot_deg=(0.0, 0.0, math.degrees(ang_p)),
                bevel_width=0.0032,
                smooth=True,
            )
        )

    return created


# ---------------------------------------------------------------------------
# 2. Olive Military Field Shirt, Open Collar Lapels & White Ribbed Undershirt
# ---------------------------------------------------------------------------

# Athletic solid military build (trimmer V-taper than Rifleman's 0.246 m barrel chest!)
TORSO_PROFILE = (
    (1.552, 0.095, 0.072, 0.092),  # collar root around athletic neck/traps
    (1.530, 0.148, 0.092, 0.106),  # firm military trapezius slope
    (1.500, 0.200, 0.114, 0.120),  # athletic shoulder line
    (1.468, 0.214, 0.130, 0.128),  # deltoid-chest root
    (1.418, 0.212, 0.142, 0.135),  # upper athletic chest
    (1.360, 0.206, 0.146, 0.138),  # pec peak / back lats
    (1.290, 0.194, 0.139, 0.132),  # lower chest / ribs
    (1.205, 0.184, 0.132, 0.126),  # athletic midsection
    (1.125, 0.180, 0.129, 0.123),  # upper waist above tactical belt
    (1.045, 0.178, 0.128, 0.122),  # tactical belt cinch line
    (0.992, 0.189, 0.133, 0.135),  # contoured field shirt below belt
    (0.945, 0.195, 0.135, 0.141),  # hip & upper glute drape
    (0.908, 0.196, 0.134, 0.142),  # soft tailored shirt hem hugging pelvis cleanly
    (0.902, 0.193, 0.131, 0.140),  # tucked cloth hem edge (strictly outside trouser pelvis, zero poke-through)
)


def torso_surface_point(z: float, a: float) -> tuple:
    """Evaluate athletic olive military field shirt surface with organic folds and open V-neck recess."""
    w, front, back = interpolate(TORSO_PROFILE, z)
    u, v = sin(a), cos(a)  # u = +X (left), v = +1 front (-Y)

    x = w * (abs(u) ** 0.90) * (1.0 if u >= 0.0 else -1.0)
    pec = 0.011 * exp(-((abs(u) - 0.44) / 0.28) ** 2 - ((z - 1.372) / 0.066) ** 2)
    sternum = -0.004 * exp(-(u / 0.15) ** 2 - ((z - 1.375) / 0.080) ** 2)
    lats = 0.009 * exp(-((abs(u) - 0.50) / 0.30) ** 2 - ((z - 1.360) / 0.090) ** 2)
    spine_g = -0.005 * exp(-(u / 0.14) ** 2 - ((z - 1.275) / 0.135) ** 2)

    hem_taper = smoothstep(0.902, 0.912, z)
    belt_gather = exp(-((z - 1.045) / 0.090) ** 2) * (0.0040 * sin(7.0 * a + 19.0 * z) + 0.0022 * cos(11.0 * a - 26.0 * z))
    hem_folds = hem_taper * (1.0 - smoothstep(0.904, 1.02, z)) * (0.0032 * sin(6.0 * a + 0.5) + 0.0018 * sin(10.0 * a - 12.0 * z))
    chest_crease = exp(-((z - 1.25) / 0.10) ** 2) * 0.0022 * sin(5.0 * a + 22.0 * z)
    folds = belt_gather + hem_folds + chest_crease

    cinch = -0.0050 * exp(-((z - 1.045) / 0.026) ** 2)

    if v >= 0.0:
        y = -(front + pec + sternum + folds + cinch) * (abs(v) ** 0.78)
    else:
        y = (back + lats + spine_g + folds + cinch) * (abs(v) ** 0.82)

    # Deeply recess front upper V-opening behind the white undershirt & open throat so ZERO green bar blocks the crew neck!
    if v > 0.30 and z > 1.425:
        v_t = clamp((z - 1.430) / 0.122)
        v_half = 0.076 * (0.08 + 0.92 * v_t)
        if abs(x) < v_half + 0.010:
            in_v = smoothstep(v_half + 0.010, max(0.0, v_half - 0.006), abs(x)) * smoothstep(1.425, 1.440, z)
            y += 0.022 * in_v

    z_out = z + 0.0032 * sin(a * 4.0 + 0.4) * (1.0 - smoothstep(0.904, 0.985, z)) * hem_taper
    return x, y, z_out


def build_shirt_and_undershirt(collection: bpy.types.Collection, mats: dict) -> tuple:
    """Build olive military field shirt, 3D open spread collar with crisp folded lapels,
    front placket, chest flap pockets, epaulettes, and clean V-framed white ribbed undershirt.
    """
    zs = sorted(set([r[0] for r in TORSO_PROFILE] + [0.908 + i * (1.552 - 0.908) / 40.0 for i in range(41)]))
    segs = 48
    rings = [[torso_surface_point(z, 2.0 * pi * i / segs) for i in range(segs)] for z in zs]
    torso_ob = make_ring_shell("Camisa | torso oliva", rings, mats["camisa_oliva"], collection, smooth=True)
    created = [torso_ob]

    bpy.context.view_layer.update()
    inv_t = torso_ob.matrix_world.inverted()

    def t_ray(ang: float, z: float) -> Vector:
        d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        origin = Vector((0.0, 0.0, z)) + d * 0.60
        hit, loc, _, _ = torso_ob.ray_cast(inv_t @ origin, inv_t.to_3x3() @ (-d))
        if hit:
            return torso_ob.matrix_world @ loc
        return Vector(torso_surface_point(z, ang))

    # 1. Clean V-shaped 3D White Ribbed Crew-Neck Undershirt strictly framed INSIDE the olive shirt V-opening!
    # Matches Grenadier_Front3Q_Detail.jpg: triangular white ribbed chest bib from z=1.434 (apex) up to z=1.536 crew neck!
    under_rings = []
    u_rows = (
        (1.434, 0.008),
        (1.452, 0.026),
        (1.472, 0.044),
        (1.494, 0.060),
        (1.514, 0.072),
        (1.530, 0.076),
        (1.542, 0.074),
    )
    n_u = 13
    for z, hw in u_rows:
        t_top = smoothstep(1.500, 1.542, z)
        outer_r, inner_r = [], []
        for i in range(n_u):
            s = 2.0 * i / (n_u - 1) - 1.0  # -1 .. +1
            px = s * hw
            w_p, front_p, _ = interpolate(TORSO_PROFILE, min(z, 1.552))
            u_s = clamp(px / max(w_p, 1e-4), -0.95, 0.95)
            v_s = math.sqrt(max(0.05, 1.0 - u_s * u_s))
            py_base = -(front_p * (v_s ** 0.78))
            # Crew-neck dip at center chest top (z dips gracefully to 1.522 at center, rises to 1.542 at collar sides)
            z_mod = z - 0.018 * (1.0 - s * s) * t_top
            outer_r.append((px, py_base - 0.0020, z_mod))
            inner_r.append((px * 0.92, py_base + 0.0140, z_mod))
        under_rings.append(outer_r + list(reversed(inner_r)))
    created.append(make_ring_shell("Camiseta | interior blanca", under_rings, mats["camiseta_blanca"], collection, smooth=True))

    # Raised ribbed crew-neck collar trim hugging the front base of the bare throat cleanly above the V-bib
    crew_pts = []
    n_cr = 21
    for i in range(n_cr):
        s = 2.0 * i / (n_cr - 1) - 1.0
        px = s * 0.074
        z_cr = 1.542 - 0.018 * (1.0 - s * s)
        w_p, front_p, _ = interpolate(TORSO_PROFILE, min(z_cr + 0.008, 1.552))
        u_s = clamp(px / max(w_p, 1e-4), -0.95, 0.95)
        v_s = math.sqrt(max(0.05, 1.0 - u_s * u_s))
        py = -(front_p * (v_s ** 0.78)) - 0.0028
        crew_pts.append(Vector((px, py, z_cr)))
    created.append(make_lofted_tube("Camiseta | cuello blanco", crew_pts, [(0.0046, 0.0048)] * n_cr, mats["camiseta_blanca"], collection, segments=8))

    # 2. 3D Military Spread Shirt Collar (rear neck stand + crisp folded pointed lapels framing the V)
    stand_rings = []
    n_st = 24
    for dz, dr in ((-0.008, -0.004), (-0.004, 0.005), (0.012, 0.007), (0.022, 0.004), (0.023, -0.002)):
        outer_s, inner_s = [], []
        for i in range(n_st):
            ang = 0.72 + (2.0 * pi - 1.44) * (i / (n_st - 1))
            u_s, v_s = sin(ang), cos(ang)
            rx = 0.080 + 0.012 * smoothstep(0.0, -0.5, v_s)
            ry_f, ry_b = 0.070, 0.092
            px = rx * u_s
            py = -ry_f * v_s if v_s >= 0 else ry_b * (-v_s)
            out_d = Vector((u_s, -v_s, 0.0)).normalized()
            p = Vector((px, py, 1.540 + dz))
            outer_s.append(tuple(p + out_d * (dr + 0.0035)))
            inner_s.append(tuple(p + out_d * (dr - 0.0035)))
        stand_rings.append(outer_s + list(reversed(inner_s)))
    created.append(make_ring_shell("Camisa | cuello trasero", stand_rings, mats["camisa_oliva"], collection, smooth=True))

    # Crisp folded pointed military shirt lapels + V-edge trim seamlessly framing the white crew-neck undershirt!
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        # Crisp folded shirt V-edge piping running from bottom V apex up along neck sides
        vedge_pts = []
        for z_v, x_v in ((1.430, 0.004), (1.452, 0.024), (1.476, 0.045), (1.500, 0.062), (1.524, 0.074), (1.544, 0.080)):
            w_p, front_p, _ = interpolate(TORSO_PROFILE, min(z_v, 1.552))
            u_s = clamp(x_v / max(w_p, 1e-4), 0.0, 0.95)
            v_s = math.sqrt(max(0.05, 1.0 - u_s * u_s))
            py_v = -(front_p * (v_s ** 0.78)) - 0.0042
            vedge_pts.append(Vector((sgn * x_v, py_v, z_v)))
        created.append(make_lofted_tube(f"Camisa | borde V.{side}", vedge_pts, [(0.0052, 0.0042)] * len(vedge_pts), mats["camisa_oliva"], collection, segments=8))

        # Thin realistic folded collar lapel lying cleanly on collarbone/upper chest (matches Front3Q_Detail!)
        lapel_rings = []
        lapel_rows = (
            (1.556, 0.074, 0.100, 0.004),
            (1.540, 0.072, 0.118, 0.006),
            (1.518, 0.064, 0.126, 0.007),
            (1.494, 0.054, 0.118, 0.007),
            (1.474, 0.044, 0.092, 0.006),
            (1.458, 0.032, 0.052, 0.004),
        )
        for z_l, x_in, x_out, lift in lapel_rows:
            outer_l, inner_l = [], []
            w_p, front_p, _ = interpolate(TORSO_PROFILE, min(z_l, 1.552))
            for k in range(6):
                tk = k / 5.0
                xl = sgn * (x_in + tk * (x_out - x_in))
                u_s = clamp(abs(xl) / max(w_p, 1e-4), 0.0, 0.96)
                v_s = math.sqrt(max(0.05, 1.0 - u_s * u_s))
                py_s = -(front_p * (v_s ** 0.78))
                p_out = Vector((xl, py_s - lift - 0.003 * sin(pi * tk), z_l))
                p_in = Vector((xl, py_s - lift + 0.0045, z_l - 0.0008))
                outer_l.append(tuple(p_out))
                inner_l.append(tuple(p_in))
            lapel_rings.append(outer_l + list(reversed(inner_l)))
        created.append(make_ring_shell(f"Camisa | solapa.{side}", lapel_rings, mats["camisa_oliva"], collection, smooth=True))

        # 3D Olive Chest Flap Pockets (partially visible under H-harness & bandolier)
        ang_p = sgn * 0.48
        surf_p = t_ray(ang_p, 1.335)
        out_p = Vector((sin(ang_p), -cos(ang_p), 0.0)).normalized()
        created.append(
            make_beveled_box(
                f"Camisa | bolsillo pecho.{side}",
                tuple(surf_p + out_p * 0.005),
                (0.092, 0.016, 0.105),
                mats["camisa_oliva"],
                collection,
                rot_deg=(4.0, 0.0, math.degrees(ang_p)),
                bevel_width=0.0035,
            )
        )
        surf_fl = t_ray(ang_p, 1.384)
        created.append(
            make_beveled_box(
                f"Camisa | solapa pecho.{side}",
                tuple(surf_fl + out_p * 0.0085),
                (0.096, 0.015, 0.036),
                mats["camisa_oliva"],
                collection,
                rot_deg=(6.0, 0.0, math.degrees(ang_p)),
                bevel_width=0.003,
            )
        )

        # Military shoulder epaulette tab on top of shoulder
        ep_pts = [
            (sgn * 0.105, 0.004, 1.542),
            (sgn * 0.145, 0.002, 1.527),
            (sgn * 0.185, 0.000, 1.509),
            (sgn * 0.212, -0.002, 1.494),
        ]
        created.append(
            make_lofted_tube(
                f"Camisa | hombrera.{side}",
                ep_pts,
                [(0.018, 0.0045)] * len(ep_pts),
                mats["camisa_oliva"],
                collection,
                segments=8,
                up_hint=Vector((0.0, 0.0, 1.0)),
            )
        )

    # 3. Center front shirt button placket from open V apex down to bottom hem
    placket_pts = []
    for z_p in [0.910, 0.960, 1.045, 1.140, 1.240, 1.340, 1.425]:
        surf_c = t_ray(0.0, z_p)
        placket_pts.append(Vector((0.0, surf_c.y - 0.0035, z_p)))
    created.append(
        make_lofted_tube(
            "Camisa | tapeta frontal",
            placket_pts,
            [(0.017, 0.0045)] * len(placket_pts),
            mats["camisa_oliva"],
            collection,
            segments=8,
            up_hint=Vector((0.0, -1.0, 0.0)),
        )
    )

    return torso_ob, created


# ---------------------------------------------------------------------------
# 3. Rolled-Up Sleeves, Muscular Forearms & Black Fingerless Tactical Gloves
# ---------------------------------------------------------------------------

def build_arms_sleeves_gloves(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    mats: dict,
) -> list:
    """Build olive military rolled-up sleeves with folded cuffs, muscular bare forearms,
    black fingerless tactical gloves with hard knuckle guards, and sculpted bare fingers.
    """
    created = []

    for side, sgn in (("L", 1.0), ("R", -1.0)):
        pref = "Left" if side == "L" else "Right"
        sh = rig.matrix_world @ rig.data.bones[pref + "UpperArm"].head_local
        el = rig.matrix_world @ rig.data.bones[pref + "LowerArm"].head_local
        wr = rig.matrix_world @ rig.data.bones[pref + "Hand"].head_local
        upper = el - sh
        fore = wr - el

        # Athletic military arm proportions (solid muscle, slightly leaner than bulky Rifleman)
        arm_stations = (
            (-0.22, 0.044, 0.056),
            (-0.10, 0.058, 0.070),
            (0.00, 0.065, 0.075),   # firm deltoid root
            (0.20, 0.066, 0.075),
            (0.45, 0.062, 0.070),   # mid upper arm
            (0.72, 0.056, 0.064),   # lower bicep
            (0.95, 0.049, 0.054),   # elbow joint
            (1.12, 0.054, 0.055),   # upper forearm (under rolled cuff)
            (1.28, 0.057, 0.054),   # brachioradialis peak below cuff
            (1.50, 0.049, 0.045),   # mid bare forearm
            (1.72, 0.039, 0.036),   # lower forearm
            (1.90, 0.033, 0.030),   # wrist inside glove cuff
            (2.04, 0.031, 0.026),   # cleanly inside palm base
        )

        def eval_arm_pt(t: float, a: float, mode: str) -> Vector:
            w, d = interpolate(arm_stations, t)
            axis = upper.normalized().lerp(fore.normalized(), smoothstep(0.84, 1.16, t)).normalized()
            outside = Vector((-axis.z * sgn, 0.0, axis.x * sgn)).normalized()
            center = sh + upper * t if t <= 1.0 else el + fore * (t - 1.0)
            u, v = sin(a), cos(a)

            if mode == "sleeve":
                # Draped olive military sleeve down to just below elbow (t = 1.24)
                root_t = 1.0 - smoothstep(-0.22, 0.22, t)
                w = w + 0.0115 - 0.013 * root_t * max(0.0, u)
                d = d + 0.0115
                elbow_folds = 0.0038 * exp(-((t - 0.96) / 0.16) ** 2) * sin(5.0 * a + 24.0 * t)
                drape = 0.0028 * sin(4.0 * a + 12.0 * t) * smoothstep(0.10, 1.10, t)
                w += elbow_folds + drape
                d += elbow_folds + drape
                center = center + Vector((0.0, 0.0, -0.015 * root_t - 0.006 * smoothstep(-0.04, 0.90, t) * max(0.0, -u)))
                p = center + outside * (w * u) + Vector((0.0, -d * v, 0.0))
                if t < 0.05:
                    p.x -= sgn * 0.020 * (1.0 - smoothstep(-0.22, 0.05, t))
                return p
            elif mode == "cuff":
                # Thick 3D folded rolled-up sleeve cuff (t in [1.13 .. 1.30]) with clean bake clearance over sleeve & forearm
                tc = clamp((t - 1.13) / (1.30 - 1.13))
                bulge = sin(pi * tc) ** 0.58
                pleat = 0.0022 * sin(6.0 * a + 18.0 * tc) * bulge
                rw = w + 0.0165 + 0.0110 * bulge + pleat
                rd = d + 0.0165 + 0.0110 * bulge + pleat
                return center + outside * (rw * u) + Vector((0.0, -rd * v, 0.0))
            else:
                # Bare muscular forearm with brachioradialis & flexor definition
                brachio = 0.0065 * exp(-((t - 1.32) / 0.22) ** 2) * (max(u, 0.0) ** 2 + 0.55 * max(v, 0.0) ** 2)
                flexor = 0.0045 * exp(-((t - 1.44) / 0.24) ** 2) * max(-v, 0.0) ** 2
                return center + outside * ((w + brachio) * u) + Vector((0.0, -(d + flexor) * v, 0.0))

        # A. Olive Military Sleeve (t = -0.22 -> 1.24)
        sl_ts = [-0.22 + i * (1.24 - (-0.22)) / 26.0 for i in range(27)]
        sl_rings = [[tuple(eval_arm_pt(t, 2.0 * pi * i / 24, "sleeve")) for i in range(24)] for t in sl_ts]
        created.append(make_ring_shell(f"Camisa | manga.{side}", sl_rings, mats["camisa_oliva"], collection, smooth=True))

        # B. Thick Sculpted Rolled-Up Sleeve Cuff (t = 1.13 -> 1.30)
        cf_ts = [1.13 + i * (1.30 - 1.13) / 10.0 for i in range(11)]
        cf_rings = [[tuple(eval_arm_pt(t, 2.0 * pi * i / 24, "cuff")) for i in range(24)] for t in cf_ts]
        created.append(make_ring_shell(f"Camisa | doblez manga.{side}", cf_rings, mats["camisa_oliva"], collection, smooth=True))

        # C. Muscular Bare Forearm (starts cleanly inside cuff at t=1.16 -> enters glove wrist at t=2.04)
        fa_ts = [1.16 + i * (2.04 - 1.16) / 22.0 for i in range(23)]
        fa_rings = [[tuple(eval_arm_pt(t, 2.0 * pi * i / 22, "forearm")) for i in range(22)] for t in fa_ts]
        created.append(make_ring_shell(f"Brazo.{side}", fa_rings, mats["piel"], collection, smooth=True))

        # D. Black Fingerless Tactical Gloves + Hard Knuckle Guards + Exposed Male Fingers
        chains = {}
        for finger in ("Index", "Middle", "Ring", "Little", "Thumb"):
            chain = [rig.data.bones[pref + finger + j] for j in ("Proximal", "Intermediate", "Distal")]
            chains[finger] = [rig.matrix_world @ b.head_local for b in chain] + [rig.matrix_world @ chain[-1].tail_local]

        wrist = rig.matrix_world @ rig.data.bones[pref + "Hand"].head_local
        knuckles = (chains["Index"][0] + chains["Little"][0]) * 0.5
        span = chains["Little"][0] - chains["Index"][0]
        width_dir = span.normalized()
        palm_axis = (knuckles - wrist).normalized()
        normal = palm_axis.cross(width_dir).normalized()  # dorsal/palmar normal
        # Ensure dorsal_dir points outward/upward (back of hand in A-pose has +Z and slightly +Y)
        dorsal = normal if normal.z > 0 else -normal
        half = span.length * 0.5

        # Glove wrist cuff & velcro strap hugging wrist tightly
        cuff_pts = [wrist - palm_axis * 0.032, wrist - palm_axis * 0.015, wrist + palm_axis * 0.008]
        created.append(
            make_lofted_tube(
                f"Guante | puño.{side}",
                cuff_pts,
                [(0.036, 0.032), (0.037, 0.033), (0.036, 0.030)],
                mats["guante_tela"],
                collection,
                segments=18,
                up_hint=dorsal,
            )
        )
        # Molded wrist velcro strap tab on dorsal wrist
        strap_pos = wrist - palm_axis * 0.014 + dorsal * 0.028
        strap_rot = Matrix((width_dir, palm_axis, dorsal)).transposed().to_euler("XYZ")
        created.append(
            make_beveled_box(
                f"Guante | correa muñeca.{side}",
                tuple(strap_pos),
                (0.052, 0.020, 0.008),
                mats["guante_nudillos"],
                collection,
                rot_deg=tuple(math.degrees(a) for a in strap_rot),
                bevel_width=0.0022,
            )
        )

        # Contoured black fingerless tactical glove palm body
        palm_path = [wrist.lerp(knuckles, t) for t in (-0.18, 0.04, 0.28, 0.55, 0.82, 1.02, 1.14)]
        palm_sizes = (
            (0.034, 0.029),
            (0.036, 0.027),
            (0.040, 0.024),
            (half + 0.0115, 0.0205),
            (half + 0.0135, 0.0180),
            (half + 0.0110, 0.0150),
            (half + 0.0030, 0.0118),
        )
        created.append(
            make_lofted_tube(f"Guante | palma.{side}", palm_path, palm_sizes, mats["guante_tela"], collection, segments=20, up_hint=dorsal)
        )

        # Glove thenar thumb-base pad
        thumb_pad_pts = [
            wrist.lerp(chains["Thumb"][0], 0.16) - dorsal * 0.004,
            wrist.lerp(chains["Thumb"][0], 0.62) - dorsal * 0.005,
            chains["Thumb"][0].lerp(chains["Thumb"][1], 0.42),
        ]
        created.append(
            make_lofted_tube(
                f"Guante | tenar.{side}",
                thumb_pad_pts,
                [(0.0195, 0.0155), (0.0205, 0.0165), (0.0145, 0.0125)],
                mats["guante_tela"],
                collection,
                segments=12,
                up_hint=dorsal,
            )
        )

        # Hard-molded dark protective knuckle guard bar snugly hugging the 4 dorsal MCP knuckles
        knuckle_pts = [
            chains["Index"][0] + dorsal * 0.0100 - width_dir * 0.003,
            chains["Middle"][0] + dorsal * 0.0118,
            chains["Ring"][0] + dorsal * 0.0114,
            chains["Little"][0] + dorsal * 0.0092 + width_dir * 0.003,
        ]
        created.append(
            make_lofted_tube(
                f"Guante | nudillos.{side}",
                knuckle_pts,
                [(0.0082, 0.0055), (0.0092, 0.0062), (0.0088, 0.0058), (0.0076, 0.0052)],
                mats["guante_nudillos"],
                collection,
                segments=10,
                up_hint=dorsal,
            )
        )

        # Fingerless glove proximal sleeves + bare exposed masculine fingers
        for finger, joints in chains.items():
            r_base = {"Index": 0.0098, "Middle": 0.0101, "Ring": 0.0091, "Little": 0.0078, "Thumb": 0.0120}[finger]
            # 1. Black fingerless glove collar covering proximal phalanx base (0 .. 0.55 of first segment)
            g_start = joints[0] - (joints[1] - joints[0]).normalized() * 0.006
            g_mid = joints[0].lerp(joints[1], 0.28)
            g_end = joints[0].lerp(joints[1], 0.54)
            created.append(
                make_lofted_tube(
                    f"Guante | dedo {finger}.{side}",
                    [g_start, g_mid, g_end],
                    [(r_base * 1.15, r_base * 1.06), (r_base * 1.12, r_base * 1.04), (r_base * 1.08, r_base * 1.00)],
                    mats["guante_tela"],
                    collection,
                    segments=10,
                    up_hint=dorsal,
                )
            )
            # 2. Bare articulated masculine finger starting safely inside glove sleeve out to fingertip
            f_path = []
            f_radii = []
            for j, (st, en) in enumerate(zip(joints, joints[1:])):
                t_samples = ((0.35, 0.94), (0.78, 0.88)) if j == 0 else ((0.0, 0.96), (0.38, 0.88), (0.78, 0.83))
                for t_loc, fac in t_samples:
                    f_path.append(st.lerp(en, t_loc))
                    r = r_base * fac * (1.0 - 0.12 * j)
                    f_radii.append((r, 0.90 * r))
            f_path.append(joints[-1])
            f_radii.append((r_base * 0.44, r_base * 0.38))
            created.append(
                make_lofted_tube(f"Dedo | {finger}.{side}", f_path, f_radii, mats["piel"], collection, segments=10, up_hint=dorsal)
            )

    return created


# ---------------------------------------------------------------------------
# 4. Olive Cargo Trousers, Bellows Pockets & Hard-Shell Olive Knee Pads + Straps
# ---------------------------------------------------------------------------

def _leg_center_and_radii(rig: bpy.types.Object, side: str, z: float) -> tuple:
    """Compute leg centerline and athletic military cargo trouser radii at height z.

    Shifts upper-thigh soft tissue slightly medially relative to the lateral femur bone axis so
    the outer hip flows smoothly out of the pelvis without a horizontal shelf and inner thighs
    form a natural anatomical crotch junction.
    """
    pref = "Left" if side == "L" else "Right"
    sgn = 1.0 if side == "L" else -1.0
    hip = rig.matrix_world @ rig.data.bones[pref + "UpperLeg"].head_local
    knee = rig.matrix_world @ rig.data.bones[pref + "LowerLeg"].head_local
    ankle = rig.matrix_world @ rig.data.bones[pref + "Foot"].head_local

    if z >= knee.z:
        t = clamp((z - knee.z) / max(hip.z - knee.z, 1e-4))
        c = knee.lerp(hip, t)
        t_med = smoothstep(knee.z, 0.855, z)
        c = Vector((c.x - sgn * 0.028 * t_med, c.y - 0.004 * t_med, c.z))
    else:
        t = clamp((z - ankle.z) / max(knee.z - ankle.z, 1e-4))
        c = ankle.lerp(knee, t)

    # Tailored solid military cargo trousers with smooth pelvis-to-thigh silhouette
    stations = (
        (0.205, 0.053, 0.065),  # tucked cleanly inside tall combat boot shaft (z=0.262)
        (0.242, 0.065, 0.074),  # soft gather into boot collar
        (0.266, 0.078, 0.083),  # natural bloused trouser cuff overhang
        (0.300, 0.083, 0.087),  # bloused shin cargo volume
        (0.355, 0.081, 0.086),  # lower calf
        (0.430, 0.078, 0.084),  # mid calf
        (0.515, 0.077, 0.084),  # lower knee
        (0.585, 0.082, 0.088),  # knee joint
        (0.670, 0.089, 0.095),  # lower thigh
        (0.760, 0.094, 0.105),  # solid athletic thigh
        (0.840, 0.096, 0.116),  # upper thigh at glute/crotch junction
        (0.870, 0.096, 0.119),  # top thigh blend into pelvis
    )
    rx, ry = interpolate(stations, z)
    return c, rx, ry


def build_cargo_trousers_and_kneepads(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    mats: dict,
) -> tuple:
    """Build continuous watertight olive cargo trousers, 3D bellows cargo pockets,
    ergonomic hard-shell olive knee pads with rivets, and dual rear retention straps.
    """
    bm = bmesh.new()

    # Pelvis follows true hip & glute contour flush below shirt hem, tapering safely 9-10mm inside shirt above z=0.896
    pelvis_zs = [1.045, 1.005, 0.965, 0.928, 0.896, 0.864]
    n_pelv = 48
    pelv_rings = []

    for z in pelvis_zs:
        t_c = clamp((z - 0.864) / (1.045 - 0.864))
        t_in = smoothstep(0.872, 0.916, z)
        rx = 0.194 - 0.028 * (t_c ** 1.10) - 0.005 * t_in
        ry_f = 0.124 - 0.008 * t_c - 0.004 * t_in
        ry_b = 0.132 - 0.018 * (t_c ** 1.10) - 0.006 * t_in
        ring = []
        for i in range(n_pelv):
            a = 2.0 * pi * i / n_pelv
            u, v = sin(a), cos(a)
            x = rx * (abs(u) ** 0.88) * (1.0 if u >= 0 else -1.0)
            glute = 0.0095 * exp(-((abs(u) - 0.44) / 0.32) ** 2) * (1.0 - 0.72 * t_in) if v < 0 else 0.0
            cleft = -0.0045 * exp(-(abs(u) / 0.12) ** 2) * (1.0 - t_c) if v < -0.5 else 0.0
            crease = 0.0030 * sin(6.0 * a + 22.0 * z) * (1.0 - t_c)
            y = -(ry_f + crease) * (abs(v) ** 0.78) if v >= 0 else (ry_b + glute + cleft + crease) * (abs(v) ** 0.82)
            z_loc = z - 0.014 * (1.0 - t_c) * exp(-(abs(u) / 0.16) ** 2)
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
        p.z = 0.824 + 0.018 * ((tk - 0.5) * 2.0) ** 2
        saddle.append(bm.verts.new(p))

    left_top = [bottom_ring[i] for i in range(25)] + list(reversed(saddle))
    right_top = [bottom_ring[i % n_pelv] for i in range(24, 49)] + list(saddle)

    leg_zs = [
        0.840, 0.814, 0.786, 0.754, 0.720, 0.684, 0.648, 0.614, 0.582, 0.552,
        0.522, 0.492, 0.458, 0.420, 0.382, 0.346, 0.316, 0.292, 0.274,
        0.258, 0.244, 0.230, 0.216, 0.205,
    ]

    for side, sgn, start_loop in (("L", 1.0, left_top), ("R", -1.0, right_top)):
        n_loop = len(start_loop)
        c0, _, _ = _leg_center_and_radii(rig, side, 0.855)
        loop_angles = [atan2(v.co.x - c0.x, -(v.co.y - c0.y)) for v in start_loop]

        prev_loop = start_loop
        for z in leg_zs:
            c, rx, ry = _leg_center_and_radii(rig, side, z)
            new_loop = []
            knee_fold = exp(-((z - 0.570) / 0.085) ** 2)
            blouse_fold = exp(-((z - 0.295) / 0.068) ** 2)
            thigh_fold = exp(-((z - 0.735) / 0.095) ** 2)
            glute_blend = smoothstep(0.765, 0.848, z)
            for ang in loop_angles:
                u, v = sin(ang), cos(ang)
                f_val = (
                    0.0052 * knee_fold * sin(58.0 * z + 2.0 * u - 1.2 * v)
                    + 0.0080 * blouse_fold * (0.45 + 0.55 * sin(64.0 * z + 2.8 * sin(ang) + 0.7 * sgn))
                    + 0.0038 * thigh_fold * sin(42.0 * z - 1.8 * v)
                )
                # Subtle rear gluteal transition on top rings so buttocks blend seamlessly into hamstrings
                glute_back = 0.011 * glute_blend * max(0.0, -v) ** 1.4
                px = c.x + (rx + f_val) * u
                py = c.y - (ry + f_val + glute_back) * v
                if sgn > 0:
                    px = max(0.005, px)
                else:
                    px = min(-0.005, px)
                pz = z - 0.009 * blouse_fold * (0.5 + 0.5 * cos(ang * 2.0 + sgn))
                new_loop.append(bm.verts.new((px, py, pz)))

            for i in range(n_loop):
                j = (i + 1) % n_loop
                bm.faces.new((prev_loop[i], prev_loop[j], new_loop[j], new_loop[i]))
            prev_loop = new_loop

        bot_c = bm.verts.new(sum((v.co for v in prev_loop), Vector()) / n_loop)
        for i in range(n_loop):
            j = (i + 1) % n_loop
            bm.faces.new((prev_loop[i], prev_loop[j], bot_c))

    trousers_ob = create_closed_mesh("Pantalón | piernas cargo", bm, mats["pantalon_oliva"], collection, smooth=True)
    created = [trousers_ob]

    bpy.context.view_layer.update()
    inv_tr = trousers_ob.matrix_world.inverted()

    def trace_thigh(side_sgn: float, y: float, z: float) -> float:
        hit, loc, _, _ = trousers_ob.ray_cast(
            inv_tr @ Vector((side_sgn * 0.60, y, z)),
            inv_tr.to_3x3() @ Vector((-side_sgn, 0.0, 0.0)),
        )
        return (trousers_ob.matrix_world @ loc).x if hit else side_sgn * 0.218

    def trace_leg_radial(leg_c: Vector, ang: float, z: float, side_sgn: float) -> Vector:
        d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        ray_dist = 0.140
        if d.x * side_sgn < -0.05:
            max_x_dist = max(0.090, (abs(leg_c.x) - 0.008) / abs(d.x))
            ray_dist = min(ray_dist, max_x_dist)
        origin = Vector((leg_c.x, leg_c.y, z)) + d * ray_dist
        hit, loc, _, _ = trousers_ob.ray_cast(inv_tr @ origin, inv_tr.to_3x3() @ (-d), distance=ray_dist)
        if hit:
            wloc = trousers_ob.matrix_world @ loc
            if wloc.x * side_sgn > 0.002 and (wloc - Vector((leg_c.x, leg_c.y, z))).length < 0.130:
                return wloc
        _, rx, ry = _leg_center_and_radii(rig, "L" if side_sgn > 0 else "R", z)
        return Vector((leg_c.x + rx * sin(ang), leg_c.y - ry * cos(ang), z))

    for side, sgn in (("L", 1.0), ("R", -1.0)):
        # 1. Sculpted Olive Bellows Cargo Pockets + Angled Flaps on mid-outer thighs (cleanly below hip hinge!)
        for label, z_top, z_bot, depth in (("bolsillo cargo", 0.802, 0.634, 0.020), ("solapa cargo", 0.816, 0.768, 0.026)):
            verts, faces = [], []
            for back in (False, True):
                for j in range(7):
                    vf = j / 6.0
                    for i in range(9):
                        uf = i / 4.0 - 1.0
                        y = 0.008 + uf * (0.058 - 0.005 * vf)
                        z = z_top + (z_bot - z_top) * vf + 0.009 * uf * uf * vf
                        lift = -0.008 if back else 0.003 + depth * (0.28 + 0.72 * (1.0 - uf * uf)) * (0.72 + 0.28 * sin(vf * pi))
                        if not back and label.startswith("bolsillo"):
                            lift -= 0.0065 * exp(-((abs(uf) - 0.45) / 0.14) ** 2) * sin(vf * pi)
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
            p_vs = [p_bm.verts.new(v) for v in verts]
            for f in faces:
                p_bm.faces.new([p_vs[idx] for idx in f])
            created.append(create_closed_mesh(f"Pantalón | {label}.{side}", p_bm, mats["pantalon_oliva"], collection, smooth=True))

        # 2. Ergonomic Molded Hard-Shell Olive Knee Pads (rounded pad base + raised hard polymer cap + 4 rivets!)
        # Backing cushion pad hugging front/sides of knee
        pad_zs = [0.495, 0.520, 0.550, 0.582, 0.614, 0.640, 0.658]
        pad_rings = []
        for idx_z, z in enumerate(pad_zs):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z)
            t_v = sin(pi * (idx_z + 0.25) / (len(pad_zs) - 0.40))
            spread = 1.18 * (0.52 + 0.48 * t_v)
            a_row = [spread * i / 6.0 for i in range(-6, 7)]
            outer_pts, inner_pts = [], []
            for a in a_row:
                surf = trace_leg_radial(c_leg, a, z, sgn)
                out_dir = Vector((sin(a), -cos(a), 0.0)).normalized()
                edge_t = math.sqrt(max(0.0, 1.0 - (a / max(spread, 1e-4)) ** 2))
                lift = 0.004 + 0.0085 * edge_t * (0.45 + 0.55 * t_v)
                outer_pts.append(tuple(surf + out_dir * lift))
                inner_pts.append(tuple(surf - out_dir * 0.005))
            pad_rings.append(outer_pts + list(reversed(inner_pts)))
        created.append(make_ring_shell(f"Pantalón | base rodillera.{side}", pad_rings, mats["cincha_oliva"], collection, smooth=True))

        # Raised ergonomic molded hard-shell olive polymer knee cap
        cap_zs = [0.508, 0.528, 0.554, 0.582, 0.608, 0.630, 0.646]
        cap_rings = []
        for idx_z, z in enumerate(cap_zs):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z)
            t_v = sin(pi * (idx_z + 0.22) / (len(cap_zs) - 0.44))
            spread = 0.88 * (0.48 + 0.52 * t_v)
            a_row = [spread * i / 6.0 for i in range(-6, 7)]
            outer_pts, inner_pts = [], []
            for a in a_row:
                surf = trace_leg_radial(c_leg, a, z, sgn)
                out_dir = Vector((sin(a), -cos(a), 0.0)).normalized()
                edge_t = math.sqrt(max(0.0, 1.0 - (a / max(spread, 1e-4)) ** 2))
                dome = 0.0095 + 0.0115 * (edge_t ** 0.7) * (0.40 + 0.60 * t_v)
                outer_pts.append(tuple(surf + out_dir * dome))
                inner_pts.append(tuple(surf + out_dir * 0.002))
            cap_rings.append(outer_pts + list(reversed(inner_pts)))
        created.append(make_ring_shell(f"Pantalón | rodillera rígida.{side}", cap_rings, mats["rodillera_oliva"], collection, smooth=True))

        # 4 Perimeter fastener rivets per knee pad (visible in Grenadier_Turnaround_Ortho.jpg!)
        for r_idx, (r_ang, r_z) in enumerate(((-0.56, 0.614), (0.56, 0.614), (-0.54, 0.540), (0.54, 0.540))):
            c_leg, _, _ = _leg_center_and_radii(rig, side, r_z)
            surf_r = trace_leg_radial(c_leg, r_ang, r_z, sgn)
            out_r = Vector((sin(r_ang), -cos(r_ang), 0.0)).normalized()
            r_rot = out_r.to_track_quat("Z", "Y").to_euler("XYZ")
            created.append(
                make_capped_cylinder(
                    f"Pantalón | remache rodillera {r_idx + 1}.{side}",
                    tuple(surf_r + out_r * 0.0155),
                    radius=0.0046,
                    depth=0.006,
                    mat=mats["acero_oscuro"],
                    collection=collection,
                    rot_deg=tuple(math.degrees(a) for a in r_rot),
                    verts=10,
                    bevel_width=0.001,
                    smooth=False,
                )
            )

        # 3. Dual Horizontal Olive Elastic Retention Straps wrapping completely around the back of each leg
        for strap_idx, z_mid in ((1, 0.608), (2, 0.526)):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z_mid)
            s_pts = []
            n_st = 22
            for i in range(n_st):
                tf = i / (n_st - 1)
                ang = 1.05 + tf * (2.0 * pi - 2.10)
                surf = trace_leg_radial(c_leg, ang, z_mid, sgn)
                out_dir = Vector((sin(ang), -cos(ang), 0.0)).normalized()
                s_pts.append(surf + out_dir * 0.0040)
            created.append(
                make_lofted_tube(
                    f"Pantalón | correa rodilla {strap_idx}.{side}",
                    s_pts,
                    [(0.0038, 0.0120)] * n_st,
                    mats["cincha_oliva"],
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
                    tuple(surf_b + out_b * 0.0058),
                    (0.010, 0.022, 0.027),
                    mats["polimero_negro"],
                    collection,
                    bevel_width=0.002,
                )
            )

    return trousers_ob, created


# ---------------------------------------------------------------------------
# 5. Reusable Sculpted Grenades (40mm Brass/Olive, M67 Spherical, Mk2 Pineapple)
# ---------------------------------------------------------------------------

def build_40mm_grenade(
    prefix: str,
    center: Vector,
    axis_up_left: Vector,
    out_normal: Vector,
    mats: dict,
    collection: bpy.types.Collection,
) -> list:
    """Build one detailed 40mm grenade: olive dome warhead, dark elastic band, machined brass casing."""
    z_ax = axis_up_left.normalized()
    x_ax = out_normal.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    xf = Matrix.Translation(center) @ Matrix((x_ax, y_ax, z_ax)).transposed().to_4x4()

    created = []
    # 1. Brass cartridge casing (lower half: lz in [-0.044 .. +0.003], radius ~0.0195 m, grooved extractor rim!)
    brass_profile = (
        (-0.044, 0.0175),
        (-0.042, 0.0205),  # extractor rim
        (-0.038, 0.0205),
        (-0.036, 0.0182),  # extractor groove
        (-0.033, 0.0198),
        (-0.002, 0.0198),
        (0.003, 0.0185),
    )
    segs = 20
    b_rings = []
    for lz, rad in brass_profile:
        b_rings.append([tuple(xf @ Vector((rad * cos(2 * pi * i / segs), rad * sin(2 * pi * i / segs), lz))) for i in range(segs)])
    created.append(make_ring_shell(f"{prefix} | casquillo", b_rings, mats["laton_40mm"], collection, smooth=True))

    # 2. Olive-drab ogive dome warhead (upper half: lz in [-0.002 .. +0.048])
    warhead_profile = (
        (-0.002, 0.0188),
        (0.010, 0.0196),
        (0.022, 0.0192),
        (0.032, 0.0172),
        (0.040, 0.0132),
        (0.045, 0.0076),
        (0.048, 0.0024),
    )
    w_rings = []
    for lz, rad in warhead_profile:
        w_rings.append([tuple(xf @ Vector((rad * cos(2 * pi * i / segs), rad * sin(2 * pi * i / segs), lz))) for i in range(segs)])
    created.append(make_ring_shell(f"{prefix} | ojiva", w_rings, mats["granada_oliva"], collection, smooth=True))

    # 3. Dark olive elastic retention loop wrapping grenade midsection onto the bandolier strap
    loop_profile = (
        (-0.015, 0.0204),
        (-0.013, 0.0222),
        (0.013, 0.0222),
        (0.015, 0.0204),
    )
    l_rings = []
    for lz, rad in loop_profile:
        l_rings.append([tuple(xf @ Vector((rad * cos(2 * pi * i / segs), rad * sin(2 * pi * i / segs), lz))) for i in range(segs)])
    created.append(make_ring_shell(f"{prefix} | cinta", l_rings, mats["cincha_oliva"], collection, smooth=True))
    return created


def build_m67_grenade(
    prefix: str,
    center: Vector,
    out_dir: Vector,
    mats: dict,
    collection: bpy.types.Collection,
    with_webbing_cradle: bool = False,
) -> list:
    """Build one sculpted spherical M67 fragmentation grenade with fuze head, curved safety spoon & pull ring."""
    out_n = Vector((out_dir.x, out_dir.y, 0.0)).normalized()
    up_n = Vector((0.0, 0.0, 1.0))
    side_n = up_n.cross(out_n).normalized()
    xf = Matrix.Translation(center) @ Matrix((side_n, out_n, up_n)).transposed().to_4x4()

    created = []
    # 1. Spherical/slightly-ovoid olive steel body (r ~ 0.0315 m)
    segs = 20
    sph_rings = []
    n_lat = 11
    for j in range(n_lat):
        th = -0.46 * pi + (j / (n_lat - 1)) * 0.92 * pi
        rad = 0.0315 * cos(th)
        lz = 0.0335 * sin(th)
        sph_rings.append([tuple(xf @ Vector((rad * cos(2 * pi * i / segs), rad * sin(2 * pi * i / segs), lz))) for i in range(segs)])
    created.append(make_ring_shell(f"{prefix} | cuerpo", sph_rings, mats["granada_oliva"], collection, smooth=True))

    # 2. Threaded fuze neck + rectangular fuze striker head
    neck_p = xf @ Vector((0.0, 0.0, 0.036))
    created.append(make_capped_cylinder(f"{prefix} | cuello", tuple(neck_p), 0.0105, 0.012, mats["acero_oscuro"], collection, verts=14, smooth=True))
    head_p = xf @ Vector((0.0, 0.002, 0.045))
    yaw_deg = math.degrees(atan2(-out_n.x, out_n.y))
    created.append(
        make_beveled_box(
            f"{prefix} | espoleta",
            tuple(head_p),
            (0.016, 0.022, 0.014),
            mats["acero_oscuro"],
            collection,
            rot_deg=(0.0, 0.0, yaw_deg),
            bevel_width=0.0022,
            smooth=False,
        )
    )

    # 3. Curved safety lever / spoon hugging one side of the sphere
    spoon_pts = [
        xf @ Vector((0.000, 0.006, 0.050)),
        xf @ Vector((0.014, 0.006, 0.049)),
        xf @ Vector((0.029, 0.005, 0.034)),
        xf @ Vector((0.037, 0.004, 0.012)),
        xf @ Vector((0.036, 0.003, -0.014)),
    ]
    created.append(make_lofted_tube(f"{prefix} | palanca", spoon_pts, [(0.0060, 0.0025)] * len(spoon_pts), mats["granada_oliva"], collection, segments=8, up_hint=out_n))

    # 4. Metallic pull ring hanging proudly beside fuze head
    ring_c = xf @ Vector((-0.014, 0.012, 0.039))
    created.append(make_torus_ring(f"{prefix} | anilla", ring_c, out_n, major_r=0.0105, minor_r=0.0020, mat=mats["acero_anilla"], collection=collection))

    # 5. Optional criss-cross olive webbing cradle straps (matches Grenadier_Back3Q_Gear.jpg close-up!)
    if with_webbing_cradle:
        # Horizontal retention belt around equator of grenade
        h_pts = []
        for i in range(15):
            a = -0.65 * pi + (i / 14.0) * 1.30 * pi
            h_pts.append(xf @ Vector((0.0340 * sin(a), 0.0340 * cos(a), -0.002)))
        created.append(make_lofted_tube(f"{prefix} | cincha H", h_pts, [(0.0032, 0.0085)] * len(h_pts), mats["cincha_oliva"], collection, segments=8, up_hint=up_n))
        # Vertical retention strap cradling bottom -> front -> top
        v_pts = []
        for i in range(13):
            a = -0.58 * pi + (i / 12.0) * 1.16 * pi
            v_pts.append(xf @ Vector((0.0, 0.0348 * cos(a), 0.0360 * sin(a))))
        created.append(make_lofted_tube(f"{prefix} | cincha V", v_pts, [(0.0082, 0.0030)] * len(v_pts), mats["cincha_oliva"], collection, segments=8, up_hint=side_n))

    return created


def build_mk2_pineapple_grenade(
    prefix: str,
    center: Vector,
    out_dir: Vector,
    mats: dict,
    collection: bpy.types.Collection,
) -> list:
    """Build sculpted Mk2 'pineapple' fragmentation grenade with 3D waffle segmentation grid."""
    out_n = Vector((out_dir.x, out_dir.y, 0.0)).normalized()
    up_n = Vector((0.0, 0.0, 1.0))
    side_n = up_n.cross(out_n).normalized()
    xf = Matrix.Translation(center) @ Matrix((side_n, out_n, up_n)).transposed().to_4x4()

    created = []
    # Ovoid body with real 3D pineapple waffle ridges (5 horizontal tiers x 8 vertical columns!)
    segs = 32
    n_lat = 19
    rings = []
    for j in range(n_lat):
        tv = j / (n_lat - 1)
        th = -0.47 * pi + tv * 0.94 * pi
        base_r = 0.0285 * (cos(th) ** 0.82)
        lz = 0.0440 * sin(th)
        # Deep horizontal grooves between the 5 pineapple tiers
        h_rib = abs(sin(tv * 5.0 * pi)) ** 0.45
        ring = []
        for i in range(segs):
            ang = 2.0 * pi * i / segs
            v_rib = abs(sin(ang * 4.0)) ** 0.45  # 8 crisp vertical waffle columns
            waffle = 0.0032 * h_rib * v_rib * smoothstep(0.08, 0.22, tv) * (1.0 - smoothstep(0.78, 0.92, tv))
            r = base_r + waffle
            ring.append(tuple(xf @ Vector((r * cos(ang), r * sin(ang), lz))))
        rings.append(ring)
    created.append(make_ring_shell(f"{prefix} | cuerpo piña", rings, mats["granada_oliva"], collection, smooth=False))

    # Fuze neck, striker head, curved safety spoon & pull ring
    neck_p = xf @ Vector((0.0, 0.0, 0.046))
    created.append(make_capped_cylinder(f"{prefix} | cuello", tuple(neck_p), 0.0095, 0.012, mats["acero_oscuro"], collection, verts=14))
    head_p = xf @ Vector((0.0, 0.002, 0.055))
    yaw_deg = math.degrees(atan2(-out_n.x, out_n.y))
    created.append(
        make_beveled_box(
            f"{prefix} | espoleta",
            tuple(head_p),
            (0.015, 0.021, 0.014),
            mats["acero_oscuro"],
            collection,
            rot_deg=(0.0, 0.0, yaw_deg),
            bevel_width=0.002,
            smooth=False,
        )
    )
    spoon_pts = [
        xf @ Vector((0.000, 0.005, 0.059)),
        xf @ Vector((0.015, 0.005, 0.058)),
        xf @ Vector((0.028, 0.004, 0.040)),
        xf @ Vector((0.034, 0.003, 0.014)),
        xf @ Vector((0.033, 0.002, -0.016)),
    ]
    created.append(make_lofted_tube(f"{prefix} | palanca", spoon_pts, [(0.0055, 0.0024)] * len(spoon_pts), mats["granada_oliva"], collection, segments=8, up_hint=out_n))
    ring_c = xf @ Vector((-0.013, 0.012, 0.048))
    created.append(make_torus_ring(f"{prefix} | anilla", ring_c, out_n, major_r=0.010, minor_r=0.0019, mat=mats["acero_anilla"], collection=collection))
    return created


# ---------------------------------------------------------------------------
# 6. Full Tactical Gear: Coyote H-Harness, 40mm Bandolier, Chest Knife, PTT,
#    Belt + Mk2/M67 Grenades + Hip Pouches, Compact Assault Backpack & Lumbar Pack
# ---------------------------------------------------------------------------

def _torso_ray(torso_ob: bpy.types.Object, ang: float, z: float) -> Vector:
    inv = torso_ob.matrix_world.inverted()
    d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
    origin = Vector((0.0, 0.0, z)) + d * 0.60
    hit, loc, _, _ = torso_ob.ray_cast(inv @ origin, inv.to_3x3() @ (-d))
    if hit:
        return torso_ob.matrix_world @ loc
    return Vector(torso_surface_point(z, ang))


def _torso_ray_x(torso_ob: bpy.types.Object, x: float, z: float, front: bool = True) -> Vector:
    """Ray cast straight along +Y (front) or -Y (back) onto the olive shirt surface at exact (x, z)."""
    inv = torso_ob.matrix_world.inverted()
    y_start = -0.55 if front else 0.55
    d = Vector((0.0, 1.0 if front else -1.0, 0.0))
    hit, loc, _, _ = torso_ob.ray_cast(inv @ Vector((x, y_start, z)), inv.to_3x3() @ d)
    if hit:
        return torso_ob.matrix_world @ loc
    ang = atan2(x, 0.14 if front else -0.14)
    return _torso_ray(torso_ob, ang, z)


def build_tactical_gear(
    collection: bpy.types.Collection,
    torso_ob: bpy.types.Object,
    mats: dict,
) -> tuple:
    """Build coyote H-harness, 6x 40mm bandolier, vertical chest knife, PTT, belt + Mk2/M67 grenades,
    hip pouches, compact olive assault backpack with 2x M67 + left side pouch, and lumbar pouch.
    Returns (created_objects, gear_anchor_z_map).
    """
    created = []
    anchor_z = {}  # obj.name -> rigid centroid Z for smooth waist skinning without stretching
    belt_z = 1.045

    def add_obj(ob: bpy.types.Object, az: float = None):
        created.append(ob)
        if az is not None:
            anchor_z[ob.name] = az

    def add_list(obs: list, az: float = None):
        for o in obs:
            add_obj(o, az)

    # ------------------------------------------------------------------
    # A. Coyote/Tan H-Harness (Shoulder Straps + Ladder Buckles + Side Cummerbund + Chest Bridge)
    # ------------------------------------------------------------------
    inv_tor = torso_ob.matrix_world.inverted()

    def shoulder_top_ray(x: float, y: float) -> float:
        hit, loc, _, _ = torso_ob.ray_cast(inv_tor @ Vector((x, y, 1.85)), inv_tor.to_3x3() @ Vector((0.0, 0.0, -1.0)))
        return (torso_ob.matrix_world @ loc).z if hit else 1.535

    for side, sgn in (("L", 1.0), ("R", -1.0)):
        # Wide coyote strap climbing front chest -> smoothly ray-hugging over shoulder -> descending rear upper back
        strap_pts = []
        for z_f in (1.155, 1.210, 1.275, 1.345, 1.415, 1.468, 1.500):
            xf = sgn * (0.118 + 0.010 * smoothstep(1.32, 1.48, z_f))
            p = _torso_ray_x(torso_ob, xf, z_f, front=True)
            strap_pts.append(Vector((xf, p.y - 0.0075, z_f)))
        sh_x = sgn * 0.126
        for sy in (-0.074, -0.036, 0.006, 0.048, 0.084):
            sz = shoulder_top_ray(sh_x, sy)
            strap_pts.append(Vector((sh_x, sy, sz + 0.0080)))
        for z_b in (1.495, 1.460, 1.410, 1.340, 1.265, 1.185):
            xb = sgn * (0.118 - 0.012 * smoothstep(1.48, 1.22, z_b))
            p = _torso_ray_x(torso_ob, xb, z_b, front=False)
            strap_pts.append(Vector((xb, p.y + 0.0085, z_b)))

        add_obj(
            make_lofted_tube(
                f"Arnés | tirante.{side}",
                strap_pts,
                [(0.0052, 0.022)] * len(strap_pts),
                mats["arnes_coyote"],
                collection,
                segments=10,
                up_hint=Vector((1.0, 0.0, 0.0)),
            )
        )

        # Front ladder-lock adjustment buckle on shoulder strap (matches Front3Q_Detail!)
        zb = 1.365 if side == "R" else 1.402
        xb = sgn * 0.122
        pb = _torso_ray_x(torso_ob, xb, zb, front=True)
        add_obj(
            make_beveled_box(
                f"Arnés | hebilla tirante.{side}",
                (xb, pb.y - 0.0095, zb),
                (0.050, 0.012, 0.032),
                mats["cincha_coyote"],
                collection,
                rot_deg=(6.0, 0.0, sgn * 10.0),
                bevel_width=0.0025,
                smooth=False,
            ),
            az=zb,
        )

        # Coyote side chest wrap / cummerbund panel hugging lower ribs (ang from 0.50 around side to 2.25)
        cumb_rings = []
        c_zs = [1.142, 1.182, 1.225, 1.268, 1.302]
        n_c = 11
        for zc in c_zs:
            outer_c, inner_c = [], []
            for i in range(n_c):
                tf = i / (n_c - 1)
                ang = sgn * (0.48 + tf * 1.82)
                surf = _torso_ray(torso_ob, ang, zc)
                out = Vector((sin(ang), -cos(ang), 0.0)).normalized()
                outer_c.append(tuple(surf + out * 0.0075))
                inner_c.append(tuple(surf - out * 0.0040))
            cumb_rings.append(outer_c + list(reversed(inner_c)))
        add_obj(make_ring_shell(f"Arnés | faja lateral.{side}", cumb_rings, mats["arnes_coyote"], collection, smooth=True))

        # Lower vertical stabilizer strap connecting cummerbund cleanly down to tactical belt
        v_pts = []
        for zv in (1.045, 1.095, 1.150):
            ang_v = sgn * 0.56
            surf_v = _torso_ray(torso_ob, ang_v, zv)
            out_v = Vector((sin(ang_v), -cos(ang_v), 0.0)).normalized()
            v_pts.append(surf_v + out_v * 0.0065)
        add_obj(
            make_lofted_tube(
                f"Arnés | bajada cinturón.{side}",
                v_pts,
                [(0.015, 0.0045)] * len(v_pts),
                mats["cincha_coyote"],
                collection,
                segments=8,
                up_hint=Vector((0.0, -1.0, 0.0)),
            )
        )

    # Horizontal coyote chest bridge strap + central quick-release buckle across lower sternum (z = 1.238)
    bridge_pts = []
    for i in range(11):
        ang = -0.62 + 1.24 * (i / 10.0)
        surf = _torso_ray(torso_ob, ang, 1.238)
        out = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        bridge_pts.append(surf + out * 0.0085)
    add_obj(
        make_lofted_tube(
            "Arnés | cinta pectoral",
            bridge_pts,
            [(0.0048, 0.0165)] * len(bridge_pts),
            mats["cincha_coyote"],
            collection,
            segments=8,
            up_hint=Vector((0.0, 0.0, 1.0)),
        )
    )
    mid_chest = _torso_ray(torso_ob, 0.0, 1.238)
    add_obj(
        make_beveled_box(
            "Arnés | hebilla central",
            (0.0, mid_chest.y - 0.013, 1.238),
            (0.044, 0.014, 0.038),
            mats["cincha_coyote"],
            collection,
            bevel_width=0.0028,
            smooth=False,
        ),
        az=1.238,
    )

    # ------------------------------------------------------------------
    # B. Diagonal 40mm Grenade Bandolier (Left Shoulder -> Right Hip) + 6x 40mm Grenades
    # ------------------------------------------------------------------
    # Traces smoothly across front chest from (+0.135, 1.448) down-right to (-0.172, 1.135)
    band_pts = []
    band_out = []
    n_band = 19
    p_start = Vector((0.140, 0.0, 1.452))
    p_end = Vector((-0.175, 0.0, 1.132))
    for i in range(n_band):
        t = i / (n_band - 1)
        xb = p_start.x + t * (p_end.x - p_start.x)
        zb = p_start.z + t * (p_end.z - p_start.z)
        ang = atan2(xb, 0.145)
        surf = _torso_ray(torso_ob, ang, zb)
        out = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        band_pts.append(surf + out * 0.0115)
        band_out.append(out)

    # Broad flat coyote bandolier webbing strap
    add_obj(
        make_lofted_tube(
            "Bandolera 40mm | correa",
            band_pts,
            [(0.0055, 0.0285)] * n_band,
            mats["arnes_coyote"],
            collection,
            segments=8,
            up_hint=Vector((0.0, 0.0, 1.0)),
        )
    )

    # 6 detailed 40mm grenades evenly seated along the diagonal bandolier (warhead up-left, brass down-right!)
    for idx in range(6):
        t = 0.135 + idx * (0.765 / 5.0)
        f_idx = t * (n_band - 1)
        i0 = min(int(f_idx), n_band - 2)
        frac = f_idx - i0
        pos_b = band_pts[i0].lerp(band_pts[i0 + 1], frac)
        out_b = band_out[i0].lerp(band_out[i0 + 1], frac).normalized()
        # Local tangent along bandolier (from upper-left down to lower-right)
        tang = (band_pts[min(i0 + 1, n_band - 1)] - band_pts[max(i0 - 1, 0)]).normalized()
        # Grenade long axis is perpendicular to bandolier tangent and surface normal (points UP-RIGHT -> actually UP-LEFT?
        # Look closely at Front3Q_Detail.jpg: bandolier goes upper-left (+X, +Z) -> lower-right (-X, -Z).
        # Each 40mm grenade lies PERPENDICULAR to the bandolier strap:
        # olive dome warhead points UP-RIGHT-ish (Wait: viewer's upper-left = character's RIGHT-UP! Let's check!)
        # In Front3Q_Detail.jpg: character faces us!
        # Character's LEFT shoulder is on viewer's RIGHT. Bandolier goes from character's LEFT shoulder (viewer's top-right)
        # down to character's RIGHT hip (viewer's bottom-left).
        # Look at each grenade on the bandolier in Front3Q_Detail.jpg:
        # The rounded OLIVE warhead points toward viewer's TOP-LEFT (character's RIGHT + UP: -X, +Z)!
        # The gleaming BRASS casing points toward viewer's BOTTOM-RIGHT (character's LEFT + DOWN: +X, -Z)!
        g_axis = tang.cross(out_b).normalized()
        if g_axis.z < 0:
            g_axis = -g_axis  # guarantee olive dome warhead points UP-ward (-X, +Z) and brass rim points DOWN (+X, -Z)!
        g_center = pos_b + out_b * 0.0205
        add_list(build_40mm_grenade(f"Granada 40mm {idx + 1:02d}", g_center, g_axis, out_b, mats, collection), az=g_center.z)

    # ------------------------------------------------------------------
    # C. Round Dark PTT Button + Vertical Tactical Combat Knife on Left Chest (+X)
    # ------------------------------------------------------------------
    # Round PTT button on upper left shoulder strap clearly above knife handle & top 40mm grenade
    ptt_x, ptt_z = 0.132, 1.462
    ptt_surf = _torso_ray_x(torso_ob, ptt_x, ptt_z, front=True)
    ptt_pos = Vector((ptt_x, ptt_surf.y - 0.015, ptt_z))
    add_obj(make_capped_cylinder("PTT | cuerpo.L", tuple(ptt_pos), 0.0185, 0.013, mats["polimero_negro"], collection, rot_deg=(82.0, 0.0, 12.0), verts=18), az=ptt_z)
    add_obj(make_capped_cylinder("PTT | botón.L", tuple(ptt_pos + Vector((0.0, -0.0055, 0.0))), 0.0135, 0.006, mats["acero_oscuro"], collection, rot_deg=(82.0, 0.0, 12.0), verts=18), az=ptt_z)

    # Slim dark wire routing from left throat mic pod down into shirt collar toward PTT
    wire_pts = [
        (0.036, -0.056, 1.568),
        (0.068, -0.068, 1.540),
        (0.104, -0.092, 1.504),
        (0.128, ptt_surf.y - 0.010, 1.472),
    ]
    add_obj(make_lofted_tube("Laringófono | cable.L", wire_pts, [(0.0024, 0.0024)] * len(wire_pts), mats["polimero_negro"], collection, segments=6))

    # Vertical Tactical Combat Knife in dark sheath on Left Chest (+X = +0.132, handle UP, tip DOWN, crisp separation from 40mm!)
    kx = 0.132
    k_mid_z = 1.275
    ksurf_bot = _torso_ray_x(torso_ob, kx, 1.155, front=True)
    ksurf_mid = _torso_ray_x(torso_ob, kx, 1.295, front=True)
    ksurf_top = _torso_ray_x(torso_ob, kx, 1.405, front=True)
    ky_off = -0.022
    sheath_pts = [
        (kx, ksurf_bot.y + ky_off + 0.004, 1.138),
        (kx, ksurf_bot.y + ky_off, 1.160),
        (kx, ksurf_mid.y + ky_off, 1.235),
        (kx, ksurf_mid.y + ky_off, 1.302),
    ]
    sheath_rads = [(0.008, 0.007), (0.018, 0.010), (0.021, 0.011), (0.022, 0.0115)]
    add_obj(make_lofted_tube("Cuchillo | funda.L", sheath_pts, sheath_rads, mats["funda_cuchillo"], collection, segments=14, up_hint=Vector((0.0, -1.0, 0.0))), az=k_mid_z)
    # Retention strap wrapping sheath mouth onto harness
    add_obj(
        make_beveled_box(
            "Cuchillo | trabilla.L",
            (kx, ksurf_mid.y + ky_off + 0.002, 1.294),
            (0.048, 0.026, 0.020),
            mats["cincha_oliva"],
            collection,
            bevel_width=0.0025,
        ),
        az=k_mid_z,
    )
    # Crossguard
    add_obj(
        make_beveled_box(
            "Cuchillo | guarda.L",
            (kx, ksurf_mid.y + ky_off, 1.309),
            (0.048, 0.022, 0.009),
            mats["acero_oscuro"],
            collection,
            bevel_width=0.0022,
            smooth=False,
        ),
        az=k_mid_z,
    )
    # Grooved stacked tactical combat grip pointing UP (1.314 .. 1.404)
    grip_pts, grip_rads = [], []
    for k in range(15):
        tk = k / 14.0
        zg = 1.314 + tk * 0.090
        yg = ksurf_mid.y * (1.0 - tk) + ksurf_top.y * tk + ky_off
        barrel = 1.0 + 0.12 * sin(pi * tk)
        groove = 0.86 if (k % 2 == 1 and 1 <= k <= 13) else 1.05
        rg = 0.0135 * barrel * groove
        grip_pts.append((kx, yg, zg))
        grip_rads.append((rg * 1.08, rg * 0.88))
    add_obj(make_lofted_tube("Cuchillo | empuñadura.L", grip_pts, grip_rads, mats["cuchillo_mango"], collection, segments=14, up_hint=Vector((0.0, -1.0, 0.0))), az=1.34)
    add_obj(make_capped_cylinder("Cuchillo | pomo.L", (kx, ksurf_top.y + ky_off, 1.410), 0.0155, 0.010, mats["acero_oscuro"], collection, verts=14, smooth=False), az=1.34)

    # ------------------------------------------------------------------
    # D. Tactical Belt + Front-Right Mk2 Pineapple + 2x Front-Left M67 + Side Hip Pouches
    # ------------------------------------------------------------------
    bm_belt = bmesh.new()
    segs_b = 48
    belt_loops = []
    for z_off, rad_off in (
        (-0.026, -0.005), (-0.026, 0.0075), (-0.021, 0.0105),
        (0.021, 0.0105), (0.026, 0.0075), (0.026, -0.005),
    ):
        lp = []
        for i in range(segs_b):
            a = 2.0 * pi * i / segs_b
            surf = _torso_ray(torso_ob, a, belt_z + z_off)
            out = Vector((sin(a), -cos(a), 0.0)).normalized()
            lp.append(bm_belt.verts.new(surf + out * rad_off))
        belt_loops.append(lp)
    for j in range(len(belt_loops)):
        l0 = belt_loops[j]
        l1 = belt_loops[(j + 1) % len(belt_loops)]
        for i in range(segs_b):
            ni = (i + 1) % segs_b
            bm_belt.faces.new((l0[i], l0[ni], l1[ni], l1[i]))
    add_obj(create_closed_mesh("Cinturón | faja táctica", bm_belt, mats["cincha_oliva"], collection, smooth=True))

    # Central dark metallic 2-prong tactical belt buckle + twin keepers
    front_b = _torso_ray(torso_ob, 0.0, belt_z)
    add_obj(make_beveled_box("Cinturón | hebilla marco", (0.0, front_b.y - 0.012, belt_z), (0.062, 0.016, 0.056), mats["acero_oscuro"], collection, bevel_width=0.003, smooth=False), az=belt_z)
    add_obj(make_beveled_box("Cinturón | hebilla barra", (0.0, front_b.y - 0.019, belt_z), (0.016, 0.009, 0.044), mats["polimero_negro"], collection, bevel_width=0.002, smooth=False), az=belt_z)
    for k in (-1, 1):
        add_obj(make_beveled_box(f"Cinturón | trabilla.{k}", (k * 0.046, front_b.y - 0.010, belt_z), (0.014, 0.018, 0.060), mats["cincha_coyote"], collection, bevel_width=0.0022), az=belt_z)

    # Front-Right (-X front, ang = -0.50 rad): Mk2 Pineapple Fragmentation Grenade (matches Front3Q_Detail!)
    ang_mk2 = -0.52
    surf_mk2 = _torso_ray(torso_ob, ang_mk2, belt_z - 0.015)
    out_mk2 = Vector((sin(ang_mk2), -cos(ang_mk2), 0.0)).normalized()
    add_list(build_mk2_pineapple_grenade("Granada Mk2", surf_mk2 + out_mk2 * 0.030, out_mk2, mats, collection), az=belt_z)

    # Front-Left (+X front, ang = +0.44 & +0.76 rad): Two Spherical M67 Grenades side by side!
    for idx_g, ang_g in ((1, 0.42), (2, 0.74)):
        surf_g = _torso_ray(torso_ob, ang_g, belt_z - 0.018)
        out_g = Vector((sin(ang_g), -cos(ang_g), 0.0)).normalized()
        add_list(build_m67_grenade(f"Granada M67 F{idx_g}", surf_g + out_g * 0.032, out_g, mats, collection, with_webbing_cradle=False), az=belt_z)

    # Outer Right Hip (-X side, ang = -1.42 rad): Coyote Utility Pouch + Angled Drop Holster/Sheath Tail
    ang_hr = -1.36
    surf_hr = _torso_ray(torso_ob, ang_hr, belt_z - 0.015)
    out_hr = Vector((sin(ang_hr), -cos(ang_hr), 0.0)).normalized()
    yaw_hr = math.degrees(ang_hr)
    add_obj(
        make_beveled_box(
            "Estuche cadera | bolsa.R",
            tuple(surf_hr + out_hr * 0.022),
            (0.068, 0.044, 0.112),
            mats["arnes_coyote"],
            collection,
            rot_deg=(0.0, 0.0, yaw_hr),
            bevel_width=0.007,
        ),
        az=belt_z,
    )
    add_obj(
        make_beveled_box(
            "Estuche cadera | tapa.R",
            tuple(surf_hr + out_hr * 0.026 + Vector((0.0, 0.0, 0.036))),
            (0.072, 0.046, 0.044),
            mats["cincha_coyote"],
            collection,
            rot_deg=(0.0, 0.0, yaw_hr),
            bevel_width=0.005,
        ),
        az=belt_z,
    )
    # Angled coyote tactical drop holster/sheath tail extending slightly down right hip (Turnaround front/back!)
    drop_pts = [
        surf_hr + out_hr * 0.026 + Vector((0.0, 0.008, -0.020)),
        surf_hr + out_hr * 0.034 + Vector((0.0, 0.006, -0.090)),
        surf_hr + out_hr * 0.032 + Vector((0.0, 0.004, -0.165)),
    ]
    add_obj(
        make_lofted_tube(
            "Estuche cadera | funda.R",
            drop_pts,
            [(0.014, 0.024), (0.012, 0.021), (0.008, 0.013)],
            mats["arnes_coyote"],
            collection,
            segments=10,
            up_hint=Vector((0.0, 1.0, 0.0)),
        ),
        az=belt_z - 0.04,
    )

    # Outer Left Hip (+X side, ang = +1.36 rad): Compact Olive/Coyote Utility Pouch
    ang_hl = 1.36
    surf_hl = _torso_ray(torso_ob, ang_hl, belt_z - 0.012)
    out_hl = Vector((sin(ang_hl), -cos(ang_hl), 0.0)).normalized()
    yaw_hl = math.degrees(ang_hl)
    add_obj(
        make_beveled_box(
            "Estuche cadera | bolsa.L",
            tuple(surf_hl + out_hl * 0.020),
            (0.066, 0.042, 0.098),
            mats["arnes_coyote"],
            collection,
            rot_deg=(0.0, 0.0, yaw_hl),
            bevel_width=0.007,
        ),
        az=belt_z,
    )
    add_obj(
        make_beveled_box(
            "Estuche cadera | tapa.L",
            tuple(surf_hl + out_hl * 0.024 + Vector((0.0, 0.0, 0.030))),
            (0.070, 0.044, 0.040),
            mats["cincha_coyote"],
            collection,
            rot_deg=(0.0, 0.0, yaw_hl),
            bevel_width=0.005,
        ),
        az=belt_z,
    )

    # ------------------------------------------------------------------
    # E. Compact Olive Tactical Assault Backpack (z=1.16..1.47, tight to back for OTS aiming clearance!)
    #    + Velcro patch, center buckle strap, lower pocket with 2x M67 + webbing cradles, left side pouch,
    #    and compact lumbar buttpack below on the rear belt.
    # ------------------------------------------------------------------
    back_mid = _torso_ray(torso_ob, pi, 1.32)
    pack_y0 = back_mid.y - 0.010  # embeds smoothly against upper back (zero floating gap!)
    pack_z_lo, pack_z_hi = 1.168, 1.466
    pack_z_mid = 0.5 * (pack_z_lo + pack_z_hi)
    pack_depth = 0.098  # compact profile so it NEVER obstructs aiming reticle or right shoulder!

    # Organic sculpted rounded-rectangular Cordura main pack shell
    pk_zs = [pack_z_lo + i * (pack_z_hi - pack_z_lo) / 10.0 for i in range(11)]
    pk_rings = []
    for idx_z, zp in enumerate(pk_zs):
        tn = (zp - pack_z_mid) / (0.5 * (pack_z_hi - pack_z_lo))  # -1 .. +1
        top_taper = 1.0 - 0.14 * max(0.0, tn) ** 2
        bulge = math.sqrt(max(0.18, 1.0 - 0.72 * (tn ** 4)))
        hw = 0.114 * top_taper * (0.90 + 0.10 * bulge)
        dp = pack_depth * (0.76 + 0.24 * bulge)
        ring = []
        for i in range(28):
            a = 2.0 * pi * i / 28
            u, v = sin(a), cos(a)
            lx = hw * (abs(u) ** 0.54) * (1.0 if u >= 0 else -1.0)
            crease = 0.0024 * sin(6.0 * a + 20.0 * zp) * bulge if v > 0.2 else 0.0
            ly = pack_y0 + dp * (0.5 + 0.5 * (abs(v) ** 0.54) * (1.0 if v >= 0 else -1.0)) + crease
            ring.append((lx, ly, zp))
        pk_rings.append(ring)
    add_obj(make_ring_shell("Mochila | cuerpo principal", pk_rings, mats["mochila_oliva"], collection, smooth=True), az=pack_z_mid)

    # Top arched webbing carry handle loop
    hdl_pts = [
        (-0.042, pack_y0 + 0.036, pack_z_hi - 0.008),
        (-0.034, pack_y0 + 0.042, pack_z_hi + 0.022),
        (0.000, pack_y0 + 0.044, pack_z_hi + 0.030),
        (0.034, pack_y0 + 0.042, pack_z_hi + 0.022),
        (0.042, pack_y0 + 0.036, pack_z_hi - 0.008),
    ]
    add_obj(make_lofted_tube("Mochila | asa superior", hdl_pts, [(0.009, 0.004)] * len(hdl_pts), mats["cincha_oliva"], collection, segments=8, up_hint=Vector((0.0, 1.0, 0.0))), az=pack_z_hi - 0.04)

    # Upper rectangular Velcro patch on upper back face (matches Grenadier_Back3Q_Gear.jpg!)
    add_obj(
        make_beveled_box(
            "Mochila | velcro superior",
            (0.0, pack_y0 + pack_depth + 0.002, 1.404),
            (0.104, 0.010, 0.052),
            mats["velcro_oliva"],
            collection,
            rot_deg=(-4.0, 0.0, 0.0),
            bevel_width=0.002,
        ),
        az=pack_z_mid,
    )

    # Lower exterior zippered pocket holding the 2 rear M67 grenades
    lp_y = pack_y0 + pack_depth + 0.018
    lp_z = 1.242
    add_obj(
        make_beveled_box(
            "Mochila | bolsillo inferior",
            (0.0, lp_y, lp_z),
            (0.188, 0.054, 0.132),
            mats["mochila_oliva"],
            collection,
            bevel_width=0.011,
        ),
        az=pack_z_mid,
    )

    # Center vertical compression webbing strap + black quick-release buckle running down pack center
    cs_pts = [
        (0.0, pack_y0 + pack_depth - 0.006, 1.366),
        (0.0, pack_y0 + pack_depth + 0.008, 1.335),
        (0.0, lp_y + 0.030, 1.298),
        (0.0, lp_y + 0.030, 1.186),
        (0.0, pack_y0 + pack_depth * 0.65, 1.164),
    ]
    add_obj(make_lofted_tube("Mochila | correa central", cs_pts, [(0.014, 0.0042)] * len(cs_pts), mats["cincha_oliva"], collection, segments=8, up_hint=Vector((1.0, 0.0, 0.0))), az=pack_z_mid)
    add_obj(
        make_beveled_box(
            "Mochila | hebilla central",
            (0.0, lp_y + 0.032, 1.312),
            (0.032, 0.014, 0.036),
            mats["polimero_negro"],
            collection,
            bevel_width=0.003,
            smooth=False,
        ),
        az=pack_z_mid,
    )

    # Side horizontal MOLLE strips on pack flanks
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        for m_i, zm in ((1, 1.395), (2, 1.345), (3, 1.295)):
            add_obj(
                make_beveled_box(
                    f"Mochila | MOLLE {m_i}.{side}",
                    (sgn * 0.112, pack_y0 + pack_depth * 0.56, zm),
                    (0.012, 0.068, 0.018),
                    mats["cincha_oliva"],
                    collection,
                    bevel_width=0.002,
                ),
                az=pack_z_mid,
            )

    # Two Spherical M67 Grenades cradled in criss-cross olive webbing on the lower backpack pocket (Back3Q inset!)
    for idx_b, gx in ((1, 0.056), (2, -0.056)):
        g_pos = Vector((gx, lp_y + 0.044, lp_z - 0.006))
        add_list(
            build_m67_grenade(
                f"Granada M67 B{idx_b}",
                g_pos,
                Vector((0.0, 1.0, 0.0)),
                mats,
                collection,
                with_webbing_cradle=True,
            ),
            az=pack_z_mid,
        )

    # Compact cylindrical/rounded olive side pouch on LEFT (+X) side of backpack (keeps RIGHT shoulder clear for OTS!)
    add_obj(
        make_capped_cylinder(
            "Mochila | estuche lateral.L",
            (0.128, pack_y0 + pack_depth * 0.65, 1.245),
            radius=0.028,
            depth=0.118,
            mat=mats["mochila_oliva"],
            collection=collection,
            verts=16,
            bevel_width=0.006,
        ),
        az=pack_z_mid,
    )
    add_obj(
        make_beveled_box(
            "Mochila | correa lateral.L",
            (0.130, pack_y0 + pack_depth * 0.65, 1.245),
            (0.058, 0.060, 0.022),
            mats["cincha_oliva"],
            collection,
            bevel_width=0.0025,
        ),
        az=pack_z_mid,
    )

    # Compact Olive Lumbar / Butt Pouch mounted on rear tactical belt right below backpack
    lum_back = _torso_ray(torso_ob, pi, belt_z)
    lum_y0 = lum_back.y - 0.006
    lum_z0 = belt_z - 0.005
    add_obj(
        make_beveled_box(
            "Mochila lumbar | cuerpo",
            (0.0, lum_y0 + 0.042, lum_z0),
            (0.178, 0.082, 0.106),
            mats["mochila_oliva"],
            collection,
            bevel_width=0.014,
        ),
        az=belt_z,
    )
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        add_obj(
            make_beveled_box(
                f"Mochila lumbar | correa.{side}",
                (sgn * 0.052, lum_y0 + 0.048, lum_z0),
                (0.022, 0.078, 0.112),
                mats["cincha_oliva"],
                collection,
                bevel_width=0.003,
            ),
            az=belt_z,
        )
        add_obj(
            make_beveled_box(
                f"Mochila lumbar | hebilla.{side}",
                (sgn * 0.052, lum_y0 + 0.086, lum_z0 + 0.004),
                (0.028, 0.012, 0.032),
                mats["polimero_negro"],
                collection,
                bevel_width=0.0025,
                smooth=False,
            ),
            az=belt_z,
        )

    return created, anchor_z


# ---------------------------------------------------------------------------
# 7. Combine & Continuous 360-Degree Waist/Gear Skinning (Hips -> Spine -> Chest)
# ---------------------------------------------------------------------------

def waist_torso_weights(z: float) -> dict:
    """Continuous 360-degree 3-bone waist gradient (Hips -> Spine -> Chest) with zero abrupt cuts.

    Shared identically across field shirt, H-harness, 40mm bandolier, chest knife, belt, grenades,
    lumbar pouch and assault backpack so crouching, running and rolling never pinch or float gear.
    """
    w_hips = 1.0 - smoothstep(0.93, 1.18, z)
    w_chest = smoothstep(1.10, 1.36, z)
    w_spine = max(0.0, 1.0 - w_hips - w_chest)
    return {"Hips": w_hips, "Spine": w_spine, "Chest": w_chest}


def combine_parts(parts: list, collection: bpy.types.Collection, mesh_name: str) -> tuple:
    """Merge editable sculpted parts into one triangulated game mesh preserving portrait UV layers."""
    result = bmesh.new()
    slots = []
    part_tag = result.verts.layers.int.new("Part")
    uv_names = ("GR_Frente", "GR_Espalda", "GR_Perfil", "GR_Mezcla", "GR_RestMask")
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

    # Exact floor alignment at Z = 0.0000 m
    min_z = min(v.co.z for v in result.verts)
    if abs(min_z) > 1e-6:
        for v in result.verts:
            v.co.z -= min_z

    me = bpy.data.meshes.new(mesh_name)
    result.to_mesh(me)
    result.free()
    for m in slots:
        me.materials.append(m)
    ob = bpy.data.objects.new(mesh_name, me)
    collection.objects.link(ob)
    return ob, categories


def skin_grenadier(body: bpy.types.Object, rig: bpy.types.Object, categories: list, parts: list, anchor_z: dict):
    """Assign normalized <=4-influence Humanoid vertex weights with continuous 360-deg waist & gear blend."""
    deform_bones = [b.name for b in rig.data.bones if b.use_deform]
    for bname in deform_bones:
        body.vertex_groups.new(name=bname)

    joints = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}
    belt_z = 1.045

    for vert, cat in zip(body.data.vertices, categories):
        part = parts[cat].name
        co = vert.co
        side = "Left" if part.endswith(".L") else "Right" if part.endswith(".R") else ("Left" if co.x >= 0.0 else "Right")
        weights = {}

        if part.startswith(("Oreja", "Cabello")):
            weights = {"Head": 1.0}
        elif part.startswith("Rostro"):
            w_h = smoothstep(1.572, 1.635, co.z)
            w_n = smoothstep(1.490, 1.560, co.z)
            weights = {"Head": w_h, "Neck": (1.0 - w_h) * w_n, "Chest": (1.0 - w_h) * (1.0 - w_n)}
        elif part.startswith("Laringófono"):
            if "cable" in part:
                w_n = smoothstep(1.475, 1.555, co.z)
                weights = {"Neck": 0.72 * w_n, "Chest": 1.0 - 0.72 * w_n}
            else:
                weights = {"Neck": 0.84, "Head": 0.08, "Chest": 0.08}
        elif part.startswith(("Camisa | cuello", "Camisa | solapa", "Camisa | borde", "Camiseta |")):
            w_n = smoothstep(1.480, 1.560, co.z)
            weights = {"Neck": 0.60 * w_n, "Chest": 1.0 - 0.60 * w_n}
        elif part.startswith("Camisa | hombrera"):
            s_side = "Left" if co.x >= 0.0 else "Right"
            t_sh = smoothstep(0.115, 0.210, abs(co.x))
            weights = {"Chest": 1.0 - 0.55 * t_sh, s_side + "Shoulder": 0.55 * t_sh}
        elif part.startswith(("Camisa | torso", "Camisa | tapeta", "Camisa | bolsillo", "Camisa | solapa pecho")):
            w_base = waist_torso_weights(co.z)
            if co.z > 1.33 and abs(co.x) > 0.135:
                s_side = "Left" if co.x >= 0.0 else "Right"
                t_sh = smoothstep(0.135, 0.215, abs(co.x)) * smoothstep(1.33, 1.46, co.z)
                w_sh = 0.50 * t_sh
                w_ua = 0.20 * t_sh * smoothstep(0.175, 0.220, abs(co.x))
                rem = max(0.0, 1.0 - w_sh - w_ua)
                weights = {k: v * rem for k, v in w_base.items()}
                weights[s_side + "Shoulder"] = w_sh
                if w_ua > 0.01:
                    weights[s_side + "UpperArm"] = w_ua
            elif co.z > 1.485:
                t_n = smoothstep(1.485, 1.555, co.z) * (1.0 - smoothstep(0.075, 0.155, abs(co.x)))
                weights = {"Neck": 0.52 * t_n, "Chest": 1.0 - 0.52 * t_n}
            elif co.z < 1.005:
                # Blend lower shirt skirt with hip/upper-leg stride so hem drapes WITH thighs
                # instead of freezing as a boxy shelf while legs pull away underneath!
                t_sk = 1.0 - smoothstep(0.902, 1.005, co.z)
                leg_cap = 0.42 if co.y < 0.02 else 0.34
                w_leg = leg_cap * t_sk
                s_leg = "Left" if co.x >= 0.0 else "Right"
                opp = "Right" if s_leg == "Left" else "Left"
                cf = 0.5 * (1.0 - smoothstep(0.0, 0.055, abs(co.x)))
                rem = max(0.0, 1.0 - w_leg)
                weights = {k: v * rem for k, v in w_base.items()}
                weights[s_leg + "UpperLeg"] = w_leg * (1.0 - cf)
                if cf > 0.02:
                    weights[opp + "UpperLeg"] = w_leg * cf
            else:
                weights = w_base
        elif part.startswith(("Arnés |", "Bandolera 40mm", "Cinturón")):
            # Continuous 360-deg waist gradient matching the shirt underneath + mild clavicle blend on top shoulder straps
            w_base = waist_torso_weights(co.z)
            if part.startswith("Arnés | tirante") and co.z > 1.44:
                s_side = "Left" if co.x >= 0.0 else "Right"
                t_sh = smoothstep(1.44, 1.535, co.z) * 0.28
                weights = {k: v * (1.0 - t_sh) for k, v in w_base.items()}
                weights[s_side + "Shoulder"] = t_sh
            else:
                weights = w_base
        elif part.startswith(("Granada 40mm", "Cuchillo |", "PTT |", "Granada Mk2", "Granada M67", "Estuche cadera", "Mochila")):
            # Rigid gear items blend 75% anchor centroid Z + 25% local Z into the exact same continuous waist gradient
            # so they follow the torso curve smoothly without shearing, stretching or detaching!
            az = anchor_z.get(part, belt_z)
            z_eff = 0.25 * co.z + 0.75 * az
            weights = waist_torso_weights(z_eff)
            if part == "Estuche cadera | funda.R" and co.z < 0.96:
                t_hol = 1.0 - smoothstep(0.86, 0.96, co.z)
                w_rl = 0.28 * t_hol
                weights = {k: v * (1.0 - w_rl) for k, v in weights.items()}
                weights["RightUpperLeg"] = w_rl
        elif part.startswith(("Camisa | manga", "Camisa | doblez", "Brazo.", "Guante |")):
            if part.startswith("Guante | dedo "):
                finger = part.split("dedo ")[1].split(".")[0]
                p_jn = side + finger + "Proximal"
                weights = {p_jn: 0.65, side + "Hand": 0.35}
            elif part.startswith(("Guante | palma", "Guante | nudillos", "Guante | tenar")):
                wr = joints[side + "Hand"]
                el = joints[side + "LowerArm"]
                lower = (wr - el).normalized()
                t_wr = smoothstep(-0.025, 0.015, (co - wr).dot(lower))
                weights = {side + "Hand": t_wr, side + "LowerArm": 1.0 - t_wr}
            elif part.startswith(("Guante | puño", "Guante | correa")):
                wr = joints[side + "Hand"]
                el = joints[side + "LowerArm"]
                lower = (wr - el).normalized()
                t_wr = smoothstep(-0.032, 0.018, (co - wr).dot(lower))
                weights = {side + "Hand": 0.55 * t_wr, side + "LowerArm": 1.0 - 0.55 * t_wr}
            else:
                sh, el, wr = [joints[side + k] for k in ("UpperArm", "LowerArm", "Hand")]
                upper = (el - sh).normalized()
                lower = (wr - el).normalized()
                t_sh = 1.0 - smoothstep(-0.065, 0.065, (co - sh).dot(upper))
                t_chest = 1.0 - smoothstep(-0.088, 0.012, (co - sh).dot(upper))
                t_el = smoothstep(-0.056, 0.056, (co - el).dot(upper))
                t_wr = smoothstep(-0.030, 0.020, (co - wr).dot(lower))
                w_ch = 0.44 * t_chest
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
        elif part.startswith("Dedo | "):
            finger = part.split(" | ")[1].split(".")[0]
            jnames = [side + finger + j for j in ("Proximal", "Intermediate", "Distal")]
            weights = {jn: 1.0 / (0.003 + (co - joints[jn]).length) ** 4 for jn in jnames}
        elif part.startswith("Bota"):
            toe = 1.0 - smoothstep(-0.126, -0.066, co.y)
            shin = smoothstep(0.125, 0.238, co.z) * 0.88
            weights = {
                side + "Toes": toe,
                side + "LowerLeg": shin,
                side + "Foot": max(0.0, 1.0 - toe - shin),
            }
        elif part.startswith("Pantalón"):
            s_leg = "Left" if co.x >= 0.0 else "Right"
            # Front bends slightly higher at hip crease; rear buttocks stay more anchored to Hips
            # so pelvis, glutes and upper thighs stay solidly connected during Idle, Run and Crouch!
            rear_t = smoothstep(-0.02, 0.07, co.y)
            z_hip_lo = 0.770 - 0.035 * rear_t
            z_hip_hi = 0.995 - 0.010 * rear_t
            w_hip = smoothstep(z_hip_lo, z_hip_hi, co.z)
            crotch_anchor = (1.0 - smoothstep(0.0, 0.065, abs(co.x))) * smoothstep(0.76, 0.85, co.z)
            w_hip = max(w_hip, 0.58 * crotch_anchor)
            w_wt = waist_torso_weights(co.z)
            w_shin = 1.0 - smoothstep(0.510, 0.670, co.z)
            w_thigh = max(0.0, 1.0 - w_hip - w_shin)
            weights = {
                "Hips": w_hip * (w_wt["Hips"] if co.z > 0.94 else 1.0),
                "Spine": w_hip * (w_wt["Spine"] if co.z > 0.94 else 0.0),
                s_leg + "UpperLeg": w_thigh,
                s_leg + "LowerLeg": w_shin,
            }
            if 0.76 < co.z < 0.96 and abs(co.x) < 0.060:
                opp = "Right" if s_leg == "Left" else "Left"
                cf = 0.5 * (1.0 - smoothstep(0.0, 0.060, abs(co.x)))
                t_val = weights[s_leg + "UpperLeg"]
                weights[s_leg + "UpperLeg"] = t_val * (1.0 - cf)
                weights[opp + "UpperLeg"] = t_val * cf
        else:
            weights = waist_torso_weights(co.z)

        clean = [(k, v) for k, v in weights.items() if v >= 0.01 and k in body.vertex_groups]
        clean.sort(key=lambda item: item[1], reverse=True)
        clean = clean[:4]
        if not clean:
            clean = [("Spine", 1.0)]
        total = sum(v for _, v in clean)
        for bname, val in clean:
            body.vertex_groups[bname].add([vert.index], val / total, "REPLACE")

    body.parent = rig
    mod = body.modifiers.new("Deformación Humanoid", "ARMATURE")
    mod.object = rig
    mod.use_deform_preserve_volume = True


# ---------------------------------------------------------------------------
# 8. Studio Multi-Angle & Stress-Pose Review Renders (Cycles CPU)
# ---------------------------------------------------------------------------

def render_review_suite(body: bpy.types.Object, rig: bpy.types.Object, out_dir: Path, samples: int = 24):
    """Render front, profile, back, face/beard/throat-mic closeup, nape/profile closeup,
    backpack/gear closeup, boots front & profile/sole, arms-down pose, and deep crouch (front & back).
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    studio = bpy.data.scenes.new("Revisión Granadero")
    studio.collection.objects.link(body)
    studio.collection.objects.link(rig)

    studio.world = bpy.data.worlds.new("Estudio Granadero")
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

    shoot("frente.png", (0.0, 0.0, 0.94), (0.0, -3.0, 0.04), 2.05, 768, 960)
    shoot("perfil.png", (0.0, 0.0, 0.94), (-3.0, 0.0, 0.04), 2.05, 768, 960)
    shoot("espalda.png", (0.0, 0.0, 0.94), (0.0, 3.0, 0.04), 2.05, 768, 960)
    shoot("rostro-barba-laringofono.png", (0.0, -0.02, 1.56), (0.35, -1.6, 0.08), 0.72, 768, 768)
    shoot("nuca-perfil.png", (0.0, 0.02, 1.66), (-1.45, 0.85, 0.08), 0.54, 768, 768)
    shoot("equipo-mochila.png", (0.0, 0.06, 1.24), (-0.85, 1.85, 0.12), 0.88, 768, 768)
    shoot("botas-frente.png", (0.0, -0.04, 0.17), (0.42, -1.5, 0.16), 0.58, 768, 640)
    shoot("botas-perfil-suela.png", (0.179, -0.04, 0.13), (1.35, -0.35, -0.25), 0.42, 768, 640)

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
    shoot("brazos-abajo.png", (0.0, 0.0, 1.02), (0.65, -2.6, 0.10), 1.95, 768, 960)

    # 2. Deep tactical crouch (checking 360-deg waist, H-harness, bandolier, belt grenades & backpack!)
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
    shoot("agachado-frente.png", (0.0, -0.05, 0.80), (1.15, -2.35, 0.24), 1.82, 768, 860)
    shoot("agachado-espalda.png", (0.0, 0.05, 0.82), (-1.30, 2.15, 0.24), 1.78, 768, 860)

    # 3. Running stride from behind (directly validates pelvis/shirt-hem/upper-thigh continuity!)
    rig.location = saved_loc
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for bname, deg_x in (("Spine", 10.0), ("Chest", 8.0)):
        pb = rig.pose.bones[bname]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = Euler((math.radians(deg_x), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.update()
    point_bone("LeftUpperLeg", (0.04, 0.42, -0.90))
    point_bone("LeftLowerLeg", (0.02, 0.92, -0.35))
    point_bone("RightUpperLeg", (-0.04, -0.58, -0.81))
    point_bone("RightLowerLeg", (-0.02, 0.28, -0.95))
    point_bone("LeftUpperArm", (0.14, -0.45, -0.86))
    point_bone("LeftLowerArm", (-0.10, -0.92, -0.30))
    point_bone("RightUpperArm", (-0.14, 0.35, -0.92))
    point_bone("RightLowerArm", (0.05, -0.55, -0.82))
    bpy.context.view_layer.update()
    shoot("corriendo-espalda.png", (0.0, 0.05, 0.92), (0.0, 2.8, 0.32), 1.88, 768, 920)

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
# Main build entry point
# ---------------------------------------------------------------------------

def main(out_blend: Path, review_dir: Path, skip_renders: bool = False):
    out_blend.parent.mkdir(parents=True, exist_ok=True)
    review_dir.mkdir(parents=True, exist_ok=True)

    # Load existing Grenadier.blend solely to extract the canonical 52-bone Unity Humanoid Grenadier_Rig
    bpy.ops.wm.open_mainfile(filepath=str(RIG_SOURCE_BLEND))
    rig = bpy.data.objects["Grenadier_Rig"]
    rig.data.pose_position = "REST"
    if rig.animation_data:
        rig.animation_data_clear()
    rig.location = (0.0, 0.0, 0.0)
    rig.rotation_euler = (0.0, 0.0, 0.0)
    rig.scale = (1.0, 1.0, 1.0)

    # Clear all legacy meshes/collections except Grenadier_Rig so we sculpt 100% fresh from scratch
    scene = bpy.context.scene
    if rig.name not in scene.collection.objects:
        scene.collection.objects.link(rig)
    for ob in list(bpy.data.objects):
        if ob != rig:
            bpy.data.objects.remove(ob, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)

    scene.name = "Granadero | Escultura"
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

    if rig.name in scene.collection.objects:
        scene.collection.objects.unlink(rig)
    col_rig.objects.link(rig)

    # Widen male hands on Grenadier_Rig once (idempotent)
    refit_hand_bones(rig)
    bpy.context.view_layer.update()

    # Link reference sheets as packed empties in 01 Referencias (hidden in render)
    for label, path, loc in (
        ("Ref | Retrato InGame", REF_PORTRAIT, (2.2, -0.6, 0.94)),
        ("Ref | Turnaround Ortho", REF_ORTHO, (2.2, 0.8, 0.94)),
        ("Ref | Front3Q Detail", REF_FRONT3Q, (2.2, 2.2, 0.94)),
        ("Ref | Back3Q Gear", REF_BACK3Q, (2.2, 3.6, 0.94)),
    ):
        if path.exists():
            emp = bpy.data.objects.new(label, None)
            emp.empty_display_type = "IMAGE"
            emp.data = bpy.data.images.load(str(path), check_existing=True)
            emp.data.pack()
            emp.data.filepath = "//" + Path(os.path.relpath(path, out_blend.parent)).as_posix()
            emp.empty_display_size = 2.8
            emp.rotation_euler.x = pi * 0.5
            emp.location = loc
            col_ref.objects.link(emp)
    col_ref.hide_viewport = True
    col_ref.hide_render = True

    mats = build_materials()

    # Sculpt every anatomical & gear component from scratch
    build_head_ears_throatmic(col_body, mats)
    torso_ob, _ = build_shirt_and_undershirt(col_body, mats)
    build_arms_sleeves_gloves(col_body, rig, mats)
    build_cargo_trousers_and_kneepads(col_body, rig, mats)

    for side, foot_bone in (("L", "LeftFoot"), ("R", "RightFoot")):
        pivot = rig.matrix_world @ rig.data.bones[foot_bone].head_local
        build_grenadier_boot(
            col_body,
            side,
            pivot.x,
            mats["bota_cuero"],
            mats["bota_cordura"],
            mats["bota_suela"],
            mats["bota_cordones"],
            mats["bota_ojales"],
        )

    _, anchor_z = build_tactical_gear(col_gear, torso_ob, mats)
    bpy.context.view_layer.update()

    all_parts = [o for col in (col_body, col_gear) for o in col.objects if o.type in {"MESH", "CURVE"}]
    body, categories = combine_parts(all_parts, col_game, "Grenadier_Body")
    skin_grenadier(body, rig, categories, all_parts, anchor_z)

    col_body.hide_viewport = True
    col_body.hide_render = True
    col_gear.hide_viewport = True
    col_gear.hide_render = True

    if not skip_renders:
        render_review_suite(body, rig, review_dir, samples=18)

    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True, relative_remap=False)

    print(
        "@@JSON@@"
        + json.dumps(
            {
                "sculpt_blend": str(out_blend),
                "parts": len(all_parts),
                "verts": len(body.data.vertices),
                "tris": len(body.data.polygons),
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
