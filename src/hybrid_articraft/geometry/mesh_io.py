from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import trimesh


def to_jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(v) for v in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    return value


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(to_jsonable(payload), indent=2, ensure_ascii=False), encoding="utf-8")


def load_mesh(path: Path) -> trimesh.Trimesh:
    loaded = trimesh.load(path, force=None, process=False)
    if isinstance(loaded, trimesh.Scene):
        meshes = [m.copy() for m in loaded.geometry.values() if isinstance(m, trimesh.Trimesh) and len(m.faces)]
        if not meshes:
            raise ValueError(f"No mesh geometry found in {path}")
        mesh = trimesh.util.concatenate(meshes)
    elif isinstance(loaded, trimesh.Trimesh):
        mesh = loaded.copy()
    else:
        raise TypeError(f"Unsupported mesh payload: {type(loaded).__name__}")
    mesh.remove_unreferenced_vertices()
    return mesh


def mesh_stats(mesh: trimesh.Trimesh) -> dict[str, Any]:
    edges = np.sort(mesh.edges_sorted, axis=1)
    unique, counts = np.unique(edges, axis=0, return_counts=True)
    return {
        "vertices": int(len(mesh.vertices)),
        "faces": int(len(mesh.faces)),
        "edges": int(len(unique)),
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "bounds": np.asarray(mesh.bounds),
        "extents": np.asarray(mesh.extents),
        "center_mass": np.asarray(mesh.center_mass),
        "boundary_edge_count": int(np.sum(counts == 1)),
        "nonmanifold_edge_count": int(np.sum(counts > 2)),
    }


def transform_mesh(mesh: trimesh.Trimesh, matrix: np.ndarray) -> trimesh.Trimesh:
    out = mesh.copy()
    out.apply_transform(matrix)
    return out


def make_transform(scale: float, rotation: np.ndarray, translation: np.ndarray) -> np.ndarray:
    matrix = np.eye(4)
    matrix[:3, :3] = rotation * scale
    matrix[:3, 3] = translation
    return matrix


def export_scene_glb(roots: trimesh.Trimesh, trunk: trimesh.Trimesh, path: Path) -> None:
    scene = trimesh.Scene()
    scene.add_geometry(roots, geom_name="roots_final")
    scene.add_geometry(trunk, geom_name="trunk_final")
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.export(path)
