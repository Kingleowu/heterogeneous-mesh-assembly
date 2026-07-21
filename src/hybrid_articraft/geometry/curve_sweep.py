from __future__ import annotations

import math
from typing import Any

import numpy as np
import trimesh


def _orthonormal_basis(tangent: np.ndarray, previous_x: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    tangent = tangent / max(np.linalg.norm(tangent), 1e-12)
    if previous_x is None:
        ref = np.array([0.0, 1.0, 0.0])
        if abs(float(ref @ tangent)) > 0.9:
            ref = np.array([1.0, 0.0, 0.0])
        x = ref - tangent * float(ref @ tangent)
    else:
        x = previous_x - tangent * float(previous_x @ tangent)
    x /= max(np.linalg.norm(x), 1e-12)
    y = np.cross(tangent, x)
    y /= max(np.linalg.norm(y), 1e-12)
    return x, y


def bezier_path(p0: np.ndarray, direction: np.ndarray, length: float, curvature: float, vertical_drop: float, samples: int) -> np.ndarray:
    d = direction / max(np.linalg.norm(direction), 1e-12)
    side = np.cross(d, np.array([0.0, 1.0, 0.0]))
    if np.linalg.norm(side) < 1e-9:
        side = np.array([1.0, 0.0, 0.0])
    side /= np.linalg.norm(side)
    p1 = p0 + d * length * 0.32
    p2 = p0 + d * length * 0.72 + side * curvature * length * 0.18
    p3 = p0 + d * length + np.array([0.0, -vertical_drop, 0.0]) + side * curvature * length * 0.10
    t = np.linspace(0.0, 1.0, samples)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t**2 * p2 + t**3 * p3


def sweep_root(anchor: dict[str, Any], path_samples: int = 24, radial_samples: int = 20) -> tuple[trimesh.Trimesh, dict[str, Any]]:
    path = bezier_path(np.asarray(anchor["position"], dtype=float), np.asarray(anchor["direction"], dtype=float), float(anchor["length"]), float(anchor["curvature"]), float(anchor["vertical_drop"]), path_samples)
    vertices = []
    faces = []
    prev_x = None
    max_twist = 0.0
    for i, p in enumerate(path):
        if i == 0:
            tangent = path[1] - path[0]
        elif i == len(path) - 1:
            tangent = path[-1] - path[-2]
        else:
            tangent = path[i + 1] - path[i - 1]
        x, y = _orthonormal_basis(tangent, prev_x)
        if prev_x is not None:
            max_twist = max(max_twist, float(math.degrees(math.acos(np.clip(prev_x @ x, -1, 1)))))
        prev_x = x
        u = i / max(path_samples - 1, 1)
        radius = float(anchor["radius"]) * (1.0 - 0.86 * (u**1.35))
        radius = max(radius, float(anchor["radius"]) * 0.08)
        ellipse = 1.0 + 0.13 * math.sin(math.pi * u)
        for j in range(radial_samples):
            a = math.tau * j / radial_samples + 0.25 * u
            vertices.append(p + x * (math.cos(a) * radius * ellipse) + y * (math.sin(a) * radius / ellipse))
    for i in range(path_samples - 1):
        a = i * radial_samples
        b = (i + 1) * radial_samples
        for j in range(radial_samples):
            j2 = (j + 1) % radial_samples
            faces.append([a + j, b + j2, a + j2])
            faces.append([a + j, b + j, b + j2])
    start_center = len(vertices)
    vertices.append(path[0])
    end_center = len(vertices)
    vertices.append(path[-1])
    for j in range(radial_samples):
        faces.append([start_center, j, (j + 1) % radial_samples])
        base = (path_samples - 1) * radial_samples
        faces.append([end_center, base + (j + 1) % radial_samples, base + j])
    mesh = trimesh.Trimesh(vertices=np.asarray(vertices), faces=np.asarray(faces), process=False)
    report = {
        "id": anchor["id"],
        "path_samples": path_samples,
        "radial_samples": radial_samples,
        "tip_radius_ratio": 0.08,
        "max_frame_twist_deg": max_twist,
        "length_m": float(np.sum(np.linalg.norm(np.diff(path, axis=0), axis=1))),
        "faces": int(len(mesh.faces)),
    }
    return mesh, report


def generate_lateral_roots(anchors: list[dict[str, Any]], path_samples: int = 24, radial_samples: int = 20) -> tuple[list[trimesh.Trimesh], list[dict[str, Any]]]:
    meshes = []
    reports = []
    for anchor in anchors:
        mesh, report = sweep_root(anchor, path_samples, radial_samples)
        meshes.append(mesh)
        reports.append(report)
    return meshes, reports
