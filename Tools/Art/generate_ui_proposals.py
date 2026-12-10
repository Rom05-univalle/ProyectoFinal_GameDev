"""Generate the three pre-delivery comparison boards with Pillow.

Run from any directory: python Tools/Art/generate_ui_proposals.py
Fonts are cached outside the project and never imported into the game.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
from tempfile import gettempdir
from urllib.parse import quote
from urllib.request import urlopen

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Game" / "Assets" / "_Project" / "UI"
EVIDENCE = ROOT / "Docs" / "Tests" / "Evidence"
DESTINATION = EVIDENCE / "UI_PROPOSALS"
CACHE = Path(gettempdir()) / "linea-ui-proposal-fonts"
GOOGLE_FONTS = "https://raw.githubusercontent.com/google/fonts/main/ofl/"


def google_font(family, filename):
    folder = CACHE / family
    folder.mkdir(parents=True, exist_ok=True)
    font = folder / filename
    license_file = folder / "OFL.txt"
    for target in (font, license_file):
        if not target.exists():
            with urlopen(GOOGLE_FONTS + family + "/" + quote(target.name), timeout=20) as response:
                target.write_bytes(response.read())
    if "OPEN FONT LICENSE Version 1.1" not in license_file.read_text(encoding="utf-8-sig"):
        raise ValueError(f"Unexpected license for {family}")
    return font


@dataclass(frozen=True)
class Theme:
    code: str
    title: str
    display: Path
    body: Path
    font_names: tuple
    ink: tuple
    panel: tuple
    accent: tuple
    secondary: tuple
    line: tuple


def face(path, size, weight=None):
    font = ImageFont.truetype(str(path), size)
    if weight is not None:
        try:
            axes = font.get_variation_axes()
        except OSError:
            return font
        values = [weight if axis["name"] == b"Weight" else axis["default"] for axis in axes]
        font.set_variation_by_axes(values)
    return font


def background(sheet, source, rect, darkness, centering=(.5, .5)):
    x0, y0, x1, y1 = rect
    frame = ImageOps.fit(source, (x1 - x0, y1 - y0), Image.Resampling.LANCZOS, centering=centering)
    frame = Image.blend(frame, Image.new("RGB", frame.size, (9, 15, 20)), darkness)
    sheet.paste(frame, (x0, y0))


def panel(draw, rect, theme, selected=False):
    x0, y0, x1, y1 = rect
    fill = (*theme.panel, 240)
    stroke = theme.accent if selected else theme.line
    if theme.code == "A":
        cut = 13
        shape = [(x0 + cut, y0), (x1, y0), (x1, y1 - cut),
                 (x1 - cut, y1), (x0, y1), (x0, y0 + cut)]
        draw.polygon(shape, fill=fill, outline=stroke, width=2)
        for y in range(y0 + 4, y1 - cut, 5):
            draw.line((x0 + cut, y, x1 - 5, y), fill=(122, 151, 161, 11))
        if selected:
            draw.line((x0 + cut + 4, y0 + 4, x1 - 6, y0 + 4), fill=(*theme.accent, 140), width=3)
    elif theme.code == "B":
        draw.rectangle(rect, fill=fill, outline=theme.line, width=1)
        for y in range(y0 + 4, y1 - 3, 3):
            for x in range(x0 + 4, x1 - 3, 4):
                grain = ((x * 67) ^ (y * 147)) % 21
                draw.point((x + grain % 3, y), fill=(170, 153, 143, grain + 6))
        for x, y, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1),
                             (x0, y1, 1, -1), (x1, y1, -1, -1)):
            draw.line((x + 14 * dx, y, x, y, x, y + 12 * dy), fill=stroke, width=3)
        if selected:
            for y in range(y0 + 3, y1 - 2):
                t = (y - y0) / (y1 - y0)
                color = tuple(round(a * (1 - t) + b * t) for a, b in zip(theme.accent, (89, 17, 32)))
                draw.line((x0 + 3, y, x0 + 9, y), fill=color)
    else:
        draw.rectangle(rect, fill=fill, outline=stroke, width=1)
        draw.rectangle((x0 + 4, y0 + 4, x1 - 4, y1 - 4), outline=theme.line)
        draw.line((x0 + 10, y0, x0 + 72, y0), fill=theme.secondary, width=2)


def bar(draw, rect, progress, theme, color):
    x0, y0, x1, y1 = rect
    if theme.code == "C":
        for i in range(12):
            left = x0 + (x1 - x0) * i / 12
            right = x0 + (x1 - x0) * (i + 1) / 12 - 3
            draw.rectangle((left, y0, right, y1), fill=color if (i + .5) / 12 <= progress else theme.line)
        return
    draw.rectangle(rect, fill=theme.line)
    draw.rectangle((x0, y0, x0 + (x1 - x0) * progress, y1), fill=color)


def generate_unity_surfaces():
    """Author the 9-slice panel and control sprites for the quarantine theme."""
    destination = PROJECT / "Art" / "Quarantine"
    destination.mkdir(parents=True, exist_ok=True)
    size = 128
    image = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(image)
    pixels = image.load()
    for y in range(size):
        for x in range(size):
            grain = (((x * 101) ^ (y * 157) ^ (x * y * 7)) % 13) - 6
            brushed = ((y * 19 + 7) % 7) - 3
            value = 31 + round((grain + brushed) / 3)
            pixels[x, y] = (value, value, value, 255)
    draw.rectangle((1, 1, size - 2, size - 2), outline=(84, 84, 84, 255))
    for x, y, dx, dy in ((1, 1, 1, 1), (126, 1, -1, 1), (1, 126, 1, -1), (126, 126, -1, -1)):
        draw.line((x + 14 * dx, y, x, y, x, y + 14 * dy), fill=(116, 116, 116, 255), width=2)
    image.save(destination / "QuarantinePanel.png")

    for asset, base, corner, accent, arrow in (
        ("QuarantineHomeNormal", (36, 38, 42), (131, 137, 146), False, False),
        ("QuarantineHomeHover", (46, 46, 51), (231, 67, 89), False, True),
        ("QuarantineHomeFocus", (43, 44, 48), (239, 68, 88), True, True),
        ("QuarantineHomePressed", (53, 36, 43), (255, 106, 122), True, True),
        ("QuarantineControlFocus", (48, 45, 51), (233, 68, 89), True, False),
        ("QuarantineControlPressed", (71, 34, 45), (255, 106, 122), True, False),
        ("QuarantineControlActive", (90, 32, 44), (226, 71, 92), True, False),
        ("QuarantineControlDisabled", (28, 29, 32), (87, 93, 102), False, False),
    ):
        width, height = 128, 64
        image = Image.new("RGBA", (width, height))
        pixels = image.load()
        for y in range(height):
            for x in range(width):
                grain = (((x * 101) ^ (y * 157) ^ (x * y * 7)) % 7) - 3
                pixels[x, y] = tuple(channel + grain for channel in base) + (248,)

        draw = ImageDraw.Draw(image)
        draw.rectangle((1, 1, width - 2, height - 2), outline=(82, 87, 96, 255))
        corners = ((1, 1, 1, 1), (width - 3, 1, -1, 1),
                   (1, height - 3, 1, -1), (width - 3, height - 3, -1, -1))
        if accent:
            draw.rectangle((2, 3, 6, height - 4), fill=(130, 39, 52, 255))
        if arrow:
            draw.line((width - 29, 26, width - 22, 32, width - 29, 38),
                      fill=(226, 230, 236, 255), width=3, joint="curve")
        for x, y, dx, dy in corners:
            draw.rectangle((min(x, x + 15 * dx), y, max(x, x + 15 * dx), y + 1), fill=corner)
            draw.rectangle((x, min(y, y + 14 * dy), x + 1, max(y, y + 14 * dy)), fill=corner)
        image.save(destination / f"{asset}.png")


def generate(theme, menu_image, mission_image):
    sheet = Image.new("RGB", (1920, 1080), theme.ink)
    draw = ImageDraw.Draw(sheet, "RGBA")
    display = {n: face(theme.display, n, 730) for n in (27, 33, 56, 68)}
    body = {n: face(theme.body, n, 480) for n in (15, 17, 19, 22, 25)}
    white = (237, 239, 238)
    muted = (177, 187, 193)
    draw.rectangle((56, 40, 59, 138), fill=theme.accent)
    draw.text((75, 39), f"LÍNEA DE RUPTURA  /  PROPUESTA {theme.code}", font=body[19], fill=theme.secondary)
    draw.text((72, 63), theme.title, font=display[56], fill=white)
    draw.text((1862, 101), "MENÚ · HUD · CLASES", font=body[19], fill=muted, anchor="ra")
    draw.line((56, 150, 1864, 150), fill=theme.line, width=2)

    menu = (56, 213, 752, 720)
    hud = (780, 213, 1864, 720)
    for x, title in ((56, "Menú principal"), (780, "HUD en partida")):
        draw.text((x, 169), title, font=display[27], fill=white)
    background(sheet, menu_image, menu, .30, (.47, .53))
    # The central crop removes the old HUD before overlaying the proposal.
    background(sheet, mission_image, hud, .12, (.51, .50))
    draw.rectangle(menu, outline=theme.line, width=2)
    draw.rectangle(hud, outline=theme.line, width=2)
    for x in range(menu[0] + 1, menu[0] + 537):
        alpha = int(205 * (1 - (x - menu[0]) / 537) ** .87)
        draw.line((x, menu[1] + 1, x, menu[3] - 1), fill=(8, 13, 17, alpha))

    draw.text((93, 250), "LÍNEA DE", font=display[68], fill=white)
    draw.text((93, 313), "RUPTURA", font=display[68], fill=white)
    draw.text((98, 412), "Campaña cooperativa de supervivencia", font=body[19], fill=white)
    for index, label in enumerate(("Campaña individual", "Jugar cooperativo", "Clases y mejoras", "Opciones")):
        y = 468 + index * 53
        panel(draw, (98, y, 422, y + 45), theme, selected=index == 0)
        draw.text((121, y + 22), label, font=body[22], fill=white, anchor="lm")
        if index == 0:
            draw.line((397, y + 17, 403, y + 22, 397, y + 27), fill=theme.secondary, width=2)

    panel(draw, (800, 233, 1323, 297), theme)
    draw.text((818, 246), "03 / AZOTEA", font=body[15], fill=theme.secondary)
    draw.text((818, 267), "Defiende el acceso al helipuerto · 48 s", font=body[19], fill=white)
    if theme.code == "A":
        draw.text((1306, 246), "SEC-05 // LIVE", font=body[15], fill=muted, anchor="ra")
    for index, (name, role, status, ratio) in enumerate(
        (("Samir", "Médico", "82 %", .82), ("Nadia", "Fusilera", "CAÍDA · 32 s", .53))
    ):
        y = 310 + index * 52
        panel(draw, (800, y, 1125, y + 43), theme)
        draw.text((814, y + 7), f"{name} · {role}", font=body[17], fill=white)
        draw.text((1110, y + 8), status, font=body[15], fill=theme.accent if index else muted, anchor="ra")
        bar(draw, (814, y + 32, 1110, y + 35), ratio, theme, theme.accent if index else theme.secondary)

    panel(draw, (800, 596, 1064, 684), theme)
    draw.text((815, 609), "SALUD  76", font=body[19], fill=white)
    bar(draw, (815, 635, 1048, 641), .76, theme, theme.accent)
    draw.text((815, 651), "RESISTENCIA  58", font=body[17], fill=muted)
    bar(draw, (815, 676, 1048, 679), .58, theme, theme.secondary)

    panel(draw, (1510, 558, 1844, 684), theme)
    draw.text((1526, 569), "FUSIL / TIER 2", font=display[27], fill=white)
    draw.text((1827, 602), "07 / 24", font=display[33], fill=theme.secondary, anchor="rm")
    draw.line((1526, 624, 1828, 624), fill=theme.line)
    draw.text((1526, 634), "1  Fusil      2  Machete", font=body[17], fill=muted)
    draw.text((1526, 658), "H  Botiquines 1", font=body[17], fill=white)
    panel(draw, (1096, 645, 1488, 683), theme)
    draw.text((1292, 663), "Mantén E · Reanimar", font=body[19], fill=white, anchor="mm")

    draw.text((56, 744), "Opciones / Clases", font=display[27], fill=white)
    panel(draw, (56, 791, 1093, 1027), theme)
    draw.text((84, 806), "MÉDICO", font=display[33], fill=white)
    draw.text((84, 850), "Tratamiento y reanimación", font=body[19], fill=muted)
    for i, label in enumerate(("INCLUIDO", "BOTIQUÍN", "CURACIÓN", "REANIMACIÓN")):
        x = 84 + i * 245
        panel(draw, (x, 900, x + 222, 998), theme, selected=i == 1)
        draw.text((x + 15, 912), f"NIVEL {i + 1}", font=display[27], fill=white)
        draw.text((x + 16, 957), label, font=body[15], fill=theme.secondary)

    panel(draw, (1120, 791, 1864, 1027), theme)
    draw.text((1148, 812), "Tipografía para el juego", font=body[19], fill=muted)
    draw.text((1148, 847), theme.font_names[0], font=display[33], fill=white)
    draw.text((1148, 900), theme.font_names[1] + "  /  Datos y texto", font=body[22], fill=white)
    draw.text((1148, 969), "Ambas fuentes · SIL Open Font License 1.1", font=body[17], fill=theme.secondary)
    DESTINATION.mkdir(parents=True, exist_ok=True)
    sheet.save(DESTINATION / f"UI_Proposal_{theme.code}.png", optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unity-surfaces", action="store_true")
    args = parser.parse_args()
    if args.unity_surfaces:
        generate_unity_surfaces()
        return
    fonts = PROJECT / "Fonts"
    themes = (
        Theme("A", "Bio-Contención Táctica", fonts / "BarlowCondensed-SemiBold.ttf", fonts / "Barlow-Medium.ttf",
              ("Barlow Condensed", "Barlow"), (13, 22, 27), (20, 35, 42), (236, 64, 91), (145, 211, 209), (73, 108, 116)),
        Theme("B", "Protocolo Cuarentena Desgastado", google_font("rajdhani", "Rajdhani-Bold.ttf"),
              google_font("chivo", "Chivo[wght].ttf"), ("Rajdhani", "Chivo"),
              (22, 23, 25), (35, 36, 39), (222, 63, 77), (194, 199, 207), (82, 85, 90)),
        Theme("C", "Terminal Clínica de Respuesta", google_font("exo2", "Exo2[wght].ttf"),
              google_font("ibmplexmono", "IBMPlexMono-Regular.ttf"), ("Exo 2", "IBM Plex Mono"),
              (13, 22, 31), (17, 31, 44), (239, 82, 104), (249, 190, 104), (65, 95, 120)),
    )
    with Image.open(PROJECT / "Art" / "OvergrownCity.png") as source:
        menu = source.convert("RGB")
    with Image.open(EVIDENCE / "MISSION05" / "M05_QA_Sector03_HeliApproach.png") as source:
        mission = source.convert("RGB")
    w, h = mission.size
    mission = mission.crop((int(.12 * w), int(.17 * h), int(.68 * w), int(.70 * h)))
    for theme in themes:
        generate(theme, menu, mission)


if __name__ == "__main__":
    main()
