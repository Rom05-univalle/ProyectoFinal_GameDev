"""Generate 6 understated, weathered architectural metal signage plates for Mission05."""
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
FONT_BOLD = ROOT / "Game/Assets/_Project/UI/Fonts/BarlowCondensed-SemiBold.ttf"
FONT_REG = ROOT / "Game/Assets/_Project/UI/Fonts/Barlow-Medium.ttf"
OUT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Lab/Textures"

SIGNS = [
    ("T_Sign_EsclusaInterior.png", "ESCLUSA INTERIOR", "BIOCONTENCIÓN  ·  NIVEL 0", True),
    ("T_Sign_AlaTriaje.png", "ALA DE TRIAJE", "SECTOR 01  ·  CUARENTENA", True),
    ("T_Sign_GaleriaCultivo.png", "GALERÍA DE CULTIVO", "SECTOR 02  ·  CÁMARAS B1–B4", False),
    ("T_Sign_PasarelaDatos.png", "PASARELA DE OBSERVACIÓN", "NIVEL +3.6 M  ·  TERMINAL A", False),
    ("T_Sign_NucleoPurga.png", "NÚCLEO DE CONTENCIÓN", "PLANTA BAJA  ·  PURGA B", False),
    ("T_Sign_HelipuertoAzotea.png", "AZOTEA · HELIPUERTO H1", "SECTOR 03  ·  EXTRACCIÓN AÉREA", True),
]


def _clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def make_sign(filename, headline, subtitle, light_plate):
    w, h = 1024, 256
    rng = random.Random(filename)

    base = (206, 208, 204) if light_plate else (44, 49, 54)
    fg_main = (30, 35, 40) if light_plate else (220, 222, 216)
    fg_sub = (80, 86, 90) if light_plate else (154, 162, 166)
    rule_col = (128, 134, 136) if light_plate else (96, 104, 110)
    rim_outer = (74, 80, 84) if light_plate else (28, 32, 36)
    rim_inner = (152, 156, 154) if light_plate else (72, 78, 84)

    img = Image.new("RGB", (w, h), base)
    px = img.load()
    col_streaks = [rng.uniform(-6.0, 4.0) for _ in range(w)]
    for x in range(1, w - 1):
        col_streaks[x] = 0.25 * col_streaks[x - 1] + 0.5 * col_streaks[x] + 0.25 * col_streaks[x + 1]

    for y in range(h):
        ny = y / float(h - 1)
        edge_v = -10.0 * (1.0 - min(1.0, ny * 6.0)) - 8.0 * (1.0 - min(1.0, (1.0 - ny) * 5.0))
        streak_fade = max(0.0, 1.0 - ny * 1.4)
        for x in range(w):
            nx = x / float(w - 1)
            edge_h = -9.0 * (1.0 - min(1.0, nx * 16.0)) - 9.0 * (1.0 - min(1.0, (1.0 - nx) * 16.0))
            grain = rng.uniform(-3.0, 3.0)
            d = edge_v + edge_h + col_streaks[x] * streak_fade + grain
            px[x, y] = (_clamp(base[0] + d), _clamp(base[1] + d), _clamp(base[2] + d))

    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, w - 1, h - 1], outline=rim_outer, width=8)
    draw.rectangle([14, 14, w - 15, h - 15], outline=rim_inner, width=2)

    for bx, by in ((36, 36), (w - 36, 36), (36, h - 36), (w - 36, h - 36)):
        draw.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=rim_outer, outline=rim_inner, width=2)
        draw.line([(bx - 4, by), (bx + 4, by)], fill=rim_inner, width=1)

    max_w = w - 160
    head_size = 76
    f_head = ImageFont.truetype(str(FONT_BOLD), head_size)
    while draw.textbbox((0, 0), headline, font=f_head)[2] > max_w and head_size > 40:
        head_size -= 2
        f_head = ImageFont.truetype(str(FONT_BOLD), head_size)

    sub_size = 30
    f_sub = ImageFont.truetype(str(FONT_REG), sub_size)
    while draw.textbbox((0, 0), subtitle, font=f_sub)[2] > max_w and sub_size > 20:
        sub_size -= 2
        f_sub = ImageFont.truetype(str(FONT_REG), sub_size)

    hb = draw.textbbox((0, 0), headline, font=f_head)
    hw = hb[2] - hb[0]
    sb = draw.textbbox((0, 0), subtitle, font=f_sub)
    sw = sb[2] - sb[0]

    draw.text(((w - hw) // 2 - hb[0], 48), headline, font=f_head, fill=fg_main)
    draw.line([(120, 148), (w - 120, 148)], fill=rule_col, width=2)
    draw.text(((w - sw) // 2 - sb[0], 166), subtitle, font=f_sub, fill=fg_sub)

    for _ in range(16):
        x0 = rng.randint(40, w - 60)
        y0 = rng.randint(24, h - 24)
        length = rng.randint(18, 60)
        scuff_col = (_clamp(base[0] - 8), _clamp(base[1] - 8), _clamp(base[2] - 8))
        draw.line([(x0, y0), (x0 + length, y0 + rng.randint(-2, 2))], fill=scuff_col, width=1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / filename
    img.save(out_path, "PNG")
    return out_path


def main():
    for fn, head, sub, light in SIGNS:
        p = make_sign(fn, head, sub, light)
        print("Generated:", p)
    print("ALL_6_LAB_SIGNS_COMPLETE")


if __name__ == "__main__":
    main()
