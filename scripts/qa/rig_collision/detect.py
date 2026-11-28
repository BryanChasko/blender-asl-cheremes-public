"""
detect — per-frame collision event detection.

Pure geometry, no bpy imports. All positions in centimeters.
"""

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
import numpy as np

from .geometry import capsule_penetration, segment_closest_points, sample_segment_points


@dataclass
class CollisionEvent:
    segment: str
    depth_mm: float
    frame: int
    point_arm: np.ndarray
    point_torso: np.ndarray


def torso_clearance(
    arm_start: np.ndarray,
    arm_end: np.ndarray,
    arm_radius_cm: float,
    torso_sections: List[Tuple[np.ndarray, np.ndarray, float]],
    exclude_regions: Optional[List[Tuple[np.ndarray, float]]] = None
) -> Tuple[float, np.ndarray, np.ndarray, Optional[str]]:
    """
    Compute minimum clearance between an arm segment and torso sections.
    
    Args:
        arm_start, arm_end: arm segment endpoints (cm)
        arm_radius_cm: arm capsule radius (cm)
        torso_sections: list of (start, end, radius) tuples for torso capsules
        exclude_regions: optional list of (center, radius) spheres to exclude
            (e.g., armpit region where rest pose has small clearance)
    
    Returns:
        (min_clearance_mm, point_on_arm, point_on_torso, section_name)
        Negative clearance means penetration.
    """
    best = (1e9, None, None, None)
    
    for i, (t0, t1, tr) in enumerate(torso_sections):
        overlap, pa, pt = capsule_penetration(
            arm_start, arm_end, arm_radius_cm,
            t0, t1, tr
        )
        clearance_cm = -overlap
        clearance_mm = clearance_cm * 10.0
        
        if exclude_regions:
            skip = False
            for center, radius in exclude_regions:
                if np.linalg.norm(pa - center) < radius:
                    skip = True
                    break
            if skip:
                continue
        
        if clearance_mm < best[0]:
            best = (clearance_mm, pa, pt, f"torso_{i}")
    
    return best


def fingertip_contact_gap(
    fingertip: np.ndarray,
    contact_target: np.ndarray,
    contact_radius_cm: float = 0.5
) -> float:
    """
    Compute gap between fingertip and contact target (e.g., chin/lips).
    
    Returns gap in mm. Negative means penetration.
    """
    dist = np.linalg.norm(fingertip - contact_target)
    gap_cm = dist - contact_radius_cm
    return gap_cm * 10.0


def frame_clearance_report(
    shoulder: np.ndarray,
    elbow: np.ndarray,
    wrist: np.ndarray,
    fingertip: np.ndarray,
    chin: np.ndarray,
    torso_sections: List[Tuple[np.ndarray, np.ndarray, float]],
    radii_cm: Dict[str, float],
    exclude_regions: Optional[List[Tuple[np.ndarray, float]]] = None,
    contact_band_mm: Tuple[float, float] = (0.0, 15.0)
) -> Dict:
    """
    Generate clearance report for one frame.
    
    Returns dict with:
        upper_arm_clearance_mm: min clearance for upper arm
        forearm_clearance_mm: min clearance for forearm
        fingertip_chin_gap_mm: gap at contact
        events: list of CollisionEvent
    """
    events = []
    
    upper_arm_r = radii_cm.get("upper_arm", 4.0)
    forearm_r = radii_cm.get("forearm", 3.0)
    hand_r = radii_cm.get("hand", 2.5)
    
    ua_cl, ua_pt, ua_tt, ua_sec = torso_clearance(
        shoulder, elbow, upper_arm_r, torso_sections, exclude_regions
    )
    fa_cl, fa_pt, fa_tt, fa_sec = torso_clearance(
        elbow, wrist, forearm_r, torso_sections, exclude_regions
    )
    
    contact_gap = fingertip_contact_gap(fingertip, chin)
    
    min_upper_arm = ua_cl
    min_forearm = fa_cl
    
    return {
        "upper_arm_clearance_mm": min_upper_arm,
        "forearm_clearance_mm": min_forearm,
        "fingertip_chin_gap_mm": contact_gap,
        "worst_clearance_mm": min(min_upper_arm, min_forearm),
    }
