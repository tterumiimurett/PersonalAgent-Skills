# Desktop paper rendering and figure QA

Use this reference for Class A arXiv/PDF translations rendered with the canonical warm-paper desktop shell.

## Scope boundary

`paper-chapter-translation` is a **desktop HTML translation workflow**. Its default deliverable and release gate are desktop-only:

- canonical desktop Hero, left sticky TOC, approximately 900 px article column;
- desktop readability, figures, tables, formulas, anchors, and HTTP route;
- no separate mobile artifact and no mobile-device QA unless the user explicitly requests one.

A CSS single-column fallback may remain in the shared template as defensive behavior, but it is not a second deliverable and must not delay desktop publication. Authored commentary, explainers, and explicitly requested alternate publishing formats belong to `column-article`.

## Repair authors without destroying semantic IDs

LaTeXML may split or truncate author names. Repair only the `.ltx_personname` text nodes in verified source order. Do not clear and rebuild the whole `.ltx_authors` block: that can delete affiliation/note IDs and break exact anchor-count invariants.

After repair, compare the author count and names against verified source metadata, then confirm the surrounding author/affiliation IDs remain unchanged.

## Grouped and multi-panel figures

arXiv HTML may represent one numbered figure as an outer `<figure>` with nested presentation-only panel `<figure>` nodes under `.ltx_flex_figure` / `.ltx_flex_cell`.

Rules:

1. Count **numbered paper figures**, not every LaTeXML wrapper, in the user-facing report.
2. Prefer a stable CSS grid when nested panels render correctly.
3. If browser rendering is unreliable, create one lossless composite from the original panel assets in source order. Stacking panels vertically is acceptable when it improves desktop legibility.
4. Keep the outer numbered figure ID and caption.
5. Preserve removed panel/image IDs as inert anchor spans when deep-link compatibility matters.
6. Record the normalization in the build report; do not claim presentation-only wrappers are separate source figures.
7. Verify each panel is visibly legible in a browser screenshot at the actual article width.

## Avoid false image failures from ultra-long screenshots

A very tall `--full-page` Chromium screenshot can show offscreen images as blank even when the files and browser requests are valid. Treat a blank area in an ultra-long screenshot as a **signal to probe**, not proof of content loss.

Use this verification ladder:

1. Resolve every local image URL and confirm the file exists and is non-empty.
2. Fetch each browser-resolved asset URL and require HTTP 200, correct image MIME type, and nonzero response bytes.
3. Check `currentSrc`, `complete`, `naturalWidth`, and `naturalHeight` when browser evaluation is available.
4. Navigate directly to each numbered figure anchor (for example `#S3.F3`) and capture an ordinary desktop viewport screenshot, not a full-page screenshot.
5. Inspect the viewport screenshot for visible pixels, caption, containment, clipping, and text legibility.
6. Use a full-page screenshot only for overall shell/flow review; do not use it as the sole image-load oracle.

For lazy images, scroll to the figure or temporarily use `loading="eager"` before checking dimensions.

## Promotion discipline

- Build a staging route first.
- Compare semantic counts and required IDs against the current translated artifact.
- Run canonical layout, DOM/semantic, asset, origin HTTP, and anchored desktop-browser checks.
- Keep a timestamped backup of the current final `index.html`.
- Promote atomically only after all desktop gates pass.
- Re-run layout, semantic, HTTP, and representative browser checks on the **final route**.
- Report staging and final publication as distinct states; never call a staging-only result published.
