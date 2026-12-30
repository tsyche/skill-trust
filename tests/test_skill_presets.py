"""The gates documented in SKILL.md must be ones a skill can actually pass."""

import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from skill_trust.scorer import score

SKILL_MD = (Path(__file__).parent.parent / "skill" / "SKILL.md").read_text()
START = datetime(2026, 1, 1, tzinfo=UTC)
PRESETS = re.findall(r"- (low|medium|high): threshold ([\d.]+), rolling window (\d+)", SKILL_MD)


def perfect_run_status(manifest):
    window = manifest["individual_trust_rules"]["rolling_window"]
    events = [
        {
            "ts": (START + timedelta(hours=i)).isoformat(),
            "skill": manifest["skill"],
            "outcome": "accepted",
        }
        for i in range(window)
    ]
    return score(events, manifest, START + timedelta(days=30)).status


def test_all_three_presets_are_documented():
    assert [name for name, _, _ in PRESETS] == ["low", "medium", "high"]


@pytest.mark.parametrize("name,threshold,window", PRESETS)
def test_perfect_window_reaches_ready_for_preset(name, threshold, window):
    manifest = {
        "skill": name,
        "individual_trust_rules": {
            "threshold": float(threshold),
            "rolling_window": int(window),
            "outcome_weights": {"accepted": 1.0},
        },
    }
    assert perfect_run_status(manifest) == "READY"


def test_schema_example_matches_its_preset_and_can_reach_ready():
    section = SKILL_MD.split("### Manifest schema", 1)[1]
    manifest = json.loads(re.search(r"```json\n(.*?)```", section, re.DOTALL).group(1))
    rules = manifest["individual_trust_rules"]
    presets = {name: (float(t), int(w)) for name, t, w in PRESETS}
    assert (rules["threshold"], rules["rolling_window"]) == presets[manifest["risk_profile"]]
    assert perfect_run_status(manifest) == "READY"
