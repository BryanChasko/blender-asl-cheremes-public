#!/usr/bin/env python3
"""
arm_torso_clearance.py — collision gate for ASL sign clips.

Measures elbow and upper-arm clearance vs torso, and fingertip-to-chin gap
at contact frames. Reports per-frame metrics and exits non-zero when
penetration is found or clearance is below threshold.

Usage:
    blender -b --python scripts/qa/arm_torso_clearance.py -- \
        --rig ~/code/chasko-labs/sumerian-hosts/fixtures/hosts/fiona/fiona.glb \
        --clip /tmp/sign-thank-you-fiona.glb \
        --sign thank-you \
        --out /tmp/clearance-report.json

Exit codes:
    0: All clearances pass thresholds
    1: Penetration detected (negative clearance)
    2: Clearance below threshold but no penetration
    3: Contact gap outside acceptable band

Thresholds (justification):
    - Elbow/upper-arm vs torso: 15mm minimum clearance
      (visible gap at rest, prevents mesh interpenetration in render)
    - Contact band (fingertip-chin): 0-15mm
      (ASL citation: fingertips touch or nearly touch chin)
    - Armpit/shoulder region excluded from clearance check
      (rest pose has small clearance there by design)
"""

import argparse
import json
import math
import os
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np


@dataclass
class FrameMetrics:
    frame: int
    upper_arm_clearance_mm: float
    forearm_clearance_mm: float
    fingertip_chin_gap_mm: float
    worst_clearance_mm: float
    worst_bone: str


@dataclass
class ClearanceReport:
    sign: str
    clip_path: str
    rig_path: str
    total_frames: int
    min_upper_arm_clearance_mm: float
    min_forearm_clearance_mm: float
    worst_frame: int
    worst_clearance_mm: float
    worst_bone: str
    contact_frame_gap_mm: float
    contact_frame: int
    passed: bool
    failure_reason: Optional[str]
    frames: List[Dict]
    

# Default radii in cm (measured from typical humanoid rigs)
DEFAULT_RADII_CM = {
    "upper_arm": 4.0,
    "forearm": 3.5,
    "hand": 2.5,
    "torso_spine": 12.0,
    "torso_chest": 14.0,
}

# Clearance threshold in mm
CLEARANCE_THRESHOLD_MM = 15.0

# Contact band (acceptable fingertip-to-chin gap) in mm
CONTACT_BAND_MM = (0.0, 15.0)


def build_torso_sections_from_bones(rig_obj) -> List[Tuple[np.ndarray, np.ndarray, float]]:
    """
    Build torso capsule sections from bone positions.
    
    Returns list of (start, end, radius) tuples in world space (cm).
    """
    # Bone names for torso
    TORSO_BONES = [
        ("char:def_c_hip", "char:def_c_spineA", 10.0),
        ("char:def_c_spineA", "char:def_c_spineB", 11.0),
        ("char:def_c_spineB", "char:def_c_spineC", 12.0),
        ("char:def_c_spineC", "char:def_c_spineD", 12.0),
        ("char:def_c_spineD", "char:def_c_neckA", 10.0),
    ]
    
    sections = []
    pose = rig_obj.pose
    
    for start_bone, end_bone, radius in TORSO_BONES:
        pb_start = pose.bones.get(start_bone)
        pb_end = pose.bones.get(end_bone)
        
        if pb_start and pb_end:
            # Get world positions
            start_pos = rig_obj.matrix_world @ pb_start.head
            end_pos = rig_obj.matrix_world @ pb_end.head
            
            # Convert to numpy and cm
            start_cm = np.array([start_pos.x * 100, start_pos.y * 100, start_pos.z * 100])
            end_cm = np.array([end_pos.x * 100, end_pos.y * 100, end_pos.z * 100])
            
            sections.append((start_cm, end_cm, radius))
    
    return sections


def get_bone_world_pos(rig_obj, bone_name: str) -> np.ndarray:
    """Get bone head position in world space (cm)."""
    pose = rig_obj.pose
    pb = pose.bones.get(bone_name)
    
    if pb is None:
        return None
    
    world_pos = rig_obj.matrix_world @ pb.head
    return np.array([world_pos.x * 100, world_pos.y * 100, world_pos.z * 100])


def get_fingertip_pos(rig_obj, side: str = "r") -> np.ndarray:
    """Get middle fingertip position in world space (cm)."""
    # Try middle finger C (tip) first, then index
    for finger in ["Mid", "Index"]:
        bone_name = f"char:def_{side}_fng{finger}C"
        pos = get_bone_world_pos(rig_obj, bone_name)
        if pos is not None:
            return pos
    return None


def get_chin_pos(rig_obj) -> np.ndarray:
    """Get chin position in world space (cm)."""
    return get_bone_world_pos(rig_obj, "char:def_c_chin")


def compute_clearance(
    arm_start: np.ndarray,
    arm_end: np.ndarray,
    arm_radius: float,
    torso_sections: List[Tuple[np.ndarray, np.ndarray, float]],
    exclude_regions: List[Tuple[np.ndarray, float]] = None
) -> Tuple[float, np.ndarray, np.ndarray]:
    """
    Compute minimum clearance between arm segment and torso.
    
    Returns (clearance_mm, point_on_arm, point_on_torso).
    """
    min_clearance = float('inf')
    closest_arm_pt = None
    closest_torso_pt = None
    
    for t_start, t_end, t_radius in torso_sections:
        # Vector math for capsule-capsule distance
        d1 = arm_end - arm_start
        d2 = t_end - t_start
        w0 = arm_start - t_start
        
        a = np.dot(d1, d1)
        b = np.dot(d1, d2)
        c = np.dot(d2, d2)
        d = np.dot(d1, w0)
        e = np.dot(d2, w0)
        
        denom = a * c - b * b
        
        if a < 1e-10 or c < 1e-10 or abs(denom) < 1e-10:
            # Degenerate case: use endpoint distances
            dist = min(
                np.linalg.norm(arm_start - t_start),
                np.linalg.norm(arm_start - t_end),
                np.linalg.norm(arm_end - t_start),
                np.linalg.norm(arm_end - t_end)
            )
            pa = arm_start
            pt = t_start
        else:
            s = (b * e - c * d) / denom
            t = (a * e - b * d) / denom
            
            s = max(0.0, min(1.0, s))
            t = max(0.0, min(1.0, t))
            
            pa = arm_start + s * d1
            pt = t_start + t * d2
            dist = np.linalg.norm(pa - pt)
        
        # Check exclusion regions
        if exclude_regions:
            skip = False
            for center, radius in exclude_regions:
                if np.linalg.norm(pa - center) < radius:
                    skip = True
                    break
            if skip:
                continue
        
        clearance = dist - arm_radius - t_radius
        clearance_mm = clearance * 10.0
        
        if clearance_mm < min_clearance:
            min_clearance = clearance_mm
            closest_arm_pt = pa
            closest_torso_pt = pt
    
    return min_clearance, closest_arm_pt, closest_torso_pt


def transfer_animation_to_rig(clip_armature, rig_obj):
    """Transfer animation from clip armature to main rig by bone name."""
    import bpy
    
    # Get the action from the clip
    if not clip_armature.animation_data or not clip_armature.animation_data.action:
        return None
    
    action = clip_armature.animation_data.action
    
    # Create new action for the rig
    new_action = bpy.data.actions.new(name=f"{action.name}_transferred")
    rig_obj.animation_data_create()
    rig_obj.animation_data.action = new_action
    
    # Copy fcurves by bone name matching
    for fcurve in action.fcurves:
        # Parse bone name from data path like 'pose.bones["char:def_r_shoulder"].rotation_euler'
        import re
        match = re.search(r'pose\.bones\["([^"]+)"\]', fcurve.data_path)
        if not match:
            continue
        bone_name = match.group(1)
        
        # Check if this bone exists in the target rig
        if bone_name not in rig_obj.pose.bones:
            continue
        
        # Create new fcurve
        new_fcurve = new_action.fcurves.new(
            data_path=fcurve.data_path,
            index=fcurve.array_index
        )
        
        # Copy keyframe points
        for kp in fcurve.keyframe_points:
            new_kp = new_fcurve.keyframe_points.insert(kp.co[0], kp.co[1])
            new_kp.interpolation = kp.interpolation
            new_kp.handle_left_type = kp.handle_left_type
            new_kp.handle_right_type = kp.handle_right_type
    
    return new_action


def get_pose_from_clip(clip_armature, rig_obj, frame):
    """
    Apply pose from clip armature to rig at given frame.
    Both armatures have matching bone names.
    """
    import bpy
    
    # Set scene frame to animate the clip armature
    bpy.context.scene.frame_set(frame)
    
    # Copy bone rotations from clip to rig
    for bone_name in rig_obj.pose.bones.keys():
        clip_bone = clip_armature.pose.bones.get(bone_name)
        rig_bone = rig_obj.pose.bones.get(bone_name)
        
        if clip_bone and rig_bone:
            rig_bone.rotation_mode = clip_bone.rotation_mode
            if clip_bone.rotation_mode == 'QUATERNION':
                rig_bone.rotation_quaternion = clip_bone.rotation_quaternion
            elif clip_bone.rotation_mode == 'AXIS_ANGLE':
                rig_bone.rotation_axis_angle = clip_bone.rotation_axis_angle
            else:
                rig_bone.rotation_euler = clip_bone.rotation_euler


def scan_clip_frames(
    rig_obj,
    clip_armature,
    start_frame: int,
    end_frame: int,
    torso_sections: List[Tuple[np.ndarray, np.ndarray, float]],
    radii: Dict[str, float],
    contact_frames: List[int]
) -> List[FrameMetrics]:
    """
    Scan all frames and compute clearance metrics.
    
    The clip_armature has the animation. We read arm positions from it
    and chin position from the rig (which has the same skeleton structure).
    """
    import bpy
    
    metrics = []
    
    for frame in range(start_frame, end_frame + 1):
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        
        # Get arm bone positions from clip armature (has animation)
        shoulder = get_bone_world_pos(clip_armature, "char:def_r_shoulder")
        elbow = get_bone_world_pos(clip_armature, "char:def_r_elbow")
        wrist = get_bone_world_pos(clip_armature, "char:def_r_wrist")
        fingertip = get_fingertip_pos(clip_armature, "r")
        # Chin position from rig (doesn't animate, same as clip)
        chin = get_chin_pos(rig_obj)
        
        if any(p is None for p in [shoulder, elbow, wrist]):
            continue
        
        # Armpit exclusion region (shoulder joint area)
        exclude_regions = [(shoulder, 8.0)]
        
        # Compute clearances
        ua_clear, _, _ = compute_clearance(
            shoulder, elbow, radii["upper_arm"],
            torso_sections, exclude_regions
        )
        fa_clear, _, _ = compute_clearance(
            elbow, wrist, radii["forearm"],
            torso_sections, exclude_regions
        )
        
        # Compute fingertip-chin gap
        chin_gap = float('inf')
        if fingertip is not None and chin is not None:
            chin_gap = np.linalg.norm(fingertip - chin) * 10.0 - 5.0  # -5mm for finger radius
        
        worst = min(ua_clear, fa_clear)
        worst_bone = "upper_arm" if ua_clear <= fa_clear else "forearm"
        
        metrics.append(FrameMetrics(
            frame=frame,
            upper_arm_clearance_mm=round(ua_clear, 2),
            forearm_clearance_mm=round(fa_clear, 2),
            fingertip_chin_gap_mm=round(chin_gap, 2) if chin_gap != float('inf') else None,
            worst_clearance_mm=round(worst, 2),
            worst_bone=worst_bone
        ))
    
    return metrics


def main():
    import bpy
    
    # Blender's argparse: find '--' and parse everything after it
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    
    parser = argparse.ArgumentParser(description="Arm-torso clearance gate")
    parser.add_argument("--rig", required=True, help="Path to rig GLB")
    parser.add_argument("--clip", required=True, help="Path to clip GLB")
    parser.add_argument("--sign", required=True, help="Sign name (for contact frames)")
    parser.add_argument("--out", help="Output JSON path")
    parser.add_argument("--threshold", type=float, default=CLEARANCE_THRESHOLD_MM,
                        help="Minimum clearance threshold in mm")
    parser.add_argument("--contact-min", type=float, default=CONTACT_BAND_MM[0],
                        help="Minimum contact gap in mm")
    parser.add_argument("--contact-max", type=float, default=CONTACT_BAND_MM[1],
                        help="Maximum contact gap in mm")
    
    args = parser.parse_args(argv)
    
    # Import the rig
    bpy.ops.import_scene.gltf(filepath=args.rig)
    rig_obj = None
    for obj in bpy.context.scene.objects:
        if obj.type == 'ARMATURE':
            rig_obj = obj
            break
    
    if rig_obj is None:
        print("ERROR: No armature found in rig")
        sys.exit(1)
    
    # Import the clip - this creates a separate armature with the animation
    bpy.ops.import_scene.gltf(filepath=args.clip)
    
    # Find the clip armature (the one with animation)
    clip_armature = None
    for obj in bpy.context.scene.objects:
        if obj.type == 'ARMATURE' and obj != rig_obj:
            if obj.animation_data and obj.animation_data.action:
                clip_armature = obj
                break
    
    if clip_armature is None:
        print("ERROR: No animated armature found in clip")
        sys.exit(1)
    
    print(f"Found clip armature: {clip_armature.name} with action: {clip_armature.animation_data.action.name}")
    
    # Set up scene
    scene = bpy.context.scene
    start_frame = int(scene.frame_start)
    end_frame = int(scene.frame_end)
    
    # Contact frames for THANK-YOU: f20 and f44 (start and end hold)
    CONTACT_FRAMES = {
        "thank-you": [20, 44],
    }
    contact_frames = CONTACT_FRAMES.get(args.sign, [])
    
    # Build torso sections from bone positions (use rig for torso ref)
    torso_sections = build_torso_sections_from_bones(rig_obj)
    
    if not torso_sections:
        print("ERROR: Could not build torso sections")
        sys.exit(1)
    
    print(f"Built {len(torso_sections)} torso sections")
    
    # Scan frames - read animated bones from clip_armature
    metrics = scan_clip_frames(
        rig_obj, clip_armature, start_frame, end_frame,
        torso_sections, DEFAULT_RADII_CM, contact_frames
    )
    
    print(f"Scanned {len(metrics)} frames")
    
    if not metrics:
        print("ERROR: No frames scanned successfully")
        sys.exit(1)
    
    # Find worst clearance
    ua_values = [m.upper_arm_clearance_mm for m in metrics if m.upper_arm_clearance_mm != float('inf')]
    fa_values = [m.forearm_clearance_mm for m in metrics if m.forearm_clearance_mm != float('inf')]
    
    min_ua = min(ua_values) if ua_values else float('inf')
    min_fa = min(fa_values) if fa_values else float('inf')
    
    # Filter out frames with all inf values
    valid_metrics = [m for m in metrics if m.worst_clearance_mm != float('inf')]
    if not valid_metrics:
        print("ERROR: No valid clearance measurements")
        sys.exit(1)
    
    worst_frame = min(valid_metrics, key=lambda m: m.worst_clearance_mm)
    
    # Find contact frame gap
    contact_gap = None
    for m in metrics:
        if m.frame in contact_frames and m.fingertip_chin_gap_mm is not None:
            if contact_gap is None or abs(m.fingertip_chin_gap_mm) < abs(contact_gap):
                contact_gap = m.fingertip_chin_gap_mm
    
    # Determine pass/fail
    passed = True
    failure_reason = None
    
    if worst_frame.worst_clearance_mm < 0:
        passed = False
        failure_reason = f"Penetration: {worst_frame.worst_clearance_mm:.1f}mm at frame {worst_frame.frame}"
    elif worst_frame.worst_clearance_mm < args.threshold:
        passed = False
        failure_reason = f"Clearance below threshold: {worst_frame.worst_clearance_mm:.1f}mm at frame {worst_frame.frame} (threshold: {args.threshold}mm)"
    
    if contact_gap is not None:
        if contact_gap < args.contact_min or contact_gap > args.contact_max:
            passed = False
            if failure_reason:
                failure_reason += f"; Contact gap out of band: {contact_gap:.1f}mm"
            else:
                failure_reason = f"Contact gap out of band: {contact_gap:.1f}mm (expected {args.contact_min}-{args.contact_max}mm)"
    
    # Build report
    report = ClearanceReport(
        sign=args.sign,
        clip_path=args.clip,
        rig_path=args.rig,
        total_frames=len(metrics),
        min_upper_arm_clearance_mm=round(min_ua, 2),
        min_forearm_clearance_mm=round(min_fa, 2),
        worst_frame=worst_frame.frame,
        worst_clearance_mm=worst_frame.worst_clearance_mm,
        worst_bone=worst_frame.worst_bone,
        contact_frame_gap_mm=round(contact_gap, 2) if contact_gap is not None else None,
        contact_frame=contact_frames[0] if contact_frames else None,
        passed=passed,
        failure_reason=failure_reason,
        frames=[asdict(m) for m in metrics]
    )
    
    # Output
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, 'w') as f:
            json.dump(asdict(report), f, indent=2)
        print(f"Report written to {args.out}")
    
    # Summary
    print(f"\n{'PASS' if passed else 'FAIL'}: {args.sign}")
    print(f"  Min upper-arm clearance: {min_ua:.1f}mm")
    print(f"  Min forearm clearance: {min_fa:.1f}mm")
    print(f"  Worst frame: {worst_frame.frame} ({worst_frame.worst_bone}, {worst_frame.worst_clearance_mm:.1f}mm)")
    if contact_gap is not None:
        print(f"  Contact gap: {contact_gap:.1f}mm")
    if failure_reason:
        print(f"  Failure: {failure_reason}")
    
    # Exit code
    if not passed:
        if worst_frame.worst_clearance_mm < 0:
            sys.exit(1)
        else:
            sys.exit(2)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
