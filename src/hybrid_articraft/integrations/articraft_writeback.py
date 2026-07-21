from __future__ import annotations

import datetime as _dt
import json
import shutil
from pathlib import Path
from typing import Any

from hybrid_articraft.geometry.mesh_io import write_json


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _next_revision_id(revisions_dir: Path) -> str:
    max_idx = 0
    for child in revisions_dir.glob("rev_*"):
        try:
            max_idx = max(max_idx, int(child.name.split("_")[1]))
        except (IndexError, ValueError):
            continue
    return f"rev_{max_idx + 1:06d}"


def _model_py() -> str:
    return '''from __future__ import annotations

from sdk import ArticulatedObject, ArticulationType, Mesh, Origin, mesh_from_input


def _input_mesh(name: str) -> Mesh:
    registered = mesh_from_input(name)
    return Mesh(filename=registered.filename, name=registered.name, scale=(1.0, 1.0, 1.0), materialized_path=registered.materialized_path)


def build_model() -> ArticulatedObject:
    model = ArticulatedObject(name="ficus_bonsai_002_route9_roots_trunk_sdk_writeback")
    roots_mat = model.material("route9_procedural_roots_brown", rgba=(0.34, 0.22, 0.12, 1.0))
    trunk_mat = model.material("route9_preserved_trunk_brown", rgba=(0.27, 0.17, 0.10, 1.0))

    roots = model.part("roots")
    roots.visual(_input_mesh("route9_roots_final.obj"), origin=Origin(), material=roots_mat, name="route9_procedural_roots")

    trunk = model.part("trunk")
    trunk.visual(_input_mesh("route9_trunk_final.obj"), origin=Origin(), material=trunk_mat, name="route9_preserved_trunk_with_crown_interface")

    model.articulation("roots_to_trunk_fixed", ArticulationType.FIXED, parent=roots, child=trunk, origin=Origin())
    return model


object_model = build_model()
'''


def write_articraft_revision(
    *,
    record_path: Path,
    experiment_dir: Path,
    roots_mesh: Path,
    trunk_mesh: Path,
    geometry_task_path: Path,
    geometry_result_path: Path,
    provenance: dict[str, Any],
) -> dict[str, Any]:
    record_path = record_path.resolve()
    report_path = experiment_dir / "reports" / "writeback_report.json"
    if report_path.exists():
        existing = _read_json(report_path)
        rev_dir = record_path / "revisions" / existing["revision_id"]
        model_path = rev_dir / "model.py"
        if (
            rev_dir.exists()
            and (rev_dir / "inputs" / "route9_roots_final.obj").exists()
            and (rev_dir / "inputs" / "route9_trunk_final.obj").exists()
            and model_path.exists()
            and "route9_roots_final.obj" in model_path.read_text(encoding="utf-8")
            and "object_model = build_model()" in model_path.read_text(encoding="utf-8")
        ):
            return existing

    record_json_path = record_path / "record.json"
    record = _read_json(record_json_path)
    revisions_dir = record_path / "revisions"
    stale_existing = _read_json(report_path) if report_path.exists() else None
    revision_id = stale_existing["revision_id"] if stale_existing else _next_revision_id(revisions_dir)
    revision_dir = revisions_dir / revision_id
    inputs_dir = revision_dir / "inputs"
    traces_dir = revision_dir / "traces"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    traces_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(roots_mesh, inputs_dir / "route9_roots_final.ply")
    shutil.copy2(trunk_mesh, inputs_dir / "route9_trunk_final.ply")
    roots_obj = roots_mesh.with_suffix(".obj")
    trunk_obj = trunk_mesh.with_suffix(".obj")
    if roots_obj.exists():
        shutil.copy2(roots_obj, inputs_dir / "route9_roots_final.obj")
    if trunk_obj.exists():
        shutil.copy2(trunk_obj, inputs_dir / "route9_trunk_final.obj")
    shutil.copy2(geometry_task_path, inputs_dir / "route9_geometry_task.json")
    shutil.copy2(geometry_result_path, inputs_dir / "route9_geometry_result.json")

    created_at = _dt.datetime.now(_dt.UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    prompt_text = (
        "Route 9 SDK writeback: fixed-joint roots/trunk assembly using exp020 procedural roots, "
        "exp016/017 preserved trunk interface, and independent mesh links."
    )
    _write_text(revision_dir / "prompt.txt", prompt_text + "\n")
    _write_text(revision_dir / "model.py", _model_py())
    write_json(
        revision_dir / "provenance.json",
        {
            **provenance,
            "articraft_revision_id": revision_id,
            "parent_revision_id": record.get("active_revision_id"),
            "roots_mesh": "inputs/route9_roots_final.obj",
            "trunk_mesh": "inputs/route9_trunk_final.obj",
        },
    )

    rel = lambda path: str(path.relative_to(record_path)).replace("\\", "/")
    revision = {
        "schema_version": 1,
        "record_id": record["record_id"],
        "revision_id": revision_id,
        "created_at": created_at,
        "prompt_kind": "single_prompt",
        "prompt_sha256": None,
        "source": record.get("source", {}),
        "generation": {
            "provider": "manual",
            "model_id": "ficus-bonsai-002-route9-sdk-roots-trunk",
            "thinking_level": "none",
            "openai_transport": None,
            "openai_reasoning_summary": None,
            "max_turns": 0,
            "max_cost_usd": 0.0,
        },
        "artifacts": {
            "prompt_txt": rel(revision_dir / "prompt.txt"),
            "prompt_series_json": None,
            "model_py": rel(revision_dir / "model.py"),
            "provenance_json": rel(revision_dir / "provenance.json"),
            "cost_json": None,
            "inputs_dir": rel(inputs_dir),
            "traces_dir": rel(traces_dir),
        },
        "hashes": {"prompt_sha256": None, "model_py_sha256": None},
        "run_summary": {
            "turn_count": 0,
            "tool_call_count": 0,
            "compile_attempt_count": 0,
            "final_status": "sdk_articraft_writeback_success",
        },
        "parent": {"record_id": record["record_id"], "revision_id": record.get("active_revision_id")},
        "seed": None,
        "inherited_inputs": [],
        "regenerated_inputs": {
            "route9_roots_final.obj": "exp020 procedural central root crown plus lateral roots, OBJ for Articraft compiler compatibility",
            "route9_trunk_final.obj": "exp020 trunk final reusing exp016/017 preserved trunk interface, OBJ for Articraft compiler compatibility",
            "route9_roots_final.ply": "PLY copy retained for geometry SDK interchange",
            "route9_trunk_final.ply": "PLY copy retained for geometry SDK interchange",
            "route9_geometry_task.json": "HybridArticraftSDK task manifest",
            "route9_geometry_result.json": "HybridArticraftSDK validation result",
        },
    }
    write_json(revision_dir / "revision.json", revision)

    record["active_revision_id"] = revision_id
    record["model_id"] = "ficus-bonsai-002-route9-sdk-roots-trunk"
    record["display"] = {
        "title": "ficus bonsai 002 Route 9 SDK roots-trunk writeback",
        "prompt_preview": prompt_text,
    }
    record["artifacts"] = revision["artifacts"]
    write_json(record_json_path, record)

    report = {
        "revision_id": revision_id,
        "record_path": str(record_path),
        "revision_path": str(revision_dir),
        "inputs_dir": str(inputs_dir),
        "model_py": str(revision_dir / "model.py"),
        "revision_json": str(revision_dir / "revision.json"),
        "provenance_json": str(revision_dir / "provenance.json"),
        "record_active_revision_id": revision_id,
    }
    write_json(report_path, report)
    return report
