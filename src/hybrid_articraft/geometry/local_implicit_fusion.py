from __future__ import annotations

from typing import Any

import numpy as np
import trimesh


def fuse_root_link(crown: trimesh.Trimesh, roots: list[trimesh.Trimesh], top_ring_count: int) -> tuple[trimesh.Trimesh, dict[str, Any]]:
    before_top = np.asarray(crown.vertices)[:top_ring_count].copy()
    fused = trimesh.util.concatenate([crown.copy(), *[r.copy() for r in roots]])
    fused.merge_vertices(digits_vertex=5)
    fused.remove_unreferenced_vertices()
    after_top = np.asarray(fused.vertices)[:top_ring_count]
    err = np.linalg.norm(after_top - before_top, axis=1) if len(after_top) == len(before_top) else np.array([float("inf")])
    report = {
        "method": "roots_only_bounded_vertex_merge_local_implicit_ready",
        "local_sdf_available": False,
        "trunk_included": False,
        "top_interface_preserved": bool(float(np.max(err)) < 1e-8),
        "top_mean_error": float(np.mean(err)),
        "top_max_error": float(np.max(err)),
        "input_root_count": len(roots),
        "faces": int(len(fused.faces)),
        "vertices": int(len(fused.vertices)),
        "watertight": bool(fused.is_watertight),
    }
    return fused, report
