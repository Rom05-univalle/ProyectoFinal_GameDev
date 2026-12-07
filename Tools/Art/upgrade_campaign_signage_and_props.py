"""Upgrades all 22 environmental signs across Mission01-Mission05, generates a
detailed weathered quarantine face texture for Prop_SafetySign, and adds realistic
grime/wear + desaturates overly bright flat yellow/orange/red blocks on
T_IndustrialProps_BaseColor.png and T_LabRooftop_BaseColor.png.

Run with system Python (Pillow 13+):
  python Tools/Art/upgrade_campaign_signage_and_props.py
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONT_BOLD = ROOT / "Game/Assets/_Project/UI/Fonts/BarlowCondensed-SemiBold.ttf"
FONT_REG = ROOT / "Game/Assets/_Project/UI/Fonts/Barlow-Medium.ttf"


def clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def draw_chevron_bar(draw, x0, y0, x1, y1, col_a, col_b, stripe_w=22):
    draw.rectangle([x0, y0, x1, y1], fill=col_a)
    h = y1 - y0
    x = x0 - h
    while x < x1 + h:
        poly = [(x, y1), (x + stripe_w, y1), (x + stripe_w + h, y0), (x + h, y0)]
        draw.polygon(poly, fill=col_b)
        x += stripe_w * 2


def draw_icon(draw, kind, cx, cy, r, fg, accent):
    """Draws crisp geometric industrial/transit/biolab pictograms."""
    if kind == "arrow_right":
        draw.polygon([
            (cx - r * 0.65, cy - r * 0.22),
            (cx + r * 0.05, cy - r * 0.22),
            (cx + r * 0.05, cy - r * 0.58),
            (cx + r * 0.72, cy),
            (cx + r * 0.05, cy + r * 0.58),
            (cx + r * 0.05, cy + r * 0.22),
            (cx - r * 0.65, cy + r * 0.22),
        ], fill=accent)
    elif kind == "metro":
        draw.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78], outline=accent, width=7)
        # Bold M glyph
        pts = [
            (cx - r * 0.42, cy + r * 0.42),
            (cx - r * 0.42, cy - r * 0.40),
            (cx - r * 0.20, cy - r * 0.40),
            (cx, cy + r * 0.02),
            (cx + r * 0.20, cy - r * 0.40),
            (cx + r * 0.42, cy - r * 0.40),
            (cx + r * 0.42, cy + r * 0.42),
            (cx + r * 0.24, cy + r * 0.42),
            (cx + r * 0.24, cy - r * 0.10),
            (cx, cy + r * 0.28),
            (cx - r * 0.24, cy - r * 0.10),
            (cx - r * 0.24, cy + r * 0.42),
        ]
        draw.polygon(pts, fill=fg)
    elif kind == "bolt":
        # Warning triangle + lightning bolt
        tri = [(cx, cy - r * 0.76), (cx + r * 0.74, cy + r * 0.62), (cx - r * 0.74, cy + r * 0.62)]
        draw.polygon(tri, outline=accent, fill=None)
        draw.line([tri[0], tri[1], tri[2], tri[0]], fill=accent, width=6, joint="curve")
        bolt = [
            (cx + r * 0.06, cy - r * 0.34),
            (cx - r * 0.20, cy + r * 0.06),
            (cx + r * 0.02, cy + r * 0.06),
            (cx - r * 0.10, cy + r * 0.46),
            (cx + r * 0.24, cy - r * 0.04),
            (cx + r * 0.02, cy - r * 0.04),
        ]
        draw.polygon(bolt, fill=fg)
    elif kind == "lock":
        # Sealed containment padlock / barrier diamond
        dia = [(cx, cy - r * 0.75), (cx + r * 0.75, cy), (cx, cy + r * 0.75), (cx - r * 0.75, cy)]
        draw.polygon(dia, outline=accent, fill=None)
        draw.line(dia + [dia[0]], fill=accent, width=6)
        draw.arc([cx - r * 0.26, cy - r * 0.42, cx + r * 0.26, cy + r * 0.05], 180, 360, fill=fg, width=6)
        draw.rectangle([cx - r * 0.34, cy - r * 0.14, cx + r * 0.34, cy + r * 0.36], fill=fg)
    elif kind == "bio":
        # Biohazard trefoil emblem
        draw.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78], outline=accent, width=5)
        for k in range(3):
            a = math.radians(k * 120 - 90)
            ox = cx + math.cos(a) * r * 0.28
            oy = cy + math.sin(a) * r * 0.28
            draw.ellipse([ox - r * 0.28, oy - r * 0.28, ox + r * 0.28, oy + r * 0.28], outline=accent, width=7)
        draw.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16], fill=fg)
    elif kind == "med":
        # Medical triage cross
        draw.rounded_rectangle([cx - r * 0.74, cy - r * 0.74, cx + r * 0.74, cy + r * 0.74], radius=12, outline=accent, width=5)
        draw.rectangle([cx - r * 0.18, cy - r * 0.48, cx + r * 0.18, cy + r * 0.48], fill=accent)
        draw.rectangle([cx - r * 0.48, cy - r * 0.18, cx + r * 0.48, cy + r * 0.18], fill=accent)
    elif kind == "heli":
        # Helipad H inside circle
        draw.ellipse([cx - r * 0.76, cy - r * 0.76, cx + r * 0.76, cy + r * 0.76], outline=accent, width=7)
        draw.rectangle([cx - r * 0.38, cy - r * 0.44, cx - r * 0.18, cy + r * 0.44], fill=fg)
        draw.rectangle([cx + r * 0.18, cy - r * 0.44, cx + r * 0.38, cy + r * 0.44], fill=fg)
        draw.rectangle([cx - r * 0.34, cy - r * 0.10, cx + r * 0.34, cy + r * 0.10], fill=fg)
    elif kind == "train":
        # Front silhouette of metro/evac train
        draw.rounded_rectangle([cx - r * 0.48, cy - r * 0.62, cx + r * 0.48, cy + r * 0.42], radius=12, outline=fg, width=6)
        draw.rectangle([cx - r * 0.34, cy - r * 0.44, cx + r * 0.34, cy - r * 0.04], fill=accent)
        draw.ellipse([cx - r * 0.32, cy + r * 0.14, cx - r * 0.14, cy + r * 0.32], fill=fg)
        draw.ellipse([cx + r * 0.14, cy + r * 0.14, cx + r * 0.32, cy + r * 0.32], fill=fg)
        draw.line([(cx - r * 0.38, cy + r * 0.48), (cx - r * 0.56, cy + r * 0.72)], fill=accent, width=5)
        draw.line([(cx + r * 0.38, cy + r * 0.48), (cx + r * 0.56, cy + r * 0.72)], fill=accent, width=5)
    elif kind == "bridge":
        # Arch bridge / truss glyph
        draw.line([(cx - r * 0.74, cy + r * 0.16), (cx + r * 0.74, cy + r * 0.16)], fill=fg, width=7)
        draw.arc([cx - r * 0.68, cy - r * 0.46, cx + r * 0.68, cy + r * 0.78], 180, 360, fill=accent, width=7)
        for dx in (-0.42, 0.0, 0.42):
            draw.line([(cx + r * dx, cy - r * 0.34), (cx + r * dx, cy + r * 0.52)], fill=fg, width=4)
    elif kind == "gear":
        # Industrial hub / technical corridor
        draw.ellipse([cx - r * 0.50, cy - r * 0.50, cx + r * 0.50, cy + r * 0.50], outline=accent, width=10)
        draw.ellipse([cx - r * 0.20, cy - r * 0.20, cx + r * 0.20, cy + r * 0.20], fill=fg)
        for k in range(8):
            a = k * math.pi / 4.0
            x0, y0 = cx + math.cos(a) * r * 0.46, cy + math.sin(a) * r * 0.46
            x1, y1 = cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72
            draw.line([(x0, y0), (x1, y1)], fill=accent, width=9)
    elif kind == "arch":
        # Commercial arcade / passage columns
        draw.rectangle([cx - r * 0.68, cy - r * 0.58, cx + r * 0.68, cy - r * 0.38], fill=accent)
        draw.rectangle([cx - r * 0.68, cy + r * 0.42, cx + r * 0.68, cy + r * 0.58], fill=fg)
        for dx in (-0.46, 0.0, 0.46):
            draw.rectangle([cx + r * dx - 8, cy - r * 0.34, cx + r * dx + 8, cy + r * 0.40], fill=fg)
    else:  # tower / radar / data
        draw.ellipse([cx - r * 0.68, cy - r * 0.68, cx + r * 0.68, cy + r * 0.68], outline=accent, width=4)
        draw.ellipse([cx - r * 0.38, cy - r * 0.38, cx + r * 0.38, cy + r * 0.38], outline=fg, width=4)
        draw.line([(cx, cy - r * 0.74), (cx, cy + r * 0.74)], fill=fg, width=3)
        draw.line([(cx - r * 0.74, cy), (cx + r * 0.74, cy)], fill=fg, width=3)
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=accent)


def make_weathered_sign(out_path, headline, subtitle, code_tag, icon_kind, palette, has_chevrons=False):
    w, h = 1024, 256
    rng = random.Random(str(out_path.name))

    base = palette["base"]
    panel = palette["panel"]
    fg_main = palette["fg"]
    fg_sub = palette["sub"]
    accent = palette["accent"]
    rim_out = palette["rim_out"]
    rim_in = palette["rim_in"]
    rust_bias = palette.get("rust", 1.0)

    # 1. Brushed & rain-streaked metallic/enamel backing
    img = Image.new("RGB", (w, h), base)
    px = img.load()
    col_streaks = [rng.uniform(-9.0, 5.0) for _ in range(w)]
    for _ in range(2):
        for x in range(1, w - 1):
            col_streaks[x] = 0.25 * col_streaks[x - 1] + 0.5 * col_streaks[x] + 0.25 * col_streaks[x + 1]
    row_brush = [rng.uniform(-4.0, 4.0) for _ in range(h)]

    for y in range(h):
        ny = y / float(h - 1)
        # Subtle top grime + bottom splash darkening
        edge_v = -16.0 * max(0.0, 1.0 - ny * 7.5) - 14.0 * max(0.0, 1.0 - (1.0 - ny) * 6.0)
        # Slight metallic sheen highlight band in upper-middle
        sheen = 7.0 * math.exp(-((ny - 0.32) / 0.18) ** 2)
        streak_fade = max(0.0, 1.0 - ny * 1.15)
        for x in range(w):
            nx = x / float(w - 1)
            edge_h = -15.0 * max(0.0, 1.0 - nx * 18.0) - 15.0 * max(0.0, 1.0 - (1.0 - nx) * 18.0)
            grain = rng.uniform(-3.5, 3.5)
            d = edge_v + edge_h + sheen + col_streaks[x] * streak_fade + row_brush[y] * 0.55 + grain
            # Subtle rust/oxidation near perimeter bolts & bottom seam
            near_edge = 1.0 if (nx < 0.045 or nx > 0.955 or ny < 0.09 or ny > 0.91) else 0.0
            rust = near_edge * rust_bias * rng.uniform(0.0, 7.0)
            px[x, y] = (
                clamp(base[0] + d + rust),
                clamp(base[1] + d + rust * 0.25),
                clamp(base[2] + d - rust * 0.6),
            )

    img = img.filter(ImageFilter.GaussianBlur(radius=0.45))
    draw = ImageDraw.Draw(img)

    # 2. Recessed riveted architectural frame & subtle accent side-column
    draw.rectangle([0, 0, w - 1, h - 1], outline=rim_out, width=10)
    draw.rectangle([14, 14, w - 15, h - 15], outline=rim_in, width=2)

    # Left icon badge module (x: 24..216)
    draw.rectangle([24, 24, 214, h - 25], fill=panel, outline=rim_in, width=2)
    # Thin vertical accent bar along left inner edge of badge
    draw.rectangle([24, 24, 34, h - 25], fill=accent)

    # Optional subtle weathered hazard chevron strip along very bottom right (narrow, refined, NOT loud!)
    if has_chevrons:
        draw_chevron_bar(draw, 228, h - 36, w - 28, h - 24, panel, accent, stripe_w=16)
    else:
        draw.rectangle([228, h - 30, w - 28, h - 24], fill=accent)

    # Draw custom icon inside left badge
    draw_icon(draw, icon_kind, 122, h // 2, 54, fg_main, accent)

    # Corner hex/slotted bolts with rust halos
    for bx, by in ((42, 40), (w - 40, 40), (42, h - 40), (w - 40, h - 40)):
        draw.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=rim_out)
        draw.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=rim_in, outline=rim_out, width=2)
        draw.line([(bx - 4, by - 2), (bx + 4, by + 2)], fill=rim_out, width=2)

    # 3. Crisp industrial typography + right-aligned sector code stamp
    text_left = 248
    text_right = w - 64
    max_w = text_right - text_left

    head_size = 78
    f_head = ImageFont.truetype(str(FONT_BOLD), head_size)
    while draw.textbbox((0, 0), headline, font=f_head)[2] > max_w and head_size > 40:
        head_size -= 2
        f_head = ImageFont.truetype(str(FONT_BOLD), head_size)

    sub_size = 30
    f_sub = ImageFont.truetype(str(FONT_REG), sub_size)
    while draw.textbbox((0, 0), subtitle, font=f_sub)[2] > (max_w - 130) and sub_size > 19:
        sub_size -= 2
        f_sub = ImageFont.truetype(str(FONT_REG), sub_size)

    f_code = ImageFont.truetype(str(FONT_BOLD), 26)

    # Subtle drop shadow on headline for readability on weathered metal
    hb = draw.textbbox((0, 0), headline, font=f_head)
    hy = 40
    draw.text((text_left - hb[0] + 2, hy + 2), headline, font=f_head, fill=rim_out)
    draw.text((text_left - hb[0], hy), headline, font=f_head, fill=fg_main)

    # Technical divider rule with notches
    rule_y = 140
    draw.line([(text_left, rule_y), (text_right, rule_y)], fill=rim_in, width=2)
    draw.rectangle([text_left, rule_y - 2, text_left + 72, rule_y + 2], fill=accent)

    # Subtitle
    sb = draw.textbbox((0, 0), subtitle, font=f_sub)
    draw.text((text_left - sb[0], 158), subtitle, font=f_sub, fill=fg_sub)

    # Small recessed sector code badge on bottom-right
    cb = draw.textbbox((0, 0), code_tag, font=f_code)
    cw = cb[2] - cb[0]
    bx1 = text_right
    bx0 = bx1 - cw - 24
    draw.rectangle([bx0, 154, bx1, 194], fill=panel, outline=rim_in, width=2)
    draw.text((bx0 + 12 - cb[0], 158), code_tag, font=f_code, fill=accent)

    # 4. Realistic paint scratches, grime specks & top-down water streaks over everything
    for _ in range(36):
        x0 = rng.randint(24, w - 40)
        y0 = rng.randint(20, h - 22)
        ln = rng.randint(14, 78)
        dy = rng.randint(-3, 3)
        col = (
            clamp(base[0] + rng.randint(-18, 12)),
            clamp(base[1] + rng.randint(-18, 12)),
            clamp(base[2] + rng.randint(-18, 12)),
        )
        draw.line([(x0, y0), (x0 + ln, y0 + dy)], fill=col, width=1)

    for _ in range(14):
        sx = rng.randint(36, w - 36)
        sh = rng.randint(28, 110)
        col = (clamp(rim_out[0] + 6), clamp(rim_out[1] + 5), clamp(rim_out[2] + 4))
        draw.line([(sx, 14), (sx, 14 + sh)], fill=col, width=rng.randint(1, 2))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")


def make_safety_sign_face():
    """Creates a high-detail 1024x1024 weathered quarantine/hazard graphic for Prop_SafetySign."""
    w, h = 1024, 1024
    rng = random.Random("Prop_SafetySign_Face")

    # Muted weathered industrial ochre/amber enamel (NOT toy neon yellow!)
    base = (182, 146, 56)
    dark = (28, 31, 34)
    red = (146, 42, 34)
    cream = (224, 218, 200)

    img = Image.new("RGB", (w, h), base)
    px = img.load()
    streaks = [rng.uniform(-12.0, 6.0) for _ in range(w)]
    for x in range(1, w - 1):
        streaks[x] = 0.25 * streaks[x - 1] + 0.5 * streaks[x] + 0.25 * streaks[x + 1]

    for y in range(h):
        ny = y / float(h - 1)
        vig_v = -28.0 * ((ny - 0.45) ** 2) * 3.0
        for x in range(w):
            nx = x / float(w - 1)
            vig_h = -22.0 * ((nx - 0.5) ** 2) * 3.0
            d = vig_v + vig_h + streaks[x] * (1.0 - ny * 0.7) + rng.uniform(-6.0, 6.0)
            px[x, y] = (clamp(base[0] + d), clamp(base[1] + d * 0.95), clamp(base[2] + d * 0.8))

    img = img.filter(ImageFilter.GaussianBlur(radius=0.6))
    draw = ImageDraw.Draw(img)

    # Outer dark steel border + weathered hazard chevron top/bottom bands
    draw.rectangle([0, 0, w - 1, h - 1], outline=dark, width=28)
    draw_chevron_bar(draw, 28, 28, w - 28, 108, dark, base, stripe_w=42)
    draw_chevron_bar(draw, 28, h - 108, w - 28, h - 28, dark, base, stripe_w=42)

    # Red quarantine banner header (desaturated weathered crimson)
    draw.rectangle([48, 128, w - 48, 286], fill=red, outline=dark, width=8)
    f_banner = ImageFont.truetype(str(FONT_BOLD), 112)
    title = "CUARENTENA"
    tb = draw.textbbox((0, 0), title, font=f_banner)
    draw.text(((w - (tb[2] - tb[0])) // 2 - tb[0], 144), title, font=f_banner, fill=cream)

    # Central biohazard / warning triangle emblem
    cx, cy = w // 2, 545
    tri = [(cx, cy - 190), (cx + 210, cy + 150), (cx - 210, cy + 150)]
    draw.polygon(tri, fill=base, outline=dark)
    draw.line(tri + [tri[0]], fill=dark, width=20, joint="curve")
    draw_icon(draw, "bio", cx, cy + 36, 98, dark, dark)

    # Bottom stencil warning block
    draw.rectangle([48, 742, w - 48, 886], fill=dark)
    f_sub1 = ImageFont.truetype(str(FONT_BOLD), 64)
    f_sub2 = ImageFont.truetype(str(FONT_REG), 36)
    s1 = "PELIGRO BIOLÓGICO"
    s2 = "PROHIBIDO EL PASO · PROTOCOLO 04"
    b1 = draw.textbbox((0, 0), s1, font=f_sub1)
    b2 = draw.textbbox((0, 0), s2, font=f_sub2)
    draw.text(((w - (b1[2] - b1[0])) // 2 - b1[0], 754), s1, font=f_sub1, fill=cream)
    draw.text(((w - (b2[2] - b2[0])) // 2 - b2[0], 832), s2, font=f_sub2, fill=(196, 166, 92))

    # Scratches, chipped paint, mud specks along bottom
    for _ in range(90):
        x0 = rng.randint(32, w - 48)
        y0 = rng.randint(32, h - 48)
        ln = rng.randint(18, 95)
        col = (64, 58, 48) if rng.random() < 0.65 else (112, 96, 72)
        draw.line([(x0, y0), (x0 + ln, y0 + rng.randint(-12, 12))], fill=col, width=rng.randint(1, 3))

    out_path = ROOT / "Game/Assets/_Project/Art/Environment/Industrial/Textures/T_Prop_SafetySignFace.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    print("Generated:", out_path)


def weather_atlas_loud_colors(atlas_path, seed):
    """Tones down overly saturated cartoony yellow/orange/red blocks in prop atlases
    and blends subtle procedural grime/paint wear so repeated industrial props look
    grounded and cohesive without breaking any UV layout."""
    img = Image.open(atlas_path).convert("RGB")
    w, h = img.size
    px = img.load()
    rng = random.Random(seed)

    # Precompute coarse & fine tileable grime LUTs for fast natural wear
    g_coarse = [[rng.uniform(-1.0, 1.0) for _ in range(64)] for _ in range(64)]

    modified = 0
    for y in range(h):
        gy = (y * 63) // h
        for x in range(w):
            r, g, b = px[x, y]
            if r < 6 and g < 6 and b < 6:
                continue  # Leave black atlas padding untouched
            mx = max(r, g, b)
            mn = min(r, g, b)
            sat = (mx - mn) / float(mx + 1)
            # Detect bright saturated yellow, orange, or red paint zones
            is_warm_loud = (r > 120 and r >= b + 40 and sat > 0.36)
            if is_warm_loud:
                gx = (x * 63) // w
                n = g_coarse[gy][gx]
                micro = ((x * 37 + y * 91) & 31) / 31.0 - 0.5
                wear = n * 14.0 + micro * 10.0
                # Desaturate ~24% toward warm industrial steel/ochre + darken slightly (~12%)
                lum = 0.30 * r + 0.59 * g + 0.11 * b
                nr = r * 0.74 + lum * 0.26
                ng = g * 0.74 + lum * 0.26
                nb = b * 0.74 + lum * 0.26
                px[x, y] = (
                    clamp(nr * 0.87 + wear),
                    clamp(ng * 0.86 + wear * 0.9),
                    clamp(nb * 0.88 + wear * 0.8),
                )
                modified += 1
            elif mx > 35:
                # Subtle micro-grain on non-black metallic/painted panels for tactile richness
                micro = (((x * 19 + y * 53) & 15) - 7.5) * 0.55
                px[x, y] = (clamp(r + micro), clamp(g + micro), clamp(b + micro))

    img.save(atlas_path, "PNG")
    print(f"Weathered atlas {atlas_path.name}: refined {modified} warm-paint pixels")


def main():
    # Palettes — grounded, weathered, cohesive per biome (NO flat toy red/orange/yellow!)
    PAL_CITY_DARK = {
        "base": (36, 40, 46), "panel": (24, 28, 33),
        "fg": (226, 224, 214), "sub": (158, 164, 170),
        "accent": (176, 126, 54), "rim_out": (18, 21, 25), "rim_in": (72, 78, 86), "rust": 1.3,
    }
    PAL_CITY_RED = {
        "base": (38, 36, 40), "panel": (26, 24, 28),
        "fg": (230, 224, 212), "sub": (166, 160, 156),
        "accent": (158, 56, 48), "rim_out": (20, 18, 22), "rim_in": (78, 72, 74), "rust": 1.4,
    }
    PAL_SUBWAY_TRANSIT = {
        "base": (28, 36, 44), "panel": (18, 24, 32),
        "fg": (228, 228, 220), "sub": (152, 168, 178),
        "accent": (72, 148, 172), "rim_out": (14, 18, 24), "rim_in": (62, 76, 88), "rust": 1.0,
    }
    PAL_SUBWAY_HAZARD = {
        "base": (34, 36, 38), "panel": (22, 24, 26),
        "fg": (228, 222, 206), "sub": (162, 162, 156),
        "accent": (178, 122, 42), "rim_out": (16, 18, 20), "rim_in": (70, 74, 78), "rust": 1.5,
    }
    PAL_SUBWAY_SEAL = {
        "base": (36, 32, 34), "panel": (24, 20, 22),
        "fg": (228, 220, 214), "sub": (166, 156, 154),
        "accent": (152, 50, 44), "rim_out": (18, 16, 18), "rim_in": (76, 68, 70), "rust": 1.4,
    }
    PAL_VIADUCT_STEEL = {
        "base": (42, 47, 52), "panel": (28, 32, 36),
        "fg": (224, 222, 212), "sub": (156, 162, 166),
        "accent": (164, 126, 66), "rim_out": (22, 25, 29), "rim_in": (78, 86, 92), "rust": 1.6,
    }
    PAL_VIADUCT_LIGHT = {
        "base": (192, 194, 188), "panel": (42, 47, 52),
        "fg": (28, 33, 38), "sub": (76, 82, 86),
        "accent": (46, 142, 118), "rim_out": (58, 64, 68), "rim_in": (136, 140, 136), "rust": 1.1,
    }
    PAL_LAB_DARK = {
        "base": (34, 40, 48), "panel": (20, 25, 32),
        "fg": (226, 232, 234), "sub": (146, 160, 170),
        "accent": (46, 198, 132), "rim_out": (16, 20, 26), "rim_in": (68, 80, 92), "rust": 0.4,
    }
    PAL_LAB_BREACH = {
        "base": (36, 34, 46), "panel": (22, 20, 32),
        "fg": (228, 226, 236), "sub": (160, 156, 178),
        "accent": (156, 86, 224), "rim_out": (18, 16, 26), "rim_in": (78, 72, 98), "rust": 0.4,
    }
    PAL_LAB_CLINICAL = {
        "base": (196, 202, 204), "panel": (32, 38, 46),
        "fg": (26, 32, 38), "sub": (74, 84, 92),
        "accent": (38, 164, 118), "rim_out": (52, 60, 68), "rim_in": (140, 148, 152), "rust": 0.3,
    }

    CITY = ROOT / "Game/Assets/_Project/Art/Environment/City/Textures"
    SUBWAY = ROOT / "Game/Assets/_Project/Art/Environment/Subway/Textures"
    VIADUCT = ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures"
    LAB = ROOT / "Game/Assets/_Project/Art/Environment/Lab/Textures"

    all_signs = [
        # City (4)
        (CITY / "T_Sign_DespachoIndustrial.png", "DESPACHO INDUSTRIAL", "SECTOR 01 · CARGA Y LOGÍSTICA", "IND-01", "gear", PAL_CITY_DARK, True),
        (CITY / "T_Sign_SalidaAvenida.png", "SALIDA AVENIDA", "RUTA DE EVACUACIÓN · ZONA ESTE", "EV-02", "arrow_right", PAL_CITY_DARK, True),
        (CITY / "T_Sign_PasajeComercial.png", "PASAJE COMERCIAL", "GALERÍA SUR · ACCESO PEATONAL", "GAL-02", "arch", PAL_CITY_RED, False),
        (CITY / "T_Sign_MetroLineaNorte.png", "METRO · LÍNEA NORTE", "ESTACIÓN CENTRAL · ACCESO", "L-04", "metro", PAL_SUBWAY_TRANSIT, False),
        # Subway (6)
        (SUBWAY / "T_Sign_AccesoSellado.png", "ACCESO SELLADO", "CONTENCIÓN DE EMERGENCIA", "SEC-X", "lock", PAL_SUBWAY_SEAL, True),
        (SUBWAY / "T_Sign_AndenLineaNorte.png", "ANDÉN LÍNEA NORTE", "VÍA 01 · CONEXIÓN VIADUCTO", "AND-01", "metro", PAL_SUBWAY_TRANSIT, False),
        (SUBWAY / "T_Sign_CorredorTecnico.png", "CORREDOR TÉCNICO", "MANTENIMIENTO · ACCESO RESTRINGIDO", "TEC-03", "gear", PAL_SUBWAY_HAZARD, False),
        (SUBWAY / "T_Sign_SubestacionTraccion.png", "SUBESTACIÓN TRACCIÓN", "ALTA TENSIÓN · 750V CC", "HV-750", "bolt", PAL_SUBWAY_HAZARD, True),
        (SUBWAY / "T_Sign_TercerRiel.png", "TERCER RIEL · DESVÍO", "PELIGRO ELÉCTRICO · MANIOBRA", "TR-02", "bolt", PAL_SUBWAY_HAZARD, True),
        (SUBWAY / "T_Sign_TrenEvacuacion.png", "TREN DE EVACUACIÓN", "ANDÉN DE SALIDA · PROTOCOLO CERO", "EV-03", "train", PAL_SUBWAY_TRANSIT, False),
        # Viaduct (6)
        (VIADUCT / "T_Sign_ViaductoNorte.png", "VIADUCTO NORTE", "SECTOR 01 · DESVÍO A TORRE", "VD-01", "bridge", PAL_VIADUCT_STEEL, False),
        (VIADUCT / "T_Sign_TorreDesvio.png", "TORRE DE SEÑALIZACIÓN", "SECTOR 02 · PASARELA Y CONTRAPESOS", "VD-02", "tower", PAL_VIADUCT_STEEL, False),
        (VIADUCT / "T_Sign_PasarelaControl.png", "PASARELA SUPERIOR", "NIVEL +3.6 M · RELÉ A", "RL-A", "tower", PAL_VIADUCT_STEEL, False),
        (VIADUCT / "T_Sign_Contrapesos.png", "SALA DE CONTRAPESOS", "PLANTA BAJA · BOMBA B", "HYD-B", "gear", PAL_VIADUCT_STEEL, True),
        (VIADUCT / "T_Sign_PuenteBasculante.png", "PUENTE BASCULANTE", "SECTOR 03 · ACCESO AL CANAL", "VD-03", "bridge", PAL_VIADUCT_STEEL, True),
        (VIADUCT / "T_Sign_LaboratorioNorte.png", "LABORATORIO NORTE", "COMPLEJO BIOCONTENCIÓN · ESCLUSA", "BIO-05", "bio", PAL_VIADUCT_LIGHT, False),
        # Lab (6)
        (LAB / "T_Sign_EsclusaInterior.png", "ESCLUSA INTERIOR", "BIOCONTENCIÓN · NIVEL 0", "ESC-01", "lock", PAL_LAB_CLINICAL, False),
        (LAB / "T_Sign_AlaTriaje.png", "ALA DE TRIAJE", "SECTOR 01 · CUARENTENA", "TRJ-01", "med", PAL_LAB_CLINICAL, False),
        (LAB / "T_Sign_GaleriaCultivo.png", "GALERÍA DE CULTIVO", "SECTOR 02 · CÁMARAS B1–B4", "BIO-02", "bio", PAL_LAB_DARK, False),
        (LAB / "T_Sign_PasarelaDatos.png", "PASARELA OBSERVACIÓN", "NIVEL +3.6 M · TERMINAL A", "DAT-A", "tower", PAL_LAB_DARK, False),
        (LAB / "T_Sign_NucleoPurga.png", "NÚCLEO DE CONTENCIÓN", "PLANTA BAJA · PURGA B", "PRG-B", "bio", PAL_LAB_BREACH, True),
        (LAB / "T_Sign_HelipuertoAzotea.png", "AZOTEA · HELIPUERTO H1", "SECTOR 03 · EXTRACCIÓN AÉREA", "H1-EV", "heli", PAL_LAB_CLINICAL, True),
    ]

    for path, head, sub, code, icon, pal, chev in all_signs:
        make_weathered_sign(path, head, sub, code, icon, pal, has_chevrons=chev)
        print("Sign upgraded:", path.name)

    make_safety_sign_face()

    # Weather flat bright orange/yellow/red blocks on Industrial & Lab Rooftop atlases
    weather_atlas_loud_colors(
        ROOT / "Game/Assets/_Project/Art/Environment/Industrial/Textures/T_IndustrialProps_BaseColor.png",
        seed=101,
    )
    weather_atlas_loud_colors(
        ROOT / "Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabRooftop_BaseColor.png",
        seed=202,
    )
    print("ALL_22_SIGNS_AND_ATLAS_WEATHERING_DONE")


if __name__ == "__main__":
    main()
