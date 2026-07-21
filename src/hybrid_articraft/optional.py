from __future__ import annotations

import importlib
from dataclasses import dataclass


@dataclass(frozen=True)
class OptionalDependency:
    module: str
    extra: str
    feature: str


OPTIONAL_DEPENDENCIES: dict[str, OptionalDependency] = {
    "anthropic": OptionalDependency("anthropic", "anthropic", "Anthropic provider integration"),
    "manifold3d": OptionalDependency("manifold3d", "geometry", "manifold mesh repair and boolean operations"),
    "bm25s": OptionalDependency("bm25s", "retrieval", "BM25 retrieval over external Articraft datasets"),
}


class MissingOptionalDependencyError(ImportError):
    """Raised when an explicitly requested optional feature is unavailable."""


def import_optional(module: str, *, extra: str, feature: str):
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        message = (
            f"Feature {feature} requires optional dependency {module}. "
            f"Install with: pip install .[{extra}]"
        )
        raise MissingOptionalDependencyError(message) from exc


def optional_dependency_status() -> dict[str, dict[str, object]]:
    status: dict[str, dict[str, object]] = {}
    for name, dep in OPTIONAL_DEPENDENCIES.items():
        available = importlib.util.find_spec(dep.module) is not None
        status[name] = {
            "module": dep.module,
            "extra": dep.extra,
            "feature": dep.feature,
            "available": available,
            "required_for_core": False,
            "install": f"pip install .[{dep.extra}]",
        }
    return status
