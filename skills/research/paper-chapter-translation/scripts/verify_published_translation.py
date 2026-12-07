#!/usr/bin/env python3
"""Deterministic verification for a published paper-translation HTML page.

Usage:
  python3 verify_published_translation.py \
    /home/clawdbot/public/<slug>-translation-desktop/index.html \
    http://127.0.0.1:8090/<slug>-translation-desktop/ \
    http://PUBLIC_IP:8090/<slug>-translation-desktop/

Checks non-empty HTML, structural counts, local image existence, and HTTP status/body
for one or more URLs. Browser-only checks (naturalWidth, console, rendered overflow,
MathJax completion) must still be run separately.
"""
from __future__ import annotations

import re
import stat
import sys
import urllib.parse
import urllib.request
from pathlib import Path


_SECTION_RE = re.compile(r"<section\b", re.I)
_FIGURE_RE = re.compile(r"<figure\b", re.I)
_TABLE_RE = re.compile(r"<table\b", re.I)
_IMAGE_SRC_RE = re.compile(r'<img\b[^>]*\bsrc=["\']([^"\']+)', re.I)
_REMOTE_URL_RE = re.compile(r"https?://")


def count_matches(pattern: re.Pattern[str], text: str) -> int:
    """Count matches without allocating a list proportional to the HTML size."""
    return sum(1 for _ in pattern.finditer(text))


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__.strip())
        return 2

    html_path = Path(sys.argv[1]).resolve()
    if not html_path.is_file():
        print(f"FAIL html missing/empty: {html_path}")
        return 1

    html_size = html_path.stat().st_size
    if html_size == 0:
        print(f"FAIL html missing/empty: {html_path}")
        return 1

    text = html_path.read_text(encoding="utf-8")
    print(
        "HTML",
        html_size,
        "bytes;",
        "sections", count_matches(_SECTION_RE, text),
        "figures", count_matches(_FIGURE_RE, text),
        "tables", count_matches(_TABLE_RE, text),
    )

    failed = False
    asset_cache: dict[str, tuple[bool, int]] = {}
    for match in _IMAGE_SRC_RE.finditer(text):
        src = match.group(1)
        if _REMOTE_URL_RE.match(src):
            print("REMOTE_IMAGE", src)
            continue
        # Cache-busting query strings and fragments are URL metadata, not part
        # of the local filesystem path.
        local_src = urllib.parse.urlsplit(src).path
        cached = asset_cache.get(local_src)
        if cached is None:
            asset = (html_path.parent / local_src).resolve()
            try:
                asset_stat = asset.stat()
                asset_size = asset_stat.st_size
                ok = stat.S_ISREG(asset_stat.st_mode) and asset_size > 0
            except OSError:
                asset_size = 0
                ok = False
            cached = ok, asset_size
            asset_cache[local_src] = cached
        ok, asset_size = cached
        print("IMAGE", "OK" if ok else "FAIL", src, asset_size if ok else 0)
        failed |= not ok

    http_cache: dict[str, tuple[bool, tuple[object, ...]]] = {}
    for url in sys.argv[2:]:
        cached = http_cache.get(url)
        if cached is None:
            try:
                with urllib.request.urlopen(url, timeout=20) as response:
                    body_size = 0
                    while chunk := response.read(64 * 1024):
                        body_size += len(chunk)
                    ok = response.status == 200 and body_size > 0
                    line = ("HTTP", "OK" if ok else "FAIL", response.status, body_size, url)
            except Exception as exc:
                ok = False
                line = ("HTTP FAIL", url, type(exc).__name__, str(exc))
            cached = ok, line
            http_cache[url] = cached
        ok, line = cached
        print(*line)
        failed |= not ok

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
