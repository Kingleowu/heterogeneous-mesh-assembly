from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WIN_HOME = r"[A-Za-z]:[\\/]+" + "Us" + r"ers[\\/]+"
MAC_HOME = "/" + "Us" + r"ers/[^/\s]+"
LINUX_HOME = "/" + "ho" + r"me/[^/\s]+"
PRIVATE_USER = "Ra" + "zer"
PROHIBITED = [re.compile(WIN_HOME, re.I), re.compile(r"\b" + PRIVATE_USER + r"\b", re.I), re.compile(MAC_HOME, re.I), re.compile(LINUX_HOME, re.I)]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def main() -> int:
    failures = []
    for rel in ["CURRENT_ACTIVE_EXPERIMENT.json", "config/schema_registry.json", "config/status_taxonomy.json", "PUBLIC_EXPORT_MANIFEST.json"]:
        path = ROOT / rel
        if not path.exists():
            failures.append({"path": rel, "issue": "missing"})
            continue
        try:
            json.loads(read(path))
        except Exception as exc:
            failures.append({"path": rel, "issue": "invalid_json", "error": str(exc)})
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in {".git", "__pycache__", ".pytest_cache"} for part in path.parts):
            continue
        if path.suffix.lower() not in {".py", ".md", ".json", ".toml", ".yml", ".yaml", ".cff", ".example"} and path.name not in {".gitignore", ".gitattributes"}:
            continue
        text = read(path)
        for pattern in PROHIBITED:
            if pattern.search(text):
                failures.append({"path": path.relative_to(ROOT).as_posix(), "issue": "private_path_or_username"})
    collect = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=ROOT, text=True, capture_output=True, timeout=60)
    if collect.returncode != 0:
        failures.append({"command": "pytest --collect-only -q", "issue": "collection_failed"})
    report = {"generated_at": datetime.now().isoformat(timespec="seconds"), "core_status": "failed" if failures else "passed", "failures": failures}
    out = ROOT / "reports" / "repository_health_current.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"core_status": report["core_status"], "output": "reports/repository_health_current.json"}, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
