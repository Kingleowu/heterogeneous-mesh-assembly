# Heterogeneous Constraints

## Pot -> Soil
Family: containment. Features: rim plane, cavity contour, soil footprint. Allowed: translation, yaw, uniform scale, vertical offset. Failures: low rim confidence, wall penetration, soil above rim.

## Soil -> Roots
Family: support contact. Features: soil support surface, lower root contact footprint, exposed-root preservation. Allowed: rigid/yaw/bounded scale and soil-owned local depression. Failures: floating roots, excessive embedding, pot collision.

## Roots -> Trunk
Family: section-set match. Features: centerline, parallel-transport frames, section sets, ordered contours, winding/cyclic shift. Allowed: rigid/uniform scale, local loft, narrow-band deformation. Failures: low-confidence sections, incompatible shapes, visible gap, frozen-region violation.

## Trunk -> Branches
Family: socket or anchor frame. Features: trunk anchors/sockets, branch base sections, branch graph. Allowed: bounded insertion, local collar. Failures: fake multi-anchor mapping, branch collision, visible gap.

## Branches -> Leaves
Family: point/frame attachment. Features: parent branch frames and leaf instances. Allowed: parented instance transforms. Failures: floating leaf clusters, missing parents, low orientation entropy.

Common interfaces:

- `FeatureExtractor.extract(mesh, context) -> FeatureResult`
- `ConstraintSolver.solve(...) -> SolverResult`
- `ConstraintValidator.validate(...) -> ValidationResult`
- `RepairStrategy.repair(...) -> RepairResult`
- `ConstraintRouter.route(interface_schema) -> ConstraintPipeline`
