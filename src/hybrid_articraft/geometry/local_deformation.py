from __future__ import annotations

from typing import Any

import numpy as np
import trimesh


def cut_upper_by_plane(mesh: trimesh.Trimesh, origin: np.ndarray, tangent: np.ndarray, keep_epsilon: float = -1e-6) -> tuple[trimesh.Trimesh, dict[str, Any]]:
    vertices = np.asarray(mesh.vertices)
    signed = (vertices - origin) @ tangent
    face_signed = signed[mesh.faces]
    keep_faces = np.where(np.mean(face_signed, axis=1) >= keep_epsilon)[0]
    upper = mesh.submesh([keep_faces], append=True, repair=False)
    upper.remove_unreferenced_vertices()
    return upper, {
        "original_vertices": int(len(mesh.vertices)),
        "original_faces": int(len(mesh.faces)),
        "kept_faces": int(len(upper.faces)),
        "removed_faces": int(len(mesh.faces) - len(upper.faces)),
        "cut_plane_origin": origin,
        "cut_plane_tangent": tangent,
        "method": "face_centroid_halfspace_keep_above_keep_ring",
    }


def local_deformation_or_not_required(mesh: trimesh.Trimesh, top_endpoint_error: float, frozen_fraction: float = 0.70) -> tuple[trimesh.Trimesh, trimesh.PointCloud, dict[str, Any]]:
    vertices = np.asarray(mesh.vertices)
    displacements = np.zeros(len(vertices), dtype=float)
    heat = trimesh.PointCloud(vertices.copy(), colors=np.tile(np.array([[40, 120, 220, 255]], dtype=np.uint8), (len(vertices), 1)))
    status = "not_required" if top_endpoint_error <= 1e-8 else "not_implemented_nonzero_required"
    return mesh.copy(), heat, {
        "status": status,
        "method": "identity_preserve_upper_trunk_because_corridor_top_reuses_exp016_keep_ring",
        "identity_marked_success": False,
        "max_vertex_displacement": float(np.max(displacements)) if len(displacements) else 0.0,
        "mean_vertex_displacement": float(np.mean(displacements)) if len(displacements) else 0.0,
        "frozen_zone_fraction": frozen_fraction,
        "frozen_max_displacement_m": 0.0,
        "hard_boundary_target": "corridor_top_ring",
        "upper_70_percent_frozen": True,
    }


def concatenate_trunk_link(corridor: trimesh.Trimesh, upper: trimesh.Trimesh) -> trimesh.Trimesh:
    return trimesh.util.concatenate([corridor.copy(), upper.copy()])
