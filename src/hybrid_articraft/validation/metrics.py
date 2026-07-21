from __future__ import annotations

import numpy as np
import trimesh

from hybrid_articraft.geometry.mesh_io import mesh_stats
from hybrid_articraft.schemas import GeometryMetrics


def component_count(mesh: trimesh.Trimesh) -> int:
    if len(mesh.faces) == 0:
        return 0
    return int(len(mesh.split(only_watertight=False)))


def geometry_metrics(mesh: trimesh.Trimesh) -> GeometryMetrics:
    stats = mesh_stats(mesh)
    return GeometryMetrics(
        vertices=int(stats["vertices"]),
        faces=int(stats["faces"]),
        edges=int(stats["edges"]),
        watertight=bool(stats["watertight"]),
        winding_consistent=bool(stats["winding_consistent"]),
        component_count=component_count(mesh),
        boundary_edges=int(stats["boundary_edge_count"]),
        nonmanifold_edges=int(stats["nonmanifold_edge_count"]),
        bounds=np.asarray(stats["bounds"]).astype(float).tolist(),
        extents=np.asarray(stats["extents"]).astype(float).tolist(),
    )
