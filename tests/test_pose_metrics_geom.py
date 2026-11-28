import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "qa"))

import pose_metrics_geom as G  # noqa: E402


def square(z, half=0.1, n=8):
    pts = []
    for i in range(n + 1):
        s = -half + 2 * half * i / n
        pts += [(s, -half, z), (s, half, z), (-half, s, z), (half, s, z)]
    return pts


TORSO = [p for z in (1.00, 1.01, 1.02, 1.03) for p in square(z)]
SHOULDER = (0.5, 0.0, 1.5)


def test_hull_drops_interior_points():
    hull = G.convex_hull([(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 0.5)])
    assert sorted(hull) == [(0, 0), (0, 1), (1, 0), (1, 1)]


def test_signed_clearance_inside_is_negative():
    hull = G.convex_hull([(-1, -1), (1, -1), (1, 1), (-1, 1)])
    assert math.isclose(G.signed_clearance(hull, (0.0, 0.0)), -1.0)
    assert math.isclose(G.signed_clearance(hull, (0.5, 0.0)), -0.5)


def test_signed_clearance_outside_is_positive():
    hull = G.convex_hull([(-1, -1), (1, -1), (1, 1), (-1, 1)])
    assert math.isclose(G.signed_clearance(hull, (3.0, 0.0)), 2.0)


def test_degenerate_hull_returns_none():
    assert G.signed_clearance([(0, 0), (1, 1)], (0, 0)) is None


def test_arm_inside_torso_reports_penetration():
    clear, bone = G.min_arm_clearance(TORSO, [(0.05, 0.0, 1.015, "r_elbow")], SHOULDER)
    assert bone == "r_elbow"
    assert math.isclose(clear, -0.05, abs_tol=1e-9)


def test_arm_beside_torso_reports_clearance():
    clear, _ = G.min_arm_clearance(TORSO, [(0.13, 0.0, 1.015, "r_elbow")], SHOULDER)
    assert math.isclose(clear, 0.03, abs_tol=1e-9)


def test_worst_sample_wins():
    arm = [(0.13, 0.0, 1.015, "r_elbow"), (0.02, 0.0, 1.015, "r_forearm")]
    clear, bone = G.min_arm_clearance(TORSO, arm, SHOULDER)
    assert bone == "r_forearm"
    assert clear < 0


def test_armpit_samples_are_skipped():
    near_shoulder = (SHOULDER[0] - 0.05, 0.0, SHOULDER[2], "r_shoulder")
    assert G.min_arm_clearance(TORSO, [near_shoulder], SHOULDER) == (None, None)


def test_no_torso_at_arm_height():
    assert G.min_arm_clearance(TORSO, [(0.0, 0.0, 0.5, "r_wrist")], SHOULDER) == (None, None)


def test_dominant_group_strips_prefix():
    assert G.dominant_group({"char:def_r_elbow": 0.7, "char:def_r_wrist": 0.3}) == ("r_elbow", 0.7)
    assert G.dominant_group({}) == (None, 0.0)


def test_torso_mesh_filter():
    assert G.is_torso_mesh("char:torso_skin")
    assert G.is_torso_mesh("char:shirt")
    assert not G.is_torso_mesh("char:bead_necklace")
    assert not G.is_torso_mesh("char:hair_cards")


def test_angle_and_segment():
    assert math.isclose(G.angle_deg((1, 0, 0), (0, 1, 0)), 90.0)
    assert math.isclose(G.point_to_segment((0, 1, 0), (-1, 0, 0), (1, 0, 0)), 1.0)
    assert math.isclose(G.point_to_segment((3, 0, 0), (-1, 0, 0), (1, 0, 0)), 2.0)


def test_check_reports_each_limit():
    limits = {"a": (0, None), "b": (None, 10), "c": (1, 2)}
    assert G.check({"a": 5, "b": 3, "c": 1.5}, limits) == []
    fails = G.check({"a": -1, "b": 12, "c": None}, limits)
    assert len(fails) == 3
