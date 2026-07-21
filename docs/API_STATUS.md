# API Status

| Module/API | Status | Purpose | Dependencies | Deterministic | Side effects | Limitations |
|---|---|---|---|---:|---|---|
| `hybrid_articraft.geometry.ring_correspondence` | stable_public | ring resampling, winding, cyclic shift | NumPy | yes | none | local geometric proxy only |
| `hybrid_articraft.geometry.corridor` | experimental_public | dual-boundary corridor mesh | NumPy, trimesh | yes | none | not universal remeshing |
| `hybrid_articraft.articulation.urdf` | stable_public | fixed-joint URDF export helpers | stdlib | yes | writes requested file | minimal URDF subset |
| `hybrid_articraft.validation.metrics` | experimental_public | mesh metrics | NumPy, trimesh | yes | none | depends on mesh quality |
| `hybrid_articraft.optional` | stable_public | optional dependency gates | stdlib | yes | imports requested optional module only when called | no package install by itself |
| `hybrid_articraft.repository_health` | stable_public | public repository health checks | stdlib, pytest subprocess | yes | writes report | repository-local only |
| `HybridArticraftSDK` | planned_only | private Articraft writeback SDK | Articraft private context | yes | writes revisions | not exported as public default API |
