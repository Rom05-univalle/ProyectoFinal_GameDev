"""Build the playable Rifleman (Fusilero) character in Blender 5.2+ and export for Unity.

Reads the editable base anatomy/rig structure from ArtSource/Characters/Ugeer/Ugeer_Medic.blend
without modifying it, reshapes proportions to a stocky, broad-shouldered muscular male rifleman
(~1.86 m standing height, broader torso/shoulders/arms than Grenadier), replaces the nape mesh
with a clean anatomical muscular neck (per 4eeb5d5), models all Rifleman-specific 3D body and
equipment pieces matching ArtSource/Characters/Rifleman/References/:
  - Smooth bald head, light goatee stubble, dark wrap-around rectangular tactical sunglasses
  - Weathered charcoal-black #12 athletic jersey with faded crimson/off-white sleeve stripes
    and shoulder numbers over a white crew-neck undershirt (crisp procedural/bitmap graphics
    baked into 2048x2048 PBR maps)
  - Massive bare muscular forearms with Polynesian/tribal black-ink sleeve tattoos, bare hands,
    and heavy brushed steel wristwatch on left wrist
  - Tactical gun belt with 4 olive-charcoal 5.56mm rifle magazine pouches & curved magazines,
    sheathed combat knife on right hip, compact steel wallet chain on left hip
  - Compact low-profile olive-charcoal lumbar field ammunition pack on the lower back (leaving
    upper shoulders and #12 unobstructed for over-the-shoulder aiming)
  - Khaki/olive-tan cargo pants with dark olive knee reinforcements/straps and dark combat boots

Supports `--silhouette-only` to render pre-bake silhouette and extreme-pose review sheets before
full 2048x2048 Cycles PBR baking, QA, and FBX export.
"""
from pathlib import Path
import argparse
import json
import math
import shutil
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[2]
UGEER_BLEND = ROOT / "ArtSource/Characters/Ugeer/Ugeer_Medic.blend"
RIFLEMAN_DIR = ROOT / "ArtSource/Characters/Rifleman"
RIFLEMAN_BLEND = RIFLEMAN_DIR / "Rifleman.blend"
EXPORT_FBX = ROOT / "ArtSource/Exports/Rifleman.fbx"
UNITY_CHAR_DIR = ROOT / "Game/Assets/_Project/Art/Characters/Rifleman"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/ART-RF-01"

KZ = 1.072  # ~1.855 m rig height, ~1.87 m standing height


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if abs(edge1 - edge0) < 1e-9:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def reshape_point(co: Vector, is_bone: bool = False) -> Vector:
    """Map Ugeer rest-space coordinates to stocky, muscular male Rifleman proportions."""
    x, y, z = float(co.x), float(co.y), float(co.z)
    ax = abs(x)
    sgn = 1.0 if x >= 0.0 else -1.0

    arm_t = smoothstep(0.155, 0.215, ax) * smoothstep(0.86, 0.96, z) * (1.0 - smoothstep(1.43, 1.49, z))
    sole_blend = smoothstep(0.005, 0.045, z)
    new_z = z * (1.0 + (KZ - 1.0) * sole_blend)

    leg_w = 1.0 - smoothstep(0.86, 0.96, z)
    waist_w = smoothstep(0.88, 1.02, z) * (1.0 - smoothstep(1.16, 1.28, z))
    chest_w = smoothstep(1.10, 1.24, z) * (1.0 - smoothstep(1.40, 1.47, z))
    neck_w = smoothstep(1.38, 1.44, z) * (1.0 - smoothstep(1.50, 1.54, z))
    head_w = smoothstep(1.49, 1.54, z)
    boot_damp = smoothstep(0.05, 0.18, z)

    sx_core = (
        1.0
        + (0.10 + 0.09 * boot_damp) * leg_w
        + 0.27 * waist_w
        + 0.24 * chest_w
        + 0.28 * neck_w
        + 0.070 * head_w
    )
    sy_core = (
        1.0
        + (0.10 + 0.08 * boot_damp) * leg_w
        + 0.24 * waist_w
        + 0.22 * chest_w
        + 0.24 * neck_w
        + 0.068 * head_w
    )

    core_x = x * sx_core
    core_y = y * sy_core
    core_z = new_z

    if head_w > 0.01 and not is_bone:
        jaw_t = smoothstep(1.49, 1.54, z) * (1.0 - smoothstep(1.57, 1.63, z))
        brow_t = smoothstep(1.61, 1.635, z) * (1.0 - smoothstep(1.65, 1.675, z))
        crown_t = smoothstep(1.65, 1.72, z)
        core_x *= 1.0 + 0.13 * jaw_t - 0.02 * crown_t
        if y < -0.02:
            core_y -= 0.0065 * jaw_t + 0.0045 * brow_t

    if arm_t <= 1e-5:
        return Vector((core_x, core_y, core_z))

    sh_old = Vector((0.169 * sgn, 0.004, 1.385))
    sh_new = Vector((0.169 * 1.205 * sgn, 0.004, 1.385 * KZ))
    arm_dir = Vector((0.314 * sgn, -0.008, -0.350)).normalized()
    rel = Vector((x, y, z)) - sh_old
    along = rel.dot(arm_dir)
    perp = rel - along * arm_dir

    hand_t = smoothstep(0.455, 0.495, ax)
    thick_scale = 1.12 if is_bone else (1.28 * (1.0 - hand_t) + 1.13 * hand_t)
    along_scale = 1.068

    arm_pos = sh_new + arm_dir * (along * along_scale) + perp * thick_scale
    return Vector((
        core_x * (1.0 - arm_t) + arm_pos.x * arm_t,
        core_y * (1.0 - arm_t) + arm_pos.y * arm_t,
        core_z * (1.0 - arm_t) + arm_pos.z * arm_t,
    ))


def make_procedural_material(
    name: str,
    base_rgb: tuple,
    roughness: float,
    metallic: float = 0.0,
    noise_scale: float = 32.0,
    bump_strength: float = 0.15,
    color_var: float = 0.12,
    wave_scale: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    geom = nt.nodes.new("ShaderNodeNewGeometry")

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.68

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c0 = [max(0.0, c * (1.0 - color_var)) for c in base_rgb]
    c1 = [min(1.0, c * (1.0 + color_var)) for c in base_rgb]
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = (*c0, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*c1, 1.0)

    mrange = nt.nodes.new("ShaderNodeMapRange")
    mrange.inputs["To Min"].default_value = max(0.04, roughness - 0.08)
    mrange.inputs["To Max"].default_value = min(0.98, roughness + 0.08)

    micro = nt.nodes.new("ShaderNodeTexNoise")
    micro.inputs["Scale"].default_value = 450.0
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
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = wave_scale
        wave.inputs["Distortion"].default_value = 1.6
        math_add = nt.nodes.new("ShaderNodeMath")
        math_add.operation = "MULTIPLY_ADD"
        math_add.inputs[1].default_value = 0.45
        nt.links.new(geom.outputs["Position"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], math_add.inputs[0])
        nt.links.new(micro.outputs["Fac"], math_add.inputs[2])
        nt.links.new(math_add.outputs["Value"], bump.inputs["Height"])
    else:
        nt.links.new(micro.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def generate_jersey_12_image(name: str = "T_Rifleman_Jersey12_Src", res: int = 1024, include_vneck: bool = True) -> bpy.types.Image:
    """Paint crisp weathered #12 football jersey front/back graphics with crimson outline."""
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)

    # Grid coordinates u in [0, 1] left-to-right, v in [0, 1] bottom-to-top
    ys = np.linspace(0.0, 1.0, res, dtype=np.float32)[:, None]
    xs = np.linspace(0.0, 1.0, res, dtype=np.float32)[None, :]

    # Base weathered dark charcoal fabric (rich dark matte athletic jersey matching reference)
    rng = np.random.default_rng(1204)
    grain = rng.normal(0.0, 0.010, (res, res)).astype(np.float32)
    wear = (
        0.5
        + 0.25 * np.sin(xs * 19.0 + ys * 7.0) * np.cos(ys * 15.0 - xs * 11.0)
        + 0.25 * np.sin(xs * 43.0 - ys * 31.0)
    )
    wear = np.clip(wear, 0.0, 1.0)

    img_r = np.full((res, res), 0.105, dtype=np.float32) + 0.025 * wear + grain * 0.35
    img_g = np.full((res, res), 0.107, dtype=np.float32) + 0.024 * wear + grain * 0.35
    img_b = np.full((res, res), 0.112, dtype=np.float32) + 0.022 * wear + grain * 0.35

    # Athletic mesh seam lines (horizontal yoke line near top)
    yoke = np.abs(ys[:, 0] - 0.80) < 0.004
    img_r[yoke, :] *= 0.75
    img_g[yoke, :] *= 0.75
    img_b[yoke, :] *= 0.75

    # Crisp V-neck white cotton undershirt + charcoal ribbed V-collar (front only)
    if include_vneck:
        v_neck_t = np.clip((ys - 0.855) / 0.145, 0.0, 1.0)
        v_half_w = 0.145 * v_neck_t
        v_collar_outer = (ys >= 0.835) & (np.abs(xs - 0.5) <= v_half_w + 0.022)
        v_undershirt = (ys >= 0.858) & (np.abs(xs - 0.5) <= v_half_w)
        collar_rib = v_collar_outer & (~v_undershirt)
        img_r[collar_rib] = 0.075 + 0.015 * wear[collar_rib]
        img_g[collar_rib] = 0.077 + 0.015 * wear[collar_rib]
        img_b[collar_rib] = 0.082 + 0.015 * wear[collar_rib]
        img_r[v_undershirt] = 0.82 - 0.04 * wear[v_undershirt] + grain[v_undershirt] * 0.3
        img_g[v_undershirt] = 0.81 - 0.04 * wear[v_undershirt] + grain[v_undershirt] * 0.3
        img_b[v_undershirt] = 0.78 - 0.04 * wear[v_undershirt] + grain[v_undershirt] * 0.3

    # Build bold athletic block "12" mask centered in u=[0.20, 0.80], v=[0.30, 0.74]
    def rect_mask(x0, x1, y0, y1):
        return (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)

    def make_12_mask(pad: float = 0.0):
        # Digit "1" in u=[0.24, 0.45], v=[0.34, 0.73]
        m1 = (
            rect_mask(0.32 - pad, 0.405 + pad, 0.34 - pad, 0.73 + pad)  # stem
            | rect_mask(0.255 - pad, 0.405 + pad, 0.655 - pad, 0.73 + pad)  # top serif
            | rect_mask(0.255 - pad, 0.455 + pad, 0.34 - pad, 0.405 + pad)  # bottom base
        )
        # Digit "2" in u=[0.52, 0.76], v=[0.34, 0.73]
        m2 = (
            rect_mask(0.525 - pad, 0.755 + pad, 0.662 - pad, 0.73 + pad)  # top bar
            | rect_mask(0.675 - pad, 0.755 + pad, 0.515 - pad, 0.73 + pad)  # upper right stem
            | rect_mask(0.525 - pad, 0.605 + pad, 0.605 - pad, 0.73 + pad)  # top left serif drop
            | rect_mask(0.525 - pad, 0.755 + pad, 0.505 - pad, 0.572 + pad)  # middle bar
            | rect_mask(0.525 - pad, 0.605 + pad, 0.34 - pad, 0.572 + pad)  # lower left stem
            | rect_mask(0.525 - pad, 0.755 + pad, 0.34 - pad, 0.405 + pad)  # bottom bar
            | rect_mask(0.685 - pad, 0.755 + pad, 0.34 - pad, 0.440 + pad)  # bottom right kick
        )
        return m1 | m2

    outline_mask = make_12_mask(pad=0.013)
    fill_mask = make_12_mask(pad=0.0)

    # Subtle weathered fabric scuffs/streaks (soft wear, no polka dots)
    streak = 0.5 + 0.5 * np.sin(xs * 140.0 + ys * 12.0) * np.cos(ys * 18.0 + xs * 9.0)
    scuff = np.clip((wear * 0.6 + streak * 0.4 - 0.52) / 0.48, 0.0, 1.0) * 0.28

    # Muted crimson border
    crimson_mask = outline_mask & (~fill_mask)
    img_r[crimson_mask] = 0.40 * (1.0 - scuff[crimson_mask]) + 0.11 * scuff[crimson_mask]
    img_g[crimson_mask] = 0.12 * (1.0 - scuff[crimson_mask]) + 0.11 * scuff[crimson_mask]
    img_b[crimson_mask] = 0.12 * (1.0 - scuff[crimson_mask]) + 0.11 * scuff[crimson_mask]

    # Distressed off-white numeral fill with subtle weathered fade
    white_mask = fill_mask
    img_r[white_mask] = (0.76 - 0.08 * wear[white_mask]) * (1.0 - scuff[white_mask]) + 0.14 * scuff[white_mask] + grain[white_mask] * 0.5
    img_g[white_mask] = (0.74 - 0.08 * wear[white_mask]) * (1.0 - scuff[white_mask]) + 0.14 * scuff[white_mask] + grain[white_mask] * 0.5
    img_b[white_mask] = (0.72 - 0.08 * wear[white_mask]) * (1.0 - scuff[white_mask]) + 0.14 * scuff[white_mask] + grain[white_mask] * 0.5

    # Subtle grime/dust near lower hem
    hem_dust = np.clip((0.18 - ys) / 0.18, 0.0, 1.0) * 0.25 * wear
    img_r = np.clip(img_r + hem_dust * 0.12, 0.0, 1.0)
    img_g = np.clip(img_g + hem_dust * 0.10, 0.0, 1.0)
    img_b = np.clip(img_b + hem_dust * 0.07, 0.0, 1.0)

    rgba = np.empty((res, res, 4), dtype=np.float32)
    rgba[..., 0] = img_r
    rgba[..., 1] = img_g
    rgba[..., 2] = img_b
    rgba[..., 3] = 1.0

    img = bpy.data.images.new(name, width=res, height=res, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def generate_tattoo_skin_image(name: str = "T_Rifleman_TattooArm_Src", res: int = 1024) -> bpy.types.Image:
    """Paint warm tan skin with authentic Polynesian/tribal black-ink forearm sleeve bands."""
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)

    # u = angle around arm [0,1], v = distance along arm from shoulder (0) to wrist (1)
    vs_1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    us_1d = np.linspace(0.0, 1.0, res, dtype=np.float32)
    vs, us = np.meshgrid(vs_1d, us_1d, indexing="ij")

    rng = np.random.default_rng(7712)
    skin_grain = rng.normal(0.0, 0.010, (res, res)).astype(np.float32)

    # Warm tan-brown skin (sRGB ~ 0.56, 0.39, 0.29)
    r = np.full((res, res), 0.56, dtype=np.float32) + skin_grain
    g = np.full((res, res), 0.39, dtype=np.float32) + skin_grain * 0.85
    b = np.full((res, res), 0.29, dtype=np.float32) + skin_grain * 0.70

    # Tattoo coverage: from sleeve cuff (v=0.34) down to just above wrist (v=0.88)
    in_sleeve = (vs >= 0.34) & (vs <= 0.88)
    ink = np.zeros((res, res), dtype=bool)

    # Solid framing rings
    for v_line, half_w in ((0.355, 0.012), (0.435, 0.010), (0.565, 0.013), (0.695, 0.010), (0.815, 0.011), (0.868, 0.012)):
        ink |= np.abs(vs - v_line) <= half_w

    # Band 1 (upper forearm): bold shark-tooth / triangle sawtooth band
    tri_phase = (us * 12.0) % 1.0
    tri_h = 1.0 - 2.0 * np.abs(tri_phase - 0.5)
    b1 = (vs >= 0.372) & (vs <= 0.422) & ((vs - 0.372) / 0.050 <= tri_h * 0.92)
    ink |= b1

    # Band 2 (mid-upper forearm): Polynesian woven chevron + diamond lattice
    u_chev = (us * 8.0) % 1.0
    v_norm2 = (vs - 0.450) / 0.105
    b2_zone = (vs >= 0.450) & (vs <= 0.555)
    chev_wave = np.abs(np.abs(u_chev - 0.5) * 2.0 - np.abs(v_norm2 - 0.5) * 2.0)
    ink |= b2_zone & ((chev_wave < 0.22) | ((chev_wave > 0.48) & (chev_wave < 0.66)))

    # Band 3 (mid forearm): bold diagonal tribal slashes & spearheads
    b3_zone = (vs >= 0.582) & (vs <= 0.682)
    diag1 = ((us * 10.0 + vs * 6.0) % 1.0)
    diag2 = ((us * 10.0 - vs * 6.0) % 1.0)
    ink |= b3_zone & ((diag1 < 0.26) | ((diag2 < 0.16) & (vs > 0.625)))

    # Band 4 (lower forearm): alternating blocks & bold tribal wave
    b4_zone = (vs >= 0.710) & (vs <= 0.800)
    v_norm4 = (vs - 0.710) / 0.090
    wave4 = 0.5 + 0.32 * np.sin(us * 2.0 * np.pi * 6.0)
    ink |= b4_zone & ((np.abs(v_norm4 - wave4) < 0.16) | (((us * 16.0) % 1.0 < 0.42) & (v_norm4 < 0.25)))

    # Band 5 (wrist cuff): fine spear-tooth ring
    tri_w = 1.0 - 2.0 * np.abs(((us * 16.0) % 1.0) - 0.5)
    b5 = (vs >= 0.828) & (vs <= 0.858) & ((0.858 - vs) / 0.030 <= tri_w * 0.90)
    ink |= b5

    ink &= in_sleeve

    # Blend faded charcoal-teal tattoo ink naturally into warm skin (not harsh pitch black)
    r[ink] = r[ink] * 0.26 + 0.035
    g[ink] = g[ink] * 0.30 + 0.042
    b[ink] = b[ink] * 0.36 + 0.048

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
    roughness: float,
    bump_strength: float = 0.14,
    wave_scale: float = 0.0,
) -> bpy.types.Material:
    """Create a material reading a UV-mapped procedural texture with micro-bump."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.extension = "EXTEND"

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    micro = nt.nodes.new("ShaderNodeTexNoise")
    micro.inputs["Scale"].default_value = 420.0
    micro.inputs["Detail"].default_value = 3.0

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.001

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(geom.outputs["Position"], micro.inputs["Vector"])

    if wave_scale > 0.0:
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = wave_scale
        wave.inputs["Distortion"].default_value = 1.5
        m_add = nt.nodes.new("ShaderNodeMath")
        m_add.operation = "MULTIPLY_ADD"
        m_add.inputs[1].default_value = 0.45
        nt.links.new(geom.outputs["Position"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], m_add.inputs[0])
        nt.links.new(micro.outputs["Fac"], m_add.inputs[2])
        nt.links.new(m_add.outputs["Value"], bump.inputs["Height"])
    else:
        nt.links.new(micro.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_closed_mesh_object(name: str, bm: bmesh.types.BMesh, mat: bpy.types.Material, collection: bpy.types.Collection) -> bpy.types.Object:
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def extract_solid_shell_from_mesh(
    name: str,
    src_ob: bpy.types.Object,
    face_predicate,
    outward_offset_fn,
    inward_depth: float,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
) -> bpy.types.Object:
    src_bm = bmesh.new()
    src_bm.from_mesh(src_ob.data)
    bmesh.ops.transform(src_bm, matrix=src_ob.matrix_world, verts=src_bm.verts)
    src_bm.normal_update()

    keep_faces = [f for f in src_bm.faces if face_predicate(f.calc_center_median(), f.normal)]
    del_faces = [f for f in src_bm.faces if f not in set(keep_faces)]
    if del_faces:
        bmesh.ops.delete(src_bm, geom=del_faces, context="FACES")
    loose_v = [v for v in src_bm.verts if not v.link_faces]
    if loose_v:
        bmesh.ops.delete(src_bm, geom=loose_v, context="VERTS")
    src_bm.normal_update()

    src_bm.verts.index_update()
    src_bm.verts.ensure_lookup_table()
    for _ in range(3):
        b_moves = []
        for v in src_bm.verts:
            if not v.is_boundary:
                continue
            b_nbrs = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(b_nbrs) == 2:
                avg = (b_nbrs[0].co + b_nbrs[1].co) * 0.5
                b_moves.append((v, v.co.lerp(avg, 0.55)))
        for v, nco in b_moves:
            v.co = nco
    src_bm.normal_update()

    bm = bmesh.new()
    outer_map = {}
    inner_map = {}
    for v in src_bm.verts:
        n = v.normal.normalized() if v.normal.length > 1e-6 else Vector((0.0, -1.0, 0.0))
        out_d = float(outward_offset_fn(v.co, n))
        if v.is_boundary:
            out_d *= 0.28
        outer_map[v.index] = bm.verts.new(v.co + n * out_d)
        inner_map[v.index] = bm.verts.new(v.co - n * inward_depth)

    for f in src_bm.faces:
        bm.faces.new([outer_map[v.index] for v in f.verts])
        bm.faces.new([inner_map[v.index] for v in reversed(f.verts)])

    for e in src_bm.edges:
        if e.is_boundary and len(e.link_faces) == 1:
            f = e.link_faces[0]
            vs = list(f.verts)
            v0, v1 = e.verts[0], e.verts[1]
            i0, i1 = vs.index(v0), vs.index(v1)
            if (i0 + 1) % len(vs) != i1:
                v0, v1 = v1, v0
            bm.faces.new((outer_map[v0.index], outer_map[v1.index], inner_map[v1.index], inner_map[v0.index]))

    src_bm.free()
    return create_closed_mesh_object(name, bm, mat, collection)


def make_beveled_box(
    name: str,
    center: tuple,
    size: tuple,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    rot_deg: tuple = (0.0, 0.0, 0.0),
    bevel_width: float = 0.003,
    segments: int = 2,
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
            offset=min(bevel_width, min(sx, sy, sz) * 0.32),
            segments=segments,
            profile=0.5,
            affect="EDGES",
        )
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    xform = Matrix.Translation(Vector(center)) @ rot
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return create_closed_mesh_object(name, bm, mat, collection)


def make_capped_cylinder(
    name: str,
    center: tuple,
    radius: float,
    depth: float,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    rot_deg: tuple = (0.0, 0.0, 0.0),
    verts: int = 20,
    bevel_width: float = 0.002,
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
    xform = Matrix.Translation(Vector(center)) @ rot
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return create_closed_mesh_object(name, bm, mat, collection)


def make_lofted_tube(
    name: str,
    ring_centers: list,
    ring_radii_xy: list,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    segments: int = 24,
    up_hint: Vector = Vector((0.0, 1.0, 0.0)),
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = []
    n_rings = len(ring_centers)
    for idx in range(n_rings):
        c = Vector(ring_centers[idx])
        if idx == 0:
            tangent = (Vector(ring_centers[1]) - c).normalized()
        elif idx == n_rings - 1:
            tangent = (c - Vector(ring_centers[idx - 1])).normalized()
        else:
            tangent = (Vector(ring_centers[idx + 1]) - Vector(ring_centers[idx - 1])).normalized()
        side = tangent.cross(up_hint)
        if side.length < 1e-4:
            side = tangent.cross(Vector((1.0, 0.0, 0.0)))
        side.normalize()
        up = side.cross(tangent).normalized()
        rx, ry = ring_radii_xy[idx]
        ring_verts = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            pt = c + side * (math.cos(ang) * rx) + up * (math.sin(ang) * ry)
            ring_verts.append(bm.verts.new(pt))
        rings.append(ring_verts)

    for r in range(n_rings - 1):
        r0, r1 = rings[r], rings[r + 1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    c_start = sum((v.co for v in rings[0]), Vector()) / segments
    v_start = bm.verts.new(c_start)
    for s in range(segments):
        sn = (s + 1) % segments
        bm.faces.new((rings[0][sn], rings[0][s], v_start))

    c_end = sum((v.co for v in rings[-1]), Vector()) / segments
    v_end = bm.verts.new(c_end)
    for s in range(segments):
        sn = (s + 1) % segments
        bm.faces.new((rings[-1][s], rings[-1][sn], v_end))

    return create_closed_mesh_object(name, bm, mat, collection)


def make_cargo_pants_material(name: str = "Fusilero | Pantalón cargo caqui") -> bpy.types.Material:
    """Khaki cargo twill with seamless dark-olive reinforced knee panels & rear straps baked cleanly with zero clipping."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.83

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    # Knee vertical band: z in [0.445, 0.615]
    z_lo = nt.nodes.new("ShaderNodeMapRange")
    z_lo.inputs["From Min"].default_value = 0.440
    z_lo.inputs["From Max"].default_value = 0.455
    z_hi = nt.nodes.new("ShaderNodeMapRange")
    z_hi.inputs["From Min"].default_value = 0.610
    z_hi.inputs["From Max"].default_value = 0.625
    z_hi.inputs["To Min"].default_value = 1.0
    z_hi.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], z_lo.inputs["Value"])
    nt.links.new(sep.outputs["Z"], z_hi.inputs["Value"])
    knee_z = nt.nodes.new("ShaderNodeMath")
    knee_z.operation = "MULTIPLY"
    nt.links.new(z_lo.outputs["Result"], knee_z.inputs[0])
    nt.links.new(z_hi.outputs["Result"], knee_z.inputs[1])

    # Front knee mask: y < 0.025
    front_y = nt.nodes.new("ShaderNodeMapRange")
    front_y.inputs["From Min"].default_value = 0.015
    front_y.inputs["From Max"].default_value = 0.035
    front_y.inputs["To Min"].default_value = 1.0
    front_y.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Y"], front_y.inputs["Value"])

    knee_patch = nt.nodes.new("ShaderNodeMath")
    knee_patch.operation = "MULTIPLY"
    nt.links.new(knee_z.outputs["Value"], knee_patch.inputs[0])
    nt.links.new(front_y.outputs["Result"], knee_patch.inputs[1])

    # Two crisp horizontal rear adjustment straps at z=0.585 and z=0.475
    def strap_band(z_mid: float):
        d = nt.nodes.new("ShaderNodeMath")
        d.operation = "SUBTRACT"
        d.inputs[1].default_value = z_mid
        nt.links.new(sep.outputs["Z"], d.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        nt.links.new(d.outputs["Value"], ab.inputs[0])
        m = nt.nodes.new("ShaderNodeMapRange")
        m.inputs["From Min"].default_value = 0.010
        m.inputs["From Max"].default_value = 0.015
        m.inputs["To Min"].default_value = 1.0
        m.inputs["To Max"].default_value = 0.0
        nt.links.new(ab.outputs["Value"], m.inputs["Value"])
        return m.outputs["Result"]

    s1 = strap_band(0.585)
    s2 = strap_band(0.475)
    straps = nt.nodes.new("ShaderNodeMath")
    straps.operation = "MAXIMUM"
    nt.links.new(s1, straps.inputs[0])
    nt.links.new(s2, straps.inputs[1])

    dark_mask = nt.nodes.new("ShaderNodeMath")
    dark_mask.operation = "MAXIMUM"
    nt.links.new(knee_patch.outputs["Value"], dark_mask.inputs[0])
    nt.links.new(straps.outputs["Value"], dark_mask.inputs[1])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])

    khaki_ramp = nt.nodes.new("ShaderNodeValToRGB")
    khaki_ramp.color_ramp.elements[0].position = 0.20
    khaki_ramp.color_ramp.elements[0].color = (0.115, 0.090, 0.050, 1.0)
    khaki_ramp.color_ramp.elements[1].position = 0.80
    khaki_ramp.color_ramp.elements[1].color = (0.155, 0.122, 0.068, 1.0)
    nt.links.new(noise.outputs["Fac"], khaki_ramp.inputs["Fac"])

    olive_ramp = nt.nodes.new("ShaderNodeValToRGB")
    olive_ramp.color_ramp.elements[0].position = 0.20
    olive_ramp.color_ramp.elements[0].color = (0.040, 0.042, 0.024, 1.0)
    olive_ramp.color_ramp.elements[1].position = 0.80
    olive_ramp.color_ramp.elements[1].color = (0.058, 0.060, 0.034, 1.0)
    nt.links.new(noise.outputs["Fac"], olive_ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(dark_mask.outputs["Value"], mix.inputs["Factor"])
    nt.links.new(khaki_ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(olive_ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 95.0
    wave.inputs["Distortion"].default_value = 1.6
    nt.links.new(geom.outputs["Position"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.001
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials() -> dict:
    """Create calibrated linear PBR materials matching Rifleman references."""
    jersey_front_img = generate_jersey_12_image("T_Rifleman_Jersey12_Front_Src", include_vneck=True)
    jersey_back_img = generate_jersey_12_image("T_Rifleman_Jersey12_Back_Src", include_vneck=False)
    tattoo_img = generate_tattoo_skin_image()

    return {
        "piel": make_procedural_material(
            "Fusilero | Piel bronceada", (0.27, 0.125, 0.068), roughness=0.50, noise_scale=32.0, bump_strength=0.11, color_var=0.09
        ),
        "piel_tatuada": make_image_mapped_material(
            "Fusilero | Antebrazo tatuado", tattoo_img, roughness=0.50, bump_strength=0.10
        ),
        "barba": make_procedural_material(
            "Fusilero | Perilla discreta", (0.015, 0.011, 0.008), roughness=0.72, noise_scale=110.0, bump_strength=0.22, color_var=0.12
        ),
        "jersey_12_front": make_image_mapped_material(
            "Fusilero | Jersey #12 frente", jersey_front_img, roughness=0.80, bump_strength=0.17, wave_scale=105.0
        ),
        "jersey_12_back": make_image_mapped_material(
            "Fusilero | Jersey #12 espalda", jersey_back_img, roughness=0.80, bump_strength=0.17, wave_scale=105.0
        ),
        "jersey_base": make_procedural_material(
            "Fusilero | Tela jersey carbón", (0.012, 0.0125, 0.0135), roughness=0.82, noise_scale=30.0, bump_strength=0.17, color_var=0.12, wave_scale=105.0
        ),
        "franja_carmesi": make_procedural_material(
            "Fusilero | Franja carmesí", (0.145, 0.020, 0.020), roughness=0.76, noise_scale=38.0, bump_strength=0.15, color_var=0.10, wave_scale=95.0
        ),
        "franja_blanca": make_procedural_material(
            "Fusilero | Franja blanco roto", (0.48, 0.45, 0.42), roughness=0.80, noise_scale=36.0, bump_strength=0.14, color_var=0.07, wave_scale=95.0
        ),
        "algodon_blanco": make_procedural_material(
            "Fusilero | Camiseta blanca", (0.58, 0.56, 0.52), roughness=0.84, noise_scale=32.0, bump_strength=0.14, color_var=0.05, wave_scale=110.0
        ),
        "cargo_caqui": make_procedural_material(
            "Fusilero | Sarga caqui bolsillo", (0.135, 0.105, 0.058), roughness=0.82, noise_scale=28.0, bump_strength=0.18, color_var=0.14, wave_scale=90.0
        ),
        "pantalon_cargo": make_cargo_pants_material(),
        "refuerzo_rodilla": make_procedural_material(
            "Fusilero | Refuerzo rodilla oliva", (0.052, 0.050, 0.028), roughness=0.84, noise_scale=34.0, bump_strength=0.18, color_var=0.12, wave_scale=95.0
        ),
        "nylon_oliva": make_procedural_material(
            "Fusilero | Nylon oliva oscuro", (0.036, 0.044, 0.026), roughness=0.78, noise_scale=32.0, bump_strength=0.18, color_var=0.12, wave_scale=95.0
        ),
        "cincha_oliva": make_procedural_material(
            "Fusilero | Cincha táctica", (0.028, 0.033, 0.020), roughness=0.80, noise_scale=44.0, bump_strength=0.19, color_var=0.10, wave_scale=130.0
        ),
        "polimero_negro": make_procedural_material(
            "Fusilero | Polímero negro mate", (0.011, 0.012, 0.013), roughness=0.45, noise_scale=55.0, bump_strength=0.11, color_var=0.07
        ),
        "lente_oscura": make_procedural_material(
            "Fusilero | Lente táctica oscura", (0.008, 0.010, 0.012), roughness=0.09, metallic=0.22, noise_scale=80.0, bump_strength=0.02, color_var=0.04
        ),
        "acero_cepillado": make_procedural_material(
            "Fusilero | Acero cepillado", (0.48, 0.50, 0.52), roughness=0.24, metallic=1.0, noise_scale=75.0, bump_strength=0.06, color_var=0.06
        ),
        "acero_oscuro": make_procedural_material(
            "Fusilero | Acero pavonado", (0.095, 0.10, 0.105), roughness=0.34, metallic=1.0, noise_scale=65.0, bump_strength=0.08, color_var=0.07
        ),
        "cuero_bota": make_procedural_material(
            "Fusilero | Cuero bota oscura", (0.016, 0.014, 0.012), roughness=0.58, noise_scale=36.0, bump_strength=0.15, color_var=0.09
        ),
        "suela": make_procedural_material(
            "Fusilero | Caucho suela", (0.008, 0.008, 0.009), roughness=0.88, noise_scale=50.0, bump_strength=0.20, color_var=0.05
        ),
    }


def apply_jersey_planar_uv(ob: bpy.types.Object):
    """Assign clean front/back planar UV coordinates to the jersey torso so #12 reads crisply."""
    me = ob.data
    uv_layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv_layer
    for poly in me.polygons:
        is_back = poly.normal.y > 0.0
        for loop_idx in poly.loop_indices:
            co = me.vertices[me.loops[loop_idx].vertex_index].co
            # Map x in [-0.21, 0.21] -> u in [0, 1]; flip on back so "12" reads left-to-right from behind
            u = (co.x / 0.42) + 0.5 if not is_back else (-co.x / 0.42) + 0.5
            v = (co.z - 0.995) / 0.535
            uv_layer.data[loop_idx].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))


def apply_arm_cylindrical_uv(ob: bpy.types.Object, sh: Vector, wrist: Vector):
    """Assign cylindrical UVs along the arm axis so tribal sleeve tattoos wrap seamlessly."""
    me = ob.data
    uv_layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    me.uv_layers.active = uv_layer
    axis = wrist - sh
    arm_len = max(axis.length, 1e-4)
    axis_n = axis / arm_len
    ref_x = Vector((0.0, -1.0, 0.0))
    ref_y = axis_n.cross(ref_x).normalized()
    ref_x = ref_y.cross(axis_n).normalized()

    for poly in me.polygons:
        for loop_idx in poly.loop_indices:
            wco = ob.matrix_world @ me.vertices[me.loops[loop_idx].vertex_index].co
            rel = wco - sh
            v_along = max(0.0, min(1.0, rel.dot(axis_n) / arm_len))
            perp = rel - axis_n * rel.dot(axis_n)
            ang = math.atan2(perp.dot(ref_y), perp.dot(ref_x))
            u_ang = (ang / (2.0 * math.pi)) % 1.0
            uv_layer.data[loop_idx].uv = (u_ang, v_along)


def build_rifleman_body_and_gear(mats: dict, col_cuerpo: bpy.types.Collection, col_equipo: bpy.types.Collection):
    """Create all Rifleman 3D body, sunglasses, #12 jersey, tattooed arms, wristwatch, belt, mag pouches, knife & lumbar ammo pack."""
    rostro = bpy.data.objects["Rostro | volumen primario"]

    # 1A. Clean anatomically proportioned thick muscular male neck + trapezius flare (4eeb5d5 lesson)
    old_neck = bpy.data.objects.get("Cuello | trapecio, garganta y nuca")
    if old_neck:
        bpy.data.objects.remove(old_neck, do_unlink=True)
    make_lofted_tube(
        "Cuello | columna y trapecio",
        [
            (0.0, 0.008, 1.488),
            (0.0, 0.007, 1.535),
            (0.0, 0.005, 1.568),
            (0.0, 0.004, 1.608),
            (0.0, 0.002, 1.652),
        ],
        [
            (0.088, 0.068),
            (0.070, 0.058),
            (0.060, 0.056),
            (0.057, 0.056),
            (0.055, 0.055),
        ],
        mats["piel"],
        col_cuerpo,
        segments=28,
        up_hint=Vector((0.0, 1.0, 0.0)),
    )

    # Tuck ears subtly closer to muscular bald head
    for ear_name, sgn in (("Oreja L", 1.0), ("Oreja R", -1.0)):
        ear_ob = bpy.data.objects.get(ear_name)
        if ear_ob:
            for v in ear_ob.data.vertices:
                wco = ear_ob.matrix_world @ v.co
                wco.x = (wco.x - 0.078 * sgn) * 0.72 + 0.076 * sgn
                v.co = ear_ob.matrix_world.inverted() @ wco
            ear_ob.data.update()

    # 1B. Sleek curved wrap-around dark tactical sunglasses directly covering eyes at z=1.744
    eye_z = 1.744
    make_beveled_box(
        "Gafas | puente nasal",
        (0.0, -0.090, eye_z + 0.004),
        (0.024, 0.010, 0.008),
        mats["polimero_negro"],
        col_equipo,
        bevel_width=0.002,
    )
    make_beveled_box(
        "Gafas | barra superior",
        (0.0, -0.088, eye_z + 0.012),
        (0.104, 0.010, 0.0055),
        mats["polimero_negro"],
        col_equipo,
        bevel_width=0.0018,
    )
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        make_beveled_box(
            f"Gafas | marco.{suf}",
            (0.036 * sgn, -0.084, eye_z),
            (0.056, 0.010, 0.026),
            mats["polimero_negro"],
            col_equipo,
            rot_deg=(0.0, 0.0, -17.0 * sgn),
            bevel_width=0.0025,
        )
        make_beveled_box(
            f"Gafas | lente.{suf}",
            (0.036 * sgn, -0.087, eye_z),
            (0.050, 0.007, 0.020),
            mats["lente_oscura"],
            col_equipo,
            rot_deg=(0.0, 0.0, -17.0 * sgn),
            bevel_width=0.0015,
        )
        temple_pts = [
            (0.061 * sgn, -0.072, eye_z + 0.005),
            (0.073 * sgn, -0.036, eye_z + 0.003),
            (0.075 * sgn, -0.004, eye_z - 0.002),
            (0.073 * sgn, 0.015, eye_z - 0.012),
        ]
        make_lofted_tube(
            f"Gafas | patilla.{suf}",
            temple_pts,
            [(0.0032, 0.0052), (0.0030, 0.0046), (0.0028, 0.0040), (0.0026, 0.0036)],
            mats["polimero_negro"],
            col_equipo,
            segments=8,
            up_hint=Vector((0.0, 0.0, 1.0)),
        )

    # 2. Weathered Charcoal-Black #12 Football Jersey + Crisp Painted V-Neck Undershirt (02 Cuerpo)
    jersey_centers = [
        (0.0, 0.008, 0.945),
        (0.0, 0.008, 1.030),
        (0.0, 0.006, 1.135),
        (0.0, 0.005, 1.265),
        (0.0, 0.006, 1.395),
        (0.0, 0.006, 1.455),
        (0.0, 0.007, 1.498),
        (0.0, 0.008, 1.528),
        (0.0, 0.009, 1.552),
    ]
    jersey_radii = [
        (0.214, 0.138),
        (0.204, 0.132),
        (0.202, 0.134),
        (0.216, 0.144),
        (0.232, 0.144),
        (0.230, 0.138),
        (0.210, 0.122),
        (0.145, 0.100),
        (0.095, 0.078),
    ]
    jersey_ob = make_lofted_tube(
        "Jersey | torso #12",
        jersey_centers,
        jersey_radii,
        mats["jersey_12_front"],
        col_cuerpo,
        segments=44,
        up_hint=Vector((0.0, 1.0, 0.0)),
    )
    apply_jersey_planar_uv(jersey_ob)
    jersey_ob.data.materials.append(mats["jersey_12_back"])
    jersey_ob.data.materials.append(mats["jersey_base"])

    for p in jersey_ob.data.polygons:
        if abs(p.normal.x) > 0.72:
            p.material_index = 2  # charcoal flanks
        elif p.normal.y > 0.0:
            p.material_index = 1  # back #12 without front V-neck

    # Subtle ribbed charcoal collar around neck opening (no nape bulge)
    make_lofted_tube(
        "Jersey | cuello ribete",
        [
            (0.0, 0.009, 1.538),
            (0.0, 0.008, 1.556),
        ],
        [
            (0.098, 0.080),
            (0.088, 0.074),
        ],
        mats["jersey_base"],
        col_cuerpo,
        segments=32,
        up_hint=Vector((0.0, 1.0, 0.0)),
    )

    # Smooth lofted athletic jersey sleeves tucked seamlessly into torso shoulder + red-white-red bands
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        sh = Vector((0.204 * sgn, 0.005, 1.478))
        el = Vector((0.415 * sgn, 0.020, 1.254))
        wrist = Vector((0.575 * sgn, 0.024, 1.055))
        arm_vec = el - sh
        arm_len = arm_vec.length
        arm_axis = arm_vec.normalized()

        arm_ob = bpy.data.objects.get(f"Brazo completo.{suf}")
        if arm_ob:
            # Apply cylindrical UVs and tattooed skin shader on muscular forearms
            apply_arm_cylindrical_uv(arm_ob, sh, wrist)
            arm_ob.data.materials.clear()
            arm_ob.data.materials.append(mats["piel_tatuada"])

            # Shrink hidden upper arm & deltoid peak cleanly inside the sleeve so skin never pokes out
            for v in arm_ob.data.vertices:
                wco = arm_ob.matrix_world @ v.co
                t_along = (wco - sh).dot(arm_axis) / arm_len
                if t_along < 0.58:
                    proj = sh + arm_axis * (wco - sh).dot(arm_axis)
                    shrunk = proj + (wco - proj) * 0.55
                    if abs(shrunk.x) < 0.30 and shrunk.z > 1.435:
                        shrunk.z = 1.435 + (shrunk.z - 1.435) * 0.25
                    v.co = arm_ob.matrix_world.inverted() @ shrunk
            arm_ob.data.update()

        # Build clean seamless lofted short sleeve from inside shoulder out to mid-bicep cuff
        p0 = Vector((0.155 * sgn, 0.006, 1.442))
        p1 = sh.lerp(el, 0.08) + Vector((0.0, 0.0, -0.028))
        p2 = sh.lerp(el, 0.25) + Vector((0.0, 0.0, -0.012))
        p3 = sh.lerp(el, 0.40) + Vector((0.0, 0.0, -0.006))
        p4 = sh.lerp(el, 0.48) + Vector((0.0, 0.0, -0.004))
        p5 = sh.lerp(el, 0.55) + Vector((0.0, 0.0, -0.003))
        p6 = sh.lerp(el, 0.63) + Vector((0.0, 0.0, -0.002))
        sleeve_ob = make_lofted_tube(
            f"Jersey | manga.{suf}",
            [p0, p1, p2, p3, p4, p5, p6],
            [
                (0.095, 0.092),
                (0.090, 0.088),
                (0.082, 0.080),
                (0.076, 0.074),
                (0.075, 0.073),
                (0.074, 0.072),
                (0.070, 0.068),
            ],
            mats["jersey_base"],
            col_cuerpo,
            segments=28,
            up_hint=Vector((0.0, 1.0, 0.0)),
        )
        sleeve_ob.data.materials.append(mats["franja_carmesi"])
        sleeve_ob.data.materials.append(mats["franja_blanca"])
        for p in sleeve_ob.data.polygons:
            t_along = (p.center - sh).dot(arm_axis) / arm_len
            if 0.39 <= t_along <= 0.46 or 0.54 <= t_along <= 0.61:
                p.material_index = 1  # crimson stripes
            elif 0.46 < t_along < 0.54:
                p.material_index = 2  # off-white center stripe

    # 3. Heavy Brushed Steel Wristwatch fitted cleanly on Left Wrist (03 Equipo)
    watch_center = Vector((0.514, 0.012, 1.112))
    make_capped_cylinder(
        "Reloj | correa acero.L",
        tuple(watch_center),
        radius=0.041,
        depth=0.022,
        mat=mats["acero_cepillado"],
        collection=col_equipo,
        rot_deg=(0.0, 44.0, 0.0),
        verts=24,
    )
    make_capped_cylinder(
        "Reloj | caja bisel.L",
        tuple(watch_center + Vector((-0.014, -0.024, 0.016))),
        radius=0.020,
        depth=0.011,
        mat=mats["acero_cepillado"],
        collection=col_equipo,
        rot_deg=(65.0, -35.0, 0.0),
        verts=24,
    )
    make_capped_cylinder(
        "Reloj | esfera oscura.L",
        tuple(watch_center + Vector((-0.015, -0.028, 0.018))),
        radius=0.015,
        depth=0.005,
        mat=mats["lente_oscura"],
        collection=col_equipo,
        rot_deg=(65.0, -35.0, 0.0),
        verts=24,
    )

    # 4. Tactical Gun Belt + Four 5.56mm Rifle Mag Pouches + Combat Knife + Wallet Chain (03 Equipo)
    belt_z = 1.088
    make_lofted_tube(
        "Cinturón | faja táctica",
        [
            (0.0, 0.007, belt_z - 0.028),
            (0.0, 0.007, belt_z + 0.028),
        ],
        [
            (0.212, 0.144),
            (0.212, 0.144),
        ],
        mats["cincha_oliva"],
        col_equipo,
        segments=36,
        up_hint=Vector((0.0, 1.0, 0.0)),
    )
    make_beveled_box(
        "Cinturón | hebilla rápida",
        (0.0, -0.144, belt_z),
        (0.068, 0.024, 0.060),
        mats["polimero_negro"],
        col_equipo,
        bevel_width=0.004,
    )

    # Four 5.56mm rifle magazine pouches (twin left + twin right front hips)
    mag_specs = [
        ("L1", 0.104, -0.140, -14.0),
        ("L2", 0.160, -0.118, -32.0),
        ("R1", -0.104, -0.140, 14.0),
        ("R2", -0.160, -0.118, 32.0),
    ]
    for tag, mx, my, yaw in mag_specs:
        make_beveled_box(
            f"Portacargador 556 | funda.{tag}",
            (mx, my, belt_z - 0.006),
            (0.044, 0.036, 0.118),
            mats["nylon_oliva"],
            col_equipo,
            rot_deg=(0.0, 0.0, yaw),
            bevel_width=0.004,
        )
        make_beveled_box(
            f"Portacargador 556 | banda MOLLE.{tag}",
            (mx, my - 0.004, belt_z - 0.012),
            (0.048, 0.038, 0.034),
            mats["cincha_oliva"],
            col_equipo,
            rot_deg=(0.0, 0.0, yaw),
            bevel_width=0.003,
        )
        make_beveled_box(
            f"Cargador 556 | cuerpo.{tag}",
            (mx, my + 0.002, belt_z + 0.058),
            (0.032, 0.024, 0.090),
            mats["polimero_negro"],
            col_equipo,
            rot_deg=(6.0, 0.0, yaw),
            bevel_width=0.003,
        )
        make_beveled_box(
            f"Cargador 556 | base.{tag}",
            (mx, my - 0.002, belt_z + 0.100),
            (0.036, 0.028, 0.012),
            mats["acero_oscuro"],
            col_equipo,
            rot_deg=(6.0, 0.0, yaw),
            bevel_width=0.002,
        )

    # Sheathed tactical combat knife on right hip (canonical turnaround position: x < 0)
    kx, ky, kz = -0.212, -0.010, 1.045
    make_beveled_box(
        "Cuchillo | funda cadera.R",
        (kx, ky, kz - 0.068),
        (0.024, 0.040, 0.160),
        mats["nylon_oliva"],
        col_equipo,
        rot_deg=(4.0, 0.0, 0.0),
        bevel_width=0.004,
    )
    make_beveled_box(
        "Cuchillo | guarda.R",
        (kx, ky, kz + 0.016),
        (0.024, 0.054, 0.011),
        mats["acero_oscuro"],
        col_equipo,
        bevel_width=0.002,
    )
    make_capped_cylinder(
        "Cuchillo | empuñadura.R",
        (kx, ky, kz + 0.064),
        radius=0.014,
        depth=0.090,
        mat=mats["polimero_negro"],
        collection=col_equipo,
        verts=18,
    )
    make_capped_cylinder(
        "Cuchillo | pomo.R",
        (kx, ky, kz + 0.111),
        radius=0.016,
        depth=0.013,
        mat=mats["acero_oscuro"],
        collection=col_equipo,
        verts=18,
    )

    # Compact steel wallet chain neatly hugging left hip pocket curve (x > 0)
    chain_pts = [
        (0.168, -0.095, 1.032),
        (0.188, -0.072, 0.970),
        (0.200, -0.038, 0.922),
        (0.202, 0.005, 0.908),
        (0.194, 0.048, 0.935),
        (0.180, 0.082, 0.985),
    ]
    make_lofted_tube(
        "Cadena | billetera acero.L",
        chain_pts,
        [(0.0055, 0.0055)] * len(chain_pts),
        mats["acero_cepillado"],
        col_equipo,
        segments=10,
        up_hint=Vector((0.0, 0.0, 1.0)),
    )

    # 5. Compact Low-Profile Lumbar Field Ammunition Pack mounted flush to belt on lower back
    pack_z = 1.088
    make_beveled_box(
        "Mochila munición | cuerpo lumbar",
        (0.0, 0.178, pack_z),
        (0.236, 0.102, 0.154),
        mats["nylon_oliva"],
        col_equipo,
        bevel_width=0.016,
    )
    make_beveled_box(
        "Mochila munición | tapa superior",
        (0.0, 0.194, pack_z + 0.042),
        (0.228, 0.084, 0.074),
        mats["nylon_oliva"],
        col_equipo,
        bevel_width=0.012,
    )
    make_beveled_box(
        "Mochila munición | panel velcro",
        (0.0, 0.234, pack_z + 0.044),
        (0.104, 0.012, 0.042),
        mats["cincha_oliva"],
        col_equipo,
        bevel_width=0.003,
    )
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        make_beveled_box(
            f"Mochila munición | bolsillo lateral.{suf}",
            (0.126 * sgn, 0.170, pack_z - 0.008),
            (0.046, 0.072, 0.114),
            mats["nylon_oliva"],
            col_equipo,
            bevel_width=0.008,
        )
        make_beveled_box(
            f"Mochila munición | correa cierre.{suf}",
            (0.068 * sgn, 0.228, pack_z - 0.004),
            (0.026, 0.020, 0.142),
            mats["cincha_oliva"],
            col_equipo,
            bevel_width=0.003,
        )
        make_beveled_box(
            f"Mochila munición | hebilla.{suf}",
            (0.068 * sgn, 0.236, pack_z - 0.022),
            (0.032, 0.014, 0.034),
            mats["polimero_negro"],
            col_equipo,
            bevel_width=0.003,
        )

    # 6. Surface-conforming Cargo Pockets on Khaki Pants (knee patches & rear straps are baked seamlessly in pantalon_cargo shader!)
    pant_obs = [o for o in col_cuerpo.objects if o.type == "MESH" and o.name.startswith("Pantalón") and "costura" not in o.name.lower()]
    if pant_obs:
        pant_src = max(pant_obs, key=lambda o: len(o.data.polygons))
        for sgn, suf in ((1.0, "L"), (-1.0, "R")):
            extract_solid_shell_from_mesh(
                f"Pantalón | bolsillo cargo.{suf}",
                pant_src,
                lambda c, n, _s=sgn: (c.x * _s) > 0.135 and 0.665 <= c.z <= 0.855 and -0.074 <= c.y <= 0.074 and (n.x * _s) > 0.45,
                lambda co, n: 0.013,
                inward_depth=0.004,
                mat=mats["cargo_caqui"],
                collection=col_equipo,
            )


def clean_combined_mesh_for_qa(bm: bmesh.types.BMesh):
    """Snap any slightly detached detail islands into contact and resolve coplanar z-fighting."""
    bm.verts.index_update()
    bm.faces.index_update()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    visited = set()
    islands = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        comp = []
        visited.add(v.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.link_edges:
                other = e.other_vert(cur)
                if other.index not in visited:
                    visited.add(other.index)
                    stack.append(other)
        islands.append(comp)

    islands.sort(key=len, reverse=True)
    anchored_verts = []
    anchored_set = set()
    for comp in islands:
        if len(comp) >= 120:
            for v in comp:
                anchored_verts.append(v)
                anchored_set.add(v.index)

    if anchored_verts:
        kd = KDTree(len(anchored_verts))
        for i, v in enumerate(anchored_verts):
            kd.insert(v.co.copy(), i)
        kd.balance()

        for comp in islands:
            if comp[0].index in anchored_set:
                continue
            best_d = 1e9
            best_delta = Vector((0.0, 0.0, 0.0))
            for v in comp:
                target_co, idx, d = kd.find(v.co)
                if idx is not None and d is not None and d < best_d:
                    best_d = d
                    best_delta = target_co - v.co
            if 0.0002 < best_d < 0.25:
                shift = best_delta * 1.02
                for v in comp:
                    v.co += shift

    def point_in_tri(p: Vector, a: Vector, b: Vector, c: Vector, n: Vector) -> bool:
        for u, v in ((a, b), (b, c), (c, a)):
            if (v - u).cross(p - u).dot(n) < -1e-9:
                return False
        return True

    for _pass in range(6):
        bm.verts.index_update()
        bm.faces.index_update()
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        bm.normal_update()
        verts_co = [v.co.copy() for v in bm.verts]
        tris_v = [tuple(v.index for v in f.verts) for f in bm.faces]
        tri_sets = [set(t) for t in tris_v]
        normals = [f.normal.copy() for f in bm.faces]
        bvh = BVHTree.FromPolygons(verts_co, tris_v, epsilon=0.0)
        zf_faces = set()
        for ti, t in enumerate(tris_v):
            n = normals[ti]
            if n.length < 0.5:
                continue
            a, b, c = (verts_co[i] for i in t)
            cen = (a + b + c) / 3.0
            for p in (cen, cen.lerp(a, 0.6), cen.lerp(b, 0.6), cen.lerp(c, 0.6)):
                for _, _, tj, _ in bvh.find_nearest_range(p, 0.0012):
                    if tj is None or tj == ti or (tri_sets[ti] & tri_sets[tj]):
                        continue
                    n2 = normals[tj]
                    if n.dot(n2) < 0.999:
                        continue
                    a2, b2, c2 = (verts_co[i] for i in tris_v[tj])
                    q = p - n2 * n2.dot(p - a2)
                    if point_in_tri(q, a2, b2, c2, n2):
                        smaller = ti if bm.faces[ti].calc_area() <= bm.faces[tj].calc_area() else tj
                        zf_faces.add(smaller)
        if not zf_faces:
            break
        for fi_idx in zf_faces:
            f = bm.faces[fi_idx]
            n = f.normal.copy()
            for v in f.verts:
                v.co += n * 0.0016

    if bm.verts:
        min_z = min(v.co.z for v in bm.verts)
        if abs(min_z) > 1e-5:
            for v in bm.verts:
                v.co.z -= min_z

    b_edges = [e for e in bm.edges if e.is_boundary]
    if b_edges:
        bmesh.ops.holes_fill(bm, edges=b_edges, sides=64)
        ng = [f for f in bm.faces if len(f.verts) > 3]
        if ng:
            bmesh.ops.triangulate(bm, faces=ng)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def render_review_shots(rig: bpy.types.Object, game_ob: bpy.types.Object, prefix: str = "blender"):
    """Render studio look-dev review shots (front, side, back, nape, face, shoulders, extreme poses)."""
    scene = bpy.context.scene
    prev_engine = scene.render.engine
    prev_res_x, prev_res_y = scene.render.resolution_x, scene.render.resolution_y
    prev_cam = scene.camera

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 1280
    scene.view_settings.view_transform = "Khronos PBR Neutral"

    # Neutral dark studio world
    if scene.world is None:
        scene.world = bpy.data.worlds.new("RF_ReviewWorld")
    wnt = scene.world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.045, 0.048, 0.052, 1.0)
    wbg.inputs["Strength"].default_value = 0.85
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    # Clean 3-point studio light rig in temporary review collection
    col_ld = bpy.data.collections.get("RF_ReviewLights") or bpy.data.collections.new("RF_ReviewLights")
    if col_ld.name not in scene.collection.children:
        scene.collection.children.link(col_ld)
    for o in list(col_ld.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    def add_area(name, loc, target, power, size, color=(1.0, 1.0, 1.0)):
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = power
        ldata.size = size
        ldata.color = color
        lob = bpy.data.objects.new(name, ldata)
        lob.location = loc
        direction = Vector(target) - Vector(loc)
        lob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col_ld.objects.link(lob)

    add_area("RF_Key", (2.2, -2.6, 2.4), (0.0, 0.0, 1.15), 240.0, 1.8, (1.0, 0.98, 0.95))
    add_area("RF_Fill", (-2.4, -1.8, 1.6), (0.0, 0.0, 1.10), 100.0, 2.4, (0.88, 0.93, 1.0))
    add_area("RF_Rim", (0.2, 2.8, 2.3), (0.0, 0.0, 1.35), 180.0, 1.6, (0.95, 0.98, 1.0))

    cam_data = bpy.data.cameras.new("RF_ReviewCam")
    cam_data.lens = 85.0
    cam_ob = bpy.data.objects.new("RF_ReviewCam", cam_data)
    col_ld.objects.link(cam_ob)
    scene.camera = cam_ob

    def shoot(filename: str, loc: tuple, target: tuple, lens: float = 85.0):
        cam_data.lens = lens
        cam_ob.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        cam_ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(EVIDENCE_DIR / filename)
        bpy.ops.render.render(write_still=True)

    # Rest pose shots
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    shoot(f"{prefix}-frente.png", (0.0, -4.2, 0.98), (0.0, 0.0, 0.94), 85.0)
    shoot(f"{prefix}-perfil.png", (-4.2, 0.0, 0.98), (0.0, 0.0, 0.94), 85.0)
    shoot(f"{prefix}-espalda.png", (0.0, 4.2, 0.98), (0.0, 0.0, 0.94), 85.0)
    shoot(f"{prefix}-rostro.png", (0.28, -1.35, 1.62), (0.0, -0.02, 1.56), 95.0)
    shoot(f"{prefix}-nuca.png", (-0.65, 1.05, 1.64), (0.0, 0.02, 1.58), 95.0)
    shoot(f"{prefix}-detalle.png", (0.45, -1.95, 1.32), (0.0, -0.02, 1.28), 85.0)

    # Stress pose tests (arms raised & arms lowered + bent elbows/knees)
    rig.data.pose_position = "POSE"
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    # Pose 1: Arms lowered naturally & slight head turn (check shoulders, sleeves, belt, lumbar pack)
    for bname, degs in (
        ("LeftUpperArm", (0.0, 0.0, 22.0)),
        ("RightUpperArm", (0.0, 0.0, -22.0)),
        ("LeftLowerArm", (0.0, 28.0, 0.0)),
        ("RightLowerArm", (0.0, -28.0, 0.0)),
        ("Head", (8.0, 0.0, 15.0)),
    ):
        pb = rig.pose.bones.get(bname)
        if pb:
            pb.rotation_euler = Euler([math.radians(a) for a in degs], "XYZ")
    bpy.context.view_layer.update()
    shoot(f"{prefix}-brazos-abajo.png", (0.35, -2.55, 1.25), (0.0, 0.0, 1.22), 85.0)

    # Pose 2: Athletic lunge + raised aiming arms (check knees, pockets, shoulders, neck, belt deformation)
    for pb in rig.pose.bones:
        pb.rotation_euler = (0.0, 0.0, 0.0)
    for bname, degs in (
        ("LeftUpperArm", (35.0, 0.0, -25.0)),
        ("RightUpperArm", (35.0, 0.0, 25.0)),
        ("LeftLowerArm", (0.0, -45.0, 0.0)),
        ("RightLowerArm", (0.0, 45.0, 0.0)),
        ("Chest", (6.0, 0.0, 14.0)),
        ("Neck", (-6.0, 0.0, -10.0)),
        ("LeftUpperLeg", (-38.0, 0.0, 0.0)),
        ("LeftLowerLeg", (62.0, 0.0, 0.0)),
    ):
        pb = rig.pose.bones.get(bname)
        if pb:
            pb.rotation_euler = Euler([math.radians(a) for a in degs], "XYZ")
    bpy.context.view_layer.update()
    shoot(f"{prefix}-flexion.png", (0.85, -3.45, 1.12), (0.0, 0.0, 1.08), 85.0)

    # Reset pose cleanly
    for pb in rig.pose.bones:
        pb.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    for o in list(col_ld.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(col_ld)
    scene.render.engine = prev_engine
    scene.render.resolution_x = prev_res_x
    scene.render.resolution_y = prev_res_y
    scene.camera = prev_cam


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--silhouette-only", action="store_true", help="Build mesh/rig and render pre-bake silhouette & pose shots without baking or FBX export.")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    RIFLEMAN_DIR.mkdir(parents=True, exist_ok=True)
    UNITY_CHAR_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(UGEER_BLEND))
    bpy.context.view_layer.update()

    ugeer_body = bpy.data.objects["Ugeer_Body"]
    ugeer_rig = bpy.data.objects["Ugeer_Rig"]
    ugeer_rig.data.pose_position = "REST"
    bpy.context.view_layer.update()

    vg_names = [vg.name for vg in ugeer_body.vertex_groups]
    body_skin_samples = []
    for v in ugeer_body.data.vertices:
        co = ugeer_body.matrix_world @ v.co
        if co.z > 1.745 or (co.y > 0.135 and 1.05 < co.z < 1.50):
            continue
        reshaped_co = reshape_point(co, is_bone=False)
        weights = {vg_names[g.group]: g.weight for g in v.groups if g.weight > 1e-5}
        if weights:
            body_skin_samples.append((reshaped_co, weights))

    kd = KDTree(len(body_skin_samples))
    for idx, (pt, _) in enumerate(body_skin_samples):
        kd.insert(pt, idx)
    kd.balance()

    # Remove Ugeer-specific objects (also remove hard knee pads, thigh holster & old belt/pouches so Rifleman's custom gear is clean)
    remove_prefixes = (
        "Casco", "Auricular", "Visor", "Chaleco", "Portaplacas", "MOLLE", "Portacargador",
        "Tijeras", "Mochila médica", "Esterilla", "Bolsa médica", "Vendaje", "Reloj",
        "Camiseta sin mangas", "Pelo |", "Rodillera", "Funda", "Cartuchera", "Cinturón",
        "Ugeer_Body", "Ugeer_Visor", "Cube", "Light", "Camera",
    )
    for ob in list(bpy.data.objects):
        if any(ob.name.startswith(p) for p in remove_prefixes):
            bpy.data.objects.remove(ob, do_unlink=True)

    ref_map = {
        "Orto • frente / perfil / espalda": RIFLEMAN_DIR / "References/Rifleman_Turnaround_Ortho.jpg",
        "Detalle • rostro y chaleco": RIFLEMAN_DIR / "References/Rifleman_Front3Q_Detail.jpg",
        "Detalle • espalda y mochila": RIFLEMAN_DIR / "References/Rifleman_Back3Q_Gear.jpg",
    }
    for empty_name, img_path in ref_map.items():
        emp = bpy.data.objects.get(empty_name)
        if emp and img_path.exists():
            img = bpy.data.images.load(str(img_path), check_existing=True)
            emp.data = img

    rig = ugeer_rig
    rig.name = "Rifleman_Rig"
    rig.data.name = "Rifleman_Rig"
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    orig_bones = {
        eb.name: (eb.head.copy(), eb.tail.copy(), eb.roll, eb.use_connect)
        for eb in rig.data.edit_bones
    }
    for eb in rig.data.edit_bones:
        eb.use_connect = False
    for eb in rig.data.edit_bones:
        if eb.name == "Root":
            continue
        o_head, o_tail, o_roll, _ = orig_bones[eb.name]
        eb.head = reshape_point(o_head, is_bone=True)
        eb.tail = reshape_point(o_tail, is_bone=True)
        if eb.name in ("Hips", "Spine", "Chest", "Neck", "Head"):
            eb.head.x = 0.0
            eb.tail.x = 0.0
        eb.roll = o_roll
    for eb in rig.data.edit_bones:
        _, _, o_roll, o_conn = orig_bones[eb.name]
        if o_conn and eb.parent:
            eb.use_connect = True
        eb.roll = o_roll
    bpy.ops.object.mode_set(mode="OBJECT")

    qa_act = bpy.data.actions.get("Ugeer_QA_extremos")
    if qa_act:
        qa_act.name = "Rifleman_QA_extremos"

    mats = build_materials()
    col_cuerpo = bpy.data.collections["02 Cuerpo"]
    col_equipo = bpy.data.collections["03 Equipo"]

    for col in (col_cuerpo, col_equipo):
        for ob in list(col.objects):
            if ob.type == "MESH":
                for v in ob.data.vertices:
                    wco = ob.matrix_world @ v.co
                    v.co = ob.matrix_world.inverted() @ reshape_point(wco, is_bone=False)
                ob.data.update()
            elif ob.type == "CURVE":
                ob.data.use_fill_caps = True
                if ob.name.startswith("Ceja "):
                    ob.data.bevel_depth = 0.0028
                elif ob.name.startswith("Cordón"):
                    ob.data.bevel_depth = 0.0032
                for sp in ob.data.splines:
                    for pt in sp.points:
                        wco = ob.matrix_world @ Vector(pt.co[:3])
                        nco = ob.matrix_world.inverted() @ reshape_point(wco, is_bone=False)
                        pt.co = (nco.x, nco.y, nco.z, pt.co[3])
                    for bpt in sp.bezier_points:
                        bpt.co = ob.matrix_world.inverted() @ reshape_point(ob.matrix_world @ bpt.co, is_bone=False)
                        bpt.handle_left = ob.matrix_world.inverted() @ reshape_point(ob.matrix_world @ bpt.handle_left, is_bone=False)
                        bpt.handle_right = ob.matrix_world.inverted() @ reshape_point(ob.matrix_world @ bpt.handle_right, is_bone=False)

    # Reassign materials on kept Ugeer base anatomy parts
    for col in (col_cuerpo, col_equipo):
        for ob in col.objects:
            nm = ob.name
            if nm in ("Rostro | volumen primario", "Abdomen", "Brazo completo.L", "Brazo completo.R", "Oreja L", "Oreja R"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["piel"])
            elif nm.startswith("Ceja "):
                ob.data.materials.clear()
                ob.data.materials.append(mats["barba"])
            elif nm.startswith("Pantalón"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["pantalon_cargo"])
            elif nm.startswith("Bota | suela"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["suela"])
            elif nm.startswith("Bota") or nm.startswith("Cordón"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["cuero_bota"])
            elif nm.startswith("Guante") or nm.startswith("Dedo guante") or nm.startswith("Pulgar guante"):
                # Bare muscular hands matching Rifleman reference
                ob.data.materials.clear()
                ob.data.materials.append(mats["piel"])

    build_rifleman_body_and_gear(mats, col_cuerpo, col_equipo)
    bpy.context.view_layer.update()

    # Assemble Rifleman_Body in 06 Malla de juego (preserving source UVs on UV_Source for texture baking!)
    col_juego = bpy.data.collections["06 Malla de juego"]
    depsgraph = bpy.context.evaluated_depsgraph_get()

    combined_bm = bmesh.new()
    src_uv_layer = combined_bm.loops.layers.uv.new("UV_Source")
    mat_list = []
    mat_to_idx = {}

    def get_mat_index(m: bpy.types.Material) -> int:
        if m is None:
            m = mats["jersey_base"]
        if m.name not in mat_to_idx:
            mat_to_idx[m.name] = len(mat_list)
            mat_list.append(m)
        return mat_to_idx[m.name]

    source_objects = list(col_cuerpo.objects) + list(col_equipo.objects)
    w_layer = combined_bm.verts.layers.int.new("w_cat")

    for src_ob in source_objects:
        if src_ob.type not in ("MESH", "CURVE"):
            continue
        eval_ob = src_ob.evaluated_get(depsgraph)
        temp_me = eval_ob.to_mesh()
        if not temp_me or len(temp_me.polygons) == 0:
            eval_ob.to_mesh_clear()
            continue

        part_bm = bmesh.new()
        part_bm.from_mesh(temp_me)
        eval_ob.to_mesh_clear()

        part_uv = part_bm.loops.layers.uv.active
        bmesh.ops.transform(part_bm, matrix=src_ob.matrix_world, verts=part_bm.verts)
        bmesh.ops.remove_doubles(part_bm, verts=part_bm.verts, dist=1e-5)

        b_edges = [e for e in part_bm.edges if e.is_boundary]
        if b_edges:
            bmesh.ops.holes_fill(part_bm, edges=b_edges, sides=64)

        bmesh.ops.triangulate(part_bm, faces=part_bm.faces)
        d_faces = [f for f in part_bm.faces if f.calc_area() <= 1e-8]
        if d_faces:
            bmesh.ops.delete(part_bm, geom=d_faces, context="FACES")
        l_verts = [v for v in part_bm.verts if not v.link_faces]
        if l_verts:
            bmesh.ops.delete(part_bm, geom=l_verts, context="VERTS")
        bmesh.ops.recalc_face_normals(part_bm, faces=part_bm.faces)

        local_mats = list(src_ob.data.materials) if len(src_ob.data.materials) > 0 else [mats["jersey_base"]]
        local_to_global_mat = [get_mat_index(m) for m in local_mats]

        nm = src_ob.name
        cat_id = 0
        if any(nm.startswith(p) for p in ("Barba |", "Ceja ", "Rostro |", "Ojo ", "Iris ", "Pupila ", "Oreja ", "Párpado", "Labio", "Línea de labios", "Gafas |")):
            cat_id = 1  # HEAD_ANATOMY + SUNGLASSES
        elif nm.startswith("Cuello"):
            cat_id = 12  # NECK_ANATOMY
        elif nm.startswith("Jersey | cuello"):
            cat_id = 2  # NECK_COLLAR
        elif nm.startswith("Mochila munición"):
            cat_id = 4  # LUMBAR_PACK (rides with Hips/Spine)
        elif any(nm.startswith(p) for p in ("Cinturón", "Portacargador 556", "Cargador 556", "Cuchillo")):
            cat_id = 4  # BELT_GEAR
        elif nm.startswith("Cadena"):
            cat_id = 13  # WALLET_CHAIN_L
        elif nm.startswith("Reloj"):
            cat_id = 14  # WRISTWATCH_L
        elif nm.startswith("Pantalón | bolsillo cargo"):
            cat_id = 15 if ".L" in nm else 16  # CARGO_POCKET L/R
        elif nm.startswith("Pantalón | refuerzo rodilla") or nm.startswith("Pantalón | banda rodilla"):
            cat_id = 6 if ".L" in nm else 7  # KNEE_REINFORCEMENT L/R
        elif nm.startswith("Jersey | torso") or nm == "Abdomen":
            cat_id = 8  # TORSO_JERSEY
        elif nm.startswith("Jersey | manga"):
            cat_id = 9 if ".L" in nm else 10  # SLEEVE L/R
        elif nm.startswith("Bota") or nm.startswith("Cordón"):
            cat_id = 11  # BOOT

        v_map = {}
        for v in part_bm.verts:
            nv = combined_bm.verts.new(v.co)
            nv[w_layer] = cat_id
            v_map[v.index] = nv

        for f in part_bm.faces:
            try:
                nf = combined_bm.faces.new([v_map[v.index] for v in f.verts])
                slot_i = f.material_index if 0 <= f.material_index < len(local_to_global_mat) else 0
                nf.material_index = local_to_global_mat[slot_i]
                nf.smooth = True
                if part_uv is not None:
                    for old_loop, new_loop in zip(f.loops, nf.loops):
                        new_loop[src_uv_layer].uv = old_loop[part_uv].uv.copy()
            except ValueError:
                pass
        part_bm.free()

    clean_combined_mesh_for_qa(combined_bm)
    combined_bm.verts.ensure_lookup_table()
    final_w_cats = [v[w_layer] for v in combined_bm.verts]

    game_me = bpy.data.meshes.new("Rifleman_Body")
    combined_bm.to_mesh(game_me)
    combined_bm.free()

    for m in mat_list:
        game_me.materials.append(m)

    game_ob = bpy.data.objects.new("Rifleman_Body", game_me)
    col_juego.objects.link(game_ob)

    # Wire UV_Source explicitly into image-mapped procedural materials so Smart UV doesn't disrupt source artwork during bake!
    for m in (mats["jersey_12_front"], mats["jersey_12_back"], mats["piel_tatuada"]):
        nt = m.node_tree
        uv_node = nt.nodes.new("ShaderNodeUVMap")
        uv_node.uv_map = "UV_Source"
        tex_node = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        nt.links.new(uv_node.outputs["UV"], tex_node.inputs["Vector"])

    # Assign vertex groups (Humanoid bones, max 3 influences, normalized)
    for bname in vg_names:
        game_ob.vertex_groups.new(name=bname)

    arm_bone_names = {
        "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand",
    } | {b for b in vg_names if "Thumb" in b or "Index" in b or "Middle" in b or "Ring" in b or "Little" in b}

    for v_idx, v in enumerate(game_me.vertices):
        co = v.co
        cat = final_w_cats[v_idx] if v_idx < len(final_w_cats) else 0
        if cat == 1:
            w_h = smoothstep(1.55, 1.62, co.z)
            w_dict = {"Head": 1.0} if w_h >= 0.98 else {"Head": w_h, "Neck": 1.0 - w_h}
        elif cat == 2:
            w_n = smoothstep(1.49, 1.59, co.z)
            w_dict = {"Neck": 0.45 + 0.45 * w_n, "Chest": 0.55 - 0.45 * w_n}
        elif cat == 12:
            if co.z < 1.56:
                t_n = smoothstep(1.48, 1.56, co.z)
                w_dict = {"Chest": 1.0 - t_n, "Neck": t_n}
            else:
                t_h = smoothstep(1.59, 1.66, co.z)
                w_dict = {"Neck": 1.0 - t_h, "Head": t_h}
        elif cat == 4:
            # Belt, mag pouches, knife, and low lumbar ammo pack ride smoothly between Hips & Spine
            t_sp = smoothstep(1.06, 1.18, co.z)
            w_dict = {"Hips": 0.85 - 0.35 * t_sp, "Spine": 0.15 + 0.35 * t_sp}
        elif cat == 13:
            w_leg = smoothstep(1.02, 0.88, co.z)
            w_dict = {"LeftUpperLeg": 0.25 + 0.55 * w_leg, "Hips": 0.75 - 0.55 * w_leg}
        elif cat == 14:
            w_dict = {"LeftLowerArm": 0.78, "LeftHand": 0.22}
        elif cat == 15 or cat == 16 or cat == 6 or cat == 7:
            # Surface-conforming cargo pockets and knee patches inherit exact leg KD-tree weights below
            neighbors = kd.find_n(co, 4)
            accum = {}
            w_sum = 0.0
            for _, sample_idx, dist in neighbors:
                inv_d = 1.0 / max(dist, 0.002)
                w_sum += inv_d
                for bname, bw in body_skin_samples[sample_idx][1].items():
                    if bname not in arm_bone_names:
                        accum[bname] = accum.get(bname, 0.0) + bw * inv_d
            w_dict = {k: val / w_sum for k, val in accum.items()} if w_sum > 0 else {"Hips": 1.0}
        elif cat in (9, 10) or (cat == 8 and co.z >= 1.24) or (cat == 0 and 0.175 <= abs(co.x) < 0.395 and 1.24 < co.z < 1.57):
            # Shared continuous shoulder-arm weight function ONLY above z=1.24 (lower jersey hem stays cleanly on Hips/Spine!)
            ax = abs(co.x)
            if ax < 0.175 and cat == 8:
                if co.z < 1.29:
                    t_c = smoothstep(1.11, 1.29, co.z)
                    w_dict = {"Spine": 1.0 - t_c, "Chest": t_c}
                else:
                    t_n = smoothstep(1.49, 1.59, co.z)
                    w_dict = {"Chest": 1.0 - 0.55 * t_n, "Neck": 0.55 * t_n}
            elif ax < 0.268:
                side_p = "Left" if co.x >= 0.0 else "Right"
                t_arm = smoothstep(0.175, 0.268, ax)
                w_chest = (1.0 - t_arm) * (0.72 if co.z >= 1.29 else 0.45)
                w_spine = (1.0 - t_arm) * (0.0 if co.z >= 1.29 else 0.27)
                w_sh = 0.28 + 0.20 * math.sin(math.pi * t_arm)
                w_ua = 0.72 * t_arm
                w_dict = {f"{side_p}UpperArm": w_ua, f"{side_p}Shoulder": w_sh, "Chest": w_chest}
                if w_spine > 0.01:
                    w_dict["Spine"] = w_spine
            else:
                side_p = "Left" if co.x >= 0.0 else "Right"
                t_sh = smoothstep(0.298, 0.258, ax)
                t_lo = smoothstep(0.335, 0.415, ax)
                w_dict = {
                    f"{side_p}UpperArm": max(0.20, 1.0 - 0.18 * t_sh - 0.36 * t_lo),
                    f"{side_p}Shoulder": 0.18 * t_sh,
                    f"{side_p}LowerArm": 0.36 * t_lo,
                }
        elif cat == 8:
            # Lower jersey torso (z < 1.24): pure torso Spine/Hips weights so arms never pull the jersey hem
            if co.z < 1.07:
                t_s = smoothstep(0.95, 1.07, co.z)
                w_dict = {"Hips": 1.0 - t_s, "Spine": t_s}
            else:
                t_c = smoothstep(1.11, 1.29, co.z)
                w_dict = {"Spine": 1.0 - t_c, "Chest": t_c}
        else:
            neighbors = kd.find_n(co, 4)
            accum = {}
            w_sum = 0.0
            for _, sample_idx, dist in neighbors:
                inv_d = 1.0 / max(dist, 0.002)
                w_sum += inv_d
                for bname, bw in body_skin_samples[sample_idx][1].items():
                    accum[bname] = accum.get(bname, 0.0) + bw * inv_d
            w_dict = {k: val / w_sum for k, val in accum.items()}
            if cat == 11:
                for side_p in ("Left", "Right"):
                    toe_k = f"{side_p}Toes"
                    foot_k = f"{side_p}Foot"
                    if toe_k in w_dict:
                        w_dict[foot_k] = w_dict.get(foot_k, 0.0) + w_dict.pop(toe_k)
                for ab in list(w_dict.keys()):
                    if ab in arm_bone_names:
                        w_dict.pop(ab, None)
            elif co.z < 1.02 and abs(co.x) < 0.28:
                for ab in list(w_dict.keys()):
                    if ab in arm_bone_names:
                        w_dict.pop(ab, None)

        top = sorted([(k, val) for k, val in w_dict.items() if val > 1e-4], key=lambda item: item[1], reverse=True)[:3]
        if not top:
            top = [("Chest", 1.0)]
        tot = sum(val for _, val in top)
        for bname, val in top:
            game_ob.vertex_groups[bname].add([v_idx], val / tot, "REPLACE")

    arm_mod = game_ob.modifiers.new(name="Humanoid", type="ARMATURE")
    arm_mod.object = rig

    # Create final bake UVMap (keep UV_Source for procedural texture lookup during baking!)
    bake_uv = game_me.uv_layers.new(name="UVMap")
    game_me.uv_layers.active = bake_uv
    game_me.uv_layers.active_index = list(game_me.uv_layers).index(bake_uv)

    for o in bpy.context.selected_objects:
        o.select_set(False)
    game_ob.select_set(True)
    bpy.context.view_layer.objects.active = game_ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    col_cuerpo.hide_viewport = True
    col_cuerpo.hide_render = True
    col_equipo.hide_viewport = True
    col_equipo.hide_render = True
    col_juego.hide_viewport = False
    col_juego.hide_render = False
    game_ob.hide_viewport = False
    game_ob.hide_render = False

    if args.silhouette_only:
        render_review_shots(rig, game_ob, prefix="prebake")
        bpy.ops.wm.save_as_mainfile(filepath=str(RIFLEMAN_BLEND))
        print(
            "@@JSON@@"
            + json.dumps(
                {
                    "mode": "silhouette_only",
                    "blend": str(RIFLEMAN_BLEND),
                    "verts": len(game_me.vertices),
                    "tris": len(game_me.polygons),
                    "dimensions": [round(v, 4) for v in game_ob.dimensions],
                    "rig_height": round(rig.dimensions.z, 4),
                }
            )
        )
        return

    # Bake 2048x2048 PBR maps in Cycles onto UVMap
    scene = bpy.context.scene
    prev_engine = scene.render.engine
    prev_view_transform = scene.view_settings.view_transform
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 32
    scene.render.bake.margin = 4
    scene.view_settings.view_transform = "Standard"

    res = 2048
    baked_images = {}
    map_specs = [
        ("Albedo", "T_Rifleman_Albedo", "sRGB"),
        ("Normal", "T_Rifleman_Normal", "Non-Color"),
        ("Roughness", "T_Rifleman_Roughness", "Non-Color"),
        ("AO", "T_Rifleman_AO", "Non-Color"),
        ("Metallic", "T_Rifleman_Metallic", "Non-Color"),
    ]
    for key, img_name, cspace in map_specs:
        old = bpy.data.images.get(img_name)
        if old:
            bpy.data.images.remove(old)
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=True)
        img.colorspace_settings.name = cspace
        baked_images[key] = img

    def set_active_bake_image(target_img: bpy.types.Image):
        for m in mat_list:
            nt = m.node_tree
            tnode = nt.nodes.get("Destino bake Fusilero") or nt.nodes.new("ShaderNodeTexImage")
            tnode.name = "Destino bake Fusilero"
            tnode.image = target_img
            for n in nt.nodes:
                n.select = False
            tnode.select = True
            nt.nodes.active = tnode

    set_active_bake_image(baked_images["Normal"])
    bpy.ops.object.bake(type="NORMAL", margin=4)

    set_active_bake_image(baked_images["Roughness"])
    bpy.ops.object.bake(type="ROUGHNESS", margin=4)

    set_active_bake_image(baked_images["AO"])
    bpy.ops.object.bake(type="AO", margin=4)

    saved_surface_links = []
    for m in mat_list:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        em = nt.nodes.new("ShaderNodeEmission")
        em.name = "TempBakeEmit"
        if bsdf.inputs["Base Color"].is_linked:
            src_sock = bsdf.inputs["Base Color"].links[0].from_socket
            nt.links.new(src_sock, em.inputs["Color"])
        else:
            em.inputs["Color"].default_value = bsdf.inputs["Base Color"].default_value
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        saved_surface_links.append((m, bsdf, out, em))

    set_active_bake_image(baked_images["Albedo"])
    bpy.ops.object.bake(type="EMIT", margin=4)

    for m, bsdf, out, em in saved_surface_links:
        nt = m.node_tree
        for l in list(em.inputs["Color"].links):
            nt.links.remove(l)
        mv = float(bsdf.inputs["Metallic"].default_value)
        em.inputs["Color"].default_value = (mv, mv, mv, 1.0)

    set_active_bake_image(baked_images["Metallic"])
    bpy.ops.object.bake(type="EMIT", margin=4)

    for m, bsdf, out, em in saved_surface_links:
        nt = m.node_tree
        nt.nodes.remove(em)
        tnode = nt.nodes.get("Destino bake Fusilero")
        if tnode:
            nt.nodes.remove(tnode)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for key, img_name, _ in map_specs:
        img = baked_images[key]
        out_path = UNITY_CHAR_DIR / f"{img_name}.png"
        img.filepath_raw = str(out_path)
        img.file_format = "PNG"
        img.save()

    # Fast numpy packing for Unity URP MetallicSmoothness (R=Metallic, A=1-Roughness)
    rough_arr = np.empty(res * res * 4, dtype=np.float32)
    metal_arr = np.empty(res * res * 4, dtype=np.float32)
    baked_images["Roughness"].pixels.foreach_get(rough_arr)
    baked_images["Metallic"].pixels.foreach_get(metal_arr)
    rough_arr = rough_arr.reshape(-1, 4)
    metal_arr = metal_arr.reshape(-1, 4)

    urp_arr = np.empty_like(rough_arr)
    urp_arr[:, 0] = metal_arr[:, 0]
    urp_arr[:, 1] = metal_arr[:, 0]
    urp_arr[:, 2] = metal_arr[:, 0]
    urp_arr[:, 3] = np.clip(1.0 - rough_arr[:, 0], 0.0, 1.0)

    urp_name = "T_Rifleman_UnitySmoothness"
    if bpy.data.images.get(urp_name):
        bpy.data.images.remove(bpy.data.images[urp_name])
    urp_img = bpy.data.images.new(urp_name, width=res, height=res, alpha=True)
    urp_img.colorspace_settings.name = "Non-Color"
    urp_img.pixels.foreach_set(urp_arr.ravel())
    urp_path = UNITY_CHAR_DIR / f"{urp_name}.png"
    urp_img.filepath_raw = str(urp_path)
    urp_img.file_format = "PNG"
    urp_img.save()

    # Remove auxiliary UV_Source from final game mesh so only one clean UVMap exports to Unity
    uv_src = game_me.uv_layers.get("UV_Source")
    if uv_src:
        game_me.uv_layers.remove(uv_src)
    game_me.uv_layers.active = game_me.uv_layers["UVMap"]

    # Assign single baked PBR material M_Rifleman_Body
    m_game = bpy.data.materials.get("M_Rifleman_Body") or bpy.data.materials.new("M_Rifleman_Body")
    nt = m_game.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    n_alb = nt.nodes.new("ShaderNodeTexImage")
    n_alb.image = baked_images["Albedo"]
    n_rgh = nt.nodes.new("ShaderNodeTexImage")
    n_rgh.image = baked_images["Roughness"]
    n_met = nt.nodes.new("ShaderNodeTexImage")
    n_met.image = baked_images["Metallic"]
    n_nrm = nt.nodes.new("ShaderNodeTexImage")
    n_nrm.image = baked_images["Normal"]
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.85

    nt.links.new(n_alb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(n_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(n_met.outputs["Color"], bsdf.inputs["Metallic"])
    nt.links.new(n_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    game_me.materials.clear()
    game_me.materials.append(m_game)
    for p in game_me.polygons:
        p.material_index = 0

    scene.render.engine = prev_engine
    scene.view_settings.view_transform = prev_view_transform

    col_rev = bpy.data.collections.get("05 Revisión")
    if col_rev:
        for cam_ob in col_rev.objects:
            if cam_ob.type == "CAMERA":
                cam_ob.location.z *= KZ
                if cam_ob.data.type == "ORTHO":
                    cam_ob.data.ortho_scale *= 1.08

    # Render final baked Blender review shots
    render_review_shots(rig, game_ob, prefix="blender")

    rig.data.pose_position = "POSE"
    scene.frame_set(1)
    bpy.context.view_layer.update()

    bpy.ops.wm.save_as_mainfile(filepath=str(RIFLEMAN_BLEND))

    for o in bpy.context.selected_objects:
        o.select_set(False)
    rig.select_set(True)
    game_ob.select_set(True)
    bpy.context.view_layer.objects.active = rig

    bpy.ops.export_scene.fbx(
        filepath=str(EXPORT_FBX),
        use_selection=True,
        object_types={"ARMATURE", "MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_triangles=True,
        use_tspace=True,
        add_leaf_bones=False,
        use_armature_deform_only=True,
        armature_nodetype="NULL",
        use_custom_props=False,
        bake_anim=False,
        apply_scale_options="FBX_SCALE_ALL",
        bake_space_transform=False,
        axis_forward="-Z",
        axis_up="Y",
        path_mode="AUTO",
    )
    shutil.copy2(EXPORT_FBX, UNITY_CHAR_DIR / "Rifleman.fbx")

    print(
        "@@JSON@@"
        + json.dumps(
            {
                "blend": str(RIFLEMAN_BLEND),
                "fbx": str(EXPORT_FBX),
                "unity_fbx": str(UNITY_CHAR_DIR / "Rifleman.fbx"),
                "verts": len(game_me.vertices),
                "tris": len(game_me.polygons),
                "dimensions": [round(v, 4) for v in game_ob.dimensions],
                "rig_height": round(rig.dimensions.z, 4),
            }
        )
    )


if __name__ == "__main__":
    main()
