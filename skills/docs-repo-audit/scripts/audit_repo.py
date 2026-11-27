#!/usr/bin/env python3
"""Inventory and health audit for a documentation repository.

Usage:
    python3 audit_repo.py <docs-root> [--current-version 3.2] [--stale-days 365]
                          [--deprecated "Term A,Term B"] [--out audit]

Scans .md, .dita and .ditamap files. Standard library only.
"""
import argparse
import csv
import datetime as dt
import difflib
import re
import subprocess
from pathlib import Path

EXTS = {".md", ".dita", ".ditamap", ".xml"}
MD_LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")
XML_HREF = re.compile(r"\b(?:href|conref)=\"([^\"#]+)")
VERSION = re.compile(r"\b(?:v|version\s*|release\s*)(\d+(?:\.\d+)?)", re.I)
ENTRY_POINTS = {"index.md", "readme.md", "_index.md"}


def title_of(path, text):
    if path.suffix == ".md":
        m = re.search(r"^#\s+(.+)$", text, re.M)
    else:
        m = re.search(r"<title>(.*?)</title>", text, re.S)
    return re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else path.stem


def plain_text(path, text):
    if path.suffix != ".md":
        text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"[#*_`>|\[\]()]", " ", text)).strip().lower()


def last_updated(path, root):
    try:
        out = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%cs", "--", str(path)],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        if out:
            return dt.date.fromisoformat(out), "git"
    except Exception:
        pass
    return dt.date.fromtimestamp(path.stat().st_mtime), "file"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--current-version", type=float, default=None)
    ap.add_argument("--stale-days", type=int, default=365)
    ap.add_argument("--deprecated", default="")
    ap.add_argument("--similarity", type=float, default=0.85)
    ap.add_argument("--out", default="audit")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    files = sorted(p for p in root.rglob("*") if p.suffix.lower() in EXTS and p.is_file())
    deprecated = [t.strip() for t in args.deprecated.split(",") if t.strip()]
    today = dt.date.today()

    topics, inbound = {}, {p: 0 for p in files}
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        links = MD_LINK.findall(text) if p.suffix == ".md" else XML_HREF.findall(text)
        broken = []
        for target in links:
            if re.match(r"^[a-z]+:", target):
                continue
            dest = (p.parent / target).resolve()
            if dest in inbound and dest != p:
                inbound[dest] += 1
            elif not dest.exists():
                broken.append(target)
        updated, source = last_updated(p, root)
        versions = sorted({float(v) for v in VERSION.findall(text)})
        topics[p] = {
            "text": plain_text(p, text),
            "title": title_of(p, text),
            "broken": broken,
            "updated": updated,
            "date_source": source,
            "versions": versions,
            "deprecated": [t for t in deprecated if t.lower() in text.lower()],
        }

    # Near-duplicate detection (pairwise; fine for repos up to a few thousand topics).
    dupes = {p: [] for p in files}
    items = [(p, t["text"]) for p, t in topics.items() if len(t["text"]) > 200]
    for i, (a, ta) in enumerate(items):
        for b, tb in items[i + 1:]:
            sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
            if sm.real_quick_ratio() < args.similarity or sm.quick_ratio() < args.similarity:
                continue
            r = sm.ratio()
            if r >= args.similarity:
                dupes[a].append((b, r))
                dupes[b].append((a, r))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in files:
        t = topics[p]
        rel = p.relative_to(root).as_posix()
        age = (today - t["updated"]).days
        stale = age > args.stale_days
        orphan = inbound[p] == 0 and p.name.lower() not in ENTRY_POINTS and p.suffix != ".ditamap"
        old_only = bool(args.current_version and t["versions"] and max(t["versions"]) < args.current_version)
        reasons = []
        if orphan:
            reasons.append("orphaned (no inbound links)")
        if stale:
            reasons.append(f"not updated in {age} days")
        if old_only:
            reasons.append(f"mentions only old versions ({', '.join(map(str, t['versions']))})")
        if t["broken"]:
            reasons.append(f"{len(t['broken'])} broken link(s)")
        if t["deprecated"]:
            reasons.append("deprecated terms: " + ", ".join(t["deprecated"]))
        if dupes[p]:
            reasons.append("near-duplicate of " + ", ".join(
                f"{d.relative_to(root).as_posix()} ({r:.0%})" for d, r in dupes[p]))

        if old_only or (orphan and stale):
            action = "Retire"
        elif dupes[p]:
            action = "Merge"
        elif reasons:
            action = "Update"
        else:
            action = "Keep"
        rows.append({
            "path": rel, "title": t["title"], "words": len(t["text"].split()),
            "last_updated": t["updated"].isoformat(), "date_source": t["date_source"],
            "inbound_links": inbound[p], "broken_links": "; ".join(t["broken"]),
            "versions_mentioned": ", ".join(map(str, t["versions"])),
            "deprecated_terms": ", ".join(t["deprecated"]),
            "suggested_action": action, "reasons": "; ".join(reasons),
        })

    with open(out / "inventory.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["path"])
        w.writeheader()
        w.writerows(rows)

    counts = {a: sum(r["suggested_action"] == a for r in rows) for a in ["Retire", "Merge", "Update", "Keep"]}
    lines = ["# Documentation audit summary", "",
             f"Scanned **{len(rows)}** topics in `{root.name}` on {today.isoformat()}.", "",
             "| Retire | Merge | Update | Keep |", "|---|---|---|---|",
             f"| {counts['Retire']} | {counts['Merge']} | {counts['Update']} | {counts['Keep']} |", "",
             "## Topics needing action", "", "| Topic | Action | Reasons |", "|---|---|---|"]
    order = {"Retire": 0, "Merge": 1, "Update": 2, "Keep": 3}
    for r in sorted(rows, key=lambda r: order[r["suggested_action"]]):
        if r["suggested_action"] != "Keep":
            lines.append(f"| `{r['path']}` | {r['suggested_action']} | {r['reasons']} |")
    lines += ["", "> Suggested actions are heuristics. Confirm each one before acting; "
              "never retire content without stakeholder sign-off."]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Audited {len(rows)} topics -> {out}/inventory.csv, {out}/summary.md")
    print("  " + ", ".join(f"{k}: {v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
