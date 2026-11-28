"""
Tests for rig_collision geometry module.

Run with: python3 -m pytest tests/
"""

import numpy as np
import pytest

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts" / "qa"))

from rig_collision.geometry import (
    segment_closest_points,
    capsule_penetration,
    point_segment_distance,
    sample_segment_points,
)


class TestSegmentClosestPoints:
    def test_parallel_segments(self):
        """Parallel segments should find midpoint-of-overlap closest points."""
        p1 = np.array([0.0, 0.0, 0.0])
        p2 = np.array([10.0, 0.0, 0.0])
        q1 = np.array([0.0, 5.0, 0.0])
        q2 = np.array([10.0, 5.0, 0.0])
        
        pa, pb, dist = segment_closest_points(p1, p2, q1, q2)
        
        assert dist == pytest.approx(5.0, abs=0.01)
    
    def test_perpendicular_segments(self):
        """Perpendicular segments: closest point is intersection of lines."""
        p1 = np.array([0.0, 0.0, 0.0])
        p2 = np.array([10.0, 0.0, 0.0])
        q1 = np.array([5.0, -10.0, 0.0])
        q2 = np.array([5.0, 10.0, 0.0])
        
        pa, pb, dist = segment_closest_points(p1, p2, q1, q2)
        
        assert pa[0] == pytest.approx(5.0, abs=0.01)
        assert pb[1] == pytest.approx(0.0, abs=0.01)
        assert dist == pytest.approx(0.0, abs=0.01)
    
    def test_skew_segments(self):
        """Skew segments: find true closest points."""
        p1 = np.array([0.0, 0.0, 0.0])
        p2 = np.array([10.0, 0.0, 0.0])
        q1 = np.array([5.0, 5.0, 3.0])
        q2 = np.array([5.0, 15.0, 3.0])
        
        pa, pb, dist = segment_closest_points(p1, p2, q1, q2)
        
        assert pa[0] == pytest.approx(5.0, abs=0.01)
        assert dist == pytest.approx(np.sqrt(5**2 + 3**2), abs=0.01)
    
    def test_point_segment(self):
        """Degenerate first segment (a point)."""
        p1 = np.array([5.0, 5.0, 0.0])
        p2 = np.array([5.0, 5.0, 0.0])
        q1 = np.array([0.0, 0.0, 0.0])
        q2 = np.array([10.0, 0.0, 0.0])
        
        pa, pb, dist = segment_closest_points(p1, p2, q1, q2)
        
        assert np.allclose(pa, p1)
        assert pb[1] == pytest.approx(0.0, abs=0.01)
        assert dist == pytest.approx(5.0, abs=0.01)


class TestCapsulePenetration:
    def test_no_overlap(self):
        """Non-overlapping capsules should report negative penetration."""
        a0 = np.array([0.0, 0.0, 0.0])
        a1 = np.array([10.0, 0.0, 0.0])
        b0 = np.array([0.0, 10.0, 0.0])
        b1 = np.array([10.0, 10.0, 0.0])
        
        pen, pa, pb = capsule_penetration(a0, a1, 2.0, b0, b1, 2.0)
        
        assert pen < 0
    
    def test_overlap(self):
        """Overlapping capsules should report positive penetration."""
        a0 = np.array([0.0, 0.0, 0.0])
        a1 = np.array([10.0, 0.0, 0.0])
        b0 = np.array([5.0, 0.0, 0.0])
        b1 = np.array([15.0, 0.0, 0.0])
        
        pen, pa, pb = capsule_penetration(a0, a1, 3.0, b0, b1, 3.0)
        
        assert pen > 0
        # Positive penetration means overlap
    
    def test_touching(self):
        """Touching capsules should report zero penetration."""
        a0 = np.array([0.0, 0.0, 0.0])
        a1 = np.array([10.0, 0.0, 0.0])
        b0 = np.array([0.0, 10.0, 0.0])
        b1 = np.array([10.0, 10.0, 0.0])
        
        pen, pa, pb = capsule_penetration(a0, a1, 5.0, b0, b1, 5.0)
        
        assert pen == pytest.approx(0.0, abs=0.01)


class TestPointSegmentDistance:
    def test_point_on_segment(self):
        """Point on segment should have zero distance."""
        p = np.array([5.0, 0.0, 0.0])
        a = np.array([0.0, 0.0, 0.0])
        b = np.array([10.0, 0.0, 0.0])
        
        dist = point_segment_distance(p, a, b)
        
        assert dist == pytest.approx(0.0, abs=0.01)
    
    def test_point_off_segment(self):
        """Point off segment should project to closest point."""
        p = np.array([5.0, 5.0, 0.0])
        a = np.array([0.0, 0.0, 0.0])
        b = np.array([10.0, 0.0, 0.0])
        
        dist = point_segment_distance(p, a, b)
        
        assert dist == pytest.approx(5.0, abs=0.01)
    
    def test_point_beyond_endpoint(self):
        """Point beyond endpoint should use endpoint distance."""
        p = np.array([15.0, 5.0, 0.0])
        a = np.array([0.0, 0.0, 0.0])
        b = np.array([10.0, 0.0, 0.0])
        
        dist = point_segment_distance(p, a, b)
        
        assert dist == pytest.approx(np.sqrt(25 + 25), abs=0.01)


class TestSampleSegmentPoints:
    def test_two_points(self):
        """Two points should return endpoints."""
        a = np.array([0.0, 0.0, 0.0])
        b = np.array([10.0, 0.0, 0.0])
        
        points = sample_segment_points(a, b, 2)
        
        assert len(points) == 2
        assert np.allclose(points[0], a)
        assert np.allclose(points[1], b)
    
    def test_five_points(self):
        """Five points should be evenly spaced."""
        a = np.array([0.0, 0.0, 0.0])
        b = np.array([10.0, 0.0, 0.0])
        
        points = sample_segment_points(a, b, 5)
        
        assert len(points) == 5
        for i, p in enumerate(points):
            expected_x = i * 2.5
            assert p[0] == pytest.approx(expected_x, abs=0.01)
    
    def test_one_point(self):
        """One point should return start."""
        a = np.array([0.0, 0.0, 0.0])
        b = np.array([10.0, 0.0, 0.0])
        
        points = sample_segment_points(a, b, 1)
        
        assert len(points) == 1
        assert np.allclose(points[0], a)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
