"""Export a relaxed rest-overlay clip: arms-down hold as a Babylon-ready GLB.

Keys the shared REST_POSE / RELAXED_HAND / HEAD_NECK constants from
render_host_shots.py as the f2..f72 hold with the f1 frame of the real
stand_idle clip as the f1 reference frame. Reuses key_pose and the
armature-only bake+export machinery from export_sign_clip.py — this
file only supplies the rest pose, the reference frame, and the layout.

Why f1 must be stand_idle f1, not bind: the engine layers this clip
with AnimationGroup.MakeAnimationAdditive(group, 0), which subtracts
the frame-0 pose, so the additive delta is (REST minus reference).
The clip layers over stand_idle at runtime, so the reference must be
the base it layers over. Bind (all zeros) sits ~12+ degrees off the
idle stance, so a bind reference leaves a permanent partial pull-down
(probed: shoulder z -1.114 overlay-ON vs -0.772 OFF). Sampling f1 from
stand_idle makes the delta exact: REST minus idle, full pull to rest.

Clip layout (72f @ 24fps):
  f1       stand_idle f1 reference (sampled per host gender from the
           real idle clip; bind zeros for any bone with no idle curve)
  f2..f72  rest hold (REST_POSE arms, RELAXED_HAND fingers, HEAD_NECK;
           keyed every frame, so the loop is seamless rest)

Usage:
  blender -b --factory-startup --python-exit-code 1 \
    -P scripts/blender/export_rest_clip.py -- \
    --host fiona --out assets/clips/adult_female/rest-arms-down.glb
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

import render_host_shots as rhs  # noqa: E402
from export_sign_clip import key_pose  # noqa: E402

FRAMES = 72

IDLE_CLIPS = {
    "fiona": "/home/bryanchasko/code/chasko-labs/work-fingerspell/"
             "fixtures/animations/adult_female/stand_idle.glb",
    "jay": "/home/bryanchasko/code/chasko-labs/work-fingerspell/"
           "fixtures/animations/adult_male/stand_idle.glb",
}

CORE_BONES = ("char:def_r_shoulder", "char:def_l_shoulder",
              "char:def_r_elbow", "char:def_l_elbow")


def default_idle(host):
    """stand_idle clip for a host (female default; jay is male)."""
    if host == "jay":
        return IDLE_CLIPS["jay"]
    return IDLE_CLIPS["fiona"]


def rest_bones():
    """Every bone the rest clip keys, in key_pose order."""
    bones = ["char:def_r_shoulder", "char:def_r_elbow",
             "char:def_r_wrist"]
    bones += [name for name, _ in
              rhs.hand_specs("r", rhs.RELAXED_HAND_R)]
    bones += ["char:def_l_shoulder", "char:def_l_elbow",
              "char:def_l_wrist"]
    bones += [name for name, _ in
              rhs.hand_specs("l", rhs.RELAXED_HAND_L)]
    bones.append("char:def_c_neckB")
    return bones


def sample_idle_f1(idle_glb, bone_names):
    """Read f1 euler values from the real stand_idle clip.

    Imports the idle glb headless via the glTF importer, evaluates
    frame 1, and returns {bone_name: (x, y, z)} XYZ eulers. Bones
    with no rotation curve in the idle clip (or missing from the
    rig) fall back to bind zeros.
    """
    import bpy
    before_objs = set(bpy.data.objects)
    before_actions = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=idle_glb)
    new_objs = [o for o in bpy.data.objects if o not in before_objs]
    arm = next((o for o in new_objs if o.type == "ARMATURE"), None)
    if arm is None:
        raise RuntimeError("no armature in %s" % idle_glb)
    curved = set()
    action = (arm.animation_data.action
              if arm.animation_data else None)
    if action is not None:
        for fc in rhs._all_fcurves(action):
            if "pose.bones[" in fc.data_path and \
                    "rotation" in fc.data_path:
                curved.add(fc.data_path.split('"')[1])
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    pose = {}
    for name in bone_names:
        pb = arm.pose.bones.get(name)
        if pb is None or name not in curved:
            pose[name] = (0.0, 0.0, 0.0)
            print("IDLE_FALLBACK %s (bind zero)" % name)
            continue
        if pb.rotation_mode == "QUATERNION":
            e = pb.rotation_quaternion.to_euler("XYZ")
        else:
            e = pb.rotation_euler
        pose[name] = (e.x, e.y, e.z)
    for obj in new_objs:
        bpy.data.objects.remove(obj, do_unlink=True)
    for action in [a for a in bpy.data.actions
                   if a not in before_actions]:
        bpy.data.actions.remove(action, do_unlink=True)
    print("IDLE_OK %d bones from %s" % (len(pose), idle_glb))
    for bone in CORE_BONES:
        print("IDLE_F1 %s=(%+.4f,%+.4f,%+.4f)" % ((bone,) + pose[bone]))
    return pose


def rest_arm(side):
    """{sh, el, wr} key_pose arm dict for one side of the rest hold.

    REST_POSE carries no l_wrist (bind zero); the right wrist is
    authored zero already.
    """
    return {"sh": rhs.REST_POSE["%s_shoulder" % side],
            "el": rhs.REST_POSE["%s_elbow" % side],
            "wr": rhs.REST_POSE.get("%s_wrist" % side, (0.0, 0.0, 0.0))}


def key_eulers(rig, frame, bone_rots):
    """Key explicit per-bone euler rotations (idle-sampled f1)."""
    import bpy
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for bone_name, rot in bone_rots.items():
        pb = rig.pose.bones.get(bone_name)
        if pb is None:
            continue
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = rot
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    bpy.ops.object.mode_set(mode="OBJECT")


def main():
    import bpy
    argv = sys.argv[sys.argv.index("--") + 1:]
    host = "fiona"
    out = "assets/clips/adult_female/rest-arms-down.glb"
    idle_from = None
    for i, arg in enumerate(argv):
        if arg == "--host" and i + 1 < len(argv):
            host = argv[i + 1]
        if arg == "--out" and i + 1 < len(argv):
            out = argv[i + 1]
        if arg == "--idle-from" and i + 1 < len(argv):
            idle_from = argv[i + 1]
    if idle_from is None:
        idle_from = default_idle(host)

    # Sample BEFORE load_host: load_host resets the scene.
    ref = sample_idle_f1(idle_from, rest_bones())

    rig = rhs.load_host(rhs.rig_glb(host))
    # Armature-only clip: drop meshes, keep bone names.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in list(bpy.data.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    action = bpy.data.actions.new("rest-arms-down")
    action.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = action

    neck = rhs.HEAD_NECK[1]
    arm_r = rest_arm("r")
    arm_l = rest_arm("l")
    # f1 is the additive reference: stand_idle f1, the pose the
    # engine composes the additive delta onto.
    key_eulers(rig, 1, ref)
    # f2..f72 is the seamless rest hold, keyed every frame.
    for frame in range(2, FRAMES + 1):
        key_pose(rig, frame, arm_r, rhs.RELAXED_HAND_R, neck,
                 left=(arm_l, rhs.RELAXED_HAND_L))

    for fc in rhs._all_fcurves(action):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"

    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, FRAMES
    scene.render.fps = 24

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out, export_format="GLB",
        export_animations=True, export_frame_range=True,
        export_force_sampling=True, export_nla_strips=False,
        export_anim_single_armature=True,
        export_materials="NONE", export_image_format="NONE")
    print("CLIP_OK %s action=%s" % (out, action.name))


if __name__ == "__main__":
    main()
