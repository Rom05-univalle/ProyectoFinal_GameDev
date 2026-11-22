"""Build the sculpted Rifleman (Fusilero) editable master (.blend) and pre-bake review renders.

Follows the ART-FF-03 character pipeline (Docs/CHARACTER_PIPELINE.md):
- Keeps Rifleman_Rig (52 Unity Humanoid bones, +Z on unity_skeletal export) with widened workman hands.
- Sculpts all anatomy, clothing, combat boots and tactical gear from scratch to match:
    ArtSource/Characters/Rifleman/References/Rifleman_Turnaround_Ortho.jpg
    ArtSource/Characters/Rifleman/References/Rifleman_Front3Q_Detail.jpg
    ArtSource/Characters/Rifleman/References/Rifleman_Back3Q_Gear.jpg
- Enforces continuous 360-degree 3-bone waist skinning (Hips -> Spine -> Chest) across jersey,
  belt, 2+2 mag pouches, knife, lumbar buttpack and diagonal stabilizer straps.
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
from rifleman_boot import build_combat_boot

REF_DIR = ROOT / "ArtSource/Characters/Rifleman/References"
REF_ORTHO = REF_DIR / "Rifleman_Turnaround_Ortho.jpg"
REF_FRONT3Q = REF_DIR / "Rifleman_Front3Q_Detail.jpg"
REF_BACK3Q = REF_DIR / "Rifleman_Back3Q_Gear.jpg"
RIG_SOURCE_BLEND = ROOT / "ArtSource/Characters/Rifleman/Rifleman.blend"
DEFAULT_SCULPT_BLEND = ROOT / "ArtSource/Characters/Rifleman/Rifleman_Sculpt.blend"
DEFAULT_REVIEW_DIR = ROOT / "Docs/Tests/Evidence/ART-RF-02/prebake"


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
    segments: int = 20,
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
    cyl_uv: tuple = None,
) -> bpy.types.Object:
    """Build a closed watertight mesh from N rings of M vertices, with optional vertex or seamless cylindrical loop UVs."""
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

    # Cap bottom and top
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

    if cyl_uv is not None:
        # Seamless per-loop cylindrical UVs: closing quad interpolates u=(segs-1)/segs -> 1.0 (zero wrap streak!)
        lname, ring_vs = cyl_uv
        uv = me.uv_layers.new(name=lname)
        n_ring_verts = n_rings * segs
        for poly in me.polygons:
            vids = [me.loops[li].vertex_index for li in poly.loop_indices]
            cols = [vi % segs for vi in vids if vi < n_ring_verts]
            wraps = cols and (max(cols) - min(cols) > segs // 2)
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                if vi >= n_ring_verts:
                    vv = ring_vs[0] if vi == n_ring_verts else ring_vs[-1]
                    uv.data[li].uv = (0.5, vv)
                else:
                    rj = vi // segs
                    ci = vi % segs
                    uu = 1.0 if (wraps and ci == 0) else (ci / segs)
                    uv.data[li].uv = (uu, ring_vs[rj])

    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# Materials & High-Resolution Procedural / Reference-Assisted Textures
# ---------------------------------------------------------------------------

def make_procedural_material(
    name: str,
    base_rgb: tuple,
    roughness: float,
    metallic: float = 0.0,
    noise_scale: float = 36.0,
    bump_strength: float = 0.14,
    color_var: float = 0.12,
    wave_scale: float = 0.0,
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
    mrange.inputs["To Min"].default_value = max(0.05, roughness - 0.09)
    mrange.inputs["To Max"].default_value = min(0.98, roughness + 0.09)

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

    if wave_scale > 0.0:
        # Fine isotropic textile grain (avoids diagonal wave streaks noted in Docs/PRODUCTION_REVIEW.md)
        weave_n = nt.nodes.new("ShaderNodeTexNoise")
        weave_n.inputs["Scale"].default_value = wave_scale * 2.4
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


def _flatten_broad_lighting(rgba: np.ndarray, target_lum: float = 0.22, radius: int = 24, strength: float = 0.30) -> np.ndarray:
    """Gently even broad studio key-light falloff while keeping facial features and stubble crisp."""
    out = rgba.copy()
    lum = out[:, :, :3] @ np.array((0.2126, 0.7152, 0.0722), dtype=np.float32)
    padded = np.pad(lum, radius, mode="edge")
    cs = np.pad(padded, ((1, 0), (1, 0))).cumsum(0, dtype=np.float64).cumsum(1)
    s = 2 * radius + 1
    broad = (cs[s:, s:] - cs[:-s, s:] - cs[s:, :-s] + cs[:-s, :-s]) / (s * s)
    gain = np.clip((target_lum / np.maximum(broad, 0.02)) ** strength, 0.72, 1.48).astype(np.float32)
    out[:, :, :3] = np.clip(out[:, :, :3] * gain[:, :, None], 0.0, 1.0)
    return out


def build_head_skin_material() -> tuple:
    """Create a seamless head/face skin shader projecting cleaned Front3Q + Turnaround reference portraits.

    Sunglasses pixels in the references are cleanly inpainted with skin + brow/eye-socket shading
    so 3D wraparound sunglasses never suffer black texture bleed around the rims or temples.
    Returns (material, skin_linear_rgb) so arms and hands match the exact same skin tone.
    """
    f3q = _load_rgba_topdown(REF_FRONT3Q)
    ortho = _load_rgba_topdown(REF_ORTHO)

    # Sample reference cheek/forehead skin color from Front3Q closeup (sRGB space as loaded by Blender pixels?
    # Note: Blender image.pixels is linear float for color images loaded from JPEG).
    skin_patch = f3q[62:85, 955:1010, :3]
    skin_median = np.median(skin_patch.reshape(-1, 3), axis=0)
    skin_rgb = tuple(float(v) for v in skin_median)

    # Cleanly replace ONLY the dark sunglasses band in Front3Q closeup (cx=982, y=97..125, x=906..1058)
    # Using column-matched vertical skin interpolation + soft feathering so zero rectangular patch shows!
    f3q_clean = f3q.copy()
    sub = f3q_clean[97:126, 906:1058, :3]
    lum_sub = sub @ np.array((0.2126, 0.7152, 0.0722), dtype=np.float32)
    glasses_mask = lum_sub < float(np.median(skin_median) * 0.55)
    for _ in range(2):
        g_pad = np.pad(glasses_mask, 1, mode="edge")
        glasses_mask = g_pad[:-2, 1:-1] | g_pad[2:, 1:-1] | g_pad[1:-1, :-2] | g_pad[1:-1, 2:] | glasses_mask
    ys_g, xs_g = np.meshgrid(np.linspace(0.0, 1.0, sub.shape[0]), np.linspace(0.0, 1.0, sub.shape[1]), indexing="ij")
    # Per-column skin samples immediately above & below sunglasses for seamless color continuity
    top_col = np.median(f3q_clean[90:96, 906:1058, :3], axis=0)   # (W, 3)
    bot_col = np.median(f3q_clean[127:133, 906:1058, :3], axis=0)  # (W, 3)
    interp_skin = top_col[None, :, :] * (1.0 - ys_g[:, :, None]) + bot_col[None, :, :] * ys_g[:, :, None]
    brow_y = np.exp(-((ys_g - 0.14) / 0.11) ** 2) * (
        np.exp(-((xs_g - 0.34) / 0.14) ** 2) + np.exp(-((xs_g - 0.66) / 0.14) ** 2)
    )
    socket_y = np.exp(-((ys_g - 0.50) / 0.24) ** 2) * (
        np.exp(-((xs_g - 0.34) / 0.15) ** 2) + np.exp(-((xs_g - 0.66) / 0.15) ** 2)
    )
    fill_skin = interp_skin * (1.0 - 0.32 * brow_y[:, :, None] - 0.24 * socket_y[:, :, None])
    mask_f = glasses_mask.astype(np.float32)
    for _ in range(5):
        mp = np.pad(mask_f, 1, mode="edge")
        mask_f = 0.2 * (mp[:-2, 1:-1] + mp[2:, 1:-1] + mp[1:-1, :-2] + mp[1:-1, 2:] + mask_f)
    mask_f = np.clip(mask_f * 1.25, 0.0, 1.0)
    f3q_clean[97:126, 906:1058, :3] = sub * (1.0 - mask_f[:, :, None]) + fill_skin * mask_f[:, :, None]

    # Also clean dark glasses pixels in ortho profile (y=62..86, x=640..725) so temples never bleed
    ortho_clean = ortho.copy()
    psub = ortho_clean[60:88, 638:728, :3]
    plum = psub @ np.array((0.2126, 0.7152, 0.0722), dtype=np.float32)
    pmask = plum < float(np.median(skin_median) * 0.48)
    for _ in range(2):
        pp = np.pad(pmask, 1, mode="edge")
        pmask = pp[:-2, 1:-1] | pp[2:, 1:-1] | pp[1:-1, :-2] | pp[1:-1, 2:] | pmask
    pfill = np.broadcast_to(skin_median[None, None, :] * 0.86, psub.shape)
    pmf = pmask.astype(np.float32)
    for _ in range(2):
        mp = np.pad(pmf, 1, mode="edge")
        pmf = 0.2 * (mp[:-2, 1:-1] + mp[2:, 1:-1] + mp[1:-1, :-2] + mp[1:-1, 2:] + pmf)
    ortho_clean[60:88, 638:728, :3] = psub * (1.0 - pmf[:, :, None]) + pfill * pmf[:, :, None]

    # Gently flatten broad lighting and normalize ortho skin brightness to Front3Q median
    f3q_clean = _flatten_broad_lighting(f3q_clean, target_lum=float(np.median(skin_median)), radius=28, strength=0.25)
    ortho_clean = _flatten_broad_lighting(ortho_clean, target_lum=float(np.median(skin_median)), radius=18, strength=0.28)
    # Sample warm tanned cheek/arm skin from Front3Q (image.pixels stores sRGB values for sRGB JPEGs!)
    # Forehead has bright specular highlight; cheek/neck (y=130..152) matches true body/arm tan.
    cheek_l = f3q_clean[132:150, 932:956, :3].reshape(-1, 3)
    cheek_r = f3q_clean[132:150, 1008:1032, :3].reshape(-1, 3)
    f3q_cheek = np.median(np.vstack([cheek_l, cheek_r]), axis=0)
    ortho_cheek = np.median(ortho_clean[48:66, 680:715, :3].reshape(-1, 3), axis=0)
    color_ratio = np.clip(f3q_cheek / np.maximum(ortho_cheek, 0.02), 0.75, 1.35)
    ortho_clean[:, :, :3] = np.clip(ortho_clean[:, :, :3] * color_ratio[None, None, :], 0.0, 1.0)
    matched_skin_srgb = tuple(float(clamp(v, 0.05, 0.85)) for v in f3q_cheek)

    def srgb_to_linear(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    matched_skin_lin = tuple(srgb_to_linear(v) for v in matched_skin_srgb)

    def pack_np_image(name: str, arr_topdown: np.ndarray) -> bpy.types.Image:
        h, w, _ = arr_topdown.shape
        old = bpy.data.images.get(name)
        if old:
            bpy.data.images.remove(old)
        im = bpy.data.images.new(name, width=w, height=h, alpha=True)
        im.colorspace_settings.name = "sRGB"
        im.pixels.foreach_set(arr_topdown[::-1].ravel())
        im.pack()
        return im

    img_front = pack_np_image("T_RF_FaceFront_Ref", f3q_clean)
    img_ortho = pack_np_image("T_RF_HeadOrtho_Ref", ortho_clean)

    mat = bpy.data.materials.new("Fusilero | Rostro y cráneo")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.54
    bsdf.inputs["Metallic"].default_value = 0.0
    mat.diffuse_color = (*matched_skin_lin, 1.0)

    tex_nodes = []
    for uv_name, img in (("RF_Frente", img_front), ("RF_Espalda", img_ortho), ("RF_Perfil", img_ortho)):
        uv = nt.nodes.new("ShaderNodeUVMap")
        uv.uv_map = uv_name
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.extension = "EXTEND"
        nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
        tex_nodes.append(tex)

    uv_mix = nt.nodes.new("ShaderNodeUVMap")
    uv_mix.uv_map = "RF_Mezcla"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv_mix.outputs["UV"], sep.inputs["Vector"])

    # Mix front -> back using X, then blend profile using Y
    mix_fb = nt.nodes.new("ShaderNodeMix")
    mix_fb.data_type = "RGBA"
    nt.links.new(sep.outputs["X"], mix_fb.inputs["Factor"])
    nt.links.new(tex_nodes[0].outputs["Color"], mix_fb.inputs["A"])
    nt.links.new(tex_nodes[1].outputs["Color"], mix_fb.inputs["B"])

    mix_side = nt.nodes.new("ShaderNodeMix")
    mix_side.data_type = "RGBA"
    nt.links.new(sep.outputs["Y"], mix_side.inputs["Factor"])
    nt.links.new(mix_fb.outputs["Result"], mix_side.inputs["A"])
    nt.links.new(tex_nodes[2].outputs["Color"], mix_side.inputs["B"])

    # Smoothly blend lower neck/throat (z < 1.622 m) into clean warm tanned skin to prevent vertical row-clamping streaks
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep_pos.inputs["Vector"])
    neck_z = nt.nodes.new("ShaderNodeMapRange")
    neck_z.inputs["From Min"].default_value = 1.592
    neck_z.inputs["From Max"].default_value = 1.630
    neck_z.inputs["To Min"].default_value = 0.0
    neck_z.inputs["To Max"].default_value = 1.0
    nt.links.new(sep_pos.outputs["Z"], neck_z.inputs["Value"])

    neck_noise = nt.nodes.new("ShaderNodeTexNoise")
    neck_noise.inputs["Scale"].default_value = 42.0
    neck_noise.inputs["Detail"].default_value = 4.0
    nt.links.new(geom.outputs["Position"], neck_noise.inputs["Vector"])
    neck_ramp = nt.nodes.new("ShaderNodeValToRGB")
    neck_ramp.color_ramp.elements[0].position = 0.25
    neck_ramp.color_ramp.elements[0].color = (matched_skin_lin[0] * 0.80, matched_skin_lin[1] * 0.78, matched_skin_lin[2] * 0.76, 1.0)
    neck_ramp.color_ramp.elements[1].position = 0.75
    neck_ramp.color_ramp.elements[1].color = (matched_skin_lin[0] * 0.96, matched_skin_lin[1] * 0.94, matched_skin_lin[2] * 0.92, 1.0)
    nt.links.new(neck_noise.outputs["Fac"], neck_ramp.inputs["Fac"])

    mix_neck = nt.nodes.new("ShaderNodeMix")
    mix_neck.data_type = "RGBA"
    nt.links.new(neck_z.outputs["Result"], mix_neck.inputs["Factor"])
    nt.links.new(neck_ramp.outputs["Color"], mix_neck.inputs["A"])
    nt.links.new(mix_side.outputs["Result"], mix_neck.inputs["B"])
    nt.links.new(mix_neck.outputs["Result"], bsdf.inputs["Base Color"])

    # Fine skin pores bump & subtle roughness variation
    pores = nt.nodes.new("ShaderNodeTexNoise")
    pores.inputs["Scale"].default_value = 420.0
    pores.inputs["Detail"].default_value = 4.0
    nt.links.new(geom.outputs["Position"], pores.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.09
    bump.inputs["Distance"].default_value = 0.0008
    nt.links.new(pores.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.46
    rmap.inputs["To Max"].default_value = 0.60
    nt.links.new(pores.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, matched_skin_srgb, matched_skin_lin


def generate_jersey_image(name: str, res: int = 2048, is_front: bool = True) -> bpy.types.Image:
    """Paint high-res distressed graphite athletic jersey with #12 white/brick-red graphic."""
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)

    y1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    x1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    ys, xs = np.meshgrid(y1d, x1d, indexing="ij")
    rng = np.random.default_rng(1204 if is_front else 1209)

    # Isotropic multi-scale distressed cloth grunge (zero diagonal sine striping!)
    def _smooth_noise(grid_n: int, seed_off: int) -> np.ndarray:
        r_loc = np.random.default_rng((1204 if is_front else 1209) + seed_off)
        low = r_loc.random((grid_n, grid_n), dtype=np.float32)
        # Bilinear upsample cleanly to (res, res)
        yi = np.linspace(0, grid_n - 1.001, res, dtype=np.float32)
        xi = np.linspace(0, grid_n - 1.001, res, dtype=np.float32)
        y0 = np.floor(yi).astype(np.int32)
        x0 = np.floor(xi).astype(np.int32)
        fy = (yi - y0)[:, None]
        fx = (xi - x0)[None, :]
        top = low[y0[:, None], x0[None, :]] * (1.0 - fx) + low[y0[:, None], (x0 + 1)[None, :]] * fx
        bot = low[(y0 + 1)[:, None], x0[None, :]] * (1.0 - fx) + low[(y0 + 1)[:, None], (x0 + 1)[None, :]] * fx
        return top * (1.0 - fy) + bot * fy

    wear = np.clip(0.50 * _smooth_noise(14, 1) + 0.32 * _smooth_noise(36, 2) + 0.18 * _smooth_noise(96, 3), 0.0, 1.0)
    fine = rng.normal(0.0, 0.015, (res, res)).astype(np.float32)

    # Athletic mesh perforation micro-grid on mid-body (below shoulder yoke v < 0.78)
    mesh_dots = ((np.sin(xs * 260.0 * pi) * np.sin(ys * 260.0 * pi)) > 0.35).astype(np.float32)
    mesh_mask = (ys < 0.78).astype(np.float32) * mesh_dots * 0.015

    # Distressed dark charcoal-graphite base (sRGB ~ 0.14..0.22 matching reference)
    r = 0.135 + 0.075 * wear + fine * 0.65 - mesh_mask
    g = 0.137 + 0.072 * wear + fine * 0.65 - mesh_mask
    b = 0.140 + 0.068 * wear + fine * 0.65 - mesh_mask

    # Subtle dusty warm brown weathering smudges on shoulders & lower hem (matches Front3Q)
    sh_dust = np.clip((ys - 0.72) / 0.28, 0.0, 1.0) * np.clip(wear - 0.48, 0.0, 1.0) * 0.26
    hem_dust = np.clip((0.24 - ys) / 0.24, 0.0, 1.0) * np.clip(wear - 0.40, 0.0, 1.0) * 0.28
    r += (sh_dust + hem_dust) * 0.38
    g += (sh_dust + hem_dust) * 0.25
    b += (sh_dust + hem_dust) * 0.16

    # Shoulder yoke double-stitch horizontal seam at v = 0.795
    yoke_dark = np.abs(ys - 0.795) < 0.0032
    yoke_hi = np.abs(ys - 0.790) < 0.0022
    r[yoke_dark] *= 0.68
    g[yoke_dark] *= 0.68
    b[yoke_dark] *= 0.68
    r[yoke_hi] += 0.032
    g[yoke_hi] += 0.030
    b[yoke_hi] += 0.028

    # Smooth high-res painted white cotton undershirt inside the front athletic V-neck (zero polygon stair-stepping!)
    if is_front:
        v_bot = (1.457 - 0.905) / (1.552 - 0.905)  # 0.853
        v_t = np.clip((ys - v_bot) / (1.0 - v_bot), 0.0, 1.0)
        # Matches exact 3D V-collar width (x in [-0.090..+0.090] mapped over 0.44m -> half-u = 0.204)
        v_half_u = 0.200 * v_t
        v_sdf = v_half_u - np.abs(xs - 0.5)
        v_mask = np.clip(v_sdf / 0.004, 0.0, 1.0) * (ys >= v_bot).astype(np.float32)
        # Crisp off-white cotton with subtle cloth grain
        w_r = 0.83 - 0.05 * wear + fine * 0.35
        w_g = 0.82 - 0.05 * wear + fine * 0.35
        w_b = 0.79 - 0.05 * wear + fine * 0.35
        r = r * (1.0 - v_mask) + w_r * v_mask
        g = g * (1.0 - v_mask) + w_g * v_mask
        b = b * (1.0 - v_mask) + w_b * v_mask

    # Bold athletic block "12" matching exact Rifleman_Front3Q_Detail.jpg / Back3Q_Gear.jpg typography
    def rect(x0, x1, y0, y1):
        return (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)

    def chamfer_cut(cx, cy, sx, sy, radius):
        return (sx * (xs - cx) + sy * (ys - cy)) > radius

    def make_12(pad: float = 0.0):
        # Vertical position slightly higher on back so lumbar buttpack never overlaps #12
        vy = 0.03 if not is_front else -0.01
        y_lo = 0.375 + vy
        y_hi = 0.745 + vy
        sw = 0.068  # crisp athletic block stroke width
        # Digit "1"
        d1 = (
            rect(0.335 - pad, 0.335 + sw + pad, y_lo - pad, y_hi + pad)
            | rect(0.270 - pad, 0.335 + sw + pad, y_hi - 0.062 - pad, y_hi + pad)
            | rect(0.270 - pad, 0.450 + pad, y_lo - pad, y_lo + 0.060 + pad)
        )
        # Digit "2" with generous clean open gap above middle bar (matches Rifleman_Front3Q_Detail.jpg)
        y_mid_lo = y_lo + 0.155
        y_mid_hi = y_mid_lo + 0.060
        d2 = (
            rect(0.525 - pad, 0.740 + pad, y_hi - 0.060 - pad, y_hi + pad)       # top bar
            | rect(0.740 - sw - pad, 0.740 + pad, y_mid_lo - pad, y_hi + pad)    # upper right stem
            | rect(0.525 - pad, 0.525 + sw + pad, y_hi - 0.095 - pad, y_hi + pad)  # short upper-left serif
            | rect(0.525 - pad, 0.740 + pad, y_mid_lo - pad, y_mid_hi + pad)     # middle bar
            | rect(0.525 - pad, 0.525 + sw + pad, y_lo - pad, y_mid_hi + pad)    # lower left stem
            | rect(0.525 - pad, 0.740 + pad, y_lo - pad, y_lo + 0.060 + pad)     # bottom bar
            | rect(0.740 - sw - pad, 0.740 + pad, y_lo - pad, y_lo + 0.082 + pad)  # bottom right serif
        )
        # Subtle athletic 45-degree corner bevels on "2"
        d2 &= ~((xs < 0.552) & (ys > y_hi - 0.028) & (((0.525 - pad) - xs) + (ys - (y_hi + pad)) > -0.020))
        d2 &= ~((xs > 0.713) & (ys > y_hi - 0.028) & ((xs - (0.740 + pad)) + (ys - (y_hi + pad)) > -0.020))
        return d1 | d2

    outer = make_12(pad=0.0125)
    inner = make_12(pad=0.0)
    border = outer & (~inner)

    # Distressed cracked screen-print wear streaks across the numeral
    crack1 = np.abs(np.sin(xs * 68.0 + ys * 22.0 + 3.2 * wear)) < 0.075
    crack2 = np.abs(np.sin(ys * 95.0 - xs * 17.0 + 2.6 * wear)) < 0.06
    distress = np.clip((wear - 0.50) * 0.95 + (crack1 | crack2).astype(np.float32) * 0.30, 0.0, 0.60)

    # Muted weathered brick-red border (matching Rifleman_Front3Q_Detail.jpg)
    r[border] = 0.42 * (1.0 - distress[border]) + r[border] * distress[border]
    g[border] = 0.14 * (1.0 - distress[border]) + g[border] * distress[border]
    b[border] = 0.13 * (1.0 - distress[border]) + b[border] * distress[border]

    # Distressed warm off-white fill
    r[inner] = (0.76 - 0.09 * wear[inner]) * (1.0 - distress[inner] * 0.75) + r[inner] * (distress[inner] * 0.75) + fine[inner] * 0.8
    g[inner] = (0.74 - 0.09 * wear[inner]) * (1.0 - distress[inner] * 0.75) + g[inner] * (distress[inner] * 0.75) + fine[inner] * 0.8
    b[inner] = (0.71 - 0.09 * wear[inner]) * (1.0 - distress[inner] * 0.75) + b[inner] * (distress[inner] * 0.75) + fine[inner] * 0.8

    rgba = np.empty((res, res, 4), dtype=np.float32)
    rgba[..., 0] = np.clip(r, 0.0, 1.0)
    rgba[..., 1] = np.clip(g, 0.0, 1.0)
    rgba[..., 2] = np.clip(b, 0.0, 1.0)
    rgba[..., 3] = 1.0

    img = bpy.data.images.new(name, width=res, height=res, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def generate_sleeve_image(name: str, side: str, res: int = 1024) -> bpy.types.Image:
    """Paint distressed jersey sleeve with weathered brick-red/grey cuff bands and shoulder '12'."""
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)

    # u = around sleeve (0.25 = top shoulder ridge), v = along arm (0 = shoulder top, 1 = cuff end)
    v1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    u1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    vs, us = np.meshgrid(v1d, u1d, indexing="ij")
    rng = np.random.default_rng(3101 if side == "L" else 3102)
    w1 = np.sin(us * 19.0 + vs * 15.0) * np.cos(vs * 27.0 - us * 11.0)
    wear = np.clip(0.50 + 0.28 * w1, 0.0, 1.0)
    fine = rng.normal(0.0, 0.013, (res, res)).astype(np.float32)

    r = 0.145 + 0.062 * wear + fine * 0.55
    g = 0.147 + 0.060 * wear + fine * 0.55
    b = 0.150 + 0.056 * wear + fine * 0.55

    # Weathered muted brick-red + dark grey-brown double horizontal athletic stripes near sleeve cuff
    # Matches Rifleman_Front3Q_Detail.jpg: red band, dark gap, thin grey-white stripe, dark gap, red band
    red1 = (vs >= 0.67) & (vs <= 0.745)
    mid_grey = (vs >= 0.765) & (vs <= 0.810)
    red2 = (vs >= 0.830) & (vs <= 0.895)
    scuff = np.clip((wear - 0.45) * 0.85, 0.0, 0.48)

    for m in (red1, red2):
        r[m] = 0.40 * (1.0 - scuff[m]) + r[m] * scuff[m]
        g[m] = 0.15 * (1.0 - scuff[m]) + g[m] * scuff[m]
        b[m] = 0.14 * (1.0 - scuff[m]) + b[m] * scuff[m]

    r[mid_grey] = 0.34 * (1.0 - scuff[mid_grey]) + r[mid_grey] * scuff[mid_grey]
    g[mid_grey] = 0.32 * (1.0 - scuff[mid_grey]) + g[mid_grey] * scuff[mid_grey]
    b[mid_grey] = 0.30 * (1.0 - scuff[mid_grey]) + b[mid_grey] * scuff[mid_grey]

    # Small crisp weathered "12" on the upper shoulder cap (seam is on underside u=0, so top shoulder is u=0.50!)
    du = ((us - 0.50 + 0.5) % 1.0) - 0.5
    lx = (du / 0.22) + 0.5 if side == "L" else (-du / 0.22) + 0.5
    ly = (0.40 - vs) / 0.24

    def srect(x0, x1, y0, y1):
        return (lx >= x0) & (lx <= x1) & (ly >= y0) & (ly <= y1)

    def make_sh_12(pad: float = 0.0):
        m1 = (
            srect(0.24 - pad, 0.36 + pad, 0.08 - pad, 0.92 + pad)
            | srect(0.14 - pad, 0.36 + pad, 0.74 - pad, 0.92 + pad)
            | srect(0.14 - pad, 0.44 + pad, 0.08 - pad, 0.24 + pad)
        )
        m2 = (
            srect(0.52 - pad, 0.86 + pad, 0.76 - pad, 0.92 + pad)
            | srect(0.74 - pad, 0.86 + pad, 0.44 - pad, 0.92 + pad)
            | srect(0.52 - pad, 0.86 + pad, 0.44 - pad, 0.59 + pad)
            | srect(0.52 - pad, 0.64 + pad, 0.08 - pad, 0.59 + pad)
            | srect(0.52 - pad, 0.86 + pad, 0.08 - pad, 0.24 + pad)
        )
        return m1 | m2

    sh_out = make_sh_12(0.025)
    sh_in = make_sh_12(0.0)
    sh_bdr = sh_out & (~sh_in)
    r[sh_bdr] = 0.42 * (1.0 - scuff[sh_bdr]) + r[sh_bdr] * scuff[sh_bdr]
    g[sh_bdr] = 0.14 * (1.0 - scuff[sh_bdr]) + g[sh_bdr] * scuff[sh_bdr]
    b[sh_bdr] = 0.13 * (1.0 - scuff[sh_bdr]) + b[sh_bdr] * scuff[sh_bdr]
    r[sh_in] = 0.75 * (1.0 - scuff[sh_in] * 0.7) + r[sh_in] * (scuff[sh_in] * 0.7)
    g[sh_in] = 0.73 * (1.0 - scuff[sh_in] * 0.7) + g[sh_in] * (scuff[sh_in] * 0.7)
    b[sh_in] = 0.70 * (1.0 - scuff[sh_in] * 0.7) + b[sh_in] * (scuff[sh_in] * 0.7)

    rgba = np.empty((res, res, 4), dtype=np.float32)
    rgba[..., 0] = np.clip(r, 0.0, 1.0)
    rgba[..., 1] = np.clip(g, 0.0, 1.0)
    rgba[..., 2] = np.clip(b, 0.0, 1.0)
    rgba[..., 3] = 1.0

    img = bpy.data.images.new(name, width=res, height=res, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def generate_polynesian_tattoo_image(name: str, skin_srgb: tuple, side: str, res: int = 2048) -> bpy.types.Image:
    """Paint high-res 2048px authentic Polynesian tribal full-sleeve tattoos matching Rifleman references."""
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)

    # Slightly deeper warm arm tan matching Rifleman_Front3Q_Detail.jpg
    sr, sg, sb = [clamp(c * 0.94, 0.05, 0.85) for c in skin_srgb]
    v1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    u1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    vs, us = np.meshgrid(v1d, u1d, indexing="ij")  # v: 0=upper arm -> 1=wrist; u: 0..1 around arm
    phase = 0.0 if side == "L" else 0.31
    u = (us + phase) % 1.0

    rng = np.random.default_rng(7712 if side == "L" else 7729)
    grain = rng.normal(0.0, 0.011, (res, res)).astype(np.float32)
    mottle = 0.018 * np.sin(u * 14.0 * pi + vs * 11.0) * np.cos(vs * 19.0 - u * 8.0 * pi)

    r = np.full((res, res), sr, dtype=np.float32) + grain + mottle
    g = np.full((res, res), sg, dtype=np.float32) + grain * 0.85 + mottle * 0.85
    b = np.full((res, res), sb, dtype=np.float32) + grain * 0.70 + mottle * 0.70

    # Sleeve covers v in [0.06 .. 0.88] (from well inside jersey cuff down to just above wrist/watch)
    ink = np.zeros((res, res), dtype=np.float32)

    def add_band(mask: np.ndarray, weight: float = 1.0):
        nonlocal ink
        ink = np.maximum(ink, mask.astype(np.float32) * weight)

    # 1. Bold Polynesian framing lines with fine double pinstripes
    for vc, hw in (
        (0.080, 0.009), (0.102, 0.003),
        (0.210, 0.008), (0.228, 0.003),
        (0.380, 0.011), (0.402, 0.004),
        (0.545, 0.009), (0.564, 0.003),
        (0.715, 0.010), (0.734, 0.003),
        (0.842, 0.008), (0.868, 0.009),
    ):
        add_band(np.abs(vs - vc) <= hw)

    # 2. Band A (upper bicep below cuff): dense opposing shark-teeth (niho mano) + inner bars
    in_a = (vs >= 0.112) & (vs <= 0.200)
    vn_a = (vs - 0.112) / 0.088
    tri_a1 = 1.0 - 2.0 * np.abs(((u * 14.0) % 1.0) - 0.5)
    tri_a2 = 1.0 - 2.0 * np.abs((((u * 14.0) + 0.5) % 1.0) - 0.5)
    add_band(in_a & ((vn_a <= tri_a1 * 0.44) | ((1.0 - vn_a) <= tri_a2 * 0.44) | (np.abs(vn_a - 0.5) < 0.07)))

    # 3. Band B (mid-bicep / elbow): bold sweeping Polynesian wave + spiral koru discs
    in_b = (vs >= 0.238) & (vs <= 0.368)
    vn_b = (vs - 0.238) / 0.130
    wave_b = 0.5 + 0.28 * np.sin(u * 2.0 * pi * 4.0)
    add_band(in_b & (np.abs(vn_b - wave_b) < 0.14))
    add_band(in_b & (np.abs(vn_b - wave_b) > 0.22) & (np.abs(vn_b - wave_b) < 0.30))
    # Concentric koru / sun medallions along the crests and troughs
    for k in range(4):
        uc = (k + 0.25) / 4.0
        du = ((u - uc + 0.5) % 1.0) - 0.5
        dist = np.sqrt((du * 4.0) ** 2 + ((vn_b - 0.72) * 2.4) ** 2)
        add_band(in_b & ((dist < 0.16) | ((dist > 0.26) & (dist < 0.38)) | ((dist > 0.48) & (dist < 0.56))))
        uc2 = (k + 0.75) / 4.0
        du2 = ((u - uc2 + 0.5) % 1.0) - 0.5
        dist2 = np.sqrt((du2 * 4.0) ** 2 + ((vn_b - 0.28) * 2.4) ** 2)
        add_band(in_b & ((dist2 < 0.16) | ((dist2 > 0.26) & (dist2 < 0.38))))

    # 4. Band C (upper forearm): intricate Polynesian diamond / tiki braided lattice
    in_c = (vs >= 0.412) & (vs <= 0.534)
    vn_c = (vs - 0.412) / 0.122
    uc_cell = (u * 8.0) % 1.0
    diamond = np.abs(uc_cell - 0.5) * 2.0 + np.abs(vn_c - 0.5) * 2.0
    add_band(in_c & ((diamond < 0.28) | ((diamond > 0.44) & (diamond < 0.64)) | ((diamond > 0.80) & (diamond < 0.96))))
    # Fine negative-space crosses inside bold diamonds
    cross_cut = in_c & ((np.abs(uc_cell - 0.5) < 0.035) | (np.abs(vn_c - 0.5) < 0.045)) & (diamond < 0.64)
    ink[cross_cut] *= 0.15

    # 5. Band D (mid forearm): bold curved diagonal warrior spearheads + carved blocks
    in_d = (vs >= 0.574) & (vs <= 0.704)
    vn_d = (vs - 0.574) / 0.130
    diag1 = (u * 7.0 + vn_d * 0.85 + 0.14 * np.sin(vn_d * 2.0 * pi)) % 1.0
    diag2 = (u * 7.0 - vn_d * 0.85) % 1.0
    add_band(in_d & ((diag1 < 0.34) & ~((diag1 > 0.12) & (diag1 < 0.20) & (vn_d > 0.22) & (vn_d < 0.78))))
    add_band(in_d & (diag2 < 0.14) & (vn_d > 0.50))
    # Shark-tooth trim inside diagonal valleys
    tooth_d = 1.0 - 2.0 * np.abs(((u * 21.0) % 1.0) - 0.5)
    add_band(in_d & ((vn_d < tooth_d * 0.18) | ((1.0 - vn_d) < tooth_d * 0.18)))

    # 6. Band E (lower forearm): alternating Samoan weave blocks & curved twin waves
    in_e = (vs >= 0.744) & (vs <= 0.832)
    vn_e = (vs - 0.744) / 0.088
    u_blk = (u * 10.0) % 1.0
    checker = ((u_blk < 0.44) & (vn_e < 0.46)) | ((u_blk >= 0.50) & (u_blk < 0.94) & (vn_e >= 0.54))
    add_band(in_e & checker)
    # Fine stripe cuts inside blocks
    sub_cut = in_e & ((((u * 40.0) % 1.0) > 0.70) & (vn_e > 0.12) & (vn_e < 0.88))
    ink[sub_cut] *= 0.20

    # 7. Band F (wrist cuff): fine outward-pointing spear-tooth border stopping cleanly above wrist
    in_f = (vs >= 0.876) & (vs <= 0.916)
    vn_f = (vs - 0.876) / 0.040
    tri_f = 1.0 - 2.0 * np.abs(((u * 18.0) % 1.0) - 0.5)
    add_band(in_f & (vn_f <= tri_f * 0.92))

    # Slight organic ink softness/fading into tanned skin (authentic dark charcoal-slate tattoo ink)
    ink_fade = ink * (0.76 + 0.14 * np.sin(u * 12.0 * pi + vs * 25.0))
    ink_fade = np.clip(ink_fade, 0.0, 0.88)
    ink_r, ink_g, ink_b = 0.085, 0.095, 0.105
    r = r * (1.0 - ink_fade) + ink_r * ink_fade
    g = g * (1.0 - ink_fade) + ink_g * ink_fade
    b = b * (1.0 - ink_fade) + ink_b * ink_fade

    rgba = np.empty((res, res, 4), dtype=np.float32)
    rgba[..., 0] = np.clip(r, 0.0, 1.0)
    rgba[..., 1] = np.clip(g, 0.0, 1.0)
    rgba[..., 2] = np.clip(b, 0.0, 1.0)
    rgba[..., 3] = 1.0

    img = bpy.data.images.new(name, width=res, height=res, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def make_image_mapped_material(
    name: str,
    image: bpy.types.Image,
    uv_map_name: str,
    roughness: float,
    bump_strength: float = 0.14,
    wave_scale: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0

    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = uv_map_name
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.extension = "EXTEND"
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    micro = nt.nodes.new("ShaderNodeTexNoise")
    micro.inputs["Scale"].default_value = 430.0
    micro.inputs["Detail"].default_value = 3.5
    nt.links.new(geom.outputs["Position"], micro.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.001

    if wave_scale > 0.0:
        # Fine isotropic textile grain (avoids diagonal wave streaks noted in Docs/PRODUCTION_REVIEW.md)
        weave_n = nt.nodes.new("ShaderNodeTexNoise")
        weave_n.inputs["Scale"].default_value = wave_scale * 2.4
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


def build_materials() -> dict:
    """Create physically calibrated PBR materials matching all 3 Rifleman reference sheets."""
    head_mat, skin_srgb, skin_lin = build_head_skin_material()
    j_front = generate_jersey_image("T_RF_Jersey12_Front", res=2048, is_front=True)
    j_back = generate_jersey_image("T_RF_Jersey12_Back", res=2048, is_front=False)
    sl_l = generate_sleeve_image("T_RF_Sleeve_L", side="L", res=1024)
    sl_r = generate_sleeve_image("T_RF_Sleeve_R", side="R", res=1024)
    tat_l = generate_polynesian_tattoo_image("T_RF_Tattoo_L", skin_srgb, side="L", res=2048)
    tat_r = generate_polynesian_tattoo_image("T_RF_Tattoo_R", skin_srgb, side="R", res=2048)

    # Exact linear match for hands & ears with tattooed forearms (srgb * 0.94 -> linear)
    def _s2l(c: float) -> float:
        c = clamp(c * 0.94, 0.05, 0.85)
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    hand_skin_lin = tuple(_s2l(v) for v in skin_srgb)

    return {
        "rostro": head_mat,
        "piel": make_procedural_material("Fusilero | Piel manos", hand_skin_lin, roughness=0.52, noise_scale=36.0, bump_strength=0.10, color_var=0.07),
        "brazo_L": make_image_mapped_material("Fusilero | Brazo tatuado.L", tat_l, "RF_ArmUV", roughness=0.52, bump_strength=0.10),
        "brazo_R": make_image_mapped_material("Fusilero | Brazo tatuado.R", tat_r, "RF_ArmUV", roughness=0.52, bump_strength=0.10),
        "jersey_front": make_image_mapped_material("Fusilero | Jersey #12 frente", j_front, "RF_JerseyUV", roughness=0.80, bump_strength=0.17, wave_scale=110.0),
        "jersey_back": make_image_mapped_material("Fusilero | Jersey #12 espalda", j_back, "RF_JerseyUV", roughness=0.80, bump_strength=0.17, wave_scale=110.0),
        "jersey_base": make_procedural_material("Fusilero | Tela jersey carbón", (0.022, 0.023, 0.024), roughness=0.82, noise_scale=32.0, bump_strength=0.17, color_var=0.16, wave_scale=110.0),
        "manga_L": make_image_mapped_material("Fusilero | Manga #12.L", sl_l, "RF_SleeveUV", roughness=0.80, bump_strength=0.17, wave_scale=110.0),
        "manga_R": make_image_mapped_material("Fusilero | Manga #12.R", sl_r, "RF_SleeveUV", roughness=0.80, bump_strength=0.17, wave_scale=110.0),
        "camiseta_blanca": make_procedural_material("Fusilero | Camiseta blanca", (0.56, 0.54, 0.50), roughness=0.86, noise_scale=34.0, bump_strength=0.14, color_var=0.06, wave_scale=120.0),
        "pantalon_caqui": make_procedural_material("Fusilero | Cargo caqui", (0.145, 0.114, 0.062), roughness=0.84, noise_scale=26.0, bump_strength=0.19, color_var=0.16, wave_scale=92.0),
        "oliva_rodilla": make_procedural_material("Fusilero | Refuerzo rodilla oliva", (0.056, 0.058, 0.032), roughness=0.84, noise_scale=34.0, bump_strength=0.19, color_var=0.12, wave_scale=100.0),
        "nylon_oliva": make_procedural_material("Fusilero | Nylon oliva táctico", (0.044, 0.052, 0.032), roughness=0.78, noise_scale=34.0, bump_strength=0.18, color_var=0.13, wave_scale=105.0),
        "cincha_oliva": make_procedural_material("Fusilero | Cincha táctica oliva", (0.034, 0.040, 0.025), roughness=0.80, noise_scale=44.0, bump_strength=0.20, color_var=0.10, wave_scale=135.0),
        "velcro_oliva": make_procedural_material("Fusilero | Velcro oliva", (0.030, 0.036, 0.022), roughness=0.90, noise_scale=85.0, bump_strength=0.24, color_var=0.08),
        "polimero_negro": make_procedural_material("Fusilero | Polímero negro mate", (0.012, 0.013, 0.014), roughness=0.44, noise_scale=52.0, bump_strength=0.10, color_var=0.07),
        "gafas_marco": make_procedural_material("Fusilero | Gafas marco mate", (0.010, 0.011, 0.012), roughness=0.34, noise_scale=64.0, bump_strength=0.04, color_var=0.05),
        "lente_oscura": make_procedural_material("Fusilero | Lente táctica", (0.006, 0.008, 0.010), roughness=0.08, metallic=0.18, noise_scale=80.0, bump_strength=0.01, color_var=0.03),
        "cargador_metal": make_procedural_material("Fusilero | Cargador pavonado", (0.034, 0.036, 0.040), roughness=0.38, metallic=0.65, noise_scale=60.0, bump_strength=0.08, color_var=0.09),
        "acero_cepillado": make_procedural_material("Fusilero | Acero cepillado", (0.50, 0.52, 0.54), roughness=0.24, metallic=1.0, noise_scale=75.0, bump_strength=0.05, color_var=0.06),
        "acero_oscuro": make_procedural_material("Fusilero | Acero pavonado", (0.09, 0.095, 0.10), roughness=0.34, metallic=1.0, noise_scale=65.0, bump_strength=0.08, color_var=0.07),
        "cuchillo_mango": make_procedural_material("Fusilero | Mango Ka-Bar cuero", (0.028, 0.024, 0.019), roughness=0.64, noise_scale=55.0, bump_strength=0.16, color_var=0.10),
        "bota_cuero": make_procedural_material("Fusilero | Bota cuero oliva oscuro", (0.026, 0.027, 0.022), roughness=0.58, noise_scale=36.0, bump_strength=0.16, color_var=0.12),
        "bota_cordura": make_procedural_material("Fusilero | Bota cordura militar", (0.022, 0.025, 0.019), roughness=0.78, noise_scale=44.0, bump_strength=0.20, color_var=0.10, wave_scale=115.0),
        "bota_suela": make_procedural_material("Fusilero | Bota suela caucho", (0.013, 0.014, 0.013), roughness=0.84, noise_scale=48.0, bump_strength=0.22, color_var=0.06),
        "bota_cordones": make_procedural_material("Fusilero | Bota cordones", (0.024, 0.025, 0.020), roughness=0.88, noise_scale=60.0, bump_strength=0.22, color_var=0.08, wave_scale=140.0),
        "bota_ojales": make_procedural_material("Fusilero | Bota ojales metal", (0.07, 0.072, 0.068), roughness=0.36, metallic=1.0, noise_scale=65.0, bump_strength=0.05, color_var=0.05),
    }


# ---------------------------------------------------------------------------
# Rig refit (widened sturdy male hands matching Firefighter grip width)
# ---------------------------------------------------------------------------

def refit_hand_bones(rig: bpy.types.Object):
    """Widen narrow hand/finger bones once to match Rifleman's muscular hands."""
    li = rig.data.bones["LeftIndexProximal"].head_local
    ll = rig.data.bones["LeftLittleProximal"].head_local
    if (ll - li).length >= 0.052:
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
                return pos + across * (0.54 * d.dot(across)) + long_axis * (0.14 * d.dot(long_axis))

            for name, head, tail in snapshot:
                bones[name].head = fit(head)
                bones[name].tail = fit(tail)
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")


# ---------------------------------------------------------------------------
# 1. Head, Face, Ears, Thick Muscular Neck & Wraparound Tactical Sunglasses
# ---------------------------------------------------------------------------

# (z_m, half_width_m, front_y_neg_m, back_y_pos_m) traced from Rifleman turnaround + Front3Q
HEAD_PROFILE = (
    (1.862, 0.008, 0.010, 0.024),
    (1.855, 0.038, 0.044, 0.062),
    (1.842, 0.060, 0.072, 0.090),
    (1.822, 0.074, 0.092, 0.108),
    (1.798, 0.081, 0.102, 0.116),
    (1.775, 0.083, 0.105, 0.119),
    (1.755, 0.084, 0.106, 0.118),  # brow / supraorbital
    (1.738, 0.084, 0.104, 0.115),  # eyes / temples
    (1.716, 0.085, 0.105, 0.109),  # cheekbones / mid-nose
    (1.694, 0.082, 0.106, 0.102),  # philtrum / upper jaw
    (1.672, 0.078, 0.104, 0.096),  # mouth / gonial jaw
    (1.652, 0.073, 0.103, 0.092),  # strong square jaw
    (1.634, 0.065, 0.098, 0.091),  # broad firm chin
    (1.620, 0.066, 0.076, 0.092),  # smooth submental underside
    (1.602, 0.072, 0.064, 0.092),  # upper thick muscular bull-neck / nape
    (1.578, 0.078, 0.064, 0.094),  # mid thick muscular neck
    (1.550, 0.090, 0.069, 0.099),  # lower neck / traps flare
    (1.520, 0.114, 0.078, 0.105),  # trapezius slope into collar
    (1.488, 0.132, 0.086, 0.110),  # tucked cleanly inside undershirt
)


def head_surface_sample(z: float, a: float) -> tuple:
    """Evaluate 3D sculpted muscular bald head + neck position and 3-view reference UVs."""
    w, front, back = interpolate(HEAD_PROFILE, z)
    u, v = sin(a), cos(a)  # u = +X (left), v = -Y (front face) when v > 0

    # Square masculine jaw profile (fuller lateral cheek/jaw, tapering cleanly under chin)
    x = w * (abs(u) ** 0.90) * (1.0 if u >= 0.0 else -1.0)
    if 1.626 < z < 1.690 and v > 0.0:
        jaw_sq = exp(-((z - 1.654) / 0.024) ** 2)
        x *= 1.0 + 0.08 * jaw_sq * (1.0 - abs(u) ** 2) * v

    # Base front/back depth with superellipse fullness
    depth_f = front * (abs(v) ** 0.80) if v >= 0.0 else 0.0
    depth_b = back * (abs(v) ** 0.84) if v < 0.0 else 0.0
    y = -depth_f if v >= 0.0 else depth_b

    def bump(cx: float, cz: float, sx: float, sz: float) -> float:
        return exp(-((abs(x) - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)

    if v > 0.0:
        # Sculpted masculine facial anatomy (brow ridge, deep eye sockets, strong nose, lips, square chin)
        nose_bridge = 0.015 * bump(0.0, 1.734, 0.011, 0.024)
        nose_tip = 0.023 * bump(0.0, 1.714, 0.014, 0.012)
        nostrils = 0.008 * bump(0.015, 1.710, 0.008, 0.007)
        brow_ridge = 0.009 * bump(0.025, 1.760, 0.022, 0.008)
        glabella = -0.003 * bump(0.0, 1.756, 0.008, 0.007)
        eye_socket = -0.011 * bump(0.032, 1.741, 0.018, 0.011)
        cheekbone = 0.006 * bump(0.050, 1.716, 0.022, 0.015)
        upper_lip = 0.007 * bump(0.009, 1.686, 0.020, 0.0055)
        lip_part = -0.004 * bump(0.008, 1.680, 0.020, 0.0028)
        lower_lip = 0.0075 * bump(0.008, 1.673, 0.019, 0.006)
        chin_pad = 0.008 * bump(0.0, 1.641, 0.024, 0.014)
        y -= v * (
            nose_bridge + nose_tip + nostrils + brow_ridge + glabella
            + eye_socket + cheekbone + upper_lip + lip_part + lower_lip + chin_pad
        )
    else:
        # Muscular sternocleidomastoid / nape ridges and occipital curve
        occiput = 0.006 * bump(0.0, 1.715, 0.045, 0.032)
        nape_col = 0.006 * bump(0.028, 1.595, 0.022, 0.045)
        y += (-v) * (occiput + nape_col)

    # Sternocleidomastoid side neck muscle definition
    if 1.525 < z < 1.615:
        scm = 0.0045 * exp(-((abs(a) - 1.10) / 0.35) ** 2) * exp(-((z - 1.575) / 0.032) ** 2)
        x += (1.0 if u >= 0.0 else -1.0) * scm

    # Project reference UVs strictly inside pure skin bounds (zero collar bleed at neck & zero dark crown spot!)
    # Front3Q closeup: cx = 982, crown skin starts y=31, warm lower neck skin ends y=194 (above white/grey collar)
    f_row = 24.0 + (1.862 - max(z, 1.565)) / 0.00144
    f_row = clamp(f_row, 32.0, 194.0)
    f_x = 982.0 + clamp(x / 0.00148, -54.0, 54.0)
    uv_front = (f_x / 1376.0, 1.0 - f_row / 768.0)

    # Back ortho: cx = 1145.5, bald scalp starts y=34, pure nape skin ends y=111 (above dark jersey collar at y=116!)
    o_row = 26.0 + (1.860 - max(z, 1.555)) / 0.00251
    o_row = clamp(o_row, 34.0, 110.0)
    b_x = 1145.5 - clamp(x / 0.00265, -27.0, 27.0)
    uv_back = (b_x / 1376.0, 1.0 - o_row / 768.0)

    # Profile ortho: center ~694, pure skin ends at y=112 (strictly above jersey collar!)
    p_row = clamp(27.0 + (1.860 - max(z, 1.555)) / 0.00252, 34.0, 112.0)
    p_x = clamp(694.0 + y / 0.00268, 655.0, 728.0)
    uv_side = (p_x / 1376.0, 1.0 - p_row / 768.0)

    # Smooth angular blend weights: X blends front (0) -> back (1), Y blends in profile on sides
    w_back = smoothstep(0.18, -0.22, v)
    w_side = (1.0 - smoothstep(0.28, 0.72, abs(v))) * smoothstep(1.575, 1.635, z)
    return (x, y, z), uv_front, uv_back, uv_side, (w_back, w_side)


def build_head_and_ears(collection: bpy.types.Collection, head_mat: bpy.types.Material, skin_mat: bpy.types.Material) -> list:
    """Build sculpted bald head, muscular neck and realistic external ears."""
    zs = sorted(set([r[0] for r in HEAD_PROFILE] + [1.488 + i * (1.862 - 1.488) / 36.0 for i in range(37)]))
    segs = 48
    rings = []
    uv_f, uv_b, uv_s, uv_m = [], [], [], []
    for z in zs:
        ring = []
        for i in range(segs):
            a = 2.0 * pi * i / segs
            pos, f, b, s, m = head_surface_sample(z, a)
            ring.append(pos)
            uv_f.append(f)
            uv_b.append(b)
            uv_s.append(s)
            uv_m.append(m)
        rings.append(ring)

    head_ob = make_ring_shell(
        "Rostro | Fusilero",
        rings,
        head_mat,
        collection,
        smooth=True,
        uv_layers={"RF_Frente": uv_f, "RF_Espalda": uv_b, "RF_Perfil": uv_s, "RF_Mezcla": uv_m},
    )
    created = [head_ob]

    # Sculpted external anatomical ears (helix rim, recessed concha, lobe) tucked naturally on skull sides
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        ear_rings = []
        # Build curved ear shell from base embedded inside skull out to helix outer edge
        n_v = 14
        n_u = 16
        for j in range(n_v):
            tv = j / (n_v - 1)  # 0 = bottom lobe, 1 = top helix
            ang_ear = -0.45 * pi + tv * 1.15 * pi
            cz = 1.724 + 0.027 * sin(ang_ear)
            cy = 0.010 + 0.014 * (1.0 - cos(ang_ear)) * 0.65 - 0.008 * tv
            # Ear flares slightly outward at back helix, tucked forward at tragus
            ear_rad_y = 0.013 * sin(pi * clamp(tv, 0.05, 0.95)) ** 0.7
            ear_thick = 0.0075 * (0.65 + 0.35 * sin(pi * tv))
            ring = []
            for i in range(n_u):
                th = 2.0 * pi * i / n_u
                # Flat oval cross-section with slight concave outer concha depression
                lx = cos(th) * ear_thick
                ly = sin(th) * ear_rad_y
                concha = -0.0022 * max(0.0, cos(th)) * exp(-((tv - 0.45) / 0.25) ** 2) * exp(-((sin(th) + 0.1) / 0.55) ** 2)
                # Anchor smoothly into skull lateral surface (|x| ~ 0.080)
                x_base = 0.082 + 0.009 * sin(pi * tv) * (0.45 + 0.55 * max(0.0, sin(th)))
                wx = sgn * (x_base + lx + concha)
                wy = cy + ly
                wz = cz + 0.002 * sin(th)
                ring.append((wx, wy, wz))
            ear_rings.append(ring)
        ear_ob = make_ring_shell(f"Oreja.{side}", ear_rings, skin_mat, collection, smooth=True)
        created.append(ear_ob)

    return created


def build_wraparound_sunglasses(
    collection: bpy.types.Collection,
    head_ob: bpy.types.Object,
    frame_mat: bpy.types.Material,
    lens_mat: bpy.types.Material,
) -> list:
    """Build sleek curved wraparound tactical sunglasses conformed tightly to Rifleman's face."""
    created = []
    eye_z = 1.744

    # Helper to conform wrap curve closely around front of skull (elliptical wrap arc)
    def wrap_xy(x: float, extra_out: float = 0.0) -> tuple:
        # Elliptical curve matching Rifleman's brow & temple contour
        rx = 0.089 + extra_out
        ry = 0.114 + extra_out
        t = clamp(abs(x) / rx, 0.0, 0.995)
        y = -ry * math.sqrt(max(1e-4, 1.0 - t * t)) + 0.004
        return x, y

    # 1. Continuous curved top brow frame + nose bridge wrapping across both eyes
    brow_pts = []
    brow_rads = []
    n_b = 29
    for i in range(n_b):
        s = (i / (n_b - 1)) * 2.0 - 1.0  # -1 .. +1
        x = s * 0.085
        wx, wy = wrap_xy(x, extra_out=0.0055)
        # Slight aggressive dip at nose bridge and sporty arch over brows
        z = eye_z + 0.0135 - 0.0028 * exp(-(s / 0.16) ** 2) - 0.0025 * (s ** 4)
        brow_pts.append((wx, wy, z))
        brow_rads.append((0.0038, 0.0036 + 0.0014 * (abs(s) > 0.80)))
    created.append(make_lofted_tube("Gafas | barra frontal", brow_pts, brow_rads, frame_mat, collection, segments=10))

    # 2. Curved nose bridge saddle + subtle nose pads resting directly against the nasal bridge
    bridge_pts = []
    for i in range(9):
        s = (i / 8.0) * 2.0 - 1.0
        x = s * 0.014
        wx, wy = wrap_xy(x, extra_out=0.004)
        z = eye_z + 0.007 - 0.009 * (s * s)
        bridge_pts.append((wx, wy, z))
    created.append(make_lofted_tube("Gafas | puente nasal", bridge_pts, [(0.0034, 0.0030)] * 9, frame_mat, collection, segments=8))

    # 3. Left & Right sculpted wraparound frame rims + doubly-curved smoked tactical lenses
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        # Parametric sport-rectangular contour around each eye in local (u, v)
        rim_pts = []
        n_rim = 24
        for i in range(n_rim + 1):
            ang = 2.0 * pi * (i % n_rim) / n_rim
            cu, sv = cos(ang), sin(ang)
            # Sporty superellipse lens shape: wider horizontally, slightly angled brow & cheek taper
            lu = (abs(cu) ** 0.58) * (1.0 if cu >= 0 else -1.0)
            lv = (abs(sv) ** 0.62) * (1.0 if sv >= 0 else -1.0)
            x_c = sgn * (0.045 + 0.033 * lu)
            # Outer bottom sweeps subtly up like Oakley tactical frames
            z_c = eye_z + 0.0135 * lv + 0.0025 * lu * (1.0 if lv < 0 else 0.2)
            wx, wy = wrap_xy(x_c, extra_out=0.0048)
            rim_pts.append((wx, wy, z_c))
        created.append(make_lofted_tube(f"Gafas | marco.{side}", rim_pts, [(0.0029, 0.0029)] * len(rim_pts), frame_mat, collection, segments=8))

        # Doubly-curved watertight thin lens shell seated cleanly inside the rim
        lens_bm = bmesh.new()
        nx, nz = 10, 7
        front_grid = []
        back_grid = []
        for j in range(nz):
            tv = (j / (nz - 1)) * 2.0 - 1.0
            f_row, b_row = [], []
            for i in range(nx):
                tu = (i / (nx - 1)) * 2.0 - 1.0
                # Softly round corners to fit cleanly inside superellipse rim
                rad_sq = tu * tu + tv * tv
                sc = 1.0 if rad_sq <= 1.0 else 1.0 / math.sqrt(rad_sq)
                u_s = tu * (0.85 + 0.15 * sc)
                v_s = tv * (0.85 + 0.15 * sc)
                x_c = sgn * (0.045 + 0.032 * u_s)
                z_c = eye_z + 0.0128 * v_s + 0.0022 * u_s * (1.0 if v_s < 0 else 0.2)
                wx_f, wy_f = wrap_xy(x_c, extra_out=0.0056)
                wx_b, wy_b = wrap_xy(x_c, extra_out=0.0024)
                f_row.append(lens_bm.verts.new((wx_f, wy_f, z_c)))
                b_row.append(lens_bm.verts.new((wx_b, wy_b, z_c)))
            front_grid.append(f_row)
            back_grid.append(b_row)

        for j in range(nz - 1):
            for i in range(nx - 1):
                lens_bm.faces.new((front_grid[j][i], front_grid[j][i + 1], front_grid[j + 1][i + 1], front_grid[j + 1][i]))
                lens_bm.faces.new((back_grid[j][i], back_grid[j + 1][i], back_grid[j + 1][i + 1], back_grid[j][i + 1]))
        # Stitch outer border of lens
        for i in range(nx - 1):
            lens_bm.faces.new((front_grid[0][i], back_grid[0][i], back_grid[0][i + 1], front_grid[0][i + 1]))
            lens_bm.faces.new((front_grid[-1][i], front_grid[-1][i + 1], back_grid[-1][i + 1], back_grid[-1][i]))
        for j in range(nz - 1):
            lens_bm.faces.new((front_grid[j][0], front_grid[j + 1][0], back_grid[j + 1][0], back_grid[j][0]))
            lens_bm.faces.new((front_grid[j][-1], back_grid[j][-1], back_grid[j + 1][-1], front_grid[j + 1][-1]))
        created.append(create_closed_mesh(f"Gafas | lente.{side}", lens_bm, lens_mat, collection, smooth=True))

        # 4. Ergonomic sporty wraparound temples hugging skull right over the ear helix
        temple_pts = [
            (sgn * 0.080, -0.056, eye_z + 0.006),
            (sgn * 0.086, -0.036, eye_z + 0.007),
            (sgn * 0.088, -0.012, eye_z + 0.006),
            (sgn * 0.087, 0.010, eye_z + 0.003),
            (sgn * 0.084, 0.026, eye_z - 0.006),
            (sgn * 0.080, 0.034, eye_z - 0.018),
        ]
        # Sporty wider temple arm near hinge tapering cleanly behind the ear (matches profile reference)
        temple_rads = [
            (0.0032, 0.0074),
            (0.0028, 0.0068),
            (0.0026, 0.0052),
            (0.0025, 0.0040),
            (0.0024, 0.0034),
            (0.0022, 0.0028),
        ]
        created.append(
            make_lofted_tube(
                f"Gafas | patilla.{side}",
                temple_pts,
                temple_rads,
                frame_mat,
                collection,
                segments=8,
                up_hint=Vector((0.0, 0.0, 1.0)),
            )
        )

    return created


# ---------------------------------------------------------------------------
# 2. Bulky Athletic #12 Jersey, 3D V-Neck, White Undershirt & Seamless Sleeves
# ---------------------------------------------------------------------------

# (z_m, half_width_m, front_depth_m, back_depth_m) traced from Rifleman turnaround (broad, stocky build)
TORSO_PROFILE = (
    (1.552, 0.105, 0.082, 0.104),  # collar top around thick traps
    (1.532, 0.168, 0.106, 0.120),  # strong sloping muscular trapezius
    (1.505, 0.225, 0.130, 0.136),  # broad natural shoulder line
    (1.472, 0.246, 0.148, 0.146),  # wide deltoid-chest root
    (1.425, 0.242, 0.159, 0.153),  # upper barrel chest
    (1.365, 0.232, 0.164, 0.154),  # pec peak / wide lats
    (1.295, 0.220, 0.156, 0.148),  # lower chest / ribs
    (1.215, 0.212, 0.149, 0.142),  # solid muscular midsection
    (1.135, 0.208, 0.146, 0.139),  # upper waist above belt
    (1.072, 0.205, 0.144, 0.138),  # subtle tactical belt cinch
    (1.015, 0.218, 0.152, 0.150),  # loose jersey drape below belt
    (0.955, 0.226, 0.157, 0.158),  # mid hem skirt covering trouser pelvis cleanly
    (0.905, 0.228, 0.158, 0.160),  # jersey bottom hem (zero khaki poke-through!)
)


def torso_surface_point(z: float, a: float) -> tuple:
    """Evaluate bulky athletic jersey torso surface with sculpted folds and chest/back volume."""
    w, front, back = interpolate(TORSO_PROFILE, z)
    u, v = sin(a), cos(a)  # u = +X (left), v = -Y (front) when v > 0

    # Broad boxy athletic shoulder/chest cross-section
    x = w * (abs(u) ** 0.90) * (1.0 if u >= 0.0 else -1.0)
    # Sculpted chest pectorals & sternum valley
    pec = 0.012 * exp(-((abs(u) - 0.44) / 0.28) ** 2 - ((z - 1.375) / 0.068) ** 2)
    sternum = -0.005 * exp(-(u / 0.16) ** 2 - ((z - 1.38) / 0.085) ** 2)
    # Broad back trapezius/lats + subtle spine groove
    lats = 0.009 * exp(-((abs(u) - 0.52) / 0.30) ** 2 - ((z - 1.36) / 0.095) ** 2)
    spine_g = -0.005 * exp(-(u / 0.14) ** 2 - ((z - 1.28) / 0.14) ** 2)

    # Organic cloth creases around belt cinch and loose lower hem
    belt_gather = exp(-((z - 1.072) / 0.095) ** 2) * (0.0038 * sin(7.0 * a + 18.0 * z) + 0.0022 * cos(11.0 * a - 25.0 * z))
    hem_folds = (1.0 - smoothstep(0.905, 1.04, z)) * (0.0052 * sin(6.0 * a + 0.4) + 0.0028 * sin(10.0 * a - 12.0 * z))
    chest_crease = exp(-((z - 1.25) / 0.10) ** 2) * 0.0024 * sin(5.0 * a + 22.0 * z)
    folds = belt_gather + hem_folds + chest_crease

    # Subtle belt cinch indentation right at belt line (z = 1.072)
    cinch = -0.0045 * exp(-((z - 1.072) / 0.026) ** 2)

    if v >= 0.0:
        y = -(front + pec + sternum + folds + cinch) * (abs(v) ** 0.78)
    else:
        y = (back + lats + spine_g + folds + cinch) * (abs(v) ** 0.82)

    # Front sharp athletic V-neck recess revealing the crisp white crew-neck undershirt underneath
    if v > 0.35 and z > 1.448:
        v_t = clamp((z - 1.456) / 0.094)
        v_half = 0.092 * v_t
        if abs(x) < v_half + 0.008:
            in_v = smoothstep(v_half + 0.008, max(0.0, v_half - 0.006), abs(x)) * smoothstep(1.452, 1.464, z)
            y += 0.006 * in_v

    # Natural slight hem ripple
    z_out = z + 0.005 * sin(a * 4.0 + 0.3) * (1.0 - smoothstep(0.905, 0.99, z))
    return x, y, z_out


def build_jersey_and_undershirt(collection: bpy.types.Collection, mats: dict) -> tuple:
    """Build bulky #12 jersey torso, sharp 3D ribbed V-neck trim, and white crew-neck undershirt."""
    zs = sorted(set([r[0] for r in TORSO_PROFILE] + [0.905 + i * (1.552 - 0.905) / 38.0 for i in range(39)]))
    segs = 48
    rings = []
    for z in zs:
        rings.append([torso_surface_point(z, 2.0 * pi * i / segs) for i in range(segs)])

    torso_ob = make_ring_shell("Jersey | torso #12", rings, mats["jersey_front"], collection, smooth=True)
    torso_ob.data.materials.append(mats["jersey_back"])
    torso_ob.data.materials.append(mats["jersey_base"])

    # Planar front/back UV on RF_JerseyUV (crisp 2048px white V-neck undershirt is painted smoothly in jersey_front!)
    me = torso_ob.data
    uv = me.uv_layers.new(name="RF_JerseyUV")
    for poly in me.polygons:
        is_back = poly.normal.y > 0.0
        if abs(poly.normal.x) > 0.78:
            poly.material_index = 2  # charcoal jersey flanks
        elif is_back:
            poly.material_index = 1  # back #12
        else:
            poly.material_index = 0  # front #12 + crisp V-neck undershirt
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u_coord = (co.x / 0.44) + 0.5 if not is_back else (-co.x / 0.44) + 0.5
            v_coord = (co.z - 0.905) / (1.552 - 0.905)
            uv.data[li].uv = (clamp(u_coord), clamp(v_coord))

    # Sharp 3D Ribbed V-neck collar strictly framing the front V triangle + smooth rear collar
    v_pts = []
    v_rads = []
    # Trace V front from right neck (+0.092) down to crisp center V-apex (0, 1.456) up to left neck (-0.092), then around back
    n_front = 16
    for i in range(n_front + 1):
        s = (i / n_front) * 2.0 - 1.0  # -1 (right) -> 0 (V apex) -> +1 (left)
        x_v = s * 0.092
        z_v = 1.456 + abs(s) * 0.092
        # Approximate angle on front torso for exact surface ray/point
        a_v = atan2(x_v, 0.135)
        tx, ty, tz = torso_surface_point(z_v, a_v)
        v_pts.append(Vector((x_v, ty - 0.0055, z_v)))
        v_rads.append((0.0075, 0.0050))
    # Rear collar loop from left shoulder neck around back nape to right shoulder neck
    n_back = 18
    for i in range(1, n_back):
        t_b = i / n_back
        ang = 0.65 + t_b * (2.0 * pi - 1.30)  # wraps around rear pi
        tx, ty, tz = torso_surface_point(1.548, ang)
        out = Vector((sin(ang), -cos(ang), 0.2)).normalized()
        v_pts.append(Vector((tx, ty, tz)) + out * 0.0045)
        v_rads.append((0.0075, 0.0050))
    v_pts.append(v_pts[0])
    v_rads.append(v_rads[0])
    v_collar = make_lofted_tube("Jersey | cuello V", v_pts, v_rads, mats["jersey_base"], collection, segments=8)

    # Raised 3D White Crew-Neck Undershirt rim hugging the base of the muscular neck inside the V-neck!
    crew_pts = []
    n_cr = 32
    for i in range(n_cr + 1):
        a = 2.0 * pi * (i % n_cr) / n_cr
        u, v = sin(a), cos(a)
        # Only visible cleanly along front/side base of neck (tucks inside jersey rear collar)
        rx, ry_f, ry_b = 0.092, 0.075, 0.092
        z_cr = 1.548 - 0.016 * max(0.0, v) ** 1.6
        px = rx * u
        py = -ry_f * v if v >= 0 else ry_b * (-v)
        crew_pts.append(Vector((px, py, z_cr)))
    undershirt = make_lofted_tube("Camiseta | cuello blanco", crew_pts, [(0.0075, 0.0065)] * len(crew_pts), mats["camiseta_blanca"], collection, segments=8)

    return torso_ob, [torso_ob, v_collar, undershirt]


# ---------------------------------------------------------------------------
# 3. Seamless Sleeves, Thick Muscular Tattooed Arms & Broad Male Hands
# ---------------------------------------------------------------------------

def build_arms_sleeves_hands(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    mats: dict,
) -> list:
    """Build seamless athletic jersey sleeves, bulky tattooed arms, and broad bare hands."""
    created = []

    for side, sgn in (("L", 1.0), ("R", -1.0)):
        pref = "Left" if side == "L" else "Right"
        sh = rig.matrix_world @ rig.data.bones[pref + "UpperArm"].head_local
        el = rig.matrix_world @ rig.data.bones[pref + "LowerArm"].head_local
        wr = rig.matrix_world @ rig.data.bones[pref + "Hand"].head_local
        upper = el - sh
        fore = wr - el

        # Muscular bulky arm stations: t in [-0.24..0] deltoid root, [0..1] upper arm, [1..2.05] forearm->palm
        arm_stations = (
            (-0.24, 0.048, 0.062),
            (-0.12, 0.064, 0.078),
            (0.00, 0.072, 0.084),   # natural broad sloping deltoid (no football-pad bulge!)
            (0.18, 0.074, 0.084),
            (0.36, 0.070, 0.079),   # mid bicep
            (0.55, 0.068, 0.080),   # sleeve cuff / bicep belly
            (0.74, 0.064, 0.074),   # lower bicep
            (0.92, 0.054, 0.061),   # above elbow
            (1.02, 0.056, 0.058),   # elbow
            (1.22, 0.064, 0.060),   # massive brachioradialis / forearm peak
            (1.44, 0.056, 0.052),   # mid forearm
            (1.68, 0.044, 0.040),   # lower forearm
            (1.88, 0.036, 0.033),   # sturdy wrist (under watch on L)
            (2.04, 0.034, 0.029),   # overlaps cleanly inside palm base (zero wrist gap)
        )

        def eval_arm_point(t: float, a: float, is_sleeve: bool) -> Vector:
            w, d = interpolate(arm_stations, t)
            axis = upper.normalized().lerp(fore.normalized(), smoothstep(0.84, 1.16, t)).normalized()
            outside = Vector((-axis.z * sgn, 0.0, axis.x * sgn)).normalized()
            center = sh + upper * t if t <= 1.0 else el + fore * (t - 1.0)
            u, v = sin(a), cos(a)  # u=+1 top/outside shoulder, v=+1 front (-Y)

            if is_sleeve:
                # Smoothly slope deltoid root downward into torso trapezius so jersey drapes organically!
                root_t = 1.0 - smoothstep(-0.24, 0.22, t)
                w = w + 0.0115 - 0.014 * root_t * max(0.0, u)
                d = d + 0.0115
                cuff_flare = 0.0055 * smoothstep(0.30, 0.56, t)
                hem_roll = 0.0028 * exp(-((t - 0.555) / 0.018) ** 2)
                drape = 0.0028 * sin(4.0 * a + 10.0 * t) * smoothstep(0.08, 0.55, t)
                w += cuff_flare + hem_roll + drape
                d += cuff_flare + hem_roll + drape
                center = center + Vector((0.0, 0.0, -0.018 * root_t - 0.008 * smoothstep(-0.05, 0.52, t) * max(0.0, -u)))
                p = center + outside * (w * u) + Vector((0.0, -d * v, 0.0))
                if t < 0.05:
                    p.x -= sgn * 0.022 * (1.0 - smoothstep(-0.24, 0.05, t))
                return p
            else:
                # Muscular anatomical bicep, tricep and forearm flexor relief
                biceps = 0.011 * exp(-((t - 0.62) / 0.24) ** 2) * max(v, 0.0) ** 2
                triceps = 0.009 * exp(-((t - 0.52) / 0.28) ** 2) * min(v, 0.0) ** 2
                brachio = 0.008 * exp(-((t - 1.24) / 0.22) ** 2) * (max(u, 0.0) ** 2 + 0.6 * max(v, 0.0) ** 2)
                return center + outside * ((w + brachio) * u) + Vector((0.0, -(d + biceps + triceps) * v, 0.0))

        # A. Seamless Jersey Sleeve with shoulder #12 and weathered red/grey stripes
        # Seam starts at a = -pi/2 (underside/armpit), so u=0.50 is top shoulder ridge with zero wrap streak!
        sl_ts = [-0.24 + i * (0.575 - (-0.24)) / 20.0 for i in range(21)]
        sl_segs = 26
        sl_rings = []
        sl_ring_vs = []
        for t in sl_ts:
            ring = []
            sl_ring_vs.append(clamp((t - (-0.12)) / (0.575 - (-0.12))))
            for i in range(sl_segs):
                a = -0.5 * pi + 2.0 * pi * i / sl_segs
                ring.append(tuple(eval_arm_point(t, a, is_sleeve=True)))
            sl_rings.append(ring)
        sl_ob = make_ring_shell(
            f"Jersey | manga.{side}",
            sl_rings,
            mats[f"manga_{side}"],
            collection,
            smooth=True,
            cyl_uv=("RF_SleeveUV", sl_ring_vs),
        )
        created.append(sl_ob)

        # B. Muscular Tattooed Bare Arm (starts inside sleeve at t=0.40, overlaps palm at t=2.04)
        arm_ts = [0.40 + i * (2.04 - 0.40) / 30.0 for i in range(31)]
        arm_segs = 24
        arm_rings = []
        arm_ring_vs = []
        for t in arm_ts:
            ring = []
            arm_ring_vs.append(clamp((t - 0.48) / (1.96 - 0.48)))
            for i in range(arm_segs):
                a = -0.5 * pi + 2.0 * pi * i / arm_segs
                ring.append(tuple(eval_arm_point(t, a, is_sleeve=False)))
            arm_rings.append(ring)
        arm_ob = make_ring_shell(
            f"Brazo.{side}",
            arm_rings,
            mats[f"brazo_{side}"],
            collection,
            smooth=True,
            cyl_uv=("RF_ArmUV", arm_ring_vs),
        )
        created.append(arm_ob)

        # C. Broad Muscular Male Hand + 5 Sculpted Articulated Fingers (matching refit rig bones)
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
        half = span.length * 0.5
        palm_path = [wrist.lerp(knuckles, t) for t in (-0.25, -0.02, 0.22, 0.50, 0.78, 1.00, 1.12)]
        palm_sizes = (
            (0.034, 0.029),
            (0.036, 0.028),
            (0.040, 0.024),
            (half + 0.011, 0.020),
            (half + 0.013, 0.017),
            (half + 0.010, 0.014),
            (half + 0.002, 0.011),
        )
        created.append(
            make_lofted_tube(f"Palma.{side}", palm_path, palm_sizes, mats["piel"], collection, segments=20, up_hint=normal)
        )

        # Muscular thumb web pad (thenar eminence) bridging wrist to thumb proximal
        thumb_pad_pts = [
            wrist.lerp(chains["Thumb"][0], 0.15) + normal * (0.005 * sgn),
            wrist.lerp(chains["Thumb"][0], 0.60) + normal * (0.007 * sgn),
            chains["Thumb"][0].lerp(chains["Thumb"][1], 0.35),
        ]
        created.append(
            make_lofted_tube(
                f"Palma | tenar.{side}",
                thumb_pad_pts,
                [(0.019, 0.015), (0.020, 0.016), (0.014, 0.012)],
                mats["piel"],
                collection,
                segments=12,
                up_hint=normal,
            )
        )

        for finger, joints in chains.items():
            f_path = []
            f_radii = []
            r_base = {"Index": 0.0102, "Middle": 0.0105, "Ring": 0.0094, "Little": 0.0080, "Thumb": 0.0124}[finger]
            for j, (st, en) in enumerate(zip(joints, joints[1:])):
                for t_loc, fac in ((0.0, 1.02), (0.35, 0.90), (0.78, 0.85)):
                    f_path.append(st.lerp(en, t_loc))
                    r = r_base * fac * (1.0 - 0.12 * j)
                    f_radii.append((r, 0.90 * r))
            f_path.append(joints[-1])
            f_radii.append((r_base * 0.44, r_base * 0.38))
            created.append(
                make_lofted_tube(f"Dedo | {finger}.{side}", f_path, f_radii, mats["piel"], collection, segments=10, up_hint=normal)
            )

    return created


# ---------------------------------------------------------------------------
# 4. Sculpted Continuous Khaki Cargo Pants, Pockets, Olive Knee Pads & Straps
# ---------------------------------------------------------------------------

def _leg_center_and_radii(rig: bpy.types.Object, side: str, z: float) -> tuple:
    """Compute leg bone centerline and baggy khaki cargo pants radii at height z."""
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

    # Bulky baggy cargo trousers profile matching turnaround (wide thighs, soft bloused cuffs over tall boots)
    # (z, rx, ry)
    stations = (
        (0.205, 0.056, 0.068),  # tucked cleanly inside tall combat boot shaft (z=0.258)
        (0.238, 0.068, 0.077),  # soft gather into boot collar
        (0.262, 0.083, 0.088),  # natural bloused trouser cuff overhang
        (0.295, 0.089, 0.093),  # bloused shin cargo volume
        (0.350, 0.088, 0.093),  # lower calf
        (0.425, 0.085, 0.092),  # mid calf
        (0.515, 0.083, 0.091),  # lower knee
        (0.585, 0.088, 0.095),  # knee joint
        (0.670, 0.098, 0.104),  # lower thigh
        (0.770, 0.109, 0.116),  # bulky muscular cargo thigh
        (0.865, 0.115, 0.124),  # upper thigh at crotch junction
    )
    rx, ry = interpolate(stations, z)
    return c, rx, ry


def build_cargo_trousers_and_knees(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    mats: dict,
) -> tuple:
    """Build continuous watertight pelvis+legs cargo trousers, 3D cargo pockets, back pockets,
    and 3D olive knee reinforcements with dual rear retention straps.
    """
    bm = bmesh.new()

    # Pelvis rings (z = 1.075 down to 0.875): 48 verts per ring
    # Index 0 = front center (x=0, y<0), 1..23 = left side (x>0), 24 = back center (x=0, y>0), 25..47 = right side (x<0)
    pelvis_zs = [1.075, 1.035, 0.995, 0.955, 0.915, 0.880]
    n_pelv = 48
    pelv_rings = []

    for z in pelvis_zs:
        t_c = clamp((z - 0.880) / (1.075 - 0.880))
        # Keep hidden upper trouser pelvis tucked cleanly inside loose jersey hem (z >= 0.905)
        rx = 0.204 - 0.020 * t_c
        ry_f = 0.132 - 0.016 * t_c
        ry_b = 0.136 - 0.018 * t_c
        ring = []
        for i in range(n_pelv):
            a = 2.0 * pi * i / n_pelv  # 0=front, pi/2=left(+X), pi=back, 3pi/2=right(-X)
            u, v = sin(a), cos(a)
            x = rx * (abs(u) ** 0.88) * (1.0 if u >= 0 else -1.0)
            glute = 0.010 * exp(-((abs(u) - 0.42) / 0.30) ** 2) * (1.0 - t_c) if v < 0 else 0.0
            crease = 0.004 * sin(6.0 * a + 22.0 * z) * (1.0 - t_c)
            y = -(ry_f + crease) * (abs(v) ** 0.78) if v >= 0 else (ry_b + glute + crease) * (abs(v) ** 0.82)
            # Subtle crotch indentation at center front/back right at z = 0.880
            z_loc = z - 0.018 * (1.0 - t_c) * exp(-(abs(u) / 0.16) ** 2)
            ring.append(bm.verts.new((x, y, z_loc)))
        pelv_rings.append(ring)

    # Connect pelvis rings
    for r0, r1 in zip(pelv_rings, pelv_rings[1:]):
        for i in range(n_pelv):
            j = (i + 1) % n_pelv
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    # Cap top waist (inside jersey)
    top_c = bm.verts.new(sum((v.co for v in pelv_rings[0]), Vector()) / n_pelv)
    for i in range(n_pelv):
        j = (i + 1) % n_pelv
        bm.faces.new((pelv_rings[0][j], pelv_rings[0][i], top_c))

    # Build curved crotch bridge strip connecting front-center (idx 0) to back-center (idx 24)
    # 5 interior saddle verts split the 48-vert pelvis loop into TWO watertight 28-vert leg loops!
    bottom_ring = pelv_rings[-1]
    v_front = bottom_ring[0]
    v_back = bottom_ring[24]
    saddle = []
    n_sad = 3  # 3 intermediate points => 4 segments across crotch, giving 24 + 4 = 28 verts per leg loop
    for k in range(1, n_sad + 1):
        tk = k / (n_sad + 1)
        p = v_front.co.lerp(v_back.co, tk)
        p.x = 0.0
        p.z = 0.838 + 0.014 * ((tk - 0.5) * 2.0) ** 2
        saddle.append(bm.verts.new(p))

    # Left leg top loop (28 verts, CCW when viewed from above: 0 -> 1..23 -> 24 -> saddle reversed)
    left_top = [bottom_ring[i] for i in range(25)] + list(reversed(saddle))
    # Right leg top loop (28 verts, CCW: 24 -> 25..47 -> 0 -> saddle forward)
    right_top = [bottom_ring[i % n_pelv] for i in range(24, 49)] + list(saddle)

    # Extrude each leg smoothly down to z = 0.205 m (tucked cleanly inside tall combat boots)
    leg_zs = [
        0.840, 0.805, 0.768, 0.730, 0.692, 0.654, 0.618, 0.585, 0.555,
        0.525, 0.495, 0.460, 0.422, 0.382, 0.345, 0.315, 0.292, 0.274,
        0.258, 0.244, 0.230, 0.216, 0.205,
    ]

    for side, sgn, start_loop in (("L", 1.0, left_top), ("R", -1.0, right_top)):
        n_loop = len(start_loop)  # 28
        # Compute angles of start_loop around upper thigh center so leg rings align with zero twist!
        c0, _, _ = _leg_center_and_radii(rig, side, 0.855)
        loop_angles = [atan2(v.co.x - c0.x, -(v.co.y - c0.y)) for v in start_loop]

        prev_loop = start_loop
        for z in leg_zs:
            c, rx, ry = _leg_center_and_radii(rig, side, z)
            new_loop = []
            # Baggy cargo fabric folds: knee creases + generous blousing folds above combat boots
            knee_fold = exp(-((z - 0.575) / 0.085) ** 2)
            blouse_fold = exp(-((z - 0.295) / 0.068) ** 2)
            thigh_fold = exp(-((z - 0.745) / 0.095) ** 2)
            for idx_a, ang in enumerate(loop_angles):
                u, v = sin(ang), cos(ang)
                # Horizontal gathering wrinkles & diagonal cargo creases
                f_val = (
                    0.0055 * knee_fold * sin(58.0 * z + 2.0 * u - 1.2 * v)
                    + 0.0085 * blouse_fold * (0.45 + 0.55 * sin(64.0 * z + 2.8 * sin(ang) + 0.7 * sgn))
                    + 0.0042 * thigh_fold * sin(42.0 * z - 1.8 * v)
                )
                px = c.x + (rx + f_val) * u
                py = c.y - (ry + f_val) * v
                # Prevent inner thighs from crossing x=0 midline
                if sgn > 0:
                    px = max(0.006, px)
                else:
                    px = min(-0.006, px)
                # Subtle blousing sag hanging down around boot collar
                pz = z - 0.010 * blouse_fold * (0.5 + 0.5 * cos(ang * 2.0 + sgn))
                new_loop.append(bm.verts.new((px, py, pz)))

            for i in range(n_loop):
                j = (i + 1) % n_loop
                # Winding: check left vs right loop orientation; recalc_face_normals guarantees outward normals
                bm.faces.new((prev_loop[i], prev_loop[j], new_loop[j], new_loop[i]))
            prev_loop = new_loop

        # Cap bottom ankle cuff (inside boot shaft)
        bot_c = bm.verts.new(sum((v.co for v in prev_loop), Vector()) / n_loop)
        for i in range(n_loop):
            j = (i + 1) % n_loop
            bm.faces.new((prev_loop[i], prev_loop[j], bot_c))

    trousers_ob = create_closed_mesh("Pantalón | piernas cargo", bm, mats["pantalon_caqui"], collection, smooth=True)
    created = [trousers_ob]

    bpy.context.view_layer.update()
    inv_tr = trousers_ob.matrix_world.inverted()

    def trace_thigh(side_sgn: float, y: float, z: float) -> float:
        hit, loc, _, _ = trousers_ob.ray_cast(
            inv_tr @ Vector((side_sgn * 0.65, y, z)),
            inv_tr.to_3x3() @ Vector((-side_sgn, 0.0, 0.0)),
        )
        return (trousers_ob.matrix_world @ loc).x if hit else side_sgn * 0.235

    def trace_leg_radial(leg_c: Vector, ang: float, z: float, side_sgn: float) -> Vector:
        d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        # Keep ray origin strictly on this leg's side of x=0 so medial rays never hit the opposite knee!
        ray_dist = 0.145
        if d.x * side_sgn < -0.05:
            max_x_dist = max(0.095, (abs(leg_c.x) - 0.008) / abs(d.x))
            ray_dist = min(ray_dist, max_x_dist)
        origin = Vector((leg_c.x, leg_c.y, z)) + d * ray_dist
        hit, loc, _, _ = trousers_ob.ray_cast(inv_tr @ origin, inv_tr.to_3x3() @ (-d), distance=ray_dist)
        if hit:
            wloc = trousers_ob.matrix_world @ loc
            if wloc.x * side_sgn > 0.002 and (wloc - Vector((leg_c.x, leg_c.y, z))).length < 0.135:
                return wloc
        _, rx, ry = _leg_center_and_radii(rig, "L" if side_sgn > 0 else "R", z)
        return Vector((leg_c.x + rx * sin(ang), leg_c.y - ry * cos(ang), z))

    # 3D Sculpted Bellows Cargo Pockets & Top Flaps on both outer thighs (Firefighter standard+)
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        for label, z_top, z_bot, depth in (("bolsillo cargo", 0.855, 0.675, 0.025), ("solapa cargo", 0.870, 0.818, 0.033)):
            verts, faces = [], []
            for back in (False, True):
                for j in range(7):
                    vf = j / 6.0
                    for i in range(9):
                        uf = i / 4.0 - 1.0
                        y = 0.010 + uf * (0.062 - 0.006 * vf)
                        z = z_top + (z_bot - z_top) * vf + 0.010 * uf * uf * vf
                        lift = -0.008 if back else 0.003 + depth * (0.28 + 0.72 * (1.0 - uf * uf)) * (0.72 + 0.28 * sin(vf * pi))
                        if not back and label.startswith("bolsillo"):
                            # Center vertical cargo bellows pleat crease
                            lift -= 0.007 * exp(-((abs(uf) - 0.45) / 0.14) ** 2) * sin(vf * pi)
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
            created.append(create_closed_mesh(f"Pantalón | {label}.{side}", p_bm, mats["pantalon_caqui"], collection, smooth=True))

        # 3D Olive-Drab Reinforced Knee Panel (conformed smoothly around front/sides of knee)
        k_zs = [0.470, 0.495, 0.525, 0.558, 0.592, 0.625, 0.652]
        k_rings = []
        for idx_z, z in enumerate(k_zs):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z)
            # Taper width slightly at top and bottom of olive knee reinforcement
            t_edge = sin(pi * (idx_z + 0.35) / (len(k_zs) - 0.30))
            spread = 1.48 * (0.82 + 0.18 * t_edge)
            a_row = [spread * i / 7.0 for i in range(-7, 8)]
            outer_pts = []
            inner_pts = []
            for a in a_row:
                surf = trace_leg_radial(c_leg, a, z, sgn)
                out_dir = Vector((sin(a), -cos(a), 0.0)).normalized()
                # Subtle rounded knee pad thickness + edge bevel
                edge_t = 1.0 - (abs(a) / max(spread, 1e-4)) ** 4
                lift = 0.0036 + 0.0046 * edge_t * (0.45 + 0.55 * t_edge)
                outer_pts.append(tuple(surf + out_dir * lift))
                inner_pts.append(tuple(surf - out_dir * 0.0050))
            k_rings.append(outer_pts + list(reversed(inner_pts)))
        created.append(make_ring_shell(f"Pantalón | rodillera oliva.{side}", k_rings, mats["oliva_rodilla"], collection, smooth=True))

        # Two 3D Olive Horizontal Rear Knee Retention Straps (matching turnaround back & profile!)
        for strap_idx, z_mid in ((1, 0.602), (2, 0.506)):
            c_leg, _, _ = _leg_center_and_radii(rig, side, z_mid)
            s_pts = []
            n_st = 22
            # Wrap cleanly around the back of the knee from inner side around back (pi) to outer side
            for i in range(n_st):
                tf = i / (n_st - 1)
                ang = 1.25 + tf * (2.0 * pi - 2.50)  # wraps around rear half (pi)
                surf = trace_leg_radial(c_leg, ang, z_mid, sgn)
                out_dir = Vector((sin(ang), -cos(ang), 0.0)).normalized()
                s_pts.append(surf + out_dir * 0.0038)
            created.append(
                make_lofted_tube(
                    f"Pantalón | correa rodilla {strap_idx}.{side}",
                    s_pts,
                    [(0.0038, 0.0115)] * n_st,
                    mats["cincha_oliva"],
                    collection,
                    segments=8,
                    up_hint=Vector((0.0, 0.0, 1.0)),
                )
            )
            # Small outer-side strap keeper buckle (visible in profile reference)
            ang_b = sgn * 1.55
            surf_b = trace_leg_radial(c_leg, ang_b, z_mid, sgn)
            out_b = Vector((sin(ang_b), -cos(ang_b), 0.0)).normalized()
            created.append(
                make_beveled_box(
                    f"Pantalón | pasador rodilla {strap_idx}.{side}",
                    tuple(surf_b + out_b * 0.0055),
                    (0.010, 0.022, 0.026),
                    mats["polimero_negro"],
                    collection,
                    bevel_width=0.002,
                )
            )

    return trousers_ob, created


# ---------------------------------------------------------------------------
# 5. Tactical Belt, 2+2 Rifle Mag Pouches + Curved Mags, Ka-Bar Knife,
#    Steel Wallet Chain, Diver Wristwatch & Sculpted Lumbar Buttpack + Straps
# ---------------------------------------------------------------------------

def _torso_ray(torso_ob: bpy.types.Object, ang: float, z: float) -> Vector:
    inv = torso_ob.matrix_world.inverted()
    d = Vector((sin(ang), -cos(ang), 0.0)).normalized()
    origin = Vector((0.0, 0.0, z)) + d * 0.65
    hit, loc, _, _ = torso_ob.ray_cast(inv @ origin, inv.to_3x3() @ (-d))
    if hit:
        return torso_ob.matrix_world @ loc
    tx, ty, tz = torso_surface_point(z, ang)
    return Vector((tx, ty, tz))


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

    # Curved spine rising along +Z with authentic forward curve along -Y
    n_h = 9
    rings = []
    for j in range(n_h):
        t = j / (n_h - 1)
        lz = t * 0.125
        ly_curve = -0.014 * (t ** 1.8)
        hw = 0.0145  # magazine thickness (X)
        hd = 0.0305  # magazine chord depth (Y)
        # Cross-section with vertical strengthening ribs along both sides
        prof = [
            (-hw, -hd), (hw, -hd),
            (hw, -hd * 0.45), (hw + 0.0018, -hd * 0.35), (hw + 0.0018, -hd * 0.15), (hw, -hd * 0.05),
            (hw, hd * 0.25), (hw + 0.0018, hd * 0.35), (hw + 0.0018, hd * 0.55), (hw, hd * 0.65),
            (hw, hd), (-hw, hd),
            (-hw, hd * 0.65), (-hw - 0.0018, hd * 0.55), (-hw - 0.0018, hd * 0.35), (-hw, hd * 0.25),
            (-hw, -hd * 0.05), (-hw - 0.0018, -hd * 0.15), (-hw - 0.0018, -hd * 0.35), (-hw, -hd * 0.45),
        ]
        rings.append([tuple(xf @ Vector((px, py + ly_curve, lz))) for px, py in prof])
    mag_body = make_ring_shell(name, rings, mat_body, collection, smooth=False)

    # Flanged floorplate / top base (mags sit rounds-down in tactical pouches per Back3Q inset)
    top_pos = xf @ Vector((0.0, -0.014, 0.126))
    plate = make_beveled_box(
        name + " | base",
        tuple(top_pos),
        (0.034, 0.066, 0.010),
        mat_base,
        collection,
        rot_deg=(tilt_deg + 8.0, 0.0, yaw_deg),
        bevel_width=0.002,
        smooth=False,
    )
    return [mag_body, plate]


def build_tactical_gear(
    collection: bpy.types.Collection,
    rig: bpy.types.Object,
    torso_ob: bpy.types.Object,
    trousers_ob: bpy.types.Object,
    mats: dict,
) -> list:
    """Build tactical belt, 2+2 mag pouches, Ka-Bar knife, steel wallet chain, diver watch,
    and organic lumbar buttpack with surface-hugged diagonal stabilizer straps.
    """
    created = []
    belt_z = 1.072

    # 1. Surface-conformed Olive Tactical Belt + Quick-Release Polymer Buckle
    belt_rings = []
    segs = 48
    for z_off, rad_off in ((-0.028, 0.002), (-0.024, 0.0085), (0.024, 0.0085), (0.028, 0.002)):
        ring = []
        for i in range(segs):
            a = 2.0 * pi * i / segs
            surf = _torso_ray(torso_ob, a, belt_z + z_off)
            out = Vector((sin(a), -cos(a), 0.0)).normalized()
            ring.append(tuple(surf + out * rad_off))
        belt_rings.append(ring)
    # Build closed belt loop (torus-like cross-section: outer + inner wall embedded inside jersey)
    bm_belt = bmesh.new()
    belt_loops = []
    for z_off, rad_off in (
        (-0.027, -0.005), (-0.027, 0.0075), (-0.022, 0.0105),
        (0.022, 0.0105), (0.027, 0.0075), (0.027, -0.005),
    ):
        lp = []
        for i in range(segs):
            a = 2.0 * pi * i / segs
            surf = _torso_ray(torso_ob, a, belt_z + z_off)
            out = Vector((sin(a), -cos(a), 0.0)).normalized()
            lp.append(bm_belt.verts.new(surf + out * rad_off))
        belt_loops.append(lp)
    n_prof = len(belt_loops)
    for j in range(n_prof):
        l0 = belt_loops[j]
        l1 = belt_loops[(j + 1) % n_prof]
        for i in range(segs):
            ni = (i + 1) % segs
            bm_belt.faces.new((l0[i], l0[ni], l1[ni], l1[i]))
    created.append(create_closed_mesh("Cinturón | faja táctica", bm_belt, mats["cincha_oliva"], collection, smooth=True))

    # Detailed front quick-release buckle (body + side release ears + belt keepers)
    front_belt = _torso_ray(torso_ob, 0.0, belt_z)
    created.append(
        make_beveled_box(
            "Cinturón | hebilla cuerpo",
            (0.0, front_belt.y - 0.013, belt_z),
            (0.068, 0.020, 0.060),
            mats["polimero_negro"],
            collection,
            bevel_width=0.004,
            smooth=False,
        )
    )
    created.append(
        make_beveled_box(
            "Cinturón | hebilla puente",
            (0.0, front_belt.y - 0.020, belt_z),
            (0.026, 0.010, 0.044),
            mats["acero_oscuro"],
            collection,
            bevel_width=0.002,
            smooth=False,
        )
    )
    for k in (-1, 1):
        created.append(
            make_beveled_box(
                f"Cinturón | trabilla.{k}",
                (k * 0.052, front_belt.y - 0.010, belt_z),
                (0.016, 0.018, 0.064),
                mats["cincha_oliva"],
                collection,
                bevel_width=0.0025,
            )
        )

    # 2. Four 5.56mm Rifle Mag Pouches (2 Left + 2 Right front hips) with curved STANAG mags
    # Angles around front of belt: L1/L2 (+0.52, +0.92 rad), R1/R2 (-0.52, -0.92 rad)
    for tag, ang in (("L1", 0.50), ("L2", 0.88), ("R1", -0.50), ("R2", -0.88)):
        surf = _torso_ray(torso_ob, ang, belt_z)
        out = Vector((sin(ang), -cos(ang), 0.0)).normalized()
        center = surf + out * 0.022
        yaw = math.degrees(ang)
        # Main olive MOLLE pouch body
        created.append(
            make_beveled_box(
                f"Portacargador 556 | funda.{tag}",
                (center.x, center.y, belt_z - 0.012),
                (0.046, 0.040, 0.112),
                mats["nylon_oliva"],
                collection,
                rot_deg=(0.0, 0.0, yaw),
                bevel_width=0.006,
            )
        )
        # Two raised horizontal PALS/MOLLE webbing straps on pouch front
        for m_i, dz in ((1, -0.030), (2, 0.010)):
            p_pos = center + out * 0.004 + Vector((0.0, 0.0, dz))
            created.append(
                make_beveled_box(
                    f"Portacargador 556 | MOLLE {m_i}.{tag}",
                    tuple(p_pos),
                    (0.050, 0.040, 0.022),
                    mats["cincha_oliva"],
                    collection,
                    rot_deg=(0.0, 0.0, yaw),
                    bevel_width=0.0025,
                )
            )
        # Curved 5.56 STANAG rifle magazine sticking out the top at slight tactical angle
        mag_base = center + Vector((0.0, 0.0, 0.002))
        created.extend(
            build_curved_stanag_mag(
                f"Cargador 556 | cuerpo.{tag}",
                mag_base,
                yaw_deg=yaw + (90.0 if ang > 0 else -90.0),
                tilt_deg=5.0,
                mat_body=mats["cargador_metal"],
                mat_base=mats["polimero_negro"],
                collection=collection,
            )
        )

    # 3. Combat Knife in Olive Sheath on Right Hip (matches Back3Q bottom-right inset: Ka-Bar stacked grip!)
    ang_k = -1.52
    surf_k = _torso_ray(torso_ob, ang_k, belt_z)
    out_k = Vector((sin(ang_k), -cos(ang_k), 0.0)).normalized()
    kp = surf_k + out_k * 0.018
    # Contoured olive sheath tapering slightly to tip
    sheath_pts = [
        (kp.x, kp.y, belt_z - 0.165),
        (kp.x, kp.y, belt_z - 0.145),
        (kp.x, kp.y, belt_z - 0.050),
        (kp.x, kp.y, belt_z + 0.012),
    ]
    sheath_rads = [(0.008, 0.011), (0.013, 0.021), (0.015, 0.023), (0.015, 0.024)]
    created.append(make_lofted_tube("Cuchillo | funda.R", sheath_pts, sheath_rads, mats["nylon_oliva"], collection, segments=14))
    # Horizontal retention keeper loop on sheath
    created.append(
        make_beveled_box(
            "Cuchillo | trabilla.R",
            (kp.x, kp.y, belt_z - 0.012),
            (0.036, 0.050, 0.026),
            mats["cincha_oliva"],
            collection,
            bevel_width=0.003,
        )
    )
    # Dark steel oval crossguard
    created.append(
        make_beveled_box(
            "Cuchillo | guarda.R",
            (kp.x, kp.y, belt_z + 0.018),
            (0.024, 0.056, 0.010),
            mats["acero_oscuro"],
            collection,
            bevel_width=0.0025,
            smooth=False,
        )
    )
    # Sculpted stacked-washer Ka-Bar ribbed grip handle (real grooved profile!)
    grip_pts = []
    grip_rads = []
    for k in range(17):
        tk = k / 16.0
        z_g = belt_z + 0.022 + tk * 0.095
        barrel = 1.0 + 0.14 * sin(pi * tk)
        groove = 0.88 if (k % 2 == 1 and 1 <= k <= 15) else 1.04
        r_g = 0.0145 * barrel * groove
        grip_pts.append((kp.x, kp.y, z_g))
        grip_rads.append((r_g * 0.90, r_g * 1.12))
    created.append(make_lofted_tube("Cuchillo | empuñadura.R", grip_pts, grip_rads, mats["cuchillo_mango"], collection, segments=16))
    created.append(
        make_capped_cylinder(
            "Cuchillo | pomo.R",
            (kp.x, kp.y, belt_z + 0.123),
            radius=0.0165,
            depth=0.012,
            mat=mats["acero_oscuro"],
            collection=collection,
            verts=16,
            smooth=False,
        )
    )

    # 4. Steel Wallet Chain on Left Hip (overlapping linked steel loops hugging hip -> pocket, 0 floating!)
    # Trace catenary outside jersey hem / left thigh, with both anchor ends embedded inside torso/trousers
    chain_anchors = [
        (0.165, -0.115, 1.010),  # anchored inside front-left jersey/belt
        (0.198, -0.095, 0.960),
        (0.222, -0.055, 0.908),
        (0.232, -0.008, 0.882),
        (0.228, 0.038, 0.892),
        (0.214, 0.078, 0.928),
        (0.180, 0.105, 0.975),   # anchored inside rear-left hem/pocket
    ]
    # Sample dense smooth curve and place overlapping alternating steel chain links
    chain_bm = bmesh.new()
    n_links = 22
    pts_dense = []
    for k in range(n_links):
        t = k / (n_links - 1)
        seg_f = t * (len(chain_anchors) - 1)
        i0 = min(int(seg_f), len(chain_anchors) - 2)
        f = seg_f - i0
        p0 = Vector(chain_anchors[i0])
        p1 = Vector(chain_anchors[i0 + 1])
        pts_dense.append(p0.lerp(p1, f))

    for k in range(n_links - 1):
        p0, p1 = pts_dense[k], pts_dense[k + 1]
        mid = (p0 + p1) * 0.5
        tang = (p1 - p0).normalized()
        n1 = tang.cross(Vector((0.0, 0.0, 1.0)))
        if n1.length < 1e-4:
            n1 = tang.cross(Vector((1.0, 0.0, 0.0)))
        n1.normalize()
        n2 = tang.cross(n1).normalized()
        # Alternate link orientation by 90 deg for authentic metal chain silhouette
        major_ax, minor_ax = (n1, n2) if (k % 2 == 0) else (n2, n1)
        seg_len = (p1 - p0).length
        # Slightly oversized oval link rings overlapping neighbors cleanly
        a_rad = seg_len * 0.72
        b_rad = 0.0068
        wire_r = 0.0026
        n_ring, n_tube = 8, 5
        ring_verts = []
        for ir in range(n_ring):
            th = 2.0 * pi * ir / n_ring
            center_pt = mid + tang * (a_rad * cos(th)) + major_ax * (b_rad * sin(th))
            out_r = (tang * (cos(th) / a_rad) + major_ax * (sin(th) / b_rad)).normalized()
            tube_loop = []
            for it in range(n_tube):
                ph = 2.0 * pi * it / n_tube
                tube_loop.append(chain_bm.verts.new(center_pt + out_r * (wire_r * cos(ph)) + minor_ax * (wire_r * sin(ph))))
            ring_verts.append(tube_loop)
        for ir in range(n_ring):
            l0 = ring_verts[ir]
            l1 = ring_verts[(ir + 1) % n_ring]
            for it in range(n_tube):
                nit = (it + 1) % n_tube
                chain_bm.faces.new((l0[it], l0[nit], l1[nit], l1[it]))
    created.append(create_closed_mesh("Cadena | billetera acero.L", chain_bm, mats["acero_cepillado"], collection, smooth=True))

    # 5. Metallic Steel Diver Wristwatch snugly fitted around Left Wrist
    el_l = rig.matrix_world @ rig.data.bones["LeftLowerArm"].head_local
    wr_l = rig.matrix_world @ rig.data.bones["LeftHand"].head_local
    f_axis = (wr_l - el_l).normalized()
    w_center = el_l.lerp(wr_l, 0.89)
    # Build orthonormal wrist basis aligned with forearm axis
    w_up = Vector((-f_axis.z, 0.0, f_axis.x)).normalized()
    w_front = f_axis.cross(w_up).normalized()
    if w_front.y > 0:
        w_front = -w_front
    w_mat = Matrix((w_up, w_front, f_axis)).transposed().to_4x4()
    w_rot_deg = tuple(math.degrees(a) for a in w_mat.to_euler("XYZ"))

    # Segmented steel link bracelet hugging wrist (rx ~ 0.039, ry ~ 0.036)
    band_bm = bmesh.new()
    n_seg = 18
    band_loops = []
    for z_off, rad_scale in ((-0.011, 0.90), (-0.010, 1.04), (0.010, 1.04), (0.011, 0.90)):
        lp = []
        for i in range(n_seg):
            ang = 2.0 * pi * i / n_seg
            # Subtle scalloped link bumps around bracelet
            link_bump = 1.0 + 0.045 * (1.0 if i % 2 == 0 else -0.5)
            local_p = Vector((cos(ang) * 0.0405 * rad_scale * link_bump, sin(ang) * 0.0375 * rad_scale * link_bump, z_off))
            lp.append(band_bm.verts.new(w_center + (w_mat.to_3x3() @ local_p)))
        band_loops.append(lp)
    for j in range(len(band_loops)):
        l0 = band_loops[j]
        l1 = band_loops[(j + 1) % len(band_loops)]
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            band_bm.faces.new((l0[i], l0[ni], l1[ni], l1[i]))
    created.append(create_closed_mesh("Reloj | correa acero.L", band_bm, mats["acero_cepillado"], collection, smooth=True))

    # Watch case, dark diver bezel, glass dial & winding crown on outer/top face of left wrist
    dial_dir = (w_up * 0.82 + w_front * 0.57).normalized()
    case_pos = w_center + dial_dir * 0.037
    case_rot = dial_dir.to_track_quat("Z", "Y").to_euler("XYZ")
    case_deg = tuple(math.degrees(a) for a in case_rot)
    created.append(make_capped_cylinder("Reloj | caja acero.L", tuple(case_pos), 0.0215, 0.011, mats["acero_cepillado"], collection, rot_deg=case_deg, verts=22))
    created.append(make_capped_cylinder("Reloj | bisel.L", tuple(case_pos + dial_dir * 0.0045), 0.0195, 0.005, mats["acero_oscuro"], collection, rot_deg=case_deg, verts=22))
    created.append(make_capped_cylinder("Reloj | esfera.L", tuple(case_pos + dial_dir * 0.0062), 0.0155, 0.003, mats["lente_oscura"], collection, rot_deg=case_deg, verts=22))
    crown_pos = case_pos + f_axis * 0.021
    created.append(make_capped_cylinder("Reloj | corona.L", tuple(crown_pos), 0.0042, 0.006, mats["acero_cepillado"], collection, rot_deg=w_rot_deg, verts=12))

    # 6. Sculpted Organic Olive Lumbar Buttpack + Side Mini-Pouches + Straps + Diagonal Suspension Straps
    # Matches Rifleman_Back3Q_Gear.jpg top-right inset!
    back_surf = _torso_ray(torso_ob, pi, belt_z)
    pack_y0 = back_surf.y - 0.006  # embeds cleanly against lower back/belt
    pack_z0 = belt_z - 0.008

    # Organic puffy sculpted main bag body (pillowed horizontal stations with subtle fabric pleats)
    bag_zs = [-0.072, -0.062, -0.030, 0.008, 0.045, 0.068, 0.076]
    bag_rings = []
    for dz in bag_zs:
        tn = dz / 0.076
        bulge = math.sqrt(max(0.18, 1.0 - 0.68 * tn * tn))
        hw = 0.106 * (0.90 + 0.10 * bulge)
        depth = 0.098 * (0.78 + 0.22 * bulge)
        ring = []
        for i in range(28):
            a = 2.0 * pi * i / 28
            u, v = sin(a), cos(a)
            # Soft rectangular superellipse pillow with subtle vertical cloth gathering creases
            lx = hw * (abs(u) ** 0.60) * (1.0 if u >= 0 else -1.0)
            crease = 0.0035 * sin(5.0 * a) * bulge if v > 0.2 else 0.0
            ly = pack_y0 + depth * (0.5 + 0.5 * (abs(v) ** 0.60) * (1.0 if v >= 0 else -1.0)) + crease
            ring.append((lx, ly, pack_z0 + dz))
        bag_rings.append(ring)
    created.append(make_ring_shell("Mochila lumbar | cuerpo", bag_rings, mats["nylon_oliva"], collection, smooth=True))

    # Overlapping rounded top flap draping smoothly over the top and rear face of the buttpack
    flap_rings = []
    for k in range(7):
        tf = k / 6.0  # 0 = top back hinge, 1 = lower rear lip of flap
        ang_f = tf * 0.56 * pi
        cy = pack_y0 + 0.030 + 0.076 * sin(ang_f)
        cz = pack_z0 + 0.020 + 0.062 * cos(ang_f)
        hw = 0.108 - 0.006 * tf
        ring = []
        for s_side in (1.0, -1.0):
            for ix in range(9):
                ux = (ix / 4.0 - 1.0) * (1.0 if s_side > 0 else -1.0)
                px = ux * hw
                # Curve flap slightly inward on edges so it hugs the bag corners
                edge_c = 0.012 * (ux * ux)
                thick = 0.006 * s_side
                out_y = sin(ang_f) * thick - edge_c * (0.3 + 0.7 * sin(ang_f))
                out_z = cos(ang_f) * thick
                ring.append((px, cy + out_y, cz + out_z))
        flap_rings.append(ring)
    created.append(make_ring_shell("Mochila lumbar | tapa", flap_rings, mats["nylon_oliva"], collection, smooth=True))

    # Rectangular olive Velcro patch sitting cleanly proud on top flap (matches Back3Q top-right inset!)
    created.append(
        make_beveled_box(
            "Mochila lumbar | velcro",
            (0.0, pack_y0 + 0.097, pack_z0 + 0.060),
            (0.088, 0.012, 0.042),
            mats["velcro_oliva"],
            collection,
            rot_deg=(30.0, 0.0, 0.0),
            bevel_width=0.002,
        )
    )

    # Pleated side mini-pouches, twin vertical compression straps + black quick-release buckles
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        created.append(
            make_beveled_box(
                f"Mochila lumbar | bolsillo lateral.{side}",
                (sgn * 0.114, pack_y0 + 0.044, pack_z0 - 0.008),
                (0.038, 0.068, 0.104),
                mats["nylon_oliva"],
                collection,
                bevel_width=0.009,
            )
        )
        # Compression webbing strap wrapping cleanly over the flap and down the rear face
        st_pts = [
            (sgn * 0.058, pack_y0 + 0.010, pack_z0 + 0.072),
            (sgn * 0.058, pack_y0 + 0.078, pack_z0 + 0.078),
            (sgn * 0.058, pack_y0 + 0.106, pack_z0 + 0.042),
            (sgn * 0.058, pack_y0 + 0.107, pack_z0 - 0.015),
            (sgn * 0.058, pack_y0 + 0.098, pack_z0 - 0.066),
            (sgn * 0.058, pack_y0 + 0.045, pack_z0 - 0.074),
        ]
        created.append(
            make_lofted_tube(
                f"Mochila lumbar | correa compresión.{side}",
                st_pts,
                [(0.012, 0.004)] * len(st_pts),
                mats["cincha_oliva"],
                collection,
                segments=8,
                up_hint=Vector((1.0, 0.0, 0.0)),
            )
        )
        # Black quick-release buckle on each compression strap
        created.append(
            make_beveled_box(
                f"Mochila lumbar | hebilla.{side}",
                (sgn * 0.058, pack_y0 + 0.109, pack_z0 - 0.006),
                (0.030, 0.014, 0.036),
                mats["polimero_negro"],
                collection,
                bevel_width=0.003,
                smooth=False,
            )
        )

        # Diagonal olive stabilizer straps hugging jersey tightly from upper corners of buttpack
        # upward-outward to lower-rib sides (visible in Rifleman_Back3Q_Gear.jpg!)
        diag_pts = []
        n_d = 12
        for k in range(n_d):
            tk = k / (n_d - 1)
            # Angle sweeps smoothly from rear buttpack corner around toward side torso seam
            ang_d = pi - sgn * (0.48 + 0.92 * tk)
            z_d = (pack_z0 + 0.056) + 0.165 * tk
            surf_d = _torso_ray(torso_ob, ang_d, z_d)
            out_d = Vector((sin(ang_d), -cos(ang_d), 0.0)).normalized()
            # Embed both ends cleanly into buttpack and jersey side seam so straps never poke out
            if k == 0 or k == n_d - 1:
                lift = -0.008
            elif k == n_d - 2:
                lift = 0.001
            else:
                lift = 0.0040
            diag_pts.append(surf_d + out_d * lift)
        created.append(
            make_lofted_tube(
                f"Mochila lumbar | tensor lateral.{side}",
                diag_pts,
                [(0.0036, 0.0095)] * n_d,
                mats["cincha_oliva"],
                collection,
                segments=8,
                up_hint=Vector((0.0, 0.0, 1.0)),
            )
        )

    return created


# ---------------------------------------------------------------------------
# 6. Combine, Surface Contact Cleanup & Continuous 360-Degree Waist Skinning
# ---------------------------------------------------------------------------

def waist_torso_weights(z: float) -> dict:
    """Continuous 360-degree 3-bone waist gradient (Hips -> Spine -> Chest) with zero abrupt cuts.

    Shared identically across jersey torso, tactical belt, mag pouches, knife, buttpack,
    diagonal stabilizer straps and upper pelvis so crouching/running never pinches or floats gear.
    """
    w_hips = 1.0 - smoothstep(0.95, 1.20, z)
    w_chest = smoothstep(1.12, 1.38, z)
    w_spine = max(0.0, 1.0 - w_hips - w_chest)
    return {"Hips": w_hips, "Spine": w_spine, "Chest": w_chest}


def combine_parts(parts: list, collection: bpy.types.Collection, mesh_name: str) -> tuple:
    """Merge editable sculpted parts into one triangulated game mesh preserving source UV layers."""
    result = bmesh.new()
    slots = []
    part_tag = result.verts.layers.int.new("Part")
    uv_names = ("RF_Frente", "RF_Espalda", "RF_Perfil", "RF_Mezcla", "RF_JerseyUV", "RF_SleeveUV", "RF_ArmUV")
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


def skin_rifleman(body: bpy.types.Object, rig: bpy.types.Object, categories: list, parts: list):
    """Assign normalized <=4-influence Humanoid vertex weights with continuous 360-deg waist blend."""
    deform_bones = [b.name for b in rig.data.bones if b.use_deform]
    for bname in deform_bones:
        body.vertex_groups.new(name=bname)

    joints = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}
    belt_z = 1.072

    for vert, cat in zip(body.data.vertices, categories):
        part = parts[cat].name
        co = vert.co
        side = "Left" if part.endswith(".L") else "Right" if part.endswith(".R") else ("Left" if co.x >= 0.0 else "Right")
        weights = {}

        if part.startswith(("Gafas", "Oreja")):
            weights = {"Head": 1.0}
        elif part.startswith("Rostro"):
            w_h = smoothstep(1.575, 1.645, co.z)
            w_n = smoothstep(1.495, 1.565, co.z)
            weights = {"Head": w_h, "Neck": (1.0 - w_h) * w_n, "Chest": (1.0 - w_h) * (1.0 - w_n)}
        elif part.startswith(("Jersey | cuello", "Camiseta |")):
            w_n = smoothstep(1.485, 1.565, co.z)
            weights = {"Neck": 0.65 * w_n, "Chest": 1.0 - 0.65 * w_n}
        elif part.startswith("Jersey | torso"):
            # Continuous 360-degree Hips -> Spine -> Chest gradient, blending smoothly into shoulders & neck at top
            w_base = waist_torso_weights(co.z)
            if co.z > 1.34 and abs(co.x) > 0.145:
                s_side = "Left" if co.x >= 0.0 else "Right"
                t_sh = smoothstep(0.145, 0.235, abs(co.x)) * smoothstep(1.34, 1.47, co.z)
                w_sh = 0.52 * t_sh
                w_ua = 0.22 * t_sh * smoothstep(0.185, 0.245, abs(co.x))
                rem = max(0.0, 1.0 - w_sh - w_ua)
                weights = {k: v * rem for k, v in w_base.items()}
                weights[s_side + "Shoulder"] = w_sh
                if w_ua > 0.01:
                    weights[s_side + "UpperArm"] = w_ua
            elif co.z > 1.49:
                t_n = smoothstep(1.49, 1.565, co.z) * (1.0 - smoothstep(0.08, 0.16, abs(co.x)))
                weights = {"Neck": 0.55 * t_n, "Chest": 1.0 - 0.55 * t_n}
            else:
                weights = w_base
        elif part.startswith(("Cinturón", "Mochila lumbar | tensor")):
            # Belt and diagonal buttpack straps follow the exact same continuous waist gradient as the jersey!
            weights = waist_torso_weights(co.z)
        elif part.startswith(("Portacargador", "Cargador", "Cuchillo", "Mochila lumbar")):
            # Rigid belt-mounted pouches/buttpack stay anchored to the exact waist gradient at blended belt height
            z_eff = 0.30 * co.z + 0.70 * belt_z
            weights = waist_torso_weights(z_eff)
        elif part.startswith("Cadena"):
            # Wallet chain bridges smoothly from left belt/hips into left upper thigh
            w_leg = smoothstep(0.995, 0.895, co.z)
            w_t = waist_torso_weights(max(co.z, 0.96))
            weights = {
                "LeftUpperLeg": 0.65 * w_leg,
                "Hips": (1.0 - 0.65 * w_leg) * (0.75 + 0.25 * w_t["Hips"]),
                "Spine": (1.0 - 0.65 * w_leg) * 0.25 * w_t["Spine"],
            }
        elif part.startswith("Reloj"):
            # Rigid wristwatch rides cleanly on distal left forearm with slight wrist transition
            weights = {"LeftLowerArm": 0.86, "LeftHand": 0.14}
        elif part.startswith(("Jersey | manga", "Brazo.", "Palma")):
            sh, el, wr = [joints[side + k] for k in ("UpperArm", "LowerArm", "Hand")]
            upper = (el - sh).normalized()
            lower = (wr - el).normalized()
            t_sh = 1.0 - smoothstep(-0.065, 0.065, (co - sh).dot(upper))
            t_chest = 1.0 - smoothstep(-0.090, 0.010, (co - sh).dot(upper))
            t_el = smoothstep(-0.058, 0.058, (co - el).dot(upper))
            t_wr = smoothstep(-0.030, 0.020, (co - wr).dot(lower))
            w_ch = 0.45 * t_chest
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
            toe = 1.0 - smoothstep(-0.128, -0.068, co.y)
            shin = smoothstep(0.125, 0.235, co.z) * 0.88
            weights = {
                side + "Toes": toe,
                side + "LowerLeg": shin,
                side + "Foot": max(0.0, 1.0 - toe - shin),
            }
        elif part.startswith("Pantalón"):
            # Continuous pelvis/thigh/knee/shin weighting shared by trousers, pockets, olive knee pads & rear straps
            s_leg = "Left" if co.x >= 0.0 else "Right"
            w_hip = smoothstep(0.845, 1.015, co.z)
            # Blend upper pelvis above z=0.96 gently into waist_torso_weights so waist inside jersey never shears
            w_wt = waist_torso_weights(co.z)
            w_shin = 1.0 - smoothstep(0.515, 0.675, co.z)
            w_thigh = max(0.0, 1.0 - w_hip - w_shin)
            weights = {
                "Hips": w_hip * (w_wt["Hips"] if co.z > 0.96 else 1.0),
                "Spine": w_hip * (w_wt["Spine"] if co.z > 0.96 else 0.0),
                s_leg + "UpperLeg": w_thigh,
                s_leg + "LowerLeg": w_shin,
            }
            # Cross-fade smoothly across x=0 crotch midline so inner pelvis deforms cleanly
            if 0.80 < co.z < 0.96 and abs(co.x) < 0.045:
                opp = "Right" if s_leg == "Left" else "Left"
                cf = 0.5 * (1.0 - smoothstep(0.0, 0.045, abs(co.x)))
                t_val = weights[s_leg + "UpperLeg"]
                weights[s_leg + "UpperLeg"] = t_val * (1.0 - cf)
                weights[opp + "UpperLeg"] = t_val * cf
        else:
            weights = waist_torso_weights(co.z)

        # Clean to top <= 4 influences, drop negligible weights < 0.01, normalize to 1.0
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
# 7. Studio Multi-Angle & Stress-Pose Review Renders (Cycles CPU)
# ---------------------------------------------------------------------------

def render_review_suite(body: bpy.types.Object, rig: bpy.types.Object, out_dir: Path, samples: int = 24):
    """Render front, profile, back, face/glasses closeup, nape/profile closeup, boots closeup,
    gear back closeup, arms-down pose, and deep tactical crouch (front & back 3/4).
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    studio = bpy.data.scenes.new("Revisión Fusilero")
    studio.collection.objects.link(body)
    studio.collection.objects.link(rig)

    studio.world = bpy.data.worlds.new("Estudio Fusilero")
    if studio.world.node_tree:
        wnt = studio.world.node_tree
        wbg = next((n for n in wnt.nodes if n.type == "BACKGROUND"), None)
        if wbg:
            wbg.inputs["Color"].default_value = (0.10, 0.105, 0.115, 1.0)
            wbg.inputs["Strength"].default_value = 0.75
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
        ((-2.2, -3.2, 3.2), 340.0, 2.2, (1.0, 0.98, 0.95)),
        ((2.5, -2.0, 2.2), 210.0, 2.6, (0.90, 0.94, 1.0)),
        ((0.4, 3.0, 2.8), 320.0, 2.0, (0.96, 0.98, 1.0)),
        ((0.0, -2.5, 0.45), 110.0, 2.0, (1.0, 0.99, 0.97)),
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

    # Rest-pose turnaround & closeups
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()

    shoot("frente.png", (0.0, 0.0, 0.94), (0.0, -3.0, 0.04), 2.05, 768, 960)
    shoot("perfil.png", (0.0, 0.0, 0.94), (-3.0, 0.0, 0.04), 2.05, 768, 960)
    shoot("espalda.png", (0.0, 0.0, 0.94), (0.0, 3.0, 0.04), 2.05, 768, 960)
    shoot("rostro-gafas.png", (0.0, -0.02, 1.66), (0.38, -1.6, 0.08), 0.56, 768, 768)
    shoot("nuca-perfil.png", (0.0, 0.02, 1.66), (-1.45, 0.85, 0.08), 0.56, 768, 768)
    shoot("equipo-espalda.png", (0.0, 0.04, 1.15), (-0.75, 1.8, 0.12), 0.88, 768, 768)
    shoot("botas-frente.png", (0.0, -0.04, 0.17), (0.42, -1.5, 0.16), 0.58, 768, 640)
    shoot("botas-perfil-suela.png", (0.184, -0.04, 0.13), (1.35, -0.35, -0.25), 0.42, 768, 640)

    # Pose tests: arms down & deep tactical crouch (verify 360-deg waist weights & zero floating gear!)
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

    # 2. Deep tactical crouch (checking abdomen, lumbar back, buttpack, diagonal straps & knee pads!)
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    # Slight realistic forward torso crouch bend distributed smoothly over Spine & Chest
    for bname, deg_x in (("Spine", 16.0), ("Chest", 14.0), ("Neck", -14.0), ("Head", -12.0)):
        pb = rig.pose.bones[bname]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = Euler((math.radians(deg_x), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.update()
    # Tactical one-knee-low crouch stance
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

    # Load existing Rifleman.blend solely to extract the canonical 52-bone Unity Humanoid Rifleman_Rig
    bpy.ops.wm.open_mainfile(filepath=str(RIG_SOURCE_BLEND))
    rig = bpy.data.objects["Rifleman_Rig"]
    rig.data.pose_position = "REST"
    if rig.animation_data:
        rig.animation_data_clear()
    rig.location = (0.0, 0.0, 0.0)
    rig.rotation_euler = (0.0, 0.0, 0.0)
    rig.scale = (1.0, 1.0, 1.0)

    # Clear all previous objects except Rifleman_Rig so we sculpt 100% clean from scratch
    scene = bpy.context.scene
    if rig.name not in scene.collection.objects:
        scene.collection.objects.link(rig)
    for ob in list(bpy.data.objects):
        if ob != rig:
            bpy.data.objects.remove(ob, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)

    # Create organized studio collections
    scene.name = "Fusilero | Escultura"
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

    # Widen workman hands on Rifleman_Rig once (idempotent)
    refit_hand_bones(rig)
    bpy.context.view_layer.update()

    # Link reference sheets as packed empties in 01 Referencias (hidden in render)
    for idx, (label, path, loc) in enumerate((
        ("Ref | Turnaround Ortho", REF_ORTHO, (2.2, 0.8, 0.94)),
        ("Ref | Front3Q Detail", REF_FRONT3Q, (2.2, 2.2, 0.94)),
        ("Ref | Back3Q Gear", REF_BACK3Q, (2.2, 3.6, 0.94)),
    )):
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
    head_parts = build_head_and_ears(col_body, mats["rostro"], mats["piel"])
    head_ob = head_parts[0]
    glasses_parts = build_wraparound_sunglasses(col_gear, head_ob, mats["gafas_marco"], mats["lente_oscura"])
    torso_ob, jersey_parts = build_jersey_and_undershirt(col_body, mats)
    arm_parts = build_arms_sleeves_hands(col_body, rig, mats)
    trousers_ob, trouser_parts = build_cargo_trousers_and_knees(col_body, rig, mats)

    boot_parts = []
    for side, foot_bone in (("L", "LeftFoot"), ("R", "RightFoot")):
        pivot = rig.matrix_world @ rig.data.bones[foot_bone].head_local
        boot_parts.extend(
            build_combat_boot(
                col_body,
                side,
                pivot.x,
                mats["bota_cuero"],
                mats["bota_cordura"],
                mats["bota_suela"],
                mats["bota_cordones"],
                mats["bota_ojales"],
            )
        )

    gear_parts = build_tactical_gear(col_gear, rig, torso_ob, trousers_ob, mats)
    bpy.context.view_layer.update()

    all_parts = [o for col in (col_body, col_gear) for o in col.objects if o.type in {"MESH", "CURVE"}]
    body, categories = combine_parts(all_parts, col_game, "Rifleman_Body")
    skin_rifleman(body, rig, categories, all_parts)

    col_body.hide_viewport = True
    col_body.hide_render = True
    col_gear.hide_viewport = True
    col_gear.hide_render = True

    if not skip_renders:
        render_review_suite(body, rig, review_dir, samples=20)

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
