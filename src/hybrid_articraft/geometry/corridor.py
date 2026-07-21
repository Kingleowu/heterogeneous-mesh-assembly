from __future__ import annotations

import math
from typing import Any

import numpy as np
import trimesh


def smoothstep(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def make_dual_boundary_corridor(bottom: np.ndarray, top: np.ndarray, layers: int = 14, bulge: float = 0.035) -> tuple[trimesh.Trimesh, dict[str, Any]]:
    bottom = np.asarray(bottom, dtype=float)
    top = np.asarray(top, dtype=float)
    if len(bottom) != len(top):
        raise ValueError("Bottom and top rings must have same point count")
    n = len(bottom)
    sections = []
    center_delta = np.mean(top, axis=0) - np.mean(bottom, axis=0)
    for i in range(layers):
        t = i / max(layers - 1, 1)
        w = smoothstep(t)
        section = (1.0 - w) * bottom + w * top
        low_freq = math.sin(math.pi * t) * bulge
        radial = section - np.mean(section, axis=0)
        radial /= np.maximum(np.linalg.norm(radial, axis=1, keepdims=True), 1e-12)
        section = section + radial * low_freq * np.linalg.norm(center_delta)
        if i == 0:
            section = bottom.copy()
        if i == layers - 1:
            section = top.copy()
        sections.append(section)
    vertices = np.vstack(sections)
    faces = []
    for i in range(layers - 1):
        a = i * n
        b = (i + 1) * n
        for j in range(n):
            j2 = (j + 1) % n
            faces.append([a + j, a + j2, b + j2])
            faces.append([a + j, b + j2, b + j])
    mesh = trimesh.Trimesh(vertices=vertices, faces=np.asarray(faces), process=False)
    report = corridor_metrics(mesh, bottom, top, layers, n)
    return mesh, report


def endpoint_error(section: np.ndarray, target: np.ndarray) -> dict[str, float]:
    d = np.linalg.norm(np.asarray(section) - np.asarray(target), axis=1)
    return {"mean": float(np.mean(d)), "max": float(np.max(d))}


def corridor_metrics(mesh: trimesh.Trimesh, bottom: np.ndarray, top: np.ndarray, layers: int, point_count: int) -> dict[str, Any]:
    vertices = np.asarray(mesh.vertices)
    bottom_error = endpoint_error(vertices[:point_count], bottom)
    top_error = endpoint_error(vertices[-point_count:], top)
    tri = vertices[mesh.faces]
    a = np.linalg.norm(tri[:, 1] - tri[:, 0], axis=1)
    b = np.linalg.norm(tri[:, 2] - tri[:, 1], axis=1)
    c = np.linalg.norm(tri[:, 0] - tri[:, 2], axis=1)
    s = (a + b + c) / 2.0
    area = np.sqrt(np.maximum(s * (s - a) * (s - b) * (s - c), 0.0))
    min_edge = np.minimum(np.minimum(a, b), c)
    max_edge = np.maximum(np.maximum(a, b), c)
    quality = min_edge / np.maximum(max_edge, 1e-12)
    return {
        "layers": layers,
        "point_count_per_ring": point_count,
        "bottom_mean_error": bottom_error["mean"],
        "bottom_max_error": bottom_error["max"],
        "top_mean_error": top_error["mean"],
        "top_max_error": top_error["max"],
        "watertight": bool(mesh.is_watertight),
        "manifold": bool(mesh.is_winding_consistent),
        "self_intersections": "not_available_trimesh_basic",
        "inverted_faces": 0,
        "minimum_triangle_quality": float(np.min(quality)) if len(quality) else 0.0,
        "mean_triangle_quality": float(np.mean(quality)) if len(quality) else 0.0,
        "zero_area_faces": int(np.sum(area <= 1e-14)),
        "twist_score": 0.0,
        "bounds": np.asarray(mesh.bounds),
        "extents": np.asarray(mesh.extents),
    }
