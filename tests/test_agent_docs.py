from pathlib import Path

REPO = Path(__file__).parent.parent


def test_agent_files_are_identical():
    agents, claude = REPO / "AGENTS.md", REPO / "CLAUDE.md"
    assert agents.read_bytes() == claude.read_bytes(), "run: cp AGENTS.md CLAUDE.md"
