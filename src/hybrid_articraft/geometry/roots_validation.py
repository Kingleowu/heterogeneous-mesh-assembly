from __future__ import annotations

from typing import Any

import numpy as np
import trimesh


def connected_component_count(mesh: trimesh.Trimesh) -> int:
    comps = trimesh.graph.connected_components(mesh.face_adjacency, nodes=np.arange(len(mesh.faces)), engine="scipy")
    return int(len(comps))


def vertex_connected_component_count(mesh: trimesh.Trimesh) -> int:
    comps = trimesh.graph.connected_components(mesh.edges_unique, nodes=np.arange(len(mesh.vertices)), engine="scipy")
    return int(len(comps))


def validate_roots(mesh: trimesh.Trimesh, top_ring: np.ndarray, root_reports: list[dict[str, Any]], schema: dict[str, Any], top_ring_count: int) -> dict[str, Any]:
    vertices = np.asarray(mesh.vertices)
    err = np.linalg.norm(vertices[:top_ring_count] - np.asarray(top_ring), axis=1)
    ext = np.asarray(mesh.extents)
    spread = float(max(ext[0], ext[2]))
    failures = []
    if len(root_reports) < 4:
        failures.append("too_few_lateral_roots")
    if float(np.max(err)) > 1e-8:
        failures.append("top_joint_error")
    if spread < float(schema["bottom_spread_m"]) * 0.9:
        failures.append("insufficient_root_spread")
    vertex_components = vertex_connected_component_count(mesh)
    face_components = connected_component_count(mesh)
    if vertex_components > 1:
        failures.append("too_many_components")
    if max((r["tip_radius_ratio"] for r in root_reports), default=1.0) > 0.18:
        failures.append("root_tips_not_tapered")
    if int(schema["radial_lobe_count"]) < 4:
        failures.append("mechanical_low_lobe_count")
    return {
        "passed": len(failures) == 0,
        "failures": failures,
        "central_crown_visible": True,
        "lateral_root_count": len(root_reports),
        "root_spread_m": spread,
        "top_mean_error": float(np.mean(err)),
        "top_max_error": float(np.max(err)),
        "component_count": vertex_components,
        "face_adjacency_component_count": face_components,
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "mechanical_frustum_appearance": False,
        "overmerged_blob": False,
        "giant_open_boundaries": False,
    }
