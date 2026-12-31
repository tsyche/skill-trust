# skill-trust

## TL;DR

Deterministic trust scoring for interactive LLM skills: a stdlib-only Python scorer, plus the skill definition that logs the events. See [README.md](README.md) for behavior and the event schema, and [ROADMAP.md](ROADMAP.md) for open work.

## Commands

Run all of these before a commit; CI runs the first three.

- `uv run --with ruff ruff check .`
- `uv run --with ruff ruff format --check .`
- `uv run --with pytest pytest -q`
- `python3 scripts/check_install.py` shows drift between the installed skill and `skill/`. It is read-only.

## Files kept identical

Tests fail if either pair differs.

| Edit this | Then run |
|---|---|
| `src/skill_trust/scorer.py` | `cp src/skill_trust/scorer.py skill/scripts/scorer.py` |
| `AGENTS.md` | `cp AGENTS.md CLAUDE.md` |

## Installed skill versus repo

- `skill/` is the source. The live copy is `~/.claude/skills/skill-trust`, and changing one does not change the other.
- Change `skill/` first, then copy the same change to the installed skill.
- The installed `SKILL.md` has a local `## Model preflight` section that calls a script this repo does not ship. Never copy it into `skill/`, and never overwrite the installed `SKILL.md` with the repo's.

## Invariants

- The scorer does all arithmetic. Skill text never asks a model to calculate a score.
- The scorer and `trust-log.py` use only the standard library, because installed skills run them with plain `python3` (3.11 or newer).
- `events.jsonl` is append-only and personal. Never edit or commit it; `examples/` holds synthetic data only.
- Example scores and presets in `skill/` must be ones the scorer can produce. Tests check them.

## Roadmap

Move finished items to [docs/ledger/ROADMAP_SHIPPED.md](docs/ledger/ROADMAP_SHIPPED.md) in the same change.
