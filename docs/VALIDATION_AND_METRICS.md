# Validation And Metrics

Asset-level: vertices, faces, component counts, geometric groups, boundary edges, nonmanifold edges, dominant component ratio.

Feature-level: confidence, closure error, centerline stability, section compactness, contour support.

Interface-level: gap, penetration, tangent error, ring error, containment, contact coverage, frozen-region displacement.

Assembly-level: collision, transform consistency, parent-child propagation, scale consistency, URDF validity.

Visual-level: silhouette, visible seam, proportion, component continuity.

Metric classes:

- proxy metric: useful for diagnostics only, not a gate.
- diagnostic metric: helps explain failure or candidate ranking.
- production gate: required for status upgrade.
- visual gate: manual or Blender-based render quality gate.
