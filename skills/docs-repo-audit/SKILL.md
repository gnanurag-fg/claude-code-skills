---
name: docs-repo-audit
description: Audit a documentation repository to find outdated, orphaned, duplicate, and broken content, and produce a prioritized keep/update/merge/retire plan. Use when the user asks to audit, inventory, clean up, or assess the health of a docs repo or content set, or to identify content gaps before a migration.
---

# Docs repository audit

Build a content inventory, flag problem topics, and recommend an action for each one.

## Step 1: Gather inputs

Ask for (or infer from the repo) the following. Use the defaults if the user doesn't know.

- **Docs root**: folder containing the documentation (default: current folder).
- **Current product version**, for example `3.2`. Topics that mention only older versions get flagged.
- **Staleness threshold** in days (default 365).
- **Deprecated terms**: old product names or features that should no longer appear (optional).

## Step 2: Run the inventory script

```bash
python3 scripts/audit_repo.py <docs-root> \
  --current-version 3.2 \
  --stale-days 365 \
  --deprecated "Legacy Agent,v1 API" \
  --out audit
```

This writes:
- `audit/inventory.csv`: one row per topic (`.md`, `.dita`, `.ditamap`) with title, word count, last updated date (from Git history when available, otherwise file date), inbound link count, broken links, version mentions, deprecated terms, near-duplicates, and a suggested action.
- `audit/summary.md`: totals and the top issues.

Suggested actions from the script:

| Action | Triggered by |
|---|---|
| **Retire** | Orphaned (no inbound links) and stale, or mentions only old versions |
| **Merge** | Near-duplicate of another topic (similarity ≥ 0.85) |
| **Update** | Broken links, deprecated terms, or stale |
| **Keep** | No issues found |

## Step 3: Verify with judgment

The script can't read meaning. Before finalizing:

1. Open every topic marked **Retire** or **Merge** and confirm. A topic can be orphaned because it's an entry point (for example `index.md` or a landing page), not because it's unused.
2. For **Merge** pairs, say which topic should survive and what content moves.
3. Look for **gaps**: features, tasks, or audiences the content set doesn't cover. Compare against the product's navigation, release notes, or a feature list the user provides.

## Step 4: Deliver the plan

Produce `audit/audit-report.md` with:
1. An executive summary: content health in three or four sentences, with counts per action.
2. A prioritized action table: topic, action, reason, effort (S/M/L), and owner placeholder.
3. Identified content gaps.
4. Suggested next steps, for example: fix broken links first (quick wins), then merges, then retirements after stakeholder sign-off.

## Guardrails

- Never delete, move, or rename files. Recommend only; retirements need stakeholder approval.
- Treat the script's similarity and staleness signals as evidence, not proof.
