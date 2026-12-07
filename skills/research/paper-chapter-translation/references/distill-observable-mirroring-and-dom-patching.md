# Distill/Observable mirroring and DOM-patch hardening

Use this for Class B Distill articles containing inline `type="module"` scripts and Observable notebook embeds.

## Why ordinary page-requisite mirroring is insufficient

A mirror can contain the HTML, CSS, images, fonts, and external `script[src]` files yet still lose every interactive figure. Distill pages may declare dependencies only inside inline module scripts:

```html
<script type="module">
import {Runtime, Inspector} from "./observablehq-base/runtime.js";
import define from "./notebooks/example.js";
</script>
```

HTML link/script/img discovery does not see these imports. A page may therefore look healthy in a full-page screenshot while Observable placeholders remain empty.

## Required recursive mirror pass

1. Parse authored HTML and collect ordinary `href`/`src` dependencies.
2. Parse every inline `script[type="module"]` for static `import ... from "..."`, `import "..."`, and dynamic `import("...")` references.
3. Resolve each reference against the source page URL, download it to the same relative path, and recursively parse downloaded JS modules for imports, asset URLs, and data files.
4. Keep same-origin paths stable. Do not replace an interactive with a screenshot merely because its module graph was initially missed.
5. Repeat until the dependency queue reaches a fixed point, then record local/remote/unresolved resources in the asset manifest.

## Browser interaction gate

A screenshot and zero body overflow are not enough. In a real browser, capture:

- every response with HTTP status `>= 400`;
- `requestfailed` entries;
- console errors;
- count of Observable placeholder elements such as `[id^="observablehq-"]`;
- count with nonzero rendered dimensions;
- count with rendered children after an explicit wait;
- representative interaction behavior where practical.

A Class B Distill release is blocked when active Observable placeholders are all empty or required same-origin module requests return 404. Analytics/ad-block failures may be separately classified as non-content failures; do not mix them with missing article dependencies.

## Stable text-node extraction and integration

- Exclude BeautifulSoup `Comment` and `Doctype` objects explicitly; both are `NavigableString` subclasses. Otherwise commented-out article drafts can become translation nodes and inflate coverage.
- If extracting from multiple roots, deduplicate by stable DOM path or node identity before assigning IDs. Overlapping roots can extract the same text node twice.
- If duplicate IDs already exist, integration may collapse them only when their source text and translations are identical; conflicting translations for one DOM path are a hard failure.
- Resolve and verify all paths against an untouched parse before mutating the DOM. Apply replacements deterministically, preferably after deduplication; adjacent text-node replacement can detach later references.
- Normalize any section-agent output that violates the required `node_id -> translated_text` map only after validating exact ID coverage and order, and record the normalization in the run log.

## Release sequence

1. Mirror the complete recursive dependency graph.
2. Extract eligible nodes with comments/doctypes excluded and paths deduplicated.
3. Validate all section JSON patches.
4. Integrate into staging without changing native structure.
5. Run deterministic DOM/resource/term checks.
6. Run browser layout, image, formula, console, network, and interaction checks.
7. Fix staging and rerun all gates.
8. Only then promote, hash/read back, verify local/public HTTP, and write the consolidated run log.

Never present a staging URL as the completed public deliverable when interaction gates or promotion remain unfinished.