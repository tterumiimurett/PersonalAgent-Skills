# arXiv DOM extraction and promotion gates

Condensed lessons from a DOM-preserving full-paper translation run.

## Do not miss front-matter classifications

arXiv HTML does not always mark keywords with `.ltx_keywords`. In some papers the structure is:

```html
<div class="ltx_classification">
  <h6 class="ltx_title ltx_title_classification">keywords:</h6>
  spoken dialogue system, full-duplex, audio language models
</div>
```

The extraction allowlist must explicitly inspect `.ltx_classification` and similar front-matter blocks. After extraction, compare visible authored front matter against the node map: title, abstract heading/body, keywords heading/body. If a late-discovered block is missing, assign supplemental stable IDs and delegate it as a small JSON patch rather than silently translating it in the integration script. Include supplemental IDs in the final coverage denominator.

## Separate article assets from arXiv chrome

A saved arXiv HTML page may include header/footer images, logos, sponsor images, and a single paper figure. Report both whole-document and `article.ltx_document` image counts. Asset replacement should target the paper figure by stable figure/image ID, not by the global image index. Rewrite root-relative arXiv chrome URLs to absolute URLs only outside the source-paper invariant comparison.

## Use parser-based invariants as the primary structural proof

Regex-based validators can overcount tokens such as `article.ltx_document`, math, or citation class substrings. Run them as a coarse gate, but also parse source and staging HTML and compare selectors exactly:

- `article.ltx_document`
- `section`, `figure`, `table`, `math`
- `.ltx_cite`, `.ltx_ref`, `.ltx_equation`, `.ltx_bibliography`
- all source `[id]` values as a subset of staging IDs

The source and staging selector counts should match unless an explicitly documented translation-note/TOC addition affects that selector. No source ID may disappear.

## Horizontal-overflow diagnosis

Check both:

```javascript
document.documentElement.scrollWidth - document.documentElement.clientWidth
document.body.scrollWidth - document.documentElement.clientWidth
```

If the root has zero overflow but `body.scrollWidth` differs by exactly the scrollbar width (often 15 px), inspect computed widths and bounding boxes before modifying paper content. arXiv chrome may use viewport-width header/footer elements while the article itself is contained. Record both metrics and require that no element extends beyond the root viewport; do not hide genuine table/formula overflow with a blanket `overflow-x:hidden` fix. Prefer targeted containment for the offending chrome/table/formula.

## Reserve the promotion budget

Staging success is not publication. Before deep optional QA, reserve enough tool calls for:

1. final rebuild after the last patch;
2. validator rerun;
3. atomic promotion/copy from staging to the final route;
4. local final-route HTTP 200;
5. public final-route HTTP 200 or a clearly identified proxy limitation;
6. browser checks against the final route, not only staging;
7. read-back/hash verification of the promoted file.

Never report a public URL as published when only staging exists. If execution limits intervene, state explicitly that the artifact remains staging and give no false success claim.