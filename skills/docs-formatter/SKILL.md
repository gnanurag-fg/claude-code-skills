---
name: docs-formatter
description: Apply a documentation style guide to Markdown topics. Use when the user asks to format, clean up, standardize, or "apply the style guide" to one or more documentation files, or to make docs consistent before review or publishing.
---

# Docs formatter

Bring Markdown documentation topics into line with the team style guide without changing their technical meaning.

## Before you start

1. Read `references/style-guide.md`. It is the source of truth for every rule below. If the user's project has its own style guide (for example `STYLE.md` or `docs/style-guide.md`), use that instead and tell the user which guide you applied.
2. Identify the topic type of each file: **concept** (explains what or why), **task** (step-by-step how-to), **reference** (lookup tables, parameters, options), or **troubleshooting**. The rules for structure depend on the type.

## Workflow

For each file:

1. **Structure**
   - Exactly one H1, matching the topic title. Headings descend without skipping levels.
   - A one- or two-sentence introduction directly under the H1 that says what the topic covers and who it is for.
   - Task topics: a short "Before you begin" list if there are prerequisites, then numbered steps, then an optional "Result" or "Next steps" section.
   - Reference topics: use tables for parameters and options, with consistent column order.
2. **Headings**: sentence case, no end punctuation. Task headings start with an imperative verb ("Configure alerts"), concept headings with a noun phrase ("Alert thresholds").
3. **Steps**: one action per step, imperative mood, the location before the action ("In the **Settings** pane, select **Alerts**."). Put the result of a step in a separate sentence or sub-bullet.
4. **Inline formatting**: UI labels in **bold**; file names, paths, commands, parameters, and values in `code`; keyboard keys as <kbd>Ctrl</kbd>+<kbd>S</kbd>. No bold for emphasis.
5. **Language**: active voice, present tense, second person ("you"). Remove filler words listed in the style guide (simply, just, easy, please). Apply the terminology table.
6. **Lists and tables**: parallel grammar in every list; introduce each list or table with a lead-in sentence.
7. **Admonitions**: use only Note, Tip, Important, and Warning, in the format given in the style guide.

## Guardrails

- Never change commands, code, values, version numbers, or product behavior. If a sentence is ambiguous and fixing it would require guessing at meaning, leave it and flag it as a question for the SME.
- Preserve front matter, anchors, link targets, and include/reuse markers exactly.
- Do not add new technical content. Structure placeholders (for example a missing "Before you begin" section) are allowed only when marked `<!-- TODO: confirm with SME -->`.

## Output

1. Edit the files in place (or write to a new folder if the user asks).
2. Give a short change summary per file: the rules applied and any open questions for SMEs.
3. Suggest running the `docs-quality-check` skill afterwards to confirm nothing was missed.

See `examples/before.md` and `examples/after.md` for a worked example.
