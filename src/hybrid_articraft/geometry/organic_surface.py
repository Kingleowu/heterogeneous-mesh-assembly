from __future__ import annotations

from typing import Any

import numpy as np
import trimesh


def naturalize_roots(mesh: trimesh.Trimesh, frozen_top_count: int, amplitude: float = 0.0012) -> tuple[trimesh.Trimesh, dict[str, Any]]:
    out = mesh.copy()
    vertices = np.asarray(out.vertices).copy()
    original_top = vertices[:frozen_top_count].copy()
    normals = np.asarray(out.vertex_normals)
    center = vertices.mean(axis=0)
    phase = vertices[:, 0] * 71.0 + vertices[:, 2] * 53.0 + vertices[:, 1] * 29.0
    low = np.sin(phase) * np.cos(vertices[:, 1] * 41.0)
    ridge = 0.45 * np.sin((vertices[:, 0] - center[0]) * 150.0)
    disp = amplitude * (0.65 * low + ridge)
    disp[:frozen_top_count] = 0.0
    vertices += normals * disp[:, None]
    vertices[:frozen_top_count] = original_top
    out.vertices = vertices
    err = np.linalg.norm(vertices[:frozen_top_count] - original_top, axis=1)
    return out, {
        "method": "deterministic_low_frequency_bark_ridges",
        "amplitude_m": amplitude,
        "top_interface_frozen": True,
        "top_mean_error": float(np.mean(err)),
        "top_max_error": float(np.max(err)),
        "max_displacement_m": float(np.max(np.abs(disp))) if len(disp) else 0.0,
    }
