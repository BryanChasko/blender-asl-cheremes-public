"""Pure geometry for sign pose metrics. No bpy import, so pytest runs it.

The torso test works on horizontal cross-sections: torso vertices are
binned by height, each bin becomes a convex outline in the floor plane,
and an arm vertex at that height is inside the torso when it falls
inside the outline. Convex outlines slightly overfill concave regions
such as the small of the back, so a reported clearance is a lower bound.
"""
import math

ARM_BONES_R = (
    "r_shoulder", "r_shoulderMid", "r_shoulderMid1", "r_elbow",
    "r_forearm", "r_forearm1", "r_wrist",
)
TORSO_BONES = (
    "c_hip", "c_spineA", "c_spineB", "c_spineC", "c_spineD",
    "l_clav", "r_clav", "c_neckA",
)
# Meshes that are never part of the torso volume.
NON_TORSO_MESH_KEYS = (
    "head", "mouth", "eye", "hair", "earring", "necklace", "cap", "brow",
    "lash", "shoe", "feet", "ankle", "calves", "legs", "pants",
)


def is_torso_mesh(name):
    lowered = name.lower()
    return not any(key in lowered for key in NON_TORSO_MESH_KEYS)


def dominant_group(weights):
    """weights: {group_name: weight}. Returns (name, weight) with the
    highest weight and the 'char:def_' prefix stripped, or (None, 0.0)."""
    if not weights:
        return None, 0.0
    name, weight = max(weights.items(), key=lambda item: item[1])
    return name.replace("char:def_", ""), weight


def convex_hull(points):
    """Monotone chain hull of 2D points, counter-clockwise."""
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def signed_clearance(hull, q):
    """Distance from q to the hull outline: positive outside, negative
    inside (the penetration depth). None when the hull is degenerate."""
    n = len(hull)
    if n < 3:
        return None
    inside = True
    nearest = float("inf")
    for i in range(n):
        a, b = hull[i], hull[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        length = math.hypot(ex, ey) or 1e-12
        if (ex * (q[1] - a[1]) - ey * (q[0] - a[0])) / length < 0:
            inside = False
        t = ((q[0] - a[0]) * ex + (q[1] - a[1]) * ey) / (length * length)
        t = max(0.0, min(1.0, t))
        nearest = min(nearest, math.hypot(q[0] - (a[0] + t * ex), q[1] - (a[1] + t * ey)))
    return -nearest if inside else nearest


def min_arm_clearance(torso_points, arm_points, shoulder, bin_m=0.01, shoulder_skip_m=0.09):
    """torso_points: [(x, y, z)]; arm_points: [(x, y, z, bone)].
    Arm vertices within shoulder_skip_m of the shoulder joint are skipped
    (the armpit always touches the torso). Returns (clearance_m, bone),
    or (None, None) when no arm vertex shares a height with the torso."""
    bins = {}
    for x, y, z in torso_points:
        bins.setdefault(int(math.floor(z / bin_m)), []).append((x, y))
    hulls = {}
    best, worst_bone = None, None
    for x, y, z, bone in arm_points:
        if math.dist((x, y, z), shoulder) < shoulder_skip_m:
            continue
        key = int(math.floor(z / bin_m))
        if key not in hulls:
            ring = bins.get(key - 1, []) + bins.get(key, []) + bins.get(key + 1, [])
            hulls[key] = convex_hull(ring)
        clearance = signed_clearance(hulls[key], (x, y))
        if clearance is None:
            continue
        if best is None or clearance < best:
            best, worst_bone = clearance, bone
    return best, worst_bone


def angle_deg(u, v):
    dot = sum(a * b for a, b in zip(u, v))
    nu = math.sqrt(sum(a * a for a in u))
    nv = math.sqrt(sum(b * b for b in v))
    if nu == 0 or nv == 0:
        return 0.0
    return math.degrees(math.acos(max(-1.0, min(1.0, dot / (nu * nv)))))


def point_to_segment(p, a, b):
    ab = [bb - aa for aa, bb in zip(a, b)]
    ap = [pp - aa for aa, pp in zip(a, p)]
    denom = sum(c * c for c in ab) or 1e-12
    t = max(0.0, min(1.0, sum(x * y for x, y in zip(ap, ab)) / denom))
    closest = [aa + t * c for aa, c in zip(a, ab)]
    return math.dist(p, closest)


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def check(metrics, limits):
    """metrics and limits are dicts; returns a list of failure strings."""
    failures = []
    for key, (lo, hi) in limits.items():
        value = metrics.get(key)
        if value is None:
            failures.append("%s missing" % key)
        elif lo is not None and value < lo:
            failures.append("%s=%.1f below %.1f" % (key, value, lo))
        elif hi is not None and value > hi:
            failures.append("%s=%.1f above %.1f" % (key, value, hi))
    return failures
