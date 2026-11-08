"""Convert the pinned CC0 glTF animation source to an editable Blender file and Unity FBX.

Run through blender-core/scripts/run_in_blender.py. No downloads or scene setup.
"""
from pathlib import Path
import json
import sys

import bpy

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ArtSource/ThirdParty/Quaternius"
DESTINATION = ROOT / "Game/Assets/ThirdParty/Quaternius"
KEEP = {
    "A_TPose", "Idle_Loop", "Walk_Loop", "Jog_Fwd_Loop", "Sprint_Loop",
    "Crouch_Idle_Loop", "Crouch_Fwd_Loop", "Jump_Start", "Jump_Loop", "Jump_Land",
    "Pistol_Idle_Loop", "Pistol_Aim_Neutral", "Pistol_Reload", "Pistol_Shoot",
    "Sword_Attack", "Sword_Idle", "Death01", "Interact", "PickUp_Table",
    "Fixing_Kneeling", "Hit_Chest", "Punch_Cross", "Punch_Jab", "Roll",
}


def main():
    if not bpy.app.background:
        raise RuntimeError("Run in a separate background Blender; preserve the user's open scene")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.scene.render.fps = 30
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.import_scene.gltf(filepath=str(SOURCE / "AnimationLibrary_Godot_Standard.gltf"))
    rigs = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    if len(rigs) != 1:
        raise RuntimeError(f"Expected one source rig, found {len(rigs)}")
    rig = rigs[0]
    rig.animation_data_clear()
    actions = []
    for action in list(bpy.data.actions):
        name = action.name.split("|")[-1]
        if name in KEEP:
            action.name = name
            action.use_fake_user = True
            actions.append(action)
        else:
            bpy.data.actions.remove(action)
    missing = KEEP - {a.name for a in actions}
    if missing:
        raise RuntimeError(f"Missing source actions: {sorted(missing)}")
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    rig.animation_data_create()
    rig.animation_data.action = next(a for a in actions if a.name == "A_TPose")
    rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "AnimationLibrary_Standard.blend"))
    sys.path.insert(0, str(ROOT / ".agents/skills/blender-export-pipelines/scripts"))
    import export_asset
    DESTINATION.mkdir(parents=True, exist_ok=True)
    result = export_asset.run(
        preset="unity_skeletal", objects=[rig.name] + [o.name for o in meshes],
        out=str(DESTINATION / "AnimationLibrary_Standard.fbx"),
        set=["bake_anim_use_all_actions=True", "use_armature_deform_only=False"],
    )
    result["actions"] = sorted(a.name for a in actions)
    result["blender"] = bpy.app.version_string
    print("@@JSON@@" + json.dumps(result))


if __name__ == "__main__":
    main()
