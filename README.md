# Heterogeneous Mesh Assembly

A constraint-based framework for assembling independently generated 3D components using heterogeneous geometric interfaces with structured GLB and URDF output.

## Overview

This repository contains the public, sanitized subset of a Hybrid Articraft research project. It focuses on reusable geometry utilities, interface representations, validation policies, and a partial EXP025 case study for constraint-ready component preparation.

## Research Motivation

Direct text-to-3D or image-to-3D generation can produce appealing monolithic meshes, but those meshes rarely expose stable link boundaries, contact footprints, section sets, or attachment frames. This project studies a component-wise alternative that keeps generated parts independent and validates interfaces explicitly.

## Main Technical Idea

Independently generated components are converted through raw, clean, production, and constraint-ready stages. Each parent-child interface is routed to a solver family that matches its semantic relation: containment, support contact, section-set matching, socket attachment, or point-frame instancing.

## Pipeline

```mermaid
flowchart LR
  A["User Objective"] --> B["Component Decomposition"]
  B --> C["Reference Generation"]
  C --> D["External Mesh Generation"]
  D --> E["Raw / Clean / Production Assets"]
  E --> F["Constraint-Ready Preparation"]
  F --> G["Feature Extraction"]
  G --> H["Constraint Router"]
  H --> I["Interface-Specific Solver"]
  I --> J["Local Repair"]
  J --> K["Validation"]
  K --> L["Independent Assembly"]
  L --> M["GLB / URDF"]
```

## Heterogeneous Interface Taxonomy

```mermaid
flowchart TD
  Pot --> Soil
  Soil --> Roots
  Roots --> Trunk
  Trunk --> Branches
  Branches --> Leaves
```

## Current Implementation Status

The public subset includes validated core utilities, synthetic tests, documentation, and an EXP025 partial case study. EXP025 Phase 1 is complete and Phase 2A is partial: pot and soil preparation succeeded, while roots and trunk remain blocked by topology and semantic feature readiness.

## Repository Structure

- `src/hybrid_articraft/`: reusable Python package subset.
- `scripts/`: lightweight health CLI wrapper.
- `config/`: canonical schema and status registries.
- `tests/`: public synthetic/core tests.
- `docs/`: sanitized technical documentation.
- `experiments/`: sanitized EXP024/EXP025 summaries.
- `examples/ficus_bonsai/`: minimal reproduction notes.

## Installation

```bash
python -m pip install -e .[dev]
```

## Quick Start

```bash
pytest -q
python scripts/check_repository_health.py
```

## Testing

Public tests use only synthetic fixtures and local files. They do not require API keys, Blender, raw provider outputs, or private datasets.

## Reproducing the Included EXP025 Subset

See `experiments/exp_025_heterogeneous_constraints/README.md`. The subset documents schemas and partial reports only; it does not include raw meshes or provider outputs.

## External Generation Backends

OpenAI image generation, Rodin, TRELLIS2, fal.ai, and Blender are described as external optional systems. They are not invoked by import, tests, or repository-health checks.

## Asset Policy

Large meshes, raw provider outputs, caches, records, and uncertain-license assets are excluded. See `docs/ASSET_POLICY.md`.

## Limitations

This is not a universal mesh repair system, not a production-ready articulation package, and not a completed six-interface bonsai assembly. EXP025 does not claim successful roots-to-trunk production solving.

## Roadmap

1. Stabilize constraint-ready connectivity normalization.
2. Complete roots/trunk feature extraction.
3. Add public examples with small redistributable assets.
4. Add optional Blender integration tests.
5. Prepare a release after license and asset review.

## Citation

See `CITATION.cff`.

## License

Original project code in this staged public release is licensed under Apache-2.0. This does not relicense third-party dependencies, external services, or generated assets; see `LICENSE_REVIEW.md` and `THIRD_PARTY_NOTICES.md`.

## Acknowledgments

This research references NumPy, trimesh, Blender, Articraft concepts, and optional external generation providers. Third-party systems are not bundled unless explicitly listed.
