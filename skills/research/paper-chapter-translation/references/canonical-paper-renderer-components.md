# Canonical paper renderer: semantic component and QA contract

Use this reference when a Class A arXiv/PDF paper is rendered with the warm-paper / Claude-design-style shell rather than the source page's visual layout.

## Architectural boundary

A designed shell is not a paper renderer. Keep three layers separate:

1. **Source adapter** — extracts a typed semantic representation from TeX, arXiv/LaTeXML HTML, and PDF evidence while retaining source IDs, order, labels, citations, references, formulas, captions, and bibliography targets.
2. **Deterministic paper renderer** — normalizes source structures into shared paper components and rewrites links/assets consistently.
3. **Visual design shell** — controls typography, color, spacing, hero, TOC, reading width, and responsive behavior. `claude-design` may inform this layer, but must not decide citation semantics, TeX asset selection, footnote structure, or table normalization.

Do not publish the hybrid failure mode: LaTeXML DOM copied into a new shell after discarding the CSS that gave `ltx_*` nodes their visual behavior, with only a few generic rules added. Either preserve native presentation for Class B, or fully normalize Class A semantic components before applying the designed shell.

## Shared component grammar

Every Class A renderer should map source structures into shared components such as:

- `.paper-section`
- `.paper-figure`
- `.paper-figure-grid` / `.paper-figure-panel`
- `.paper-table` with an inner `.table-scroll`
- `.paper-equation`
- `.paper-list`
- `.paper-footnote-ref` and `.paper-footnotes`
- `.paper-bibliography`

Per-paper scripts may supply source mappings and documented edge-case repairs, but must not invent incompatible link, table, list, or figure behavior.

## Link and anchor normalization

Classify every `href` before rendering:

1. Same-paper arXiv links such as `https://arxiv.org/html/<id>#bib.bib35`, `/html/<id>#S3`, and `#S3` become local fragments such as `#bib.bib35` or `#S3` when the target ID exists in the translated page.
2. Genuine external URLs remain external and should use `target="_blank" rel="noopener noreferrer"` where appropriate.
3. Ordinary footnote markers link to local normalized footnotes and footnote backlinks return to the marker. If a footnote body consists only of one genuine external URL, its inline marker links directly to that URL with `target="_blank" rel="noopener noreferrer"`; keep the document-end footnote entry as a source inventory and keep its backlink targeting the marker ID.
4. Missing internal fragment targets are build failures, not warnings.

Release checks:

- zero same-paper absolute arXiv links in article content;
- every local fragment resolves to an existing ID;
- representative section, figure, table, equation, footnote, and bibliography clicks remain on the translated route;
- external links are not mistakenly rewritten as local references.

## Figure and asset policy

Build a figure manifest from TeX before rendering.

- Prefer a source SVG when one exists.
- For vector PDF/EPS figures, attempt a clean SVG export first and embed the SVG as `<img>`.
- Use PNG/WebP only for raster-native content or documented SVG conversion/rendering failure.
- Screenshot-heavy PDFs may legitimately remain raster, but the fallback reason must be recorded.
- Never substitute a PDF page render when a canonical source figure exists.
- Visually inspect each numbered figure at actual article width, including multi-panel figures.

Do not add `.paper-figure` indiscriminately to every nested LaTeXML `<figure>`. Classify outer numbered figures, nested panels, minipages, wraptables, and table figures separately. Preserve the outer numbered ID/caption and use responsive grid/stacking for panels; do not carry narrow two-column TeX widths such as `159pt` into a 900px web reading column.

## Table normalization

A wide data table should render as:

```html
<figure class="paper-table" id="...">
  <figcaption>...</figcaption>
  <div class="table-scroll" tabindex="0" aria-label="可横向滚动的表格">
    <table>...</table>
  </div>
</figure>
```

Rules:

- caption stays outside the horizontal scroller;
- only `.table-scroll` owns `overflow-x:auto`;
- narrow tables may use `width:100%`; dense tables may use intrinsic/max-content width inside the local scroller;
- do not style a table figure simultaneously as a generic image card and a scroll container;
- do not blindly wrap every `<table>` without checking whether it is a data table, layout table, nested panel, or already inside an approved scroller;
- visible scrolling affordance is required when content exceeds the viewport.

A root/body overflow result of zero is not sufficient, especially when `overflow-x:hidden` is present. For every table compare table `scrollWidth`, approved scroller `clientWidth/scrollWidth`, computed `overflowX`, and ancestor widths. Any overflow outside an approved local scroller blocks release.

## Lists and footnotes

### Lists

Use exactly one marker mechanism:

- preferably native `<li>::marker`, hiding inert LaTeXML `.ltx_tag_item`; or
- a tested grid layout for explicit labels.

Do not combine `list-style-type:none`, an inline bullet span, and a block `.ltx_para` with vertical margins; that places the bullet on its own line. Verify simple, nested, multi-paragraph, and MathML-containing list items.

### Footnotes

LaTeXML `.ltx_note` nodes depend on source CSS and must not be copied into the designed shell without normalization. Convert them into a local superscript marker plus a chapter-end or document-end footnote list. Long URLs belong in the footnote body, must wrap safely, and must not appear concatenated directly into prose.

## Required visual fixtures and validators

The canonical validator must check semantics and components, not only shell tokens. Maintain regression fixtures or representative anchors for:

- ordinary and bibliography references;
- external URL footnote;
- narrow table and very wide table;
- side-by-side table panels;
- SVG figure and multi-panel figure;
- inline MathML list item;
- bibliography block;
- long code block.

A release gate should combine:

1. source/translation coverage and semantic invariants;
2. link/fragment audit;
3. TeX asset manifest and SVG-first audit;
4. component-level table/list/footnote checks;
5. browser screenshots at representative anchors;
6. image decode, console, and HTTP checks;
7. final-route checks after promotion.

Do not accept a canonical-layout `PASS` that only proves the hero, TOC, colors, grid, and article width exist.