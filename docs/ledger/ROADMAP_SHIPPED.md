# Shipped Roadmap Items

## TL;DR

Compact index of completed roadmap work followed by the original entries. Active work is in [ROADMAP.md](../../ROADMAP.md).

## Shipped index

- [x] 2026-12-30 — Make the wizard presets reachable

## Archived entries

### 2026-12-30 — Make the wizard presets reachable

Shipped with thresholds 0.70 (low), 0.75 (medium) and 0.80 (high); the windows did not change. [test_skill_presets.py](../../tests/test_skill_presets.py) checks the presets and the schema example.

Original entry:

- All three risk presets in [SKILL.md](../../skill/SKILL.md#mode-configure-wizard) report `UNREACHABLE`. A perfect window scores 0.796 against 0.80 (low, window 15), 0.839 against 0.90 (medium, window 20) and 0.886 against 0.95 (high, window 30).
- The manifest schema example uses the medium preset, so fix it too.
- Done when a test proves that each preset can reach `READY`.
- ~1 hour
