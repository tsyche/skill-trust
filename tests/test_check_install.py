"""The install check must report real drift and allow only the local section."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).parent.parent
SCRIPT = REPO / "scripts" / "check_install.py"
PREFLIGHT = "## Model preflight\n\nRun the local check.\n\n"


def check(path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True, check=False
    )


@pytest.fixture
def installed(tmp_path):
    target = tmp_path / "skill-trust"
    shutil.copytree(REPO / "skill", target)
    return target


def edit(path, change):
    path.write_text(change(path.read_text()))


def test_same_files_match(installed):
    assert check(installed).returncode == 0


def test_local_preflight_and_hidden_files_are_allowed(installed):
    edit(installed / "SKILL.md", lambda s: s.replace("\n## ", f"\n{PREFLIGHT}## ", 1))
    (installed / ".DS_Store").write_bytes(b"\xff\x00")
    r = check(installed)
    assert r.returncode == 0, r.stdout


def test_change_after_the_preflight_is_reported(installed):
    edit(installed / "SKILL.md", lambda s: s.replace("\n## ", f"\n{PREFLIGHT}## Drifted ", 1))
    r = check(installed)
    assert r.returncode == 1
    assert "+## Drifted " in r.stdout


def test_missing_and_extra_files_are_reported(installed):
    (installed / "scripts" / "trust-log.py").unlink()
    (installed / "extra.md").write_text("x\n")
    r = check(installed)
    assert r.returncode == 1
    assert "only in repo: scripts/trust-log.py" in r.stdout
    assert "only in installed: extra.md" in r.stdout


def test_skill_not_installed(tmp_path):
    r = check(tmp_path / "absent")
    assert r.returncode == 2
    assert "no installed skill" in r.stderr
