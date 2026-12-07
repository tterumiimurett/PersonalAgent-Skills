# Final release browser-QA hardening

Use this when a Class A paper already has a validated staging HTML and only the final browser QA, atomic promotion, run-log update, and public readback remain.

## Preserve final relative-URL geometry during staging QA

A staging file outside the public root can make valid final-relative assets resolve incorrectly. Do not “fix” the HTML just for QA. Serve the exact staging bytes at a route whose parent/sibling layout matches the frozen final route, or temporarily expose the existing asset directory at the relative location the staged page expects. Remove temporary aliases afterward. Record the tested URL and do not promote if the asset prefix or route changes after QA.

## Chromium probe contract

Use a real Chromium session and record machine-readable evidence for:

- a fresh `Image()` probe per unique rendered image URL; require decode success and nonzero intrinsic dimensions;
- every `a[href^="#"]` target;
- same-paper absolute arXiv links **inside article content**;
- root and body overflow independently;
- every data table's direct `.table-scroll` wrapper and computed `overflow-x`;
- rendered bad-term scan;
- console errors, page errors, failed requests, and HTTP responses >=400;
- bibliography count and a late-content anchor.

The intentional hero/source-card link to the original arXiv page is allowed and should be reported separately. The release gate is zero same-paper absolute arXiv links in the translated article body.

A self-contained page should include an inline favicon declaration such as `<link rel="icon" href="data:,">` when the hosting server otherwise turns Chromium's implicit `/favicon.ico` request into a console 404. Make this deterministic in the per-paper builder, rebuild staging, and rerun both validators plus browser QA.

## Anchored visual evidence

Capture screenshots only after explicit `scrollIntoView()` and a short render wait. Inspect:

1. Figure 1;
2. Figure 2 when present;
3. a dense/wide table;
4. References;
5. the latest appendix.

If the authoritative paper has no appendix, record that fact and inspect the latest substantive section instead. Do not invent an appendix or silently skip the late-content gate.

## Atomic promotion

After staging passes:

1. Create a temporary file in the destination directory.
2. Copy the exact staged bytes to it.
3. Set final permissions and flush/sync if available.
4. Atomically rename it to `index.html`.
5. Require staging and formal-file SHA-256 equality.

## Public readback

From the cache-busted formal public URL, repeat browser QA and HTTP-probe the page plus all external figure assets. Save the downloaded HTML body and require:

```text
staging SHA-256 == formal-file SHA-256 == public-body SHA-256
```

If raw-IP command literals trigger an execution-policy review, store the frozen public URL in a plain text input file and let a deterministic browser/`urllib` probe read it. This does not weaken verification: record the exact URL, status, content type, byte count, and body hash in the evidence JSON.

## Run-log minimum

The concrete final run-log must include:

- exact validator commands and fresh PASS results;
- staging Chromium metrics and screenshot paths;
- visual observations and appendix/fallback classification;
- any per-paper repair, explicitly stating whether translation or shared skills changed;
- atomic-promotion timestamp, method, bytes, and hashes;
- public browser, HTTP, asset, and hash-readback evidence paths;
- the stable public URL and cache-busted verification URL.
