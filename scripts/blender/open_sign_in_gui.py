"""Open a sign clip on a rig in the interactive Blender window.

Run with the Blender GUI, not -b:
  blender -P scripts/blender/open_sign_in_gui.py -- \
    --rig <rig.glb> --clip <sign.glb> [--action thank-you] [--frame 36] [--play]
"""

import argparse
import sys

import bpy
from mathutils import Euler, Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--rig", required=True)
    parser.add_argument("--clip", required=True)
    parser.add_argument("--action", default="thank-you")
    parser.add_argument("--frame", type=int, default=36)
    parser.add_argument("--play", action="store_true")
    return parser.parse_args(argv)


ARGS = parse_args()


def armatures():
    return {o.name for o in bpy.data.objects if o.type == "ARMATURE"}


def frame_view(area, meshes):
    points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    space = area.spaces[0]
    space.clip_start = 0.0001
    space.shading.type = "SOLID"
    space.overlay.show_bones = False
    rv3d = space.region_3d
    height = max(hi.z - lo.z, 0.001)
    rv3d.view_location = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + height * 0.8))
    rv3d.view_distance = height * 0.9
    rv3d.view_rotation = Euler((1.45, 0.0, 0.0)).to_quaternion()


def setup():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    before = armatures()
    bpy.ops.import_scene.gltf(filepath=ARGS.rig)
    rig_arm = bpy.data.objects[sorted(armatures() - before)[-1]]

    before = armatures()
    bpy.ops.import_scene.gltf(filepath=ARGS.clip)
    for name in armatures() - before:
        clip_obj = bpy.data.objects[name]
        for child in clip_obj.children_recursive:
            child.hide_set(True)
        clip_obj.hide_set(True)

    action = bpy.data.actions.get(ARGS.action)
    if action is None:
        print(f"GUI_FAIL no action named {ARGS.action}")
        return None
    rig_arm.animation_data_create()
    rig_arm.animation_data.action = action
    if action.slots:
        rig_arm.animation_data.action_slot = action.slots[0]

    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, int(action.frame_range[1])
    scene.frame_set(ARGS.frame)
    bpy.context.view_layer.objects.active = rig_arm
    rig_arm.select_set(True)

    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get()]
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type in ("DOPESHEET_EDITOR", "TIMELINE"):
            area.type = "DOPESHEET_EDITOR"
            area.spaces[0].ui_mode = "ACTION"
        elif area.type == "VIEW_3D":
            frame_view(area, meshes)

    print(f"GUI_OK rig={rig_arm.name} action={action.name} frame={scene.frame_current}")
    sys.stdout.flush()
    if ARGS.play:
        bpy.app.timers.register(play, first_interval=1.0)
    return None


def play():
    window = bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.screen.animation_play()
    return None


bpy.app.timers.register(setup, first_interval=2.0)
