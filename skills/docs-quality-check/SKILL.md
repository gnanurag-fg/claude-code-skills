---
name: docs-quality-check
description: Run an editorial and technical quality check on Markdown documentation and report issues with suggested fixes. Use when the user asks to check, review, lint, proofread, or QA docs before publishing, or wants a quality report for a folder of topics.
---

# Docs quality check

Combine a fast automated scan with an editor's judgment to produce a prioritized quality report.

## Step 1: Run the automated scan

```bash
python3 scripts/quality_check.py <file-or-folder> --format markdown > quality-report.md
```

Options:
- `--format json` for machine-readable output.
- `--max-sentence-words 30` to change the long-sentence threshold (default 30).

The script checks each `.md` file for:

| Check | Severity |
|---|---|
| Broken relative links and missing images | Error |
| Images without alt text | Error |
| More than one H1, or no H1 | Error |
| `TODO`, `TBD`, `FIXME`, `XXX` markers | Warning |
| Sentences longer than the threshold | Warning |
| Likely passive voice | Warning |
| Filler and discouraged words (simply, just, please, click on, ...) | Warning |
| Title-case or punctuated headings | Info |
| Skipped heading levels | Info |
| No introduction under the H1 | Info |

The script uses heuristics. Treat its output as candidates to review, not as final verdicts.

## Step 2: Review with judgment

For each flagged item, open the file and decide:

- **Real issue**: propose a specific rewrite.
- **False positive**: drop it (for example, passive voice that is correct because the actor is unknown, or a long sentence inside a code block).

Then read the files once more for things a script cannot catch:
- Technical accuracy questions to raise with SMEs.
- Missing prerequisites, results, or next steps in task topics.
- Inconsistent terminology across topics.
- Content that duplicates or contradicts another topic.

## Step 3: Report

Produce a report with:
1. A summary table: files checked, errors, warnings, and an overall readiness verdict (Ready / Ready with minor fixes / Needs work).
2. Issues grouped by file and ordered by severity, each with the line number, the problem, and a suggested fix.
3. A short list of SME questions.

Do not edit files unless the user asks. If they do, apply fixes and suggest the `docs-formatter` skill for wider style changes.
