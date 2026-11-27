#!/usr/bin/env python3
"""Heuristic quality checks for Markdown documentation.

Usage:
    python3 quality_check.py <file-or-folder> [--format markdown|json] [--max-sentence-words N]

Standard library only. Findings are candidates for human review.
"""
import argparse
import json
import re
import sys
from pathlib import Path

FILLER = {
    "simply": "Delete it.",
    "just": "Delete it if it means 'only' or 'simply'.",
    "easily": "Delete it.",
    "obviously": "Delete it.",
    "please": "Delete it in instructions.",
    "click on": "Use 'select' or 'click'.",
    "in order to": "Use 'to'.",
    "utilize": "Use 'use'.",
    "leverage": "Use 'use'.",
    "e.g.": "Use 'for example'.",
    "i.e.": "Use 'that is'.",
    "log in to": "Use 'sign in to'.",
    "e-mail": "Use 'email'.",
}
MARKERS = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b")
PASSIVE = re.compile(
    r"\b(am|is|are|was|were|be|been|being)\s+(\w+ly\s+)?(\w+ed|built|chosen|done|given|known|made|seen|sent|set|shown|taken|written)\b",
    re.I,
)
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
SMALL_WORDS = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "with"}


def strip_code(lines):
    """Yield (line_no, text, in_code) with fenced code marked."""
    in_code = False
    for i, line in enumerate(lines, 1):
        if line.strip().startswith(("```", "~~~")):
            in_code = not in_code
            yield i, line, True
            continue
        yield i, line, in_code


def is_title_case(text):
    words = [w for w in re.findall(r"[A-Za-z][\w'-]*", text)]
    if len(words) < 3:
        return False
    later = [w for w in words[1:] if w.lower() not in SMALL_WORDS]
    caps = [w for w in later if w[0].isupper() and not w.isupper()]
    return len(later) >= 2 and len(caps) == len(later)


def check_file(path, max_words):
    findings = []

    def add(line, severity, check, message, fix=""):
        findings.append({"file": str(path), "line": line, "severity": severity,
                         "check": check, "message": message, "fix": fix})

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    h1_lines, last_level, first_h1 = [], 0, None
    body = []
    front_matter = lines[:1] == ["---"]
    fm_end = 0
    if front_matter:
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                fm_end = j + 1
                break

    for no, line, in_code in strip_code(lines):
        if no <= fm_end or in_code:
            continue
        text = re.sub(r"`[^`]*`", "", line)

        m = HEADING.match(line)
        if m:
            level, title = len(m.group(1)), m.group(2).strip()
            if level == 1:
                h1_lines.append(no)
                first_h1 = first_h1 or no
            if last_level and level > last_level + 1:
                add(no, "info", "heading-skip", f"Heading jumps from H{last_level} to H{level}.",
                    "Don't skip heading levels.")
            last_level = level
            if title.endswith((".", ":", "!", "?")):
                add(no, "info", "heading-punctuation", f"Heading ends with punctuation: '{title}'.",
                    "Remove end punctuation.")
            if is_title_case(title):
                add(no, "info", "heading-case", f"Heading looks like title case: '{title}'.",
                    "Use sentence case.")
            continue

        for mk in MARKERS.finditer(text):
            add(no, "warning", "marker", f"Unresolved {mk.group(1)} marker.", "Resolve or remove it.")

        for lm in LINK.finditer(line):
            is_img, label, target = lm.group(1) == "!", lm.group(2), lm.group(3)
            if is_img and not label.strip():
                add(no, "error", "alt-text", f"Image has no alt text: {target}",
                    "Describe the image's purpose.")
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            local = (path.parent / target.split("#")[0]).resolve()
            if target.split("#")[0] and not local.exists():
                add(no, "error", "broken-link", f"Link target not found: {target}",
                    "Fix the path or remove the link.")

        if not line.strip():
            continue
        body.append((no, text))

        low = " " + text.lower() + " "
        for word, fix in FILLER.items():
            if re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w-])", low):
                add(no, "warning", "word-choice", f"Discouraged word or phrase: '{word}'.", fix)

        for pm in PASSIVE.finditer(text):
            add(no, "warning", "passive-voice", f"Possible passive voice: '{pm.group(0)}'.",
                "Rewrite in active voice if the actor is known.")

        plain = re.sub(r"[#>*_|\[\]()]", " ", text)
        for sentence in re.split(r"(?<=[.!?])\s+", plain):
            n = len(sentence.split())
            if n > max_words:
                add(no, "warning", "long-sentence", f"Sentence has {n} words (limit {max_words}).",
                    "Split it into shorter sentences or a list.")

    if not h1_lines:
        add(1, "error", "h1", "No H1 heading found.", "Add one H1 that matches the topic title.")
    elif len(h1_lines) > 1:
        add(h1_lines[1], "error", "h1", f"{len(h1_lines)} H1 headings found.", "Keep exactly one H1.")

    if first_h1:
        nxt = next((l for l in lines[first_h1:] if l.strip()), "")
        if HEADING.match(nxt) or nxt.lstrip().startswith(("1.", "-", "*", "|", "```")):
            add(first_h1, "info", "intro", "No introductory sentence under the H1.",
                "Add one or two sentences saying what the topic covers and who it is for.")
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    ap.add_argument("--max-sentence-words", type=int, default=30)
    args = ap.parse_args()

    root = Path(args.target)
    files = sorted(root.rglob("*.md")) if root.is_dir() else [root]
    if not files:
        sys.exit(f"No Markdown files found in {root}")

    findings = []
    for f in files:
        findings += check_file(f, args.max_sentence_words)

    order = {"error": 0, "warning": 1, "info": 2}
    findings.sort(key=lambda x: (x["file"], order[x["severity"]], x["line"]))

    if args.format == "json":
        print(json.dumps({"files_checked": len(files), "findings": findings}, indent=2))
        return

    counts = {s: sum(1 for x in findings if x["severity"] == s) for s in order}
    print("# Documentation quality report\n")
    print(f"| Files checked | Errors | Warnings | Info |\n|---|---|---|---|\n"
          f"| {len(files)} | {counts['error']} | {counts['warning']} | {counts['info']} |\n")
    current = None
    for x in findings:
        if x["file"] != current:
            current = x["file"]
            print(f"\n## {current}\n\n| Line | Severity | Check | Issue | Suggested fix |\n|---|---|---|---|---|")
        msg = x["message"].replace("|", "\\|")
        print(f"| {x['line']} | {x['severity']} | {x['check']} | {msg} | {x['fix']} |")
    if not findings:
        print("No issues found.")


if __name__ == "__main__":
    main()
