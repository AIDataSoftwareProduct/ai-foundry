#!/usr/bin/env python3
"""Convert Library PDFs into normalized markdown sources for the librarian index (LIB-003).

Each PDF's text is extracted page by page with poppler's pdftotext. Consecutive
pages are grouped until a group holds at least --target characters, and each
group becomes an H2 section '## p<a>-<b>: <first meaningful line>', which is
what rebuild.py chunks on. Frontmatter links back to the original with a
file_path relative to agents/librarian, so the Library itself is never touched.

Usage (from agents/librarian):
  uv run python scripts/pdf_to_md.py --out data/normalized "<path to pdf>" [...]
  uv run python scripts/pdf_to_md.py --out <scratch dir> --per-page "<pdf>" ...

Refuses to write anywhere inside Knowledge-Factory/3-Resources (the Library is read-only).
Stdlib only; needs pdftotext on PATH.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

LIBRARIAN = Path(__file__).resolve().parents[1]
FACTORY = LIBRARIAN.parents[2]           # Factory root
RESOURCES = FACTORY / "Knowledge-Factory" / "3-Resources"
LOW_TEXT_CHARS_PER_PAGE = 100


def slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return "pdf-" + (s[:60].rstrip("-") or "untitled")


def extract_pages(pdf: Path) -> list[str]:
    out = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"],
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    pages = out.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    return [clean(p) for p in pages]


def clean(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        line = re.sub(r"^#+\s*", "", line)   # page text must never create its own headings
        if line:
            lines.append(line)
    return "\n".join(lines)


def running_headers(pages: list[str]) -> set[str]:
    """Lines that open more than a third of the pages (e.g. 'Preprint', a report title)."""
    counts: dict[str, int] = {}
    for p in pages:
        for line in p.splitlines()[:2]:
            counts[line] = counts.get(line, 0) + 1
    return {l for l, n in counts.items() if len(pages) >= 3 and n > len(pages) / 3}


def heading_line(text: str, skip: set[str] = frozenset()) -> str:
    """First line with at least 3 letters, skipping running headers, handles and page numbers."""
    for line in text.splitlines():
        if line in skip or line.startswith("@") or sum(c.isalpha() for c in line) < 3:
            continue
        return line[:60].rstrip(" -:|")
    return "untitled"


def group_pages(pages: list[str], target: int, per_page: bool) -> list[tuple[int, int, str]]:
    groups, start, buf = [], None, []
    for i, text in enumerate(pages, 1):
        if not text:
            continue
        if start is None:
            start = i
        buf.append(text)
        if per_page or sum(len(b) for b in buf) >= target:
            groups.append((start, i, "\n\n".join(buf)))
            start, buf = None, []
    if buf:
        groups.append((start, len(pages), "\n\n".join(buf)))
    return groups


def convert(pdf: Path, out_dir: Path, target: int, per_page: bool) -> Path:
    pages = extract_pages(pdf)
    chars = sum(len(p) for p in pages)
    status = "ok" if pages and chars / len(pages) >= LOW_TEXT_CHARS_PER_PAGE else "low_text"
    rel = Path(os.path.relpath(pdf.resolve(), LIBRARIAN)).as_posix()
    title = pdf.stem.replace('"', "'").strip()
    slug = slugify(pdf.stem)
    mode = "one section per page" if per_page else f"pages grouped to >= {target} chars"
    lines = [
        "---",
        f"source_id: {slug}",
        f'title: "{title}"',
        f'file_path: "{rel}"',
        "file_type: pdf",
        f"imported_at: {date.today().isoformat()}",
        f"parsing_status: {status}",
        f'parsing_notes: "pdftotext; {len(pages)} pages, {chars} chars; {mode} (LIB-003)"',
        "---",
        "",
        f"# {title}",
        "",
    ]
    skip = running_headers(pages)
    for a, b, text in group_pages(pages, target, per_page):
        span = f"p{a}" if a == b else f"p{a}-{b}"
        lines += [f"## {span}: {heading_line(text, skip)}", "", text, ""]
    out = out_dir / f"{slug}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdfs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--target", type=int, default=1800)
    ap.add_argument("--per-page", action="store_true")
    args = ap.parse_args()
    out_dir = args.out.resolve()
    if out_dir == RESOURCES or RESOURCES in out_dir.parents:
        sys.exit(f"refusing to write inside {RESOURCES} (Library is read-only)")
    out_dir.mkdir(parents=True, exist_ok=True)
    for pdf in args.pdfs:
        path = convert(pdf, out_dir, args.target, args.per_page)
        print(f"{path.name}  <-  {pdf.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
