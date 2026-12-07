"""Fix misaligned/buried windows on City_CarSedan, City_CargoVan & City_TransitBus in CityStreets_Kit.blend
while preserving 100% of existing baked 2048px M_CityVehiclesProps_Atlas UVs on the vehicle bodies,
and assign all automotive glazing to dedicated slot 1 (M_CityVehicleGlass) for glossy dark reflective glass.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_PATH = ROOT / "ArtSource/Environment/CityStreets_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/City"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/COOP-QA-07"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))


def ensure_glass_mat():
    mat = bpy.data.materials.get("M_CityVehicleGlass")
    if mat is None:
        mat = bpy.data.materials.new("M_CityVehicleGlass")
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (0.035, 0.055, 0.075, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.25
        bsdf.inputs["Roughness"].default_value = 0.08
    return mat


def get_face_islands(bm):
    visited = set()
    islands = []
    for f in bm.faces:
        if f in visited:
            continue
        stack = [f]
        comp = []
        visited.add(f)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf not in visited:
                        visited.add(nf)
                        stack.append(nf)
        islands.append(comp)
    return islands


def island_bounds(faces):
    verts = {v for f in faces for v in f.verts}
    xs = [v.co.x for v in verts]
    ys = [v.co.y for v in verts]
    zs = [v.co.z for v in verts]
    mn = Vector((min(xs), min(ys), min(zs)))
    mx = Vector((max(xs), max(ys), max(zs)))
    return mn, mx, (mn + mx) * 0.5, mx - mn


def add_beveled_box(bm, center, size, rot_euler=(0.0, 0.0, 0.0), mat_idx=1, bevel=0.008, uv_tile=0.5):
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    mat_scale = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    mat_rot = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    mat_trans = Matrix.Translation(Vector(center))
    xform = mat_trans @ mat_rot @ mat_scale
    bmesh.ops.transform(bm, matrix=xform, verts=verts)
    faces = list({f for v in verts for f in v.link_faces})
    edges = list({e for f in faces for e in f.edges})
    if bevel > 0.0:
        res = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        bevel_verts = set(res.get("verts", [])) | {v for v in verts if v.is_valid}
        faces = [f for f in {f for v in bevel_verts for f in v.link_faces} if f.is_valid]
    bm.normal_update()
    uv_layers = list(bm.loops.layers.uv.values())
    if not uv_layers:
        uv_layers = [bm.loops.layers.uv.verify()]
    for f in faces:
        if not f.is_valid:
            continue
        f.material_index = mat_idx
        f.smooth = False
        n = f.normal
        ref = Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        t = n.cross(ref).normalized()
        b = n.cross(t).normalized()
        for loop in f.loops:
            co = loop.vert.co
            uv = (co.dot(t) * uv_tile, co.dot(b) * uv_tile)
            for uvl in uv_layers:
                loop[uvl].uv = uv
    return faces


def ensure_slot1(ob, glass_mat):
    if len(ob.data.materials) < 2:
        ob.data.materials.append(glass_mat)
    else:
        ob.data.materials[1] = glass_mat


def upgrade_sedan(ob, glass_mat):
    ensure_slot1(ob, glass_mat)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()

    # Identify and delete ONLY the old buggy windshield, rear glass, outward-tilted side windows & B-pillars
    # (cabin loft itself spans Y=-1.02..1.22, X=-0.78..0.78, Z=0.86..1.42 and has size.x > 1.4 & size.y > 2.0)
    removed = 0
    for isl in get_face_islands(bm):
        mn, mx, ctr, sz = island_bounds(isl)
        is_old_windshield = (abs(ctr.x) < 0.15 and -0.95 < ctr.y < -0.60 and 0.95 < ctr.z < 1.35 and sz.x > 1.0 and sz.y < 0.70)
        is_old_rear_glass = (abs(ctr.x) < 0.15 and 0.70 < ctr.y < 1.15 and 0.95 < ctr.z < 1.35 and sz.x > 1.0 and sz.y < 0.70)
        is_old_side_win = (abs(ctr.x) > 0.55 and abs(ctr.x) < 0.85 and abs(ctr.y) < 0.25 and 0.95 < ctr.z < 1.35 and sz.y > 1.0 and sz.x < 0.35)
        is_old_bpillar = (abs(ctr.x) > 0.55 and abs(ctr.x) < 0.86 and abs(ctr.y) < 0.20 and 0.95 < ctr.z < 1.35 and sz.y < 0.25 and sz.z > 0.30)
        if is_old_windshield or is_old_rear_glass or is_old_side_win or is_old_bpillar:
            bmesh.ops.delete(bm, geom=isl, context="FACES")
            removed += 1

    # Add razor-flush properly angled glazing (slot 1 = M_CityVehicleGlass) & flush dark window trim
    # Cabin front slope: (-1.02, z=0.96) -> (-0.58, z=1.41): midpoint (-0.80, z=1.185), thickness 0.09 embeds into cabin while outer face sits flush!
    add_beveled_box(bm, (0.0, -0.805, 1.192), (1.20, 0.090, 0.50), rot_euler=(math.radians(-44.3), 0.0, 0.0), mat_idx=1, bevel=0.0)
    # Cabin rear slope: (0.62, z=1.42) -> (1.22, z=0.95): dy=0.60, dz=-0.47 -> atan2(0.60, 0.47)=+51.9 deg around X
    add_beveled_box(bm, (0.0, 0.915, 1.170), (1.18, 0.085, 0.52), rot_euler=(math.radians(51.9), 0.0, 0.0), mat_idx=1, bevel=0.0)
    # Cabin side walls: inward slope = -sx * 13.15 deg around Y, centered on cabin surface sx*0.650 with 0.075 thickness -> 0 floating, 0 coplanar!
    for sx in (-1, 1):
        inward_tilt = math.radians(-sx * 13.15)
        add_beveled_box(bm, (sx * 0.652, -0.24, 1.158), (0.075, 0.58, 0.33), rot_euler=(0.0, inward_tilt, 0.0), mat_idx=1, bevel=0.0)
        add_beveled_box(bm, (sx * 0.652, 0.38, 1.158), (0.075, 0.54, 0.33), rot_euler=(0.0, inward_tilt, 0.0), mat_idx=1, bevel=0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    print(f"City_CarSedan: replaced {removed} misaligned window/pillar islands with flush inward-tilted M_CityVehicleGlass")


def upgrade_van(ob, glass_mat):
    ensure_slot1(ob, glass_mat)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()

    # Reassign windshield, cab side windows, and rear double-door windows to slot 1 (M_CityVehicleGlass)
    # and pull the sloped windshield 3.5cm forward/up so it sits razor-flush outside the sloped cab front!
    reassigned = 0
    for isl in get_face_islands(bm):
        mn, mx, ctr, sz = island_bounds(isl)
        is_windshield = (abs(ctr.x) < 0.15 and -2.00 < ctr.y < -1.55 and 1.30 < ctr.z < 2.05 and sz.x > 1.50 and sz.y < 0.70)
        is_side_cab = (abs(ctr.x) > 0.92 and abs(ctr.x) < 1.12 and -1.60 < ctr.y < -0.90 and 1.35 < ctr.z < 2.00 and sz.x < 0.15 and sz.y > 0.65)
        is_rear_win = (abs(ctr.x) > 0.15 and abs(ctr.x) < 0.75 and ctr.y > 2.50 and 1.40 < ctr.z < 2.05 and sz.y < 0.15 and sz.x > 0.45)
        if is_windshield:
            verts = list({v for f in isl for v in f.verts})
            bmesh.ops.translate(bm, vec=Vector((0.0, -0.045, 0.035)), verts=verts)
            for f in isl:
                f.material_index = 1
            reassigned += 1
        elif is_side_cab or is_rear_win:
            for f in isl:
                f.material_index = 1
            reassigned += 1

    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    print(f"City_CargoVan: upgraded {reassigned} glazing islands to glossy M_CityVehicleGlass")


def upgrade_bus(ob, glass_mat):
    ensure_slot1(ob, glass_mat)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()

    # Reassign front windshield, rear window, 12 side passenger bays, and 2 boarding door panes to slot 1 (M_CityVehicleGlass)
    reassigned = 0
    for isl in get_face_islands(bm):
        mn, mx, ctr, sz = island_bounds(isl)
        is_front_win = (abs(ctr.x) < 0.2 and ctr.y < -4.95 and 1.35 < ctr.z < 2.55 and sz.x > 1.9 and sz.y < 0.25 and sz.z > 0.9)
        is_rear_win = (abs(ctr.x) < 0.2 and ctr.y > 4.95 and 1.75 < ctr.z < 2.55 and sz.x > 1.7 and sz.y < 0.25 and sz.z > 0.55)
        is_side_bay = (abs(ctr.x) > 1.18 and abs(ctr.y) < 4.5 and 1.50 < ctr.z < 2.55 and sz.x < 0.16 and sz.y > 0.95 and sz.z > 0.75)
        is_door_pane = (ctr.x > 1.20 and abs(ctr.y) < 3.6 and 1.10 < ctr.z < 2.35 and sz.x < 0.14 and 0.65 < sz.y < 1.10 and sz.z > 1.25)
        if is_front_win or is_rear_win or is_side_bay or is_door_pane:
            for f in isl:
                f.material_index = 1
            reassigned += 1

    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    print(f"City_TransitBus: upgraded {reassigned} glazing islands to glossy M_CityVehicleGlass")


def main():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    glass_mat = ensure_glass_mat()

    sedan = bpy.data.objects["City_CarSedan"]
    van = bpy.data.objects["City_CargoVan"]
    bus = bpy.data.objects["City_TransitBus"]

    upgrade_sedan(sedan, glass_mat)
    upgrade_van(van, glass_mat)
    upgrade_bus(bus, glass_mat)

    import qa_check
    import export_asset
    import review_shots

    for ob in (sedan, van, bus):
        rep = qa_check.run(objects=[ob.name], profile="game")
        print(f"QA_{ob.name}: pass={rep.get('pass')} errors={rep.get('errors')}")
        if rep.get("errors"):
            raise RuntimeError(f"QA failed on {ob.name}: {rep['errors']}")

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))

    for ob in (sedan, van, bus):
        exp = export_asset.run(
            preset="unity",
            objects=[ob.name],
            out=str(EXPORT_DIR / f"{ob.name}.fbx"),
            no_anim=True,
        )
        print(f"EXPORT_{ob.name}: ok={exp.get('ok')} bytes={exp.get('bytes')}")

    review_shots.run(objects=["City_CarSedan"], out=str(EVIDENCE_DIR / "QA_Sedan_Review.png"), mode="solid")
    print("VEHICLES_UPGRADE_COMPLETE")


if __name__ == "__main__":
    main()
