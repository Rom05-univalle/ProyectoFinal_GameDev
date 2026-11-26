"""
Build Fortnite-style all-fours downed idle and crawl Humanoid animation clips
on the Quaternius Rig in Blender 5.2.3 LTS.

Outputs:
  - ArtSource/Animations/DownedCrawl.blend (editable source)
  - Game/Assets/_Project/Animations/DownedCrawl.fbx (Unity Humanoid animation FBX)
  - Docs/Tests/Evidence/CAMPAIGN-ENV-01/Blender_DownedCrawl_QA.png (visual QA sheet)
"""
import math
import os
import bpy
from mathutils import Vector, Matrix, Quaternion, Euler

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC_BLEND = os.path.join(ROOT_DIR, "ArtSource", "ThirdParty", "Quaternius", "AnimationLibrary_Standard.blend")
OUT_BLEND = os.path.join(ROOT_DIR, "ArtSource", "Animations", "DownedCrawl.blend")
OUT_FBX = os.path.join(ROOT_DIR, "Game", "Assets", "_Project", "Animations", "DownedCrawl.fbx")
OUT_QA_DIR = os.path.join(ROOT_DIR, "Docs", "Tests", "Evidence", "CAMPAIGN-ENV-01")


def aim_bone_world(rig, bone_name, target_dir, pole_hint):
    """Orient pose bone's local +Y along target_dir (world) with local +Z near pole_hint."""
    pb = rig.pose.bones[bone_name]
    bpy.context.view_layer.update()
    mw = rig.matrix_world @ pb.matrix
    head = mw.translation.copy()
    scale = mw.to_scale()

    y_axis = target_dir.normalized()
    # Orthogonalize pole_hint against y_axis to form z_axis
    z_proj = pole_hint - y_axis * pole_hint.dot(y_axis)
    if z_proj.length < 1e-5:
        z_proj = Vector((0.0, 0.0, 1.0)) - y_axis * y_axis.z
        if z_proj.length < 1e-5:
            z_proj = Vector((1.0, 0.0, 0.0))
    z_axis = z_proj.normalized()
    x_axis = y_axis.cross(z_axis).normalized()
    z_axis = x_axis.cross(y_axis).normalized()

    rot_mat = Matrix((
        (x_axis.x, y_axis.x, z_axis.x, 0.0),
        (x_axis.y, y_axis.y, z_axis.y, 0.0),
        (x_axis.z, y_axis.z, z_axis.z, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    ))
    new_world = Matrix.Translation(head) @ rot_mat @ Matrix.Diagonal((scale.x, scale.y, scale.z, 1.0))
    pb.matrix = rig.matrix_world.inverted() @ new_world
    bpy.context.view_layer.update()


def solve_two_bone_ik(root_pos, target_pos, pole_dir, len1, len2):
    """Return exact world joint position for a 2-bone chain."""
    delta = target_pos - root_pos
    dist = max(1e-4, min(delta.length, (len1 + len2) * 0.996))
    dir_n = delta.normalized()
    cos_a = max(-1.0, min(1.0, (len1 * len1 + dist * dist - len2 * len2) / (2.0 * len1 * dist)))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))

    bend = pole_dir - dir_n * pole_dir.dot(dir_n)
    if bend.length < 1e-5:
        bend = Vector((0.0, 1.0, 0.0))
    bend.normalize()

    mid = root_pos + dir_n * (len1 * cos_a) + bend * (len1 * sin_a)
    end = root_pos + dir_n * dist
    return mid, end


def bone_world_head(rig, name):
    return (rig.matrix_world @ rig.pose.bones[name].matrix).translation.copy()


def bone_rest_len(rig, name):
    b = rig.data.bones[name]
    return (b.tail_local - b.head_local).length


def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()


def pose_all_fours(rig, hip_pos, hip_pitch_deg, hip_roll_deg, hip_yaw_deg,
                   chest_pitch_deg, head_up_deg,
                   hand_l, hand_r, knee_l, knee_r, foot_l, foot_r):
    """
    Pose the Quaternius Rig cleanly on all fours (facing -Y in Blender space).
    """
    reset_pose(rig)

    # 1. Position and orient DEF-hips in world space.
    # At rest, DEF-hips head=(0, 0.05, 0.917), y_axis roughly +Z, z_axis roughly -Y (forward).
    # Rotate hips forward around +X (negative X rotates +Z toward -Y in right-handed Blender coords? Check!)
    # Cross(+X, +Z) = -Y, so positive rotation around +X moves +Y -> +Z and +Z -> -Y!
    # Wait: R_x(+theta) * (0,0,1) = (0, -sin(theta), cos(theta)) -> YES! +X rotation tilts +Z toward -Y (forward)!
    pb_hips = rig.pose.bones["DEF-hips"]
    rest_hips = rig.data.bones["DEF-hips"]
    rest_rot = rest_hips.matrix_local.to_quaternion()
    q_pitch = Quaternion(Vector((1.0, 0.0, 0.0)), math.radians(hip_pitch_deg))
    q_yaw = Quaternion(Vector((0.0, 0.0, 1.0)), math.radians(hip_yaw_deg))
    q_roll = Quaternion(Vector((0.0, -1.0, 0.0)), math.radians(hip_roll_deg))
    hips_world_q = q_yaw @ q_roll @ q_pitch @ rest_rot
    pb_hips.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(hip_pos) @ hips_world_q.to_matrix().to_4x4())
    bpy.context.view_layer.update()

    # 2. Spine & Chest: gentle arch/horizontal bridge from hips to shoulders
    # Rotate spine segments slightly backward (-X) so chest stays level/slightly lifted over hands
    for sname, deg in [
        ("DEF-spine.001", chest_pitch_deg * 0.25),
        ("DEF-spine.002", chest_pitch_deg * 0.35),
        ("DEF-spine.003", chest_pitch_deg * 0.40),
    ]:
        pb = rig.pose.bones[sname]
        pb.rotation_quaternion = Quaternion(Vector((1.0, 0.0, 0.0)), math.radians(deg))
    bpy.context.view_layer.update()

    # 3. Neck & Head: in rest pose, bone +Y = up (crown) and bone +Z = face front (-Y)
    aim_bone_world(rig, "DEF-neck", Vector((0.0, -0.45, 0.89)), Vector((0.0, -1.0, 0.0)))
    rad = math.radians(head_up_deg)
    crown_dir = Vector((0.0, -math.sin(rad), math.cos(rad)))
    aim_bone_world(rig, "DEF-head", crown_dir, Vector((0.0, -1.0, 0.0)))

    # 4. Shoulders: keep natural width so deltoids bridge torso to arms cleanly (rest +Z = +Z up)
    for side, sgn in [("L", 1.0), ("R", -1.0)]:
        aim_bone_world(rig, f"DEF-shoulder.{side}",
                       Vector((sgn * 0.94, -0.15, -0.18)),
                       Vector((0.0, 0.0, 1.0)))

    # 5. Arms (2-bone IK to hands planted flat PALMS-DOWN on floor Z ~ 0.03)
    # In rest pose: upper_arm/forearm +Z = front inner elbow crease; hand +Z = thumb side!
    for side, sgn, hand_target in [("L", 1.0, hand_l), ("R", -1.0, hand_r)]:
        u_name = f"DEF-upper_arm.{side}"
        f_name = f"DEF-forearm.{side}"
        h_name = f"DEF-hand.{side}"
        sh_pos = bone_world_head(rig, u_name)
        l1 = bone_rest_len(rig, u_name)
        l2 = bone_rest_len(rig, f_name)
        # Elbows bend gently BACK (+Y) and slightly OUT (sgn * X)
        pole = Vector((sgn * 0.18, 0.98, 0.0))
        elbow, wrist = solve_two_bone_ik(sh_pos, hand_target, pole, l1, l2)
        # Inner elbow crease (+Z) faces forward (-Y) so elbows flex naturally backward
        aim_bone_world(rig, u_name, elbow - sh_pos, Vector((-sgn * 0.15, -1.0, 0.0)))
        aim_bone_world(rig, f_name, wrist - elbow, Vector((-sgn * 0.15, -1.0, 0.0)))
        # Hand flat PALM-DOWN: fingers (+Y) point forward (-Y), thumb (+Z) points INWARD (-sgn * X)!
        aim_bone_world(rig, h_name, Vector((sgn * 0.08, -0.99, -0.02)), Vector((-sgn, 0.0, 0.0)))

    # 6. Legs (knees planted on floor Z ~ 0.06, shins trailing back +Y, toes touching ground)
    for side, sgn, knee_target, foot_target in [("L", 1.0, knee_l, foot_l), ("R", -1.0, knee_r, foot_r)]:
        t_name = f"DEF-thigh.{side}"
        s_name = f"DEF-shin.{side}"
        ft_name = f"DEF-foot.{side}"
        toe_name = f"DEF-toe.{side}"

        hip_j = bone_world_head(rig, t_name)
        # Aim thigh directly from hip joint to knee target on floor (shin pole points forward -Y)
        aim_bone_world(rig, t_name, knee_target - hip_j, Vector((0.0, -1.0, 0.1)))
        knee_actual = bone_world_head(rig, s_name)
        # Aim shin from knee back toward foot target along floor
        aim_bone_world(rig, s_name, foot_target - knee_actual, Vector((0.0, 0.0, -1.0)))
        # Point foot slightly down/back so toes rest cleanly on floor
        aim_bone_world(rig, ft_name, Vector((0.0, 0.35, -0.94)), Vector((0.0, -1.0, 0.0)))
        aim_bone_world(rig, toe_name, Vector((0.0, -0.95, -0.30)), Vector((0.0, 0.0, 1.0)))


def key_all_bones(rig, frame):
    bpy.context.scene.frame_set(frame)
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        if pb.name in ("root", "DEF-hips"):
            pb.keyframe_insert("location", frame=frame)


def build_action_idle(rig):
    act = bpy.data.actions.new(name="Downed_AllFours_Idle")
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots) == 0:
        slot = act.slots.new(id_type='OBJECT', name=rig.name)
        rig.animation_data.action_slot = slot

    total = 60  # 2.0 s @ 30 fps
    for f in range(1, total + 2, 5):
        t = ((f - 1) % total) / float(total)
        breath = math.sin(t * 2.0 * math.pi)
        sway = math.sin(t * 2.0 * math.pi + 0.6)

        hip_pos = Vector((0.015 * sway, 0.24, 0.50 + 0.014 * breath))
        hand_l = Vector((0.18, -0.33, 0.03))
        hand_r = Vector((-0.18, -0.31, 0.03))
        knee_l = Vector((0.12, 0.18, 0.065))
        knee_r = Vector((-0.12, 0.20, 0.065))
        foot_l = Vector((0.13, 0.58, 0.08))
        foot_r = Vector((-0.13, 0.60, 0.08))

        bpy.context.scene.frame_set(f)
        pose_all_fours(
            rig,
            hip_pos=hip_pos,
            hip_pitch_deg=82.0 - 1.8 * breath,
            hip_roll_deg=2.2 * sway,
            hip_yaw_deg=1.5 * sway,
            chest_pitch_deg=-6.0 - 2.2 * breath,
            head_up_deg=26.0 + 3.0 * breath,
            hand_l=hand_l, hand_r=hand_r,
            knee_l=knee_l, knee_r=knee_r,
            foot_l=foot_l, foot_r=foot_r,
        )
        key_all_bones(rig, f)
    return act, 1, total


def build_action_crawl(rig):
    act = bpy.data.actions.new(name="Downed_AllFours_Crawl")
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots) == 0:
        slot = act.slots.new(id_type='OBJECT', name=rig.name)
        rig.animation_data.action_slot = slot

    total = 40  # 1.33 s @ 30 fps
    # Diagonal gait: phase A = Left Hand + Right Knee swing; phase B = Right Hand + Left Knee swing
    for f in range(1, total + 2, 2):
        t = ((f - 1) % total) / float(total)
        ang = t * 2.0 * math.pi

        # Smooth stride (-Y is forward, +Y is back)
        lh_stride = math.sin(ang)
        rh_stride = -lh_stride
        lk_stride = -math.sin(ang - 0.25)
        rk_stride = -lk_stride

        # Lift foot/hand only during forward swing (when derivative of stride is positive -> moving toward -Y)
        lh_lift = max(0.0, math.cos(ang)) ** 1.3 * 0.095
        rh_lift = max(0.0, -math.cos(ang)) ** 1.3 * 0.095
        lk_lift = max(0.0, -math.cos(ang - 0.25)) ** 1.4 * 0.045
        rk_lift = max(0.0, math.cos(ang - 0.25)) ** 1.4 * 0.045

        hip_sway = math.sin(ang) * 0.042
        hip_bob = math.cos(2.0 * ang) * 0.018
        hip_pos = Vector((hip_sway, 0.23, 0.51 + hip_bob))

        hand_l = Vector((0.18, -0.33 - 0.16 * lh_stride, 0.03 + lh_lift))
        hand_r = Vector((-0.18, -0.33 - 0.16 * rh_stride, 0.03 + rh_lift))
        knee_l = Vector((0.125, 0.18 - 0.13 * lk_stride, 0.065 + lk_lift))
        knee_r = Vector((-0.125, 0.18 - 0.13 * rk_stride, 0.065 + rk_lift))
        foot_l = Vector((0.135, 0.58 - 0.11 * lk_stride, 0.08 + lk_lift * 0.5))
        foot_r = Vector((-0.135, 0.58 - 0.11 * rk_stride, 0.08 + rk_lift * 0.5))

        bpy.context.scene.frame_set(f)
        pose_all_fours(
            rig,
            hip_pos=hip_pos,
            hip_pitch_deg=81.0,
            hip_roll_deg=5.5 * math.sin(ang),
            hip_yaw_deg=-7.5 * math.sin(ang),
            chest_pitch_deg=-7.0,
            head_up_deg=22.0,
            hand_l=hand_l, hand_r=hand_r,
            knee_l=knee_l, knee_r=knee_r,
            foot_l=foot_l, foot_r=foot_r,
        )
        key_all_bones(rig, f)
    return act, 1, total


def push_nla(rig, act, start, end, name):
    ad = rig.animation_data
    track = ad.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, start, act)
    strip.action_frame_start = start
    strip.action_frame_end = end
    if hasattr(act, "slots") and len(act.slots) > 0:
        strip.action_slot = act.slots[0]
    track.mute = False


def render_qa_sheet(rig, act_idle, act_crawl):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.render.image_settings.file_format = 'PNG'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'

    # Ensure ground reference plane at Z=0 so contact is visually obvious
    bpy.ops.mesh.primitive_plane_add(size=4.0, location=(0.0, 0.0, 0.0))
    plane = bpy.context.active_object
    plane.name = "_QA_Floor"

    cam_data = bpy.data.cameras.new("_QA_Cam")
    cam_obj = bpy.data.objects.new("_QA_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 3/4 side-front angle showing full body from head to toes clearly
    cam_obj.location = Vector((1.95, -1.55, 0.95))
    direction = Vector((0.0, 0.02, 0.36)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    os.makedirs(OUT_QA_DIR, exist_ok=True)
    # Render Idle frame 15
    rig.animation_data.action = act_idle
    if hasattr(act_idle, "slots") and len(act_idle.slots) > 0:
        rig.animation_data.action_slot = act_idle.slots[0]
    scene.frame_set(15)
    scene.render.filepath = os.path.join(OUT_QA_DIR, "Blender_DownedIdle_QA.png")
    bpy.ops.render.render(write_still=True)

    # Render Crawl mid-stride frame 11
    rig.animation_data.action = act_crawl
    if hasattr(act_crawl, "slots") and len(act_crawl.slots) > 0:
        rig.animation_data.action_slot = act_crawl.slots[0]
    scene.frame_set(11)
    scene.render.filepath = os.path.join(OUT_QA_DIR, "Blender_DownedCrawl_QA.png")
    bpy.ops.render.render(write_still=True)

    # Clean up temporary QA camera & floor before saving/exporting
    bpy.data.objects.remove(plane, do_unlink=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


def main():
    bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)

    # Remove unrelated helper objects (keep ONLY Rig + Mannequin)
    for obj in list(bpy.data.objects):
        if obj.name not in ("Rig", "Mannequin"):
            bpy.data.objects.remove(obj, do_unlink=True)

    rig = bpy.data.objects["Rig"]
    rig.animation_data_clear()
    for act in list(bpy.data.actions):
        bpy.data.actions.remove(act, do_unlink=True)

    bpy.context.scene.render.fps = 30
    act_idle, s1, e1 = build_action_idle(rig)
    act_crawl, s2, e2 = build_action_crawl(rig)

    # Visual QA renders BEFORE export
    render_qa_sheet(rig, act_idle, act_crawl)

    # Push both actions onto NLA tracks so FBX exports both cleanly
    rig.animation_data.action = None
    push_nla(rig, act_idle, s1, e1, "Downed_AllFours_Idle")
    push_nla(rig, act_crawl, s2, e2, "Downed_AllFours_Crawl")

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    os.makedirs(os.path.dirname(OUT_FBX), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.data.objects["Mannequin"].select_set(True)
    bpy.context.view_layer.objects.active = rig

    bpy.ops.export_scene.fbx(
        filepath=OUT_FBX,
        use_selection=True,
        object_types={'ARMATURE', 'MESH'},
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True,
        axis_forward='-Z',
        axis_up='Y',
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=True,
        bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True,
        bake_anim_step=1.0,
        bake_anim_simplify_factor=0.2,
    )
    print(f"OK: Saved {OUT_BLEND} and exported {OUT_FBX} ({os.path.getsize(OUT_FBX)} bytes)")


if __name__ == "__main__":
    main()
