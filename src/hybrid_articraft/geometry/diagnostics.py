from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw


def render_meshes(meshes: list[tuple[str, trimesh.Trimesh, tuple[int, int, int]]], path: Path, title: str, axes: tuple[int, int] = (0, 1), wire: bool = False) -> None:
    image = Image.new("RGB", (1200, 900), (248, 248, 246))
    draw = ImageDraw.Draw(image)
    all_pts = np.vstack([np.asarray(mesh.vertices)[:, list(axes)] for _, mesh, _ in meshes if len(mesh.vertices)])
    center = (all_pts.min(axis=0) + all_pts.max(axis=0)) * 0.5
    scale = 760.0 / max(float(np.ptp(all_pts, axis=0).max()), 1e-12)

    def project(points: np.ndarray) -> list[tuple[float, float]]:
        p = points[:, list(axes)]
        return [(600 + (x - center[0]) * scale, 465 - (y - center[1]) * scale) for x, y in p]

    for label, mesh, color in meshes:
        verts = np.asarray(mesh.vertices)
        if wire:
            screen = project(verts)
            step = max(1, len(mesh.faces) // 4500)
            for face in mesh.faces[::step]:
                draw.line([screen[int(i)] for i in face] + [screen[int(face[0])]], fill=color, width=1)
        else:
            for x, y in project(verts[:: max(1, len(verts) // 12000)]):
                draw.point((x, y), fill=color)
        draw.text((24, 56 + 22 * meshes.index((label, mesh, color))), label, fill=color)
    draw.text((24, 24), title, fill=(20, 20, 20))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def render_ring_overlay(bottom: np.ndarray, top: np.ndarray, path: Path, title: str) -> None:
    image = Image.new("RGB", (900, 900), (248, 248, 246))
    draw = ImageDraw.Draw(image)
    pts = np.vstack([bottom[:, [0, 2]], top[:, [0, 2]]])
    center = (pts.min(axis=0) + pts.max(axis=0)) * 0.5
    scale = 720.0 / max(float(np.ptp(pts, axis=0).max()), 1e-12)

    def proj(p: np.ndarray) -> list[tuple[float, float]]:
        q = p[:, [0, 2]]
        return [(450 + (x - center[0]) * scale, 470 - (y - center[1]) * scale) for x, y in q]

    b = proj(bottom)
    t = proj(top)
    draw.line(b + [b[0]], fill=(40, 90, 170), width=3)
    draw.line(t + [t[0]], fill=(190, 80, 45), width=3)
    for i in range(0, min(len(b), len(t)), max(1, len(b) // 32)):
        draw.line([b[i], t[i]], fill=(80, 80, 80), width=1)
    draw.text((24, 24), title, fill=(20, 20, 20))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
