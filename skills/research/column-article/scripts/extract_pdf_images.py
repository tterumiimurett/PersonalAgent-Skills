#!/usr/bin/env python3
"""Extract embedded PDF image objects and optionally render page screenshots."""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil

try:
    import fitz  # PyMuPDF
except Exception as exc:  # pragma: no cover
    raise SystemExit("PyMuPDF is required: python3 -m pip install pymupdf") from exc


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    parser.add_argument("out_dir")
    parser.add_argument("--render-pages", type=int, default=12, help="render first N pages to JPG; 0 disables")
    args = parser.parse_args()
    pdf = pathlib.Path(args.pdf).expanduser().resolve()
    out_dir = pathlib.Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf)
    items = []
    # Keep only metadata and the first extracted file per xref. Retaining every
    # image byte string until process exit makes peak memory grow with the sum
    # of unique embedded images; later occurrences can copy the first file.
    image_cache: dict[int, tuple[pathlib.Path, str, int | None, int | None, int]] = {}
    for page_idx, page in enumerate(doc):
        for img_idx, img in enumerate(page.get_images(full=True), start=1):
            xref = img[0]
            cached = image_cache.get(xref)
            if cached is None:
                base = doc.extract_image(xref)
                ext = base.get("ext", "png")
                dest = out_dir / f"p{page_idx+1:02d}-img{img_idx:02d}.{ext}"
                image_bytes = base["image"]
                dest.write_bytes(image_bytes)
                width = base.get("width")
                height = base.get("height")
                byte_count = len(image_bytes)
                image_cache[xref] = (dest, ext, width, height, byte_count)
            else:
                first_dest, ext, width, height, byte_count = cached
                dest = out_dir / f"p{page_idx+1:02d}-img{img_idx:02d}.{ext}"
                shutil.copyfile(first_dest, dest)
            items.append({
                "kind": "embedded",
                "page": page_idx + 1,
                "out": str(dest),
                "width": width,
                "height": height,
                "bytes": byte_count,
            })
    for page_idx in range(min(len(doc), max(0, args.render_pages))):
        page = doc[page_idx]
        pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
        dest = out_dir / f"page-{page_idx+1:02d}.jpg"
        pix.save(dest, jpg_quality=88)
        items.append({"kind": "page-render", "page": page_idx + 1, "out": str(dest), "width": pix.width, "height": pix.height, "bytes": dest.stat().st_size})
    print(json.dumps({"pages": len(doc), "items": items}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
