"""
geometry — core geometric primitives for capsule collision detection.

All functions operate on 3D vectors represented as numpy arrays.
Distances are in centimeters. Written fresh for the public repo
with no private code paths.
"""

from typing import Tuple
import numpy as np
import math


def segment_closest_points(
    p1: np.ndarray, p2: np.ndarray,
    q1: np.ndarray, q2: np.ndarray
) -> Tuple[np.ndarray, np.ndarray, float]:
    """
    Find the closest points between two line segments.
    
    Given segment AB (p1 to p2) and segment CD (q1 to q2), find points
    P on AB and Q on CD that minimize |P - Q|.
    
    Returns (P, Q, distance).
    
    Algorithm: closest point on two line segments (Ericson, Real-Time Collision Detection).
    """
    d1 = p2 - p1
    d2 = q2 - q1
    w0 = p1 - q1
    
    a = np.dot(d1, d1)
    b = np.dot(d1, d2)
    c = np.dot(d2, d2)
    d = np.dot(d1, w0)
    e = np.dot(d2, w0)
    
    denom = a * c - b * b
    
    if a < 1e-10 and c < 1e-10:
        return p1.copy(), q1.copy(), np.linalg.norm(p1 - q1)
    
    if a < 1e-10:
        t = e / c if c > 1e-10 else 0.0
        t = max(0.0, min(1.0, t))
        P = p1.copy()
        Q = q1 + t * d2
        return P, Q, np.linalg.norm(P - Q)
    
    if c < 1e-10:
        s = d / a
        s = max(0.0, min(1.0, s))
        P = p1 + s * d1
        Q = q1.copy()
        return P, Q, np.linalg.norm(P - Q)
    
    if abs(denom) < 1e-10:
        s_c = d / a
        s_d = (d + b) / a
        s_low = max(0.0, min(s_c, s_d))
        s_high = min(1.0, max(s_c, s_d))
        s = (s_low + s_high) / 2.0
        P = p1 + s * d1
        t = (e + b * s) / c if c > 1e-10 else 0.0
        t = max(0.0, min(1.0, t))
        Q = q1 + t * d2
        return P, Q, np.linalg.norm(P - Q)
    
    s = (b * e - c * d) / denom
    t = (a * e - b * d) / denom
    
    s = max(0.0, min(1.0, s))
    t = max(0.0, min(1.0, t))
    
    P = p1 + s * d1
    Q = q1 + t * d2
    
    return P, Q, np.linalg.norm(P - Q)


def capsule_penetration(
    a0: np.ndarray, a1: np.ndarray, ra: float,
    b0: np.ndarray, b1: np.ndarray, rb: float
) -> Tuple[float, np.ndarray, np.ndarray]:
    """
    Compute penetration depth between two capsules.
    
    Returns (penetration_cm, point_on_a, point_on_b).
    Positive penetration means overlap; negative means clearance gap.
    """
    pa, pb, dist = segment_closest_points(a0, a1, b0, b1)
    overlap = ra + rb - dist
    return overlap, pa, pb


def point_segment_distance(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
    """Distance from point p to segment ab."""
    ab = b - a
    t = np.dot(p - a, ab) / np.dot(ab, ab)
    t = max(0.0, min(1.0, t))
    closest = a + t * ab
    return np.linalg.norm(p - closest)


def sample_segment_points(a: np.ndarray, b: np.ndarray, n: int) -> list:
    """Sample n points along segment ab (including endpoints)."""
    if n < 2:
        return [a.copy()]
    points = []
    for i in range(n):
        t = i / (n - 1)
        points.append(a + t * (b - a))
    return points
