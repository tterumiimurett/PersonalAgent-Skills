#!/usr/bin/env python3
"""Validate that a translated paper page preserves source DOM structure.

This is intentionally conservative: it should fail simplified/generated pages
that move figures/tables, drop arXiv citation classes, or collapse MathML.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULT_BAD_TERMS = [
    "耳语", "令牌", "变压器", "法学硕士", "抽象的", "发货",
    "思考者", "说话者", "代币", "莫希", "莫西", "咪咪", "敏莫",
    "火红聊天", "闲置的", "ZXQ", "【P", "Idle/听", "(二) a",
    "Full-duplexspoken", "双重的",
]

_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")
_SLASH_SPACE_RE = re.compile(r"\s*/\s*")
_FIGURE_RE = re.compile(r"<figure\b")
_TABLE_RE = re.compile(r"<table\b")
_QUOTED_ID_RE = re.compile(r'''id=(?:"([^"]*)"|'([^']*)')''')


def quoted_ids(html: str) -> set[str]:
    """Collect IDs recognized by the validator in one pass over the HTML."""
    return {
        match.group(1) if match.group(1) is not None else match.group(2)
        for match in _QUOTED_ID_RE.finditer(html)
    }


def count_any(html: str, needles: list[str]) -> int:
    return sum(html.count(n) for n in needles)


def count_matches(pattern: re.Pattern[str], html: str) -> int:
    """Count regex matches without materialising a list for large papers."""
    return sum(1 for _ in pattern.finditer(html))


def visible_text(html: str) -> str:
    text = _TAG_RE.sub(" ", html)
    text = _SPACE_RE.sub(" ", text)
    # Browser innerText can concatenate split spans around slashes; approximate it.
    text = _SLASH_SPACE_RE.sub("/", text)
    text = text.replace("（ 二 ）", "(二)").replace("（二）", "(二)")
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("html", help="Path to translated index.html")
    ap.add_argument("--min-size", type=int, default=0)
    ap.add_argument("--min-figures", type=int, default=0)
    ap.add_argument("--min-tables", type=int, default=0)
    ap.add_argument("--min-cites", type=int, default=0)
    ap.add_argument("--min-math", type=int, default=0)
    ap.add_argument("--require-id", action="append", default=[])
    ap.add_argument("--bad-term", action="append", default=[])
    ap.add_argument("--good-term", action="append", default=[])
    args = ap.parse_args()

    path = Path(args.html)
    if not path.exists():
        print(f"FAIL missing file: {path}")
        return 2
    html = path.read_text(encoding="utf-8", errors="ignore")
    text = visible_text(html)

    html_size = path.stat().st_size
    metrics = {
        "size": html_size,
        "article_ltx_document": html.count("ltx_document"),
        "figures": count_matches(_FIGURE_RE, html),
        "tables": count_matches(_TABLE_RE, html),
        "ltx_cites_refs": count_any(html, ["ltx_cite", "ltx_ref"]),
        "math": count_any(html, ["<math", "ltx_Math", "ltx_equation", "MathML"]),
    }
    print("METRICS")
    for k, v in metrics.items():
        print(f"  {k}: {v}")

    failures: list[str] = []
    if args.min_size and metrics["size"] < args.min_size:
        failures.append(f"size {metrics['size']} < {args.min_size}")
    if metrics["article_ltx_document"] <= 0:
        failures.append("missing article.ltx_document / ltx_document marker")
    if args.min_figures and metrics["figures"] < args.min_figures:
        failures.append(f"figures {metrics['figures']} < {args.min_figures}")
    if args.min_tables and metrics["tables"] < args.min_tables:
        failures.append(f"tables {metrics['tables']} < {args.min_tables}")
    if args.min_cites and metrics["ltx_cites_refs"] < args.min_cites:
        failures.append(f"ltx citations/refs {metrics['ltx_cites_refs']} < {args.min_cites}")
    if args.min_math and metrics["math"] < args.min_math:
        failures.append(f"math markers {metrics['math']} < {args.min_math}")

    if args.require_id:
        document_ids = quoted_ids(html)
        for rid in args.require_id:
            if rid not in document_ids:
                failures.append(f"missing id={rid}")
    bad_terms = list(dict.fromkeys(DEFAULT_BAD_TERMS + args.bad_term))
    for term in bad_terms:
        c = text.count(term)
        if c:
            failures.append(f"bad term present {term!r}: {c}")
    for term in args.good_term:
        if term not in text:
            failures.append(f"good term missing {term!r}")

    # Heuristic for the known bad integration pattern: tables represented only as cards.
    if "table-card" in html and metrics["tables"] < args.min_tables:
        failures.append("table-card summaries present while real table count is too low")

    if failures:
        print("FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
