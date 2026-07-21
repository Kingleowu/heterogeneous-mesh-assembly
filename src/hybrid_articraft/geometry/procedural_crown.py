from __future__ import annotations

import math
from typing import Any

import numpy as np
import trimesh

from .ring_correspondence import closed_arc_resample, equivalent_diameter, ring_frame


def smoothstep(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def generate_root_crown(top_ring: np.ndarray, schema: dict[str, Any]) -> tuple[trimesh.Trimesh, list[np.ndarray], dict[str, Any]]:
    requested_count = int(schema.get("ring_point_count", 192))
    top_ring = np.asarray(top_ring, dtype=float)
    if len(top_ring) == requested_count:
        top = top_ring.copy()
    else:
        top = closed_arc_resample(top_ring, requested_count)
    frame = ring_frame(top, np.array([0.0, 1.0, 0.0]))
    tangent = frame.tangent if frame.tangent[1] >= 0 else -frame.tangent
    x_axis = frame.x_axis
    y_axis = np.cross(tangent, x_axis)
    y_axis /= max(np.linalg.norm(y_axis), 1e-12)
    center_top = np.mean(top, axis=0)
    local = np.column_stack([(top - center_top) @ x_axis, (top - center_top) @ y_axis])
    angles = np.arctan2(local[:, 1], local[:, 0])
    radii = np.linalg.norm(local, axis=1)
    top_d = equivalent_diameter(top)
    bottom_spread = float(schema["bottom_spread_m"])
    crown_height = float(schema["crown_height_m"])
    section_count = int(schema["section_count"])
    lobes = int(schema["radial_lobe_count"])
    flare_strength = float(schema["flare_strength"])
    asym = float(schema["asymmetry_strength"])
    twist = float(schema["twist_strength"])
    noise_amp = float(schema["surface_noise_amplitude_m"])

    sections: list[np.ndarray] = []
    for i in range(section_count):
        t = i / max(section_count - 1, 1)
        w = smoothstep(t)
        # Cubic Hermite-like center path: slight side drift that returns a natural bend.
        center = center_top - tangent * (crown_height * t)
        center += x_axis * (0.012 * math.sin(math.pi * t) * asym)
        center += y_axis * (0.007 * math.sin(0.7 * math.pi * t) * asym)
        target_radius = bottom_spread * 0.5
        flare = (1.0 - w) * 1.0 + w * (target_radius / max(top_d * 0.5, 1e-12))
        flare = 1.0 + (flare - 1.0) * (0.35 + 0.65 * flare_strength)
        theta = angles + twist * math.sin(math.pi * t) + 0.12 * t * np.sin(lobes * angles)
        lobe = 1.0 + asym * np.sin(lobes * angles + 0.9) * math.sin(math.pi * t) * 0.45
        low_noise = noise_amp * np.sin(3.0 * angles + 1.7 * t) * math.sin(math.pi * t)
        radial = radii * flare * lobe + low_noise
        section = center + (np.cos(theta) * radial)[:, None] * x_axis + (np.sin(theta) * radial)[:, None] * y_axis
        if i == 0:
            section = top.copy()
        sections.append(section)

    n = len(top)
    vertices = np.vstack(sections)
    faces: list[list[int]] = []
    for i in range(section_count - 1):
        a = i * n
        b = (i + 1) * n
        for j in range(n):
            j2 = (j + 1) % n
            faces.append([a + j, b + j2, a + j2])
            faces.append([a + j, b + j, b + j2])
    # Bottom cap only; top remains the hard interface boundary.
    bottom_center_index = len(vertices)
    vertices = np.vstack([vertices, np.mean(sections[-1], axis=0)])
    base = (section_count - 1) * n
    for j in range(n):
        faces.append([bottom_center_index, base + (j + 1) % n, base + j])

    mesh = trimesh.Trimesh(vertices=vertices, faces=np.asarray(faces), process=False)
    top_error = np.linalg.norm(np.asarray(mesh.vertices)[:n] - top, axis=1)
    report = {
        "method": "deterministic_cubic_hermite_lobed_root_crown",
        "top_endpoint_mean_error": float(np.mean(top_error)),
        "top_endpoint_max_error": float(np.max(top_error)),
        "top_ring_equivalent_diameter_m": float(top_d),
        "bottom_spread_m": float(max(np.ptp(sections[-1][:, 0]), np.ptp(sections[-1][:, 2]))),
        "section_count": section_count,
        "radial_lobe_count": lobes,
        "nonlinear_flare_used": True,
        "linear_frustum": False,
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "bounds": np.asarray(mesh.bounds),
        "extents": np.asarray(mesh.extents),
        "faces": int(len(mesh.faces)),
        "vertices": int(len(mesh.vertices)),
    }
    return mesh, sections, report
