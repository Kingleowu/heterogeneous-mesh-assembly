# Reproduction

Run the included public checks:

```bash
python -m pip install -e .[dev]
pytest -q
python -m compileall src scripts tests
python scripts/check_repository_health.py
```

The included EXP025 subset is documentation/schema oriented and uses synthetic tests. Raw provider outputs and large meshes are intentionally excluded.
