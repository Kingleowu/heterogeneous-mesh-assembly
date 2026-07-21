from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


def _jsonable(value: Any) -> Any:
    if isinstance(value, Path):
        return value.as_posix()
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


class JsonDataclassMixin:
    def to_dict(self) -> dict[str, Any]:
        return _jsonable(asdict(self))

    def to_json(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def from_dict(cls, payload: dict[str, Any]):
        return cls(**payload)

    @classmethod
    def from_json(cls, path: str | Path):
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


@dataclass
class ProvenanceRecord(JsonDataclassMixin):
    experiment_id: str
    source_experiments: list[str]
    generator: str
    online_api_calls: bool
    arbor_called: bool
    trellis2_called: bool
    notes: list[str] = field(default_factory=list)


@dataclass
class GeometryMetrics(JsonDataclassMixin):
    vertices: int
    faces: int
    edges: int
    watertight: bool
    winding_consistent: bool
    component_count: int
    boundary_edges: int
    nonmanifold_edges: int
    bounds: list[list[float]]
    extents: list[float]


@dataclass
class InterfaceConstraint(JsonDataclassMixin):
    parent_link: str
    child_link: str
    joint_type: str
    source_ring: str
    target_ring: str
    independent_links_required: bool = True
    disable_parent_child_collision_recommended: bool = True


@dataclass
class InterfaceResult(JsonDataclassMixin):
    constraint: InterfaceConstraint
    transform: list[list[float]]
    joint_origin_xyz: list[float]
    joint_origin_rpy: list[float]
    top_mean_error: float
    top_max_error: float
    bottom_mean_error: float
    bottom_max_error: float
    roots_trunk_independent: bool
    global_union_performed: bool


@dataclass
class ComponentTask(JsonDataclassMixin):
    object_id: str
    component_graph: dict[str, Any]
    parent_link: str
    child_link: str
    provenance: ProvenanceRecord
    trunk_source: str
    roots_generation_strategy: str
    interface_source: str
    target_dimensions: dict[str, Any]
    fixed_joint: dict[str, Any]
    independent_links_required: bool
    collision_policy: dict[str, Any]
    output_formats: list[str]


@dataclass
class ComponentResult(JsonDataclassMixin):
    component_id: str
    mesh_path: str
    metrics: GeometryMetrics
    validation_status: str
    provenance: ProvenanceRecord
    limitations: list[str] = field(default_factory=list)


@dataclass
class ArticulationManifest(JsonDataclassMixin):
    object_id: str
    roots_link: str
    trunk_link: str
    joint_name: str
    joint_type: str
    parent_link: str
    child_link: str
    roots_mesh: str
    trunk_mesh: str
    global_union_performed: bool
    roots_trunk_independent: bool
    interface_transform: list[list[float]]


@dataclass
class GeometryResult(JsonDataclassMixin):
    object_id: str
    roots_mesh_path: str
    trunk_mesh_path: str
    assembly_mesh_path: str
    transform: list[list[float]]
    joint_origin: dict[str, list[float]]
    interface_metrics: dict[str, Any]
    roots_metrics: GeometryMetrics
    trunk_metrics: GeometryMetrics
    runtime_seconds: float
    peak_memory_gb: float
    provenance: ProvenanceRecord
    validation_status: str
    final_status: str
    limitations: list[str]
