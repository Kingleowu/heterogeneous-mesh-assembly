# Environment Setup

Minimal development setup:

```powershell
python -m pip install -e .[dev]
pytest -q
```

Optional features are installed only when needed:

```powershell
python -m pip install -e .[geometry]
python -m pip install -e .[retrieval]
python -m pip install -e .[anthropic]
```

Blender-dependent rendering tests require a local Blender installation and are excluded from default tests. No lockfile strategy is established yet; public release preparation should choose between a lightweight constraints file and a fully locked environment after the supported boundary stabilizes.

Do not add local path dependencies or credentials to `pyproject.toml`.
