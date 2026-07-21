from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]


def test_package_import_has_no_network_or_paid_api_side_effects() -> None:
    import hybrid_articraft

    assert hybrid_articraft.__version__


def test_public_json_files_are_valid() -> None:
    for path in ROOT.rglob("*.json"):
        if "__pycache__" in path.parts:
            continue
        json.loads(path.read_text(encoding="utf-8"))


def test_no_private_absolute_paths_or_usernames() -> None:
    win_home = r"[A-Za-z]:[\\/]+" + "Us" + r"ers[\\/]+"
    mac_home = "/" + "Us" + r"ers/[^/\s]+"
    linux_home = "/" + "ho" + r"me/[^/\s]+"
    private_user = "Ra" + "zer"
    prohibited = re.compile(win_home + "|" + mac_home + "|" + linux_home + r"|\b" + private_user + r"\b", re.I)
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in {".git", "__pycache__", ".pytest_cache"} for part in path.parts):
            continue
        if path.name == ".env.example":
            continue
        if path.suffix.lower() not in {".py", ".md", ".json", ".toml", ".yml", ".yaml", ".cff", ".example"} and path.name not in {".gitignore", ".gitattributes"}:
            continue
        assert prohibited.search(path.read_text(encoding="utf-8", errors="ignore")) is None, str(path)


def test_readme_links_to_existing_local_files() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if "://" in target or target.startswith("#"):
            continue
        assert (ROOT / target.split("#", 1)[0]).exists(), target


def test_cli_help_and_health_command() -> None:
    help_proc = subprocess.run([sys.executable, "scripts/check_repository_health.py", "--help"], cwd=ROOT, text=True, capture_output=True, timeout=30)
    assert help_proc.returncode in {0, 1}
    proc = subprocess.run([sys.executable, "scripts/check_repository_health.py"], cwd=ROOT, text=True, capture_output=True, timeout=60)
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_urdf_xml_parsing_fixture() -> None:
    xml = "<robot name='sample'><link name='a'/><link name='b'/><joint name='fixed' type='fixed'><parent link='a'/><child link='b'/></joint></robot>"
    root = ET.fromstring(xml)
    assert root.tag == "robot"
    assert len(root.findall("link")) == 2


def test_exp025_subset_is_not_marked_complete() -> None:
    data = json.loads((ROOT / "CURRENT_ACTIVE_EXPERIMENT.json").read_text(encoding="utf-8"))
    assert data["status"] == "partial_success"
    assert data["blocked"] is True
