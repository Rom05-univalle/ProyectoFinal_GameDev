"""Completely removes flat red, burgundy, orange, and yellow/ochre paint
rectangles baked into doors, pillars, arches, containers, junction boxes, and
props across all 5 campaign levels, converting them into cohesive weathered
brushed gunmetal / dark anodized slate-steel plating with realistic metallic
machining grain.

Leaves intentional signs (T_Sign_*), Prop_SafetySignFace, HeroHeli, MetroTrain,
and Helipad H-deck untouched.

Run with system Python (Pillow 13+):
  python Tools/Art/remove_all_red_yellow_rectangles.py
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def strip_red_yellow_blocks(path: Path, aggressive_olive=False):
    if not path.exists():
        return
    img = Image.open(path).convert("RGB")
    w, h = img.size
    px = img.load()
    changed = 0

    for y in range(h):
        # Subtle horizontal brushed-steel micro-banding
        row_grain = (((y * 29) & 15) - 7.5) * 0.65
        for x in range(w):
            r, g, b = px[x, y]
            if r < 6 and g < 6 and b < 6:
                continue  # Preserve black UV atlas margins

            mx = max(r, g, b)
            mn = min(r, g, b)
            chroma = mx - mn
            sat = chroma / float(mx + 1)

            # 1. Any red / burgundy / crimson / maroon rectangle (R dominates G and B)
            is_red = (r > 52 and (r - g) > 14 and (r - b) > 16 and sat > 0.16)
            # 2. Any yellow / ochre / mustard / orange / olive-yellow rectangle (R & G dominate B)
            is_yellow_orange = (r > 65 and g > 48 and (r - b) > 16 and (g - b) > 12 and sat > 0.16)
            # 3. Extra check for desaturated mustard/olive bars (like the bottom bar on Lab_BlastDoor_Leaf)
            is_olive_bar = aggressive_olive and (r > 58 and g > 54 and (r - b) > 12 and (g - b) > 10 and sat > 0.12)

            if is_red or is_yellow_orange or is_olive_bar:
                lum = (0.30 * r + 0.59 * g + 0.11 * b) / 255.0
                micro = (((x * 17 + y * 53) & 15) - 7.5) * 0.95
                # Convert cleanly to cohesive dark brushed gunmetal / titanium-slate steel
                base_v = 44.0 + lum * 46.0 + row_grain + micro
                px[x, y] = (
                    clamp(base_v * 0.92),
                    clamp(base_v * 0.98),
                    clamp(base_v * 1.08),
                )
                changed += 1

    img.save(path, "PNG")
    print(f"Cleaned {path.name}: {changed} red/orange/yellow pixels -> brushed dark steel")


def main():
    targets = [
        # Mission04 & Mission05 doors (Lab_BlastDoor_Leaf red center + yellow bottom bar!)
        (ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_LabExterior_BaseColor.png", True),
        # Mission05 rooftop blast gate & props
        (ROOT / "Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabRooftop_BaseColor.png", True),
        # Mission05 lab pillars, decon arches, beams
        (ROOT / "Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabArch_BaseColor.png", True),
        # Mission05 consoles & bio crates
        (ROOT / "Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabBioProps_BaseColor.png", True),
        # Mission03 & Mission04 subway security doors & architecture
        (ROOT / "Game/Assets/_Project/Art/Environment/Subway/Textures/T_SubwayArchitecture_BaseColor.png", True),
        (ROOT / "Game/Assets/_Project/Art/Environment/Subway/Textures/T_SubwayProps_BaseColor.png", False),
        # Mission04 viaduct hero props & structures
        (ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_ViaductPropsHero_BaseColor.png", True),
        (ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_ViaductStructure_BaseColor.png", True),
        # Mission01, 02, 04, 05 industrial props (containers, junction boxes, drums, generators)
        (ROOT / "Game/Assets/_Project/Art/Environment/Industrial/Textures/T_IndustrialProps_BaseColor.png", True),
    ]
    for path, agg in targets:
        strip_red_yellow_blocks(path, aggressive_olive=agg)
    print("ALL_RED_YELLOW_RECTANGLES_REMOVED")


if __name__ == "__main__":
    main()
