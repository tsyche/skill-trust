"""An installed skill must be able to score without this checkout."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).parent.parent
SHIPPED = REPO / "skill" / "scripts" / "scorer.py"
DOCS = ["SKILL.md", "references/integration.md"]


@pytest.mark.parametrize("doc", DOCS)
def test_documented_command_works_with_only_the_skill_installed(tmp_path, doc):
    skills = tmp_path / ".claude" / "skills"
    shutil.copytree(REPO / "skill", skills / "skill-trust")
    (tmp_path / ".claude" / "skill-trust").mkdir()
    shutil.copy(
        REPO / "examples" / "events.sample.jsonl",
        tmp_path / ".claude" / "skill-trust" / "events.jsonl",
    )
    (skills / "demo-skill").mkdir()
    shutil.copy(REPO / "examples" / "trust-manifest.json", skills / "demo-skill")

    text = (REPO / "skill" / doc).read_text()
    command = re.search(r'^ *(python3 "\$\{SKILL_TRUST_SCORER:-.*)$', text, re.MULTILINE).group(1)
    command = command.replace("MANIFEST", "~/.claude/skills/{this-skill}/trust-manifest.json")
    command = command.replace("{this-skill}", "demo-skill").replace("python3", '"$PYTHON"', 1)
    env = {"HOME": str(tmp_path), "PATH": os.environ["PATH"], "PYTHON": sys.executable}
    r = subprocess.run(
        ["sh", "-c", command], env=env, cwd=tmp_path, capture_output=True, text=True, check=False
    )
    assert r.returncode == 0, r.stderr
    assert "demo-skill: NOT YET" in r.stdout


def test_shipped_scorer_is_the_tested_one():
    source = REPO / "src" / "skill_trust" / "scorer.py"
    assert SHIPPED.read_bytes() == source.read_bytes(), (
        "run: cp src/skill_trust/scorer.py skill/scripts/scorer.py"
    )
