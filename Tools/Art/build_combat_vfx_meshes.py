"""Build 3D combat VFX meshes in Blender 5.2.3 LTS for Linea de Ruptura.

Outputs:
  ArtSource/VFX/CombatVfxMeshes.blend
  Game/Assets/_Project/Art/VFX/Meshes/VFX_MuzzleFlash_Rifle.fbx
  Game/Assets/_Project/Art/VFX/Meshes/VFX_MuzzleFlash_Pistol.fbx
  Game/Assets/_Project/Art/VFX/Meshes/VFX_ShellCasing.fbx
  Game/Assets/_Project/Art/VFX/Meshes/VFX_SlashArc.fbx
  Game/Assets/_Project/Art/VFX/Meshes/VFX_ShockwaveRing.fbx

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P Tools/Art/build_combat_vfx_meshes.py
"""
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

REPO = Path(__file__).resolve().parents[2]
BLEND_OUT = REPO / "ArtSource" / "VFX" / "CombatVfxMeshes.blend"
FBX_DIR = REPO / "Game" / "Assets" / "_Project" / "Art" / "VFX" / "Meshes"
SKILLS_DIR = REPO / ".agents" / "skills"


def ensure_material(name, base_color=(1.0, 0.85, 0.55, 1.0), metallic=0.0, roughness=0.4):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def add_quad_fin(bm, uv_layer, length, half_width, rot_matrix, offset, mat_index=0, taper=0.82):
    """Add a 2-segment quad fin extending along +Z (which becomes Unity +Z after export alignment).
    Note: Blender Unity FBX preset maps Blender -Y to Unity +Z, so we build fins along -Y!
    V=0 at muzzle base (y=0), V=1 at flame tip (y=-length).
    """
    y0 = 0.0
    y1 = -length * 0.42
    y2 = -length
    w0 = half_width * 0.72
    w1 = half_width * 1.05
    w2 = half_width * taper

    pts = [
        Vector((-w0, y0, 0.0)), Vector((w0, y0, 0.0)),
        Vector((-w1, y1, 0.0)), Vector((w1, y1, 0.0)),
        Vector((-w2, y2, 0.0)), Vector((w2, y2, 0.0)),
    ]
    verts = [bm.verts.new((rot_matrix @ p) + offset) for p in pts]
    uvs = [(0.0, 0.0), (1.0, 0.0), (0.0, 0.42), (1.0, 0.42), (0.0, 1.0), (1.0, 1.0)]

    for r in range(2):
        i0, i1, i2, i3 = r * 2, r * 2 + 1, (r + 1) * 2 + 1, (r + 1) * 2
        f = bm.faces.new((verts[i0], verts[i1], verts[i2], verts[i3]))
        f.material_index = mat_index
        f.smooth = True
        for loop, idx in zip(f.loops, (i0, i1, i2, i3)):
            loop[uv_layer].uv = uvs[idx]


def add_crown_quad(bm, uv_layer, radius, y_offset, tilt_deg=0.0, mat_index=1):
    """Add a front-facing star rosette quad perpendicular to barrel (-Y)."""
    rot = Euler((math.radians(tilt_deg), 0.0, 0.0), "XYZ").to_matrix()
    pts = [
        Vector((-radius, 0.0, -radius)),
        Vector((radius, 0.0, -radius)),
        Vector((radius, 0.0, radius)),
        Vector((-radius, 0.0, radius)),
    ]
    offset = Vector((0.0, -y_offset, 0.0))
    verts = [bm.verts.new((rot @ p) + offset) for p in pts]
    f = bm.faces.new(verts)
    f.material_index = mat_index
    f.smooth = True
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv


def build_muzzle_flash(name, length, half_width, crown_radius, side_vents=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    mat_spear = ensure_material("M_VFX_MuzzleSpear", (1.0, 0.78, 0.35, 1.0))
    mat_crown = ensure_material("M_VFX_MuzzleCrown", (1.0, 0.92, 0.65, 1.0))
    obj.data.materials.append(mat_spear)
    obj.data.materials.append(mat_crown)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    # 3 crossed axial longitudinal flame fins (0, 60, 120 deg roll around barrel -Y axis)
    for deg in (0.0, 60.0, 120.0):
        rot = Euler((0.0, math.radians(deg), 0.0), "XYZ").to_matrix()
        add_quad_fin(bm, uv_layer, length, half_width, rot, Vector((0.0, -0.01, 0.0)), mat_index=0)

    # Dual lateral muzzle-brake compensator gas jets for rifle (angled roll avoids coplanar z-fighting with axial fins)
    if side_vents:
        for side in (-1.0, 1.0):
            yaw = math.radians(side * 68.0)
            for roll in (28.0, 118.0):
                rot = Euler((0.0, math.radians(roll), yaw), "XYZ").to_matrix()
                add_quad_fin(
                    bm, uv_layer,
                    length * 0.48, half_width * 0.72,
                    rot, Vector((side * 0.018, -0.045, 0.0)),
                    mat_index=0, taper=0.92
                )

    # Front crown starburst plane + slightly angled inner core plane for strong 3/4 visibility
    add_crown_quad(bm, uv_layer, crown_radius, 0.035, tilt_deg=0.0, mat_index=1)
    add_crown_quad(bm, uv_layer, crown_radius * 0.72, 0.095, tilt_deg=14.0, mat_index=1)

    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def build_shell_casing(name="VFX_ShellCasing"):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    mat = ensure_material("M_VFX_BrassCasing", (0.86, 0.68, 0.28, 1.0), metallic=0.92, roughness=0.25)
    obj.data.materials.append(mat)

    bm = bmesh.new()
    # Clean closed brass cartridge casing (slightly heroic for 3rd-person visibility: 3.2cm x 1.2cm)
    segs = 12
    profile = [
        (0.000, -0.016),
        (0.0062, -0.016),  # base rim
        (0.0062, -0.0135),
        (0.0052, -0.0120), # extractor groove
        (0.0058, -0.0100), # body start
        (0.0055,  0.0075), # shoulder start
        (0.0044,  0.0115), # neck
        (0.0044,  0.0160), # case mouth outer
        (0.000,   0.0135), # recessed inner center (zero back-to-back wall faces)
    ]
    rings = []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            ring = []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r0) == 1 and len(r1) == segs:
            for s in range(segs):
                s2 = (s + 1) % segs
                bm.faces.new((r0[0], r1[s2], r1[s]))
        elif len(r0) == segs and len(r1) == 1:
            for s in range(segs):
                s2 = (s + 1) % segs
                bm.faces.new((r0[s], r0[s2], r1[0]))
        elif len(r0) == segs and len(r1) == segs:
            for s in range(segs):
                s2 = (s + 1) % segs
                bm.faces.new((r0[s], r0[s2], r1[s2], r1[s]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.smooth = True
        if abs(f.normal.z) > 0.65:
            # Planar cap UVs so circular end caps never collapse to zero UV area
            for loop in f.loops:
                co = loop.vert.co
                loop[uv_layer].uv = (0.5 + co.x * 40.0, 0.5 + co.y * 40.0)
        else:
            # Unwrapped cylindrical UVs without seam wrap-around collapse
            angles = [math.atan2(lp.vert.co.y, lp.vert.co.x) for lp in f.loops]
            if max(angles) - min(angles) > math.pi:
                angles = [a + 2.0 * math.pi if a < 0.0 else a for a in angles]
            for loop, a in zip(f.loops, angles):
                u = a / (2.0 * math.pi)
                v = (loop.vert.co.z + 0.016) / 0.032
                loop[uv_layer].uv = (u, v)

    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def build_slash_arc(name="VFX_SlashArc"):
    """Sweeping 155-degree 3D crescent ribbon around origin for melee slashes."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    mat = ensure_material("M_VFX_SlashArc", (0.95, 0.2, 0.2, 1.0))
    obj.data.materials.append(mat)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    steps = 20
    arc_deg = 155.0
    start_deg = -77.5

    rows = []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(start_deg + arc_deg * t)
        # Centered facing -Y (Blender front = Unity +Z)
        dx = math.sin(ang)
        dy = -math.cos(ang)
        # Taper thickness cleanly at ends, boldest near leading edge (t ~ 0.72)
        bell = math.sin(math.pi * t) ** 0.55
        r_outer = 1.24 + 0.10 * math.sin(math.pi * t)
        r_inner = r_outer - (0.58 * bell + 0.06)
        r_mid = 0.5 * (r_inner + r_outer)
        # Slight upward curve at outer edge for dynamic 3D silhouette
        z_curve = 0.06 * math.sin(math.pi * t)

        v_in = bm.verts.new((dx * r_inner, dy * r_inner, -z_curve * 0.3))
        v_md = bm.verts.new((dx * r_mid, dy * r_mid, z_curve * 0.45))
        v_ou = bm.verts.new((dx * r_outer, dy * r_outer, z_curve))
        rows.append((v_in, v_md, v_ou, t))

    for i in range(steps):
        a0, a1, a2, t0 = rows[i]
        b0, b1, b2, t1 = rows[i + 1]
        for (p0, p1, q1, q0, v0, v1) in (
            (a0, b0, b1, a1, 0.0, 0.5),
            (a1, b1, b2, a2, 0.5, 1.0),
        ):
            f = bm.faces.new((p0, p1, q1, q0))
            f.smooth = True
            for loop, uv in zip(f.loops, ((t0, v0), (t1, v0), (t1, v1), (t0, v1))):
                loop[uv_layer].uv = uv

    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def build_shockwave_ring(name="VFX_ShockwaveRing"):
    """Unit-radius flared 3D ground shockwave dome-ring for gas-tank grenade explosions."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    mat = ensure_material("M_VFX_ShockwaveRing", (1.0, 0.72, 0.4, 1.0))
    obj.data.materials.append(mat)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 32
    # Cross-section (radius, height, v_coord): smooth flared pressure front skimming above ground
    cross = [
        (0.55, 0.03, 0.0),
        (0.76, 0.16, 0.35),
        (0.93, 0.24, 0.70),
        (1.00, 0.06, 1.0),
    ]
    rings = []
    for rad, z, v in cross:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new((rad * math.cos(a), rad * math.sin(a), z)))
        rings.append((ring, v))

    for r_i in range(len(rings) - 1):
        ring0, v0 = rings[r_i]
        ring1, v1 = rings[r_i + 1]
        for s in range(segs):
            s2 = (s + 1) % segs
            u0 = s / segs * 4.0
            u1 = (s + 1) / segs * 4.0
            f = bm.faces.new((ring0[s], ring0[s2], ring1[s2], ring1[s]))
            f.smooth = True
            for loop, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                loop[uv_layer].uv = uv

    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def export_unity_fbx(obj, out_path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for o in bpy.data.objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=str(out_path),
        use_selection=True,
        object_types={"MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_tspace=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        bake_space_transform=True,
        path_mode="AUTO",
    )


def main():
    clear_scene()
    objs = [
        build_muzzle_flash("VFX_MuzzleFlash_Rifle", length=0.68, half_width=0.145, crown_radius=0.185, side_vents=True),
        build_muzzle_flash("VFX_MuzzleFlash_Pistol", length=0.44, half_width=0.110, crown_radius=0.140, side_vents=False),
        build_shell_casing("VFX_ShellCasing"),
        build_slash_arc("VFX_SlashArc"),
        build_shockwave_ring("VFX_ShockwaveRing"),
    ]

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))

    # Run blender-asset-qa on every object
    sys.path.insert(0, str(SKILLS_DIR / "blender-asset-qa" / "scripts"))
    import qa_check

    for obj in objs:
        fbx_path = FBX_DIR / f"{obj.name}.fbx"
        export_unity_fbx(obj, fbx_path)
        size = fbx_path.stat().st_size
        tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        dims = tuple(round(x, 3) for x in obj.dimensions)
        qa = qa_check.run(objects=[obj.name], profile="game")
        print(f"EXPORT {obj.name}: tris={tris}, dims={dims}, fbx_bytes={size}, qa_pass={qa.get('pass')}, errors={qa.get('errors')}, warnings={qa.get('warnings')}")


if __name__ == "__main__":
    main()
