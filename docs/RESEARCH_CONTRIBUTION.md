# Research Contribution

This project should be framed carefully. It is not a finished autonomous system and does not claim novelty for text-to-3D or image-to-3D generation itself.

| Contribution | Status | Evidence |
|---|---|---|
| Component-wise reference-guided external mesh generation | partially implemented | EXP024 generated six Rodin components from references. |
| Constraint-ready mesh preparation | partially implemented | EXP025 Phase 2A produced pot/soil working assets and blocked roots/trunk. |
| Heterogeneous geometric constraint routing | partially implemented | EXP025 schema defines five constraint families; full router implementation remains planned. |
| Section-set based organic interface matching | experimentally validated | EXP016/EXP017 validated centerline, keep-ring, correspondence, and corridor on trunk-interface route. |
| Local link-owned interface refinement | partially implemented | EXP017/EXP020 use local corridor ideas; EXP025 formalizes policy. |
| Structured URDF-compatible assembly | experimentally validated | EXP021 wrote roots/trunk URDF; EXP024 has six-link proxy URDF but not constraint-valid. |
| Failure-aware and resumable agent orchestration | partially implemented | EXP019 and EXP025 use resumable runs and negative-result reports. |

Distinction from alternatives:

- Not direct text-to-3D: external generators are only component producers.
- Not monolithic mesh generation: components remain independent.
- Not simple rigid assembly: the active route requires semantic features and interface-specific solvers.
- Not global Boolean/SDF fusion: global fusion is forbidden by policy.
- Not pure procedural modeling: procedural geometry is used selectively when neural generation fails.
