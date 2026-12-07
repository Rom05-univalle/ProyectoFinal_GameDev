"""Generate seamless 2K overcast stormy rain skybox panorama and 1K seamless PBR spruce foliage & bark textures (runs in Blender 5.2 Python)."""
from pathlib import Path
import bpy
import numpy as np


def save_rgb_png(path: Path, rgb_u8: np.ndarray):
    h, w, _ = rgb_u8.shape
    # Blender Image pixels are bottom-to-top RGBA float32
    flipped = np.flipud(rgb_u8).astype(np.float32) / 255.0
    rgba = np.concatenate([flipped, np.ones((h, w, 1), dtype=np.float32)], axis=-1)
    img = bpy.data.images.new(name=path.stem, width=w, height=h, alpha=False)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)

ROOT = Path(__file__).resolve().parents[2]
VIADUCT_TEX = ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures"
SURFACE_TEX = VIADUCT_TEX / "Surfaces"
VIADUCT_TEX.mkdir(parents=True, exist_ok=True)
SURFACE_TEX.mkdir(parents=True, exist_ok=True)


def tileable_fbm(w: int, h: int, octaves: int, base_freq_x: int, base_freq_y: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 0.5
    norm = 0.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / float(w)
    v = yy / float(h)
    for o in range(octaves):
        fx = base_freq_x * (1 << o)
        fy = base_freq_y * (1 << o)
        grid = rng.random((fy, fx), dtype=np.float32)
        gx = u * fx
        gy = v * fy
        x0 = np.floor(gx).astype(np.int32) % fx
        y0 = np.floor(gy).astype(np.int32) % fy
        x1 = (x0 + 1) % fx
        y1 = (y0 + 1) % fy
        tx = gx - np.floor(gx)
        ty = gy - np.floor(gy)
        sx = tx * tx * (3.0 - 2.0 * tx)
        sy = ty * ty * (3.0 - 2.0 * ty)
        c00 = grid[y0, x0]
        c10 = grid[y0, x1]
        c01 = grid[y1, x0]
        c11 = grid[y1, x1]
        nx0 = c00 * (1.0 - sx) + c10 * sx
        nx1 = c01 * (1.0 - sx) + c11 * sx
        val = nx0 * (1.0 - sy) + nx1 * sy
        acc += val * amp
        norm += amp
        amp *= 0.52
    return acc / max(norm, 1e-6)


def height_to_normal(height: np.ndarray, strength: float = 3.0) -> np.ndarray:
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * 0.5 * strength
    nx = -dx
    ny = -dy
    nz = np.ones_like(height)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack(((nx * inv * 0.5 + 0.5), (ny * inv * 0.5 + 0.5), (nz * inv * 0.5 + 0.5)), axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def build_overcast_skybox():
    w, h = 2048, 1024
    # Equirectangular latitude: top=zenith (+pi/2), mid=horizon (0), bottom=nadir (-pi/2)
    y = np.linspace(1.0, -1.0, h, dtype=np.float32)[:, None]  # +1 zenith -> 0 horizon -> -1 ground
    alt = np.clip(y, 0.0, 1.0)

    # Domain-warped multi-octave storm cloud banks (seamless in longitude)
    warp_x = tileable_fbm(w, h, 4, 4, 2, seed=401)
    warp_y = tileable_fbm(w, h, 4, 4, 2, seed=402)
    clouds_macro = tileable_fbm(w, h, 6, 6, 3, seed=403)
    clouds_billow = tileable_fbm(w, h, 6, 12, 6, seed=404)
    clouds_fine = tileable_fbm(w, h, 5, 24, 12, seed=405)

    # Perspective compression near horizon makes clouds read like a real vast overcast ceiling
    density = np.clip(0.54 * clouds_macro + 0.30 * clouds_billow + 0.16 * clouds_fine, 0.0, 1.0)
    # Emphasize dramatic dark rain-heavy cloud underbellies vs pale diffused overcast breaks
    cloud_shape = np.clip((density - 0.22) / 0.62, 0.0, 1.0)
    cloud_shape = cloud_shape * cloud_shape * (3.0 - 2.0 * cloud_shape)
    whisp = np.clip((warp_x * 0.5 + warp_y * 0.5), 0.0, 1.0)

    # Overcast rainy slate palette (zero clear royal blue!)
    zenith_dark = np.array([0.16, 0.19, 0.23], dtype=np.float32)
    cloud_belly = np.array([0.21, 0.25, 0.29], dtype=np.float32)
    cloud_mid = np.array([0.36, 0.41, 0.46], dtype=np.float32)
    cloud_bright = np.array([0.54, 0.59, 0.63], dtype=np.float32)
    horizon_mist = np.array([0.44, 0.49, 0.53], dtype=np.float32)
    ground_dark = np.array([0.14, 0.16, 0.19], dtype=np.float32)

    # Base upper sky gradient (darker stormy zenith, misty overcast horizon)
    sky = zenith_dark * (alt[:, :, None] ** 0.72) + horizon_mist * (1.0 - alt[:, :, None] ** 0.72)

    # Blend multi-layered clouds across upper hemisphere, fading smoothly into mist right at horizon
    horizon_fade = np.clip((alt - 0.02) / 0.16, 0.0, 1.0)[:, :, None]
    # Dark rain bellies on thick cloud banks, silver diffused glow in thin cloud breaks
    cloud_col = (
        cloud_bright * (1.0 - cloud_shape[:, :, None])
        + cloud_mid * (cloud_shape[:, :, None] * 0.55)
        + cloud_belly * (cloud_shape[:, :, None] * 0.45)
    )
    # Subtle soft diffused sun-glow behind thick clouds (NW-SE sky direction) so sky has realistic luminance
    x = np.linspace(0.0, 2.0 * np.pi, w, dtype=np.float32)[None, :]
    sun_dir_glow = np.exp(-(((x - 2.55) ** 2) * 1.4 + ((alt - 0.28) ** 2) * 8.5))[:, :, None]
    cloud_col = cloud_col + np.array([0.14, 0.15, 0.16], dtype=np.float32) * sun_dir_glow * (1.0 - 0.45 * cloud_shape[:, :, None])
    cloud_col = cloud_col * (0.92 + 0.14 * whisp[:, :, None])

    upper = sky * (1.0 - 0.86 * horizon_fade) + cloud_col * (0.86 * horizon_fade)

    # Lower hemisphere smoothly blends horizon mist down into damp slate ground
    below = np.clip(-y, 0.0, 1.0)[:, :, None]
    lower = horizon_mist * (1.0 - below ** 0.45) + ground_dark * (below ** 0.45)

    img = np.where(y[:, :, None] >= 0.0, upper, lower)
    out = np.clip(img * 255.0, 0, 255).astype(np.uint8)
    out_path = VIADUCT_TEX / "T_OvercastRainSky_2K.png"
    save_rgb_png(out_path, out)
    print(f"Wrote {out_path} ({w}x{h})")


def build_pine_foliage_textures():
    w, h = 1024, 1024
    # Directional anisotropic spruce needle grain + branch clump depth
    macro = tileable_fbm(w, h, 5, 8, 8, seed=501)
    needles_a = tileable_fbm(w, h, 6, 48, 12, seed=502)
    needles_b = tileable_fbm(w, h, 6, 12, 48, seed=503)
    fine = tileable_fbm(w, h, 5, 64, 64, seed=504)
    needle_h = np.clip(0.35 * macro + 0.28 * needles_a + 0.25 * needles_b + 0.12 * fine, 0.0, 1.0)

    # Rich wet Pacific Northwest spruce tones (deep dark evergreen shadows, muted pine midtones, damp olive tips)
    deep_shadow = np.array([0.045, 0.085, 0.055], dtype=np.float32)
    mid_spruce = np.array([0.095, 0.165, 0.095], dtype=np.float32)
    tip_olive = np.array([0.165, 0.240, 0.125], dtype=np.float32)

    t1 = np.clip(needle_h * 1.45, 0.0, 1.0)[:, :, None]
    t2 = np.clip((needle_h - 0.55) / 0.45, 0.0, 1.0)[:, :, None]
    col = deep_shadow * (1.0 - t1) + mid_spruce * t1
    col = col * (1.0 - t2 * 0.65) + tip_olive * (t2 * 0.65)

    bc_path = SURFACE_TEX / "T_PineFoliage_BaseColor.png"
    nm_path = SURFACE_TEX / "T_PineFoliage_Normal.png"
    save_rgb_png(bc_path, np.clip(col * 255.0, 0, 255).astype(np.uint8))
    save_rgb_png(nm_path, height_to_normal(needle_h, strength=5.5))
    print(f"Wrote {bc_path} and {nm_path}")


def build_pine_bark_textures():
    w, h = 1024, 1024
    # Vertical furrowed conifer bark ridges + damp moss hints
    furrows = tileable_fbm(w, h, 6, 32, 6, seed=601)
    plates = tileable_fbm(w, h, 5, 16, 12, seed=602)
    moss = tileable_fbm(w, h, 4, 8, 8, seed=603)
    bark_h = np.clip(0.62 * furrows + 0.38 * plates, 0.0, 1.0)

    crevice = np.array([0.075, 0.055, 0.042], dtype=np.float32)
    ridge = np.array([0.185, 0.135, 0.098], dtype=np.float32)
    lichen = np.array([0.115, 0.150, 0.095], dtype=np.float32)

    col = crevice * (1.0 - bark_h[:, :, None]) + ridge * bark_h[:, :, None]
    moss_mask = np.clip((moss - 0.62) / 0.25, 0.0, 1.0)[:, :, None] * 0.45
    col = col * (1.0 - moss_mask) + lichen * moss_mask

    bc_path = SURFACE_TEX / "T_PineBark_BaseColor.png"
    nm_path = SURFACE_TEX / "T_PineBark_Normal.png"
    save_rgb_png(bc_path, np.clip(col * 255.0, 0, 255).astype(np.uint8))
    save_rgb_png(nm_path, height_to_normal(bark_h, strength=4.8))
    print(f"Wrote {bc_path} and {nm_path}")


if __name__ == "__main__":
    build_overcast_skybox()
    build_pine_foliage_textures()
    build_pine_bark_textures()
