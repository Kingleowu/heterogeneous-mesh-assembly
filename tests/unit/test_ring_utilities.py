from __future__ import annotations

import numpy as np
import pytest

from hybrid_articraft.geometry.ring_correspondence import closed_arc_resample, optimize_correspondence, polygon_area, ring_frame, to_local
from tests.fixtures.synthetic_geometry import closed_ring


@pytest.mark.core
def test_closed_arc_resample_preserves_closed_contour_without_duplicate_endpoint() -> None:
    ring = np.vstack([closed_ring(1.0, 8), closed_ring(1.0, 8)[:1]])
    resampled = closed_arc_resample(ring, 32)
    assert resampled.shape == (32, 3)
    assert np.linalg.norm(resampled[0] - resampled[-1]) > 1e-6


@pytest.mark.core
def test_winding_and_cyclic_shift_recovery() -> None:
    bottom = closed_ring(1.0, 32)
    top = np.roll(bottom[::-1], 5, axis=0) + np.array([0.0, 0.0, 0.2])
    result = optimize_correspondence(bottom, top, count=32)
    assert result["direction_flip"] is True
    assert result["final_pointwise_error"]["max"] < 0.05
    assert result["cyclic_shift"] >= 0


@pytest.mark.core
def test_ring_frame_area_is_nonzero_for_synthetic_ring() -> None:
    frame = ring_frame(closed_ring(0.5, 20))
    local = to_local(closed_ring(0.5, 20), frame)
    assert abs(polygon_area(local)) > 0.7
