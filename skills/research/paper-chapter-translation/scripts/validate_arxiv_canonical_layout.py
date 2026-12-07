#!/usr/bin/env python3
"""Validate the mandatory Class A arXiv/PDF translation page shell."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("html", type=Path)
    args = ap.parse_args()
    if not args.html.is_file():
        print(f"FAIL: missing file: {args.html}")
        return 2

    raw = args.html.read_text(encoding="utf-8")
    soup = BeautifulSoup(raw, "html.parser")
    errors: list[str] = []

    for selector in ["header.hero", ".hero .eyebrow", ".hero h1", ".hero .meta", ".hero .note", ".layout", ".layout nav.toc", ".layout .content", ".layout .content article"]:
        if soup.select_one(selector) is None:
            fail(f"missing required shell element: {selector}", errors)

    css = "\n".join(tag.get_text(" ", strip=False) for tag in soup.find_all("style"))
    css_checks = {
        "warm-paper token": r"--paper\s*:\s*#f6efe3",
        "warm gradient": r"linear-gradient\(180deg\s*,\s*#f8f1e8\s*,\s*#efe0cb\)",
        "desktop two-column grid": r"grid-template-columns\s*:\s*280px\s+minmax\(0\s*,\s*1fr\)",
        "sticky TOC": r"\.toc\s*\{[^}]*position\s*:\s*sticky",
        "900px article": r"article\s*\{[^}]*max-width\s*:\s*900px",
        "responsive breakpoint": r"@media\s*\(max-width\s*:\s*900px\)",
    }
    for label, pattern in css_checks.items():
        if re.search(pattern, css, re.S | re.I) is None:
            fail(f"missing canonical CSS contract: {label}", errors)

    if soup.select_one(".arxiv-html-header, arxiv-header, .arxiv-header") is not None:
        fail("raw arXiv navigation chrome is present", errors)

    article = soup.select_one(".content article")
    if article is not None:
        if article.find("section") is None:
            fail("article contains no semantic sections", errors)
        if not article.get_text(" ", strip=True):
            fail("article is empty", errors)

    content_counts = {"section": 0, "figure": 0, "table": 0}
    for element in soup.select(
        ".content article section, .content article figure, .content article table"
    ):
        content_counts[element.name] += 1

    if errors:
        print("FAIL")
        for e in errors:
            print(f"- {e}")
        return 1

    print("PASS")
    print(f"file={args.html}")
    print(f"sections={content_counts['section']}")
    print(f"figures={content_counts['figure']}")
    print(f"tables={content_counts['table']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
