"""Remodels Lab_CultureTube_Hero and Lab_CultureTube_Breached in LabInterior_Kit.blend.

Upgrades both intact and breached bio-containment cores to high-detail hard-surface
sci-fi chambers with clean emerald-green (intact) and mutagenic violet-purple (breached)
material slots, jagged manifold shattered glass shards, exposed crystalline core spine,
and bent containment ribs. Preserves the exact 2.76 x 2.76 x 6.80 m footprint so
Mission05 colliders require zero hitbox changes.

Run via:
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend ArtSource/Environment/LabInterior_Kit.blend Tools/Art/upgrade_lab_culture_cores.py
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
QA_SCRIPTS = os.path.join(REPO_ROOT, ".agents", "skills", "blender-asset-qa", "scripts")
EXP_SCRIPTS = os.path.join(REPO_ROOT, ".agents", "skills", "blender-export-pipelines", "scripts")
sys.path.insert(0, QA_SCRIPTS)
sys.path.insert(0, EXP_SCRIPTS)

import qa_check
import review_shots
import export_asset


def ensure_material(name, base_rgba, metallic, roughness, emission_rgba=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission_rgba is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = emission_rgba
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    else:
        bsdf.inputs["Emission Strength"].default_value = 0.0
    return mat


def add_box(bm, center, size, mat_idx, rot_euler=(0.0, 0.0, 0.0)):
    rot = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    mat = Matrix.Translation(center) @ rot @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = res["verts"]
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = False
    return verts


def add_cylinder(bm, z0, z1, r0, r1, segs, mat_idx, center_xy=(0.0, 0.0), rot_euler=(0.0, 0.0, 0.0), smooth=True):
    height = z1 - z0
    cz = 0.5 * (z0 + z1)
    rot = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    mat = Matrix.Translation((center_xy[0], center_xy[1], cz)) @ rot
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r0,
        radius2=r1,
        depth=height,
        matrix=mat,
    )
    verts = res["verts"]
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth and abs(f.normal.z) < 0.75
    return verts


def add_ring_prism(bm, z0, z1, r_in, r_out, segs, mat_idx, angle_start=0.0, angle_end=2.0 * math.pi,
                   top_profile=None, bot_profile=None, smooth=False):
    """Creates a clean, closed, manifold hollow cylinder or arc segment (great for rings & jagged shards)."""
    full_circle = abs((angle_end - angle_start) - 2.0 * math.pi) < 1e-4
    n_pts = segs if full_circle else segs + 1

    ring_b_in, ring_b_out, ring_t_in, ring_t_out = [], [], [], []
    for i in range(n_pts):
        t = i / float(segs)
        ang = angle_start + t * (angle_end - angle_start)
        ca, sa = math.cos(ang), math.sin(ang)
        zb = bot_profile(t, ang) if bot_profile else z0
        zt = top_profile(t, ang) if top_profile else z1
        if zt < zb + 0.04:
            zt = zb + 0.04
        ring_b_in.append(bm.verts.new((r_in * ca, r_in * sa, zb)))
        ring_b_out.append(bm.verts.new((r_out * ca, r_out * sa, zb)))
        ring_t_in.append(bm.verts.new((r_in * ca, r_in * sa, zt)))
        ring_t_out.append(bm.verts.new((r_out * ca, r_out * sa, zt)))

    created_faces = []
    for i in range(segs):
        j = (i + 1) % n_pts
        # Outer wall (outward normal)
        f_out = bm.faces.new((ring_b_out[i], ring_b_out[j], ring_t_out[j], ring_t_out[i]))
        # Inner wall (inward normal)
        f_in = bm.faces.new((ring_b_in[j], ring_b_in[i], ring_t_in[i], ring_t_in[j]))
        # Top cap (+Z normal)
        f_top = bm.faces.new((ring_t_out[i], ring_t_out[j], ring_t_in[j], ring_t_in[i]))
        # Bottom cap (-Z normal)
        f_bot = bm.faces.new((ring_b_in[i], ring_b_in[j], ring_b_out[j], ring_b_out[i]))
        for f in (f_out, f_in, f_top, f_bot):
            f.material_index = mat_idx
            f.smooth = smooth and f in (f_out, f_in)
            created_faces.append(f)

    if not full_circle:
        # Cap start and end cross-sections so the shard is 100% watertight manifold
        f_s = bm.faces.new((ring_b_in[0], ring_b_out[0], ring_t_out[0], ring_t_in[0]))
        f_e = bm.faces.new((ring_b_out[-1], ring_b_in[-1], ring_t_in[-1], ring_t_out[-1]))
        for f in (f_s, f_e):
            f.material_index = mat_idx
            f.smooth = False
            created_faces.append(f)

    return created_faces


def add_crystal_spike(bm, base_pos, direction, length, radius, mat_idx, segs=6):
    """Creates a clean faceted crystalline bio-node/shard (watertight manifold)."""
    dir_v = Vector(direction).normalized()
    up = Vector((0, 0, 1))
    quat = up.rotation_difference(dir_v)
    rot_m = quat.to_matrix().to_4x4()

    # 3-ring diamond/crystal silhouette (base -> mid bulge -> sharp tip)
    z_levels = [0.0, length * 0.32, length * 0.78]
    r_levels = [radius * 0.55, radius, radius * 0.42]
    rings = []
    for zl, rl in zip(z_levels, r_levels):
        ring = []
        for i in range(segs):
            ang = (2.0 * math.pi * i) / segs
            p_local = Vector((rl * math.cos(ang), rl * math.sin(ang), zl))
            p_world = Vector(base_pos) + (rot_m @ p_local)
            ring.append(bm.verts.new(p_world))
        rings.append(ring)

    tip_v = bm.verts.new(Vector(base_pos) + (rot_m @ Vector((0.0, 0.0, length))))
    bot_v = bm.verts.new(Vector(base_pos) + (rot_m @ Vector((0.0, 0.0, -radius * 0.2))))

    for i in range(segs):
        j = (i + 1) % segs
        f_bot = bm.faces.new((rings[0][j], rings[0][i], bot_v))
        f_m1 = bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
        f_m2 = bm.faces.new((rings[1][i], rings[1][j], rings[2][j], rings[2][i]))
        f_top = bm.faces.new((rings[2][i], rings[2][j], tip_v))
        for f in (f_bot, f_m1, f_m2, f_top):
            f.material_index = mat_idx
            f.smooth = False


def build_common_pedestal_and_crown(bm, mat_frame, mat_glow, breached=False):
    # Heavy chamfered 12-sided base plinth (Z = 0.0 -> 0.88 m, max radius 1.36 m => 2.72 m dia)
    add_cylinder(bm, 0.00, 0.14, 1.36, 1.33, 12, mat_frame, smooth=False)
    add_cylinder(bm, 0.14, 0.50, 1.30, 1.24, 12, mat_frame, smooth=False)
    add_cylinder(bm, 0.50, 0.64, 1.24, 1.15, 16, mat_frame, smooth=False)
    # Recessed glowing status collar ring near base
    add_ring_prism(bm, 0.55, 0.62, 1.17, 1.25, 24, mat_glow, smooth=True)
    add_cylinder(bm, 0.64, 0.84, 1.14, 1.10, 24, mat_frame, smooth=True)

    # 6 bolted floor anchor buttresses around the plinth
    for i in range(6):
        ang = i * (math.pi / 3.0) + math.pi / 6.0
        ca, sa = math.cos(ang), math.sin(ang)
        add_box(bm, (1.16 * ca, 1.16 * sa, 0.30), (0.28, 0.22, 0.56), mat_frame, (0.0, 0.0, ang))
        # Conduit elbow fitting on alternating faces
        if i % 2 == 0:
            add_box(bm, (1.26 * ca, 1.26 * sa, 0.14), (0.18, 0.14, 0.22), mat_frame, (0.0, 0.0, ang))

    # Heavy upper containment crown (Z = 5.92 -> 6.80 m)
    add_cylinder(bm, 5.92, 6.12, 1.10, 1.16, 24, mat_frame, smooth=True)
    add_ring_prism(bm, 6.14, 6.22, 1.16, 1.25, 24, mat_glow, smooth=True)
    add_cylinder(bm, 6.12, 6.32, 1.16, 1.26, 16, mat_frame, smooth=False)
    add_cylinder(bm, 6.32, 6.68, 1.28, 1.34, 12, mat_frame, smooth=False)
    add_cylinder(bm, 6.68, 6.80, 1.34, 1.26, 12, mat_frame, smooth=False)

    # Upper cooling fins
    for i in range(6):
        ang = i * (math.pi / 3.0) + math.pi / 6.0
        ca, sa = math.cos(ang), math.sin(ang)
        add_box(bm, (1.18 * ca, 1.18 * sa, 6.44), (0.26, 0.18, 0.50), mat_frame, (0.0, 0.0, ang))


def build_hero_tube_mesh():
    bm = bmesh.new()
    MAT_FRAME, MAT_GLASS, MAT_GLOW = 0, 1, 2

    build_common_pedestal_and_crown(bm, MAT_FRAME, MAT_GLOW, breached=False)

    # Outer glossy containment glass cylinder (hollow shell visual + inner glowing plasma core)
    # Use a crisp 24-sided outer glass wall at r = 1.01 m (semi-translucent / glossy specular)
    add_ring_prism(bm, 0.82, 5.94, 0.96, 1.01, 24, MAT_GLASS, smooth=True)

    # Inner glowing emerald bio-fluid core column (r = 0.84 m, recessed inside glass for depth!)
    add_cylinder(bm, 0.86, 5.90, 0.83, 0.83, 24, MAT_GLOW, smooth=True)

    # Central titanium spine & suspended dark containment baffles visible around/against the glow
    add_cylinder(bm, 0.84, 5.92, 0.16, 0.16, 12, MAT_FRAME, smooth=True)
    for z_ring in (1.75, 2.85, 3.95, 5.05):
        # Outer dark structural clamping band around the glass
        add_ring_prism(bm, z_ring - 0.055, z_ring + 0.055, 1.005, 1.075, 24, MAT_FRAME, smooth=True)
        # Subtle glowing edge ring on the clamp
        add_ring_prism(bm, z_ring - 0.018, z_ring + 0.018, 1.072, 1.092, 24, MAT_GLOW, smooth=True)

    # 6 heavy vertical exterior steel containment ribs connecting base to crown
    for i in range(6):
        ang = i * (math.pi / 3.0) + math.pi / 6.0
        ca, sa = math.cos(ang), math.sin(ang)
        add_box(bm, (1.075 * ca, 1.075 * sa, 3.38), (0.13, 0.11, 5.20), MAT_FRAME, (0.0, 0.0, ang))
        # Outer flange rib detail
        add_box(bm, (1.14 * ca, 1.14 * sa, 3.38), (0.05, 0.06, 4.90), MAT_FRAME, (0.0, 0.0, ang))
        # Vertical status indicator bar on 3 ribs
        if i % 2 == 0:
            add_box(bm, (1.168 * ca, 1.168 * sa, 3.38), (0.022, 0.028, 3.60), MAT_GLOW, (0.0, 0.0, ang))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build_breached_tube_mesh():
    bm = bmesh.new()
    MAT_FRAME, MAT_GLASS, MAT_GLOW = 0, 1, 2

    build_common_pedestal_and_crown(bm, MAT_FRAME, MAT_GLOW, breached=True)

    # 6 vertical exterior steel ribs: 4 intact (back/sides), 2 front-facing ribs SNAPPED & bent outward!
    # Keep all bent struts strictly inside r <= 1.32 m so they stay inside the existing collider footprint.
    for i in range(6):
        ang = i * (math.pi / 3.0) + math.pi / 6.0
        ca, sa = math.cos(ang), math.sin(ang)
        if i in (0, 5):  # Front/side breached struts
            # Lower stub bent outward (deeply seated into base plinth)
            tilt_sign = 1.0 if i == 0 else -1.0
            add_box(bm, (1.09 * ca, 1.09 * sa, 1.56), (0.14, 0.12, 1.82), MAT_FRAME, (0.0, 0.14 * tilt_sign, ang))
            # Upper hanging snapped stub anchored solidly into upper crown (Z = 6.18)
            add_box(bm, (1.09 * ca, 1.09 * sa, 5.32), (0.14, 0.12, 1.80), MAT_FRAME, (0.0, -0.14 * tilt_sign, ang))
        else:
            add_box(bm, (1.075 * ca, 1.075 * sa, 3.38), (0.13, 0.11, 5.20), MAT_FRAME, (0.0, 0.0, ang))
            add_box(bm, (1.14 * ca, 1.14 * sa, 3.38), (0.05, 0.06, 4.90), MAT_FRAME, (0.0, 0.0, ang))

    # Broken/warped horizontal clamping rings (only partial arcs survive!)
    add_ring_prism(bm, 1.70, 1.81, 1.005, 1.075, 18, MAT_FRAME, angle_start=0.55, angle_end=5.45, smooth=True)
    add_ring_prism(bm, 4.98, 5.09, 1.005, 1.075, 18, MAT_FRAME, angle_start=0.45, angle_end=5.55, smooth=True)
    # Mid ring survives only on rear half
    add_ring_prism(bm, 3.32, 3.43, 1.005, 1.075, 14, MAT_FRAME, angle_start=1.35, angle_end=4.95, smooth=True)

    # Lower jagged shattered glass collar (100% manifold solid glass arcs with sharp uneven top profile)
    def lower_jagged_top(t, ang):
        # Deep breach gap around front (ang ~ 0 and 2*pi), taller jagged fangs on sides/back
        back_boost = 1.15 * (0.5 - 0.5 * math.cos(ang))
        teeth = 0.34 * abs(math.sin(ang * 5.0 + 0.4)) + 0.18 * math.sin(ang * 9.0)
        return 1.38 + back_boost + teeth

    add_ring_prism(bm, 0.80, 2.95, 0.96, 1.01, 28, MAT_GLASS,
                   angle_start=0.22, angle_end=2.0 * math.pi - 0.22,
                   top_profile=lower_jagged_top, smooth=False)

    # Upper hanging jagged glass fangs descending from crown (stays strictly above lower shard top)
    def upper_jagged_bot(t, ang):
        back_drop = 0.92 * (0.5 - 0.5 * math.cos(ang))
        teeth = 0.36 * abs(math.cos(ang * 4.5 - 0.3)) + 0.15 * math.cos(ang * 8.0)
        return 5.42 - back_drop - teeth

    add_ring_prism(bm, 3.85, 5.96, 0.96, 1.01, 28, MAT_GLASS,
                   angle_start=0.18, angle_end=2.0 * math.pi - 0.18,
                   bot_profile=upper_jagged_bot, smooth=False)

    # Residual glowing mutagenic violet fluid pool at bottom of chamber (Z = 0.84..1.52)
    add_cylinder(bm, 0.84, 1.48, 0.92, 0.88, 20, MAT_GLOW, smooth=True)
    # Upper residual glowing condenser core at crown (Z = 5.38..5.90)
    add_cylinder(bm, 5.38, 5.90, 0.74, 0.86, 20, MAT_GLOW, smooth=True)

    # Exposed central reactor titanium spine & fractured tilted stabilizer rings
    add_cylinder(bm, 0.80, 5.96, 0.22, 0.18, 12, MAT_FRAME, smooth=True)
    # Central glowing energy core rod wrapping the spine
    add_cylinder(bm, 1.44, 5.42, 0.30, 0.28, 12, MAT_GLOW, smooth=True)

    # Two cracked, tilted metallic baffle collars around the central spine
    add_box(bm, (0.04, -0.03, 2.55), (1.02, 1.02, 0.11), MAT_FRAME, (0.22, -0.15, 0.35))
    add_box(bm, (-0.05, 0.04, 4.15), (0.96, 0.96, 0.11), MAT_FRAME, (-0.26, 0.18, -0.40))

    # Dramatic glowing bio-violet crystal / mutagenic clusters erupting from the breached core!
    # Clean, faceted, sharp sci-fi crystals (NO brown blobs or weird arms!)
    crystal_specs = [
        # (base_pos, direction, length, radius)
        ((0.20, 0.05, 2.95), (0.85, 0.25, 0.45), 0.92, 0.17),
        ((0.18, -0.15, 3.40), (0.78, -0.45, 0.30), 0.86, 0.15),
        ((-0.18, 0.20, 3.10), (-0.65, 0.70, 0.35), 0.78, 0.14),
        ((0.24, 0.18, 2.15), (0.82, 0.42, 0.20), 0.76, 0.16),
        ((0.22, -0.22, 4.35), (0.75, -0.50, -0.30), 0.80, 0.15),
        ((-0.15, -0.22, 2.70), (-0.40, -0.82, 0.38), 0.72, 0.13),
        ((0.16, 0.02, 3.85), (0.90, 0.10, 0.15), 0.88, 0.16),
        ((-0.22, 0.08, 4.55), (-0.75, 0.35, -0.25), 0.68, 0.13),
        # Lower base eruption crystals around breach opening
        ((0.62, 0.22, 1.25), (0.75, 0.30, 0.58), 0.66, 0.14),
        ((0.58, -0.32, 1.22), (0.72, -0.42, 0.54), 0.62, 0.13),
        ((0.76, -0.05, 1.05), (0.88, -0.08, 0.45), 0.54, 0.12),
    ]
    for bpos, bdir, blen, brad in crystal_specs:
        add_crystal_spike(bm, bpos, bdir, blen, brad, MAT_GLOW, segs=6)

    # Clean floor-level shattered glass & twisted casing fragments right against the plinth (connected/touching plinth!)
    # Touching plinth at r = 1.15..1.35 m, Z = 0.0..0.16 m so zero floating islands in QA!
    debris_specs = [
        ((1.22, 0.28, 0.08), (0.28, 0.16, 0.08), MAT_GLASS, (0.12, 0.22, 0.45)),
        ((1.24, -0.24, 0.07), (0.24, 0.18, 0.07), MAT_GLASS, (-0.15, 0.18, -0.35)),
        ((1.16, 0.56, 0.08), (0.22, 0.14, 0.09), MAT_GLOW, (0.08, 0.25, 0.80)),
        ((1.18, -0.52, 0.07), (0.25, 0.15, 0.08), MAT_FRAME, (-0.10, 0.15, -0.65)),
        ((0.92, 0.88, 0.07), (0.26, 0.16, 0.08), MAT_GLASS, (0.16, -0.12, 1.05)),
        ((0.96, -0.84, 0.08), (0.24, 0.15, 0.08), MAT_GLOW, (-0.12, -0.14, -0.95)),
    ]
    for pos, sz, mi, rot in debris_specs:
        add_box(bm, pos, sz, mi, rot)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def generate_box_uvs(mesh):
    uv_layer = mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop_idx in poly.loop_indices:
            v = mesh.vertices[mesh.loops[loop_idx].vertex_index].co
            if az >= ax and az >= ay:
                u, w = v.x * 0.35 + 0.5, v.y * 0.35 + 0.5
            elif ax >= ay:
                u, w = v.y * 0.35 + 0.5, v.z * 0.18
            else:
                u, w = v.x * 0.35 + 0.5, v.z * 0.18
            uv_layer.data[loop_idx].uv = (u, w)


def replace_object_mesh(ob_name, bm, materials):
    ob = bpy.data.objects.get(ob_name)
    if ob is None:
        raise RuntimeError(f"Object {ob_name} not found in blend!")
    me = ob.data
    me.materials.clear()
    for m in materials:
        me.materials.append(m)
    bm.to_mesh(me)
    bm.free()
    generate_box_uvs(me)
    me.update()
    ob.scale = (1.0, 1.0, 1.0)
    ob.rotation_euler = (0.0, 0.0, 0.0)
    return ob


def main():
    mat_frame = ensure_material("M_LabCore_Frame", (0.11, 0.13, 0.16, 1.0), metallic=0.82, roughness=0.40)
    mat_glass_emerald = ensure_material("M_LabCore_GlassEmerald", (0.06, 0.28, 0.20, 1.0), metallic=0.05, roughness=0.10,
                                        emission_rgba=(0.06, 0.65, 0.38, 1.0), emission_strength=0.65)
    mat_glow_emerald = ensure_material("M_LabCore_GlowEmerald", (0.08, 0.72, 0.42, 1.0), metallic=0.0, roughness=0.16,
                                       emission_rgba=(0.10, 0.96, 0.52, 1.0), emission_strength=3.2)

    mat_glass_violet = ensure_material("M_LabCore_GlassViolet", (0.18, 0.08, 0.30, 1.0), metallic=0.08, roughness=0.12,
                                       emission_rgba=(0.45, 0.14, 0.85, 1.0), emission_strength=0.75)
    mat_glow_violet = ensure_material("M_LabCore_GlowViolet", (0.42, 0.12, 0.78, 1.0), metallic=0.0, roughness=0.18,
                                      emission_rgba=(0.66, 0.22, 1.00, 1.0), emission_strength=3.6)

    hero_ob = replace_object_mesh(
        "Lab_CultureTube_Hero",
        build_hero_tube_mesh(),
        [mat_frame, mat_glass_emerald, mat_glow_emerald],
    )
    breached_ob = replace_object_mesh(
        "Lab_CultureTube_Breached",
        build_breached_tube_mesh(),
        [mat_frame, mat_glass_violet, mat_glow_violet],
    )

    bpy.context.view_layer.update()

    # Mandatory QA check on both objects BEFORE saving or exporting!
    qa_hero = qa_check.run(objects=["Lab_CultureTube_Hero"], profile="game")
    qa_breached = qa_check.run(objects=["Lab_CultureTube_Breached"], profile="game")
    print("QA HERO:", qa_hero["pass"], "errors:", qa_hero["errors"], "warnings:", qa_hero["warnings"])
    print("QA BREACHED:", qa_breached["pass"], "errors:", qa_breached["errors"], "warnings:", qa_breached["warnings"])
    if not qa_hero["pass"] or not qa_breached["pass"]:
        raise RuntimeError(f"QA failed! hero={qa_hero['errors']} breached={qa_breached['errors']}")

    # Save updated source .blend
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)

    # Export both FBX files directly to Unity art folder using verified unity preset
    out_dir = os.path.join(REPO_ROOT, "Game", "Assets", "_Project", "Art", "Environment", "Lab")
    hero_fbx = os.path.join(out_dir, "Lab_CultureTube_Hero.fbx")
    breached_fbx = os.path.join(out_dir, "Lab_CultureTube_Breached.fbx")

    # Export individually at origin
    for ob_name, fbx_path in (("Lab_CultureTube_Hero", hero_fbx), ("Lab_CultureTube_Breached", breached_fbx)):
        ob = bpy.data.objects[ob_name]
        orig_loc = ob.location.copy()
        ob.location = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()
        res = export_asset.run(preset="unity", objects=[ob_name], out=fbx_path)
        ob.location = orig_loc
        bpy.context.view_layer.update()
        print("EXPORTED:", ob_name, "->", res)

    # Render QA review sheet for visual verification
    qa_out = os.path.join(REPO_ROOT, "Docs", "Tests", "Evidence", "M05_POLISH_AFTER")
    os.makedirs(qa_out, exist_ok=True)
    review_shots.run(
        objects=["Lab_CultureTube_Breached"],
        out=os.path.join(qa_out, "QA_CultureTube_Breached.png"),
        mode="random",
        res=512,
    )
    review_shots.run(
        objects=["Lab_CultureTube_Hero"],
        out=os.path.join(qa_out, "QA_CultureTube_Hero.png"),
        mode="random",
        res=512,
    )
    print("DONE. Hero dims:", tuple(round(x, 3) for x in hero_ob.dimensions),
          "Breached dims:", tuple(round(x, 3) for x in breached_ob.dimensions))


if __name__ == "__main__":
    main()
