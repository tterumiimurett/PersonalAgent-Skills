# Release-budget and route-freeze discipline

Use this for Class A translations when the final response contract requires a formal public URL, final hash, run log, and public/browser verification.

## Freeze publication paths before rendering

Before dispatching translation workers, choose and record all three paths:

- working/staging artifact;
- final desktop route;
- final asset directory and relative asset prefix.

For ordinary Class A builds, make staging and final **sibling routes at the same directory depth** under the public root:

```text
/home/clawdbot/public/<slug>-translation-staging/index.html
/home/clawdbot/public/<slug>-translation-desktop/index.html
/home/clawdbot/public/<slug>-translation-assets/figures/...
```

This lets both HTML files use the same `../<slug>-translation-assets/...` URLs. Do not place release staging at `<slug>-translation-assets/staging/index.html` unless the builder deliberately rewrites asset paths for that deeper route: otherwise a final-style relative URL resolves as `<assets>/<assets>/...`, images 404 in staging, and the browser evidence does not represent production.

Derive the slug from the paper identity, not from a temporary task label. Put these paths in the initial run log and builder configuration. Do not rename the slug after browser QA merely for aesthetics.

If any route or asset prefix changes after staging QA, the old browser result is invalid. Rebuild, rerun both validators, and browser-test the new staging URL because relative assets, `currentSrc`, fragments, and cache behavior may differ.

## Reserve a hard finalization budget

Treat the following as one indivisible release transaction and reserve enough tool calls before optional analysis or extra screenshots:

1. write/update the concrete run-log file;
2. rebuild fresh staging with the frozen final asset prefix;
3. run layout and component validators on that exact file;
4. run staging browser QA on the exact route to be promoted;
5. back up any existing final artifact;
6. atomically promote staging to the final directory;
7. compare staging/final readback hashes;
8. verify final local HTTP;
9. browser-test the formal public route with a cache-busting query;
10. verify public HTTP and record status, metrics, promotion time, and final SHA-256 in the run log.

Do not spend the reserved budget on optional probes. A staging screenshot, validator PASS, or computed staging hash cannot substitute for promotion and final-route verification.

## Browser evidence for tall figures and console noise

For every numbered figure, keep the anchored viewport screenshot that proves its in-paper placement. When a figure is taller than the viewport, also capture an element screenshot of the complete figure component; a viewport image showing only the top is not evidence that the lower panels and caption are uncropped. Inspect full content, caption, aspect ratio, legibility, and whitespace.

Record failing network URLs rather than only the generic browser console message. A missing favicon can create a noisy 404 unrelated to paper assets; prefer an inline data favicon (`<link rel="icon" href="data:,">`) or explicitly classify that URL. The release gate still requires zero unexplained console/page errors and zero missing paper assets.

## Run-log checkpoint timing

Create the concrete run-log file at source-classification time, before delegation. Update it incrementally after extraction, dispatch, integration, validators, browser QA, and promotion. This prevents tool-budget exhaustion from leaving the exact requested run-log path nonexistent.

Capture dispatch timestamps before launch and completion timestamps as each atomic patch appears. If process-manager handles are unavailable or unreliable, use a small launcher/watcher that records wall-clock timestamps itself. File mtimes are fallback evidence only and must be labeled as such.

## Source-specific semantic-validator deltas

Compare semantic preservation rather than requiring byte-for-byte DOM counts. Shared renderer normalization may intentionally add one `.paper-footnotes` section. Treat this as an allowed, explicitly counted delta only when every source section ID remains present, the additional component and footnote count match, and citations, refs, figures, tables, math, bibliography, order, and ancestry all remain preserved. Do not weaken the generic component validator or allow unexplained section-count drift.

## Agent fallback without changing provenance rules

If one delegated-agent launcher is unavailable because of temporary authentication or setup state, try another configured agent surface rather than abandoning the required section-agent architecture. Keep each replacement process scoped as a leaf worker, preserve the same strict JSON contract, and record the effective launcher/provider/model. The durable rule is the fallback pattern and provenance disclosure—not a claim that any specific launcher is permanently broken.
