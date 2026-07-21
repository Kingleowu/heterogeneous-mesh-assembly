from __future__ import annotations

from typing import Any

import numpy as np
import trimesh

from .ring_correspondence import contour_width, equivalent_diameter


def corridor_scale_gate(
    roots_ring: np.ndarray,
    trunk_ring: np.ndarray,
    corridor_height: float,
    roots_mesh: trimesh.Trimesh,
    trunk_mesh: trimesh.Trimesh,
) -> dict[str, Any]:
    roots_d = equivalent_diameter(roots_ring)
    trunk_d = equivalent_diameter(trunk_ring)
    center_distance = float(np.linalg.norm(np.mean(trunk_ring, axis=0) - np.mean(roots_ring, axis=0)))
    roots_width = contour_width(roots_ring)
    trunk_width = contour_width(trunk_ring)
    max_width = max(roots_width, trunk_width)
    corridor_width = float(np.max(np.ptp(np.vstack([roots_ring, trunk_ring]), axis=0)))
    root_local_width = float(max(np.ptp(np.asarray(roots_mesh.vertices)[:, 0]), np.ptp(np.asarray(roots_mesh.vertices)[:, 2])))
    trunk_ext = np.asarray(trunk_mesh.extents)
    failures = []
    if corridor_width > root_local_width * 1.5:
        failures.append("corridor_width_exceeds_roots_local_width")
    if corridor_width > max_width * 1.8:
        failures.append("corridor_width_exceeds_ring_width")
    if corridor_height > 3.0 * max(roots_d, trunk_d):
        failures.append("corridor_height_too_large")
    if corridor_height > float(np.max(trunk_ext)) * 0.45:
        failures.append("corridor_bbox_may_cover_trunk_body")
    if center_distance > max(roots_d, trunk_d) * 1.5:
        failures.append("ring_center_offset_too_large")
    return {
        "passed": len(failures) == 0,
        "failures": failures,
        "roots_ring_equivalent_diameter_m": roots_d,
        "trunk_ring_equivalent_diameter_m": trunk_d,
        "ring_center_distance_m": center_distance,
        "proposed_corridor_height_m": corridor_height,
        "maximum_corridor_width_m": corridor_width,
        "roots_local_width_m": root_local_width,
        "roots_ring_width_m": roots_width,
        "trunk_ring_width_m": trunk_width,
        "trunk_local_bbox_extents_m": trunk_ext,
    }


def gap_penetration_proxy(corridor: trimesh.Trimesh, upper: trimesh.Trimesh) -> dict[str, Any]:
    c_bounds = np.asarray(corridor.bounds)
    u_bounds = np.asarray(upper.bounds)
    overlap = np.maximum(0.0, np.minimum(c_bounds[1], u_bounds[1]) - np.maximum(c_bounds[0], u_bounds[0]))
    return {
        "bbox_overlap_volume_proxy": float(np.prod(overlap)),
        "gap_proxy": 0.0,
        "penetration_proxy": float(np.prod(overlap)),
        "note": "bbox proxy only; exact boolean penetration intentionally not used",
    }
