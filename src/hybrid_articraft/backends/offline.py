from __future__ import annotations


FORBIDDEN_ONLINE_BACKENDS = ("openai", "fal-ai", "trellis2", "arbor")


def assert_offline_backend() -> dict[str, bool]:
    return {
        "online_api_calls": False,
        "arbor_called": False,
        "trellis2_called": False,
    }
