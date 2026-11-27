---
name: dita-topic-validator
description: Validate DITA topics and maps for structure, required elements, short descriptions, IDs, and broken references, then explain and fix the issues. Use when the user asks to check, validate, review, or fix DITA (.dita, .ditamap) content, or to prepare DITA topics for a build or CCMS check-in.
---

# DITA topic validator

Check DITA 1.3 content against structural and editorial best practices, then help the writer fix what's wrong.

## Step 1: Run the validator

```bash
python3 scripts/validate_dita.py <file-or-folder> [--format markdown|json] [--max-shortdesc-words 50]
```

It checks every `.dita` and `.ditamap` file for:

| Check | Severity |
|---|---|
| XML is not well formed | Error |
| Root element is not `concept`, `task`, `reference`, `topic`, `troubleshooting`, or `glossentry` | Error |
| Missing `id` on the root element, or missing or empty `<title>` | Error |
| Task without `<taskbody>` or `<steps>`/`<steps-unordered>`, or a `<step>` without `<cmd>` | Error |
| Concept without `<conbody>`, reference without `<refbody>` | Error |
| `href`, `conref`, or map `topicref` pointing to a local file that doesn't exist | Error |
| Missing `<shortdesc>` (or `<abstract>`) | Warning |
| Short description longer than the word limit (default 50) | Warning |
| Root `id` doesn't match the file name | Warning |
| Duplicate `id` values within one topic | Warning |
| Empty elements (`<p/>`, `<cmd></cmd>`, ...) | Warning |
| Task step `<cmd>` that doesn't start with a verb in the imperative (heuristic) | Info |

It is a fast, dependency-free check, not a full DTD validation. For DTD validation, also run the DITA Open Toolkit or your CCMS validation (for example, Oxygen's **Validate** action) before publishing.

## Step 2: Explain and fix

For each issue:

1. Explain in one line why it matters. For example: a missing short description weakens search results, link previews, and AI-generated answers that rely on topic summaries.
2. Propose the corrected XML.
3. If the user agrees, apply the fix.

Fixing rules:

- Keep existing `id` values. Other topics, maps, and keys may reference them. If an ID must change, list every reference that needs updating.
- Write short descriptions as one or two sentences (under 50 words) that state the topic's purpose. Task: what the user accomplishes and why. Concept: what the thing is and why it matters. Reference: what information the topic lists.
- Don't change technical content. If a step or value is unclear, flag it for the SME.
- Keep DITA semantics: use `<uicontrol>`, `<filepath>`, `<codeph>`, and `<cmdname>` rather than generic formatting such as `<b>`.

## Step 3: Report

Summarize: files checked, issues by severity, fixes applied, and open SME questions. If many topics lack short descriptions, recommend fixing those first: they have the biggest impact on findability and AI-powered answers.
