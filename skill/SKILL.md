---
name: skill-trust
description: Trust-scoring framework for interactive skills. Invoke to configure manifests, view trust reports, or run the setup wizard. Other skills call into this for event logging and end-of-run summaries.
allowed-tools: Read, Write, Edit, Bash, AskUserQuestion
model: haiku
metadata:
  model-tier: low
---

# skill-trust

Empirical trust scoring for interactive skills. Tracks user outcomes (accept/modify/reject/cancel) to measure reliability over time and determine readiness for autonomous execution.

## Invocation

- `/skill-trust` — show trust dashboard (all configured skills)
- `/skill-trust help` / `/skill-trust --help` — list available commands and brief descriptions
- `/skill-trust configure <skill-name>` — run guided setup wizard for a skill's manifest
- `/skill-trust report <skill-name>` — detailed report for one skill
- `/skill-trust recalc <skill-name> --weights modified=0.7` — preview impact of config changes without applying

Export and collective scoring are parked. If asked for either, say so and stop.

---

## Mode: Help

Display available commands:

```
skill-trust — Empirical trust scoring for interactive skills

Commands:
  /skill-trust              Dashboard: trust scores for all configured skills
  /skill-trust help         This help text
  /skill-trust --help       This help text
  /skill-trust configure X  Guided setup wizard (create or edit a skill's manifest)
  /skill-trust report X     Detailed report: scores, trends, version history
  /skill-trust recalc X     What-if: preview impact of weight/threshold changes

Configured skills:
  {list skill names from all trust-manifest.json files found}

Getting started:
  /skill-trust configure <skill-name>   to create a manifest for a new skill
```

Steps:
1. Find all `trust-manifest.json` files: `find ~/.claude/skills -name "trust-manifest.json"`
2. List their parent directory names as "Configured skills"
3. Display the help text above

## Scorer CLI

All scoring is done by the tested scorer, never by the model doing arithmetic on the log:

```bash
python3 "${SKILL_TRUST_SCORER:-$HOME/.claude/skills/skill-trust/scripts/scorer.py}" MANIFEST ~/.claude/skill-trust/events.jsonl
```

Prints status (`READY` / `NOT YET` / `NEW` / `UNREACHABLE`), Wilson lower bound (all-time and rolling), abandonment rate, and per-version scores. Override the location with `SKILL_TRUST_SCORER`.

To preview changed rules, add any of `--threshold 0.8`, `--window 30` or `--weights modified=0.7,timeout=null`. It prints the current report, the proposed one and the status change, and writes nothing.

## File locations

```
~/.claude/skills/{skill-name}/
  SKILL.md
  trust-manifest.json           # per-skill config (lives WITH the skill, shareable)

~/.claude/skill-trust/
  events.jsonl                  # append-only event log (local, per-user, never committed)
```

Manifests live with their skill because they're part of the skill's definition — risk profile, weights, thresholds. They ship with the skill to a marketplace.

Events live separately because they're personal, append-only, and would cause merge conflicts if shared.

---

## Mode: Dashboard (no args)

Show a summary table of all skills that have trust-manifest.json files:

```
Skill                    | Rolling (n) | All-time (n) | Threshold | Status
-------------------------|-------------|--------------|-----------|-------
pr-comments-resolve      | 84% (20)    | 89% (47)     | 75%       | READY
qa-verify                | 70% (20)    | 73% (28)     | 75%       | NOT YET
```

Steps:
1. Find all `trust-manifest.json` files: `find ~/.claude/skills -name "trust-manifest.json"`
2. Run the scorer CLI once per manifest
3. Display the table from its output (rolling = `rolling-lower`, all-time = `wilson-lower`)

---

## Mode: Configure (wizard)

Guided setup for a new or existing manifest.

**Bootstrap (first direct use):** if `~/.claude/skill-trust/` doesn't exist yet, create it now (`mkdir -p ~/.claude/skill-trust`) before writing any manifest or event — this is the one path where creating the directory is correct, since the user just explicitly asked to set up trust tracking. (Contrast with the install gate in `references/integration.md`, which governs *other* skills checking for the framework — there, absence means "skip silently," never "create it.")

Steps:
1. Check if `~/.claude/skills/{skill-name}/trust-manifest.json` exists
2. If exists, show current config and ask what to change
3. If new, walk through:
   - **Risk profile** — low / medium / high (sets sensible defaults)
     - low: threshold 0.70, rolling window 15, modified weight 0.7
     - medium: threshold 0.75, rolling window 20, modified weight 0.5
     - high: threshold 0.80, rolling window 30, modified weight 0.3
   - **Outcome weights** — show defaults, allow overrides
   - **Notes** — freeform context about why these weights make sense
4. Show the impact. For an existing manifest, run the scorer CLI with the preview options for the changed values. For a new one, write the draft to a temp file and score that.
5. Confirm and write the manifest

### Manifest schema

```json
{
  "skill": "pr-comments-resolve",
  "version": "v1",
  "suggest": false,
  "risk_profile": "medium",
  "individual_trust_rules": {
    "threshold": 0.75,
    "rolling_window": 20,
    "outcome_weights": {
      "accepted": 1.0,
      "modified": 0.5,
      "rejected": 0.0,
      "cancelled": null,
      "timeout": null
    }
  },
  "notes": "..."
}
```

Older manifests may also have `export` and `collective_trust_rules`. Nothing reads them; leave them in place.

`suggest` is optional. See [post-run suggestions](references/integration.md#0c-post-run-suggestion-optional).

---

## Mode: Report

Detailed breakdown for a single skill.

Steps:
1. Read `~/.claude/skills/{skill-name}/trust-manifest.json`
2. Run the scorer CLI for the score, rolling score, per-version scores, and abandonment rate
3. Add what the CLI doesn't cover by reading events.jsonl (filtered to this skill):
   - Outcome distribution (X% accepted, Y% modified, Z% rejected, W% cancelled)
   - Trend: last 5 invocations' outcomes
4. Display report

---

## Mode: Recalc (what-if)

Preview impact of weight/threshold changes without modifying the manifest.

Steps:
1. Read current manifest
2. Run the scorer CLI with the overrides as preview options (e.g., `--weights modified=0.7 --threshold 0.8`)
3. Show its output verbatim
4. If the status changes to `READY`, warn explicitly: "This change alone would make the skill READY."
5. Ask whether to apply it. If confirmed, update the manifest (bump `updated` date in notes)

---

## Scoring algorithm

The scorer CLI is authoritative. It scores the **Wilson lower bound** of the weighted mean, so a perfect record on a small sample doesn't read as trustworthy:

```
mean  = sum(weight[outcome]) / count(events where weight is not null)
score = wilson_lower(mean, n)
```

- A gate the window can't clear even with a perfect record reports `UNREACHABLE`
- Events with `null`-weighted outcomes are excluded entirely (don't count in denominator)
- Rolling score uses the last `rolling_window` non-null events
- All-time uses every non-null event ever logged

---

## Event log format

One JSON object per line in `~/.claude/skill-trust/events.jsonl`:

```json
{"ts": "2026-05-12T15:30:00Z", "skill": "pr-comments-resolve", "version": "v1", "outcome": "accepted", "context": {"pr": 296, "repo": "project-billing", "source": "thread", "file": "foo.py"}}
```

### Fields

| Field | Required | Description |
|-------|----------|-------------|
| ts | yes | ISO 8601 timestamp |
| skill | yes | Skill name (matches manifest filename's parent dir) |
| version | yes | Skill version at time of event (from manifest) |
| outcome | yes | One of: `opened`, `accepted`, `modified`, `rejected`, `cancelled`, `timeout` |
| run_id | no | Ties an `opened` event to its terminal event, for abandonment tracking |
| outcome_detail | no | Optional finer granularity (e.g., `modified-wording` vs `modified-intent`) — ignored by base scoring, surfaced in detailed reports |
| context | no | Freeform object with useful metadata (PR number, repo, source type, file path, etc.) |

### Outcome definitions

| Outcome | When to log |
|---------|-------------|
| `opened` | Run started; never scored |
| `accepted` | User accepted the suggestion as-is, no edits |
| `modified` | User edited the suggestion before accepting (partial agreement) |
| `rejected` | User explicitly said no / chose a different action |
| `cancelled` | User bailed out of the skill mid-run (Ctrl+C, closed, etc.) |
| `timeout` | Skill prompted but user never responded |

### Suggested-run strike

When the agent **proactively suggests** running a skill (the user didn't ask for it unprompted) and that run produces **zero findings / zero value** — an audit that fixes nothing and flags nothing, a review that finds no issues, a comment-resolver with no unresolved comments — log a `rejected` event (a strike) and skip any quality prompt. Rationale: the score should track the quality of the agent's *judgment about when to suggest the skill*, not just output quality. A skill that's constantly suggested but comes back empty is being over-suggested; the strike pulls its score down until that judgment improves.

This applies **only** to agent-suggested runs. A zero-findings run the *user* explicitly requested is a clean bill of health, not a strike — log `accepted`. Skills where this fits and should state the rule in their own trust step: audit-docs, audit-tests, audit-skills, code-review, simplify, consolidate-skills, and pr-comments-resolve (no unresolved comments).

---

## Integration instructions for other skills

Skill authors wiring up trust tracking for a new skill: load [`references/integration.md`](references/integration.md) for the install gate, event-logging one-liner, the explicit-question pattern, and the end-of-run summary template. Not needed for `/skill-trust`'s own Dashboard/Report/Recalc/Configure modes above.

---

## Rules

- **Never modify events.jsonl entries** — append only. If an event was logged incorrectly, append a correction event with context explaining the override.
- **Manifest changes don't rewrite history** — they only change how data is scored/interpreted.
- **The wizard must show impact before applying** — never silently change a threshold.
- **Autonomy is never automatic** — `READY` is a recommendation, not an action trigger. A human decides.
- **Exclude cancelled/timeout from scoring by default** — they're ambiguous. Include only if explicitly configured with non-null weights.
- **Version tracking matters** — always log the skill version so you can detect regressions.
