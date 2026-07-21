# Optional Dependencies

Core installation keeps provider and heavyweight geometry dependencies optional.

| Extra | Package | Feature | Core required |
|---|---|---|---:|
| `anthropic` | `anthropic` | Anthropic provider integration | no |
| `geometry` | `manifold3d` | manifold booleans/repair | no |
| `retrieval` | `bm25s` | BM25 retrieval over external data | no |
| `blender` | external Blender executable | production rendering/integration tests | no |
| `dev` | `pytest` | local tests | no runtime |

Optional feature code should import through an explicit boundary. Missing optional dependencies must raise actionable errors such as `Feature X requires optional dependency Y. Install with: pip install .[feature_name]`.
