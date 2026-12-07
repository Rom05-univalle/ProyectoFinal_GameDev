"""Upgrade Env_PineTree_Cluster and Env_RockyCliff_Hero in ViaductLab_Kit.blend with Blender 5.2.3 LTS.

- Env_PineTree_Cluster: removes the floating saucer mound and Lego cones; builds 3 organic
  Pacific Northwest spruce pines with flared deep trunks (-3.2m below origin so zero gaps on slopes)
  and multi-tiered asymmetric drooping sculpted bough whorls (smooth-shaded, 2 dedicated materials:
  M_ViaductPineBark and M_ViaductPineFoliage).
- Env_RockyCliff_Hero: upgrades to high-detail smooth-shaded stratified basalt mountain cliff
  (eliminating harsh flat low-poly triangles) with metric-friendly UVs for M_ViaductCliffBasalt.
- Runs blender-asset-qa (qa_check.py --profile game) and exports Unity FBX via blender-export-pipelines.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_PATH = ROOT / "ArtSource/Environment/ViaductLab_Kit.blend"
EXPORT_DIR = ROOT / "Game/Assets/_Project/Art/Environment/Viaduct"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/COOP-QA-06"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

for skill in ("blender-asset-qa", "blender-export-pipelines"):
    sys.path.insert(0, str(ROOT / ".agents/skills" / skill / "scripts"))


def ensure_material(name: str, base_color: tuple, roughness: float) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_curved_trunk(bm, base_xy: tuple, lean_xy: tuple, z_bottom: float, z_top: float,
                     r_bottom: float, r_mid: float, r_top: float, segs: int, rings: int, mat_idx: int):
    bx, by = base_xy
    lx, ly = lean_xy
    ring_verts = []
    for r in range(rings + 1):
        t = r / rings
        z = z_bottom + (z_top - z_bottom) * t
        # Flared roots below Z=0.5, smooth taper toward apex
        if t < 0.25:
            rt = t / 0.25
            rad = r_bottom * (1.0 - rt) + r_mid * rt
        else:
            rt = (t - 0.25) / 0.75
            rad = r_mid * (1.0 - rt * 0.92) + r_top * (rt * 0.92)
        cx = bx + lx * (t ** 1.4)
        cy = by + ly * (t ** 1.4)
        row = []
        for s in range(segs):
            a = 2.0 * math.pi * (s / segs)
            # Fluted root buttresses near base
            flute = 1.0 + (0.22 * (1.0 - min(1.0, t / 0.30)) * math.sin(a * 4.0 + bx))
            vx = cx + math.cos(a) * rad * flute
            vy = cy + math.sin(a) * rad * flute
            row.append(bm.verts.new(Vector((vx, vy, z))))
        ring_verts.append(row)

    for r in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((ring_verts[r][s], ring_verts[r][sn], ring_verts[r + 1][sn], ring_verts[r + 1][s]))
            f.material_index = mat_idx
            f.smooth = True

    # Cap bottom and apex cleanly (strictly manifold closed trunk)
    bot_c = bm.verts.new(Vector((bx, by, z_bottom)))
    top_c = bm.verts.new(Vector((bx + lx, by + ly, z_top + 0.08)))
    for s in range(segs):
        sn = (s + 1) % segs
        fb = bm.faces.new((ring_verts[0][sn], ring_verts[0][s], bot_c))
        fb.material_index = mat_idx
        fb.smooth = True
        ft = bm.faces.new((ring_verts[rings][s], ring_verts[rings][sn], top_c))
        ft.material_index = mat_idx
        ft.smooth = True


def add_pine_bough_frond(bm, root: Vector, azim: float, length: float, width: float,
                         thickness: float, droop: float, mat_idx: int):
    """Build one organic drooping diamond-section spruce bough frond extending cleanly from inside the trunk."""
    fwd = Vector((math.cos(azim), math.sin(azim), 0.0))
    side = Vector((-math.sin(azim), math.cos(azim), 0.0))
    up = Vector((0.0, 0.0, 1.0))

    # 4 cross-section stations from embedded inside trunk (-0.08) out to tapered bough tip (1.0)
    stations = [
        (-0.08, 0.38, 0.45, 0.05),
        (0.32, 0.92, 0.90, -0.18),
        (0.68, 1.00, 0.72, -0.62),
        (0.92, 0.44, 0.32, -0.92),
    ]
    rings = []
    for dist_f, w_f, h_f, drop_f in stations:
        c = root + fwd * (length * dist_f) + up * (droop * drop_f)
        hw = width * 0.5 * w_f
        ht = thickness * 0.5 * h_f
        # Organic 6-vert bough cross-section (arched needle crown on top, slightly recessed underside)
        ring = [
            bm.verts.new(c + up * ht * 1.15),
            bm.verts.new(c + side * hw * 0.65 + up * ht * 0.45),
            bm.verts.new(c + side * hw - up * ht * 0.25),
            bm.verts.new(c - up * ht * 0.55),
            bm.verts.new(c - side * hw - up * ht * 0.25),
            bm.verts.new(c - side * hw * 0.65 + up * ht * 0.45),
        ]
        rings.append(ring)

    n = 6
    for i in range(len(rings) - 1):
        for s in range(n):
            sn = (s + 1) % n
            f = bm.faces.new((rings[i][s], rings[i + 1][s], rings[i + 1][sn], rings[i][sn]))
            f.material_index = mat_idx
            f.smooth = True

    # Closed root cap & pointed drooping needle tip
    root_cap = bm.verts.new(root - fwd * (length * 0.14))
    tip_pt = bm.verts.new(root + fwd * (length * 1.06) + up * (droop * -1.02))
    for s in range(n):
        sn = (s + 1) % n
        f0 = bm.faces.new((rings[0][sn], rings[0][s], root_cap))
        f0.material_index = mat_idx
        f0.smooth = True
        f1 = bm.faces.new((rings[-1][s], rings[-1][sn], tip_pt))
        f1.material_index = mat_idx
        f1.smooth = True


def build_new_pine_cluster(mat_bark, mat_foliage) -> bpy.types.Object:
    """Organic 3-tree Pacific Northwest spruce cluster with deep roots (-3.2m) and ZERO floating mound disc."""
    bm = bmesh.new()

    # 3 natural conifers of varying heights, lean, and whorl density
    trees = [
        # (bx, by, lx, ly, height, base_r, whorls, seed_ang)
        (0.0, 0.0, 0.22, -0.15, 13.0, 2.85, 9, 0.2),
        (-2.35, 1.45, -0.35, 0.20, 10.2, 2.25, 8, 1.4),
        (2.20, -1.25, 0.28, -0.25, 8.2, 1.90, 7, 2.7),
    ]

    for ti, (bx, by, lx, ly, height, base_r, whorls, seed_ang) in enumerate(trees):
        # Deep flared trunk descending -3.2 m below origin so sloped mountain ridges NEVER show gaps
        add_curved_trunk(
            bm, (bx, by), (lx, ly),
            z_bottom=-3.2, z_top=height * 0.94,
            r_bottom=0.44 * (height / 12.0),
            r_mid=0.28 * (height / 12.0),
            r_top=0.05,
            segs=10, rings=7, mat_idx=0
        )

        # Multi-tier irregular drooping spruce bough whorls (each frond embeds into trunk -> 0 detached islands!)
        for w in range(whorls):
            frac = w / max(1, whorls - 1)
            z = height * (0.20 + frac * 0.72)
            t_trunk = (z - (-3.2)) / (height * 0.94 - (-3.2))
            cx = bx + lx * (t_trunk ** 1.4)
            cy = by + ly * (t_trunk ** 1.4)

            # Lower boughs are wide & heavy drooping; upper boughs tighten into rugged evergreen crown
            tier_len = base_r * ((1.0 - frac * 0.76) ** 0.85)
            fronds = 7 if frac < 0.65 else 5
            base_ang = seed_ang + w * 0.67 + ti * 1.1
            for fi in range(fronds):
                a = base_ang + (2.0 * math.pi * fi / fronds) + 0.16 * math.sin(w * 2.3 + fi * 1.9 + ti)
                jitter = 0.82 + 0.34 * (0.5 + 0.5 * math.sin(fi * 3.7 + w * 5.1 + ti * 2.9))
                f_len = tier_len * jitter
                f_wid = f_len * (0.62 if frac < 0.7 else 0.70)
                f_thick = max(0.32, f_len * 0.34)
                # Lower boughs droop noticeably under rain weight; top crown lifts slightly
                f_droop = (0.78 - frac * 0.52) * (0.65 + 0.35 * (f_len / max(0.5, base_r)))
                z_jit = 0.18 * math.sin(fi * 4.1 + w * 2.7) + fi * 0.045
                add_pine_bough_frond(
                    bm, Vector((cx, cy, z + z_jit)), a,
                    f_len, f_wid, f_thick, f_droop, mat_idx=1
                )

        # Irregular jagged spruce leader crown spire at top
        crown_root = Vector((bx + lx, by + ly, height * 0.90))
        for fi in range(4):
            a = seed_ang + fi * (math.pi * 0.5) + 0.3
            add_pine_bough_frond(bm, crown_root + Vector((0.0, 0.0, fi * 0.06)), a, base_r * 0.24, base_r * 0.18, 0.42, -0.35, mat_idx=1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Clean box/cylindrical UV projection for tiling PBR foliage and bark textures
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        scale = 0.42 if f.material_index == 1 else 0.55
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * scale, co.y * scale)
            elif ax >= ay:
                loop[uv_layer].uv = (co.y * scale, co.z * scale)
            else:
                loop[uv_layer].uv = (co.x * scale, co.z * scale)

    mesh = bpy.data.meshes.new("Env_PineTree_Cluster_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_bark)
    mesh.materials.append(mat_foliage)

    # Remove old object if present
    old = bpy.data.objects.get("Env_PineTree_Cluster")
    loc = Vector((-14.0, 52.0, 0.0))
    if old is not None:
        loc = old.location.copy()
        bpy.data.objects.remove(old, do_unlink=True)

    ob = bpy.data.objects.new("Env_PineTree_Cluster", mesh)
    ob.location = loc
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build_new_rocky_cliff(mat_cliff) -> bpy.types.Object:
    """High-detail smooth-shaded stratified basalt mountain cliff (0 flat low-poly origami triangles)."""
    bm = bmesh.new()
    segs = 44
    rings = 22
    ring_verts = []
    for r in range(rings + 1):
        t = r / rings  # 0=base (Z=-2.5 sunk deeply), 1=crest (Z=24.8)
        # Broad grounded mountain base tapering to rugged asymmetric mountain ridge
        rx = (18.0 * (1.0 - 0.62 * (t ** 1.28))) + 1.45 * math.sin(t * 13.0) * (1.0 - 0.4 * t)
        ry = (11.5 * (1.0 - 0.66 * (t ** 1.22))) + 1.05 * math.cos(t * 10.5) * (1.0 - 0.4 * t)
        z = -2.0 + t * 26.8
        row = []
        for s in range(segs):
            a = 2.0 * math.pi * (s / segs)
            # Multi-octave organic ridge/gully rock erosion profile
            crag = (
                1.0
                + 0.17 * math.sin(a * 3.0 + t * 4.0)
                + 0.10 * math.cos(a * 5.0 - t * 6.5)
                + 0.06 * math.sin(a * 8.0 + t * 10.5)
                + 0.035 * math.cos(a * 13.0 - t * 15.0)
            )
            # Slight ridge crest asymmetry so silhouette reads like real Pacific Northwest basalt
            ridge_shift_x = 2.2 * (t ** 1.5)
            vx = math.cos(a) * rx * crag + ridge_shift_x
            vy = math.sin(a) * ry * crag
            vz = z if r == 0 else z + (0.95 * math.sin(a * 3.0 + t * 4.5) * (1.0 - 0.45 * t))
            row.append(bm.verts.new(Vector((vx, vy, vz))))
        ring_verts.append(row)

    for r in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((ring_verts[r][s], ring_verts[r][sn], ring_verts[r + 1][sn], ring_verts[r + 1][s]))
            f.material_index = 0
            f.smooth = True

    top_center = bm.verts.new(Vector((2.2, 0.0, 25.4)))
    bot_center = bm.verts.new(Vector((0.0, 0.0, -2.0)))
    for s in range(segs):
        sn = (s + 1) % segs
        ft = bm.faces.new((ring_verts[rings][s], ring_verts[rings][sn], top_center))
        ft.material_index = 0
        ft.smooth = True
        fb = bm.faces.new((ring_verts[0][sn], ring_verts[0][s], bot_center))
        fb.material_index = 0
        fb.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Metric-scale triplanar-friendly UV projection so 2048px stratified rock texture never stretches
    uv_layer = bm.loops.layers.uv.verify()
    uv_scale = 0.085
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * uv_scale, co.y * uv_scale)
            elif ax >= ay:
                loop[uv_layer].uv = (co.y * uv_scale, co.z * uv_scale)
            else:
                loop[uv_layer].uv = (co.x * uv_scale, co.z * uv_scale)

    mesh = bpy.data.meshes.new("Env_RockyCliff_Hero_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_cliff)

    old = bpy.data.objects.get("Env_RockyCliff_Hero")
    loc = Vector((-48.0, 52.0, 0.0))
    if old is not None:
        loc = old.location.copy()
        bpy.data.objects.remove(old, do_unlink=True)

    ob = bpy.data.objects.new("Env_RockyCliff_Hero", mesh)
    ob.location = loc
    bpy.context.scene.collection.objects.link(ob)
    return ob


def main():
    if BLEND_PATH.exists():
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    mat_bark = ensure_material("M_ViaductPineBark", (0.14, 0.10, 0.07), 0.88)
    mat_foliage = ensure_material("M_ViaductPineFoliage", (0.09, 0.16, 0.09), 0.68)
    mat_cliff = ensure_material("M_ViaductCliffBasalt", (0.22, 0.23, 0.24), 0.86)

    pine = build_new_pine_cluster(mat_bark, mat_foliage)
    cliff = build_new_rocky_cliff(mat_cliff)

    # Save updated editable .blend source
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))

    # Mandatory QA gate (blender-asset-qa)
    import qa_check
    import export_asset

    for ob in (pine, cliff):
        rep = qa_check.run(objects=[ob.name], profile="game")
        print(f"QA_{ob.name}: pass={rep.get('pass')} errors={rep.get('errors')} warnings={rep.get('warnings')}")
        if rep.get("errors"):
            raise RuntimeError(f"QA failed on {ob.name}: {rep['errors']}")

    # Export both upgraded assets via blender-export-pipelines (Unity preset, batch per object at origin)
    for ob in (pine, cliff):
        out_fbx = EXPORT_DIR / f"{ob.name}.fbx"
        exp = export_asset.run(
            preset="unity",
            objects=[ob.name],
            out=str(out_fbx),
            no_anim=True,
        )
        print(f"EXPORT_{ob.name}: {json.dumps(exp)}")

    # Render quick workbench/eevee visual review shots of both upgraded meshes
    import review_shots
    review_shots.run(objects=[pine.name], out=str(EVIDENCE_DIR / "QA_PineCluster_Review.png"), mode="solid")
    review_shots.run(objects=[cliff.name], out=str(EVIDENCE_DIR / "QA_RockyCliff_Review.png"), mode="solid")
    print("UPGRADE_COMPLETE")


if __name__ == "__main__":
    main()
