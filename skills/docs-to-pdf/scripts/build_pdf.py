#!/usr/bin/env python3
"""Build a styled PDF guide from Markdown topics using Pandoc.

Usage:
    python3 build_pdf.py <docs-folder> --title "Guide title" [--subtitle "Version 1.0"]
                         [--order order.txt] [--css pdf.css] [--out guide.pdf]
                         [--no-toc] [--keep-html]

Engines tried in order: WeasyPrint (Python package or CLI), wkhtmltopdf, xelatex/pdflatex.
"""
import argparse
import datetime as dt
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CSS = HERE.parent / "assets" / "pdf.css"


def ordered_files(folder, order_file):
    if order_file:
        files = []
        for line in Path(order_file).read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                p = (folder / line).resolve()
                if not p.exists():
                    sys.exit(f"Order file lists a missing topic: {line}")
                files.append(p)
        return files
    return sorted(folder.rglob("*.md"))


def combined_markdown(files, folder):
    """Concatenate topics, rewriting relative image paths so they resolve from the docs root."""
    parts = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)  # drop front matter
        rel_dir = f.parent.relative_to(folder)

        def fix(m):
            target = m.group(2)
            if re.match(r"^([a-z]+:|/)", target):
                return m.group(0)
            return f"{m.group(1)}({(rel_dir / target).as_posix()})"

        text = re.sub(r"(!\[[^\]]*\])\(([^)\s]+)\)", fix, text)
        parts.append(text.strip())
    return "\n\n".join(parts) + "\n"


def title_block(title, subtitle):
    today = dt.date.today().strftime("%B %Y")
    sub = f'<p class="subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
    return (f'<section class="title-page"><h1 class="doc-title">{html.escape(title)}</h1>'
            f'{sub}<p class="date">{today}</p></section>')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--order")
    ap.add_argument("--css", default=str(DEFAULT_CSS))
    ap.add_argument("--out", default="guide.pdf")
    ap.add_argument("--no-toc", action="store_true")
    ap.add_argument("--keep-html", action="store_true")
    args = ap.parse_args()

    if not shutil.which("pandoc"):
        sys.exit("Pandoc is required: https://pandoc.org/installing.html")

    folder = Path(args.folder).resolve()
    files = ordered_files(folder, args.order)
    if not files:
        sys.exit(f"No Markdown files found in {folder}")
    out = Path(args.out).resolve()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        md = tmp / "combined.md"
        md.write_text(combined_markdown(files, folder), encoding="utf-8")
        before = tmp / "title.html"
        before.write_text(title_block(args.title, args.subtitle), encoding="utf-8")
        css = Path(args.css).resolve()
        html_out = out.with_suffix(".html") if args.keep_html else tmp / "guide.html"

        cmd = ["pandoc", str(md), "-f", "gfm", "-t", "html5", "-s", "--embed-resources",
               "--resource-path", str(folder), "--metadata", f"pagetitle={args.title}",
               "--include-before-body", str(before), "--css", str(css), "-o", str(html_out)]
        if not args.no_toc:
            cmd[cmd.index("-s") + 1:cmd.index("-s") + 1] = ["--toc", "--toc-depth=2",
                                                           "--metadata", "toc-title=Contents"]
        subprocess.run(cmd, check=True, cwd=folder)

        engine = None
        try:
            import weasyprint  # noqa: F401
            from weasyprint import HTML
            HTML(filename=str(html_out), base_url=str(folder)).write_pdf(str(out))
            engine = "WeasyPrint"
        except ImportError:
            if shutil.which("weasyprint"):
                subprocess.run(["weasyprint", str(html_out), str(out)], check=True)
                engine = "WeasyPrint CLI"
            elif shutil.which("wkhtmltopdf"):
                subprocess.run(["wkhtmltopdf", "--enable-local-file-access", str(html_out), str(out)], check=True)
                engine = "wkhtmltopdf"
            else:
                latex = shutil.which("xelatex") or shutil.which("pdflatex")
                if not latex:
                    sys.exit("No PDF engine found. Install one: pip install weasyprint")
                subprocess.run(["pandoc", str(md), "-f", "gfm", "-o", str(out), "--toc",
                                f"--pdf-engine={Path(latex).name}", "--resource-path", str(folder),
                                "-V", f"title={args.title}", "-V", f"subtitle={args.subtitle}"],
                               check=True, cwd=folder)
                engine = Path(latex).name + " (CSS not applied)"

    print(f"Built {out} from {len(files)} topics using {engine}.")
    if args.keep_html:
        print(f"Intermediate HTML kept at {html_out}")


if __name__ == "__main__":
    main()
