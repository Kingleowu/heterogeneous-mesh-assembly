# Geometry Representations

| Representation | Purpose | Producer | Consumer | Validity Conditions | May Be Modified |
|---|---|---|---|---|---|
| raw mesh | preserve backend output | Rodin/TRELLIS2/procedural | cleanup | provenance intact | no |
| clean mesh | remove obvious backend artifacts | cleanup scripts | production stage | no destructive semantic loss | derived only |
| production mesh | visual/renderable asset | cleanup/render pass | presentation, Phase 1 source | visual acceptance | no in EXP025 |
| visual mesh | presentation quality | Blender pipeline | reports/PPT | solid render, materials | derived only |
| constraint-working mesh | solver input | EXP025 Phase 2A | feature extraction | semantic features recoverable | yes, under EXP025 derived/ |
| collision mesh | simplified collision/proxy | future pass | URDF/simulation | conservative collision | future derived |
| section set | ordered candidate cross sections | feature extractor | section solver | compact, stable, confidence-ranked | regenerated |
| ordered ring | resampled contour | section extractor | correspondence/loft | closed, winding known | regenerated |
| centerline | longitudinal structure | centerline extractor | frames/sections | stable and semantic | regenerated |
| local frame | orientation at feature | frame extractor | solvers | right-handed, low twist | regenerated |
| anchor | point/frame attachment | feature extractor | socket/leaf solvers | parent owned | regenerated |
| socket | local receiving feature | socket extractor | branch/trunk solver | bounded and semantic | regenerated |
| contact footprint | support/contact region | contact extractor | support solver | not min-vertex only | regenerated |
| contour | 2D boundary | feature extractor | containment/contact | ordered or confidence-scored | regenerated |
| local connector | owned seam patch | loft/repair solver | assembly | link-owned, local only | derived only |
| local implicit patch | optional local repair | future solver | ablation | bounded, not global | future derived |
| URDF link mesh | independent link geometry | assembly/export | simulator/Articraft | separate links | derived/exported |

Important distinctions:

- Visual validity is not topology validity.
- Index connectivity is not geometric connectivity.
- One URDF link may contain multiple shells.
- A multi-shell mesh is not necessarily fragmented.
- Exact ring alignment does not imply semantic correctness.
