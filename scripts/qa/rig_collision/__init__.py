"""
rig_collision — collision detection for ASL sign clips.

Public repo implementation written fresh, no private paths.
"""

from .geometry import (
    segment_closest_points,
    capsule_penetration,
    point_segment_distance,
    sample_segment_points,
)
from .detect import (
    CollisionEvent,
    torso_clearance,
    fingertip_contact_gap,
    frame_clearance_report,
)

__all__ = [
    "segment_closest_points",
    "capsule_penetration",
    "point_segment_distance",
    "sample_segment_points",
    "CollisionEvent",
    "torso_clearance",
    "fingertip_contact_gap",
    "frame_clearance_report",
]
