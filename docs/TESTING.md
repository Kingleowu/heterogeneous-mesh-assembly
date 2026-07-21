# Testing

Default core:

```powershell
pytest -q
```

Core marker:

```powershell
pytest -q -m core
```

Current experiments:

```powershell
pytest -q -m current_experiment
```

Optional integration:

```powershell
pytest -q -m integration --run-optional
```

Blender:

```powershell
pytest -q -m blender --run-optional
```

Legacy:

```powershell
pytest -q -m legacy --run-legacy
```

External:

```powershell
pytest -q -m external --run-external
```

All non-paid opt-in suites:

```powershell
pytest -q --run-optional --run-external --run-legacy
```

Paid API tests are never enabled by accident. They require both:

```powershell
$env:HYBRID_ARTICRAFT_RUN_PAID_API = "1"
pytest -q -m paid_api --run-paid-api
```

Supported compile checks:

```powershell
python -m compileall src scripts tests
python -m compileall experiments/exp_025_heterogeneous_mesh_constraint_optimization
```
