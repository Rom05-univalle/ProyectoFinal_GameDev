"""Removes loud flat yellow/orange/red trim blocks from LabArch & Subway/Viaduct
architecture textures (such as the bright yellow strips on Lab_DeconArch and
Lab_AtriumColumn pillars), converting them into refined weathered gunmetal /
anodized slate-steel trim so pillars and doors feel cohesive and realistic.

Run with system Python (Pillow 13+):
  python Tools/Art/refine_arch_pillar_trim.py
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def refine_lab_arch_yellow_trim(path: Path):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    px = img.load()
    changed = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r < 8 and g < 8 and b < 8:
                continue
            # Detect warm yellow/ochre strips baked onto Lab_DeconArch & Lab_AtriumColumn pillars
            if r > 125 and g > 95 and b < 110 and (r - b) > 42:
                # Replace with refined brushed dark anodized steel-slate trim with micro-grain
                lum = (0.30 * r + 0.59 * g + 0.11 * b) / 255.0
                grain = (((x * 23 + y * 59) & 15) - 7.5) * 0.9
                v = 56.0 + lum * 42.0 + grain
                px[x, y] = (clamp(v * 0.94), clamp(v * 1.00), clamp(v * 1.08))
                changed += 1
    img.save(path, "PNG")
    print(f"Refined {path.name}: {changed} yellow pillar/trim pixels -> brushed dark slate steel")


def refine_atlas_loud_blocks(path: Path):
    if not path.exists():
        return
    img = Image.open(path).convert("RGB")
    w, h = img.size
    px = img.load()
    changed = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r < 8 and g < 8 and b < 8:
                continue
            mx, mn = max(r, g, b), min(r, g, b)
            sat = (mx - mn) / float(mx + 1)
            # Tone down bright saturated yellow/orange/red blocks on structural doors/pillars
            if r > 128 and (r - b) > 48 and sat > 0.42:
                lum = 0.30 * r + 0.59 * g + 0.11 * b
                grain = (((x * 31 + y * 73) & 15) - 7.5) * 1.1
                # Pull 45% toward weathered charcoal steel
                nr = (r * 0.55 + lum * 0.45) * 0.78 + grain
                ng = (g * 0.55 + lum * 0.45) * 0.78 + grain
                nb = (b * 0.55 + lum * 0.45) * 0.82 + grain
                px[x, y] = (clamp(nr), clamp(ng), clamp(nb))
                changed += 1
    img.save(path, "PNG")
    print(f"Refined {path.name}: {changed} loud architectural trim pixels")


def main():
    refine_lab_arch_yellow_trim(
        ROOT / "Game/Assets/_Project/Art/Environment/Lab/Textures/T_LabArch_BaseColor.png"
    )
    refine_atlas_loud_blocks(
        ROOT / "Game/Assets/_Project/Art/Environment/Subway/Textures/T_SubwayArchitecture_BaseColor.png"
    )
    refine_atlas_loud_blocks(
        ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_ViaductPropsHero_BaseColor.png"
    )
    refine_atlas_loud_blocks(
        ROOT / "Game/Assets/_Project/Art/Environment/Viaduct/Textures/T_LabExterior_BaseColor.png"
    )


if __name__ == "__main__":
    main()
