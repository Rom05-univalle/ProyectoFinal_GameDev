"""
Build 5 distinct, terrifying, emaciated Cordyceps-style fungal infected variants
by extracting the clean 3,978-vertex continuous anatomical body island from
`ArtSource/Characters/Infected_Common.blend`, subdividing + sculpting gaunt
naked horror anatomy (exposed ribs, sunken skull/eyes/jaw, sinewy limbs,
claws), attaching watertight multi-layered Cordyceps fungal shelf crowns,
spore clusters & mycelium tendrils per variant, baking Cycles PBR textures
(BaseColor + OpenGL Normal + Roughness), running blender-asset-qa, rendering
a studio review sheet, and exporting `Infected_Common.fbx` for Unity.

Preserves exact 23-bone `Infected_Common_Rig` skeleton, proven base skin
weights (<= 4 influences, normalized), ~1.82 m height, and all 5 actions
(`Down`, `Idle`, `Impact`, `Melee`, `Walk`) so `Infected_CommonAvatar`,
ragdoll colliders, and `Head hitbox` stay 100% compatible.
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, noise


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
SKILLS_DIR = os.path.join(REPO_ROOT, ".agents", "skills")
QA_SCRIPTS = os.path.join(SKILLS_DIR, "blender-asset-qa", "scripts")
TEX_OUT_DIR = os.path.join(REPO_ROOT, "Game", "Assets", "_Project", "Art", "Characters", "Textures")
FBX_OUT_UNITY = os.path.join(REPO_ROOT, "Game", "Assets", "_Project", "Art", "Characters", "Infected_Common.fbx")
FBX_OUT_SOURCE = os.path.join(REPO_ROOT, "ArtSource", "Exports", "Infected_Common.fbx")
REVIEW_OUT = os.path.join(REPO_ROOT, "Docs", "Tests", "Evidence", "M05_POLISH_AFTER", "Infected_5Variants_BlenderReview.png")

os.makedirs(TEX_OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(REVIEW_OUT), exist_ok=True)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def smoothstep(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0) if abs(e1 - e0) > 1e-6 else 0.0, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def fbm(p, octaves=3, lacunarity=2.1, gain=0.5):
    val = 0.0
    amp = 0.5
    freq = 1.0
    for _ in range(octaves):
        val += amp * noise.noise(p * freq)
        freq *= lacunarity
        amp *= gain
    return val


def extract_clean_body_template(source_obj, arm):
    """
    Duplicate source_obj, keep ONLY the largest continuous connected humanoid
    body island (~3,978 verts), then apply Voxel Remesh (0.013 m) + Smooth +
    Decimate to completely erase old folded shirt hems, collar ridges and trouser
    wrinkles into a 100% watertight, single-shell seamless naked body mesh, and
    transfer the proven Infected_Common_Rig skin weights cleanly via DataTransfer!
    """
    # Keep a clean weight-donor copy of the original body island
    donor = source_obj.copy()
    donor.data = source_obj.data.copy()
    donor.name = "__Infected_WeightDonor"
    bpy.context.scene.collection.objects.link(donor)
    donor.modifiers.clear()
    donor.parent = None
    donor.matrix_world = Matrix.Identity(4)

    valid_bones = {b.name for b in arm.data.bones if b.name != "root"}
    for vg in list(donor.vertex_groups):
        if vg.name not in valid_bones:
            donor.vertex_groups.remove(vg)

    bm = bmesh.new()
    bm.from_mesh(donor.data)
    bm.verts.ensure_lookup_table()
    seen = set()
    islands = []
    for v in bm.verts:
        if v in seen:
            continue
        stack = [v]
        seen.add(v)
        island = []
        while stack:
            cur = stack.pop()
            island.append(cur)
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        islands.append(island)
    islands.sort(key=len, reverse=True)
    to_delete = [v for isl in islands[1:] for v in isl]
    if to_delete:
        bmesh.ops.delete(bm, geom=to_delete, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(donor.data)
    bm.free()
    donor.data.update()

    # Build seamless single-shell naked template via Voxel Remesh -> Smooth -> Decimate
    tpl = donor.copy()
    tpl.data = donor.data.copy()
    tpl.name = "__Infected_BaseTemplate"
    bpy.context.scene.collection.objects.link(tpl)
    tpl.vertex_groups.clear()

    bpy.ops.object.select_all(action="DESELECT")
    tpl.select_set(True)
    bpy.context.view_layer.objects.active = tpl

    # Voxel remesh fuses away every folded clothing hem, collar seam, and trouser ring!
    rem = tpl.modifiers.new("VoxelRemesh", "REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = 0.0135
    rem.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=rem.name)

    sm = tpl.modifiers.new("Smooth", "SMOOTH")
    sm.factor = 0.60
    sm.iterations = 7
    bpy.ops.object.modifier_apply(modifier=sm.name)

    dec = tpl.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = 0.30
    bpy.ops.object.modifier_apply(modifier=dec.name)

    # Clean weld & outward normals
    bm = bmesh.new()
    bm.from_mesh(tpl.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0006)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(tpl.data)
    bm.free()
    tpl.data.polygons.foreach_set("use_smooth", [True] * len(tpl.data.polygons))
    tpl.data.update()

    # Transfer proven skeleton weights cleanly from donor -> seamless remeshed body!
    for vg in donor.vertex_groups:
        tpl.vertex_groups.new(name=vg.name)
    dt = tpl.modifiers.new("WeightTransfer", "DATA_TRANSFER")
    dt.object = donor
    dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "POLYINTERP_NEAREST"
    bpy.ops.object.modifier_apply(modifier=dt.name)

    bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.01)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)

    # Delete temporary donor
    donor_mesh = donor.data
    bpy.data.objects.remove(donor, do_unlink=True)
    if donor_mesh.users == 0:
        bpy.data.meshes.remove(donor_mesh)

    print(f"BASE_TEMPLATE: verts={len(tpl.data.vertices)} polys={len(tpl.data.polygons)} dims={tuple(round(v,3) for v in tpl.dimensions)}")
    return tpl


def build_fungal_attachment_mesh(name, seed, variant_cfg, arm):
    """
    Build all variant-specific Cordyceps fungal shelf plates (watertight ruffled conks),
    clustered spore bulbs, and fibrous mycelium tendrils as a separate clean mesh
    with verified outward normals and rigid host-bone vertex groups.
    """
    rng = random.Random(seed)
    bm = bmesh.new()
    vert_bone_map = {}  # track host bone per vertex via bmesh int layer
    bone_names = [b.name for b in arm.data.bones if b.name != "root"]
    bone_idx_map = {n: i for i, n in enumerate(bone_names)}
    bone_layer = bm.verts.layers.int.new("host_bone")
    zone_layer = bm.verts.layers.float.new("zone_id")

    def add_shelf(center, normal_dir, up_dir, radius_x, radius_y, thickness, ruffles, host_bone):
        """Watertight scalloped Cordyceps shelf conk with radial gill ridges and ruffled curled rim."""
        n = normal_dir.normalized()
        u = up_dir - n * up_dir.dot(n)
        if u.length < 1e-4:
            u = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            u = u - n * u.dot(n)
        u.normalize()
        t = n.cross(u).normalized()

        segs = 16
        rings_n = 3
        b_id = bone_idx_map[host_bone]

        # Build inside a temporary bmesh so recalc_face_normals guarantees 100% outward winding per shelf!
        sbm = bmesh.new()
        v_top_c = sbm.verts.new(center + u * (thickness * 0.65))
        v_bot_c = sbm.verts.new(center - u * (thickness * 0.55))
        top_rings = []
        bot_rings = []
        for r_i in range(1, rings_n + 1):
            frac = r_i / float(rings_n)
            tr = []
            br = []
            for s in range(segs):
                ang = (s / float(segs)) * math.pi * 2.0
                ruffle = 1.0 + 0.17 * math.sin(ang * ruffles + seed * 0.5) + 0.08 * math.cos(ang * (ruffles + 3))
                lx = math.cos(ang) * radius_y * frac * ruffle * (1.08 if math.cos(ang) >= 0 else 0.36)
                ly = math.sin(ang) * radius_x * frac * ruffle
                curl = (frac * frac) * thickness * (1.10 * math.sin(ang * ruffles + seed) + 0.35)
                gills = (frac * thickness * 0.18) * math.sin(ang * 14.0)
                base_p = center + n * lx + t * ly
                # Keep generous minimum separation (6 mm) between top & bottom shells so zero coplanar z-fighting ever occurs!
                half_h = max(0.0055, thickness * (1.0 - 0.52 * frac) * 0.5)
                tr.append(sbm.verts.new(base_p + u * (half_h + curl)))
                br.append(sbm.verts.new(base_p - u * (half_h - curl * 0.45 + gills)))
            top_rings.append(tr)
            bot_rings.append(br)

        for s in range(segs):
            sn = (s + 1) % segs
            sbm.faces.new((v_top_c, top_rings[0][s], top_rings[0][sn])).smooth = True
            sbm.faces.new((v_bot_c, bot_rings[0][sn], bot_rings[0][s])).smooth = True
        for r_i in range(rings_n - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                sbm.faces.new((top_rings[r_i][s], top_rings[r_i + 1][s], top_rings[r_i + 1][sn], top_rings[r_i][sn])).smooth = True
                sbm.faces.new((bot_rings[r_i][sn], bot_rings[r_i + 1][sn], bot_rings[r_i + 1][s], bot_rings[r_i][s])).smooth = True
        t_out, b_out = top_rings[-1], bot_rings[-1]
        for s in range(segs):
            sn = (s + 1) % segs
            sbm.faces.new((t_out[s], b_out[s], b_out[sn], t_out[sn])).smooth = True

        bmesh.ops.recalc_face_normals(sbm, faces=sbm.faces)
        # Copy verified shelf into main fungal bmesh
        vmap = {}
        for sv in sbm.verts:
            nv = bm.verts.new(sv.co)
            nv[bone_layer] = b_id
            nv[zone_layer] = 1.00
            vmap[sv.index] = nv
        sbm.verts.index_update()
        for sf in sbm.faces:
            try:
                f = bm.faces.new([vmap[v.index] for v in sf.verts])
                f.smooth = True
            except ValueError:
                pass
        sbm.free()

    def add_cluster(center, count, spread, r_min, r_max, host_bone):
        b_id = bone_idx_map[host_bone]
        # Keep spore bulbs clustered cleanly together (overlapping center slightly) so none ever float detached!
        for i in range(count):
            ang = (i / max(1.0, float(count))) * math.pi * 2.0 + rng.uniform(-0.3, 0.3)
            elev = rng.uniform(-0.6, 0.6)
            dist = rng.uniform(0.004, spread * 0.72)
            off = Vector((math.cos(ang) * dist, math.sin(ang) * dist * 0.65, elev * spread * 0.65))
            rad = rng.uniform(r_min, r_max)
            p0 = center + off
            sbm = bmesh.new()
            bmesh.ops.create_icosphere(sbm, subdivisions=2, radius=rad, matrix=Matrix.Translation(p0))
            for sv in sbm.verts:
                d = sv.co - p0
                if d.length > 1e-5:
                    nv = fbm(sv.co * 22.0 + Vector((seed, i, 0)), 2)
                    sv.co += d.normalized() * (rad * 0.28 * nv)
            bmesh.ops.recalc_face_normals(sbm, faces=sbm.faces)
            sbm.verts.index_update()
            vmap = {}
            for sv in sbm.verts:
                nv = bm.verts.new(sv.co)
                nv[bone_layer] = b_id
                nv[zone_layer] = 1.00
                vmap[sv.index] = nv
            for sf in sbm.faces:
                try:
                    f = bm.faces.new([vmap[v.index] for v in sf.verts])
                    f.smooth = True
                except ValueError:
                    pass
            sbm.free()

    def add_tendril(points, r_start, r_end, host_bone):
        b_id = bone_idx_map[host_bone]
        sbm = bmesh.new()
        segs = 7
        rings = []
        for i, p in enumerate(points):
            t = i / max(1, len(points) - 1)
            rad = r_start * (1.0 - t) + r_end * t
            tang = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            up = Vector((0, 0, 1)) if abs(tang.z) < 0.9 else Vector((1, 0, 0))
            b1 = tang.cross(up).normalized()
            b2 = tang.cross(b1).normalized()
            ring = [sbm.verts.new(p + (b1 * math.cos(s / segs * math.pi * 2.0) + b2 * math.sin(s / segs * math.pi * 2.0)) * rad) for s in range(segs)]
            rings.append(ring)
        for i in range(len(rings) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                sbm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s])).smooth = True
        c0 = sbm.verts.new(points[0])
        c1 = sbm.verts.new(points[-1])
        for s in range(segs):
            sn = (s + 1) % segs
            sbm.faces.new((rings[0][sn], rings[0][s], c0)).smooth = True
            sbm.faces.new((rings[-1][s], rings[-1][sn], c1)).smooth = True
        bmesh.ops.recalc_face_normals(sbm, faces=sbm.faces)
        sbm.verts.index_update()
        vmap = {}
        for sv in sbm.verts:
            nv = bm.verts.new(sv.co)
            nv[bone_layer] = b_id
            nv[zone_layer] = 1.00
            vmap[sv.index] = nv
        for sf in sbm.faces:
            try:
                f = bm.faces.new([vmap[v.index] for v in sf.verts])
                f.smooth = True
            except ValueError:
                pass
        sbm.free()

    for sh in variant_cfg["shelves"]:
        add_shelf(*sh)
    for cl in variant_cfg["clusters"]:
        add_cluster(*cl)
    for td in variant_cfg["tendrils"]:
        add_tendril(*td)

    mesh = bpy.data.meshes.new(name + "_Fungi")
    bm.to_mesh(mesh)
    bm.verts.index_update()

    # Store ZoneMask = (1.0, z_norm, 0.5, 1.0) on fungal object
    z_attr = mesh.color_attributes.new(name="ZoneMask", type="FLOAT_COLOR", domain="POINT")
    v_bones = []
    for idx, v in enumerate(bm.verts):
        z_attr.data[idx].color = (1.0, clamp(v.co.z / 1.85, 0.0, 1.0), 0.5, 1.0)
        v_bones.append(bone_names[v[bone_layer]])
    bm.free()

    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()
    fob = bpy.data.objects.new(name + "_Fungi", mesh)
    bpy.context.scene.collection.objects.link(fob)

    # Create matching vertex groups and assign 1.0 rigid weight to host bone
    vgs = {bn: fob.vertex_groups.new(name=bn) for bn in bone_names}
    for idx, bn in enumerate(v_bones):
        vgs[bn].add([idx], 1.0, "REPLACE")
    return fob


def sculpt_variant_from_template(tpl, arm, cfg):
    """
    Duplicate the clean anatomical base template, sculpt emaciated naked horror
    proportions & anatomical relief (ribs, sunken eye sockets/cheeks/jaw,
    clavicles, spine, slender sinewy limbs), join watertight fungal growths,
    clean & normalize weights (<= 4 influences), and unwrap crisp UVs.
    """
    ob = tpl.copy()
    ob.data = tpl.data.copy()
    ob.name = cfg["name"]
    bpy.context.scene.collection.objects.link(ob)

    seed = cfg["seed"]
    slim = cfg["slim"]          # 0.80..0.90 -> 10%..20% leaner naked silhouette!
    rib_depth = cfg["rib_depth"]
    asym = cfg["asym_x"]
    claw_scale = cfg["claw_len"]

    mesh = ob.data
    mesh.calc_normals_split() if hasattr(mesh, "calc_normals_split") else None
    z_attr = mesh.color_attributes.get("ZoneMask")
    if z_attr is None:
        z_attr = mesh.color_attributes.new(name="ZoneMask", type="FLOAT_COLOR", domain="POINT")

    # Sculpt every vertex smoothly along bone-radial / anatomical directions
    for v in mesh.vertices:
        p = v.co.copy()
        n = v.normal.copy()
        x, y, z = p.x, p.y, p.z
        zid = 0.0  # 0=skin, 0.25=wound/blood, 0.50=bone/teeth/eyes, 0.75=dark grime/claws, 1.0=fungus

        # 1. EMACIATION (smooth continuous gaunt proportions — zero hip notch, lean athletic-starved silhouette!)
        if 0.88 <= z <= 1.56 and abs(x) < 0.23:
            waist_band = math.exp(-((z - 1.07) / 0.14) ** 2)
            hip_taper = smoothstep(0.88, 0.98, z)
            shoulder_trim = smoothstep(1.36, 1.52, z)
            shrink_x = 1.0 - (1.0 - slim) * hip_taper * (0.68 + 0.65 * waist_band + 0.40 * shoulder_trim)
            shrink_y = 1.0 - (1.0 - slim) * hip_taper * (0.65 + 0.65 * waist_band + 0.45 * shoulder_trim)
            x *= shrink_x
            y = 0.022 + (y - 0.022) * shrink_y
        elif abs(x) >= 0.21 and z > 1.32:
            # Lean sinewy arms + gnarled fingers
            yc, zc = 0.032, 1.468
            arm_slim = slim * 0.90
            y = yc + (y - yc) * arm_slim
            z = zc + (z - zc) * arm_slim
            if abs(x) > 0.84:
                ext = abs(x) - 0.84
                x = math.copysign(0.84 + ext * claw_scale, x)
                z -= ext * 0.18
                zid = 0.75
            elif abs(x) > 0.73:
                zid = 0.75
        elif z < 0.88:
            # Smooth transition from hips into lean thighs, knees, shins & bare bony feet!
            leg_taper = smoothstep(0.88, 0.76, z)
            side_x = 0.136 if x >= 0 else -0.136
            yc = 0.004 if z > 0.12 else -0.055
            leg_slim = 1.0 - (1.0 - slim * 0.88) * leg_taper
            x = side_x + (x - side_x) * leg_slim
            y = yc + (y - yc) * leg_slim
            if z < 0.90:
                zid = 0.75 if z < 0.78 else (0.75 if fbm(p * 8.0 + Vector((seed, 0, 0)), 2) > -0.10 else 0.0)

        # 2. ANATOMICAL HORROR RELIEF (ribs, sternum, clavicles, spine, sunken skull/eyes/jaw)
        front_w = smoothstep(-0.02, -0.095, y)
        back_w = smoothstep(0.04, 0.115, y)
        n_org = fbm(Vector((x * 8.5 + seed * 1.7, y * 8.5, z * 8.5)), 3)
        n_streak = fbm(Vector((x * 16.0 + seed, y * 16.0, z * 3.5)), 3)

        # Exposed protruding ribcage + organic ragged bloody sternum (Z = 1.13..1.42)
        if 1.13 < z < 1.43 and abs(x) < 0.165 and front_w > 0.05:
            ribs = math.sin((z - 1.14) * 140.0)
            lat = smoothstep(0.025, 0.065, abs(x)) * smoothstep(0.160, 0.110, abs(x))
            y -= ribs * 0.0085 * rib_depth * lat * front_w
            sternum = math.exp(-(x / 0.034) ** 2) * smoothstep(1.40, 1.16, z) * front_w
            y += sternum * 0.016 * rib_depth
            if (sternum + n_streak * 0.35) > 0.42 or (lat > 0.35 and ribs < -0.30 and n_org > -0.15):
                zid = 0.25
            elif lat > 0.45 and ribs > 0.58 and rib_depth >= 1.25:
                zid = 0.50

        # Sunken starved belly with irregular jagged bloody streaks (no round red stamp!)
        if 0.94 < z < 1.16 and abs(x) < 0.12 and front_w > 0.1:
            gut = math.exp(-((z - 1.055) / 0.075) ** 2) * math.exp(-(x / 0.075) ** 2) * front_w
            y += gut * 0.016
            if (gut + n_streak * 0.55) > 0.56:
                zid = 0.25

        # Organic bloody/necrotic vertical streaks along shoulders/clavicles/neck (like TLOU reference!)
        if 1.26 < z < 1.62 and zid == 0.0 and n_streak > 0.26:
            zid = 0.25

        # Protruding clavicles (Z ~ 1.465)
        if 1.43 < z < 1.50 and abs(x) < 0.16 and front_w > 0.1:
            clav = math.exp(-((z - 1.468) / 0.016) ** 2) * smoothstep(0.015, 0.055, abs(x)) * front_w
            y -= clav * 0.012
            if clav > 0.55:
                zid = 0.50

        # Dorsal spinal vertebrae & protruding shoulder blades
        if 0.94 < z < 1.52 and abs(x) < 0.16 and back_w > 0.1:
            sp = math.exp(-(x / 0.024) ** 2) * back_w
            vert_b = math.sin(z * 115.0) * 0.5 + 0.5
            y += sp * (0.010 + 0.008 * vert_b)
            scap = math.exp(-((abs(x) - 0.072) / 0.034) ** 2) * math.exp(-((z - 1.40) / 0.065) ** 2) * back_w
            y += scap * 0.016

        # Sunken gaunt skull: hollow eye sockets, sharp cheekbones, hollowed cheeks, gaping dark jaw!
        if z >= 1.635 and abs(x) < 0.11:
            face_w = smoothstep(-0.08, -0.145, y)
            # Deep dark eye sockets (z ~ 1.735, |x| ~ 0.030)
            eye_s = math.exp(-((abs(x) - 0.030) / 0.016) ** 2) * math.exp(-((z - 1.735) / 0.015) ** 2) * face_w
            y += eye_s * 0.022
            if eye_s > 0.28:
                zid = 0.75
            # Sharp gaunt cheekbones
            cheek = math.exp(-((abs(x) - 0.048) / 0.018) ** 2) * math.exp(-((z - 1.708) / 0.015) ** 2) * face_w
            y -= cheek * 0.010
            # Hollowed corpse cheeks
            hollow = math.exp(-((abs(x) - 0.045) / 0.018) ** 2) * math.exp(-((z - 1.675) / 0.018) ** 2)
            x -= math.copysign(hollow * 0.010, x)
            # Dark gaping screaming mouth/jaw
            mouth = math.exp(-(x / 0.026) ** 2) * math.exp(-((z - 1.668) / 0.017) ** 2) * face_w
            y += mouth * 0.024
            if mouth > 0.25:
                zid = 0.25

        # Organic sinewy micro-undulation & slight unsettling asymmetry
        p_out = Vector((x, y, z)) + n * (n_org * 0.0032)
        p_out.x += asym * smoothstep(1.05, 1.55, z) * 0.008
        v.co = p_out
        z_attr.data[v.index].color = (zid, clamp(z / 1.85, 0.0, 1.0), clamp((-y + 0.14) / 0.28, 0.0, 1.0), 1.0)

    mesh.update()

    # Build watertight fungal attachment mesh & join cleanly onto this variant!
    fob = build_fungal_attachment_mesh(cfg["name"], seed, cfg, arm)

    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    fob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()

    # Weld any stray close verts & remove degenerates so qa_check reports 0 duplicate verts & 0 z-fighting!
    bm_clean = bmesh.new()
    bm_clean.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm_clean, verts=bm_clean.verts, dist=0.0006)
    bmesh.ops.dissolve_degenerate(bm_clean, dist=0.0005, edges=bm_clean.edges)
    bmesh.ops.recalc_face_normals(bm_clean, faces=bm_clean.faces)
    bm_clean.to_mesh(ob.data)
    bm_clean.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.update()

    # Cap weights <= 4 & normalize all vertices
    bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.01)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)

    # Smart UV Project cleanly for zero-overlap Cycles PBR baking
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(64.0), island_margin=0.010, area_weight=0.25)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Parent to armature cleanly
    ob.parent = arm
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    ob.select_set(False)
    return ob


def build_procedural_horror_material(mat_name, palette):
    """Rich Cycles procedural horror shader reading ZoneMask + 3D veins, AO cavities & fungal rings."""
    mat = bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.15

    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "ZoneMask"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(attr.outputs["Color"], sep.inputs["Color"])

    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 6.5
    n_macro.inputs["Detail"].default_value = 8.0
    n_macro.inputs["Roughness"].default_value = 0.65
    nt.links.new(tex_coord.outputs["Object"], n_macro.inputs["Vector"])

    n_micro = nt.nodes.new("ShaderNodeTexNoise")
    n_micro.inputs["Scale"].default_value = 32.0
    n_micro.inputs["Detail"].default_value = 10.0
    n_micro.inputs["Roughness"].default_value = 0.72
    nt.links.new(tex_coord.outputs["Object"], n_micro.inputs["Vector"])

    v_veins = nt.nodes.new("ShaderNodeTexVoronoi")
    v_veins.feature = "DISTANCE_TO_EDGE"
    v_veins.inputs["Scale"].default_value = 16.0
    nt.links.new(tex_coord.outputs["Object"], v_veins.inputs["Vector"])

    w_rings = nt.nodes.new("ShaderNodeTexWave")
    w_rings.wave_type = "RINGS"
    w_rings.rings_direction = "SPHERICAL"
    w_rings.inputs["Scale"].default_value = 15.0
    w_rings.inputs["Distortion"].default_value = 6.0
    w_rings.inputs["Detail"].default_value = 6.0
    nt.links.new(tex_coord.outputs["Object"], w_rings.inputs["Vector"])

    # Corpse mottled flesh
    skin_mix = nt.nodes.new("ShaderNodeMix"); skin_mix.data_type = "RGBA"
    skin_mix.inputs[6].default_value = (*palette["skin_pale"], 1.0)
    skin_mix.inputs[7].default_value = (*palette["skin_rot"], 1.0)
    nt.links.new(n_macro.outputs["Fac"], skin_mix.inputs[0])

    # Subtle dark necrotic sinew/blood veins (subtle, not checkerboard!)
    vein_ramp = nt.nodes.new("ShaderNodeValToRGB")
    vein_ramp.color_ramp.elements[0].position = 0.0
    vein_ramp.color_ramp.elements[0].color = (0.55, 0.55, 0.55, 1.0)
    vein_ramp.color_ramp.elements[1].position = 0.08
    vein_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(v_veins.outputs["Distance"], vein_ramp.inputs["Fac"])

    skin_veined = nt.nodes.new("ShaderNodeMix"); skin_veined.data_type = "RGBA"
    skin_veined.inputs[7].default_value = (*palette["vein_blood"], 1.0)
    nt.links.new(vein_ramp.outputs["Color"], skin_veined.inputs[0])
    nt.links.new(skin_mix.outputs[2], skin_veined.inputs[6])

    # Exposed bloody muscle & rib cavities
    wound_mix = nt.nodes.new("ShaderNodeMix"); wound_mix.data_type = "RGBA"
    wound_mix.inputs[6].default_value = (*palette["wound_dark"], 1.0)
    wound_mix.inputs[7].default_value = (*palette["wound_bright"], 1.0)
    nt.links.new(n_micro.outputs["Fac"], wound_mix.inputs[0])

    # Exposed pale rib/clavicle bone
    bone_mix = nt.nodes.new("ShaderNodeMix"); bone_mix.data_type = "RGBA"
    bone_mix.inputs[6].default_value = (*palette["bone"], 1.0)
    bone_mix.inputs[7].default_value = (*palette["skin_rot"], 1.0)
    nt.links.new(n_micro.outputs["Fac"], bone_mix.inputs[0])

    # Dark fibrous necrotic grime on lower legs, eye hollows & claws
    grime_mix = nt.nodes.new("ShaderNodeMix"); grime_mix.data_type = "RGBA"
    grime_mix.inputs[6].default_value = (*palette["grime_dark"], 1.0)
    grime_mix.inputs[7].default_value = (*palette["skin_rot"], 1.0)
    nt.links.new(n_macro.outputs["Fac"], grime_mix.inputs[0])

    # Concentric ochre/rust/bone fungal shelf caps
    fungus_mix = nt.nodes.new("ShaderNodeMix"); fungus_mix.data_type = "RGBA"
    fungus_mix.inputs[6].default_value = (*palette["fungus_base"], 1.0)
    fungus_mix.inputs[7].default_value = (*palette["fungus_rim"], 1.0)
    nt.links.new(w_rings.outputs["Fac"], fungus_mix.inputs[0])

    def zone_mask(center_val, width=0.12):
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = center_val
        nt.links.new(sep.outputs["Red"], sub.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        nt.links.new(sub.outputs["Value"], ab.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = width
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        nt.links.new(ab.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"]

    m_wound = zone_mask(0.25, 0.13)
    m_bone = zone_mask(0.50, 0.12)
    m_grime = zone_mask(0.75, 0.13)
    m_fungus = zone_mask(1.00, 0.13)

    c1 = nt.nodes.new("ShaderNodeMix"); c1.data_type = "RGBA"
    nt.links.new(m_wound, c1.inputs[0]); nt.links.new(skin_veined.outputs[2], c1.inputs[6]); nt.links.new(wound_mix.outputs[2], c1.inputs[7])
    c2 = nt.nodes.new("ShaderNodeMix"); c2.data_type = "RGBA"
    nt.links.new(m_bone, c2.inputs[0]); nt.links.new(c1.outputs[2], c2.inputs[6]); nt.links.new(bone_mix.outputs[2], c2.inputs[7])
    c3 = nt.nodes.new("ShaderNodeMix"); c3.data_type = "RGBA"
    nt.links.new(m_grime, c3.inputs[0]); nt.links.new(c2.outputs[2], c3.inputs[6]); nt.links.new(grime_mix.outputs[2], c3.inputs[7])
    c4 = nt.nodes.new("ShaderNodeMix"); c4.data_type = "RGBA"
    nt.links.new(m_fungus, c4.inputs[0]); nt.links.new(c3.outputs[2], c4.inputs[6]); nt.links.new(fungus_mix.outputs[2], c4.inputs[7])

    # Crisp cavity AO shading into crevices, rib gaps, eye sockets & fungal gills
    ao_pow = nt.nodes.new("ShaderNodeMath"); ao_pow.operation = "POWER"
    ao_pow.inputs[1].default_value = 1.65
    nt.links.new(ao.outputs["AO"], ao_pow.inputs[0])

    ao_mul = nt.nodes.new("ShaderNodeMix"); ao_mul.data_type = "RGBA"; ao_mul.blend_type = "MULTIPLY"
    ao_mul.inputs[0].default_value = 0.80
    nt.links.new(c4.outputs[2], ao_mul.inputs[6])
    nt.links.new(ao_pow.outputs["Value"], ao_mul.inputs[7])
    nt.links.new(ao_mul.outputs[2], bsdf.inputs["Base Color"])

    # Roughness contrast: glossy wet wounds (0.28), damp flesh (0.58), dry crusty fungal shelves (0.85)
    r_skin = nt.nodes.new("ShaderNodeMapRange")
    r_skin.inputs["To Min"].default_value = 0.50
    r_skin.inputs["To Max"].default_value = 0.72
    nt.links.new(n_micro.outputs["Fac"], r_skin.inputs["Value"])

    r1 = nt.nodes.new("ShaderNodeMix"); r1.data_type = "FLOAT"
    nt.links.new(m_wound, r1.inputs[0]); nt.links.new(r_skin.outputs["Result"], r1.inputs[2]); r1.inputs[3].default_value = 0.28
    r2 = nt.nodes.new("ShaderNodeMix"); r2.data_type = "FLOAT"
    nt.links.new(m_fungus, r2.inputs[0]); nt.links.new(r1.outputs[0], r2.inputs[2]); r2.inputs[3].default_value = 0.85
    nt.links.new(r2.outputs[0], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = 0.0

    # Micro organic flesh & fungal gill bump -> tangent normal map
    b_mix = nt.nodes.new("ShaderNodeMix"); b_mix.data_type = "FLOAT"
    nt.links.new(m_fungus, b_mix.inputs[0]); nt.links.new(n_micro.outputs["Fac"], b_mix.inputs[2]); nt.links.new(w_rings.outputs["Fac"], b_mix.inputs[3])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.38
    bump.inputs["Distance"].default_value = 0.007
    nt.links.new(b_mix.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def bake_variant_pbr_maps(ob, proc_mat, tex_prefix, size=1024):
    """Bake BaseColor, OpenGL Normal, and Roughness maps cleanly in Cycles."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False

    ob.data.materials.clear()
    ob.data.materials.append(proc_mat)

    nt = proc_mat.node_tree
    img_node = nt.nodes.new("ShaderNodeTexImage")
    for n in nt.nodes:
        n.select = False
    img_node.select = True
    nt.nodes.active = img_node

    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob

    paths = {}
    for suffix, bake_type, cspace in [
        ("BaseColor", "DIFFUSE", "sRGB"),
        ("Normal", "NORMAL", "Non-Color"),
        ("Roughness", "ROUGHNESS", "Non-Color"),
    ]:
        img_name = f"{tex_prefix}_{suffix}"
        img = bpy.data.images.new(img_name, width=size, height=size, alpha=False, float_buffer=False)
        img.colorspace_settings.name = cspace
        img_node.image = img

        scene.render.bake.margin = 10
        scene.render.bake.use_clear = True
        if bake_type == "DIFFUSE":
            scene.render.bake.use_pass_direct = False
            scene.render.bake.use_pass_indirect = False
            scene.render.bake.use_pass_color = True
        if bake_type == "NORMAL":
            scene.render.bake.normal_space = "TANGENT"
            scene.render.bake.normal_r = "POS_X"
            scene.render.bake.normal_g = "POS_Y"
            scene.render.bake.normal_b = "POS_Z"

        bpy.ops.object.bake(type=bake_type)
        out_path = os.path.join(TEX_OUT_DIR, f"{img_name}.png")
        img.filepath_raw = out_path
        img.file_format = "PNG"
        img.save()
        paths[suffix] = out_path

    game_mat = bpy.data.materials.new(f"M_{tex_prefix}")
    game_mat.use_nodes = True
    gnt = game_mat.node_tree
    gnt.nodes.clear()
    g_out = gnt.nodes.new("ShaderNodeOutputMaterial")
    g_bsdf = gnt.nodes.new("ShaderNodeBsdfPrincipled")
    gnt.links.new(g_bsdf.outputs["BSDF"], g_out.inputs["Surface"])

    t_bc = gnt.nodes.new("ShaderNodeTexImage")
    t_bc.image = bpy.data.images.load(paths["BaseColor"], check_existing=True)
    t_bc.image.colorspace_settings.name = "sRGB"
    gnt.links.new(t_bc.outputs["Color"], g_bsdf.inputs["Base Color"])

    t_ro = gnt.nodes.new("ShaderNodeTexImage")
    t_ro.image = bpy.data.images.load(paths["Roughness"], check_existing=True)
    t_ro.image.colorspace_settings.name = "Non-Color"
    gnt.links.new(t_ro.outputs["Color"], g_bsdf.inputs["Roughness"])

    t_nm = gnt.nodes.new("ShaderNodeTexImage")
    t_nm.image = bpy.data.images.load(paths["Normal"], check_existing=True)
    t_nm.image.colorspace_settings.name = "Non-Color"
    nm_node = gnt.nodes.new("ShaderNodeNormalMap")
    nm_node.inputs["Strength"].default_value = 1.0
    gnt.links.new(t_nm.outputs["Color"], nm_node.inputs["Color"])
    gnt.links.new(nm_node.outputs["Normal"], g_bsdf.inputs["Normal"])

    g_bsdf.inputs["Metallic"].default_value = 0.0
    ob.data.materials.clear()
    ob.data.materials.append(game_mat)
    return game_mat, paths


def get_variant_configs():
    """5 distinct horrifying Cordyceps/TLOU-inspired emaciated variants."""
    return [
        {
            "name": "Infected_CrownStalker",
            "tex": "T_Infected_CrownStalker",
            "seed": 101,
            "slim": 0.87,
            "rib_depth": 1.35,
            "asym_x": 0.30,
            "claw_len": 1.18,
            "palette": {
                "skin_pale":    (0.35, 0.27, 0.21),
                "skin_rot":     (0.18, 0.17, 0.11),
                "vein_blood":   (0.26, 0.04, 0.04),
                "wound_dark":   (0.18, 0.025, 0.025),
                "wound_bright": (0.42, 0.055, 0.045),
                "bone":         (0.66, 0.60, 0.48),
                "grime_dark":   (0.12, 0.09, 0.075),
                "fungus_base":  (0.36, 0.20, 0.12),
                "fungus_rim":   (0.76, 0.60, 0.38),
            },
            # Hero TLOU reference: dramatic asymmetrical right skull/temple/jaw crown + right shoulder shelves!
            "shelves": [
                (Vector((-0.072, -0.095, 1.800)), Vector((-0.65, -0.60,  0.46)), Vector((0.3, 0.1, 0.95)), 0.092, 0.122, 0.032, 5, "Head"),
                (Vector((-0.088, -0.082, 1.744)), Vector((-0.82, -0.45,  0.22)), Vector((0.2, 0.1, 0.97)), 0.086, 0.114, 0.030, 6, "Head"),
                (Vector((-0.078, -0.098, 1.686)), Vector((-0.78, -0.58, -0.10)), Vector((0.1, 0.2, 0.97)), 0.074, 0.096, 0.028, 5, "Head"),
                (Vector((-0.032, -0.082, 1.838)), Vector((-0.35, -0.55,  0.76)), Vector((0.2, 0.8, 0.55)), 0.080, 0.106, 0.029, 5, "Head"),
                (Vector(( 0.024, -0.080, 1.840)), Vector(( 0.25, -0.45,  0.85)), Vector((-0.2, 0.8, 0.55)), 0.062, 0.082, 0.026, 4, "Head"),
                (Vector((-0.156, -0.025, 1.508)), Vector((-0.75, -0.45,  0.48)), Vector((0.2, 0.1, 0.97)), 0.086, 0.112, 0.028, 5, "Shoulder.R"),
                (Vector((-0.122, -0.074, 1.430)), Vector((-0.60, -0.78,  0.16)), Vector((0.1, 0.1, 0.98)), 0.070, 0.092, 0.026, 4, "UpperChest"),
            ],
            "clusters": [
                (Vector((-0.062, -0.115, 1.668)), 5, 0.024, 0.014, 0.026, "Head"),
                (Vector((-0.095, -0.088, 1.455)), 5, 0.028, 0.014, 0.025, "UpperChest"),
            ],
            "tendrils": [
                ([Vector((-0.06, -0.095, 1.68)), Vector((-0.08, -0.07, 1.58)), Vector((-0.11, -0.065, 1.48)), Vector((-0.11, -0.082, 1.36))], 0.013, 0.007, "UpperChest"),
            ],
        },
        {
            "name": "Infected_RibHusk",
            "tex": "T_Infected_RibHusk",
            "seed": 202,
            "slim": 0.82,
            "rib_depth": 1.75,
            "asym_x": -0.30,
            "claw_len": 1.12,
            "palette": {
                "skin_pale":    (0.39, 0.38, 0.34),
                "skin_rot":     (0.20, 0.22, 0.18),
                "vein_blood":   (0.30, 0.03, 0.04),
                "wound_dark":   (0.18, 0.02, 0.025),
                "wound_bright": (0.46, 0.045, 0.04),
                "bone":         (0.74, 0.69, 0.60),
                "grime_dark":   (0.13, 0.11, 0.10),
                "fungus_base":  (0.30, 0.19, 0.16),
                "fungus_rim":   (0.74, 0.64, 0.48),
            },
            "shelves": [
                (Vector(( 0.068, -0.072, 1.605)), Vector(( 0.78, -0.58,  0.22)), Vector((0.0, 0.1, 0.99)), 0.086, 0.114, 0.027, 6, "Neck"),
                (Vector(( 0.115, -0.055, 1.522)), Vector(( 0.85, -0.45,  0.28)), Vector((0.0, 0.1, 0.99)), 0.092, 0.118, 0.027, 5, "Shoulder.L"),
                (Vector(( 0.070, -0.090, 1.778)), Vector(( 0.65, -0.62,  0.44)), Vector((0.0, 0.2, 0.98)), 0.074, 0.098, 0.025, 5, "Head"),
                (Vector(( 0.180, -0.028, 1.495)), Vector(( 0.80, -0.35,  0.48)), Vector((0.0, 0.1, 0.99)), 0.078, 0.100, 0.024, 4, "Shoulder.L"),
                (Vector((-0.102, -0.076, 1.265)), Vector((-0.72, -0.68,  0.10)), Vector((0.0, 0.0, 1.00)), 0.068, 0.088, 0.022, 4, "Chest"),
            ],
            "clusters": [
                (Vector(( 0.065, -0.082, 1.565)), 5, 0.028, 0.014, 0.026, "Neck"),
                (Vector(( 0.015, -0.095, 1.320)), 5, 0.034, 0.013, 0.023, "Chest"),
            ],
            "tendrils": [
                ([Vector((0.07, -0.068, 1.56)), Vector((0.09, -0.075, 1.42)), Vector((0.06, -0.085, 1.28))], 0.013, 0.007, "Chest"),
            ],
        },
        {
            "name": "Infected_SpineBloom",
            "tex": "T_Infected_SpineBloom",
            "seed": 303,
            "slim": 0.90,
            "rib_depth": 1.20,
            "asym_x": 0.18,
            "claw_len": 1.20,
            "palette": {
                "skin_pale":    (0.31, 0.24, 0.17),
                "skin_rot":     (0.17, 0.14, 0.09),
                "vein_blood":   (0.24, 0.04, 0.03),
                "wound_dark":   (0.16, 0.03, 0.02),
                "wound_bright": (0.38, 0.07, 0.04),
                "bone":         (0.64, 0.57, 0.44),
                "grime_dark":   (0.11, 0.08, 0.06),
                "fungus_base":  (0.34, 0.24, 0.10),
                "fungus_rim":   (0.82, 0.70, 0.34),
            },
            "shelves": [
                (Vector(( 0.000,  0.112, 1.505)), Vector(( 0.05,  0.86,  0.50)), Vector((0.0, -0.5, 0.86)), 0.115, 0.148, 0.030, 6, "UpperChest"),
                (Vector((-0.022,  0.128, 1.415)), Vector((-0.18,  0.94,  0.28)), Vector((0.0, -0.3, 0.95)), 0.122, 0.156, 0.031, 6, "Chest"),
                (Vector(( 0.024,  0.128, 1.325)), Vector(( 0.22,  0.95,  0.18)), Vector((0.0, -0.2, 0.98)), 0.110, 0.140, 0.029, 5, "Chest"),
                (Vector((-0.016,  0.118, 1.235)), Vector((-0.14,  0.97,  0.12)), Vector((0.0, -0.1, 0.99)), 0.095, 0.120, 0.026, 5, "Chest"),
                (Vector(( 0.010,  0.106, 1.145)), Vector(( 0.10,  0.98,  0.08)), Vector((0.0, -0.1, 0.99)), 0.080, 0.102, 0.024, 4, "Spine"),
                (Vector(( 0.072, -0.118, 1.690)), Vector(( 0.65, -0.74, -0.14)), Vector((0.0, 0.1, 0.99)), 0.080, 0.104, 0.027, 5, "Head"),
                (Vector(( 0.036, -0.084, 1.824)), Vector(( 0.32, -0.45,  0.83)), Vector((0.0, 0.8, 0.55)), 0.074, 0.094, 0.025, 4, "Head"),
                (Vector(( 0.165,  0.072, 1.482)), Vector(( 0.72,  0.60,  0.34)), Vector((0.0, 0.0, 1.00)), 0.084, 0.108, 0.025, 5, "Shoulder.L"),
            ],
            "clusters": [
                (Vector(( 0.000,  0.124, 1.380)), 6, 0.038, 0.015, 0.028, "Chest"),
                (Vector(( 0.068, -0.122, 1.676)), 5, 0.022, 0.013, 0.024, "Head"),
            ],
            "tendrils": [
                ([Vector((0.0, 0.11, 1.50)), Vector((0.05, 0.12, 1.38)), Vector((-0.03, 0.11, 1.24)), Vector((0.02, 0.10, 1.08))], 0.014, 0.008, "Chest"),
            ],
        },
        {
            "name": "Infected_GauntClaw",
            "tex": "T_Infected_GauntClaw",
            "seed": 404,
            "slim": 0.80,
            "rib_depth": 1.48,
            "asym_x": -0.22,
            "claw_len": 1.32,
            "palette": {
                "skin_pale":    (0.30, 0.25, 0.26),
                "skin_rot":     (0.16, 0.13, 0.15),
                "vein_blood":   (0.28, 0.03, 0.05),
                "wound_dark":   (0.17, 0.02, 0.03),
                "wound_bright": (0.42, 0.04, 0.05),
                "bone":         (0.68, 0.62, 0.56),
                "grime_dark":   (0.10, 0.08, 0.09),
                "fungus_base":  (0.26, 0.15, 0.17),
                "fungus_rim":   (0.68, 0.54, 0.46),
            },
            "shelves": [
                (Vector(( 0.056, -0.146, 1.756)), Vector(( 0.45, -0.88,  0.14)), Vector((0.0, 0.1, 0.99)), 0.084, 0.110, 0.029, 6, "Head"),
                (Vector(( 0.068, -0.110, 1.812)), Vector(( 0.52, -0.72,  0.46)), Vector((0.0, 0.3, 0.95)), 0.080, 0.106, 0.028, 5, "Head"),
                (Vector(( 0.082, -0.098, 1.700)), Vector(( 0.72, -0.68, -0.12)), Vector((0.0, 0.1, 0.99)), 0.068, 0.090, 0.026, 5, "Head"),
                (Vector((-0.160, -0.032, 1.502)), Vector((-0.78, -0.45,  0.42)), Vector((0.0, 0.0, 1.00)), 0.078, 0.100, 0.026, 5, "Shoulder.R"),
                (Vector((-0.128, -0.080, 1.380)), Vector((-0.68, -0.72,  0.14)), Vector((0.0, 0.0, 1.00)), 0.070, 0.092, 0.025, 5, "Chest"),
                (Vector(( 0.140,  0.072, 1.458)), Vector(( 0.68,  0.65,  0.32)), Vector((0.0, 0.0, 1.00)), 0.074, 0.096, 0.025, 4, "Shoulder.L"),
            ],
            "clusters": [
                (Vector(( 0.042, -0.136, 1.745)), 5, 0.022, 0.013, 0.023, "Head"),
                (Vector((-0.155, -0.038, 1.485)), 5, 0.026, 0.013, 0.024, "Shoulder.R"),
            ],
            "tendrils": [
                ([Vector((-0.15, -0.03, 1.49)), Vector((-0.26, 0.01, 1.49)), Vector((-0.44, 0.03, 1.48))], 0.012, 0.007, "UpperArm.R"),
            ],
        },
        {
            "name": "Infected_SporeAlpha",
            "tex": "T_Infected_SporeAlpha",
            "seed": 505,
            "slim": 0.89,
            "rib_depth": 1.38,
            "asym_x": 0.14,
            "claw_len": 1.24,
            "palette": {
                "skin_pale":    (0.31, 0.30, 0.22),
                "skin_rot":     (0.16, 0.20, 0.12),
                "vein_blood":   (0.28, 0.035, 0.035),
                "wound_dark":   (0.18, 0.025, 0.025),
                "wound_bright": (0.44, 0.06, 0.04),
                "bone":         (0.69, 0.64, 0.50),
                "grime_dark":   (0.11, 0.11, 0.075),
                "fungus_base":  (0.34, 0.26, 0.12),
                "fungus_rim":   (0.82, 0.70, 0.44),
            },
            "shelves": [
                (Vector((-0.060, -0.108, 1.808)), Vector((-0.58, -0.62,  0.52)), Vector((0.2, 0.2, 0.96)), 0.094, 0.122, 0.029, 6, "Head"),
                (Vector(( 0.060, -0.108, 1.808)), Vector(( 0.58, -0.62,  0.52)), Vector((-0.2, 0.2, 0.96)), 0.092, 0.120, 0.029, 6, "Head"),
                (Vector(( 0.000, -0.098, 1.842)), Vector(( 0.05, -0.45,  0.89)), Vector((0.0, 0.85, 0.52)), 0.084, 0.108, 0.027, 5, "Head"),
                (Vector((-0.076, -0.102, 1.734)), Vector((-0.76, -0.62,  0.10)), Vector((0.0, 0.1, 0.99)), 0.078, 0.100, 0.026, 6, "Head"),
                (Vector(( 0.076, -0.102, 1.734)), Vector(( 0.76, -0.62,  0.10)), Vector((0.0, 0.1, 0.99)), 0.074, 0.096, 0.026, 5, "Head"),
                (Vector((-0.155, -0.036, 1.498)), Vector((-0.78, -0.45,  0.42)), Vector((0.0, 0.0, 1.00)), 0.084, 0.108, 0.025, 5, "Shoulder.R"),
                (Vector(( 0.155, -0.036, 1.498)), Vector(( 0.78, -0.45,  0.42)), Vector((0.0, 0.0, 1.00)), 0.080, 0.104, 0.025, 5, "Shoulder.L"),
                (Vector(( 0.000, -0.092, 1.385)), Vector(( 0.10, -0.96,  0.24)), Vector((0.0, 0.2, 0.98)), 0.078, 0.100, 0.024, 5, "Chest"),
                (Vector(( 0.000,  0.120, 1.455)), Vector(( 0.00,  0.90,  0.42)), Vector((0.0, -0.4, 0.92)), 0.090, 0.114, 0.025, 6, "UpperChest"),
            ],
            "clusters": [
                (Vector(( 0.000, -0.132, 1.778)), 6, 0.034, 0.014, 0.026, "Head"),
                (Vector(( 0.000, -0.094, 1.445)), 6, 0.042, 0.013, 0.025, "UpperChest"),
            ],
            "tendrils": [
                ([Vector((-0.06, -0.105, 1.71)), Vector((-0.09, -0.065, 1.56)), Vector((-0.14, -0.045, 1.46))], 0.013, 0.007, "UpperChest"),
                ([Vector(( 0.06, -0.105, 1.71)), Vector(( 0.09, -0.065, 1.56)), Vector(( 0.14, -0.045, 1.46))], 0.013, 0.007, "UpperChest"),
            ],
        },
    ]


def render_review_sheet(variant_objs, arm):
    """Render all 5 variants side-by-side in natural Idle pose so arms don't overlap and heads/torsos read clearly!"""
    scene = bpy.context.scene
    # Put armature in Idle action frame 10 so arms hang naturally instead of wide T-pose!
    idle_act = bpy.data.actions.get("Idle")
    if idle_act is not None:
        if arm.animation_data is None:
            arm.animation_data_create()
        arm.animation_data.action = idle_act
        arm.data.pose_position = "POSE"
        scene.frame_set(12)
        bpy.context.view_layer.update()

    depsgraph = bpy.context.evaluated_depsgraph_get()
    temp_objs = []
    spacing = 0.92
    start_x = -spacing * (len(variant_objs) - 1) * 0.5
    for i, ob in enumerate(variant_objs):
        ev = ob.evaluated_get(depsgraph)
        posed_mesh = bpy.data.meshes.new_from_object(ev)
        dup = bpy.data.objects.new(f"QA_Disp_{i}", posed_mesh)
        dup.location = (start_x + i * spacing, 0.0, 0.0)
        dup.rotation_euler = (0.0, 0.0, math.radians(-16.0 if i != 2 else 148.0))  # Show SpineBloom from back-3/4!
        scene.collection.objects.link(dup)
        temp_objs.append(dup)
        ob.hide_render = True

    cam_data = bpy.data.cameras.new("QA_ReviewCam")
    cam_data.lens = 44.0
    cam_ob = bpy.data.objects.new("QA_ReviewCam", cam_data)
    scene.collection.objects.link(cam_ob)
    cam_ob.location = (0.0, -6.15, 1.02)
    cam_ob.rotation_euler = (math.radians(88.2), 0.0, 0.0)
    scene.camera = cam_ob
    temp_objs.append(cam_ob)

    def add_light(name, ltype, loc, rot_deg, energy, color, size=2.5):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == "AREA":
            ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)
        temp_objs.append(lo)

    add_light("QA_Key", "AREA", (2.6, -4.4, 3.0), (58, 0, 28), 460.0, (1.0, 0.94, 0.88), 3.2)
    add_light("QA_Fill", "AREA", (-3.2, -3.8, 2.0), (65, 0, -35), 210.0, (0.74, 0.84, 1.0), 3.5)
    add_light("QA_Rim", "AREA", (0.0, 3.6, 2.6), (-125, 0, 0), 380.0, (0.95, 0.84, 0.72), 4.0)

    if scene.world is None:
        scene.world = bpy.data.worlds.new("QA_World")
    scene.world.use_nodes = True
    bg = next((n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs["Color"].default_value = (0.09, 0.10, 0.11, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 760
    scene.render.filepath = REVIEW_OUT
    bpy.ops.render.render(write_still=True)

    for o in temp_objs:
        mesh_ref = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if mesh_ref is not None and mesh_ref.users == 0:
            bpy.data.meshes.remove(mesh_ref)
    for ob in variant_objs:
        ob.hide_render = False


def main():
    arm = bpy.data.objects.get("Infected_Common_Rig")
    src = bpy.data.objects.get("Infected_Reciente")
    if arm is None or src is None:
        raise RuntimeError("Infected_Common_Rig or Infected_Reciente not found in blend file!")

    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()

    # 1. Extract clean continuous anatomical humanoid body template (3,978 -> ~7,800 tris, proven weights!)
    tpl = extract_clean_body_template(src, arm)

    # 2. Remove old clothed meshes cleanly (keep armature & all 5 embedded actions intact!)
    for o in [o for o in list(bpy.data.objects) if o.type == "MESH" and o != tpl]:
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)

    # 3. Sculpt, attach fungal horror shelves, and Cycles-bake all 5 distinct variants!
    configs = get_variant_configs()
    variant_objs = []
    for cfg in configs:
        ob = sculpt_variant_from_template(tpl, arm, cfg)
        proc_mat = build_procedural_horror_material(f"PROC_{cfg['name']}", cfg["palette"])
        game_mat, _ = bake_variant_pbr_maps(ob, proc_mat, cfg["tex"], size=1024)
        bpy.data.materials.remove(proc_mat)
        variant_objs.append(ob)
        tri_count = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print(f"BUILT {ob.name}: tris={tri_count} dims={tuple(round(v,3) for v in ob.dimensions)} mat={game_mat.name}")

    # Remove template object now that all 5 variants are built
    tpl_mesh = tpl.data
    bpy.data.objects.remove(tpl, do_unlink=True)
    if tpl_mesh.users == 0:
        bpy.data.meshes.remove(tpl_mesh)

    # 4. Run blender-asset-qa on all 5 meshes in REST pose
    sys.path.insert(0, QA_SCRIPTS)
    import qa_check
    for ob in variant_objs:
        res = qa_check.run(objects=[ob.name], profile="game", max_tris=30000)
        print(f"QA {ob.name}: pass={res.get('pass')} errors={res.get('errors', [])} warnings={res.get('warnings', [])[:4]}")

    # 5. Render posed 5-variant Cycles studio review sheet (shows SpineBloom from back-3/4 too!)
    render_review_sheet(variant_objs, arm)
    print(f"REVIEW_SHEET_SAVED: {REVIEW_OUT}")

    # 6. Restore pose position & save editable .blend
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    bpy.ops.wm.save_mainfile()

    # 7. Export FBX (Armature + all 5 variant meshes + all 5 actions) to Unity and ArtSource/Exports
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for ob in variant_objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = arm

    for out_fbx in (FBX_OUT_UNITY, FBX_OUT_SOURCE):
        os.makedirs(os.path.dirname(out_fbx), exist_ok=True)
        bpy.ops.export_scene.fbx(
            filepath=out_fbx,
            use_selection=True,
            object_types={"ARMATURE", "MESH"},
            use_mesh_modifiers=True,
            add_leaf_bones=False,
            bake_anim=True,
            bake_anim_use_all_actions=True,
            bake_anim_use_nla_strips=False,
            bake_anim_force_startend_keying=True,
            apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z",
            axis_up="Y",
            mesh_smooth_type="FACE",
            use_triangles=True,
            use_tspace=True,
            path_mode="AUTO",
            embed_textures=False,
        )
        print(f"EXPORTED_FBX: {out_fbx} ({os.path.getsize(out_fbx)} bytes)")


if __name__ == "__main__":
    main()
