#!/usr/bin/env python3
"""Render arXiv TeX source figures (usually figs/*.pdf) to JPG files."""
from __future__ import annotations

import json
import pathlib
import sys

try:
    import fitz  # PyMuPDF
except Exception as exc:  # pragma: no cover
    raise SystemExit("PyMuPDF is required: python3 -m pip install pymupdf") from exc


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: render_arxiv_figures.py SOURCE_DIR OUT_DIR", file=sys.stderr)
        return 2
    source_dir = pathlib.Path(sys.argv[1]).expanduser().resolve()
    out_dir = pathlib.Path(sys.argv[2]).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    candidates = sorted(source_dir.glob("figs/*.pdf")) + sorted(source_dir.glob("figures/*.pdf"))
    if not candidates:
        candidates = sorted(source_dir.rglob("*.pdf"))
    rendered = []
    for pdf in candidates:
        doc = fitz.open(pdf)
        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=fitz.Matrix(2.4, 2.4), alpha=False)
            name = f"{pdf.stem}.jpg" if len(doc) == 1 else f"{pdf.stem}-{i+1}.jpg"
            dest = out_dir / name
            pix.save(dest, jpg_quality=92)
            rendered.append({
                "source": str(pdf.relative_to(source_dir)) if pdf.is_relative_to(source_dir) else str(pdf),
                "out": str(dest),
                "width": pix.width,
                "height": pix.height,
                "bytes": dest.stat().st_size,
            })
    print(json.dumps(rendered, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
