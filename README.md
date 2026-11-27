# Claude skills for technical documentation

A collection of [Claude](https://claude.com) skills that automate everyday documentation work: formatting to a style guide, quality checks, repository audits, release notes, PDF builds, and DITA validation.

Built by **Anurag Srivastava**, Technical Documentation Manager, from 20+ years of experience leading documentation for enterprise software. Each skill encodes a workflow I've used with documentation teams, so Claude follows the same standards a senior writer or editor would.

> All sample content in this repository describes **Acme Cloud Monitor**, a fictional product. No employer or customer content is included.

## Skills

| Skill | What it does | Automation |
|---|---|---|
| [docs-formatter](skills/docs-formatter/) | Applies a style guide to Markdown topics: structure, headings, steps, terminology, and inline formatting, without changing technical meaning. | Claude-guided, with a bundled style guide |
| [docs-quality-check](skills/docs-quality-check/) | Scans docs for broken links, missing alt text, passive voice, long sentences, filler words, and heading issues, then reviews the findings with editorial judgment. | Python script + review |
| [docs-repo-audit](skills/docs-repo-audit/) | Inventories a docs repository and flags orphaned, outdated, duplicate, and broken topics with a keep / update / merge / retire plan. | Python script + review |
| [release-notes-writer](skills/release-notes-writer/) | Turns Jira-style change lists into customer-facing release notes, filtering internal work and flagging items for SME confirmation. | Claude-guided, with a template |
| [docs-to-pdf](skills/docs-to-pdf/) | Builds a branded PDF guide with a title page, table of contents, and print styling from Markdown topics. | Python script (Pandoc + WeasyPrint) |
| [dita-topic-validator](skills/dita-topic-validator/) | Checks DITA topics and maps for required elements, short descriptions, IDs, task structure, and broken references, then helps fix them. | Python script + review |

## How the skills are designed

Every skill follows the same pattern:

1. **Scripts do the mechanical work.** Link checking, inventories, and validation are deterministic and repeatable, so they run as small, dependency-free Python scripts.
2. **Claude applies judgment.** Claude reviews script findings, removes false positives, proposes specific rewrites, and catches what a script can't, such as unclear steps, missing prerequisites, or contradictions between topics.
3. **Humans stay in control.** The skills recommend rather than delete, never change technical values, and flag uncertain content for SME review with `[SME: confirm]` markers.

## Install

These skills work with [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) and other Claude products that support skills.

**For all your projects**, copy the skill folders into your personal skills folder:

```bash
git clone https://github.com/gnanurag-fg/claude-code-skills.git
mkdir -p ~/.claude/skills
cp -r claude-code-skills/skills/* ~/.claude/skills/
```

**For one project only**, copy them into `.claude/skills/` inside that project.

Requirements:
- Python 3.9 or later (standard library only, except as noted below).
- `docs-to-pdf` also needs [Pandoc](https://pandoc.org/installing.html) and `pip install weasyprint`.

## Try it

From the repository root, open Claude Code and ask:

```text
Check the quality of the docs in sample-docs/acme-cloud-monitor/markdown
```

```text
Audit sample-docs/acme-cloud-monitor. The current version is 3.2 and "Legacy Agent" is deprecated.
```

```text
Validate the DITA content in sample-docs/acme-cloud-monitor/dita and fix the issues
```

```text
Write release notes for Acme Cloud Monitor 3.2 from skills/release-notes-writer/examples/changes.csv
```

You can also run the scripts directly:

```bash
python3 skills/dita-topic-validator/scripts/validate_dita.py sample-docs/acme-cloud-monitor/dita
```

### Example output

The DITA validator on the sample content finds a missing short description, an over-long short description, a task step without a `<cmd>`, an empty paragraph, and two broken references:

```text
| Files checked | Errors | Warnings | Info |
|---|---|---|---|
| 5 | 3 | 4 | 1 |

restart-agent.dita
| 7 | error   | cmd              | Step 2 has no <cmd>.                              |
| 5 | warning | shortdesc-length | Short description has 56 words (limit 50).        |
| 9 | info    | imperative       | Step 1 may not be imperative: "You should..."     |
```

The repository audit flags an outdated v1 topic for retirement and detects a 93% near-duplicate pair to merge.

The PDF builder produces a guide like [this sample](skills/docs-to-pdf/examples/acme-user-guide.pdf), with a title page, a linked table of contents with page numbers, running headers, and branded styling.

## Repository structure

```text
claude-code-skills/
├── skills/
│   ├── docs-formatter/          SKILL.md, references/style-guide.md, examples/
│   ├── docs-quality-check/      SKILL.md, scripts/quality_check.py
│   ├── docs-repo-audit/         SKILL.md, scripts/audit_repo.py
│   ├── release-notes-writer/    SKILL.md, references/template.md, examples/
│   ├── docs-to-pdf/             SKILL.md, scripts/build_pdf.py, assets/pdf.css
│   └── dita-topic-validator/    SKILL.md, scripts/validate_dita.py
└── sample-docs/
    └── acme-cloud-monitor/      Fictional Markdown and DITA content with deliberate issues
```

## About me

I lead documentation teams and build AI-assisted documentation workflows: DITA/XML structured authoring, documentation governance, content audits, and automation. I received Model N's N-Ovation Award for release notes automation.

- LinkedIn: [https://www.linkedin.com/in/anurag-srivastava-98495315/](https://www.linkedin.com/in/anurag-srivastava-98495315/)
- Email: gn_anurag@yahoo.co.in

## License

[MIT](LICENSE)
