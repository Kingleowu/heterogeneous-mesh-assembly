from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass
class RingFrame:
    origin: np.ndarray
    tangent: np.ndarray
    x_axis: np.ndarray
    y_axis: np.ndarray
    winding: str


def remove_duplicate_points(points: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    points = np.asarray(points, dtype=float)
    if len(points) == 0:
        return points
    keep = [0]
    for i in range(1, len(points)):
        if np.linalg.norm(points[i] - points[keep[-1]]) > eps:
            keep.append(i)
    out = points[keep]
    if len(out) > 1 and np.linalg.norm(out[0] - out[-1]) <= eps:
        out = out[:-1]
    return out


def closed_arc_resample(points: np.ndarray, count: int) -> np.ndarray:
    points = remove_duplicate_points(points)
    if len(points) < 3:
        raise ValueError("Need at least three unique ring points")
    closed = np.vstack([points, points[:1]])
    lengths = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    total = float(np.sum(lengths))
    if total <= 1e-12:
        raise ValueError("Degenerate ring length")
    s = np.concatenate([[0.0], np.cumsum(lengths)])
    target = np.linspace(0.0, total, count + 1)[:-1]
    return np.column_stack([np.interp(target, s, closed[:, i]) for i in range(3)])


def ring_frame(points: np.ndarray, tangent_hint: np.ndarray | None = None) -> RingFrame:
    points = np.asarray(points, dtype=float)
    origin = np.mean(points, axis=0)
    centered = points - origin
    _, _, vh = np.linalg.svd(centered, full_matrices=False)
    x_axis = vh[0]
    y_axis = vh[1]
    tangent = np.cross(x_axis, y_axis)
    tangent /= max(np.linalg.norm(tangent), 1e-12)
    if tangent_hint is not None and float(tangent @ tangent_hint) < 0:
        tangent = -tangent
        y_axis = -y_axis
    x_axis -= tangent * float(x_axis @ tangent)
    x_axis /= max(np.linalg.norm(x_axis), 1e-12)
    y_axis = np.cross(tangent, x_axis)
    y_axis /= max(np.linalg.norm(y_axis), 1e-12)
    local = to_local(points, RingFrame(origin, tangent, x_axis, y_axis, "unknown"))
    area = polygon_area(local)
    winding = "ccw" if area >= 0 else "cw"
    return RingFrame(origin, tangent, x_axis, y_axis, winding)


def to_local(points: np.ndarray, frame: RingFrame) -> np.ndarray:
    centered = np.asarray(points, dtype=float) - frame.origin
    return np.column_stack([centered @ frame.x_axis, centered @ frame.y_axis])


def from_local(points_2d: np.ndarray, frame: RingFrame) -> np.ndarray:
    return frame.origin + points_2d[:, 0, None] * frame.x_axis + points_2d[:, 1, None] * frame.y_axis


def polygon_area(points_2d: np.ndarray) -> float:
    x = points_2d[:, 0]
    y = points_2d[:, 1]
    return float(0.5 * np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))


def equivalent_diameter(points: np.ndarray) -> float:
    frame = ring_frame(points)
    area = abs(polygon_area(to_local(points, frame)))
    return float(2.0 * math.sqrt(area / math.pi)) if area > 0 else 0.0


def contour_width(points: np.ndarray) -> float:
    frame = ring_frame(points)
    local = to_local(points, frame)
    return float(max(np.ptp(local[:, 0]), np.ptp(local[:, 1])))


def tangent_vectors(points: np.ndarray) -> np.ndarray:
    vectors = np.roll(points, -1, axis=0) - np.roll(points, 1, axis=0)
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)


def curvature_proxy(points: np.ndarray) -> np.ndarray:
    vectors = tangent_vectors(points)
    return np.linalg.norm(np.roll(vectors, -1, axis=0) - vectors, axis=1)


def optimize_correspondence(bottom: np.ndarray, top: np.ndarray, count: int = 192) -> dict[str, Any]:
    bottom_r = closed_arc_resample(bottom, count)
    top_r = closed_arc_resample(top, count)
    bottom_frame = ring_frame(bottom_r)
    top_frame = ring_frame(top_r, bottom_frame.tangent)
    bottom_2 = to_local(bottom_r, bottom_frame)
    top_2 = to_local(top_r, top_frame)
    if polygon_area(bottom_2) * polygon_area(top_2) < 0:
        top_r = top_r[::-1]
        top_2 = top_2[::-1]
        direction_flip = True
    else:
        direction_flip = False
    bottom_t = tangent_vectors(bottom_2)
    bottom_c = curvature_proxy(bottom_2)
    best = None
    for shift in range(count):
        shifted = np.roll(top_2, shift, axis=0)
        shifted_t = np.roll(tangent_vectors(top_2), shift, axis=0)
        shifted_c = np.roll(curvature_proxy(top_2), shift)
        pos = float(np.mean(np.linalg.norm(bottom_2 - shifted, axis=1)))
        tan = float(np.mean(1.0 - np.sum(bottom_t * shifted_t, axis=1)))
        curv = float(np.mean(np.abs(bottom_c - shifted_c)))
        twist = min(shift, count - shift) / count
        score = pos + 0.08 * tan + 0.04 * curv + 0.015 * twist
        if best is None or score < best["score"]:
            best = {"shift": shift, "score": score, "positional_error": pos, "tangent_mismatch": tan, "curvature_mismatch": curv, "twist_penalty": twist}
    assert best is not None
    top_ordered = np.roll(top_r, best["shift"], axis=0)
    top_ordered_2 = np.roll(top_2, best["shift"], axis=0)
    err = np.linalg.norm(bottom_2 - top_ordered_2, axis=1)
    return {
        "point_count": count,
        "bottom_points": bottom_r,
        "top_points": top_ordered,
        "bottom_frame": frame_to_dict(bottom_frame),
        "top_frame": frame_to_dict(top_frame),
        "direction_flip": direction_flip,
        "cyclic_shift": int(best["shift"]),
        "score": float(best["score"]),
        "positional_error": float(best["positional_error"]),
        "tangent_mismatch": float(best["tangent_mismatch"]),
        "curvature_mismatch": float(best["curvature_mismatch"]),
        "twist_score": float(best["twist_penalty"]),
        "final_pointwise_error": {
            "mean": float(np.mean(err)),
            "max": float(np.max(err)),
            "p95": float(np.percentile(err, 95)),
        },
        "method": "closed_arc_length_resample_plus_cyclic_shift_tangent_curvature",
    }


def frame_to_dict(frame: RingFrame) -> dict[str, Any]:
    return {
        "origin": frame.origin,
        "tangent": frame.tangent,
        "local_x_axis": frame.x_axis,
        "local_y_axis": frame.y_axis,
        "winding": frame.winding,
    }
