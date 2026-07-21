from __future__ import annotations

import argparse
import json
import shutil
import time
import tracemalloc
from pathlib import Path
from typing import Any

from hybrid_articraft.articulation.urdf import export_fixed_joint_urdf
from hybrid_articraft.backends.offline import assert_offline_backend
from hybrid_articraft.geometry.mesh_io import export_scene_glb, load_mesh, read_json, write_json
from hybrid_articraft.integrations.articraft_writeback import write_articraft_revision
from hybrid_articraft.schemas import (
    ArticulationManifest,
    ComponentResult,
    ComponentTask,
    GeometryResult,
    InterfaceConstraint,
    InterfaceResult,
    ProvenanceRecord,
)
from hybrid_articraft.validation.metrics import geometry_metrics


class HybridArticraftSDK:
    def __init__(self, config: dict[str, Any], *, config_path: Path):
        self.config = config
        self.config_path = config_path
        self.repo_root = config_path.resolve().parents[3]
        self.experiment_dir = (self.repo_root / config["experiment_dir"]).resolve()
        self.outputs_dir = self.experiment_dir / "outputs"
        self.reports_dir = self.experiment_dir / "reports"
        self.diagnostics_dir = self.experiment_dir / "diagnostics"
        for path in (self.outputs_dir, self.reports_dir, self.diagnostics_dir):
            path.mkdir(parents=True, exist_ok=True)
        self.provenance = ProvenanceRecord(
            experiment_id=config["experiment_id"],
            source_experiments=config["source_experiments"],
            generator="HybridArticraftSDK",
            online_api_calls=False,
            arbor_called=False,
            trellis2_called=False,
            notes=[
                "exp021 is an SDK packaging, Articraft writeback, and URDF export pass.",
                "Geometry is reused from exp020; trunk is not regenerated.",
            ],
        )

    @classmethod
    def from_config(cls, config_path: str | Path) -> "HybridArticraftSDK":
        path = Path(config_path).resolve()
        return cls(read_json(path), config_path=path)

    def _resolve(self, configured_path: str) -> Path:
        path = Path(configured_path)
        if path.is_absolute():
            return path
        return (self.repo_root / path).resolve()

    def load_component(self, component_id: str, mesh_path: str | Path) -> ComponentResult:
        mesh = load_mesh(Path(mesh_path))
        metrics = geometry_metrics(mesh)
        status = "passed" if metrics.faces > 0 and metrics.nonmanifold_edges == 0 else "failed"
        return ComponentResult(
            component_id=component_id,
            mesh_path=str(Path(mesh_path)),
            metrics=metrics,
            validation_status=status,
            provenance=self.provenance,
            limitations=[] if status == "passed" else ["mesh failed basic topology validation"],
        )

    def extract_interface(self) -> InterfaceResult:
        interface_report = read_json(self._resolve(self.config["inputs"]["exp020_interface_report"]))
        transform = self.config["fixed_joint"]["transform"]
        constraint = InterfaceConstraint(
            parent_link="roots",
            child_link="trunk",
            joint_type="fixed",
            source_ring=self.config["inputs"]["exp020_roots_top_ring_source"],
            target_ring=self.config["inputs"]["exp016_trunk_keep_ring"],
        )
        return InterfaceResult(
            constraint=constraint,
            transform=transform,
            joint_origin_xyz=self.config["fixed_joint"]["origin_xyz"],
            joint_origin_rpy=self.config["fixed_joint"]["origin_rpy"],
            top_mean_error=float(interface_report["top_mean_error"]),
            top_max_error=float(interface_report["top_max_error"]),
            bottom_mean_error=0.0,
            bottom_max_error=0.0,
            roots_trunk_independent=bool(interface_report["roots_and_trunk_independent"]),
            global_union_performed=bool(interface_report["global_union_performed"]),
        )

    def generate_root_crown(self) -> dict[str, Any]:
        report_path = self._resolve(self.config["inputs"]["exp020_root_crown_report"])
        return read_json(report_path)

    def generate_lateral_roots(self) -> dict[str, Any]:
        report_path = self._resolve(self.config["inputs"]["exp020_root_anchor_manifest"])
        return read_json(report_path)

    def solve_interface(self) -> InterfaceResult:
        return self.extract_interface()

    def validate_component(self, component: ComponentResult) -> dict[str, Any]:
        return {
            "component_id": component.component_id,
            "passed": component.validation_status == "passed",
            "metrics": component.metrics.to_dict(),
        }

    def validate_interface(self, interface: InterfaceResult) -> dict[str, Any]:
        passed = (
            interface.top_max_error == 0.0
            and interface.roots_trunk_independent
            and not interface.global_union_performed
        )
        return {"passed": passed, "interface": interface.to_dict()}

    def assemble_links(self) -> ArticulationManifest:
        roots_src = self._resolve(self.config["inputs"]["exp020_roots_final"])
        trunk_src = self._resolve(self.config["inputs"]["exp020_trunk_final"])
        roots_out = self.outputs_dir / "roots_final.ply"
        trunk_out = self.outputs_dir / "trunk_final.ply"
        shutil.copy2(roots_src, roots_out)
        shutil.copy2(trunk_src, trunk_out)
        roots_mesh = load_mesh(roots_out)
        trunk_mesh = load_mesh(trunk_out)
        roots_mesh.export(self.outputs_dir / "roots_final.obj")
        trunk_mesh.export(self.outputs_dir / "trunk_final.obj")
        export_scene_glb(roots_mesh, trunk_mesh, self.outputs_dir / "assembly.glb")
        manifest = ArticulationManifest(
            object_id=self.config["object_id"],
            roots_link="roots",
            trunk_link="trunk",
            joint_name="roots_to_trunk_fixed",
            joint_type="fixed",
            parent_link="roots",
            child_link="trunk",
            roots_mesh=str(roots_out),
            trunk_mesh=str(trunk_out),
            global_union_performed=False,
            roots_trunk_independent=True,
            interface_transform=self.config["fixed_joint"]["transform"],
        )
        manifest.to_json(self.reports_dir / "articulation_manifest.json")
        return manifest

    def write_articraft_revision(self, geometry_task_path: Path, geometry_result_path: Path) -> dict[str, Any]:
        return write_articraft_revision(
            record_path=self._resolve(self.config["articraft"]["record_path"]),
            experiment_dir=self.experiment_dir,
            roots_mesh=self.outputs_dir / "roots_final.ply",
            trunk_mesh=self.outputs_dir / "trunk_final.ply",
            geometry_task_path=geometry_task_path,
            geometry_result_path=geometry_result_path,
            provenance=self.provenance.to_dict(),
        )

    def export_urdf(self) -> Path:
        return export_fixed_joint_urdf(
            output_path=self.outputs_dir / "ficus_roots_trunk.urdf",
            robot_name=self.config["object_id"],
            roots_mesh="roots_final.obj",
            trunk_mesh="trunk_final.obj",
            parent_link="roots",
            child_link="trunk",
            joint_origin_xyz=tuple(self.config["fixed_joint"]["origin_xyz"]),
            joint_origin_rpy=tuple(self.config["fixed_joint"]["origin_rpy"]),
        )

    def build_task(self) -> ComponentTask:
        return ComponentTask(
            object_id=self.config["object_id"],
            component_graph=self.config["component_graph"],
            parent_link="roots",
            child_link="trunk",
            provenance=self.provenance,
            trunk_source=self.config["inputs"]["exp020_trunk_final"],
            roots_generation_strategy="reuse_exp020_procedural_crown_and_lateral_roots",
            interface_source="exp020 top interface reusing exp016 trunk keep ring",
            target_dimensions=self.config["target_dimensions"],
            fixed_joint=self.config["fixed_joint"],
            independent_links_required=True,
            collision_policy=self.config["collision_policy"],
            output_formats=["ply", "glb", "urdf", "json"],
        )

    def run_generate(self) -> GeometryResult:
        start = time.perf_counter()
        tracemalloc.start()
        offline = assert_offline_backend()
        if any(offline.values()):
            raise RuntimeError(f"Unexpected online backend flags: {offline}")

        task = self.build_task()
        task_path = self.reports_dir / "geometry_task.json"
        task.to_json(task_path)

        manifest = self.assemble_links()
        roots_component = self.load_component("roots", manifest.roots_mesh)
        trunk_component = self.load_component("trunk", manifest.trunk_mesh)
        interface = self.solve_interface()

        component_checks = {
            "roots": self.validate_component(roots_component),
            "trunk": self.validate_component(trunk_component),
            "interface": self.validate_interface(interface),
        }
        validation_status = "passed" if all(v["passed"] for v in component_checks.values()) else "failed"
        current, peak = tracemalloc.get_traced_memory()
        runtime = time.perf_counter() - start

        result = GeometryResult(
            object_id=self.config["object_id"],
            roots_mesh_path=manifest.roots_mesh,
            trunk_mesh_path=manifest.trunk_mesh,
            assembly_mesh_path=str(self.outputs_dir / "assembly.glb"),
            transform=self.config["fixed_joint"]["transform"],
            joint_origin={
                "xyz": self.config["fixed_joint"]["origin_xyz"],
                "rpy": self.config["fixed_joint"]["origin_rpy"],
            },
            interface_metrics=interface.to_dict(),
            roots_metrics=roots_component.metrics,
            trunk_metrics=trunk_component.metrics,
            runtime_seconds=runtime,
            peak_memory_gb=peak / (1024**3),
            provenance=self.provenance,
            validation_status=validation_status,
            final_status="sdk_articraft_writeback_success" if validation_status == "passed" else "validation_failure",
            limitations=[
                "This revision covers roots and trunk only; branch and leaf are intentionally out of scope.",
                "URDF collision meshes reuse visual meshes and should be simplified before large-scale simulation.",
            ],
        )
        result_path = self.reports_dir / "geometry_result.json"
        result.to_json(result_path)
        write_json(self.reports_dir / "validation_report.json", component_checks)
        urdf_path = self.export_urdf()
        writeback = self.write_articraft_revision(task_path, result_path)

        final_report = {
            "final_status": result.final_status,
            "geometry_task": str(task_path),
            "geometry_result": str(result_path),
            "urdf_path": str(urdf_path),
            "articraft_writeback": writeback,
            "validation": component_checks,
            "runtime_seconds": runtime,
            "peak_memory_gb_tracemalloc": peak / (1024**3),
            "online_api_calls": False,
            "arbor_called": False,
            "trellis2_called": False,
            "whole_bonsai_production_success_written": False,
        }
        write_json(self.reports_dir / "final_report.json", final_report)
        tracemalloc.stop()
        return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hybrid_articraft")
    sub = parser.add_subparsers(dest="command", required=True)
    generate = sub.add_parser("generate")
    generate.add_argument("--config", required=True)
    args = parser.parse_args(argv)
    if args.command == "generate":
        result = HybridArticraftSDK.from_config(args.config).run_generate()
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        return 0 if result.final_status == "sdk_articraft_writeback_success" else 2
    return 2
