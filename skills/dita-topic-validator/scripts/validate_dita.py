#!/usr/bin/env python3
"""Structural and editorial checks for DITA 1.3 topics and maps.

Usage:
    python3 validate_dita.py <file-or-folder> [--format markdown|json] [--max-shortdesc-words 50]

Standard library only. Not a replacement for full DTD validation.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

TOPIC_TYPES = {"concept", "task", "reference", "topic", "troubleshooting", "glossentry"}
MAP_TYPES = {"map", "bookmap"}
EMPTY_CHECK = {"p", "cmd", "title", "shortdesc", "li", "entry", "info", "stepresult"}
NON_IMPERATIVE = re.compile(r"^(you\s|the\s|a\s|an\s|this\s|it\s|\w+(ing|s)\b)", re.I)
IMPERATIVE_OK = {"access", "process", "press", "pass", "address", "is"}


def text_of(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def line_of(raw, needle):
    idx = raw.find(needle)
    return raw.count("\n", 0, idx) + 1 if idx >= 0 else 1


def check(path, max_words):
    findings = []
    raw = path.read_text(encoding="utf-8", errors="replace")

    def add(sev, chk, msg, line=1, fix=""):
        findings.append({"file": str(path), "line": line, "severity": sev, "check": chk,
                         "message": msg, "fix": fix})

    try:
        root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", raw, count=1))
    except ET.ParseError as e:
        add("error", "well-formed", f"XML is not well formed: {e}", e.position[0] if e.position else 1,
            "Fix the XML syntax first; other checks can't run.")
        return findings

    tag = root.tag
    # Local references (topics and maps)
    for el in root.iter():
        for attr in ("href", "conref"):
            ref = el.get(attr)
            if not ref or el.get("scope") == "external" or re.match(r"^[a-z]+:", ref):
                continue
            target = ref.split("#")[0]
            if target and not (path.parent / target).exists():
                add("error", "broken-ref", f"<{el.tag} {attr}=\"{ref}\"> points to a missing file.",
                    line_of(raw, ref), "Fix the path or remove the reference.")

    if tag in MAP_TYPES:
        if not text_of(root.find("title")) and not root.get("title"):
            add("warning", "map-title", "Map has no title.", 1, "Add a <title> element.")
        return findings

    if tag not in TOPIC_TYPES:
        add("error", "root", f"Unexpected root element <{tag}>.", 1,
            "Use concept, task, reference, topic, troubleshooting, or glossentry.")
        return findings

    tid = root.get("id")
    if not tid:
        add("error", "id", "Root element has no id attribute.", line_of(raw, f"<{tag}"),
            f'Add id="{path.stem}".')
    elif tid != path.stem:
        add("warning", "id-filename", f'Root id "{tid}" does not match file name "{path.stem}".',
            line_of(raw, f'id="{tid}"'), "Align them unless other content depends on the current id.")

    ids = Counter(el.get("id") for el in root.iter() if el.get("id"))
    for dup, n in ids.items():
        if n > 1:
            add("warning", "duplicate-id", f'id "{dup}" is used {n} times.', line_of(raw, f'id="{dup}"'),
                "Make every id unique within the topic.")

    title = root.find("title")
    if not text_of(title):
        add("error", "title", "Topic has no title, or the title is empty.", 1, "Add a descriptive <title>.")

    sd = root.find("shortdesc")
    if sd is None:
        ab = root.find("abstract")
        sd = ab.find("shortdesc") if ab is not None else None
    if sd is None or not text_of(sd):
        add("warning", "shortdesc", "Missing short description.", line_of(raw, "</title>"),
            "Add a <shortdesc> of one or two sentences stating the topic's purpose.")
    else:
        n = len(text_of(sd).split())
        if n > max_words:
            add("warning", "shortdesc-length", f"Short description has {n} words (limit {max_words}).",
                line_of(raw, "<shortdesc"), "Tighten it to one or two sentences.")

    body = {"concept": "conbody", "reference": "refbody", "task": "taskbody",
            "troubleshooting": "troublebody"}.get(tag)
    if body and root.find(body) is None:
        add("error", "body", f"<{tag}> has no <{body}>.", 1, f"Add a <{body}> element.")

    if tag == "task" and root.find("taskbody") is not None:
        tb = root.find("taskbody")
        if tb.find("steps") is None and tb.find("steps-unordered") is None and tb.find("steps-informal") is None:
            add("error", "steps", "Task has no <steps>.", line_of(raw, "<taskbody"),
                "Add <steps> with one <step> per action.")
        for i, step in enumerate(tb.iter("step"), 1):
            cmd = step.find("cmd")
            if cmd is None:
                add("error", "cmd", f"Step {i} has no <cmd>.", line_of(raw, "<step"), "Add a <cmd>.")
                continue
            c = text_of(cmd)
            first = c.split(" ", 1)[0].lower() if c else ""
            if c and NON_IMPERATIVE.match(c) and first not in IMPERATIVE_OK:
                add("info", "imperative", f'Step {i} may not be imperative: "{c[:60]}"',
                    line_of(raw, c[:30]), "Start the <cmd> with an action verb.")

    for el in root.iter():
        if el.tag in EMPTY_CHECK and not text_of(el) and len(el) == 0:
            add("warning", "empty", f"Empty <{el.tag}> element.", line_of(raw, f"<{el.tag}"),
                "Add content or remove the element.")
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    ap.add_argument("--max-shortdesc-words", type=int, default=50)
    args = ap.parse_args()

    root = Path(args.target)
    files = sorted(p for p in root.rglob("*") if p.suffix in {".dita", ".ditamap"}) if root.is_dir() else [root]
    if not files:
        sys.exit(f"No .dita or .ditamap files found in {root}")
    findings = [f for p in files for f in check(p, args.max_shortdesc_words)]
    order = {"error": 0, "warning": 1, "info": 2}
    findings.sort(key=lambda x: (x["file"], order[x["severity"]], x["line"]))

    if args.format == "json":
        print(json.dumps({"files_checked": len(files), "findings": findings}, indent=2))
        return
    counts = Counter(f["severity"] for f in findings)
    print("# DITA validation report\n")
    print(f"| Files checked | Errors | Warnings | Info |\n|---|---|---|---|\n"
          f"| {len(files)} | {counts['error']} | {counts['warning']} | {counts['info']} |")
    current = None
    for f in findings:
        if f["file"] != current:
            current = f["file"]
            print(f"\n## {current}\n\n| Line | Severity | Check | Issue | Suggested fix |\n|---|---|---|---|---|")
        print(f"| {f['line']} | {f['severity']} | {f['check']} | {f['message'].replace('|', '/')} | {f['fix']} |")
    clean = [p for p in files if not any(f["file"] == str(p) for f in findings)]
    if clean:
        print("\n**No issues:** " + ", ".join(f"`{p.name}`" for p in clean))
    sys.exit(1 if counts["error"] else 0)


if __name__ == "__main__":
    main()
