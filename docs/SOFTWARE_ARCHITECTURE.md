# Software Architecture

Current source map is recorded in `reports/code_architecture_map.json`.

Target package layout:

```text
src/hybrid_articraft/
  assets/
  geometry/
  constraints/
    features/
    solvers/
    validation/
    repair/
  assembly/
  generation/
  rendering/
  articraft/
  urdf/
  reporting/
  common/
```

Current canonical modules:

- `src/hybrid_articraft/sdk.py`
- `src/hybrid_articraft/__init__.py`
- `src/hybrid_articraft/__main__.py`
- `src/hybrid_articraft/articulation/urdf.py`
- `src/hybrid_articraft/articulation/__init__.py`
- `src/hybrid_articraft/backends/offline.py`
- `src/hybrid_articraft/backends/__init__.py`
- `src/hybrid_articraft/geometry/corridor.py`
- `src/hybrid_articraft/geometry/curve_sweep.py`
- `src/hybrid_articraft/geometry/diagnostics.py`
- `src/hybrid_articraft/geometry/interface_validation.py`
- `src/hybrid_articraft/geometry/local_deformation.py`
- `src/hybrid_articraft/geometry/local_implicit_fusion.py`
- `src/hybrid_articraft/geometry/mesh_io.py`
- `src/hybrid_articraft/geometry/organic_surface.py`
- `src/hybrid_articraft/geometry/procedural_crown.py`
- `src/hybrid_articraft/geometry/ring_correspondence.py`
- `src/hybrid_articraft/geometry/roots_validation.py`
- `src/hybrid_articraft/geometry/root_anchor_generator.py`
- `src/hybrid_articraft/geometry/__init__.py`
- `src/hybrid_articraft/integrations/articraft_writeback.py`
- `src/hybrid_articraft/integrations/__init__.py`
- `src/hybrid_articraft/schemas/__init__.py`
- `src/hybrid_articraft/validation/metrics.py`
- `src/hybrid_articraft/validation/__init__.py`

Legacy and experiment-local scripts should not be destructively migrated yet. Recommended next step is to lift EXP025 constraint-preparation utilities into `src/hybrid_articraft/constraints/` after Phase 2B stabilizes.
