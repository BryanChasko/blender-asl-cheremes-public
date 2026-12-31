#!/usr/bin/env python3
"""verify_sign_clip_bake.py -- is the clip-baked sign clip faithful to SIGNS?

Imports the armature-only sign clip GLB (default: the vendored
fixtures/animations/adult_female/sign-thank-you.glb in the
sumerian-hosts checkout), evaluates the clip-baked rotation curves at the
layout frames from scripts/blender/export_sign_clip.py, and diffs them
against the citation values in render_host_shots.SIGNS / SIGNS_END.

Clip layout (72f @ 24fps):
  f1 bind-zeros | f12-20 chin hold (SIGNS start) | f20-44 arc |
  f44-52 end hold (SIGNS_END) | f52-72 return to bind-zeros

  rest-arms-down layout: f1 stand_idle reference (sampled from the
  real idle clip per host gender) | f2..f72 rest-arms-down hold
  (sampled at f1, f2, f36, f72).

Usage:
  blender -b --factory-startup --python-exit-code 1 \\
    -P scripts/qa/verify_sign_clip_bake.py -- [--clip <path>] [--sign thank-you]
"""

import argparse
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "blender"))

import render_host_shots as rhs  # noqa: E402
import export_sign_clip as esc  # noqa: E402
import export_rest_clip as erc  # noqa: E402
try:
    import sign_keys  # noqa: E402
except ImportError:
    # Public-fork fallback (issue #2): upstream sign_keys.py is not
    # ported -- its SIGN_KEYS/SIGN_LAYOUT carry per-sign pose timing
    # and poses stay untouched. This fork's exporter keys every sign
    # on the default 72f layout, so layout_for is that layout.
    class _DefaultSignKeys:
        DEFAULT_LAYOUT = {"start": 12, "start_hold": 20, "end": 44,
                          "end_hold": 52, "rest": 72}

        @classmethod
        def layout_for(cls, sign):
            return dict(cls.DEFAULT_LAYOUT)

    sign_keys = _DefaultSignKeys

BONES = ("char:def_r_shoulder", "char:def_r_elbow",
         "char:def_r_wrist", "char:def_c_neckB")

TOL_RAD = 0.02


def expected_idle_f1(idle_glb):
    """Expected bone eulers for the stand_idle reference frame.

    Samples f1 from the real idle clip — the same source the clip bake
    keys at f1 — so the check is exact by construction and any
    drift between clip bake and idle shows up in the worst maxd.
    Covers the arm/wrist/neck bones verify reads; finger joints
    are keyed identically from the same sample.
    """
    import bpy
    sampled = erc.sample_idle_f1(idle_glb, erc.rest_bones())
    return {bone: sampled[bone] for bone in
            ("char:def_r_shoulder", "char:def_r_elbow",
             "char:def_r_wrist", "char:def_l_shoulder",
             "char:def_l_elbow", "char:def_l_wrist",
             "char:def_c_neckB")}


def expected_rest():
    """Expected bone eulers for the rest-arms-down hold (f2..f72).

    Mirrors the rest_arm() pose in scripts/blender/export_rest_clip.py.
    """
    return {"char:def_r_shoulder": rhs.REST_POSE["r_shoulder"],
            "char:def_r_elbow": rhs.REST_POSE["r_elbow"],
            "char:def_r_wrist": rhs.REST_POSE["r_wrist"],
            "char:def_l_shoulder": rhs.REST_POSE["l_shoulder"],
            "char:def_l_elbow": rhs.REST_POSE["l_elbow"],
            "char:def_l_wrist": (0.0, 0.0, 0.0),
            "char:def_c_neckB": rhs.HEAD_NECK[1]}


def expected(sign, which, host="cristine", rest_override=None,
             idle_f1=None):
    if sign == "rest-arms-down":
        # f1 is the additive reference (stand_idle f1, sampled);
        # f2..f72 is the rest-arms-down hold.
        if which == 1:
            if idle_f1 is None:
                raise SystemExit("rest-arms-down f1 needs idle_f1: "
                                 "pass --idle-from")
            return idle_f1
        return expected_rest()
    # Upstream jay tables are not ported (this fork derives per-host
    # arms in SIGNS/SIGNS_END); the lookup stays lazy so non-jay
    # hosts never touch the missing attributes.
    tables = {}
    if hasattr(rhs, "SIGNS_JAY"):
        tables["jay"] = (rhs.SIGNS_JAY, rhs.SIGNS_END_JAY)
    starts, ends = tables.get(host, (rhs.SIGNS, rhs.SIGNS_END))
    start = starts[sign]
    end = ends[sign]
    neck_rest = rhs.HEAD_NECK[1]
    neck_nod = (0.16, 0.0, 0.10)
    # Bind-zeros frames key the bind pose (all zeros): the engine composes
    # the additive clip onto the host bind pose. Citation frames keep
    # the authored neck tilt.
    rest = {"char:def_r_shoulder": (0.0, 0.0, 0.0),
            "char:def_r_elbow": (0.0, 0.0, 0.0),
            "char:def_r_wrist": (0.0, 0.0, 0.0),
            "char:def_c_neckB": (0.0, 0.0, 0.0)}
    if "lsh" in start:
        # Bilateral signs key the left arm too; bind-zeros stay bind-zero.
        rest.update({"char:def_l_shoulder": (0.0, 0.0, 0.0),
                     "char:def_l_elbow": (0.0, 0.0, 0.0),
                     "char:def_l_wrist": (0.0, 0.0, 0.0)})
    s_arm = {"char:def_r_shoulder": start["sh"],
             "char:def_r_elbow": start["el"],
             "char:def_r_wrist": start["wr"],
             "char:def_c_neckB": neck_rest}
    e_arm = {"char:def_r_shoulder": end["sh"],
             "char:def_r_elbow": end["el"],
             "char:def_r_wrist": end["wr"],
             "char:def_c_neckB": neck_nod}
    for table, which_side in ((s_arm, start), (e_arm, end)):
        if "lsh" in which_side:
            table["char:def_l_shoulder"] = which_side["lsh"]
            table["char:def_l_elbow"] = which_side["lel"]
            table["char:def_l_wrist"] = which_side["lwr"]
    if "lsh" not in end and "lsh" in start:
        # one-hand signs with a keyed left carry the start left pose
        # through the move (mirrors export_sign_clip end_left fallback)
        e_arm["char:def_l_shoulder"] = start["lsh"]
        e_arm["char:def_l_elbow"] = start["lel"]
        e_arm["char:def_l_wrist"] = start["lwr"]
    if rest_override is not None:
        rest = dict(rest)
        rest.update(rest_override)
    table = {"rest": rest, "start": s_arm, "end": e_arm}
    lay = sign_keys.layout_for(sign)
    return {1: table["rest"], lay["start"]: table["start"],
            lay["start_hold"]: table["start"], lay["end"]: table["end"],
            lay["end_hold"]: table["end"], lay["rest"]: table["rest"]}[which]


def main(argv):
    ap = argparse.ArgumentParser()
    # ANIM_DIR env var overrides the default sibling site checkout.
    # The signs repo sits next to the site repo under ~/code/chasko-labs/.
    def _default_anim_dir():
        if "ANIM_DIR" in os.environ:
            return os.environ["ANIM_DIR"]
        from pathlib import Path
        here = Path(__file__).resolve()
        site_anims = here.parents[3] / "blender-asl-cheremes" / "fixtures" / "animations" / "adult_female"
        if site_anims.is_dir():
            return str(site_anims)
        raise RuntimeError(
            "ANIM_DIR not set and sibling site checkout not found. "
            "Set ANIM_DIR to an animation folder."
        )
    ap.add_argument("--clip", default=os.path.join(_default_anim_dir(), "sign-thank-you.glb"))
    ap.add_argument("--sign", default="thank-you")
    ap.add_argument("--host", default="cristine")
    ap.add_argument("--rest-from", default=None,
                    help="removed: bind-zeros frames must be bind zeros")
    ap.add_argument("--idle-from", default=None,
                    help="stand_idle clip the rest-arms-down f1 reference is "
                         "sampled from (default: per-host idle)")
    args = ap.parse_args(argv)

    if args.rest_from is not None:
        raise SystemExit("--rest-from was removed: bind-zeros frames must "
                         "be bind zeros, see export_sign_clip.py")
    rest_override = None
    idle_f1 = None
    import bpy

    if args.sign == "rest-arms-down":
        idle_glb = args.idle_from or erc.default_idle(args.host)
        print("IDLE_REF %s" % idle_glb)
        # Sample BEFORE read_factory_settings resets the scene
        # (sampling imports the idle clip, then cleans up).
        idle_f1 = expected_idle_f1(idle_glb)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=args.clip)
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    print("CLIP %s rigs=%d" % (args.clip, len(rigs)))
    if not rigs:
        print("BAKE_FAIL no armature in clip")
        return
    rig = rigs[0]
    print("RIG %s bones=%d" % (rig.name, len(rig.pose.bones)))
    action = rig.animation_data.action if rig.animation_data else None
    print("ACTION %s" % (action.name if action else None))
    if action is None:
        print("BAKE_FAIL no action in clip")
        return

    bones = list(BONES)
    # Same lazy jay lookup as expected(): this fork has no SIGNS_JAY.
    _tables = {}
    if hasattr(rhs, "SIGNS_JAY"):
        _tables["jay"] = (rhs.SIGNS_JAY, rhs.SIGNS_END_JAY)
    _starts = _tables.get(args.host, (rhs.SIGNS, rhs.SIGNS_END))[0]
    if args.sign == "rest-arms-down" or "lsh" in _starts[args.sign]:
        bones += ["char:def_l_shoulder", "char:def_l_elbow",
                  "char:def_l_wrist"]
    worst = 0.0
    if args.sign == "rest-arms-down":
        frames = (1, 2, 36, 72)
    else:
        lay = sign_keys.layout_for(args.sign)
        frames = (1, lay["start"], lay["start_hold"], lay["end"],
                  lay["end_hold"], lay["rest"])
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        for bone in bones:
            pb = rig.pose.bones.get(bone)
            if pb is None:
                print("BAKE_FAIL missing bone %s" % bone)
                continue
            e = pb.rotation_euler if pb.rotation_mode != "QUATERNION" \
                else pb.rotation_quaternion.to_euler("XYZ")
            got = (e.x, e.y, e.z)
            want = expected(args.sign, frame, args.host,
                            rest_override, idle_f1)[bone]
            d = max(abs(g - w) for g, w in zip(got, want))
            worst = max(worst, d)
            tag = "OK " if d <= TOL_RAD else "MISS"
            print("%s f%-3d %-22s got=(%+.3f,%+.3f,%+.3f) "
                  "want=(%+.3f,%+.3f,%+.3f) maxd=%.4f"
                  % (tag, frame, bone, got[0], got[1], got[2],
                     want[0], want[1], want[2], d))
    print("BAKE_%s worst=%.4f rad (tol %.3f)" %
          ("OK" if worst <= TOL_RAD else "FAIL", worst, TOL_RAD))


main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
