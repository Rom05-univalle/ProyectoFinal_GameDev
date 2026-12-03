"""Generate 7 crisp, tileable 2048x2048 architectural/natural PBR texture sets for Mission04 ("Viaducto roto").

Run with Blender's embedded Python (has numpy 2.x built-in; zero external dependencies):
  & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\5.2\\python\\bin\\python.exe" Tools/Art/build_viaduct_pbr_textures.py

Outputs 21 PNGs (BaseColor sRGB, Normal OpenGL, Surface RGBA [R=Metallic, G=AO, A=Smoothness])
into Game/Assets/_Project/Art/Environment/Viaduct/Textures/Surfaces/.
"""

import math
import os
import struct
import zlib
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(
    ROOT, "Game", "Assets", "_Project", "Art", "Environment", "Viaduct", "Textures", "Surfaces"
)
SIZE = 2048


def write_png_rgb(path, rgb_u8):
    h, w, _ = rgb_u8.shape
    raw = np.concatenate([np.zeros((h, 1, 1), dtype=np.uint8), rgb_u8.reshape(h, w * 3, 1)], axis=1)
    # Faster row packing
    buf = bytearray()
    for y in range(h):
        buf.append(0)
        buf.extend(rgb_u8[y].tobytes())
    _save_png_bytes(path, w, h, 2, bytes(buf))


def write_png_rgba(path, rgba_u8):
    h, w, _ = rgba_u8.shape
    # Pack filter byte 0 per row vectorized
    rows = np.empty((h, w * 4 + 1), dtype=np.uint8)
    rows[:, 0] = 0
    rows[:, 1:] = rgba_u8.reshape(h, w * 4)
    _save_png_bytes(path, w, h, 6, rows.tobytes())


def write_png_rgb_fast(path, rgb_u8):
    h, w, _ = rgb_u8.shape
    rows = np.empty((h, w * 3 + 1), dtype=np.uint8)
    rows[:, 0] = 0
    rows[:, 1:] = rgb_u8.reshape(h, w * 3)
    _save_png_bytes(path, w, h, 2, rows.tobytes())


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


def tileable_value_noise(n, freq_x, freq_y, rng):
    """Exact seamless periodic 2D bicubic/smoothstep value noise on an (n x n) grid."""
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
    """octaves: list of (freq_x, freq_y, weight)."""
    acc = np.zeros((n, n), dtype=np.float32)
    wsum = 0.0
    for fx, fy, w in octaves:
        acc += tileable_value_noise(n, fx, fy, rng) * w
        wsum += w
    return acc / max(wsum, 1e-6)


def tileable_voronoi(n, cells_x, cells_y, rng, jitter=0.82):
    """Seamless periodic Voronoi F1, F2-F1, and cell_id on (n x n) grid."""
    px = rng.random((cells_y, cells_x), dtype=np.float32) * jitter + (1.0 - jitter) * 0.5
    py = rng.random((cells_y, cells_x), dtype=np.float32) * jitter + (1.0 - jitter) * 0.5
    cid = rng.random((cells_y, cells_x), dtype=np.float32)

    ys = (np.arange(n, dtype=np.float32) / n) * cells_y
    xs = (np.arange(n, dtype=np.float32) / n) * cells_x
    cy = np.floor(ys).astype(np.int32)
    cx = np.floor(xs).astype(np.int32)
    fy = (ys - cy)[:, None]
    fx = (xs - cx)[None, :]

    f1 = np.full((n, n), 1e9, dtype=np.float32)
    f2 = np.full((n, n), 1e9, dtype=np.float32)
    best_id = np.zeros((n, n), dtype=np.float32)

    for dy in (-1, 0, 1):
        ny = (cy + dy) % cells_y
        for dx in (-1, 0, 1):
            nx = (cx + dx) % cells_x
            rx = dx + px[np.ix_(ny, nx)] - fx
            ry = dy + py[np.ix_(ny, nx)] - fy
            d = np.sqrt(rx * rx + ry * ry)
            closer = d < f1
            second = (~closer) & (d < f2)
            f2 = np.where(closer, f1, np.where(second, d, f2))
            f1 = np.where(closer, d, f1)
            best_id = np.where(closer, cid[np.ix_(ny, nx)], best_id)
    return f1, f2 - f1, best_id


def height_to_normal_gl(h, strength=4.0):
    """Convert seamless heightmap (float32, 0..1) into OpenGL tangent-space Normal RGB uint8 (+Y up)."""
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    # Image row 0 = top (+V in Unity? Unity UV v=0 is bottom -> row 0 is top so +Y in OpenGL is -row!)
    nx = -dx
    ny = dy
    nz = np.ones_like(h, dtype=np.float32)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([(nx * inv_len) * 0.5 + 0.5, (ny * inv_len) * 0.5 + 0.5, (nz * inv_len) * 0.5 + 0.5], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def save_pbr_set(name, albedo_rgb01, height, metallic01, smoothness01, ao01, normal_strength=6.0):
    albedo_u8 = np.clip(albedo_rgb01 * 255.0, 0, 255).astype(np.uint8)
    normal_u8 = height_to_normal_gl(height, strength=normal_strength)
    surf = np.stack([
        np.clip(metallic01 * 255.0, 0, 255),
        np.clip(ao01 * 255.0, 0, 255),
        np.zeros_like(metallic01),
        np.clip(smoothness01 * 255.0, 0, 255),
    ], axis=-1).astype(np.uint8)
    write_png_rgb_fast(os.path.join(OUT_DIR, f"{name}_BaseColor.png"), albedo_u8)
    write_png_rgb_fast(os.path.join(OUT_DIR, f"{name}_Normal.png"), normal_u8)
    write_png_rgba(os.path.join(OUT_DIR, f"{name}_Surface.png"), surf)
    print(f"  [OK] {name} (2048x2048 BaseColor/Normal/Surface)")


# =====================================================================
# 1. T_ViaductDeck_Slabs — Poured Concrete Viaduct Deck w/ Expansion Joints
# =====================================================================
def gen_viaduct_deck_slabs():
    rng = np.random.default_rng(401)
    u = (np.arange(SIZE, dtype=np.float32) / SIZE)[None, :]
    v = (np.arange(SIZE, dtype=np.float32) / SIZE)[:, None]

    # 4x4 concrete deck slabs with subtle per-slab shade and slight running-bond offset
    gx, gy = 4, 4
    row = np.floor(v * gy).astype(np.int32)
    u_off = (u * gx + (row % 2) * 0.5) % gx
    col = np.floor(u_off).astype(np.int32)
    fx = u_off - col
    fy = v * gy - row

    edge_x = np.minimum(fx, 1.0 - fx)
    edge_y = np.minimum(fy, 1.0 - fy)
    edge = np.minimum(edge_x, edge_y)

    # Crisp dark tar expansion seam + chamfered slab shoulder
    seam = np.clip(1.0 - edge / 0.016, 0.0, 1.0)
    chamfer = np.clip((edge - 0.014) / 0.025, 0.0, 1.0)

    slab_rng = rng.uniform(-0.045, 0.045, size=(gy, gx)).astype(np.float32)
    slab_tint = slab_rng[row % gy, col % gx]

    # Multi-scale stone aggregate + fine sand + weathering blotches + meandering hairline cracks
    macro = fbm(SIZE, [(4, 4, 0.45), (8, 8, 0.30), (16, 16, 0.25)], rng)
    agg = fbm(SIZE, [(48, 48, 0.35), (128, 128, 0.35), (256, 256, 0.30)], rng)
    grit = tileable_value_noise(SIZE, 512, 512, rng)

    # Natural meandering concrete weathering streaks & subtle organic hairline cracks (domain-warped fBm)
    c_warp = fbm(SIZE, [(6, 6, 0.55), (16, 16, 0.45)], rng)
    c_field = fbm(SIZE, [(12, 12, 0.50), (32, 32, 0.30), (64, 64, 0.20)], rng)
    ridge = np.abs((c_field + (c_warp - 0.5) * 0.28) - 0.5)
    cracks = np.clip(1.0 - ridge / 0.0085, 0.0, 1.0) * np.clip((macro - 0.54) * 4.5, 0.0, 1.0) * 0.65

    # Subtle weathered oil/tire wear lanes & damp patches
    lane_wear = np.sin(u * 2.0 * math.pi * 2.0) * 0.5 + 0.5
    oil_stain = np.clip((macro - 0.58) * 3.0, 0.0, 1.0) * lane_wear * 0.45

    # Corner lifting-bolt pockets on slabs
    corner_d = np.sqrt((fx - 0.09) ** 2 + (fy - 0.09) ** 2)
    corner_d2 = np.sqrt((fx - 0.91) ** 2 + (fy - 0.91) ** 2)
    bolt = np.clip(1.0 - np.minimum(corner_d, corner_d2) / 0.018, 0.0, 1.0)

    # Heightmap
    h = 0.68 + (agg - 0.5) * 0.14 + (grit - 0.5) * 0.07 + (macro - 0.5) * 0.06
    h -= (1.0 - chamfer) * 0.12
    h -= seam * 0.42
    h -= cracks * 0.22
    h -= bolt * 0.18
    h = np.clip(h, 0.0, 1.0)

    # Rich cool weathered urban viaduct concrete albedo (distinct stone tone, not blurry grey!)
    base_r = 0.36 + slab_tint + (macro - 0.5) * 0.11 + (agg - 0.5) * 0.09 + (grit - 0.5) * 0.05
    base_g = 0.37 + slab_tint * 0.95 + (macro - 0.5) * 0.10 + (agg - 0.5) * 0.09 + (grit - 0.5) * 0.05
    base_b = 0.39 + slab_tint * 0.90 + (macro - 0.5) * 0.09 + (agg - 0.5) * 0.08 + (grit - 0.5) * 0.05

    # Slight warm rust/moss trace along expansion joints
    moss_edge = np.clip(1.0 - edge / 0.06, 0.0, 1.0) * np.clip((macro - 0.42) * 2.2, 0.0, 1.0) * 0.35
    base_r = base_r * (1.0 - moss_edge) + 0.18 * moss_edge
    base_g = base_g * (1.0 - moss_edge) + 0.22 * moss_edge
    base_b = base_b * (1.0 - moss_edge) + 0.14 * moss_edge

    # Dark tar seams, cracks, oil stains & bolt recesses
    darken = np.clip(1.0 - seam * 0.72 - cracks * 0.45 - oil_stain * 0.38 - bolt * 0.45, 0.14, 1.0)
    albedo = np.stack([base_r * darken, base_g * darken, base_b * darken], axis=-1)

    ao = np.clip(1.0 - seam * 0.78 - cracks * 0.42 - bolt * 0.55 - (1.0 - chamfer) * 0.15, 0.15, 1.0)
    smooth = np.clip(0.24 + (1.0 - agg) * 0.16 + oil_stain * 0.38 + seam * 0.25 - cracks * 0.12, 0.08, 0.82)
    metal = np.full((SIZE, SIZE), 0.02, dtype=np.float32)

    save_pbr_set("T_ViaductDeck_Slabs", albedo, h, metal, smooth, ao, normal_strength=7.5)


# =====================================================================
# 2. T_ViaductWall_Formwork — Brutalist Precast Concrete w/ Tie-Holes & Streaks
# =====================================================================
def gen_viaduct_wall_formwork():
    rng = np.random.default_rng(402)
    u = (np.arange(SIZE, dtype=np.float32) / SIZE)[None, :]
    v = (np.arange(SIZE, dtype=np.float32) / SIZE)[:, None]

    # 3 columns x 4 rows of architectural shuttered precast panels
    gx, gy = 3, 4
    col = np.floor(u * gx).astype(np.int32)
    row = np.floor(v * gy).astype(np.int32)
    fx = u * gx - col
    fy = v * gy - row

    edge_x = np.minimum(fx, 1.0 - fx)
    edge_y = np.minimum(fy, 1.0 - fy)
    seam = np.clip(1.0 - np.minimum(edge_x, edge_y * 1.15) / 0.018, 0.0, 1.0)
    bevel = np.clip((np.minimum(edge_x, edge_y) - 0.015) / 0.028, 0.0, 1.0)

    # Horizontal shuttering timber board-form imprints (6 boards per panel)
    board_f = (fy * 6.0) % 1.0
    board_line = np.clip(1.0 - np.minimum(board_f, 1.0 - board_f) / 0.045, 0.0, 1.0)
    board_grain = fbm(SIZE, [(16, 128, 0.55), (32, 256, 0.45)], rng)

    # 4 iconic brutalist circular form-tie bolt holes per panel + downward rust/rain drip streaks
    tie_holes = np.zeros((SIZE, SIZE), dtype=np.float32)
    drip_streaks = np.zeros((SIZE, SIZE), dtype=np.float32)
    for tx in (0.20, 0.80):
        for ty in (0.28, 0.72):
            d = np.sqrt(((fx - tx) * 1.0) ** 2 + ((fy - ty) * (gx / gy)) ** 2)
            tie_holes = np.maximum(tie_holes, np.clip(1.0 - d / 0.024, 0.0, 1.0))
            # Downward vertical drip streak below each tie hole (+row = downward in image coords!)
            dy_down = fy - ty
            in_drip = (dy_down > 0.0) & (dy_down < 0.34)
            dx_drip = np.abs(fx - tx)
            streak = np.where(in_drip, np.clip(1.0 - dx_drip / 0.026, 0.0, 1.0) * np.clip(1.0 - dy_down / 0.34, 0.0, 1.0), 0.0)
            drip_streaks = np.maximum(drip_streaks, streak)

    # Top-down rainwater runoff streaks across the concrete wall
    runoff = fbm(SIZE, [(24, 4, 0.55), (64, 8, 0.45)], rng)
    runoff_mask = np.clip((runoff - 0.48) * 2.4, 0.0, 1.0) * 0.35

    panel_rng = rng.uniform(-0.04, 0.04, size=(gy, gx)).astype(np.float32)
    panel_tint = panel_rng[row % gy, col % gx]
    agg = fbm(SIZE, [(32, 32, 0.35), (96, 96, 0.35), (256, 256, 0.30)], rng)
    pits = np.clip((tileable_value_noise(SIZE, 256, 256, rng) - 0.84) * 6.0, 0.0, 1.0)

    h = 0.72 + (board_grain - 0.5) * 0.07 + (agg - 0.5) * 0.11 - board_line * 0.08 - pits * 0.16
    h -= (1.0 - bevel) * 0.12 + seam * 0.46 + tie_holes * 0.42
    h = np.clip(h, 0.0, 1.0)

    # Warm brutalist limestone-gray architectural concrete
    r = 0.53 + panel_tint + (agg - 0.5) * 0.09 + (board_grain - 0.5) * 0.04
    g = 0.52 + panel_tint * 0.96 + (agg - 0.5) * 0.08 + (board_grain - 0.5) * 0.04
    b = 0.49 + panel_tint * 0.90 + (agg - 0.5) * 0.08 + (board_grain - 0.5) * 0.04

    # Rust-brown drip stains below form-tie holes
    drip_w = drip_streaks * (0.55 + 0.45 * agg) * 0.62
    r = r * (1.0 - drip_w) + 0.28 * drip_w
    g = g * (1.0 - drip_w) + 0.20 * drip_w
    b = b * (1.0 - drip_w) + 0.14 * drip_w

    # Darken reveals, tie holes, runoff streaks & air pockets
    dark = np.clip(1.0 - seam * 0.65 - tie_holes * 0.72 - board_line * 0.14 - runoff_mask - pits * 0.25, 0.16, 1.0)
    albedo = np.stack([r * dark, g * dark, b * dark], axis=-1)

    ao = np.clip(1.0 - seam * 0.80 - tie_holes * 0.85 - board_line * 0.18 - pits * 0.35, 0.12, 1.0)
    smooth = np.clip(0.20 + (1.0 - agg) * 0.14 + runoff_mask * 0.35 - seam * 0.12, 0.08, 0.62)
    metal = np.zeros((SIZE, SIZE), dtype=np.float32)

    save_pbr_set("T_ViaductWall_Formwork", albedo, h, metal, smooth, ao, normal_strength=7.5)


# =====================================================================
# 3. T_ViaductSteel_Riveted — Structural Painted Riveted Bridge Steel
# =====================================================================
def gen_viaduct_steel_riveted():
    rng = np.random.default_rng(403)
    u = (np.arange(SIZE, dtype=np.float32) / SIZE)[None, :]
    v = (np.arange(SIZE, dtype=np.float32) / SIZE)[:, None]

    # 2x4 heavy bolted bridge steel plates
    gx, gy = 2, 4
    col = np.floor(u * gx).astype(np.int32)
    row = np.floor(v * gy).astype(np.int32)
    fx = u * gx - col
    fy = v * gy - row

    edge_x = np.minimum(fx, 1.0 - fx)
    edge_y = np.minimum(fy, 1.0 - fy)
    seam = np.clip(1.0 - np.minimum(edge_x * 1.4, edge_y) / 0.015, 0.0, 1.0)

    # Raised 3D rivets along plate borders!
    rivets = np.zeros((SIZE, SIZE), dtype=np.float32)
    for rx in np.linspace(0.08, 0.92, 7):
        for ry in (0.09, 0.91):
            d = np.sqrt(((fx - rx) * 2.0) ** 2 + ((fy - ry) * 1.0) ** 2)
            rivets = np.maximum(rivets, np.clip(1.0 - (d / 0.036) ** 2, 0.0, 1.0))
    for ry in (0.36, 0.64):
        for rx in (0.05, 0.95):
            d = np.sqrt(((fx - rx) * 2.0) ** 2 + ((fy - ry) * 1.0) ** 2)
            rivets = np.maximum(rivets, np.clip(1.0 - (d / 0.036) ** 2, 0.0, 1.0))

    # Brushed rolled steel + paint chipping + rust oxidation along seams & rivet heads
    brush = fbm(SIZE, [(8, 96, 0.55), (16, 192, 0.45)], rng)
    wear = fbm(SIZE, [(8, 8, 0.45), (24, 24, 0.35), (64, 64, 0.20)], rng)
    plate_rng = rng.uniform(-0.025, 0.025, size=(gy, gx)).astype(np.float32)
    plate_tint = plate_rng[row % gy, col % gx]

    edge_proximity = np.clip(1.0 - np.minimum(edge_x * 1.4, edge_y) / 0.11, 0.0, 1.0)
    rust_mask = np.clip((wear + edge_proximity * 0.48 + rivets * 0.25 - 0.68) * 3.8, 0.0, 1.0)
    chip_mask = np.clip((edge_proximity * 0.55 + rivets * 0.35 + wear * 0.40 - 0.78) * 4.5, 0.0, 1.0) * (1.0 - rust_mask)

    h = 0.52 + (brush - 0.5) * 0.05 - seam * 0.38 + rivets * 0.34 - rust_mask * 0.07
    h = np.clip(h, 0.0, 1.0)

    # Painted dark industrial bridge blue-slate steel
    r = 0.16 + plate_tint + (brush - 0.5) * 0.04
    g = 0.20 + plate_tint + (brush - 0.5) * 0.04
    b = 0.24 + plate_tint + (brush - 0.5) * 0.05

    # Exposed metallic gunmetal chips
    r = r * (1.0 - chip_mask) + 0.42 * chip_mask
    g = g * (1.0 - chip_mask) + 0.44 * chip_mask
    b = b * (1.0 - chip_mask) + 0.46 * chip_mask

    # Burnt-orange oxide rust along rivets & plate edges
    r = r * (1.0 - rust_mask) + (0.34 + 0.10 * wear) * rust_mask
    g = g * (1.0 - rust_mask) + (0.16 + 0.05 * wear) * rust_mask
    b = b * (1.0 - rust_mask) + (0.09 + 0.03 * wear) * rust_mask

    dark = np.clip(1.0 - seam * 0.78, 0.18, 1.0)
    albedo = np.stack([r * dark, g * dark, b * dark], axis=-1)

    ao = np.clip(1.0 - seam * 0.85 - np.clip(rivets * (1.0 - rivets) * 3.5, 0.0, 0.45), 0.15, 1.0)
    metal = np.clip(0.55 + chip_mask * 0.38 - rust_mask * 0.45, 0.08, 0.95)
    smooth = np.clip(0.38 + chip_mask * 0.32 + (brush - 0.5) * 0.12 - rust_mask * 0.26 - seam * 0.20, 0.08, 0.78)

    save_pbr_set("T_ViaductSteel_Riveted", albedo, h, metal, smooth, ao, normal_strength=7.0)


# =====================================================================
# 4. T_ViaductCatwalk_Grate — Anti-Slip Steel Diamond-Plate Walkway
# =====================================================================
def gen_viaduct_catwalk_grate():
    rng = np.random.default_rng(404)
    u = (np.arange(SIZE, dtype=np.float32) / SIZE)[None, :]
    v = (np.arange(SIZE, dtype=np.float32) / SIZE)[:, None]

    # Bolted walkway deck panels (2x4)
    gx, gy = 2, 4
    fx = (u * gx) % 1.0
    fy = (v * gy) % 1.0
    seam = np.clip(1.0 - np.minimum(np.minimum(fx, 1.0 - fx) * 1.4, np.minimum(fy, 1.0 - fy)) / 0.015, 0.0, 1.0)

    # Classic industrial alternating 45-deg raised diamond-plate tread studs
    cell_n = 32
    cu = (u * cell_n) % 1.0 - 0.5
    cv = (v * cell_n) % 1.0 - 0.5
    ix = np.floor(u * cell_n).astype(np.int32)
    iy = np.floor(v * cell_n).astype(np.int32)
    parity = ((ix + iy) & 1) == 0

    # Rotated elongated diamond lug (+45 deg on even cells, -45 deg on odd cells)
    a1 = (cu + cv) * 0.7071
    b1 = (cu - cv) * 0.7071
    long_axis = np.where(parity, a1, b1)
    short_axis = np.where(parity, b1, a1)
    lug_d = np.abs(long_axis) / 0.36 + np.abs(short_axis) / 0.115
    lug = np.clip(1.0 - lug_d, 0.0, 1.0) ** 0.75 * (1.0 - seam)

    wear = fbm(SIZE, [(8, 8, 0.45), (24, 24, 0.35), (64, 64, 0.20)], rng)
    foot_polish = np.clip(1.0 - np.abs(u - 0.5) * 2.2, 0.0, 1.0) * 0.55 + lug * 0.35
    rust = np.clip((wear - 0.58) * 3.0, 0.0, 1.0) * (1.0 - lug * 0.75) * 0.65

    h = 0.38 + lug * 0.46 + (wear - 0.5) * 0.06 - seam * 0.34
    h = np.clip(h, 0.0, 1.0)

    r = 0.21 + foot_polish * 0.14 + (wear - 0.5) * 0.05
    g = 0.23 + foot_polish * 0.14 + (wear - 0.5) * 0.05
    b = 0.26 + foot_polish * 0.14 + (wear - 0.5) * 0.05

    r = r * (1.0 - rust) + 0.32 * rust
    g = g * (1.0 - rust) + 0.17 * rust
    b = b * (1.0 - rust) + 0.10 * rust

    dark = np.clip(1.0 - seam * 0.75, 0.18, 1.0)
    albedo = np.stack([r * dark, g * dark, b * dark], axis=-1)

    ao = np.clip(0.82 + lug * 0.18 - seam * 0.72, 0.15, 1.0)
    metal = np.clip(0.72 + foot_polish * 0.22 - rust * 0.55, 0.15, 0.96)
    smooth = np.clip(0.32 + lug * 0.26 + foot_polish * 0.20 - rust * 0.24, 0.10, 0.82)

    save_pbr_set("T_ViaductCatwalk_Grate", albedo, h, metal, smooth, ao, normal_strength=8.5)


# =====================================================================
# 5. T_ViaductBallast_Track — Crushed Granite Gravel & Timber Sleepers
# =====================================================================
def gen_viaduct_ballast_track():
    rng = np.random.default_rng(405)
    u = (np.arange(SIZE, dtype=np.float32) / SIZE)[None, :]
    v = (np.arange(SIZE, dtype=np.float32) / SIZE)[:, None]

    # Dense angular crushed granite ballast stones (2 layered Voronoi scales!)
    f1a, edge_a, id_a = tileable_voronoi(SIZE, 48, 48, rng, jitter=0.92)
    f1b, edge_b, id_b = tileable_voronoi(SIZE, 96, 96, rng, jitter=0.90)
    stone_h = np.clip(1.0 - f1a * 1.15, 0.0, 1.0) * 0.65 + np.clip(1.0 - f1b * 1.1, 0.0, 1.0) * 0.35
    stone_shade = 0.24 + id_a * 0.18 + (id_b - 0.5) * 0.08
    grime = fbm(SIZE, [(8, 8, 0.5), (24, 24, 0.5)], rng)

    # Dark creosote wooden sleepers running horizontally across track (6 per tile)
    ties = 6
    ty = (v * ties) % 1.0
    in_tie = (np.abs(ty - 0.5) < 0.19) & (u > 0.08) & (u < 0.92)
    tie_edge = np.clip(1.0 - np.abs(ty - 0.5) / 0.19, 0.0, 1.0)
    tie_mask = np.where(in_tie, np.clip(tie_edge * 5.0, 0.0, 1.0), 0.0)
    wood_grain = fbm(SIZE, [(8, 96, 0.55), (24, 256, 0.45)], rng)

    # Rusted steel rail baseplates on each tie at u=0.26 and u=0.74
    plate_mask = np.where(
        in_tie & ((np.abs(u - 0.26) < 0.055) | (np.abs(u - 0.74) < 0.055)) & (np.abs(ty - 0.5) < 0.13),
        1.0, 0.0
    )

    h = stone_h * 0.58 * (1.0 - tie_mask) + (0.64 + (wood_grain - 0.5) * 0.10) * tie_mask + plate_mask * 0.18
    h = np.clip(h, 0.0, 1.0)

    # Stone granite gravel color (warm & cool mineral grains + oil dirt)
    sr = stone_shade * (0.96 + 0.12 * grime)
    sg = stone_shade * (0.93 + 0.08 * grime)
    sb = stone_shade * (0.90 + 0.04 * grime)

    # Dark oiled creosote wood ties
    tr = 0.16 + wood_grain * 0.09
    tg = 0.12 + wood_grain * 0.07
    tb = 0.09 + wood_grain * 0.05

    r = sr * (1.0 - tie_mask) + tr * tie_mask
    g = sg * (1.0 - tie_mask) + tg * tie_mask
    b = sb * (1.0 - tie_mask) + tb * tie_mask

    # Rusted iron tie plates
    r = r * (1.0 - plate_mask) + 0.30 * plate_mask
    g = g * (1.0 - plate_mask) + 0.16 * plate_mask
    b = b * (1.0 - plate_mask) + 0.10 * plate_mask

    albedo = np.stack([r, g, b], axis=-1)
    ao = np.clip(0.32 + stone_h * 0.68 * (1.0 - tie_mask) + 0.65 * tie_mask, 0.18, 1.0)
    metal = np.clip(plate_mask * 0.65, 0.0, 0.70)
    smooth = np.clip(0.14 + grime * 0.12 + plate_mask * 0.24, 0.08, 0.48)

    save_pbr_set("T_ViaductBallast_Track", albedo, h, metal, smooth, ao, normal_strength=9.0)


# =====================================================================
# 6. T_CliffRock_Stratified — Natural Layered Mountain Basalt & Alpine Moss
# =====================================================================
def gen_cliff_rock_stratified():
    rng = np.random.default_rng(406)
    v = (np.arange(SIZE, dtype=np.float32) / SIZE)[:, None]

    # Natural multi-scale domain-warped sedimentary/basalt strata (zero polygonal Voronoi wireframe!)
    warp_lo = fbm(SIZE, [(3, 3, 0.60), (6, 6, 0.40)], rng) - 0.5
    warp_hi = fbm(SIZE, [(12, 12, 0.55), (28, 28, 0.45)], rng) - 0.5
    strata_coord = v * 11.0 + warp_lo * 1.45 + warp_hi * 0.35

    # Sharp stepped geological bedding planes + terraced rock faces
    band_a = np.sin(strata_coord * 2.0 * math.pi) * 0.5 + 0.5
    band_b = np.sin((strata_coord * 2.3 + 0.4) * 2.0 * math.pi) * 0.5 + 0.5
    strata = band_a * 0.65 + band_b * 0.35

    # High-frequency fractured stone grit + terraced rock ledges (no dark contour outlines!)
    rock_hi = fbm(SIZE, [(16, 16, 0.30), (48, 48, 0.30), (128, 128, 0.25), (256, 256, 0.15)], rng)
    vert_fract = fbm(SIZE, [(18, 6, 0.50), (42, 14, 0.35), (96, 32, 0.15)], rng)
    grit = tileable_value_noise(SIZE, 512, 512, rng)
    ledge_shadow = np.clip((0.28 - band_a) / 0.28, 0.0, 1.0) * (0.45 + 0.55 * rock_hi)

    h = 0.48 + strata * 0.28 + (vert_fract - 0.5) * 0.22 + (rock_hi - 0.5) * 0.22 + (grit - 0.5) * 0.08
    h -= ledge_shadow * 0.26
    h = np.clip(h, 0.0, 1.0)

    # Rich natural mountain slate-basalt + warm mineral granite strata
    base_val = 0.21 + strata * 0.13 + (vert_fract - 0.5) * 0.11 + (rock_hi - 0.5) * 0.12 + (grit - 0.5) * 0.05
    ochre_band = np.clip((band_b - 0.56) * 2.4, 0.0, 1.0) * 0.28
    r = base_val * (1.03 + ochre_band * 0.36)
    g = base_val * (1.00 + ochre_band * 0.20)
    b = base_val * (0.97 - ochre_band * 0.08)

    # Natural alpine moss / hardy scrub clinging organically to upper ledges
    moss_n = fbm(SIZE, [(6, 8, 0.45), (18, 24, 0.35), (64, 64, 0.20)], rng)
    moss = np.clip((band_a - 0.54) * 2.5, 0.0, 1.0) * np.clip((moss_n - 0.50) * 3.0, 0.0, 1.0) * 0.65
    r = r * (1.0 - moss) + (0.14 + 0.05 * rock_hi) * moss
    g = g * (1.0 - moss) + (0.22 + 0.06 * rock_hi) * moss
    b = b * (1.0 - moss) + (0.11 + 0.03 * rock_hi) * moss

    dark = np.clip(1.0 - ledge_shadow * 0.42, 0.30, 1.0)
    albedo = np.stack([r * dark, g * dark, b * dark], axis=-1)

    ao = np.clip(0.86 + strata * 0.14 - ledge_shadow * 0.48, 0.22, 1.0)
    metal = np.zeros((SIZE, SIZE), dtype=np.float32)
    smooth = np.clip(0.11 + (1.0 - rock_hi) * 0.14 - moss * 0.06, 0.05, 0.32)

    save_pbr_set("T_CliffRock_Stratified", albedo, h, metal, smooth, ao, normal_strength=11.0)


# =====================================================================
# 7. T_RiverWater_Canal — Directional Sunlit River Current & Ripples
# =====================================================================
def gen_river_water_canal():
    rng = np.random.default_rng(407)
    u = (np.arange(SIZE, dtype=np.float32) / SIZE)[None, :]
    v = (np.arange(SIZE, dtype=np.float32) / SIZE)[:, None]

    # Elongated flowing river current ripples (anisotropic along flow) + cross wind chop
    swell = fbm(SIZE, [(4, 12, 0.40), (8, 24, 0.35), (16, 48, 0.25)], rng)
    chop = fbm(SIZE, [(24, 48, 0.45), (48, 96, 0.35), (96, 192, 0.20)], rng)
    wave_sin = (
        np.sin((v * 14.0 + u * 2.0 + swell * 1.6) * 2.0 * math.pi) * 0.35
        + np.sin((v * 27.0 - u * 5.0 + chop * 1.4) * 2.0 * math.pi) * 0.22
    ) * 0.5 + 0.5

    h = np.clip(swell * 0.42 + chop * 0.30 + wave_sin * 0.28, 0.0, 1.0)

    # Deep industrial alpine river teal-slate with faint whitewater current foam streaks
    foam = np.clip((swell * 0.6 + wave_sin * 0.4 - 0.78) * 5.5, 0.0, 1.0) * 0.45
    r = 0.07 + swell * 0.04 + foam * 0.55
    g = 0.14 + swell * 0.06 + foam * 0.58
    b = 0.18 + swell * 0.07 + foam * 0.60
    albedo = np.stack([r, g, b], axis=-1)

    ao = np.ones((SIZE, SIZE), dtype=np.float32)
    metal = np.full((SIZE, SIZE), 0.12, dtype=np.float32)
    smooth = np.clip(0.88 - foam * 0.42 + (chop - 0.5) * 0.08, 0.35, 0.96)

    save_pbr_set("T_RiverWater_Canal", albedo, h, metal, smooth, ao, normal_strength=5.5)


def main():
    print(f"Generating 7 crisp 2048x2048 PBR texture sets -> {OUT_DIR}")
    gen_viaduct_deck_slabs()
    gen_viaduct_wall_formwork()
    gen_viaduct_steel_riveted()
    gen_viaduct_catwalk_grate()
    gen_viaduct_ballast_track()
    gen_cliff_rock_stratified()
    gen_river_water_canal()
    print("ALL 7 PBR SETS GENERATED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
