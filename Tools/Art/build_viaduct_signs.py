"""Generate 6 understated, weathered industrial metal signage plates for Mission04."""
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
FONT_BOLD = ROOT / "Game/Assets/_Project/UI/Fonts/BarlowCondensed-SemiBold.ttf"
FONT_REG = ROOT / "Game/Assets/_Project/UI/Fonts/Barlow-Medium.ttf"
OUT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures"

# Muted weathered railway/industrial steel plates (no bright red/cyan UI accents)
SIGNS = [
    ("T_Sign_ViaductoNorte.png", "VIADUCTO NORTE", "SECTOR 01  ·  DESVÍO A TORRE", False),
    ("T_Sign_TorreDesvio.png", "TORRE DE SEÑALIZACIÓN", "SECTOR 02  ·  PASARELA Y CONTRAPESOS", False),
    ("T_Sign_PasarelaControl.png", "PASARELA SUPERIOR", "NIVEL +3.6 M  ·  RELÉ A", False),
    ("T_Sign_Contrapesos.png", "SALA DE CONTRAPESOS", "PLANTA BAJA  ·  BOMBA B", False),
    ("T_Sign_PuenteBasculante.png", "PUENTE BASCULANTE", "SECTOR 03  ·  ACCESO AL CANAL", False),
    ("T_Sign_LaboratorioNorte.png", "LABORATORIO NORTE", "COMPLEJO DE BIOCONTENCIÓN  ·  ESCLUSA", True),
]


def _clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def make_sign(filename, headline, subtitle, light_plate):
    w, h = 1024, 256
    rng = random.Random(filename)

    base = (204, 203, 196) if light_plate else (46, 51, 55)
    fg_main = (34, 38, 42) if light_plate else (218, 215, 204)
    fg_sub = (84, 88, 90) if light_plate else (156, 161, 163)
    rule_col = (128, 130, 126) if light_plate else (98, 105, 110)
    rim_outer = (78, 82, 84) if light_plate else (30, 34, 37)
    rim_inner = (150, 150, 144) if light_plate else (74, 80, 84)

    # Weathered metal plate backdrop with subtle tonal variation & rain grime
    img = Image.new("RGB", (w, h), base)
    px = img.load()
    col_streaks = [rng.uniform(-7.0, 4.0) for _ in range(w)]
    for x in range(1, w - 1):
        col_streaks[x] = 0.25 * col_streaks[x - 1] + 0.5 * col_streaks[x] + 0.25 * col_streaks[x + 1]

    for y in range(h):
        ny = y / float(h - 1)
        # Subtle top rain-darkening and bottom dirt gradient
        edge_v = -11.0 * (1.0 - min(1.0, ny * 6.0)) - 9.0 * (1.0 - min(1.0, (1.0 - ny) * 5.0))
        streak_fade = max(0.0, 1.0 - ny * 1.35)
        for x in range(w):
            nx = x / float(w - 1)
            edge_h = -10.0 * (1.0 - min(1.0, nx * 16.0)) - 10.0 * (1.0 - min(1.0, (1.0 - nx) * 16.0))
            grain = rng.uniform(-3.5, 3.5)
            d = edge_v + edge_h + col_streaks[x] * streak_fade + grain
            # Very subtle warm rust patina near edges
            rust = 2.0 if (nx < 0.04 or nx > 0.96 or ny < 0.09 or ny > 0.91) else 0.0
            px[x, y] = (
                _clamp(base[0] + d + rust),
                _clamp(base[1] + d),
                _clamp(base[2] + d - rust * 0.8),
            )

    img = img.filter(ImageFilter.GaussianBlur(radius=0.55))
    draw = ImageDraw.Draw(img)

    # Simple recessed steel border (no bright UI accent stripes)
    draw.rectangle([0, 0, w - 1, h - 1], outline=rim_outer, width=8)
    draw.rectangle([14, 14, w - 15, h - 15], outline=rim_inner, width=2)

    # Small recessed mounting bolts in the four corners
    for bx, by in ((36, 36), (w - 36, 36), (36, h - 36), (w - 36, h - 36)):
        draw.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=rim_outer, outline=rim_inner, width=2)
        draw.line([(bx - 4, by), (bx + 4, by)], fill=rim_inner, width=1)

    # Centered clean industrial typography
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

    hx = (w - hw) // 2 - hb[0]
    hy = 48
    draw.text((hx, hy), headline, font=f_head, fill=fg_main)

    # Thin understated horizontal divider
    rule_y = 148
    draw.line([(120, rule_y), (w - 120, rule_y)], fill=rule_col, width=2)

    sx = (w - sw) // 2 - sb[0]
    sy = 166
    draw.text((sx, sy), subtitle, font=f_sub, fill=fg_sub)

    # Subtle weathered surface dust scuffs over paint so text integrates with plate
    for _ in range(18):
        x0 = rng.randint(40, w - 60)
        y0 = rng.randint(24, h - 24)
        length = rng.randint(18, 64)
        alpha_col = (
            _clamp(base[0] + rng.randint(-12, 10)),
            _clamp(base[1] + rng.randint(-12, 10)),
            _clamp(base[2] + rng.randint(-12, 10)),
        )
        draw.line([(x0, y0), (x0 + length, y0 + rng.randint(-2, 2))], fill=alpha_col, width=1)

    out_path = OUT_DIR / filename
    img.save(out_path, "PNG")
    return out_path


def run():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item in SIGNS:
        p = make_sign(*item)
        print("SIGN:", p)


if __name__ == "__main__":
    run()
