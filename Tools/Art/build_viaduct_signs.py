"""Generate 6 crisp opaque BarlowCondensed signage plates for Mission04 (Viaducto roto)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONT_BOLD = ROOT / "Game/Assets/_Project/UI/Fonts/BarlowCondensed-SemiBold.ttf"
FONT_REG = ROOT / "Game/Assets/_Project/UI/Fonts/Barlow-Medium.ttf"
OUT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures"

SIGNS = [
    ("T_Sign_ViaductoNorte.png", "SECTOR 01  ·  VIADUCTO NORTE", "TRAMO FERROVIARIO COLAPSADO — DESVÍO A TORRE", (34, 42, 50), (168, 36, 36)),
    ("T_Sign_TorreDesvio.png", "SECTOR 02  ·  TORRE DE SEÑALIZACIÓN", "PASARELA SUPERIOR Y SALA DE CONTRAPESOS", (38, 44, 52), (196, 138, 28)),
    ("T_Sign_PasarelaControl.png", "PASARELA SUPERIOR  ·  NIVEL +3.6 M", "RELÉ HIDRÁULICO A — CONTROL DE VÍAS", (30, 38, 46), (48, 168, 192)),
    ("T_Sign_Contrapesos.png", "SALA DE CONTRAPESOS  ·  PLANTA BAJA", "BOMBA HIDRÁULICA B — APERTURA DE COMPUERTA", (36, 40, 44), (196, 138, 28)),
    ("T_Sign_PuenteBasculante.png", "SECTOR 03  ·  PUENTE BASCULANTE", "ACCESO PERIMETRAL — VERIFICAR DESCENSO ANTES DE CRUZAR", (34, 38, 42), (186, 42, 42)),
    ("T_Sign_LaboratorioNorte.png", "COMPLEJO BIOCONTENCIÓN  ·  LABORATORIO NORTE", "ESCLUSA EXTERIOR — PROTOCOLO DE SELLADO ACTIVO", (232, 236, 238), (164, 28, 32)),
]


def make_sign(filename, headline, subtitle, bg_rgb, accent_rgb):
    w, h = 1024, 256
    img = Image.new("RGB", (w, h), bg_rgb)
    draw = ImageDraw.Draw(img)

    # Light or dark background determines text color
    luma = 0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2]
    fg_main = (24, 28, 32) if luma > 140 else (240, 242, 240)
    fg_sub = (70, 76, 82) if luma > 140 else (188, 196, 202)
    border_col = (58, 64, 70) if luma > 140 else (72, 80, 88)

    # Outer industrial bevel frame & bold left/top accent stripe
    draw.rectangle([0, 0, w - 1, h - 1], outline=border_col, width=10)
    draw.rectangle([10, 10, 42, h - 11], fill=accent_rgb)
    draw.rectangle([42, 10, w - 11, 26], fill=accent_rgb)
    draw.rectangle([42, h - 22, w - 11, h - 11], fill=border_col)

    # Corner bolt rivets
    for bx, by in ((66, 46), (w - 34, 46), (66, h - 42), (w - 34, h - 42)):
        draw.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=border_col, outline=(20, 22, 24), width=2)

    f_head = ImageFont.truetype(str(FONT_BOLD), 66)
    f_sub = ImageFont.truetype(str(FONT_REG), 30)

    # Fit headline and subtitle widths cleanly with generous margins
    max_w = w - 184
    size = 64
    while draw.textbbox((0, 0), headline, font=f_head)[2] > max_w and size > 36:
        size -= 2
        f_head = ImageFont.truetype(str(FONT_BOLD), size)
    sub_size = 30
    while draw.textbbox((0, 0), subtitle, font=f_sub)[2] > max_w and sub_size > 20:
        sub_size -= 2
        f_sub = ImageFont.truetype(str(FONT_REG), sub_size)

    draw.text((88, 66), headline, font=f_head, fill=fg_main)
    draw.line([(88, 154), (w - 58, 154)], fill=accent_rgb, width=4)
    draw.text((88, 170), subtitle, font=f_sub, fill=fg_sub)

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
