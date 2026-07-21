# Experiment Index

| Experiment | Status | Objective | Dependencies | Reader Priority |
|---|---|---|---|---|
| exp_003_routeb_rodin_pot | superseded | Route B Rodin pot/soil/roots/trunk asset pipeline and contact-anchor groundwork. | - | medium |
| exp_004_trellis_section_constraints | superseded | This experiment builds on previous potted-plant records generated in exp_003_routeb_rodin_pot. It reuses existing OpenAI reference images, Rodin generated GLB assets, prompt packs, mesh stats, and reports as seed records | exp_003 | low |
| exp_009_route8_external_trunk_local_interface | validated_success | exp_009_route8_external_trunk_local_interface | exp_003 | low |
| exp_010_route9_schema_guided_reference_parts | validated_success | Route 9 schema-guided reusable component assembly preview. | exp_003, exp_009 | low |
| exp_011_route9_production_keep_ring | blocked | exp_011_route9_production_keep_ring | exp_010 | low |
| exp_012_route9_regenerate_trunk | blocked | exp_012_route9_regenerate_trunk | exp_011 | low |
| exp_013_route9_semantic_trunk_validation | blocked | exp_013_route9_semantic_trunk_validation | exp_012 | low |
| exp_014_route9_candidate003_trunk_retry | negative_result | exp_014_route9_candidate003_trunk_retry | exp_012 | low |
| exp_015_route9_validate_semantic_gate | validated_success | exp_015_route9_validate_semantic_gate | exp_014 | low |
| exp_016_route9_centerline_section_reconstruction | validated_success | Recover credible centerline and keep-ring from trunk candidate. | exp_015 | high |
| exp_017_route9_credible_ring_interface_assembly | validated_success | exp_017 Route 9 Credible Ring Interface Assembly | exp_016 | high |
| exp_018_route9_regenerate_roots | negative_result | exp_018 Route 9 Regenerate Roots | exp_016, exp_017 | low |
| exp_019_route9_long_roots_recovery_and_assembly | negative_result | exp_019 Route 9 Long Roots Recovery and Assembly | exp_018 | low |
| exp_020_route9_hybrid_procedural_root_crown | validated_success | Create procedural root crown after neural roots route failed. | exp_016, exp_017, exp_019 | high |
| exp_021_articraft_geometry_sdk_writeback | validated_success | exp_021_articraft_geometry_sdk_writeback | exp_020 | medium |
| exp_022_showcase_ficus_mvp | validated_success | exp_022_showcase_ficus_mvp | exp_020, exp_021 | medium |
| exp_023_componentwise_reference_constrained_assembly | superseded | exp_023 Phase A Offline Baseline | exp_020, exp_022 | medium |
| exp_024_full_rodin_componentwise_ficus | blocked | Full six-component Rodin component-wise bonsai experiment. | exp_023 | high |
| exp_025_heterogeneous_mesh_constraint_optimization | partial_success | Heterogeneous constraint optimization and constraint-ready preparation. | exp_024 | high |

Machine-readable index: `reports/experiment_index.json`.
