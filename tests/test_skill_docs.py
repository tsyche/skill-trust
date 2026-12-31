"""The skill's instructions must agree with what the scorer really does."""

import re
from pathlib import Path

import pytest

from skill_trust.scorer import wilson_lower

SKILL = Path(__file__).parent.parent / "skill"
SKILL_MD = (SKILL / "SKILL.md").read_text()
SUMMARY = (SKILL / "references" / "integration.md").read_text().split("## 2. End-of-run", 1)[1]
ROWS = re.findall(
    r"^(\S+) +\| (\d+)% \((\d+)\) +\| (\d+)% \((\d+)\) +\| (\d+)% +\| (READY|NOT YET)$",
    SKILL_MD,
    re.MULTILINE,
)


def test_summary_runs_the_documented_scorer_command():
    scorer = re.search(r'python3 "\$\{SKILL_TRUST_SCORER:-[^"]+"', SKILL_MD).group()
    assert scorer in SUMMARY


@pytest.mark.parametrize("status", ["READY", "NOT YET", "NEW", "UNREACHABLE"])
def test_summary_explains_every_status(status):
    assert f"- {status}:" in SUMMARY


def test_dashboard_example_has_rows():
    assert len(ROWS) == 2


@pytest.mark.parametrize("name,rolling,window,alltime,n,threshold,status", ROWS)
def test_dashboard_example_is_possible(name, rolling, window, alltime, n, threshold, status):
    for shown, count in ((int(rolling), int(window)), (int(alltime), int(n))):
        assert shown <= round(100 * wilson_lower(count, count))
    assert (int(rolling) >= int(threshold)) == (status == "READY")
    assert int(threshold) <= 100 * wilson_lower(int(window), int(window))
