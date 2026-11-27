---
name: docs-to-pdf
description: Build a styled, print-ready PDF guide from Markdown documentation, with a title page, table of contents, and consistent styling. Use when the user asks to create, generate, or export a PDF, a printable guide, or an offline manual from docs.
---

# Docs to PDF

Assemble Markdown topics into a single, professionally styled PDF.

## Requirements

- [Pandoc](https://pandoc.org/installing.html) on the PATH.
- One PDF engine. The script tries them in this order:
  1. WeasyPrint: `pip install weasyprint` (recommended; uses `assets/pdf.css` for styling).
  2. wkhtmltopdf.
  3. A LaTeX engine (`xelatex` or `pdflatex`), which ignores the CSS.

Check with `pandoc --version`. If nothing is installed, tell the user what to install rather than trying another approach.

## Workflow

1. **Decide the topic order.** Use, in order of preference:
   - An order file the user supplies (one path per line, `#` for comments).
   - The project's navigation file (for example `mkdocs.yml` `nav:` or a `SUMMARY.md`). Convert it into an order file.
   - Otherwise, alphabetical order. Tell the user and offer to reorder.
2. **Pre-flight check.** Run the `docs-quality-check` skill, or at least confirm there are no broken image links, because missing images break the PDF build.
3. **Build.**

   ```bash
   python3 scripts/build_pdf.py <docs-folder> \
     --title "Acme Cloud Monitor User Guide" \
     --subtitle "Version 3.2" \
     --order order.txt \
     --out acme-user-guide.pdf
   ```

   Other options: `--css` for a custom stylesheet, `--no-toc` to skip the table of contents, `--keep-html` to keep the intermediate HTML for debugging.
4. **Verify.** Open or render the first pages of the PDF. Check the title page, the table of contents, heading numbering, images, code blocks, and tables. Fix any issues and rebuild.
5. **Report** the output path, page count, and anything the user should review.

## Customizing the look

Edit `assets/pdf.css`: brand colors are defined as CSS variables at the top. Page size, margins, headers, and footers are in the `@page` rules.
