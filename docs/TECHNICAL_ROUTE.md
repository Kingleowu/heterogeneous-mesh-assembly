# Technical Route

## 1. Research Problem
The project studies how to create articulated, component-wise 3D bonsai assets whose visual meshes can be assembled into independent links with measurable geometric interfaces.

## 2. Original Motivation
Direct whole-object generation produced attractive but structurally opaque meshes. The project moved toward component-wise generation so pot, soil, roots, trunk, branches, and leaves can remain inspectable, replaceable, and exportable to URDF/Articraft.

## 3. Current Final Objective
Build a reproducible pipeline:

User objective -> semantic component decomposition -> component reference generation -> external mesh generation -> raw/clean/production asset stages -> constraint-ready mesh preparation -> heterogeneous feature extraction -> Constraint Router -> interface-specific solver -> local repair/refinement -> structural and visual validation -> independent component assembly -> GLB / Blender / Articraft revision / URDF.

## 4. Why Direct Whole-Object Generation Is Insufficient
Whole-object generation does not expose stable link boundaries, contact surfaces, section sets, or parent-child attachment frames. It also tends to mix visual plausibility with invalid topology.

## 5. Component-Wise Generation Strategy
Each component is generated or constructed separately, then passed through staged asset states. Component independence is not optional; it is required for URDF and future simulation.

## 6. External Mesh Generation Backends
- ImageGen: creates semantic reference images. It is a reference producer, not a mesh validator.
- Rodin: EXP024 produced six component meshes from references. These are accepted visual production assets, not yet accepted constraint-working assets.
- TRELLIS2: useful for trunk experiments after centerline recovery, but roots-only attempts in EXP018/EXP019 are negative results.
- Procedural geometry: EXP020 produced the current stable roots/trunk interface foundation when neural roots failed.

## 7. Constraint-Ready Mesh Preparation
EXP025 is the active route. Phase 1 built schemas and classifications. Phase 2A produced pot and soil constraint-working assets, but roots and trunk are blocked by fragmentation/ambiguous topology.

## 8. Heterogeneous Geometric Constraints
Interfaces are routed by semantic family: containment, support contact, section-set matching, socket/anchor frames, and point-frame instancing.

## 9. Local Interface Optimization
Preferred repairs are local: section-set alignment, short loft corridors, narrow-band deformation, and link-owned patches. Global Boolean/SDF fusion is forbidden by default.

## 10. Component-Independent Assembly
Meshes remain separate links. One link may contain multiple shells, but that must be represented explicitly rather than hidden by global union.

## 11. URDF And Articraft Output
EXP021 wrote a stable two-link roots/trunk Articraft/URDF result. A six-link EXP024/EXP025 result is not yet production-valid.

## 12. Validation And Failure Recovery
Validation is layered: visual, topology, feature, interface, assembly, and export metrics. Negative results are retained as research evidence.

## 13. Current Stable Implementation
Stable foundation: EXP016 centerline/keep-ring, EXP017 corridor, EXP020 procedural roots/trunk interface, EXP021 two-link writeback. Active route: EXP025 constraint-ready preparation for EXP024 six-component assets.

## 14. Known Limitations
EXP024 production meshes pass Blender presentation rendering but fail or remain ambiguous under constraint topology policies. Bbox proxy metrics must not be treated as interface success.

## 15. Future Direction
Continue EXP025: normalize topology/connectivity, solve pot-to-soil and soil-to-roots, then roots-to-trunk section-set matching, trunk-to-branches anchors, leaves-to-branches parented instancing, global consistency, and only later GitHub preparation.
