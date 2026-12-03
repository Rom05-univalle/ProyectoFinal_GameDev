"""Generate crisp high-resolution procedural combat VFX and HUD textures.

Uses Blender's bundled Python (with numpy) or standard Python + numpy and writes
valid RGBA PNGs via stdlib zlib/struct (no external image library required).

Outputs:
  Game/Assets/_Project/Art/VFX/Textures/T_MuzzleSpear_HDR.png
  Game/Assets/_Project/Art/VFX/Textures/T_MuzzleCrown_HDR.png
  Game/Assets/_Project/Art/VFX/Textures/T_SparkStreak.png
  Game/Assets/_Project/Art/VFX/Textures/T_FireballBillow.png
  Game/Assets/_Project/Art/VFX/Textures/T_ShockwaveRing.png
  Game/Assets/_Project/Art/VFX/Textures/T_BloodSplatter.png
  Game/Assets/_Project/Art/VFX/Textures/T_BloodDecal.png
  Game/Assets/_Project/Art/VFX/Textures/T_ScorchCrater.png
  Game/Assets/_Project/Art/VFX/Textures/T_SlashArc.png
  Game/Assets/_Project/Art/VFX/Textures/T_DamageArc.png
  Game/Assets/_Project/UI/Art/InjuryBorder.png   (refined non-invasive outer edge border)
"""
import struct
import zlib
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[2]
VFX_TEX_DIR = REPO / "Game" / "Assets" / "_Project" / "Art" / "VFX" / "Textures"
UI_ART_DIR = REPO / "Game" / "Assets" / "_Project" / "UI" / "Art"


def write_png_rgba(path: Path, rgba_float: np.ndarray):
    """Write float32/float64 array (H, W, 4) in [0, 1] as 8-bit RGBA PNG (top-to-bottom)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    img = np.clip(rgba_float * 255.0 + 0.5, 0, 255).astype(np.uint8)
    h, w, _ = img.shape
    raw_rows = b"".join(b"\x00" + img[y].tobytes() for y in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw_rows, 6)) + chunk(b"IEND", b"")
    tmp = path.with_suffix(".tmp.png")
    tmp.write_bytes(png)
    tmp.replace(path)
    print(f"WROTE {path.relative_to(REPO)} ({w}x{h}, {path.stat().st_size} bytes)")


def value_noise_2d(x, y, seed=0):
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    xf = x - xi
    yf = y - yi
    u = xf * xf * (3.0 - 2.0 * xf)
    v = yf * yf * (3.0 - 2.0 * yf)

    s64 = np.int64(seed)

    def h(ix, iy):
        n = (ix * np.int64(374761393) + iy * np.int64(668265263) + s64 * np.int64(1442695041)) & np.int64(0x7FFFFFFF)
        n = ((n ^ (n >> np.int64(13))) * np.int64(1274126177)) & np.int64(0x7FFFFFFF)
        return ((n ^ (n >> np.int64(16))) & np.int64(0xFFFFFF)).astype(np.float32) / float(0xFFFFFF)

    a = h(xi, yi)
    b = h(xi + 1, yi)
    c = h(xi, yi + 1)
    d = h(xi + 1, yi + 1)
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def fbm(x, y, octaves=4, seed=11):
    x, y = np.broadcast_arrays(x, y)
    total = np.zeros(x.shape, dtype=np.float32)
    amp = 0.5
    freq = 1.0
    norm = 0.0
    for o in range(octaves):
        total += amp * value_noise_2d(x * freq, y * freq, seed + o * 97)
        norm += amp
        amp *= 0.5
        freq *= 2.07
    return total / norm


def gen_muzzle_spear(size=512):
    """Longitudinal supersonic muzzle flame spear: V=0 (bottom) muzzle base -> V=1 (top) flame tip."""
    u = np.linspace(0.0, 1.0, size, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, dtype=np.float32)[:, None]
    cx = np.abs(u - 0.5) * 2.0

    # High-contrast fiery plasma filaments + spiky lateral gas streaks
    n1 = fbm(u * 18.0, v * 4.2, 4, seed=101)
    n2 = fbm(u * 38.0, v * 8.5, 3, seed=211)
    streaks = fbm(u * 42.0 + 3.0, v * 2.5, 3, seed=223)
    turb = n1 * 0.55 + n2 * 0.45

    # Sharp supersonic spear: wide ragged flare near muzzle (v~0.06..0.28), tapering into sharp fiery needle
    flare = 0.42 * np.exp(-((v - 0.14) / 0.17) ** 2) + 0.24 * np.maximum(1.0 - v, 0.0) ** 1.15
    width = flare * (0.58 + 0.85 * (turb ** 1.15))

    radial = np.clip(1.0 - cx / np.maximum(width, 0.012), 0.0, 1.0)
    axial_fade = np.clip(v / 0.035, 0.0, 1.0) * np.clip((1.0 - v) / 0.15, 0.0, 1.0) ** 0.75

    # Hot incandescent inner plasma spear + jagged fiery outer tongues + sharp Mach sparks
    core = (radial ** 1.7) * np.exp(-v * 2.1) * axial_fade
    tongue = (radial ** 0.75) * (0.35 + 1.15 * (streaks ** 1.3)) * axial_fade
    border = np.clip((1.0 - cx) / 0.06, 0.0, 1.0) * np.clip(v / 0.02, 0.0, 1.0) * np.clip((1.0 - v) / 0.03, 0.0, 1.0)

    intensity = np.clip(core * 1.65 + tongue * 0.88, 0.0, 1.0) * border
    alpha = np.clip((intensity ** 0.78) * 1.22, 0.0, 1.0)

    # White-hot core -> bright golden yellow -> fierce deep orange flame edge
    r = np.clip(1.0 * np.ones_like(alpha), 0.0, 1.0)
    g = np.clip(0.24 + 0.72 * (intensity ** 1.15) + core * 0.45, 0.0, 1.0)
    b = np.clip(0.03 + 0.92 * (core ** 1.35), 0.0, 1.0)
    write_png_rgba(VFX_TEX_DIR / "T_MuzzleSpear_HDR.png", np.stack([r, g, b, alpha], axis=-1))


def gen_muzzle_crown(size=512):
    """Razor-sharp 6-spike tactical flash star for front muzzle view."""
    y, x = np.mgrid[-1.0:1.0:complex(0, size), -1.0:1.0:complex(0, size)].astype(np.float32)
    dist = np.sqrt(x * x + y * y)
    ang = np.arctan2(y, x)

    # Sharp jagged tapered spikes (much sharper tips than soft ovals!)
    spikes6 = np.abs(np.cos(3.0 * ang + 0.22)) ** 7.5
    spikes3 = np.abs(np.cos(1.5 * ang - 0.35)) ** 10.0
    spikes_sub = np.abs(np.cos(6.0 * ang + 0.8)) ** 9.0
    fine = fbm(np.cos(ang) * 7.5 + 3.0, np.sin(ang) * 7.5 + 3.0, 4, seed=307)
    n_rad = fbm(x * 9.0 + 4.0, y * 9.0 + 4.0, 4, seed=313)

    max_r = 0.16 + 0.76 * spikes6 * (0.68 + 0.42 * fine) + 0.35 * spikes3 + 0.28 * spikes_sub * n_rad
    max_r = np.minimum(max_r, 0.94)

    shape = np.clip(1.0 - dist / np.maximum(max_r, 0.015), 0.0, 1.0)
    core = np.exp(-dist * dist * 20.0)
    flame = (shape ** 0.95) * (0.55 + 0.75 * n_rad)
    edge_clip = np.clip((0.97 - dist) / 0.05, 0.0, 1.0)

    intensity = np.clip(core * 1.55 + flame * 0.95, 0.0, 1.0) * edge_clip
    alpha = np.clip((intensity ** 0.76) * 1.25, 0.0, 1.0)
    r = np.ones_like(alpha)
    g = np.clip(0.28 + 0.70 * (intensity ** 1.1) + core * 0.45, 0.0, 1.0)
    b = np.clip(0.04 + 0.94 * (core ** 1.25), 0.0, 1.0)
    write_png_rgba(VFX_TEX_DIR / "T_MuzzleCrown_HDR.png", np.stack([r, g, b, alpha], axis=-1))


def gen_spark_streak(w=256, h=64):
    """Razor-thin glowing incandescent spark needle."""
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    v = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    # Bright leading head at u=0.82, sharp tapering tail back to u=0.05
    head = np.exp(-((u - 0.82) / 0.11) ** 2) * np.exp(-(v / 0.34) ** 2)
    tail = np.clip((u - 0.04) / 0.78, 0.0, 1.0) ** 1.35 * np.clip((1.0 - u) / 0.16, 0.0, 1.0) * np.exp(-(v / 0.19) ** 2)
    val = np.clip(head * 1.35 + tail * 0.95, 0.0, 1.0)
    r = np.ones_like(val)
    g = np.clip(0.45 + 0.55 * val, 0.0, 1.0)
    b = np.clip(0.10 + 0.85 * (head ** 1.3), 0.0, 1.0)
    write_png_rgba(VFX_TEX_DIR / "T_SparkStreak.png", np.stack([r, g, b, val], axis=-1))


def gen_fireball_billow(size=512):
    """Turbulent billowing multi-lobe cloud for gas-tank fireball and dark mushroom smoke."""
    y, x = np.mgrid[-1.0:1.0:complex(0, size), -1.0:1.0:complex(0, size)].astype(np.float32)
    dist = np.sqrt(x * x + y * y)
    # Multi-scale domain-warped fBM creates crisp cauliflower explosion puffs
    wx = fbm(x * 2.8 + 1.7, y * 2.8 + 3.1, 4, seed=401) - 0.5
    wy = fbm(x * 2.8 + 8.3, y * 2.8 + 2.4, 4, seed=409) - 0.5
    n_main = fbm((x + wx * 0.55) * 3.6 + 5.0, (y + wy * 0.55) * 3.6 + 5.0, 5, seed=419)
    n_detail = fbm(x * 10.0 + 2.0, y * 10.0 + 7.0, 3, seed=431)

    # Billowy cloud mask with crisp sculpted silhouette
    mask = np.clip(1.0 - dist / (0.64 + 0.34 * n_main), 0.0, 1.0)
    alpha = np.clip((mask ** 0.72) * (0.68 + 0.52 * n_detail), 0.0, 1.0)
    alpha *= np.clip((0.97 - dist) / 0.06, 0.0, 1.0)

    # Internal luminous ridges (so particle color tint works for BOTH glowing fireball & shadowed dark smoke!)
    # Top-left rim lighting + deep turbulent crevices
    shade = np.clip(0.48 + 0.62 * n_main + 0.18 * (n_detail - 0.5) - 0.18 * (y * 0.5 + x * 0.25), 0.22, 1.0)
    # Hot core brighten
    hot = np.exp(-dist * dist * 5.0) * 0.28
    lum = np.clip(shade + hot, 0.0, 1.0)
    write_png_rgba(VFX_TEX_DIR / "T_FireballBillow.png", np.stack([lum, lum, lum, alpha], axis=-1))


def gen_shockwave_ring(w=512, h=128):
    """Shockwave ring texture: V=0 inner fading dust, V=0.82 crisp bright pressure crest, V=1 outer edge."""
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, h, dtype=np.float32)[:, None]
    # Seamless horizontally along U
    ang = u * 2.0 * np.pi
    nx = np.cos(ang) * 2.4 + 4.0
    ny = np.sin(ang) * 2.4 + 4.0
    turb = fbm(nx, ny + v * 3.5, 4, seed=503)

    crest = np.exp(-((v - 0.76) / 0.13) ** 2)
    trail = np.clip(v / 0.76, 0.0, 1.0) ** 1.4 * np.clip((1.0 - v) / 0.20, 0.0, 1.0) * (0.35 + 0.85 * turb)
    alpha = np.clip(crest * (0.72 + 0.35 * turb) + trail * 0.65, 0.0, 1.0)
    alpha *= np.clip(v / 0.08, 0.0, 1.0) * np.clip((1.0 - v) / 0.06, 0.0, 1.0)

    r = np.clip(0.85 + crest * 0.15, 0.0, 1.0)
    g = np.clip(0.68 + crest * 0.28, 0.0, 1.0)
    b = np.clip(0.48 + crest * 0.42, 0.0, 1.0)
    r, g, b, alpha = np.broadcast_arrays(r, g, b, alpha)
    write_png_rgba(VFX_TEX_DIR / "T_ShockwaveRing.png", np.stack([r, g, b, alpha], axis=-1))


def gen_blood_splatter_sheet(size=512):
    """2x2 flipbook sheet of crisp organic blood bursts & droplets (grayscale white-tinted for particle color)."""
    canvas = np.zeros((size, size, 4), dtype=np.float32)
    half = size // 2
    rng = np.random.default_rng(707)

    for cell in range(4):
        cy_i, cx_i = divmod(cell, 2)
        y, x = np.mgrid[-1.0:1.0:complex(0, half), -1.0:1.0:complex(0, half)].astype(np.float32)
        dist = np.sqrt(x * x + y * y)
        ang = np.arctan2(y, x)
        n1 = fbm(x * 4.5 + cell * 7.3, y * 4.5 + cell * 3.9, 4, seed=601 + cell * 17)
        n2 = fbm(np.cos(ang) * 3.5 + cell * 5.0, np.sin(ang) * 3.5 + cell * 2.0, 3, seed=641 + cell * 13)

        # Central irregular splash + radiating blood tendrils
        rad = 0.28 + 0.42 * (n2 ** 1.35) + 0.16 * n1
        blob = np.clip((rad - dist) / 0.085, 0.0, 1.0)
        # Add crisp satellite droplets
        drops = np.zeros_like(dist)
        for _ in range(18):
            da = rng.uniform(0, 2 * np.pi)
            dr = rng.uniform(0.24, 0.80)
            ds = rng.uniform(0.025, 0.078)
            dx = x - dr * np.cos(da)
            dy = y - dr * np.sin(da)
            # Elongate slightly radially
            ca, sa = np.cos(da), np.sin(da)
            lx = dx * ca + dy * sa
            ly = -dx * sa + dy * ca
            dd = np.sqrt((lx * 0.62) ** 2 + (ly * 1.25) ** 2)
            drops = np.maximum(drops, np.clip((ds - dd) / (ds * 0.32), 0.0, 1.0))

        alpha = np.clip(np.maximum(blob, drops), 0.0, 1.0)
        alpha *= np.clip((0.95 - dist) / 0.06, 0.0, 1.0)
        # Subtle shading variation inside blood droplets so they look glossy/viscous
        shade = np.clip(0.62 + 0.38 * n1, 0.45, 1.0)
        sub = np.stack([shade, shade, shade, alpha], axis=-1)
        canvas[cy_i * half:(cy_i + 1) * half, cx_i * half:(cx_i + 1) * half] = sub

    write_png_rgba(VFX_TEX_DIR / "T_BloodSplatter.png", canvas)


def gen_blood_decal(size=512):
    """Organic splattered arterial blood pool decal for floors and walls."""
    y, x = np.mgrid[-1.0:1.0:complex(0, size), -1.0:1.0:complex(0, size)].astype(np.float32)
    dist = np.sqrt(x * x + y * y)
    ang = np.arctan2(y, x)
    n1 = fbm(x * 4.0 + 3.1, y * 4.0 + 7.7, 4, seed=719)
    n2 = fbm(np.cos(ang) * 4.2 + 1.0, np.sin(ang) * 4.2 + 5.0, 4, seed=727)

    rad = 0.36 + 0.34 * (n2 ** 1.4) + 0.14 * n1
    pool = np.clip((rad - dist) / 0.065, 0.0, 1.0)
    rng = np.random.default_rng(733)
    for _ in range(32):
        da = rng.uniform(0, 2 * np.pi)
        dr = rng.uniform(0.32, 0.86)
        ds = rng.uniform(0.022, 0.068)
        dx = x - dr * np.cos(da)
        dy = y - dr * np.sin(da)
        ca, sa = np.cos(da), np.sin(da)
        lx = dx * ca + dy * sa
        ly = -dx * sa + dy * ca
        dd = np.sqrt((lx * 0.55) ** 2 + (ly * 1.35) ** 2)
        pool = np.maximum(pool, np.clip((ds - dd) / (ds * 0.25), 0.0, 1.0))

    alpha = np.clip(pool * np.clip((0.95 - dist) / 0.05, 0.0, 1.0), 0.0, 1.0) * 0.90
    # Rich arterial dark crimson
    r = np.clip(0.34 + 0.22 * n1, 0.0, 1.0)
    g = np.clip(0.015 + 0.025 * n1, 0.0, 1.0)
    b = np.clip(0.022 + 0.025 * n1, 0.0, 1.0)
    write_png_rgba(VFX_TEX_DIR / "T_BloodDecal.png", np.stack([r, g, b, alpha], axis=-1))


def gen_scorch_crater(size=512):
    """Deep radial charred gas-tank blast crater with soot rays."""
    y, x = np.mgrid[-1.0:1.0:complex(0, size), -1.0:1.0:complex(0, size)].astype(np.float32)
    dist = np.sqrt(x * x + y * y)
    ang = np.arctan2(y, x)
    n1 = fbm(x * 5.0 + 2.0, y * 5.0 + 9.0, 5, seed=809)
    rays = fbm(np.cos(ang) * 7.0 + 2.0, np.sin(ang) * 7.0 + 2.0, 4, seed=811)

    core = np.exp(-(dist / 0.42) ** 2.2)
    soot = np.clip(1.0 - dist / (0.68 + 0.30 * rays), 0.0, 1.0) ** 1.25 * (0.55 + 0.6 * n1)
    # Subtle hot ash rim inside crater
    ash = np.exp(-((dist - 0.32) / 0.10) ** 2) * n1 * 0.22
    alpha = np.clip((core * 0.95 + soot * 0.78) * np.clip((0.96 - dist) / 0.08, 0.0, 1.0), 0.0, 1.0)

    r = np.clip(0.045 + 0.05 * n1 + ash * 0.85, 0.0, 1.0)
    g = np.clip(0.038 + 0.04 * n1 + ash * 0.35, 0.0, 1.0)
    b = np.clip(0.035 + 0.03 * n1 + ash * 0.14, 0.0, 1.0)
    write_png_rgba(VFX_TEX_DIR / "T_ScorchCrater.png", np.stack([r, g, b, alpha], axis=-1))


def gen_slash_arc(w=512, h=256):
    """Sweeping metallic blade arc: U=0 trailing tail -> U=1 leading sharp blade edge, V=0 inner -> V=1 outer."""
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, h, dtype=np.float32)[:, None]
    n = fbm(u * 6.0, v * 16.0, 4, seed=907)

    # Strongest near leading edge (u ~ 0.88), long gritty tapered tail toward u=0
    lead = np.clip(u / 0.88, 0.0, 1.0) ** 1.75 * np.clip((1.0 - u) / 0.12, 0.0, 1.0) ** 0.7
    # Crisp bright razor-thin outer cutting rim (v ~ 0.84..0.96) + soft motion streaks inward
    rim = np.exp(-((v - 0.88) / 0.075) ** 2)
    body = np.clip((v - 0.18) / 0.72, 0.0, 1.0) ** 1.3 * np.clip((1.0 - v) / 0.10, 0.0, 1.0) * (0.45 + 0.75 * n)
    alpha = np.clip(lead * (rim * 1.15 + body * 0.72), 0.0, 1.0)
    # Grayscale white so material tint controls steel-white vs crimson-blood slash!
    lum = np.clip(0.75 + 0.25 * rim, 0.0, 1.0)
    lum, alpha = np.broadcast_arrays(lum, alpha)
    write_png_rgba(VFX_TEX_DIR / "T_SlashArc.png", np.stack([lum, lum, lum, alpha], axis=-1))


def gen_damage_arc(w=512, h=256):
    """Sleek AAA curved crimson directional threat crescent (points UP = +Y in UI space)."""
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    y = np.linspace(1.0, -1.0, h, dtype=np.float32)[:, None]

    cy = -1.72
    rx = x * 1.08
    ry = y - cy
    rad = np.sqrt(rx * rx + ry * ry)
    ang = np.abs(np.arctan2(rx, ry))

    # Smooth angular taper out to +/- 0.56 rad
    ang_mask = np.clip(1.0 - ang / 0.56, 0.0, 1.0) ** 1.25

    # Seamless outer apex peak built right into the arc's outer radius (no disconnected second shape!)
    apex_bump = 0.24 * np.clip(1.0 - ang / 0.16, 0.0, 1.0) ** 1.45
    r_inner = 1.90 + 0.03 * (1.0 - ang_mask)
    r_outer = 1.98 + 0.14 * (ang_mask ** 1.35) + apex_bump

    # Crisp antialiased crescent mask
    in_edge = np.clip((rad - r_inner) / 0.035, 0.0, 1.0)
    out_edge = np.clip((r_outer - rad) / 0.040, 0.0, 1.0)
    crescent = in_edge * out_edge * ang_mask

    # Soft directional crimson danger halo behind the crescent
    glow = np.exp(-((rad - (r_inner + r_outer) * 0.5) / 0.22) ** 2) * (ang_mask ** 1.4) * 0.36

    alpha = np.clip(crescent * 0.96 + glow, 0.0, 1.0)
    # Bright crisp rim along inner apex fading to deep crimson outer
    hot = crescent * np.clip((rad - r_inner) / np.maximum(r_outer - r_inner, 0.02), 0.0, 1.0) * (ang_mask ** 1.4)

    r = np.clip(0.84 + 0.16 * hot, 0.0, 1.0)
    g = np.clip(0.05 + 0.22 * (hot ** 1.8), 0.0, 1.0)
    b = np.clip(0.07 + 0.16 * (hot ** 2.0), 0.0, 1.0)
    r, g, b, alpha = np.broadcast_arrays(r, g, b, alpha)
    write_png_rgba(VFX_TEX_DIR / "T_DamageArc.png", np.stack([r, g, b, alpha], axis=-1))


def gen_refined_injury_border(w=1920, h=1080):
    """Tight, seamless organic arterial crimson border hugging ONLY outer 8-11% edges (zero corner creases)."""
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    v = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

    # Smooth superellipse radial coordinate: 0 at center, 1 at edges, seamless rounded corners (ZERO 45-deg crease!)
    nx = (u - 0.5) * 2.0
    ny = (v - 0.5) * 2.0
    super_r = (np.abs(nx) ** 4.2 + np.abs(ny) ** 4.2) ** (1.0 / 4.2)

    n_coarse = fbm(u * 10.0 + 1.5, v * 6.0 + 2.7, 4, seed=1009)
    n_fine = fbm(u * 26.0 + 4.2, v * 15.0 + 8.1, 3, seed=1019)

    # Starts smoothly at super_r ~ 0.85..0.90 (outer 8-11% rim!), hugging corners organically without encroaching HUD
    inner_start = 0.835 + 0.065 * (1.0 - n_coarse)
    rim = np.clip((super_r - inner_start) / (1.06 - inner_start), 0.0, 1.0) ** 1.45
    base_vignette = rim * (0.74 + 0.34 * n_fine)

    # Organic micro-droplets strictly in the outer 9% margin
    rng = np.random.default_rng(1031)
    drops = np.zeros((h, w), dtype=np.float32)
    aspect = w / float(h)
    for _ in range(95):
        side = int(rng.integers(0, 4))
        if side == 0:
            px, py = rng.uniform(0.006, 0.062), rng.uniform(0.02, 0.98)
        elif side == 1:
            px, py = rng.uniform(0.938, 0.994), rng.uniform(0.02, 0.98)
        elif side == 2:
            px, py = rng.uniform(0.02, 0.98), rng.uniform(0.006, 0.072)
        else:
            px, py = rng.uniform(0.02, 0.98), rng.uniform(0.928, 0.994)
        rad = rng.uniform(0.0035, 0.0115)
        x0 = max(0, int((px - rad * 2.0) * w))
        x1 = min(w, int((px + rad * 2.0) * w) + 1)
        y0 = max(0, int((py - rad * 2.0 * aspect) * h))
        y1 = min(h, int((py + rad * 2.0 * aspect) * h) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        ddx = (u[0, x0:x1][None, :] - px) * aspect
        ddy = (v[y0:y1, 0][:, None] - py)
        d = np.sqrt(ddx * ddx + ddy * ddy)
        drops[y0:y1, x0:x1] = np.maximum(drops[y0:y1, x0:x1], np.clip((rad - d) / (rad * 0.35), 0.0, 1.0) * rng.uniform(0.42, 0.78))

    inner_clear = np.clip((super_r - 0.80) / 0.12, 0.0, 1.0)
    alpha = np.clip(np.maximum(base_vignette, drops * 0.72) * inner_clear, 0.0, 0.80)

    # Rich dark arterial burgundy-crimson gamma (controlled, cinematic, non-neon)
    edge_hot = np.clip((super_r - 0.88) / 0.14, 0.0, 1.0)
    r = np.clip(0.28 + 0.22 * edge_hot + 0.08 * n_fine, 0.0, 1.0)
    g = np.clip(0.010 + 0.016 * edge_hot, 0.0, 1.0)
    b = np.clip(0.016 + 0.018 * edge_hot, 0.0, 1.0)
    r, g, b, alpha = np.broadcast_arrays(r, g, b, alpha)
    write_png_rgba(UI_ART_DIR / "InjuryBorder.png", np.stack([r, g, b, alpha], axis=-1))


def main():
    gen_muzzle_spear()
    gen_muzzle_crown()
    gen_spark_streak()
    gen_fireball_billow()
    gen_shockwave_ring()
    gen_blood_splatter_sheet()
    gen_blood_decal()
    gen_scorch_crater()
    gen_slash_arc()
    gen_damage_arc()
    gen_refined_injury_border()


if __name__ == "__main__":
    main()
