# Export and collective scoring

**Status:** Parked
**Last updated:** 2026-12-31
**Fold into:** [skill/SKILL.md](../../skill/SKILL.md)

## TL;DR

Export would share a skill's score summary, and collective scoring would combine summaries from several people. Neither was ever used, so both left the skill on 2026-12-31. The original rules are kept below. Restart when a second person uses the framework.

## Why it is parked

- The marketplace that export feeds does not exist.
- None of the 13 configured skills had ever exported or snoozed a prompt.
- Nothing implements collective scoring, and it needs at least 3 contributors.

## Decide before a restart

- Where an export goes.
- What stability means. "Variance of last `rolling_window` scores" does not say whether it means raw outcomes or rolling scores.
- Which score an export carries. The rules never say whether `score` is the mean or the Wilson lower bound.

## Original rules

### Mode: Export

Generate a summary blob for contributing to a shared marketplace repo.

Steps:
1. Read manifest and events for the skill
2. Compute summary:
   ```json
   {
     "skill": "pr-comments-resolve",
     "contributor": "{git user.name or prompt}",
     "period": "{first_event_date}/{last_event_date}",
     "n": 34,
     "score": 0.87,
     "rejection_rate": 0.12,
     "version_scores": {"v1": 0.82, "v2": 0.91},
     "exported_at": "2026-05-13T10:00:00Z"
   }
   ```
3. Show the summary to the user for review
4. If approved, write to a local file (future: open PR to marketplace repo)
5. Update manifest: set `last_exported` to now

### Collective scoring (for marketplace aggregation)

- Each contributor's events are scored independently → one score per person
- Everyone starts with the same base weight, whatever their event volume
- Rejection rate then scales it (skepticism calibration): `contributor_influence = base_weight * (1 + rejection_rate)`. A skeptic's acceptance is a stronger trust signal.
- Version regression detection: if a skill version drops collective score > 10 points, flag in the collective report

### Export prompting (built into integrated skills)

After the end-of-run trust summary, check whether to prompt for export:

1. Count events since `last_exported` (or all events if never exported)
2. If count >= `min_events_since_last`:
   - Check score stability: variance of last `rolling_window` scores < `min_stability`
   - Check snooze: if `last_prompted` is set and within `snooze_days`, skip
3. If all conditions met, show:
   ```
   You have {N} new trust events for {skill} since your last export.
   This period: {score}% | Previous export: {prev_score}%
   Export summary to shared marketplace? (yes / not now / snooze)
   ```
   - `yes` → run export flow
   - `not now` → do nothing, don't update last_prompted
   - `snooze` → set last_prompted to now (won't ask again for snooze_days)

### Rules

- **Export is always opt-in** — prompt, don't push. Never export without user review and approval.
- **Volume doesn't buy influence** — in collective scoring, a user with 200 events starts with the same base weight as one with 20. Only rejection rate scales it.

### Manifest fields

Existing manifests may still have these. Wizard defaults for `autonomy_threshold` were 0.85 (low), 0.92 (medium) and 0.97 (high).

```json
"export": {
  "min_events_since_last": 30,
  "min_stability": 0.05,
  "snooze_days": 7,
  "last_prompted": null,
  "last_exported": null
},
"collective_trust_rules": {
  "autonomy_threshold": 0.92,
  "min_contributors": 3,
  "min_total_events": 100,
  "contributor_weight": "rejection_rate"
}
```
