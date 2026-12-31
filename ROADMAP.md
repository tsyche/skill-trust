# Roadmap

## TL;DR

Active work for skill-trust, highest value first. Effort figures are rough estimates. Finished items move to the [shipped ledger](docs/ledger/ROADMAP_SHIPPED.md).

## Recommended next 3

1. Item 1: the repo has no agent instructions.
2. Item 2: export and the configure wizard are still prose.
3. Item 3: nothing validates that scores predict quality; it needs a decision first.

## Backlog

1. **Add AGENTS.md and CLAUDE.md**
   - The repo has no agent instructions. They should cover the test commands and the installed-versus-repo split.
   - ~0.5 hour

2. **Move export and the configure wizard from prose into code**
   - Both are still instructions that a model interprets. Export includes the stability and snooze checks.
   - Collective scoring is also only described; nothing implements it.
   - ~4-8 hours

## Research

3. **Test whether scores predict downstream quality**
   - Nothing validates this yet. The [README](README.md#known-limits) calls it the open problem.
   - ~Unknown; needs a study design first
   - 🧑 needs-human: decide what counts as downstream quality
