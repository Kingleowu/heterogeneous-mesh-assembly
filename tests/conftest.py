from __future__ import annotations

import os
import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--run-paid-api", action="store_true", default=False)


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    paid_enabled = config.getoption("--run-paid-api") and os.environ.get("HYBRID_ARTICRAFT_RUN_PAID_API") == "1"
    for item in items:
        if "paid_api" in item.keywords and not paid_enabled:
            item.add_marker(pytest.mark.skip(reason="paid API tests require flag and HYBRID_ARTICRAFT_RUN_PAID_API=1"))
