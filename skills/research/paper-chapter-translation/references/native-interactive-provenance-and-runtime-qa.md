# Native interactive translation: provenance and runtime QA hardening

Use this note for Class B Anthropic / Transformer Circuits / Distill-style translations.

## Translation provenance gate

A worker creating a `node_id -> translated_text` patch must translate with its own LLM reasoning unless the production contract explicitly authorizes another engine.

Worker prompts should explicitly prohibit:

- external translation APIs or services;
- Google Translate;
- local dictionary/glossary substitution used as the translation engine;
- silent machine-translation fallback after quota or encoding failures.

A worker that reports a quota-triggered glossary fallback has **not** delivered an acceptable semantic translation, even if its JSON has complete IDs. Reject and redispatch that chunk. Distinguish these independent gates:

1. provenance: acceptable translation engine;
2. handoff integrity: strict UTF-8 JSON and exact ID coverage;
3. language quality: fluent, faithful semantics and continuity across fragmented nodes.

If a worker reports UTF-8 decoding trouble, require it to rewrite atomically, reopen explicitly as UTF-8, parse the JSON, and rerun exact ID/order/nonempty checks. Do not infer success from a completed task status.

After all chunks arrive, run an independent language-QA pass over:

- chunks that self-reported fallback, encoding, or boundary issues;
- number-bearing and citation-adjacent fragments;
- at least one late substantive chunk.

The QA worker may repair only affected translation values, preserving schema and exact IDs; any repair requires deterministic reintegration and complete release-gate reruns.

## Runtime dependency closure

Static HTML asset inventories are insufficient for Observable/Distill pages. `bundle.js` may dynamically request component-local CSS, JSON, parquet, HTML fragments, or module assets that do not appear in the source HTML.

Required procedure:

1. Load the staging route in Chromium with `response`, `requestfailed`, and console listeners.
2. Record every same-origin 404/failed request after a bounded settle period.
3. Resolve each URL relative to the authoritative original article base, mirror it to the identical local relative path, and record URL/path/size.
4. Repeat until the browser run reports zero missing same-origin runtime assets.
5. Re-run on the public route, not only localhost.

Do not accept an asset audit that checks only static `src`/`href` references when browser execution reveals additional dependencies.

## Heavy-page browser probes

Interactive D3 pages can make full-page screenshots or large browser-evaluation payloads slow enough to time out.

Keep deterministic probes bounded:

- truncate `data:` image URLs before returning them from `page.evaluate`;
- use a short explicit settle period, then test HTTP status, `d-article` computed display, paragraph width, overflow, image decode, console/network failures, and visible formula geometry;
- verify late-content existence with a heading/component bounding box before requesting an anchored viewport screenshot;
- take targeted viewport screenshots separately; do not use a giant full-page screenshot as the primary release gate.

A zero-size `d-math` inside a hidden Distill `d-footnote` is expected before the footnote UI opens. Exclude math under hidden/non-rendered footnote containers from the visible-formula failure count, while still requiring all ordinary visible math to have nonzero geometry.

## Release transaction after repairs

Any language correction, `lang` metadata change, or dependency repair invalidates the previous final hash. Rebuild/reintegrate, rerun DOM invariants and browser QA, then compare local and public HTML hashes again before delivery.
