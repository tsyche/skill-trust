# Shipped Roadmap Items

## TL;DR

Compact index of completed roadmap work followed by the original entries. Active work is in [ROADMAP.md](../../ROADMAP.md).

## Shipped index

- [x] 2026-12-31 — Preview rule changes in the scorer; park export and collective scoring
- [x] 2026-12-31 — Add AGENTS.md and CLAUDE.md
- [x] 2026-12-31 — Make the scorer work outside this checkout
- [x] 2026-12-31 — Check the installed skill against the repo
- [x] 2026-12-31 — Handle a missing event log
- [x] 2026-12-30 — Use the scorer for the end-of-run summary
- [x] 2026-12-30 — Make the wizard presets reachable

## Archived entries

### 2026-12-31 — Preview rule changes in the scorer; park export and collective scoring

The roadmap item was "Move export and the configure wizard from prose into code". Only the wizard's impact preview was built, as `--threshold`, `--window` and `--weights` on the scorer; `recalc` uses it too. The wizard's questions stay prose. Export and collective scoring were [parked](../plans/export-and-collective-scoring.md) because nothing used them.

Original entry:

- Both are still instructions that a model interprets. Export includes the stability and snooze checks.
- Collective scoring is also only described; nothing implements it.
- ~4-8 hours

### 2026-12-31 — Add AGENTS.md and CLAUDE.md

The two files are identical, and [test_agent_docs.py](../../tests/test_agent_docs.py) fails if they differ.

Original entry:

- The repo has no agent instructions. They should cover the test commands and the installed-versus-repo split.
- ~0.5 hour

### 2026-12-31 — Make the scorer work outside this checkout

The skill now ships a copy of the scorer in `skill/scripts/` and uses it by default; `SKILL_TRUST_SCORER` still overrides it. The original stays in `src/` because the `skill-trust` command and older installs use that path. [test_installed_scorer.py](../../tests/test_installed_scorer.py) runs the documented commands from an install without this repo and checks that the two files are identical.

Original entry:

- The skill looks for the scorer at `~/Repos/skill-trust` unless `SKILL_TRUST_SCORER` is set, so other installs cannot score.
- Done when an installed skill can find the scorer on a machine without that path.
- ~2 hours

### 2026-12-31 — Check the installed skill against the repo

Run `python3 scripts/check_install.py`. It is read-only and exits 0 for a match, 1 for differences and 2 when the skill is not installed. It ignores hidden files. [test_check_install.py](../../tests/test_check_install.py) covers it.

Original entry:

- The installed copy and `skill/` drifted apart and were reconciled by hand on 2026-12-29.
- Done when one command reports differences and allows the local-only model preflight section.
- ~1-2 hours

### 2026-12-31 — Handle a missing event log

The CLI also names the missing path on stderr, so a mistyped path does not pass for a new skill. [test_scorer.py](../../tests/test_scorer.py) covers it.

Original entry:

- The scorer exits with `FileNotFoundError` when `events.jsonl` does not exist, which is the state right after setup.
- Done when it reports `NEW` with n=0, with a test.
- ~0.5 hour

### 2026-12-30 — Use the scorer for the end-of-run summary

The `SKILL.md` dashboard example also showed scores the scorer cannot produce; it was corrected in the same change. [test_skill_docs.py](../../tests/test_skill_docs.py) checks both.

Original entry:

- [integration.md](../../skill/references/integration.md#2-end-of-run-trust-summary) tells the model to compute the scores itself. [SKILL.md](../../skill/SKILL.md#scorer-cli) says the model never does that arithmetic.
- The summary's statuses also omit `UNREACHABLE`, and its `READY` rule does not use the Wilson lower bound.
- Done when the summary template runs [scorer.py](../../src/skill_trust/scorer.py) and reports its output.
- ~1 hour

### 2026-12-30 — Make the wizard presets reachable

Shipped with thresholds 0.70 (low), 0.75 (medium) and 0.80 (high); the windows did not change. [test_skill_presets.py](../../tests/test_skill_presets.py) checks the presets and the schema example.

Original entry:

- All three risk presets in [SKILL.md](../../skill/SKILL.md#mode-configure-wizard) report `UNREACHABLE`. A perfect window scores 0.796 against 0.80 (low, window 15), 0.839 against 0.90 (medium, window 20) and 0.886 against 0.95 (high, window 30).
- The manifest schema example uses the medium preset, so fix it too.
- Done when a test proves that each preset can reach `READY`.
- ~1 hour
