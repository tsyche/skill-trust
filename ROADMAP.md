# Roadmap

## TL;DR

Active work for skill-trust, highest value first. Effort figures are rough estimates. Finished items move to the [shipped ledger](docs/ledger/ROADMAP_SHIPPED.md).

## Recommended next 3

1. Item 1: nothing detects drift between the installed skill and the repo.
2. Item 2: the skill cannot find the scorer on other machines.
3. Item 3: the repo has no agent instructions.

## Backlog

1. **Check the installed skill against the repo**
   - The installed copy and `skill/` drifted apart and were reconciled by hand on 2026-12-29.
   - Done when one command reports differences and allows the local-only model preflight section.
   - ~1-2 hours

2. **Make the scorer work outside this checkout**
   - The skill looks for the scorer at `~/Repos/skill-trust` unless `SKILL_TRUST_SCORER` is set, so other installs cannot score.
   - Done when an installed skill can find the scorer on a machine without that path.
   - ~2 hours

3. **Add AGENTS.md and CLAUDE.md**
   - The repo has no agent instructions. They should cover the test commands and the installed-versus-repo split.
   - ~0.5 hour

4. **Move export and the configure wizard from prose into code**
   - Both are still instructions that a model interprets. Export includes the stability and snooze checks.
   - Collective scoring is also only described; nothing implements it.
   - ~4-8 hours

## Research

5. **Test whether scores predict downstream quality**
   - Nothing validates this yet. The [README](README.md#known-limits) calls it the open problem.
   - ~Unknown; needs a study design first
   - 🧑 needs-human: decide what counts as downstream quality
