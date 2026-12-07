"""Remove the 0.90m top-landing horizontal handrail overhang from Viaduct_CatwalkStair_Hero
in ViaductLab_Kit.blend so stair top landings connect flush to catwalk railings in Mission04 & Mission05
without crossing into the walkway. Preserves 100% of baked M_ViaductPropsHero_Atlas UVs.
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[2]
BLEND_PATH = ROOT / "ArtSource/Environment/ViaductLab_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Viaduct"

for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))


def get_face_islands(bm):
    vis = set()
    islands = []
    for f in bm.faces:
        if f in vis:
            continue
        stack = [f]
        comp = []
        vis.add(f)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf not in vis:
                        vis.add(nf)
                        stack.append(nf)
        islands.append(comp)
    return islands


def main():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    ob = bpy.data.objects["Viaduct_CatwalkStair_Hero"]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()

    # In Blender local space, top step is at Y = -5.40, Z = 3.60.
    # The protruding horizontal top-landing rails & end posts live strictly at Y < -5.42 and Z > 3.55.
    removed = 0
    for isl in get_face_islands(bm):
        verts = {v for f in isl for v in f.verts}
        min_y = min(v.co.y for v in verts)
        max_y = max(v.co.y for v in verts)
        min_z = min(v.co.z for v in verts)
        max_z = max(v.co.z for v in verts)
        # Only delete the top horizontal rail pipes (Y: -6.30..-5.42, Z > 4.0) and the 2 end posts (Y: -6.30..-6.20, Z: 3.50..4.80)
        if min_y < -5.50 and max_y < -5.30 and min_z > 3.45 and max_z > 4.05:
            bmesh.ops.delete(bm, geom=isl, context="FACES")
            removed += 1

    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    print(f"Viaduct_CatwalkStair_Hero: removed {removed} top-landing handrail overhang islands")

    import qa_check
    import export_asset

    rep = qa_check.run(objects=[ob.name], profile="game")
    print(f"QA_STAIR: pass={rep.get('pass')} errors={rep.get('errors')}")
    if rep.get("errors"):
        raise RuntimeError(f"QA failed: {rep['errors']}")

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    exp = export_asset.run(
        preset="unity",
        objects=[ob.name],
        out=str(EXPORT_DIR / "Viaduct_CatwalkStair_Hero.fbx"),
        no_anim=True,
    )
    print(f"EXPORT_STAIR: {json.dumps(exp)}")


if __name__ == "__main__":
    main()
