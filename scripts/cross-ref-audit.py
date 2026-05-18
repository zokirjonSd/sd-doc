#!/usr/bin/env python3
"""
Phase 26 — Cross-reference audit.

For every doc page, find mentions of:
  - Concept names (from docs/concepts/)
  - Module names (from docs/modules/)
  - sd-cs and sd-billing module names
  - Flow names (from docs/flows/)
  - Page-to-module map entries

…that are NOT already hyperlinked. Reports the misses as a list so a
follow-up writer can add "See also" links or inline links.

Output: build/cross-ref-audit.txt (human-readable report)

Usage:
    python3 scripts/cross-ref-audit.py
    python3 scripts/cross-ref-audit.py --locale en
    python3 scripts/cross-ref-audit.py --min-count 3   # only mentions with N+ occurrences
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "build" / "cross-ref-audit.txt"

# Canonical pages — these become link targets
CANONICAL_DIRS = {
    "concept":      "docs/concepts",
    "module":       "docs/modules",
    "sd-cs module": "docs/sd-cs/modules",
    "sd-billing module": "docs/sd-billing/modules",
    "flow":         "docs/flows",
    "settings":     "docs/reference/settings",
    "security":     "docs/security",
}

# Locales to scan
LOCALES = ["en", "ru", "uz"]

I18N_SUBTREE = "docusaurus-plugin-content-docs"


def collect_canonical_targets() -> dict[str, dict]:
    """Build a name → {kind, url, ...} index of canonical pages."""
    targets = {}
    for kind, dir_rel in CANONICAL_DIRS.items():
        dir_abs = REPO / dir_rel
        if not dir_abs.exists():
            continue
        for md in dir_abs.rglob("*.md"):
            if md.name == "index.md":
                continue
            name = md.stem.replace("-", " ")          # 'order-end-to-end' → 'order end to end'
            stem_kebab = md.stem                       # 'order-end-to-end'
            url_path = "/" + str(md.relative_to(REPO / "docs").with_suffix("")).replace("\\", "/")
            url = f"/docs{url_path}"
            targets[stem_kebab] = {
                "kind": kind,
                "url": url,
                "name": name,
                "stem": stem_kebab,
                "file": str(md.relative_to(REPO)),
            }
    return targets


def scan_file(path: Path, targets: dict[str, dict]) -> list[dict]:
    """Find unlinked mentions of canonical names in a markdown file."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []

    # Strip code blocks (```...```), inline code (`...`), and existing markdown links
    # so we don't get false positives.
    text_clean = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text_clean = re.sub(r"`[^`]+`", "", text_clean)
    # Remove existing link bodies — `[text](url)` becomes empty so we don't double-count
    text_clean = re.sub(r"\[[^\]]+\]\([^)]+\)", "", text_clean)

    misses = []
    for stem, t in targets.items():
        # Match the kebab name as a whole word — case insensitive
        # e.g. 'orders' would match 'orders module' but only as word
        pattern = re.compile(r"\b" + re.escape(stem) + r"\b", re.IGNORECASE)
        count = len(pattern.findall(text_clean))
        if count > 0:
            misses.append({**t, "count": count})
    return misses


def walk(args: argparse.Namespace) -> int:
    targets = collect_canonical_targets()
    print(f"Loaded {len(targets)} canonical link targets", file=sys.stderr)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    summary = defaultdict(int)
    misses_per_file = []

    sources = []
    for loc in LOCALES:
        if args.locale and args.locale != loc:
            continue
        if loc == "en":
            sources.append((REPO / "docs", "en"))
        else:
            sources.append((REPO / "i18n" / loc / I18N_SUBTREE / "current", loc))

    for src, loc in sources:
        if not src.exists():
            continue
        for md in src.rglob("*.md"):
            # Skip canonical files themselves
            if md.name == "index.md":
                continue
            # Skip files that ARE the canonical target (no self-reference)
            stem = md.stem
            if stem in targets and targets[stem]["file"] == str(md.relative_to(REPO)):
                continue
            misses = scan_file(md, targets)
            misses = [m for m in misses if m["stem"] != stem]
            misses = [m for m in misses if m["count"] >= args.min_count]
            if misses:
                misses_per_file.append({
                    "file": str(md.relative_to(REPO)),
                    "locale": loc,
                    "misses": misses,
                })
                for m in misses:
                    summary[m["kind"]] += 1

    # Write report
    with OUT.open("w", encoding="utf-8") as f:
        f.write(f"# Cross-reference audit\n\n")
        f.write(f"Canonical targets: {len(targets)}\n")
        f.write(f"Files with unlinked mentions: {len(misses_per_file)}\n\n")
        f.write("## By category\n\n")
        for kind, c in sorted(summary.items(), key=lambda x: -x[1]):
            f.write(f"- {kind}: {c} unlinked mentions across files\n")
        f.write("\n## Per-file detail\n\n")
        for entry in sorted(misses_per_file, key=lambda x: -len(x["misses"])):
            f.write(f"### {entry['file']} ({entry['locale']})\n")
            for m in sorted(entry["misses"], key=lambda x: -x["count"]):
                f.write(f"  - {m['kind']:18s} {m['stem']:30s} ({m['count']}x)  → would link to {m['url']}\n")
            f.write("\n")

    print(f"\nReport written: {OUT.relative_to(REPO)}", file=sys.stderr)
    print(f"Files with misses: {len(misses_per_file)}", file=sys.stderr)
    total_misses = sum(len(e["misses"]) for e in misses_per_file)
    print(f"Total unlinked mentions: {total_misses}", file=sys.stderr)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit cross-references in sd-docs.")
    ap.add_argument("--locale", choices=LOCALES, help="Only this locale")
    ap.add_argument("--min-count", type=int, default=1, help="Min occurrences to report (default 1)")
    args = ap.parse_args()
    return walk(args)


if __name__ == "__main__":
    sys.exit(main())
