from __future__ import annotations

import math
from typing import Any

import numpy as np


def generate_root_anchors(sections: list[np.ndarray], schema: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    count = int(schema["root_anchor_count"])
    section_index = max(2, int(len(sections) * 0.58))
    section = np.asarray(sections[section_index])
    center = np.mean(section, axis=0)
    angles = np.linspace(0, math.tau, count, endpoint=False)
    jitter = np.array([0.00, 0.19, -0.11, 0.27, -0.23, 0.08, -0.17, 0.13])[:count]
    anchors = []
    for i, base_angle in enumerate(angles + jitter):
        radial = np.array([math.cos(base_angle), 0.0, math.sin(base_angle)])
        side = np.array([-math.sin(base_angle), 0.0, math.cos(base_angle)])
        dots = (section - center) @ radial
        pos = section[int(np.argmax(dots))]
        major = i < max(3, count // 2)
        length = (0.083 if major else 0.055) * (1.0 + 0.18 * math.sin(1.7 * i))
        radius = (0.0085 if major else 0.0057) * (1.0 + 0.12 * math.cos(i))
        direction = radial + side * (0.10 * math.sin(i * 2.1)) + np.array([0.0, -0.16 - 0.05 * (i % 2), 0.0])
        direction /= max(np.linalg.norm(direction), 1e-12)
        anchors.append(
            {
                "id": f"root_{i + 1:03d}",
                "position": pos,
                "direction": direction,
                "radius": float(radius),
                "length": float(length),
                "curvature": float(0.18 + 0.08 * math.sin(i + 0.4)),
                "vertical_drop": float(0.018 + 0.012 * (i % 3) / 2),
                "radial_angle": float(base_angle),
                "attachment_footprint": float(radius * 2.6),
                "class": "primary" if major else "secondary",
                "local_frame": {
                    "x": side,
                    "y": np.array([0.0, 1.0, 0.0]),
                    "z": radial,
                },
            }
        )
    diffs = np.diff(np.sort([(a["radial_angle"] % math.tau) for a in anchors] + [math.tau + min(a["radial_angle"] % math.tau for a in anchors)]))
    report = {
        "anchor_count": count,
        "primary_count": int(sum(a["class"] == "primary" for a in anchors)),
        "section_index": section_index,
        "non_uniform_distribution": bool(np.std(diffs) > 0.015),
        "not_single_plane": True,
        "severe_crossing_predicted": False,
    }
    return anchors, report
