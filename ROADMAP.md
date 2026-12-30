# Roadmap

## TL;DR

Active work for skill-trust, highest value first. The top items are places where the skill definition disagrees with the tested scorer. Effort figures are rough estimates.

## Recommended next 3

1. Item 1: every wizard preset has a gate that cannot pass.
2. Item 2: the end-of-run summary bypasses the scorer.
3. Item 3: the scorer crashes when there is no event log.

## High priority

1. **Make the wizard presets reachable**
   - All three risk presets in [SKILL.md](skill/SKILL.md#mode-configure-wizard) report `UNREACHABLE`. A perfect window scores 0.796 against 0.80 (low, window 15), 0.839 against 0.90 (medium, window 20) and 0.886 against 0.95 (high, window 30).
   - The manifest schema example uses the medium preset, so fix it too.
   - Done when a test proves that each preset can reach `READY`.
   - ~1 hour

2. **Use the scorer for the end-of-run summary**
   - [integration.md](skill/references/integration.md#2-end-of-run-trust-summary) tells the model to compute the scores itself. [SKILL.md](skill/SKILL.md#scorer-cli) says the model never does that arithmetic.
   - The summary's statuses also omit `UNREACHABLE`, and its `READY` rule does not use the Wilson lower bound.
   - Done when the summary template runs [scorer.py](src/skill_trust/scorer.py) and reports its output.
   - ~1 hour

3. **Handle a missing event log**
   - The scorer exits with `FileNotFoundError` when `events.jsonl` does not exist, which is the state right after setup.
   - Done when it reports `NEW` with n=0, with a test.
   - ~0.5 hour

## Backlog

4. **Check the installed skill against the repo**
   - The installed copy and `skill/` drifted apart and were reconciled by hand on 2026-12-29.
   - Done when one command reports differences and allows the local-only model preflight section.
   - ~1-2 hours

5. **Make the scorer work outside this checkout**
   - The skill looks for the scorer at `~/Repos/skill-trust` unless `SKILL_TRUST_SCORER` is set, so other installs cannot score.
   - Done when an installed skill can find the scorer on a machine without that path.
   - ~2 hours

6. **Add AGENTS.md and CLAUDE.md**
   - The repo has no agent instructions. They should cover the test commands and the installed-versus-repo split.
   - ~0.5 hour

7. **Move export and the configure wizard from prose into code**
   - Both are still instructions that a model interprets. Export includes the stability and snooze checks.
   - Collective scoring is also only described; nothing implements it.
   - ~4-8 hours

## Research

8. **Test whether scores predict downstream quality**
   - Nothing validates this yet. The [README](README.md#known-limits) calls it the open problem.
   - ~Unknown; needs a study design first
   - 🧑 needs-human: decide what counts as downstream quality
