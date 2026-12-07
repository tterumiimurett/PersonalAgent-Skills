# Browser image-probe false positives and source-figure fallback

## Trigger

Use this procedure when a paper column embeds SVG figures generated from source PDFs, especially SVGs containing masks, clipping paths, embedded base64 rasters, or other complex constructs.

## Why this matters

A DOM probe such as `complete === true && naturalWidth > 0` proves that the browser recognized an image resource, but it does **not** prove that the figure actually painted correctly in a full-page screenshot. In the π-Bench column run, an SVG with complex masks reported nonzero natural dimensions while the captured page visibly showed broken-image alt text.

## Required verification

1. Run normal HTTP, MIME, `complete`, `naturalWidth`, `naturalHeight`, overflow, and console checks.
2. Capture the complete page at both desktop and narrow widths.
3. Visually inspect every embedded paper figure in the complete-page captures.
4. For suspicious figures, capture the `<figure>` element itself after `scrollIntoView`, `img.decode()`, and a short paint wait.
5. Confirm the actual chart/diagram pixels are visible; alt text alone, blank panels, clipped panels, or missing labels fail the gate.

## Robust fallback

If an SVG generated from a vector PDF does not paint reliably:

- keep the original independent TeX/source figure PDF as authority;
- render that standalone PDF—not a paper page screenshot—to a high-resolution PNG, typically around 1800 px wide;
- preserve the complete aspect ratio and content;
- replace the HTML reference and explain the raster fallback in the caption/asset manifest;
- rerun desktop and narrow browser QA, including full-page and figure-specific screenshots;
- update the run log with the defect, repair, dimensions, MIME/status, and final artifact hash.

## Acceptance rule

Never accept an article owner's or automated QA report solely because it says images loaded. The supervising session must inspect the actual screenshots before publication handoff. Visual pixels are the final authority for figure rendering.