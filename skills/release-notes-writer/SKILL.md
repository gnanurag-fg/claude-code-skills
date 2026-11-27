---
name: release-notes-writer
description: Turn engineering change lists (Jira exports, CSV, JSON, commit or ticket summaries) into clear, customer-facing release notes. Use when the user asks to write, draft, or update release notes, a "what's new" page, or a changelog for customers.
---

# Release notes writer

Convert internal change data into release notes that customers can scan in a minute and act on.

## Inputs

- A change list in any form: Jira CSV export, JSON, a table, or pasted ticket summaries. Useful fields: key, type, summary, description, component, customer-facing flag, and release note text if engineers supplied it.
- Product name and release version or date.
- Optional: last release's notes, to match tone and structure.

Use `references/template.md` for structure unless the user's project already has a release notes format; if it does, follow that.

## Workflow

1. **Filter.** Exclude internal-only items: refactoring, test changes, build and CI work, internal tooling, and items flagged as not customer-facing. List excluded items at the end of your reply so the user can check nothing was dropped by mistake.
2. **Classify** each remaining item into one section:
   - **New features**: new capabilities.
   - **Enhancements**: improvements to existing features.
   - **Resolved issues**: customer-visible bugs that are now fixed.
   - **Known issues**: open problems customers might hit, with a workaround if one exists.
   - **Deprecations and removals**: anything going away, with the date and the alternative.
3. **Rewrite** every item for customers:
   - Lead with the benefit or outcome, not the implementation ("You can now export dashboards as PDF" not "Added PDF renderer to dashboard service").
   - Present tense, active voice, second person.
   - No internal code names, ticket jargon, or engineer names.
   - Resolved issues describe the symptom the customer saw: "Fixed an issue where alert emails were sent twice when..." Include the issue key in parentheses if the team publishes keys.
   - Group related items under a feature heading when a release has many.
4. **Flag uncertainty.** If a ticket summary is too vague to describe accurately, write your best draft and mark it `[SME: confirm]`. Never invent behavior, limits, dates, or versions.
5. **Review** against the checklist below before returning the draft.

## Checklist

- [ ] Every item is understandable without access to Jira.
- [ ] Breaking changes, required actions, and deprecations appear first and are marked **Action required** where relevant.
- [ ] Versions, dates, and feature names match the source exactly.
- [ ] Sections with no items are removed.
- [ ] Excluded items are listed for the user to confirm.

See `examples/changes.csv` and `examples/release-notes.md` for a worked example.
