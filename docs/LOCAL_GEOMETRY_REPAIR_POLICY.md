# Local Geometry Repair Policy

Forbidden by default:

- global Boolean fusion
- global SDF fusion
- global voxel remesh
- global smoothing
- global deformation

Preferred:

- section-set alignment
- rigid and uniform-scale initialization
- local loft corridor
- local narrow-band deformation
- link-owned local connector
- optional local implicit patch

Optional ablation only:

- local SDF inside a bounded interface region

Reason: component independence and URDF compatibility require that pot, soil, roots, trunk, branches, and leaves remain separate link-owned assets. A global fused plant mesh would destroy articulation boundaries and make provenance ambiguous.
