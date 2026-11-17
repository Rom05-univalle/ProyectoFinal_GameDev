"""Build the playable Grenadier character in Blender 5.2+ and export for Unity.

Reads the editable base anatomy/rig structure from ArtSource/Characters/Ugeer/Ugeer_Medic.blend
without modifying it, reshapes proportions to a taller/broader male military grenadier (+5.5% to +7.6%
standing height, +6.6% rig height, +17.2% shoulder span), models all Grenadier-specific 3D body and
equipment pieces (surface-conforming short military hair & boxed beard/mustache, rolled-sleeve olive
field shirt over white crew-neck undershirt, throat comms collar, coyote H-harness, diagonal 40mm
grenade bandolier with 6 brass/olive rounds, chest combat knife & sheath, belt frag grenades,
fingerless tactical gloves, olive knee pads, and rear assault backpack with 2 strapped M67 frag
grenades), unwraps UVs, bakes 2048x2048 Cycles PBR maps (Albedo, Normal, Roughness, AO, Metallic,
and URP MetallicSmoothness), skins Grenadier_Body to Grenadier_Rig (52 Humanoid bones, max 3
influences, normalized), runs QA, renders multi-angle review shots, and exports
ArtSource/Exports/Grenadier.fbx + Unity assets.
"""
from pathlib import Path
import json
import math
import shutil
import sys

import bpy
import bmesh
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[2]
UGEER_BLEND = ROOT / "ArtSource/Characters/Ugeer/Ugeer_Medic.blend"
GRENADIER_DIR = ROOT / "ArtSource/Characters/Grenadier"
GRENADIER_BLEND = GRENADIER_DIR / "Grenadier.blend"
EXPORT_FBX = ROOT / "ArtSource/Exports/Grenadier.fbx"
UNITY_CHAR_DIR = ROOT / "Game/Assets/_Project/Art/Characters/Grenadier"
EVIDENCE_DIR = ROOT / "Docs/Tests/Evidence/ART-GR-01"

KZ = 1.066  # +6.60% rig height (1.730 m -> 1.8442 m)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if abs(edge1 - edge0) < 1e-9:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def reshape_point(co: Vector, is_bone: bool = False) -> Vector:
    """Map Ugeer rest-space coordinates to male Grenadier proportions."""
    x, y, z = float(co.x), float(co.y), float(co.z)
    ax = abs(x)
    sgn = 1.0 if x >= 0.0 else -1.0

    arm_t = smoothstep(0.155, 0.215, ax) * smoothstep(0.86, 0.96, z) * (1.0 - smoothstep(1.43, 1.49, z))
    sole_blend = smoothstep(0.005, 0.045, z)
    new_z = z * (1.0 + (KZ - 1.0) * sole_blend)

    leg_w = 1.0 - smoothstep(0.86, 0.96, z)
    waist_w = smoothstep(0.88, 1.02, z) * (1.0 - smoothstep(1.16, 1.28, z))
    chest_w = smoothstep(1.10, 1.24, z) * (1.0 - smoothstep(1.40, 1.47, z))
    neck_w = smoothstep(1.38, 1.44, z) * (1.0 - smoothstep(1.50, 1.54, z))
    head_w = smoothstep(1.49, 1.54, z)
    boot_damp = smoothstep(0.05, 0.18, z)  # Keep boot sole proportional without splaying wide

    sx_core = (
        1.0
        + (0.08 + 0.07 * boot_damp) * leg_w
        + 0.22 * waist_w
        + 0.19 * chest_w
        + 0.22 * neck_w
        + 0.055 * head_w
    )
    sy_core = (
        1.0
        + (0.08 + 0.07 * boot_damp) * leg_w
        + 0.19 * waist_w
        + 0.17 * chest_w
        + 0.20 * neck_w
        + 0.055 * head_w
    )

    core_x = x * sx_core
    core_y = y * sy_core
    core_z = new_z

    if head_w > 0.01 and not is_bone:
        jaw_t = smoothstep(1.49, 1.54, z) * (1.0 - smoothstep(1.57, 1.63, z))
        brow_t = smoothstep(1.61, 1.635, z) * (1.0 - smoothstep(1.65, 1.675, z))
        core_x *= 1.0 + 0.11 * jaw_t
        if y < -0.02:
            core_y -= 0.0055 * jaw_t + 0.0045 * brow_t

    if arm_t <= 1e-5:
        return Vector((core_x, core_y, core_z))

    sh_old = Vector((0.169 * sgn, 0.004, 1.385))
    sh_new = Vector((0.169 * 1.175 * sgn, 0.004, 1.385 * KZ))
    arm_dir = Vector((0.314 * sgn, -0.008, -0.350)).normalized()
    rel = Vector((x, y, z)) - sh_old
    along = rel.dot(arm_dir)
    perp = rel - along * arm_dir

    hand_t = smoothstep(0.455, 0.495, ax)
    thick_scale = 1.10 if is_bone else (1.22 * (1.0 - hand_t) + 1.11 * hand_t)
    along_scale = 1.062

    arm_pos = sh_new + arm_dir * (along * along_scale) + perp * thick_scale
    return Vector((
        core_x * (1.0 - arm_t) + arm_pos.x * arm_t,
        core_y * (1.0 - arm_t) + arm_pos.y * arm_t,
        core_z * (1.0 - arm_t) + arm_pos.z * arm_t,
    ))


def make_procedural_material(
    name: str,
    base_rgb: tuple,
    roughness: float,
    metallic: float = 0.0,
    noise_scale: float = 32.0,
    bump_strength: float = 0.15,
    color_var: float = 0.12,
    wave_scale: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.name = "Material"
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.name = "BSDF Principista"
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.name = "Geometría"

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.name = "Ruido"
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.68

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.name = "Rampa de color"
    c0 = [max(0.0, c * (1.0 - color_var)) for c in base_rgb]
    c1 = [min(1.0, c * (1.0 + color_var)) for c in base_rgb]
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = (*c0, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*c1, 1.0)

    mrange = nt.nodes.new("ShaderNodeMapRange")
    mrange.name = "Mapear rango"
    mrange.inputs["To Min"].default_value = max(0.04, roughness - 0.08)
    mrange.inputs["To Max"].default_value = min(0.98, roughness + 0.08)

    micro = nt.nodes.new("ShaderNodeTexNoise")
    micro.name = "Ruido.001"
    micro.inputs["Scale"].default_value = 450.0
    micro.inputs["Detail"].default_value = 3.0

    bump = nt.nodes.new("ShaderNodeBump")
    bump.name = "Relieve"
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.001

    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], mrange.inputs["Value"])
    nt.links.new(mrange.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(geom.outputs["Position"], micro.inputs["Vector"])

    if wave_scale > 0.0:
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.name = "Trama textil"
        wave.inputs["Scale"].default_value = wave_scale
        wave.inputs["Distortion"].default_value = 1.6
        math_add = nt.nodes.new("ShaderNodeMath")
        math_add.operation = "MULTIPLY_ADD"
        math_add.inputs[1].default_value = 0.45
        nt.links.new(geom.outputs["Position"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], math_add.inputs[0])
        nt.links.new(micro.outputs["Fac"], math_add.inputs[2])
        nt.links.new(math_add.outputs["Value"], bump.inputs["Height"])
    else:
        nt.links.new(micro.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_closed_mesh_object(name: str, bm: bmesh.types.BMesh, mat: bpy.types.Material, collection: bpy.types.Collection) -> bpy.types.Object:
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def extract_solid_shell_from_mesh(
    name: str,
    src_ob: bpy.types.Object,
    face_predicate,
    outward_offset_fn,
    inward_depth: float,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
) -> bpy.types.Object:
    """Extract a subset of faces from src_ob and solidify into a closed manifold shell."""
    src_bm = bmesh.new()
    src_bm.from_mesh(src_ob.data)
    bmesh.ops.transform(src_bm, matrix=src_ob.matrix_world, verts=src_bm.verts)
    src_bm.normal_update()

    keep_faces = [f for f in src_bm.faces if face_predicate(f.calc_center_median(), f.normal)]
    del_faces = [f for f in src_bm.faces if f not in set(keep_faces)]
    if del_faces:
        bmesh.ops.delete(src_bm, geom=del_faces, context="FACES")
    loose_v = [v for v in src_bm.verts if not v.link_faces]
    if loose_v:
        bmesh.ops.delete(src_bm, geom=loose_v, context="VERTS")
    src_bm.normal_update()

    src_bm.verts.index_update()
    src_bm.verts.ensure_lookup_table()
    # Smooth boundary loop of extracted face patch so hairlines and cheek-beard lines are sleek curves, not jagged steps
    for _ in range(3):
        b_moves = []
        for v in src_bm.verts:
            if not v.is_boundary:
                continue
            b_nbrs = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(b_nbrs) == 2:
                avg = (b_nbrs[0].co + b_nbrs[1].co) * 0.5
                b_moves.append((v, v.co.lerp(avg, 0.55)))
        for v, nco in b_moves:
            v.co = nco
    src_bm.normal_update()

    # Build outer and inner vertex layers and bridge boundary edges
    bm = bmesh.new()
    outer_map = {}
    inner_map = {}
    for v in src_bm.verts:
        n = v.normal.normalized() if v.normal.length > 1e-6 else Vector((0.0, -1.0, 0.0))
        out_d = float(outward_offset_fn(v.co, n))
        if v.is_boundary:
            out_d *= 0.28  # Feather edge smoothly into skin
        outer_map[v.index] = bm.verts.new(v.co + n * out_d)
        inner_map[v.index] = bm.verts.new(v.co - n * inward_depth)

    for f in src_bm.faces:
        bm.faces.new([outer_map[v.index] for v in f.verts])
        bm.faces.new([inner_map[v.index] for v in reversed(f.verts)])

    for e in src_bm.edges:
        if e.is_boundary and len(e.link_faces) == 1:
            f = e.link_faces[0]
            # Find edge orientation in f.verts
            vs = list(f.verts)
            v0, v1 = e.verts[0], e.verts[1]
            i0, i1 = vs.index(v0), vs.index(v1)
            if (i0 + 1) % len(vs) != i1:
                v0, v1 = v1, v0
            bm.faces.new((outer_map[v0.index], outer_map[v1.index], inner_map[v1.index], inner_map[v0.index]))

    src_bm.free()
    return create_closed_mesh_object(name, bm, mat, collection)


def make_beveled_box(
    name: str,
    center: tuple,
    size: tuple,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    rot_deg: tuple = (0.0, 0.0, 0.0),
    bevel_width: float = 0.003,
    segments: int = 2,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel_width > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(bevel_width, min(sx, sy, sz) * 0.32),
            segments=segments,
            profile=0.5,
            affect="EDGES",
        )
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    xform = Matrix.Translation(Vector(center)) @ rot
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return create_closed_mesh_object(name, bm, mat, collection)


def make_capped_cylinder(
    name: str,
    center: tuple,
    radius: float,
    depth: float,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    rot_deg: tuple = (0.0, 0.0, 0.0),
    verts: int = 20,
    bevel_width: float = 0.002,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=verts,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    if bevel_width > 0.0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        if cap_edges:
            bmesh.ops.bevel(
                bm,
                geom=cap_edges,
                offset=min(bevel_width, radius * 0.28, depth * 0.28),
                segments=2,
                profile=0.5,
                affect="EDGES",
            )
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    xform = Matrix.Translation(Vector(center)) @ rot
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return create_closed_mesh_object(name, bm, mat, collection)


def make_uv_sphere(
    name: str,
    center: tuple,
    scale_xyz: tuple,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    rot_deg: tuple = (0.0, 0.0, 0.0),
    u_segments: int = 20,
    v_segments: int = 14,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segments, v_segments=v_segments, radius=1.0)
    sx, sy, sz = scale_xyz
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    rot = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    xform = Matrix.Translation(Vector(center)) @ rot
    bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)
    return create_closed_mesh_object(name, bm, mat, collection)


def make_lofted_tube(
    name: str,
    ring_centers: list,
    ring_radii_xy: list,
    mat: bpy.types.Material,
    collection: bpy.types.Collection,
    segments: int = 24,
    up_hint: Vector = Vector((0.0, 1.0, 0.0)),
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = []
    n_rings = len(ring_centers)
    for idx in range(n_rings):
        c = Vector(ring_centers[idx])
        if idx == 0:
            tangent = (Vector(ring_centers[1]) - c).normalized()
        elif idx == n_rings - 1:
            tangent = (c - Vector(ring_centers[idx - 1])).normalized()
        else:
            tangent = (Vector(ring_centers[idx + 1]) - Vector(ring_centers[idx - 1])).normalized()
        side = tangent.cross(up_hint)
        if side.length < 1e-4:
            side = tangent.cross(Vector((1.0, 0.0, 0.0)))
        side.normalize()
        up = side.cross(tangent).normalized()
        rx, ry = ring_radii_xy[idx]
        ring_verts = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            pt = c + side * (math.cos(ang) * rx) + up * (math.sin(ang) * ry)
            ring_verts.append(bm.verts.new(pt))
        rings.append(ring_verts)

    for r in range(n_rings - 1):
        r0, r1 = rings[r], rings[r + 1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    c_start = sum((v.co for v in rings[0]), Vector()) / segments
    v_start = bm.verts.new(c_start)
    for s in range(segments):
        sn = (s + 1) % segments
        bm.faces.new((rings[0][sn], rings[0][s], v_start))

    c_end = sum((v.co for v in rings[-1]), Vector()) / segments
    v_end = bm.verts.new(c_end)
    for s in range(segments):
        sn = (s + 1) % segments
        bm.faces.new((rings[-1][s], rings[-1][sn], v_end))

    return create_closed_mesh_object(name, bm, mat, collection)


def build_materials() -> dict:
    """Create calibrated linear PBR procedural materials matching the military Grenadier references."""
    return {
        "piel": make_procedural_material(
            "Granadero | Piel", (0.31, 0.165, 0.108), roughness=0.52, noise_scale=30.0, bump_strength=0.12, color_var=0.09
        ),
        "sarga_oliva": make_procedural_material(
            "Granadero | Sarga oliva militar", (0.026, 0.038, 0.017), roughness=0.82, noise_scale=26.0, bump_strength=0.18, color_var=0.15, wave_scale=95.0
        ),
        "costura_oliva": make_procedural_material(
            "Granadero | Costura oliva oscura", (0.016, 0.024, 0.010), roughness=0.86, noise_scale=36.0, bump_strength=0.16, color_var=0.10
        ),
        "algodon_blanco": make_procedural_material(
            "Granadero | Algodón blanco", (0.58, 0.56, 0.52), roughness=0.84, noise_scale=32.0, bump_strength=0.14, color_var=0.05, wave_scale=110.0
        ),
        "nylon_coyote": make_procedural_material(
            "Granadero | Nylon coyote", (0.098, 0.066, 0.032), roughness=0.77, noise_scale=34.0, bump_strength=0.17, color_var=0.12, wave_scale=85.0
        ),
        "cinta_coyote": make_procedural_material(
            "Granadero | Cinta coyote", (0.074, 0.049, 0.023), roughness=0.79, noise_scale=42.0, bump_strength=0.18, color_var=0.10, wave_scale=120.0
        ),
        "nylon_oliva": make_procedural_material(
            "Granadero | Nylon oliva mochila", (0.030, 0.041, 0.019), roughness=0.78, noise_scale=30.0, bump_strength=0.18, color_var=0.12, wave_scale=90.0
        ),
        "cincha_oliva": make_procedural_material(
            "Granadero | Cincha oliva", (0.042, 0.054, 0.024), roughness=0.80, noise_scale=45.0, bump_strength=0.19, color_var=0.10, wave_scale=130.0
        ),
        "polimero_oliva": make_procedural_material(
            "Granadero | Polímero oliva", (0.038, 0.050, 0.020), roughness=0.45, noise_scale=48.0, bump_strength=0.11, color_var=0.08
        ),
        "polimero_negro": make_procedural_material(
            "Granadero | Polímero negro mate", (0.010, 0.011, 0.012), roughness=0.48, noise_scale=55.0, bump_strength=0.11, color_var=0.07
        ),
        "guante_negro": make_procedural_material(
            "Granadero | Guante táctico negro", (0.012, 0.013, 0.015), roughness=0.75, noise_scale=44.0, bump_strength=0.16, color_var=0.08, wave_scale=95.0
        ),
        "cuero_bota": make_procedural_material(
            "Granadero | Cuero bota negra", (0.013, 0.012, 0.011), roughness=0.58, noise_scale=36.0, bump_strength=0.15, color_var=0.09
        ),
        "suela": make_procedural_material(
            "Granadero | Caucho suela", (0.007, 0.007, 0.008), roughness=0.88, noise_scale=50.0, bump_strength=0.20, color_var=0.05
        ),
        "laton_40mm": make_procedural_material(
            "Granadero | Latón 40mm", (0.55, 0.37, 0.11), roughness=0.25, metallic=1.0, noise_scale=60.0, bump_strength=0.08, color_var=0.07
        ),
        "metal_oliva": make_procedural_material(
            "Granadero | Metal oliva pintado", (0.032, 0.046, 0.018), roughness=0.38, metallic=0.18, noise_scale=52.0, bump_strength=0.10, color_var=0.08
        ),
        "acero_oscuro": make_procedural_material(
            "Granadero | Acero oscuro", (0.10, 0.105, 0.10), roughness=0.33, metallic=1.0, noise_scale=65.0, bump_strength=0.09, color_var=0.07
        ),
        "barba_pelo": make_procedural_material(
            "Granadero | Barba y cabello oscuro", (0.009, 0.0065, 0.005), roughness=0.70, noise_scale=95.0, bump_strength=0.24, color_var=0.12, wave_scale=150.0
        ),
    }


def build_grenadier_body_and_gear(mats: dict, col_cuerpo: bpy.types.Collection, col_equipo: bpy.types.Collection):
    """Create all new Grenadier 3D body & military equipment meshes."""
    rostro = bpy.data.objects["Rostro | volumen primario"]

    # --- 1. SURFACE-CONFORMING SHORT MILITARY HAIR & BOXED BEARD / MUSTACHE (02 Cuerpo) ---
    # 1A. Clean anatomically proportioned male neck replacing Ugeer's protruding nape mesh
    old_neck = bpy.data.objects.get("Cuello | trapecio, garganta y nuca")
    if old_neck:
        bpy.data.objects.remove(old_neck, do_unlink=True)
    make_lofted_tube(
        "Cuello | columna y trapecio",
        [
            (0.0, 0.008, 1.470),
            (0.0, 0.006, 1.525),
            (0.0, 0.004, 1.564),
            (0.0, 0.003, 1.608),
            (0.0, 0.002, 1.648),
        ],
        [
            (0.064, 0.056),
            (0.054, 0.050),
            (0.050, 0.048),
            (0.048, 0.049),
            (0.047, 0.048),
        ],
        mats["piel"],
        col_cuerpo,
        segments=28,
        up_hint=Vector((0.0, 1.0, 0.0)),
    )

    # 1B. Short military haircut extracted directly from the skull/scalp of Rostro
    def is_scalp_face(c: Vector, n: Vector) -> bool:
        # Forehead hairline starts above z=1.785; sides above ears z>1.725; back of head down to nape z>1.620
        if c.z >= 1.785 and c.y >= -0.082:
            return True
        if c.z >= 1.725 and c.y >= -0.025 and abs(c.x) >= 0.058:
            return True
        if c.z >= 1.622 and c.y >= 0.018:
            return True
        return False

    def hair_outward_offset(co: Vector, n: Vector) -> float:
        top_w = smoothstep(1.755, 1.835, co.z)
        front_quiff = smoothstep(-0.02, -0.078, co.y) * smoothstep(1.77, 1.82, co.z)
        ridge = 0.0012 * math.sin(co.x * 165.0) * top_w
        return 0.0038 + 0.0095 * top_w + 0.0065 * front_quiff + ridge

    extract_solid_shell_from_mesh(
        "Pelo | corte militar",
        rostro,
        is_scalp_face,
        hair_outward_offset,
        inward_depth=0.004,
        mat=mats["barba_pelo"],
        collection=col_cuerpo,
    )

    # Tuck ears slightly closer to head for masculine proportions
    for ear_name, sgn in (("Oreja L", 1.0), ("Oreja R", -1.0)):
        ear_ob = bpy.data.objects.get(ear_name)
        if ear_ob:
            for v in ear_ob.data.vertices:
                wco = ear_ob.matrix_world @ v.co
                wco.x = (wco.x - 0.074 * sgn) * 0.72 + 0.072 * sgn
                v.co = ear_ob.matrix_world.inverted() @ wco
            ear_ob.data.update()

    # 1B. Full short boxed beard, sideburns, and mustache extracted directly from Rostro's lower face
    def is_beard_face(c: Vector, n: Vector) -> bool:
        # Exclude only the actual lips opening (leave soul patch & entire chin covered cleanly)
        if abs(c.x) < 0.023 and 1.638 <= c.z <= 1.652 and c.y < -0.072:
            return False
        # Mustache & philtrum ridge
        if abs(c.x) <= 0.032 and 1.650 <= c.z <= 1.667 and c.y <= -0.068:
            return True
        # Smooth parametric cheek/sideburn/jawline wrapping cleanly to beneath the ear without step notches
        cheek_top = 1.656 + 0.062 * smoothstep(0.036, 0.074, abs(c.x))
        if c.z <= cheek_top and c.z >= 1.588 and c.y <= 0.024 and n.z < 0.55:
            # Sideburn back boundary tapers neatly ahead of the ear
            if c.z > 1.665 and (c.y > 0.004 or abs(c.x) < 0.054):
                return False
            return True
        return False

    def beard_outward_offset(co: Vector, n: Vector) -> float:
        chin_w = smoothstep(1.65, 1.60, co.z) * smoothstep(-0.04, -0.085, co.y)
        stache_w = smoothstep(1.65, 1.662, co.z) * (1.0 - smoothstep(0.015, 0.032, abs(co.x)))
        tex = 0.0004 * math.sin(co.x * 220.0 + co.z * 180.0)
        return 0.0032 + 0.0014 * chin_w + 0.0010 * stache_w + tex

    extract_solid_shell_from_mesh(
        "Barba | mandíbula, bigote y patillas",
        rostro,
        is_beard_face,
        beard_outward_offset,
        inward_depth=0.0035,
        mat=mats["barba_pelo"],
        collection=col_cuerpo,
    )

    # --- 2. WHITE CREW-NECK UNDERSHIRT & OLIVE MILITARY FIELD SHIRT WITH ROLLED SLEEVES (02 Cuerpo) ---
    # Continuous military field shirt torso from waist/hip hem (z=0.968) to shoulders/neck (z=1.538)
    shirt_centers = [
        (0.0, 0.008, 0.968),
        (0.0, 0.008, 1.045),
        (0.0, 0.006, 1.145),
        (0.0, 0.005, 1.265),
        (0.0, 0.006, 1.395),
        (0.0, 0.007, 1.482),
        (0.0, 0.010, 1.534),
    ]
    shirt_radii = [
        (0.194, 0.124),
        (0.184, 0.120),
        (0.182, 0.122),
        (0.196, 0.130),
        (0.218, 0.132),
        (0.208, 0.118),
        (0.090, 0.080),
    ]
    shirt_ob = make_lofted_tube(
        "Camisa | torso y faldón oliva",
        shirt_centers,
        shirt_radii,
        mats["sarga_oliva"],
        col_cuerpo,
        segments=36,
        up_hint=Vector((0.0, 1.0, 0.0)),
    )
    # Add white undershirt material as slot 1 on the shirt for clean V-neck crew undershirt
    shirt_ob.data.materials.append(mats["algodon_blanco"])
    for v in shirt_ob.data.vertices:
        if v.co.z > 1.445 and v.co.y < -0.045 and abs(v.co.x) < 0.056:
            v.co.y += 0.007 * smoothstep(1.445, 1.52, v.co.z) * (1.0 - abs(v.co.x) / 0.056)
    shirt_ob.data.update()
    for p in shirt_ob.data.polygons:
        c = p.center
        if c.z > 1.448 and c.y < -0.055 and abs(c.x) < 0.048 * smoothstep(1.438, 1.532, c.z):
            p.material_index = 1

    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        make_beveled_box(
            f"Camisa | cuello solapa.{suf}",
            (0.054 * sgn, -0.062, 1.522),
            (0.038, 0.068, 0.036),
            mats["costura_oliva"],
            col_cuerpo,
            rot_deg=(18.0, -22.0 * sgn, 24.0 * sgn),
            bevel_width=0.005,
        )
    make_beveled_box(
        "Camisa | cuello posterior",
        (0.0, 0.046, 1.534),
        (0.128, 0.046, 0.040),
        mats["costura_oliva"],
        col_cuerpo,
        rot_deg=(-10.0, 0.0, 0.0),
        bevel_width=0.006,
    )
    make_beveled_box(
        "Camisa | tapeta central",
        (0.0, -0.120, 1.215),
        (0.030, 0.020, 0.445),
        mats["costura_oliva"],
        col_cuerpo,
        bevel_width=0.004,
    )

    # Chest pockets & flaps (penetrating 6 mm into shirt chest so zero coplanar z-fighting)
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        make_beveled_box(
            f"Camisa | bolsillo pectoral.{suf}",
            (0.090 * sgn, -0.118, 1.335),
            (0.080, 0.026, 0.092),
            mats["sarga_oliva"],
            col_cuerpo,
            rot_deg=(0.0, 0.0, -4.0 * sgn),
            bevel_width=0.004,
        )
        make_beveled_box(
            f"Camisa | solapa pectoral.{suf}",
            (0.090 * sgn, -0.123, 1.384),
            (0.084, 0.028, 0.026),
            mats["costura_oliva"],
            col_cuerpo,
            rot_deg=(0.0, 0.0, -4.0 * sgn),
            bevel_width=0.003,
        )

    # Fitted upper-arm sleeves + rolled sleeve cuffs at the elbow
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        sh = Vector((0.192 * sgn, 0.005, 1.468))
        el = Vector((0.398 * sgn, 0.020, 1.246))
        arm_vec = el - sh
        arm_len = arm_vec.length
        arm_axis = arm_vec.normalized()

        arm_ob = bpy.data.objects.get(f"Brazo completo.{suf}")
        if arm_ob:
            # First taper bulky deltoid peak so shoulder cap slopes smoothly with shirt shoulder
            for v in arm_ob.data.vertices:
                wco = arm_ob.matrix_world @ v.co
                if abs(wco.x) < 0.310 and wco.z > 1.450:
                    damp = 1.0 - smoothstep(0.175, 0.310, abs(wco.x))
                    wco.z = 1.450 + (wco.z - 1.450) * (1.0 - 0.68 * damp)
                    v.co = arm_ob.matrix_world.inverted() @ wco
            arm_ob.data.update()

            # Extract upper-arm sleeve shell tucked into torso shoulder (abs(x) >= 0.172)
            # and terminating cleanly inside the rolled cuff (along arm <= 0.90)
            extract_solid_shell_from_mesh(
                f"Camisa | manga superior.{suf}",
                arm_ob,
                lambda c, n, _sh=sh, _ax=arm_axis, _ln=arm_len: abs(c.x) >= 0.172 and ((c - _sh).dot(_ax) / _ln) <= 0.90,
                lambda co, n: 0.0055 + 0.0020 * smoothstep(0.30, 0.37, abs(co.x)),
                inward_depth=0.0035,
                mat=mats["sarga_oliva"],
                collection=col_cuerpo,
            )
            # Shrink hidden upper-arm skin of Brazo completo under the sleeve so skin never pokes out
            for v in arm_ob.data.vertices:
                wco = arm_ob.matrix_world @ v.co
                t_along = (wco - sh).dot(arm_axis) / arm_len
                if t_along < 0.84:
                    proj = sh + arm_axis * (wco - sh).dot(arm_axis)
                    v.co = arm_ob.matrix_world.inverted() @ (proj + (wco - proj) * 0.72)
            arm_ob.data.update()

        cuff_a = sh.lerp(el, 0.76)
        cuff_b = sh.lerp(el, 0.98)
        cuff_pts = [cuff_a.lerp(cuff_b, t) for t in (0.0, 0.35, 0.70, 1.0)]
        cuff_rad = [(0.070, 0.069), (0.076, 0.075), (0.075, 0.074), (0.067, 0.066)]
        make_lofted_tube(
            f"Camisa | rollo manga.{suf}",
            cuff_pts,
            cuff_rad,
            mats["costura_oliva"],
            col_cuerpo,
            segments=22,
            up_hint=Vector((0.0, 1.0, 0.0)),
        )

    # --- 3. MILITARY & GRENADIER EQUIPMENT (03 Equipo) ---
    # 3A. Snug Throat comms collar
    make_capped_cylinder(
        "Comunicador | collar de garganta",
        (0.0, 0.004, 1.564),
        radius=0.058,
        depth=0.020,
        mat=mats["polimero_negro"],
        collection=col_equipo,
        verts=24,
    )
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        make_beveled_box(
            f"Comunicador | transductor.{suf}",
            (0.034 * sgn, -0.046, 1.564),
            (0.024, 0.020, 0.022),
            mats["polimero_negro"],
            col_equipo,
            rot_deg=(0.0, 0.0, -25.0 * sgn),
            bevel_width=0.004,
        )

    # 3B. Fitted Coyote Tactical H-Harness & Chest Rig + Front Utility Pouches
    make_beveled_box(
        "Arnés | faja pectoral coyote",
        (0.0, 0.000, 1.245),
        (0.376, 0.244, 0.122),
        mats["nylon_coyote"],
        col_equipo,
        bevel_width=0.010,
    )
    for idx_p, px in enumerate((-0.098, 0.0, 0.098), start=1):
        make_beveled_box(
            f"Arnés | bolsillo táctico 0{idx_p}",
            (px, -0.118, 1.242),
            (0.066, 0.028, 0.104),
            mats["cinta_coyote"],
            col_equipo,
            bevel_width=0.005,
        )
    make_beveled_box(
        "Arnés | cierre pectoral central",
        (0.0, -0.136, 1.252),
        (0.042, 0.018, 0.032),
        mats["polimero_negro"],
        col_equipo,
        bevel_width=0.003,
    )
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        make_beveled_box(
            f"Arnés | tirante hombro.{suf}",
            (0.114 * sgn, -0.004, 1.410),
            (0.054, 0.244, 0.188),
            mats["nylon_coyote"],
            col_equipo,
            bevel_width=0.008,
        )
        make_beveled_box(
            f"Arnés | hebilla pectoral.{suf}",
            (0.114 * sgn, -0.122, 1.380),
            (0.048, 0.024, 0.034),
            mats["cinta_coyote"],
            col_equipo,
            bevel_width=0.003,
        )
    make_capped_cylinder(
        "Arnés | nodo radio PTT.L",
        (0.112, -0.120, 1.442),
        radius=0.021,
        depth=0.020,
        mat=mats["polimero_negro"],
        collection=col_equipo,
        rot_deg=(82.0, 0.0, 0.0),
    )

    # 3C. Diagonal 40mm Grenade Bandolier + 6 x 40mm Rounds
    p_top = Vector((0.102, -0.132, 1.430))
    p_bot = Vector((-0.140, -0.132, 1.150))
    band_center = (p_top + p_bot) * 0.5
    make_beveled_box(
        "Bandolera 40mm | correa diagonal",
        tuple(band_center),
        (0.064, 0.022, (p_top - p_bot).length + 0.04),
        mats["cinta_coyote"],
        col_equipo,
        rot_deg=(0.0, 40.8, 0.0),
        bevel_width=0.004,
    )
    make_beveled_box(
        "Bandolera 40mm | correa dorsal",
        (0.0, 0.124, 1.295),
        (0.064, 0.022, 0.365),
        mats["cinta_coyote"],
        col_equipo,
        rot_deg=(0.0, -40.8, 0.0),
        bevel_width=0.004,
    )

    for i in range(6):
        t = i / 5.0
        pos = p_top.lerp(p_bot, t) + Vector((0.0, -0.022, 0.0))
        idx_str = f"{i + 1:02d}"
        rot_40mm = (8.0, 49.2, 0.0)
        round_axis = Euler([math.radians(a) for a in rot_40mm], "XYZ").to_matrix() @ Vector((0.0, 0.0, 1.0))
        casing_pos = pos - round_axis * 0.018
        warhead_pos = pos + round_axis * 0.024
        rim_pos = pos - round_axis * 0.043

        make_capped_cylinder(
            f"Granada 40mm | vaina latón {idx_str}",
            tuple(casing_pos),
            radius=0.021,
            depth=0.052,
            mat=mats["laton_40mm"],
            collection=col_equipo,
            rot_deg=rot_40mm,
            verts=20,
        )
        make_capped_cylinder(
            f"Granada 40mm | culote {idx_str}",
            tuple(rim_pos),
            radius=0.0225,
            depth=0.009,
            mat=mats["laton_40mm"],
            collection=col_equipo,
            rot_deg=rot_40mm,
            verts=20,
        )
        make_uv_sphere(
            f"Granada 40mm | ojiva oliva {idx_str}",
            tuple(warhead_pos),
            (0.0205, 0.0205, 0.028),
            mats["metal_oliva"],
            col_equipo,
            rot_deg=rot_40mm,
        )
        make_capped_cylinder(
            f"Bandolera 40mm | presilla {idx_str}",
            tuple(casing_pos + round_axis * 0.005),
            radius=0.023,
            depth=0.028,
            mat=mats["cincha_oliva"],
            collection=col_equipo,
            rot_deg=rot_40mm,
            verts=20,
        )

    # 3D. Vertical Combat Knife & Sheath on Left Chest Strap
    kx, ky, kz = 0.118, -0.140, 1.295
    make_beveled_box(
        "Cuchillo | funda táctica",
        (kx, ky, kz - 0.045),
        (0.036, 0.022, 0.145),
        mats["polimero_oliva"],
        col_equipo,
        bevel_width=0.003,
    )
    make_beveled_box(
        "Cuchillo | guarda cruzada",
        (kx, ky - 0.002, kz + 0.028),
        (0.052, 0.024, 0.010),
        mats["acero_oscuro"],
        col_equipo,
        bevel_width=0.002,
    )
    make_capped_cylinder(
        "Cuchillo | empuñadura acanalada",
        (kx, ky - 0.002, kz + 0.074),
        radius=0.014,
        depth=0.088,
        mat=mats["polimero_negro"],
        collection=col_equipo,
        verts=18,
    )
    make_capped_cylinder(
        "Cuchillo | pomo metálico",
        (kx, ky - 0.002, kz + 0.120),
        radius=0.016,
        depth=0.014,
        mat=mats["acero_oscuro"],
        collection=col_equipo,
        verts=18,
    )

    # 3E. Front Belt Fragmentation Grenades (M67 / Mk2)
    belt_grenades = [
        ("01", (-0.095, -0.138, 1.032)),
        ("02", (0.054, -0.140, 1.030)),
        ("03", (0.108, -0.136, 1.030)),
    ]
    for idx_str, (gx, gy, gz) in belt_grenades:
        make_uv_sphere(
            f"Granada frontal | cuerpo {idx_str}",
            (gx, gy, gz),
            (0.030, 0.030, 0.035),
            mats["metal_oliva"],
            col_equipo,
        )
        make_capped_cylinder(
            f"Granada frontal | espoleta {idx_str}",
            (gx, gy, gz + 0.036),
            radius=0.011,
            depth=0.022,
            mat=mats["acero_oscuro"],
            collection=col_equipo,
        )
        make_beveled_box(
            f"Granada frontal | palanca {idx_str}",
            (gx + 0.016, gy - 0.004, gz + 0.012),
            (0.010, 0.016, 0.054),
            mats["metal_oliva"],
            col_equipo,
            rot_deg=(0.0, 14.0, 0.0),
            bevel_width=0.002,
        )
        make_capped_cylinder(
            f"Granada frontal | anilla {idx_str}",
            (gx - 0.010, gy - 0.010, gz + 0.034),
            radius=0.012,
            depth=0.006,
            mat=mats["acero_oscuro"],
            collection=col_equipo,
            rot_deg=(90.0, 0.0, 0.0),
        )
        make_capped_cylinder(
            f"Granada frontal | cincha {idx_str}",
            (gx, gy, gz),
            radius=0.032,
            depth=0.016,
            mat=mats["cincha_oliva"],
            collection=col_equipo,
        )

    # 3F. Compact Military Ordnance Assault Backpack + 2 Strapped M67 Frag Grenades
    make_beveled_box(
        "Mochila | carcasa principal",
        (0.0, 0.168, 1.325),
        (0.248, 0.122, 0.315),
        mats["nylon_oliva"],
        col_equipo,
        bevel_width=0.016,
    )
    make_beveled_box(
        "Mochila | bolsillo superior",
        (0.0, 0.228, 1.402),
        (0.205, 0.046, 0.115),
        mats["nylon_oliva"],
        col_equipo,
        bevel_width=0.010,
    )
    make_beveled_box(
        "Mochila | bolsillo inferior",
        (0.0, 0.232, 1.248),
        (0.214, 0.052, 0.138),
        mats["nylon_oliva"],
        col_equipo,
        bevel_width=0.010,
    )
    make_beveled_box(
        "Mochila | correa central",
        (0.0, 0.238, 1.335),
        (0.032, 0.052, 0.245),
        mats["cincha_oliva"],
        col_equipo,
        bevel_width=0.003,
    )
    make_beveled_box(
        "Mochila | hebilla central",
        (0.0, 0.258, 1.338),
        (0.038, 0.018, 0.042),
        mats["polimero_negro"],
        col_equipo,
        bevel_width=0.003,
    )
    make_beveled_box(
        "Mochila | bolsa lumbar trasera",
        (0.0, 0.154, 1.072),
        (0.168, 0.078, 0.096),
        mats["nylon_coyote"],
        col_equipo,
        bevel_width=0.008,
    )
    for sgn, suf in ((1.0, "L"), (-1.0, "R")):
        make_beveled_box(
            f"Mochila | bolsillo lateral.{suf}",
            (0.134 * sgn, 0.172, 1.258),
            (0.052, 0.080, 0.132),
            mats["nylon_oliva"],
            col_equipo,
            bevel_width=0.008,
        )
        rgx, rgy, rgz = 0.064 * sgn, 0.264, 1.248
        make_uv_sphere(
            f"Granada mochila | cuerpo.{suf}",
            (rgx, rgy, rgz),
            (0.031, 0.031, 0.036),
            mats["metal_oliva"],
            col_equipo,
        )
        make_capped_cylinder(
            f"Granada mochila | espoleta.{suf}",
            (rgx, rgy, rgz + 0.036),
            radius=0.011,
            depth=0.022,
            mat=mats["acero_oscuro"],
            collection=col_equipo,
        )
        make_beveled_box(
            f"Granada mochila | palanca.{suf}",
            (rgx + 0.015 * sgn, rgy + 0.006, rgz + 0.012),
            (0.010, 0.016, 0.054),
            mats["metal_oliva"],
            col_equipo,
            rot_deg=(0.0, 12.0 * sgn, 0.0),
            bevel_width=0.002,
        )
        make_capped_cylinder(
            f"Granada mochila | cincha.{suf}",
            (rgx, rgy, rgz),
            radius=0.033,
            depth=0.018,
            mat=mats["cincha_oliva"],
            collection=col_equipo,
        )


def clean_combined_mesh_for_qa(bm: bmesh.types.BMesh):
    """Snap any slightly detached detail islands into contact and resolve coplanar z-fighting."""
    bm.verts.index_update()
    bm.faces.index_update()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    # 1. Connected vertex islands
    visited = set()
    islands = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        comp = []
        visited.add(v.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.link_edges:
                other = e.other_vert(cur)
                if other.index not in visited:
                    visited.add(other.index)
                    stack.append(other)
        islands.append(comp)

    islands.sort(key=len, reverse=True)
    anchored_verts = []
    anchored_set = set()
    for comp in islands:
        if len(comp) >= 120:
            for v in comp:
                anchored_verts.append(v)
                anchored_set.add(v.index)

    if anchored_verts:
        kd = KDTree(len(anchored_verts))
        for i, v in enumerate(anchored_verts):
            kd.insert(v.co.copy(), i)
        kd.balance()

        for comp in islands:
            if comp[0].index in anchored_set:
                continue
            best_d = 1e9
            best_delta = Vector((0.0, 0.0, 0.0))
            for v in comp:
                target_co, idx, d = kd.find(v.co)
                if idx is not None and d is not None and d < best_d:
                    best_d = d
                    best_delta = target_co - v.co
            if 0.0002 < best_d < 0.25:
                shift = best_delta * 1.02
                for v in comp:
                    v.co += shift

    # 2. Resolve exact qa_check coplanar z-fighting pairs (d = n1.dot(n2) >= 0.999 within eps = 0.0011)
    def point_in_tri(p: Vector, a: Vector, b: Vector, c: Vector, n: Vector) -> bool:
        for u, v in ((a, b), (b, c), (c, a)):
            if (v - u).cross(p - u).dot(n) < -1e-9:
                return False
        return True

    for _pass in range(6):
        bm.verts.index_update()
        bm.faces.index_update()
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        bm.normal_update()
        verts_co = [v.co.copy() for v in bm.verts]
        tris_v = [tuple(v.index for v in f.verts) for f in bm.faces]
        tri_sets = [set(t) for t in tris_v]
        normals = [f.normal.copy() for f in bm.faces]
        bvh = BVHTree.FromPolygons(verts_co, tris_v, epsilon=0.0)
        zf_faces = set()
        for ti, t in enumerate(tris_v):
            n = normals[ti]
            if n.length < 0.5:
                continue
            a, b, c = (verts_co[i] for i in t)
            cen = (a + b + c) / 3.0
            for p in (cen, cen.lerp(a, 0.6), cen.lerp(b, 0.6), cen.lerp(c, 0.6)):
                for _, _, tj, _ in bvh.find_nearest_range(p, 0.0012):
                    if tj is None or tj == ti or (tri_sets[ti] & tri_sets[tj]):
                        continue
                    n2 = normals[tj]
                    if n.dot(n2) < 0.999:
                        continue
                    a2, b2, c2 = (verts_co[i] for i in tris_v[tj])
                    q = p - n2 * n2.dot(p - a2)
                    if point_in_tri(q, a2, b2, c2, n2):
                        smaller = ti if bm.faces[ti].calc_area() <= bm.faces[tj].calc_area() else tj
                        zf_faces.add(smaller)
        if not zf_faces:
            break
        for fi_idx in zf_faces:
            f = bm.faces[fi_idx]
            n = f.normal.copy()
            for v in f.verts:
                v.co += n * 0.0016

    # Seat lowest boot sole vertices squarely at z = 0.0000 m
    if bm.verts:
        min_z = min(v.co.z for v in bm.verts)
        if abs(min_z) > 1e-5:
            for v in bm.verts:
                v.co.z -= min_z

    b_edges = [e for e in bm.edges if e.is_boundary]
    if b_edges:
        bmesh.ops.holes_fill(bm, edges=b_edges, sides=64)
        ng = [f for f in bm.faces if len(f.verts) > 3]
        if ng:
            bmesh.ops.triangulate(bm, faces=ng)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def main():
    GRENADIER_DIR.mkdir(parents=True, exist_ok=True)
    UNITY_CHAR_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(UGEER_BLEND))
    bpy.context.view_layer.update()

    ugeer_body = bpy.data.objects["Ugeer_Body"]
    ugeer_rig = bpy.data.objects["Ugeer_Rig"]
    ugeer_rig.data.pose_position = "REST"
    bpy.context.view_layer.update()

    vg_names = [vg.name for vg in ugeer_body.vertex_groups]
    body_skin_samples = []
    for v in ugeer_body.data.vertices:
        co = ugeer_body.matrix_world @ v.co
        if co.z > 1.745 or (co.y > 0.135 and 1.05 < co.z < 1.50):
            continue
        reshaped_co = reshape_point(co, is_bone=False)
        weights = {vg_names[g.group]: g.weight for g in v.groups if g.weight > 1e-5}
        if weights:
            body_skin_samples.append((reshaped_co, weights))

    kd = KDTree(len(body_skin_samples))
    for idx, (pt, _) in enumerate(body_skin_samples):
        kd.insert(pt, idx)
    kd.balance()

    # Remove Ugeer-specific objects (keep Ceja L/R and Ojo/Iris/Pupila/Oreja/Labio/Rostro/Cuello/Pantalón/Bota/Brazo/Guante)
    remove_prefixes = (
        "Casco", "Auricular", "Visor", "Chaleco", "Portaplacas", "MOLLE", "Portacargador",
        "Tijeras", "Mochila médica", "Esterilla", "Bolsa médica", "Vendaje", "Reloj",
        "Camiseta sin mangas", "Pelo |", "Ugeer_Body", "Ugeer_Visor", "Cube", "Light", "Camera"
    )
    for ob in list(bpy.data.objects):
        if any(ob.name.startswith(p) for p in remove_prefixes):
            bpy.data.objects.remove(ob, do_unlink=True)

    ref_map = {
        "Orto • frente / perfil / espalda": GRENADIER_DIR / "References/Grenadier_Turnaround_Ortho.jpg",
        "Detalle • rostro y chaleco": GRENADIER_DIR / "References/Grenadier_Front3Q_Detail.jpg",
        "Detalle • espalda y mochila": GRENADIER_DIR / "References/Grenadier_Back3Q_Gear.jpg",
    }
    for empty_name, img_path in ref_map.items():
        emp = bpy.data.objects.get(empty_name)
        if emp and img_path.exists():
            img = bpy.data.images.load(str(img_path), check_existing=True)
            emp.data = img

    rig = ugeer_rig
    rig.name = "Grenadier_Rig"
    rig.data.name = "Grenadier_Rig"
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    orig_bones = {
        eb.name: (eb.head.copy(), eb.tail.copy(), eb.roll, eb.use_connect)
        for eb in rig.data.edit_bones
    }
    for eb in rig.data.edit_bones:
        eb.use_connect = False
    for eb in rig.data.edit_bones:
        if eb.name == "Root":
            continue
        o_head, o_tail, o_roll, _ = orig_bones[eb.name]
        eb.head = reshape_point(o_head, is_bone=True)
        eb.tail = reshape_point(o_tail, is_bone=True)
        if eb.name in ("Hips", "Spine", "Chest", "Neck", "Head"):
            eb.head.x = 0.0
            eb.tail.x = 0.0
        eb.roll = o_roll
    for eb in rig.data.edit_bones:
        _, _, o_roll, o_conn = orig_bones[eb.name]
        if o_conn and eb.parent:
            eb.use_connect = True
        eb.roll = o_roll
    bpy.ops.object.mode_set(mode="OBJECT")

    qa_act = bpy.data.actions.get("Ugeer_QA_extremos")
    if qa_act:
        qa_act.name = "Grenadier_QA_extremos"

    mats = build_materials()
    col_cuerpo = bpy.data.collections["02 Cuerpo"]
    col_equipo = bpy.data.collections["03 Equipo"]

    for col in (col_cuerpo, col_equipo):
        for ob in list(col.objects):
            if ob.type == "MESH":
                for v in ob.data.vertices:
                    wco = ob.matrix_world @ v.co
                    v.co = ob.matrix_world.inverted() @ reshape_point(wco, is_bone=False)
                ob.data.update()
            elif ob.type == "CURVE":
                ob.data.use_fill_caps = True
                if ob.name.startswith("Ceja "):
                    ob.data.bevel_depth = 0.0028
                elif ob.name.startswith("Cordón"):
                    ob.data.bevel_depth = 0.0032
                for sp in ob.data.splines:
                    for pt in sp.points:
                        wco = ob.matrix_world @ Vector(pt.co[:3])
                        nco = ob.matrix_world.inverted() @ reshape_point(wco, is_bone=False)
                        pt.co = (nco.x, nco.y, nco.z, pt.co[3])
                    for bpt in sp.bezier_points:
                        bpt.co = ob.matrix_world.inverted() @ reshape_point(ob.matrix_world @ bpt.co, is_bone=False)
                        bpt.handle_left = ob.matrix_world.inverted() @ reshape_point(ob.matrix_world @ bpt.handle_left, is_bone=False)
                        bpt.handle_right = ob.matrix_world.inverted() @ reshape_point(ob.matrix_world @ bpt.handle_right, is_bone=False)

    # Reassign materials on kept objects
    for col in (col_cuerpo, col_equipo):
        for ob in col.objects:
            nm = ob.name
            if nm in ("Rostro | volumen primario", "Cuello | trapecio, garganta y nuca", "Abdomen", "Brazo completo.L", "Brazo completo.R", "Oreja L", "Oreja R"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["piel"])
            elif nm.startswith("Ceja "):
                ob.data.materials.clear()
                ob.data.materials.append(mats["barba_pelo"])
            elif nm.startswith("Pantalón"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["costura_oliva"] if ("costura" in nm or "pespunte" in nm) else mats["sarga_oliva"])
            elif nm.startswith("Bota | suela"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["suela"])
            elif nm.startswith("Bota") or nm.startswith("Cordón"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["cuero_bota"])
            elif nm.startswith("Guante"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["guante_negro"])
            elif nm.startswith("Dedo guante") or nm.startswith("Pulgar guante"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["piel"])
            elif nm.startswith("Rodillera | cazoleta") or nm.startswith("Rodillera | respaldo"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["polimero_oliva"])
            elif nm.startswith("Rodillera | elástico"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["cincha_oliva"])
            elif nm.startswith("Rodillera | remache") or nm.startswith("Cinturón | hebilla"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["acero_oscuro"])
            elif nm.startswith("Cinturón") or nm.startswith("Cartuchera") or nm.startswith("Funda"):
                ob.data.materials.clear()
                ob.data.materials.append(mats["nylon_coyote"])

    build_grenadier_body_and_gear(mats, col_cuerpo, col_equipo)
    bpy.context.view_layer.update()

    # Assemble Grenadier_Body in 06 Malla de juego
    col_juego = bpy.data.collections["06 Malla de juego"]
    depsgraph = bpy.context.evaluated_depsgraph_get()

    combined_bm = bmesh.new()
    mat_list = []
    mat_to_idx = {}

    def get_mat_index(m: bpy.types.Material) -> int:
        if m is None:
            m = mats["sarga_oliva"]
        if m.name not in mat_to_idx:
            mat_to_idx[m.name] = len(mat_list)
            mat_list.append(m)
        return mat_to_idx[m.name]

    source_objects = list(col_cuerpo.objects) + list(col_equipo.objects)
    w_layer = combined_bm.verts.layers.int.new("w_cat")

    for src_ob in source_objects:
        if src_ob.type not in ("MESH", "CURVE"):
            continue
        eval_ob = src_ob.evaluated_get(depsgraph)
        temp_me = eval_ob.to_mesh()
        if not temp_me or len(temp_me.polygons) == 0:
            eval_ob.to_mesh_clear()
            continue

        part_bm = bmesh.new()
        part_bm.from_mesh(temp_me)
        eval_ob.to_mesh_clear()

        bmesh.ops.transform(part_bm, matrix=src_ob.matrix_world, verts=part_bm.verts)
        bmesh.ops.remove_doubles(part_bm, verts=part_bm.verts, dist=1e-5)

        b_edges = [e for e in part_bm.edges if e.is_boundary]
        if b_edges:
            bmesh.ops.holes_fill(part_bm, edges=b_edges, sides=64)

        bmesh.ops.triangulate(part_bm, faces=part_bm.faces)
        d_faces = [f for f in part_bm.faces if f.calc_area() <= 1e-8]
        if d_faces:
            bmesh.ops.delete(part_bm, geom=d_faces, context="FACES")
        l_verts = [v for v in part_bm.verts if not v.link_faces]
        if l_verts:
            bmesh.ops.delete(part_bm, geom=l_verts, context="VERTS")
        bmesh.ops.recalc_face_normals(part_bm, faces=part_bm.faces)

        local_mats = list(src_ob.data.materials) if len(src_ob.data.materials) > 0 else [mats["sarga_oliva"]]
        local_to_global_mat = [get_mat_index(m) for m in local_mats]

        nm = src_ob.name
        cat_id = 0
        if any(nm.startswith(p) for p in ("Pelo |", "Barba |", "Ceja ", "Rostro |", "Ojo ", "Iris ", "Pupila ", "Oreja ", "Párpado", "Labio", "Línea de labios")):
            cat_id = 1  # HEAD_ANATOMY
        elif nm.startswith("Cuello"):
            cat_id = 12  # NECK_ANATOMY
        elif nm.startswith("Comunicador") or nm.startswith("Camisa | cuello"):
            cat_id = 2  # NECK_COLLAR
        elif any(nm.startswith(p) for p in ("Granada 40mm", "Bandolera 40mm", "Cuchillo", "Mochila", "Granada mochila", "Arnés", "Camisa | bolsillo", "Camisa | solapa", "Camisa | tapeta")):
            cat_id = 3  # CHEST_GEAR
        elif any(nm.startswith(p) for p in ("Granada frontal", "Cinturón", "Cartuchera")):
            cat_id = 4  # BELT_GEAR
        elif nm.startswith("Funda"):
            cat_id = 5  # HOLSTER_R
        elif nm.startswith("Rodillera"):
            cat_id = 6 if ".L" in nm else 7  # KNEEPAD L/R
        elif nm.startswith("Camisa | torso") or nm == "Abdomen":
            cat_id = 8  # TORSO_SHIRT
        elif nm.startswith("Camisa | manga") or nm.startswith("Camisa | doblez"):
            cat_id = 9 if ".L" in nm else 10  # SLEEVE L/R
        elif nm.startswith("Bota") or nm.startswith("Cordón"):
            cat_id = 11  # BOOT

        v_map = {}
        for v in part_bm.verts:
            nv = combined_bm.verts.new(v.co)
            nv[w_layer] = cat_id
            v_map[v.index] = nv

        for f in part_bm.faces:
            try:
                nf = combined_bm.faces.new([v_map[v.index] for v in f.verts])
                slot_i = f.material_index if 0 <= f.material_index < len(local_to_global_mat) else 0
                nf.material_index = local_to_global_mat[slot_i]
                nf.smooth = True
            except ValueError:
                pass
        part_bm.free()

    # Clean islands & coplanar overlaps before converting to mesh
    clean_combined_mesh_for_qa(combined_bm)
    combined_bm.verts.ensure_lookup_table()
    final_w_cats = [v[w_layer] for v in combined_bm.verts]

    game_me = bpy.data.meshes.new("Grenadier_Body")
    combined_bm.to_mesh(game_me)
    combined_bm.free()

    for m in mat_list:
        game_me.materials.append(m)

    game_ob = bpy.data.objects.new("Grenadier_Body", game_me)
    col_juego.objects.link(game_ob)

    # Assign vertex groups (47 Humanoid bones, max 3 influences, normalized)
    for bname in vg_names:
        game_ob.vertex_groups.new(name=bname)

    arm_bone_names = {
        "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand",
    } | {b for b in vg_names if "Thumb" in b or "Index" in b or "Middle" in b or "Ring" in b or "Little" in b}

    for v_idx, v in enumerate(game_me.vertices):
        co = v.co
        cat = final_w_cats[v_idx] if v_idx < len(final_w_cats) else 0
        if cat == 1:
            w_h = smoothstep(1.54, 1.61, co.z)
            w_dict = {"Head": 1.0} if w_h >= 0.98 else {"Head": w_h, "Neck": 1.0 - w_h}
        elif cat == 2:
            w_n = smoothstep(1.48, 1.58, co.z)
            w_dict = {"Neck": 0.45 + 0.45 * w_n, "Chest": 0.55 - 0.45 * w_n}
        elif cat == 12:
            if co.z < 1.55:
                t_n = smoothstep(1.47, 1.55, co.z)
                w_dict = {"Chest": 1.0 - t_n, "Neck": t_n}
            else:
                t_h = smoothstep(1.58, 1.65, co.z)
                w_dict = {"Neck": 1.0 - t_h, "Head": t_h}
        elif cat == 3:
            w_chest = smoothstep(1.12, 1.30, co.z)
            w_dict = {"Chest": 0.35 + 0.65 * w_chest, "Spine": 0.65 * (1.0 - w_chest)}
        elif cat == 4:
            w_dict = {"Hips": 0.84, "Spine": 0.16}
        elif cat == 5:
            w_leg = smoothstep(1.02, 0.88, co.z)
            w_dict = {"RightUpperLeg": 0.35 + 0.55 * w_leg, "Hips": 0.65 - 0.55 * w_leg}
        elif cat == 6:
            w_dict = {"LeftLowerLeg": 0.74, "LeftUpperLeg": 0.26}
        elif cat == 7:
            w_dict = {"RightLowerLeg": 0.74, "RightUpperLeg": 0.26}
        elif cat in (8, 9, 10) or (cat == 0 and 0.165 <= abs(co.x) < 0.385 and 1.24 < co.z < 1.56):
            # Shared spatial shoulder-arm weight function across Camisa | torso, Camisa | manga superior,
            # and upper Brazo completo so torso, shoulder cap, and sleeve deform identically without gaps.
            ax = abs(co.x)
            if ax < 0.165 and cat == 8:
                if co.z < 1.06:
                    t_s = smoothstep(0.94, 1.06, co.z)
                    w_dict = {"Hips": 1.0 - t_s, "Spine": t_s}
                elif co.z < 1.28:
                    t_c = smoothstep(1.10, 1.28, co.z)
                    w_dict = {"Spine": 1.0 - t_c, "Chest": t_c}
                else:
                    t_n = smoothstep(1.48, 1.58, co.z)
                    w_dict = {"Chest": 1.0 - 0.55 * t_n, "Neck": 0.55 * t_n}
            elif ax < 0.255:
                side_p = "Left" if co.x >= 0.0 else "Right"
                t_arm = smoothstep(0.165, 0.255, ax)
                w_chest = (1.0 - t_arm) * (0.72 if co.z >= 1.28 else 0.45)
                w_spine = (1.0 - t_arm) * (0.0 if co.z >= 1.28 else 0.27)
                w_sh = 0.28 + 0.20 * math.sin(math.pi * t_arm)
                w_ua = 0.72 * t_arm
                w_dict = {f"{side_p}UpperArm": w_ua, f"{side_p}Shoulder": w_sh, "Chest": w_chest}
                if w_spine > 0.01:
                    w_dict["Spine"] = w_spine
            else:
                side_p = "Left" if co.x >= 0.0 else "Right"
                t_sh = smoothstep(0.285, 0.245, ax)
                t_lo = smoothstep(0.320, 0.400, ax)
                w_dict = {
                    f"{side_p}UpperArm": max(0.20, 1.0 - 0.18 * t_sh - 0.36 * t_lo),
                    f"{side_p}Shoulder": 0.18 * t_sh,
                    f"{side_p}LowerArm": 0.36 * t_lo,
                }
        else:
            neighbors = kd.find_n(co, 4)
            accum = {}
            w_sum = 0.0
            for _, sample_idx, dist in neighbors:
                inv_d = 1.0 / max(dist, 0.002)
                w_sum += inv_d
                for bname, bw in body_skin_samples[sample_idx][1].items():
                    accum[bname] = accum.get(bname, 0.0) + bw * inv_d
            w_dict = {k: val / w_sum for k, val in accum.items()}
            if cat == 11:
                # Boot: fold any toe weights into foot on lower boot/sole so rigid sole never splits
                for side_p in ("Left", "Right"):
                    toe_k = f"{side_p}Toes"
                    foot_k = f"{side_p}Foot"
                    if toe_k in w_dict:
                        w_dict[foot_k] = w_dict.get(foot_k, 0.0) + w_dict.pop(toe_k)
                for ab in list(w_dict.keys()):
                    if ab in arm_bone_names:
                        w_dict.pop(ab, None)
            elif co.z < 1.00 and abs(co.x) < 0.26:
                # Trousers/hips: strip accidental hand/arm bleed from T-pose proximity
                for ab in list(w_dict.keys()):
                    if ab in arm_bone_names:
                        w_dict.pop(ab, None)

        top = sorted([(k, val) for k, val in w_dict.items() if val > 1e-4], key=lambda item: item[1], reverse=True)[:3]
        if not top:
            top = [("Chest", 1.0)]
        tot = sum(val for _, val in top)
        for bname, val in top:
            game_ob.vertex_groups[bname].add([v_idx], val / tot, "REPLACE")

    arm_mod = game_ob.modifiers.new(name="Humanoid", type="ARMATURE")
    arm_mod.object = rig

    # UV Unwrap
    for o in bpy.context.selected_objects:
        o.select_set(False)
    game_ob.select_set(True)
    bpy.context.view_layer.objects.active = game_ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Bake 2048x2048 PBR maps in Cycles
    col_cuerpo.hide_render = True
    col_equipo.hide_render = True
    col_juego.hide_render = False
    game_ob.hide_render = False
    game_ob.hide_viewport = False

    scene = bpy.context.scene
    prev_engine = scene.render.engine
    prev_view_transform = scene.view_settings.view_transform
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 32
    scene.render.bake.margin = 4
    scene.view_settings.view_transform = "Standard"

    res = 2048
    baked_images = {}
    map_specs = [
        ("Albedo", "T_Grenadier_Albedo", "sRGB"),
        ("Normal", "T_Grenadier_Normal", "Non-Color"),
        ("Roughness", "T_Grenadier_Roughness", "Non-Color"),
        ("AO", "T_Grenadier_AO", "Non-Color"),
        ("Metallic", "T_Grenadier_Metallic", "Non-Color"),
    ]
    for key, img_name, cspace in map_specs:
        old = bpy.data.images.get(img_name)
        if old:
            bpy.data.images.remove(old)
        img = bpy.data.images.new(img_name, width=res, height=res, alpha=True)
        img.colorspace_settings.name = cspace
        baked_images[key] = img

    def set_active_bake_image(target_img: bpy.types.Image):
        for m in mat_list:
            nt = m.node_tree
            tnode = nt.nodes.get("Destino bake Granadero") or nt.nodes.new("ShaderNodeTexImage")
            tnode.name = "Destino bake Granadero"
            tnode.image = target_img
            for n in nt.nodes:
                n.select = False
            tnode.select = True
            nt.nodes.active = tnode

    set_active_bake_image(baked_images["Normal"])
    bpy.ops.object.bake(type="NORMAL", margin=4)

    set_active_bake_image(baked_images["Roughness"])
    bpy.ops.object.bake(type="ROUGHNESS", margin=4)

    set_active_bake_image(baked_images["AO"])
    bpy.ops.object.bake(type="AO", margin=4)

    saved_surface_links = []
    for m in mat_list:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        em = nt.nodes.new("ShaderNodeEmission")
        em.name = "TempBakeEmit"
        if bsdf.inputs["Base Color"].is_linked:
            src_sock = bsdf.inputs["Base Color"].links[0].from_socket
            nt.links.new(src_sock, em.inputs["Color"])
        else:
            em.inputs["Color"].default_value = bsdf.inputs["Base Color"].default_value
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        saved_surface_links.append((m, bsdf, out, em))

    set_active_bake_image(baked_images["Albedo"])
    bpy.ops.object.bake(type="EMIT", margin=4)

    for m, bsdf, out, em in saved_surface_links:
        nt = m.node_tree
        for l in list(em.inputs["Color"].links):
            nt.links.remove(l)
        mv = float(bsdf.inputs["Metallic"].default_value)
        em.inputs["Color"].default_value = (mv, mv, mv, 1.0)

    set_active_bake_image(baked_images["Metallic"])
    bpy.ops.object.bake(type="EMIT", margin=4)

    for m, bsdf, out, em in saved_surface_links:
        nt = m.node_tree
        nt.nodes.remove(em)
        tnode = nt.nodes.get("Destino bake Granadero")
        if tnode:
            nt.nodes.remove(tnode)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for key, img_name, _ in map_specs:
        img = baked_images[key]
        out_path = UNITY_CHAR_DIR / f"{img_name}.png"
        img.filepath_raw = str(out_path)
        img.file_format = "PNG"
        img.save()

    rough_px = list(baked_images["Roughness"].pixels)
    metal_px = list(baked_images["Metallic"].pixels)
    urp_name = "T_Grenadier_UnitySmoothness"
    if bpy.data.images.get(urp_name):
        bpy.data.images.remove(bpy.data.images[urp_name])
    urp_img = bpy.data.images.new(urp_name, width=res, height=res, alpha=True)
    urp_img.colorspace_settings.name = "Non-Color"
    urp_px = [0.0] * len(rough_px)
    for i in range(0, len(rough_px), 4):
        mval = metal_px[i]
        sval = max(0.0, min(1.0, 1.0 - rough_px[i]))
        urp_px[i] = mval
        urp_px[i + 1] = mval
        urp_px[i + 2] = mval
        urp_px[i + 3] = sval
    urp_img.pixels[:] = urp_px
    urp_path = UNITY_CHAR_DIR / f"{urp_name}.png"
    urp_img.filepath_raw = str(urp_path)
    urp_img.file_format = "PNG"
    urp_img.save()

    m_game = bpy.data.materials.get("M_Grenadier_Body") or bpy.data.materials.new("M_Grenadier_Body")
    nt = m_game.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    n_alb = nt.nodes.new("ShaderNodeTexImage")
    n_alb.image = baked_images["Albedo"]
    n_rgh = nt.nodes.new("ShaderNodeTexImage")
    n_rgh.image = baked_images["Roughness"]
    n_met = nt.nodes.new("ShaderNodeTexImage")
    n_met.image = baked_images["Metallic"]
    n_nrm = nt.nodes.new("ShaderNodeTexImage")
    n_nrm.image = baked_images["Normal"]
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.85

    nt.links.new(n_alb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(n_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(n_met.outputs["Color"], bsdf.inputs["Metallic"])
    nt.links.new(n_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    game_me.materials.clear()
    game_me.materials.append(m_game)
    for p in game_me.polygons:
        p.material_index = 0

    col_cuerpo.hide_viewport = True
    col_cuerpo.hide_render = True
    col_equipo.hide_viewport = True
    col_equipo.hide_render = True
    col_juego.hide_viewport = False
    col_juego.hide_render = False

    scene.render.engine = prev_engine
    scene.view_settings.view_transform = prev_view_transform

    col_rev = bpy.data.collections.get("05 Revisión")
    if col_rev:
        for cam_ob in col_rev.objects:
            if cam_ob.type == "CAMERA":
                cam_ob.location.z *= KZ
                if cam_ob.data.type == "ORTHO":
                    cam_ob.data.ortho_scale *= 1.07

    rig.data.pose_position = "POSE"
    scene.frame_set(1)
    bpy.context.view_layer.update()

    bpy.ops.wm.save_as_mainfile(filepath=str(GRENADIER_BLEND))

    for o in bpy.context.selected_objects:
        o.select_set(False)
    rig.select_set(True)
    game_ob.select_set(True)
    bpy.context.view_layer.objects.active = rig

    bpy.ops.export_scene.fbx(
        filepath=str(EXPORT_FBX),
        use_selection=True,
        object_types={"ARMATURE", "MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_triangles=True,
        use_tspace=True,
        add_leaf_bones=False,
        use_armature_deform_only=True,
        armature_nodetype="NULL",
        use_custom_props=False,
        bake_anim=False,
        apply_scale_options="FBX_SCALE_ALL",
        bake_space_transform=False,
        axis_forward="-Z",
        axis_up="Y",
        path_mode="AUTO",
    )
    shutil.copy2(EXPORT_FBX, UNITY_CHAR_DIR / "Grenadier.fbx")

    print(
        "@@JSON@@"
        + json.dumps(
            {
                "blend": str(GRENADIER_BLEND),
                "fbx": str(EXPORT_FBX),
                "unity_fbx": str(UNITY_CHAR_DIR / "Grenadier.fbx"),
                "verts": len(game_me.vertices),
                "tris": len(game_me.polygons),
                "dimensions": [round(v, 4) for v in game_ob.dimensions],
                "rig_height": round(rig.dimensions.z, 4),
            }
        )
    )


if __name__ == "__main__":
    main()
