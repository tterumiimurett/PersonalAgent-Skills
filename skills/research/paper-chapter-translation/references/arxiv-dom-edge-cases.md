# arXiv DOM edge cases found during DOM-patch translation

Use this note when mirroring and translating arXiv/LaTeXML HTML with BeautifulSoup or a similar DOM parser.

## 1. Never assign translation IDs to document-control nodes

`bs4.Comment` and `bs4.Doctype` subclass `NavigableString`. A selector that accepts every `NavigableString` can accidentally assign IDs to the doctype and LaTeXML generation comments. Replacing them with translated ordinary text moves visible metadata into `<body>`, can invalidate `<head>`, and changes browser layout.

Eligible-node extraction must explicitly reject them:

```python
from bs4 import Comment, Doctype, NavigableString

if not isinstance(node, NavigableString):
    continue
if isinstance(node, (Comment, Doctype)):
    continue
```

If a translation batch was already generated with such IDs, preserve those source nodes during integration and record them as non-authored/control nodes. For a clean rerun, regenerate IDs and chunks with the corrected extractor.

## 2. Remove or rewrite the source `<base>` element

arXiv HTML commonly contains a base such as:

```html
<base href="/html/2507.19040v1/">
```

This silently redirects relative local asset URLs into `/html/...`, even when the HTML file is published elsewhere. A relative path that looks correct in source can therefore return 404 in the browser.

Before publishing a mirror:

- remove the source `<base>`, or replace it with the actual public route;
- prefer stable root-relative local assets, e.g. `/paper-assets/figures/foo.png`;
- verify `img.currentSrc`, not only the raw `src` attribute;
- require `complete && naturalWidth > 0` for every numbered figure.

## 3. Separate paper invariants from conversion-chrome cleanup

LaTeXML/ar5iv output may expose conversion artifacts such as an undefined camera-ready macro, duplicate malformed author fragments, or feedback-overlay controls. Preserve the paper DOM, but it is safe to remove or hide non-paper conversion chrome when all of these remain unchanged:

- numbered sections and anchors;
- figure/table positions and IDs;
- table row/cell structure;
- MathML/equation containers;
- `ltx_cite`, `ltx_ref`, and bibliography entries.

Repair an incomplete native author display only from verified arXiv metadata, retaining source-script names.

## 4. Browser overflow must identify the offending element

A body-level overflow result alone does not reveal the cause. Locate offending elements using bounding rectangles:

```js
[...document.querySelectorAll('body *')]
  .map(e => ({e, r: e.getBoundingClientRect()}))
  .filter(x => x.r.right > document.documentElement.clientWidth + 2 || x.r.left < -2)
```

For ar5iv side navigation, a negative right margin on `.ltx_TOC` can add a narrow page-wide overflow even when article tables and formulas fit. A narrow corrective rule can be sufficient:

```css
.ltx_page_navbar .ltx_TOC {
  margin-right: 0 !important;
  max-width: 100vw !important;
}
.ltx_page_navbar .ltx_toclist {
  max-width: 100% !important;
  box-sizing: border-box !important;
}
```

Test the rule in the browser first, then put it in the deterministic builder and rerun all validation.

## 5. Promotion gate after every builder change

Any integration-script or CSS change invalidates previous QA evidence. After the final change, rerun in this order:

1. rebuild staging;
2. rerun exact node coverage and terminology scans;
3. rerun DOM invariants;
4. verify local/public HTTP 200;
5. reload with a cache-busting query;
6. verify browser images, formulas, tables, anchors, rendered bad terms, console, and overflow;
7. visually inspect every numbered figure;
8. only then promote staging and repeat HTTP/browser smoke checks on the final route.

Do not report the final route as published if the last builder change has not passed this complete gate.
