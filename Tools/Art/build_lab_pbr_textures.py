"""Generate 6 seamless 2048x2048 clinical/brutalist/rooftop PBR texture sets for Mission05.

Run with Blender's embedded Python (numpy built-in, zero external dependencies):
  & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\5.2\\python\\bin\\python.exe" Tools/Art/build_lab_pbr_textures.py

Outputs 18 PNGs (BaseColor sRGB, Normal OpenGL, Surface RGBA [R=Metallic, G=AO, A=Smoothness])
into Game/Assets/_Project/Art/Environment/Lab/Textures/Surfaces/.
"""

import os
import struct
import zlib
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(
    ROOT, "Game", "Assets", "_Project", "Art", "Environment", "Lab", "Textures", "Surfaces"
)
SIZE = 2048


def _chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def _save_png_bytes(path, w, h, color_type, raw_bytes):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, color_type, 0, 0, 0)
    idat = zlib.compress(raw_bytes, level=5)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(_chunk(b"IHDR", ihdr))
        f.write(_chunk(b"IDAT", idat))
        f.write(_chunk(b"IEND", b""))


def write_png_rgb(path, rgb_u8):
    h, w, _ = rgb_u8.shape
    rows = np.empty((h, w * 3 + 1), dtype=np.uint8)
    rows[:, 0] = 0
    rows[:, 1:] = rgb_u8.reshape(h, w * 3)
    _save_png_bytes(path, w, h, 2, rows.tobytes())


def write_png_rgba(path, rgba_u8):
    h, w, _ = rgba_u8.shape
    rows = np.empty((h, w * 4 + 1), dtype=np.uint8)
    rows[:, 0] = 0
    rows[:, 1:] = rgba_u8.reshape(h, w * 4)
    _save_png_bytes(path, w, h, 6, rows.tobytes())


def tileable_value_noise(n, freq_x, freq_y, rng):
    grid = rng.random((freq_y, freq_x), dtype=np.float32)
    ys = (np.arange(n, dtype=np.float32) / n) * freq_y
    xs = (np.arange(n, dtype=np.float32) / n) * freq_x
    y0 = np.floor(ys).astype(np.int32) % freq_y
    x0 = np.floor(xs).astype(np.int32) % freq_x
    y1 = (y0 + 1) % freq_y
    x1 = (x0 + 1) % freq_x
    fy = ys - np.floor(ys)
    fx = xs - np.floor(xs)
    sy = (fy * fy * (3.0 - 2.0 * fy))[:, None]
    sx = (fx * fx * (3.0 - 2.0 * fx))[None, :]
    v00 = grid[np.ix_(y0, x0)]
    v10 = grid[np.ix_(y0, x1)]
    v01 = grid[np.ix_(y1, x0)]
    v11 = grid[np.ix_(y1, x1)]
    return (v00 * (1.0 - sx) + v10 * sx) * (1.0 - sy) + (v01 * (1.0 - sx) + v11 * sx) * sy


def fbm(n, octaves, rng):
    acc = np.zeros((n, n), dtype=np.float32)
    wsum = 0.0
    for fx, fy, w in octaves:
        acc += tileable_value_noise(n, fx, fy, rng) * w
        wsum += w
    return acc / max(wsum, 1e-6)


def height_to_normal_opengl(h, strength=2.4):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    # OpenGL tangent space: +X right, +Y up (image row decreases upward)
    nx = -dx
    ny = dy
    nz = np.ones_like(h, dtype=np.float32)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([(nx * inv) * 0.5 + 0.5, (ny * inv) * 0.5 + 0.5, (nz * inv) * 0.5 + 0.5], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def save_set(prefix, base_rgb, height, metallic, ao, smoothness, norm_strength=2.4):
    bc = np.clip(base_rgb * 255.0, 0, 255).astype(np.uint8)
    nm = height_to_normal_opengl(height, norm_strength)
    surf = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)
    surf[:, :, 0] = np.clip(metallic * 255.0, 0, 255).astype(np.uint8)
    surf[:, :, 1] = np.clip(ao * 255.0, 0, 255).astype(np.uint8)
    surf[:, :, 2] = 0
    surf[:, :, 3] = np.clip(smoothness * 255.0, 0, 255).astype(np.uint8)
    write_png_rgb(os.path.join(OUT_DIR, f"{prefix}_BaseColor.png"), bc)
    write_png_rgb(os.path.join(OUT_DIR, f"{prefix}_Normal.png"), nm)
    write_png_rgba(os.path.join(OUT_DIR, f"{prefix}_Surface.png"), surf)
    print(f"Saved PBR set: {prefix}")


def build_epoxy_floor(rng):
    # Cleanroom clinical poured epoxy floor with subtle expansion joints, wear scuffs and damp sheen
    n = SIZE
    macro = fbm(n, [(4, 4, 0.45), (10, 10, 0.30), (28, 28, 0.15), (96, 96, 0.10)], rng)
    scuff = fbm(n, [(16, 16, 0.5), (64, 64, 0.35), (180, 180, 0.15)], rng)
    ys = np.arange(n, dtype=np.float32)[:, None] / n
    xs = np.arange(n, dtype=np.float32)[None, :] / n

    # 4x4 clinical epoxy floor tile joints
    gx = np.abs((xs * 4.0) - np.round(xs * 4.0))
    gy = np.abs((ys * 4.0) - np.round(ys * 4.0))
    joint = np.maximum(np.exp(-((gx * 420.0) ** 2)), np.exp(-((gy * 420.0) ** 2)))

    # Subtle bio-safety stripe along 1 edge band for visual interest
    base = np.zeros((n, n, 3), dtype=np.float32)
    base[:, :, 0] = 0.56 + (macro - 0.5) * 0.12 - scuff * 0.08
    base[:, :, 1] = 0.60 + (macro - 0.5) * 0.12 - scuff * 0.08
    base[:, :, 2] = 0.62 + (macro - 0.5) * 0.11 - scuff * 0.07
    # Darken grout joints
    base *= (1.0 - joint[:, :, None] * 0.45)

    h = 0.55 + macro * 0.12 + scuff * 0.06 - joint * 0.35
    metallic = np.full((n, n), 0.02, dtype=np.float32)
    ao = np.clip(1.0 - joint * 0.45 - scuff * 0.08, 0.35, 1.0)
    # Glossy epoxy contrast: clean glossy zones vs matte scuffed traffic patches
    smooth = np.clip(0.68 - scuff * 0.34 - joint * 0.45 + (macro - 0.5) * 0.14, 0.12, 0.86)
    save_set("T_LabEpoxy_Floor", base, h, metallic, ao, smooth, norm_strength=2.8)


def build_clinical_wall(rng):
    # Cleanroom architectural wall panels (4x2 modular ceramic/enamel plates + recessed seams + stainless rail)
    n = SIZE
    macro = fbm(n, [(4, 4, 0.45), (12, 12, 0.30), (40, 40, 0.15), (128, 128, 0.10)], rng)
    grime = fbm(n, [(8, 4, 0.55), (24, 12, 0.30), (72, 36, 0.15)], rng)
    ys = np.arange(n, dtype=np.float32)[:, None] / n
    xs = np.arange(n, dtype=np.float32)[None, :] / n

    gx = np.abs((xs * 4.0) - np.round(xs * 4.0))
    gy = np.abs((ys * 2.0) - np.round(ys * 2.0))
    seam = np.maximum(np.exp(-((gx * 340.0) ** 2)), np.exp(-((gy * 340.0) ** 2)))

    # Horizontal brushed-steel dado rail around y = 0.72 (lower third)
    dado = np.exp(-(((ys - 0.72) * 34.0) ** 2))
    # Subtle lower brutalist darker wainscot below y = 0.72
    lower = np.clip((ys - 0.72) * 40.0, 0.0, 1.0)

    base = np.zeros((n, n, 3), dtype=np.float32)
    upper_r = 0.72 + (macro - 0.5) * 0.09 - grime * 0.09
    upper_g = 0.75 + (macro - 0.5) * 0.09 - grime * 0.09
    upper_b = 0.76 + (macro - 0.5) * 0.08 - grime * 0.08
    low_r = 0.38 + (macro - 0.5) * 0.10 - grime * 0.07
    low_g = 0.42 + (macro - 0.5) * 0.10 - grime * 0.07
    low_b = 0.45 + (macro - 0.5) * 0.09 - grime * 0.06

    base[:, :, 0] = upper_r * (1.0 - lower) + low_r * lower
    base[:, :, 1] = upper_g * (1.0 - lower) + low_g * lower
    base[:, :, 2] = upper_b * (1.0 - lower) + low_b * lower

    # Metallic dado band
    base = base * (1.0 - dado[:, :, None]) + np.array([0.62, 0.65, 0.68], dtype=np.float32) * dado[:, :, None]
    base *= (1.0 - seam[:, :, None] * 0.52)

    h = 0.52 + macro * 0.10 - seam * 0.36 + dado * 0.24
    metallic = np.clip(dado * 0.85, 0.0, 0.90)
    ao = np.clip(1.0 - seam * 0.50 - grime * 0.12, 0.35, 1.0)
    smooth = np.clip(0.48 - lower * 0.14 + dado * 0.28 - grime * 0.18 - seam * 0.30, 0.10, 0.80)
    save_set("T_LabClinical_Wall", base, h, metallic, ao, smooth, norm_strength=3.0)


def build_bio_grate_deck(rng):
    # Raised industrial cleanroom perforated steel grating for upper observation catwalk
    n = SIZE
    macro = fbm(n, [(6, 6, 0.5), (24, 24, 0.3), (96, 96, 0.2)], rng)
    ys = np.arange(n, dtype=np.float32)[:, None] / n
    xs = np.arange(n, dtype=np.float32)[None, :] / n

    # Tight steel bar mesh + diamond cross-tread
    bar_x = np.abs(np.sin(xs * np.pi * 32.0))
    bar_y = np.abs(np.sin(ys * np.pi * 32.0))
    grid_mask = np.clip(1.0 - np.minimum(bar_x, bar_y) * 3.8, 0.0, 1.0)
    diag = np.abs(np.sin((xs + ys) * np.pi * 48.0)) * np.abs(np.sin((xs - ys) * np.pi * 48.0))
    tread = np.clip(diag * 1.4, 0.0, 1.0) * (1.0 - grid_mask)

    base = np.zeros((n, n, 3), dtype=np.float32)
    steel = 0.30 + macro * 0.14 + grid_mask * 0.18 + tread * 0.08
    base[:, :, 0] = steel * 0.96
    base[:, :, 1] = steel * 1.00
    base[:, :, 2] = steel * 1.05

    h = 0.25 + grid_mask * 0.55 + tread * 0.22 + macro * 0.06
    metallic = np.clip(0.76 + grid_mask * 0.16, 0.0, 0.94)
    ao = np.clip(0.42 + grid_mask * 0.52 + tread * 0.14, 0.30, 1.0)
    smooth = np.clip(0.42 + grid_mask * 0.24 - (1.0 - macro) * 0.16, 0.14, 0.76)
    save_set("T_LabCatwalk_Grate", base, h, metallic, ao, smooth, norm_strength=4.0)


def build_lab_ceiling_acoustic(rng):
    # Recessed technical cleanroom ceiling panels with dark service channels
    n = SIZE
    macro = fbm(n, [(4, 4, 0.5), (16, 16, 0.3), (64, 64, 0.2)], rng)
    ys = np.arange(n, dtype=np.float32)[:, None] / n
    xs = np.arange(n, dtype=np.float32)[None, :] / n

    gx = np.abs((xs * 6.0) - np.round(xs * 6.0))
    gy = np.abs((ys * 6.0) - np.round(ys * 6.0))
    rib = np.maximum(np.exp(-((gx * 260.0) ** 2)), np.exp(-((gy * 260.0) ** 2)))

    base = np.zeros((n, n, 3), dtype=np.float32)
    val = 0.34 + (macro - 0.5) * 0.10 - rib * 0.14
    base[:, :, 0] = val * 0.95
    base[:, :, 1] = val * 0.99
    base[:, :, 2] = val * 1.04

    h = 0.45 + macro * 0.08 + rib * 0.35
    metallic = np.clip(0.18 + rib * 0.55, 0.0, 0.80)
    ao = np.clip(0.92 - rib * 0.32, 0.45, 1.0)
    smooth = np.clip(0.24 + rib * 0.28, 0.10, 0.60)
    save_set("T_LabCeiling_Panels", base, h, metallic, ao, smooth, norm_strength=2.6)


def build_rooftop_concrete(rng):
    # Sun-weathered brutalist rooftop membrane & poured concrete slabs with tar seams & lichen
    n = SIZE
    macro = fbm(n, [(4, 4, 0.40), (12, 12, 0.30), (36, 36, 0.18), (128, 128, 0.12)], rng)
    grit = fbm(n, [(48, 48, 0.55), (160, 160, 0.45)], rng)
    ys = np.arange(n, dtype=np.float32)[:, None] / n
    xs = np.arange(n, dtype=np.float32)[None, :] / n

    gx = np.abs((xs * 4.0) - np.round(xs * 4.0))
    gy = np.abs((ys * 4.0) - np.round(ys * 4.0))
    tar = np.maximum(np.exp(-((gx * 280.0) ** 2)), np.exp(-((gy * 280.0) ** 2)))

    base = np.zeros((n, n, 3), dtype=np.float32)
    v = 0.46 + (macro - 0.5) * 0.18 + (grit - 0.5) * 0.08
    base[:, :, 0] = v * 0.99
    base[:, :, 1] = v * 1.00
    base[:, :, 2] = v * 0.98
    # Dark tar expansion joints
    base = base * (1.0 - tar[:, :, None] * 0.72)

    h = 0.50 + macro * 0.18 + grit * 0.14 - tar * 0.26
    metallic = np.zeros((n, n), dtype=np.float32)
    ao = np.clip(1.0 - tar * 0.50 - (1.0 - grit) * 0.12, 0.35, 1.0)
    smooth = np.clip(0.16 + tar * 0.38 + (macro - 0.5) * 0.12, 0.08, 0.62)
    save_set("T_LabRooftop_Concrete", base, h, metallic, ao, smooth, norm_strength=3.4)


def build_helipad_tarmac(rng):
    # Dedicated non-tiling 2048px Rooftop Helipad deck texture with crisp weathered aviation ring & H marking
    n = SIZE
    macro = fbm(n, [(6, 6, 0.45), (18, 18, 0.30), (64, 64, 0.15), (192, 192, 0.10)], rng)
    grit = fbm(n, [(64, 64, 0.5), (192, 192, 0.5)], rng)
    ys = np.arange(n, dtype=np.float32)[:, None] / n
    xs = np.arange(n, dtype=np.float32)[None, :] / n

    dx = xs - 0.5
    dy = ys - 0.5
    r = np.sqrt(dx * dx + dy * dy)

    # Outer yellow aviation circle (r = 0.36..0.41) & dashed outer hazard border
    ring = np.clip(1.0 - np.abs(r - 0.385) / 0.024, 0.0, 1.0)
    ring = np.clip((ring - 0.15) * 4.0, 0.0, 1.0)
    # Crisp centered H marking (vertical legs x = +-0.14, crossbar y = 0)
    leg_l = (np.abs(dx + 0.13) < 0.036) & (np.abs(dy) < 0.21)
    leg_r = (np.abs(dx - 0.13) < 0.036) & (np.abs(dy) < 0.21)
    bar_m = (np.abs(dx) < 0.14) & (np.abs(dy) < 0.036)
    h_mark = (leg_l | leg_r | bar_m).astype(np.float32)

    # Edge wear chipping on paint so it integrates naturally with tarmac
    paint_wear = np.clip((macro * 0.65 + grit * 0.35) * 1.45, 0.25, 1.0)
    ring *= paint_wear
    h_mark *= paint_wear

    # Dark asphalt/concrete helipad deck
    base = np.zeros((n, n, 3), dtype=np.float32)
    tarmac = 0.22 + (macro - 0.5) * 0.10 + (grit - 0.5) * 0.07
    base[:, :, 0] = tarmac * 0.96
    base[:, :, 1] = tarmac * 0.98
    base[:, :, 2] = tarmac * 1.02

    # Yellow aviation ring & off-white H paint
    yel = np.array([0.82, 0.62, 0.14], dtype=np.float32)
    wht = np.array([0.84, 0.85, 0.83], dtype=np.float32)
    base = base * (1.0 - ring[:, :, None]) + yel * ring[:, :, None]
    base = base * (1.0 - h_mark[:, :, None]) + wht * h_mark[:, :, None]

    # Subtle rotor-wash radial scorch/dust ring
    wash = np.exp(-(((r - 0.22) * 8.0) ** 2)) * 0.12
    base *= (1.0 - wash[:, :, None])

    h = 0.48 + macro * 0.14 + grit * 0.18 + (ring + h_mark) * 0.04
    metallic = np.zeros((n, n), dtype=np.float32)
    ao = np.clip(0.94 - (1.0 - grit) * 0.14 - wash * 0.5, 0.40, 1.0)
    smooth = np.clip(0.18 + (ring + h_mark) * 0.18 + (macro - 0.5) * 0.10, 0.08, 0.52)
    save_set("T_LabHelipad_Deck", base, h, metallic, ao, smooth, norm_strength=3.2)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rng = np.random.default_rng(20261206)
    build_epoxy_floor(rng)
    build_clinical_wall(rng)
    build_bio_grate_deck(rng)
    build_lab_ceiling_acoustic(rng)
    build_rooftop_concrete(rng)
    build_helipad_tarmac(rng)
    print("ALL_6_LAB_PBR_SETS_COMPLETE")


if __name__ == "__main__":
    main()
