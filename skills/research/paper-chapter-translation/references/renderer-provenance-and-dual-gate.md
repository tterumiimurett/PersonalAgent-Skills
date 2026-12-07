# Renderer provenance and dual-gate release check

Use this when an existing Class A translation page looks like the canonical warm-paper design but may have been produced by an older ad hoc builder.

## Provenance test

Do not infer the renderer from the page appearance or translation note. Establish the actual build path from the builder/run log:

- Current compliant path imports `normalize_components` and `render_warm_paper_page` from `scripts/canonical_paper_renderer.py`.
- A script that merely extracts `article.ltx_document`, copies it into `templates/arxiv-paper-desktop.html`, and preserves matching section/figure/table counts is an older shell-only rebuild, even if the text came from section agents.
- Report translation provenance separately from rendering provenance: section-agent text can be valid while the published page is not a current-renderer artifact.

## Mandatory dual gate

Before promotion, run both gates against the newly generated staging file:

```bash
python3 scripts/validate_arxiv_canonical_layout.py staging/index.html
python3 scripts/validate_canonical_paper_components.py \
  --html staging/index.html --source source.html --arxiv-id <ID> \
  --expect data_tables=<N> --expect equation_tables=<N> --expect footnotes=<N>
```

Both must pass. Their responsibilities differ:

- Layout validator: hero, warm-paper design tokens, desktop grid, sticky TOC, reading width and responsive shell.
- Component validator: citations/bibliography, footnotes, LaTeXML errors, table/equation classification, fragments, SVG policy, safe external links and overflow masking.

A layout-only PASS is not publication evidence. It can coexist with an empty bibliography, raw BibTeX keys, leaked footnote bodies, visible `\\rowcolor`, malformed links or globally hidden overflow.

## Renderer-validator drift

After rebuilding with the current shared renderer, compare the output against both validators before touching the final route. If the shared renderer fails the skill's own layout validator:

1. Stop promotion; keep the old final route unchanged.
2. Confirm the mismatch is between current renderer CSS/markup and the validator contract, not a per-paper content problem.
3. Ensure the skill repository has a recoverable pre-edit Git commit/snapshot.
4. Patch the shared renderer or validator at the class level so they agree with the canonical contract; do not add a one-paper CSS workaround.
5. Rebuild from source and saved `node_id -> translated_text` patches.
6. Re-run both gates, then deterministic content scans and final-route verification.

## High-signal inspection probes

For a suspicious published page, check at minimum:

- duplicated hero/title/author frontmatter;
- stray LaTeXML running-head surnames;
- `bibliography_items == 0` while citation groups are nonzero;
- `.ltx_missing_citation` nodes or visible BibTeX keys;
- raw `.ltx_role_footnote` bodies;
- visible `.ltx_ERROR` / `\\rowcolor` artifacts;
- malformed relative `.../mailto:` links;
- external links without `target="_blank" rel="noopener noreferrer"`;
- global `overflow-x:hidden` used instead of component-level table/equation containment.

## Anchored browser QA must prove the target region

DOM counts and shell screenshots are necessary but not visual evidence for citations, equations, figures, tables, footnotes, or references. After each renderer change, generate a fresh staging artifact and inspect representative target regions at the actual release viewport.

Use an explicit browser action such as `document.getElementById(id).scrollIntoView({block:'start', behavior:'instant'})`, wait for layout, then capture the viewport. Do not rely on opening `#fragment` with a one-shot headless screenshot: `scroll-behavior:smooth` or early capture can silently leave every screenshot at the hero while filenames claim they show formulas or references. Reject a screenshot unless the intended component is visibly present in its pixels.

For Class A desktop QA, inspect at minimum:

- one citation-bearing paragraph and its destination;
- every display equation class or at least each distinct equation shape, including numbering and overflow;
- every numbered figure, checking actual content, legibility, crop, aspect ratio, and SVG/currentSrc—not merely `naturalWidth`;
- every table class, including caption placement, row-color semantics, cell alignment, and component `scrollWidth/clientWidth`;
- footnotes and the beginning plus end of the bibliography, confirming numbering continuity and readable wrapping;
- one late section to catch hierarchy or width collapse.

Record browser-derived DOM metrics alongside screenshots: bibliography item count, citation-link count, unresolved citation count, equation count, SVG image count, and root/component overflow. A visual PASS requires both the intended pixels and the expected metrics.

## Promotion discipline

Back up the current final `index.html` before replacement. Generate a fresh staging artifact with the current shared renderer even if an older staging file once passed. Validators and renderer code may have changed since that artifact was produced. When validating local assets, strip URL query strings and fragments before resolving filesystem paths; cache-busting URLs such as `figure.svg?v=2` must still map to the real file, and the actual asset URL must also return HTTP 200.

Promote atomically only after the fresh artifact passes all gates; then compare hashes/readback and verify the final local and public URL. Browser-verify the public route itself, not a visually identical staging route. When replacing content at the same public URL, open the final route once with a unique build query (for example `?build=<git-or-content-id>`) and read back the renderer marker plus component counts; this distinguishes a successful publication from a client/WebView serving an older cached document. Cache metadata can reduce recurrence but does not replace the build-query readback. Reserve execution budget for this final sequence. Report the exact lifecycle state—`translated`, `staging built`, `validated`, `promoted`, or `formal URL verified`—instead of collapsing all pre-publication states into “done” or repeatedly saying “almost done.”