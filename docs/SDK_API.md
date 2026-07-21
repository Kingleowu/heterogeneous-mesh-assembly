# SDK API

| API | Purpose | Current Status | Source |
|---|---|---|---|
| load_asset | load mesh/scene with provenance | planned wrapper; mesh IO exists | `src/hybrid_articraft/geometry/mesh_io.py` |
| inspect_topology | component and edge metrics | partially implemented | `experiments/exp_025_heterogeneous_mesh_constraint_optimization/scripts/run_exp025.py` |
| normalize_connectivity | derive constraint-working topology | partially implemented | `EXP025 Phase 2A` |
| extract_centerline | longitudinal structure | experimentally implemented | `EXP016 scripts/reports` |
| extract_section_set | candidate section windows | partially implemented | `EXP016/EXP025 planned` |
| extract_contact_footprint | support contact features | planned | `EXP025 Phase 2B` |
| extract_contour | ordered 2D boundary | partially implemented | `EXP017/EXP025` |
| extract_anchor_frame | branch/leaf parent frame | planned | `EXP025 Phase 4` |
| solve_containment | pot-to-soil | planned | `EXP025 Phase 2B` |
| solve_support_contact | soil-to-roots | planned | `EXP025 Phase 2B` |
| solve_section_set_match | roots-to-trunk | partially implemented | `EXP016/EXP017` |
| build_section_loft_connector | local connector | partially implemented | `src/hybrid_articraft/geometry/corridor.py` |
| deform_interface_band | local deformation | partially implemented | `src/hybrid_articraft/geometry/local_deformation.py` |
| solve_socket_attachment | trunk-to-branches | planned | `EXP025 Phase 4` |
| place_point_frame_instances | branches-to-leaves | planned | `EXP025 Phase 4` |
| validate_interface | metrics/gates | partially implemented | `src/hybrid_articraft/geometry/interface_validation.py` |
| assemble_components | compose independent links | partially implemented | `EXP022/EXP024 scripts` |
| export_glb | GLB export | implemented via trimesh/Blender scripts | `experiment scripts` |
| export_urdf | URDF export | implemented | `src/hybrid_articraft/articulation/urdf.py` |
| write_articraft_revision | Articraft writeback | implemented for roots/trunk | `src/hybrid_articraft/integrations/articraft_writeback.py` |
