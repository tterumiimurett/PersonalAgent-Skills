# WebArena arXiv figure recovery and staging QA lessons

Session: arXiv `2307.13854v4` (`WebArena: A Realistic Web Environment for Building Autonomous Agents`).

## Recovering empty arXiv HTML image nodes

The LaTeXML HTML contained six in-paper `<img>` nodes with stable IDs but empty `src` attributes and `ltx_missing_image` classes. Do not treat an empty arXiv HTML image URL as evidence that the paper has no figure asset.

Recovery procedure:

1. Audit active `\includegraphics` statements in the TeX inclusion graph, excluding commented and unreachable files.
2. Match each in-flow HTML image ID/figure caption to the corresponding active TeX source asset.
3. Preserve the existing `<img id>` and figure position; replace only `src` and missing-image classes.
4. If the source asset is PDF and SVG conversion is unavailable or inappropriate, render the first page with PyMuPDF at about 1800px width:

```python
import fitz
from pathlib import Path
src = Path("figure.pdf")
out = Path("figure.png")
doc = fitz.open(src)
page = doc[0]
scale = 1800 / page.rect.width
pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
pix.save(out)
```

5. Keep the original PDF untouched. Wrap dense screenshot figures in a link to the full-resolution web render so small labels remain inspectable.
6. Record both the TeX-source manifest and the final HTML-ID → rendered-asset mapping.

This paper mapped:

- `S1.F1.g1` → `figs/webarena.pdf`
- `S2.F2.g1` → `figs/main_example.pdf`
- `S2.F3.g1` → `figs/observation_space.pdf`
- `S5.T3.g1` → `figs/template_success_rate.pdf`
- `A1.F6.g1` → `figs/site_distribution.pdf`
- `A1.F11.g1` → `figs/errors_1.pdf`

## Asset counting discipline

Distinguish:

- semantic `<figure>` count;
- real `<table>` count;
- actual raster/vector image-node count;
- active TeX figure assets;
- commented or unreachable TeX assets.

For WebArena these numbers differ materially: the semantic HTML has 19 `<figure>` elements but only six image nodes. Reporting only one count is misleading.

## Visual verification

HTTP 200 and `naturalWidth > 0` are necessary but insufficient. Produce a labeled contact sheet of every delivered figure and inspect for cropping, blank pages, excessive whitespace, aspect-ratio errors, and legibility. Also record intrinsic and rendered dimensions. Dense figures should remain openable at full resolution.

## Structural-count caveat

Use BeautifulSoup/parser comparisons as the primary proof that all source IDs remain present. Browser HTML parsing can normalize invalid or complex nested table markup and produce a lower generic `[id]` element count even when core semantic selectors match. In the browser, verify stable representative anchors plus exact counts for sections, figures, tables, math, citations, and references; do not fail solely because browser-wide `[id]` count differs from the source parser count.

## Agent timing lesson

Record batch dispatch time before delegation and completion time as each result arrives. Delegate-reported duration is useful, but reconstructing start time later from output-file mtime is only a documented fallback. Run logs should mark inferred timestamps explicitly rather than presenting them as observed times.
