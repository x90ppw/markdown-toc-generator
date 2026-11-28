#!/usr/bin/env python3
"""markdown-toc-generator: generate a table of contents for a Markdown file.

Usage:
    python toc.py README.md                 # print the TOC to stdout
    python toc.py README.md -o TOC.md       # write the TOC to a file
    python toc.py README.md --in-place      # insert/replace the TOC in place
    python toc.py README.md --max-depth 3   # only include headings up to ###

When used with --in-place, the TOC is placed between these markers
(or inserted after the first heading if no markers exist):

    <!-- TOC -->
    <!-- /TOC -->

Anchor links follow GitHub's slug rules: lowercase, spaces become
hyphens, punctuation is stripped, duplicate headings get -1, -2, ...
"""

import argparse
import re
import sys
from pathlib import Path

TOC_START = "<!-- TOC -->"
TOC_END = "<!-- /TOC -->"

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def slugify(text: str, seen: dict) -> str:
    """Turn a heading into a GitHub-style anchor slug."""
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug, flags=re.UNICODE)
    slug = re.sub(r"\s+", "-", slug).strip("-")
    if not slug:
        slug = "section"
    if slug in seen:
        seen[slug] += 1
        slug = f"{slug}-{seen[slug]}"
    else:
        seen[slug] = 0
    return slug


def extract_headings(lines: list[str], max_depth: int) -> list[tuple[int, str]]:
    """Return (level, title) pairs, skipping headings inside code fences."""
    headings = []
    in_fence = False
    fence_marker = ""
    for line in lines:
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            level = len(match.group(1))
            title = match.group(2).strip()
            if level <= max_depth and title:
                headings.append((level, title))
    return headings


def build_toc(headings: list[tuple[int, str]]) -> str:
    """Render the heading list as a nested Markdown list."""
    if not headings:
        return ""
    seen: dict[str, int] = {}
    base = min(level for level, _ in headings)
    out = []
    for level, title in headings:
        indent = "  " * (level - base)
        anchor = slugify(title, seen)
        out.append(f"{indent}- [{title}](#{anchor})")
    return "\n".join(out)


def insert_toc(lines: list[str], toc: str) -> list[str]:
    """Insert the TOC between markers, or after the first heading."""
    start = end = None
    for i, line in enumerate(lines):
        if TOC_START in line and start is None:
            start = i
        if TOC_END in line and start is not None:
            end = i
            break
    block = [TOC_START, "", toc, "", TOC_END]
    if start is not None and end is not None:
        return lines[: start + 1] + ["", toc, ""] + lines[end:]
    for i, line in enumerate(lines):
        if HEADING_RE.match(line):
            return lines[: i + 1] + ["", *block, ""] + lines[i + 1 :]
    return block + [""] + lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a table of contents for a Markdown file."
    )
    parser.add_argument("file", help="Markdown file to read")
    parser.add_argument("-o", "--output", help="Write the TOC to this file")
    parser.add_argument(
        "--in-place", action="store_true",
        help="Insert/replace the TOC inside the file (between <!-- TOC --> markers)",
    )
    parser.add_argument(
        "--max-depth", type=int, default=6, choices=range(1, 7),
        help="Deepest heading level to include (default: 6)",
    )
    args = parser.parse_args(argv)

    path = Path(args.file)
    if not path.is_file():
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 1

    lines = path.read_text(encoding="utf-8").splitlines()
    headings = extract_headings(lines, args.max_depth)
    if not headings:
        print("error: no headings found", file=sys.stderr)
        return 1
    toc = build_toc(headings)

    if args.in_place:
        path.write_text("\n".join(insert_toc(lines, toc)) + "\n", encoding="utf-8")
        print(f"TOC written into {args.file} ({len(headings)} headings)")
    elif args.output:
        Path(args.output).write_text(toc + "\n", encoding="utf-8")
        print(f"TOC written to {args.output} ({len(headings)} headings)")
    else:
        print(toc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
