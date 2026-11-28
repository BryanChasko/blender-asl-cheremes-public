"""Measure a sign's authored poses on the deformed rig mesh.

Run with Blender in the background, from the repo root:

  blender -b --factory-startup --python-exit-code 1 \
    -P scripts/qa/sign_pose_metrics.py -- --sign thank-you --host fiona

It poses the rig the way export_sign_clip.py keys it (bind, start,
end, bind), samples the rise, the movement and the return, and prints
one METRIC line per sample plus a SUMMARY line. Metrics:

  arm_clear_mm   right upper arm and forearm skin vs the torso
                 cross-sections; negative means the arm is inside
  contact_mm     index and middle fingertip skin to the head surface
                 near the chin, at the start pose
  palm_in        palm normal toward the face at the start (1 = facing)
  palm_up_end    palm normal vertical component at the end (-1 = down)
  spread_deg     angle between the index and pinky directions
  thumb_mm       thumb tip distance from the index finger line

With --gate it exits 1 when a limit fails. Limits are flags so each
sign can set its own; the defaults fit chin-contact signs like
THANK-YOU.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "blender"))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import pose_metrics_geom as G  # noqa: E402
import render_host_shots as R  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--sign", default="thank-you")
    ap.add_argument("--host", default="fiona")
    ap.add_argument("--steps", type=int, default=6, help="samples per transition")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--min-clear-mm", type=float, default=8.0)
    ap.add_argument("--contact-max-mm", type=float, default=15.0)
    ap.add_argument("--contact-min-mm", type=float, default=-2.0)
    ap.add_argument("--max-spread-deg", type=float, default=6.0)
    ap.add_argument("--max-thumb-mm", type=float, default=20.0)
    ap.add_argument("--json", help="write samples and summary here")
    return ap.parse_args(argv)


ARGS = parse_args()


class Rig:
    def __init__(self, host):
        self.obj = R.load_host(R.rig_glb(host))
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.parent == self.obj]
        by_name = {o.name: o for o in meshes}
        self.skin = by_name.get("char:torso_skin") or by_name["char:arms"]
        self.head = by_name["char:head"]
        self.torso_meshes = [o for o in meshes if G.is_torso_mesh(o.name)]
        self.dominant = {}
        for obj in set(self.torso_meshes + [self.skin, self.head]):
            groups = obj.vertex_groups
            self.dominant[obj.name] = [
                G.dominant_group({groups[g.group].name: g.weight for g in v.groups})
                for v in obj.data.vertices
            ]

    def evaluated_verts(self, obj):
        dg = bpy.context.evaluated_depsgraph_get()
        ev = obj.evaluated_get(dg)
        mesh = ev.to_mesh()
        mw = obj.matrix_world
        verts = [mw @ v.co for v in mesh.vertices]
        polys = [tuple(p.vertices) for p in mesh.polygons]
        ev.to_mesh_clear()
        return verts, polys

    def joint(self, bone):
        return self.obj.matrix_world @ self.obj.pose.bones["char:def_" + bone].head

    def pose(self, arm, hand):
        hand = {f: tuple(tuple(j) if isinstance(j, list) else j for j in joints) for f, joints in hand.items()}
        specs = R.hand_specs("l", R.RELAXED_HAND_L) + R.hand_specs("r", hand)
        specs += [
            ("char:def_r_shoulder", tuple(arm["sh"])),
            ("char:def_r_elbow", tuple(arm["el"])),
            ("char:def_r_wrist", tuple(arm["wr"])),
            ("char:def_l_shoulder", R.NONDOM_SHOULDER),
            ("char:def_l_elbow", R.NONDOM_ELBOW),
            R.HEAD_NECK,
        ]
        for pb in self.obj.pose.bones:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (0, 0, 0)
        R.pose_bones(self.obj, specs)

    def measure(self, contact=False):
        out = {}
        torso = []
        for obj in self.torso_meshes:
            verts, _ = self.evaluated_verts(obj)
            dom = self.dominant[obj.name]
            torso += [tuple(v) for i, v in enumerate(verts) if dom[i][0] in G.TORSO_BONES and dom[i][1] >= 0.6]
        skin, _ = self.evaluated_verts(self.skin)
        dom = self.dominant[self.skin.name]
        arm = [(v.x, v.y, v.z, dom[i][0]) for i, v in enumerate(skin)
               if dom[i][0] in G.ARM_BONES_R and dom[i][1] >= 0.6]
        clear, bone = G.min_arm_clearance(torso, arm, tuple(self.joint("r_shoulder")))
        out["arm_clear_mm"] = None if clear is None else round(clear * 1000, 1)
        out["worst_bone"] = bone
        if contact:
            hv, hp = self.evaluated_verts(self.head)
            bvh = BVHTree.FromPolygons(hv, hp)
            chin = self.joint("c_chin")
            gap = None
            for i, v in enumerate(skin):
                if dom[i][0] in ("r_fngIndexC", "r_fngMidC") and dom[i][1] > 0.5:
                    loc, nrm, _, dist = bvh.find_nearest(v)
                    if loc is None or (loc - chin).length > 0.05:
                        continue
                    signed = dist if (v - loc).dot(nrm) >= 0 else -dist
                    gap = signed if gap is None else min(gap, signed)
            out["contact_mm"] = None if gap is None else round(gap * 1000, 1)
        palm_n = (self.obj.matrix_world.to_3x3() @ self.obj.pose.bones["char:def_r_fngMidA"].matrix.to_3x3()).col[0]
        palm_n = -palm_n.normalized()
        mid = self.joint("r_fngMidA")
        out["palm_in"] = round(palm_n.dot((self.joint("c_neckB") - mid).normalized()), 2)
        out["palm_up"] = round(palm_n.z, 2)

        def fdir(f):
            return tuple(self.joint("r_fng%sC" % f) - self.joint("r_fng%sA" % f))

        out["spread_deg"] = round(G.angle_deg(fdir("Index"), fdir("Pinky")), 1)
        out["thumb_mm"] = round(1000 * G.point_to_segment(
            tuple(self.joint("r_fngThumbC")), tuple(self.joint("r_fngIndexA")), tuple(self.joint("r_fngIndexC"))), 1)
        return out


def main():
    starts, ends = R.tables_for_host() if hasattr(R, "tables_for_host") else (R.SIGNS, R.SIGNS_END)
    start, end = starts[ARGS.sign], ends[ARGS.sign]
    shapes = R._load_handshapes()
    hand = shapes[start["hand"]]
    bind = {"sh": (0, 0, 0), "el": (0, 0, 0), "wr": (0, 0, 0)}
    legs = (("rise", bind, start), ("move", start, end), ("return", end, bind))
    rig = Rig(ARGS.host)
    samples = []
    for leg, a, b in legs:
        for k in range(ARGS.steps + 1):
            t = k / ARGS.steps
            arm = {j: G.lerp(a[j], b[j], t) for j in ("sh", "el", "wr")}
            rig.pose(arm, hand)
            m = rig.measure(contact=(leg == "move" and k == 0))
            m.update({"leg": leg, "t": round(t, 2)})
            samples.append(m)
            print("METRIC", json.dumps(m))
    clears = [s["arm_clear_mm"] for s in samples if s["arm_clear_mm"] is not None]
    start_s = next(s for s in samples if s["leg"] == "move" and s["t"] == 0)
    end_s = next(s for s in samples if s["leg"] == "move" and s["t"] == 1)
    summary = {
        "sign": ARGS.sign, "host": ARGS.host,
        "min_arm_clear_mm": min(clears) if clears else None,
        "contact_mm": start_s.get("contact_mm"),
        "palm_in": start_s["palm_in"], "palm_up_end": end_s["palm_up"],
        "spread_deg": start_s["spread_deg"], "thumb_mm": start_s["thumb_mm"],
    }
    failures = G.check(summary, {
        "min_arm_clear_mm": (ARGS.min_clear_mm, None),
        "contact_mm": (ARGS.contact_min_mm, ARGS.contact_max_mm),
        "spread_deg": (None, ARGS.max_spread_deg),
        "thumb_mm": (None, ARGS.max_thumb_mm),
    })
    summary["result"] = "FAIL" if failures else "PASS"
    summary["failures"] = failures
    print("SUMMARY", json.dumps(summary))
    if ARGS.json:
        with open(ARGS.json, "w") as fh:
            json.dump({"summary": summary, "samples": samples}, fh, indent=1)
    sys.exit(1 if (ARGS.gate and failures) else 0)


main()
