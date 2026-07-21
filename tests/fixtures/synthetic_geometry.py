from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SyntheticMesh:
    vertices: np.ndarray
    faces: np.ndarray


def closed_ring(radius: float = 1.0, count: int = 16, *, z: float = 0.0, phase: float = 0.0) -> np.ndarray:
    angles = np.linspace(0.0, 2.0 * math.pi, count, endpoint=False) + phase
    return np.column_stack([radius * np.cos(angles), radius * np.sin(angles), np.full(count, z)])


def mismatched_ring() -> tuple[np.ndarray, np.ndarray]:
    return closed_ring(1.0, 24), closed_ring(0.7, 15, z=0.5, phase=0.3)


def rod_like_trunk() -> SyntheticMesh:
    bottom = closed_ring(0.18, 12, z=0.0)
    top = closed_ring(0.12, 12, z=1.0, phase=0.1)
    vertices = np.vstack([bottom, top])
    faces = []
    for i in range(12):
        j = (i + 1) % 12
        faces.extend([[i, j, 12 + j], [i, 12 + j, 12 + i]])
    return SyntheticMesh(vertices, np.asarray(faces))


def index_disconnected_position_coincident_triangles() -> SyntheticMesh:
    tri = np.asarray([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    vertices = np.vstack([tri, tri.copy()])
    faces = np.asarray([[0, 1, 2], [3, 4, 5]])
    return SyntheticMesh(vertices, faces)


def hierarchical_multi_component_roots() -> dict[str, np.ndarray]:
    collar = closed_ring(0.12, 16, z=0.2)
    primary = np.asarray([[0.0, 0.0, 0.1], [0.4, 0.1, -0.05], [-0.3, 0.2, -0.04], [0.1, -0.45, -0.05]])
    feeder = np.asarray([[0.55, 0.12, -0.08], [-0.48, 0.28, -0.08], [0.15, -0.62, -0.09]])
    return {"collar": collar, "primary": primary, "feeder": feeder}


def branch_anchor_frame() -> dict[str, list[float]]:
    return {
        "origin": [0.0, 0.0, 0.72],
        "tangent": [0.55, -0.2, 0.81],
        "normal": [0.0, 1.0, 0.0],
        "radius": 0.018,
    }


def leaf_instance_frame() -> dict[str, list[float] | float]:
    return {
        "position": [0.25, -0.15, 1.1],
        "normal": [0.2, 0.4, 0.89],
        "scale": 0.037,
        "yaw": 0.8,
    }
