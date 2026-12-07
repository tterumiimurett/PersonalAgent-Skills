# arXiv HTML full-paper translation notes

Use this when translating an arXiv paper that has both TeX source and arXiv's experimental HTML.

## Recommended route

1. Verify source identity from the arXiv abstract page: title, arXiv ID/version, submission date, authors, source links.
2. Download/extract arXiv TeX source for figures and section coverage. Use source figures rather than PDF page renders.
3. Use arXiv HTML as the structural DOM base when available: it already preserves sections, citations, tables, MathML/formulas, footnotes, and reference links better than ad-hoc PDF OCR.
4. Translate visible prose text nodes only. Skip/avoid corrupting `script`, `style`, `pre`, `code`, MathML/math tags, SVG, citation metadata, URLs, and bibliography entries unless the user explicitly asks for bibliography translation.
5. Keep references in English by default; translate the bibliography heading to something like `参考文献（保留原文）`.
6. Replace arXiv HTML raster figures (`x1.png`, etc.) with source-derived figures from the TeX bundle.

## Figure format rule

For source figures that are PDF/vector, export SVG first and embed it as a normal image:

```html
<img src="../<assets>/figures-svg/figure-1.svg" loading="eager" decoding="async">
```

SVG keeps vector sharpness, shifts rendering to the reader's device, and is usually much smaller than high-DPI PNG. Keep PNG/WebP as fallback only when SVG conversion fails or the figure is inherently raster.

## Machine-translation cleanup checklist

After translation, run a terminology/post-processing pass before publishing. Common protected terms:

- `LLM` must not become `法学硕士`.
- `token` should normally be `令牌` or kept as `token`; avoid `代币`.
- `full-duplex` = `全双工`.
- `backchannel` may be kept bilingual/English; avoid awkward literal translations when it is a technical term.
- State-machine labels such as `Idle/Listen/Speak/Wait/Dual` should remain in English or be consistently bilingual, not half-translated.
- Author names and citation labels should remain as source names (e.g. `Jin et al.`, `Chen and Yu`) unless a curated Chinese author rendering is intentionally supplied.
- Roman enumerators `(i)`, `(ii)`, `(iii)` should not become `（我）` or otherwise malformed.

## Verification

- Confirm the generated page contains the intended sections, tables, images, and references.
- Verify every source-derived SVG/asset returns HTTP 200.
- Browser-check images: `naturalWidth > 0` and `bad image = 0`.
- Check horizontal overflow: `document.body.scrollWidth <= document.documentElement.clientWidth` or only expected table-local overflow.
- If the browser snapshot seems stale after patching, verify the served file with a direct HTTP read and force a cache-busting navigation query before trusting the browser DOM.
