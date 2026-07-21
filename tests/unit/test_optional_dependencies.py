from __future__ import annotations

import importlib.util

import pytest

from hybrid_articraft.optional import MissingOptionalDependencyError, import_optional, optional_dependency_status


@pytest.mark.core
def test_optional_status_does_not_require_optional_imports() -> None:
    status = optional_dependency_status()
    assert {"anthropic", "manifold3d", "bm25s"}.issubset(status)
    assert all(entry["required_for_core"] is False for entry in status.values())


@pytest.mark.core
def test_missing_optional_dependency_error_is_actionable() -> None:
    if importlib.util.find_spec("definitely_missing_hybrid_articraft_optional_dep") is not None:
        pytest.skip("sentinel optional dependency unexpectedly exists")
    with pytest.raises(MissingOptionalDependencyError, match=r"pip install \.\[demo_extra\]"):
        import_optional(
            "definitely_missing_hybrid_articraft_optional_dep",
            extra="demo_extra",
            feature="demo optional feature",
        )
