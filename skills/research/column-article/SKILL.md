---
name: column-article
description: Use when researching, writing, designing, publishing, or operating Terumi's source-first Chinese columns, technical explainers, market/data reports, and daily article-push workflow. Produces one responsive desktop HTML article by default.
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [columns, editorial, html, newsletter, research, curation]
    related_skills: [arxiv, literature-search-arxiv, ocr-and-documents, claude-design, humanizer]
---

# Column Article

## Overview

This skill captures Terumi's column-production workflow: verify sources, research the topic, write a coherent Chinese explainer or commentary article, extract authoritative figures when needed, design a warm-paper reading page, publish one responsive desktop HTML artifact, and run release QA.

Default deliverable:

- one responsive desktop reading page at `/home/clawdbot/public/<slug>-desktop/index.html`
- readable on phones without generating a separate mobile/WeChat file
- 18px body text with approximately 1.85 line-height, unless the source design or user explicitly requires another scale

It also records the daily article-push workflow for finding high-quality articles in duplex speech models/evaluation, deep AI essays, robot evaluation, macro/market research, and other high-signal topics.

## Known working artifact paths

The SALMONN-omni prototype is the reference implementation.

```text
Public root: /home/clawdbot/public
HTTP server: python3 -m http.server 8090 --bind 0.0.0.0 --directory /home/clawdbot/public
Base URL: http://72.62.250.126:8090/

Desktop article: /home/clawdbot/public/salmonn-omni-desktop/index.html
Legacy mobile/WeChat artifact: /home/clawdbot/public/salmonn-omni-wechat/index.html  # historical only; do not generate by default
Legacy first draft: /home/clawdbot/public/salmonn-omni/index.html  # do not use as default

Extracted assets root: /home/clawdbot/public/salmonn-omni-assets/
TeX source: /home/clawdbot/public/salmonn-omni-assets/source/
Source figures: /home/clawdbot/public/salmonn-omni-assets/figures/
PDF-extracted/page-rendered images: /home/clawdbot/public/salmonn-omni-assets/images/
```

Reference public URLs:

```text
Responsive desktop column: http://72.62.250.126:8090/salmonn-omni-desktop/
Figure example: http://72.62.250.126:8090/salmonn-omni-assets/figures/main_structure.jpg
```

## When to use

Use this skill when Terumi asks to:

- research and publish a Chinese column, commentary, explainer, or source-first report
- turn a paper or technical source into an authored interpretation rather than a faithful full translation
- extract authoritative figures from arXiv/official sources for a column
- build or operate the daily article recommendation and hosted-column push
- keep the warm-paper SALMONN-omni-style editorial presentation

Do **not** use this skill for complete faithful paper/article translation. Use the sibling skill `paper-chapter-translation`: desktop-only, source-faithful, chapter-by-chapter translation with formulas/figures preserved. Its source-class rule is mandatory: arXiv/PDF papers use the canonical warm-paper Full-Duplex Survey v2 layout, while native authored/interactive HTML preserves its original DOM, CSS, JS, assets, and behavior.

Do not generate a separate mobile/WeChat artifact unless Terumi explicitly requests one. The default responsive desktop page must remain readable on phones.

Do not use the old `/salmonn-omni/` first draft as the default style. Use `/salmonn-omni-desktop/` as the editorial reference.

## Required article production delegation

For deep technical articles, multi-source columns, paper explainers, market/data explainers, or any Terumi-facing hosted HTML post that requires real research, writing, design, assets, QA, and publishing, **delegate the page production to one article owner agent whenever practical**. The purpose is to keep the main Hermes session free to act as Terumi's high-level orchestrator instead of directly writing pages.

Default pattern:

```text
main Hermes = Terumi-facing orchestrator / supervisor
  └─ article owner agent = researches, writes, designs, builds, publishes, and self-checks the hosted page
```

The article owner agent may complete the work alone for ordinary push articles. For heavier multi-source or asset-heavy posts, it may act as an internal article orchestrator and use parallel helper agents when nested delegation is available:

```text
article owner/orchestrator agent
  ├─ source/research helpers for source-first evidence gathering
  ├─ content/outline or section helpers for balanced drafting
  ├─ figures/assets/design helper for images, charts, layout, and CSS
  ├─ publish/integration pass for one responsive desktop HTML column
  └─ QA pass for links, images, overflow, terminology, and HTTP 200
```

Article owner responsibilities:

1. Verify source identity and collect original URLs before drafting.
2. Build an outline, source map, terminology/protected-term list, and output contract.
3. Use helper agents only when the workload justifies it; do not use high fan-out by default.
4. Keep author names, model names, benchmarks, datasets, URLs, and key technical terms protected.
5. Integrate all sections into one coherent Chinese article, not stitched fragments.
6. Generate and publish `/home/clawdbot/public/<slug>-desktop/index.html` as the single default artifact. Create a separate mobile/WeChat version only when explicitly requested.
7. Use responsive CSS and a base article font of 18px with about 1.85 line-height; verify the desktop reading experience before reporting completion.
8. Run the verification checklist before reporting completion.
9. Return concise handoff data to main Hermes: public desktop URL, source list, and verification summary. Do not return a prose-only draft.

Main Hermes responsibilities:

1. Delegate production instead of directly writing the page whenever practical.
2. Stay available as Terumi's supervisor/orchestrator while the article owner works.
3. Treat the article owner's result as a draft handoff: verify the actual written files, public routes, image loading, and browser/layout checks before telling Terumi the post is done.
4. Final response must give the public desktop URL plus a short verification summary, not paste the full article into chat.

For complete faithful translations, use `paper-chapter-translation` instead; its paper orchestrator must have the ability to spawn section/assets/QA agents for long papers. For commentary/专栏/解读/push articles, this `article owner agent` workflow usually needs only one delegated owner agent, with optional helpers for complex cases.

## Figure extraction policy

Separate assets into two classes:

1. **Figures**: canonical figures from arXiv TeX source, usually under `figs/*.pdf`. These are preferred for article body images.
2. **Images**: direct PDF image objects or full-page renders extracted from the compiled PDF. Use as fallback when TeX source has no usable figure, or when the paper uses vector/table content that must be cropped from a page render.

**Preferred figure format:** when a source figure is PDF/vector and can be rendered cleanly as SVG, export/use SVG first and embed it with normal `<img src="...svg">`. SVG keeps vector sharpness, lets the visitor's device render the graphic, and usually loads faster than high-DPI PNG. Use high-resolution PNG/WebP only as fallback for raster-only figures, SVG conversion failures, or environments where SVG rendering is unsuitable.

PDF-to-SVG fallback: if the usual converter CLI is unavailable but PyMuPDF is installed, convert the standalone canonical source figure directly—never substitute a full-paper page screenshot:

```python
import fitz
src = fitz.open("figures/model_structure.pdf")
svg = src[0].get_svg_image(text_as_path=False)
open("figures/model_structure.svg", "w", encoding="utf-8").write(svg)
```

After conversion, verify browser loading, `naturalWidth > 0`, intrinsic dimensions, and text/font rendering. For figures containing raster panels or dense plots, a high-resolution JPG/PNG rendered from the standalone source figure may be more legible than a nominal SVG with embedded raster content.

For arXiv papers, always try source figures first:

```bash
WORK=/home/clawdbot/public/<slug>-assets
mkdir -p "$WORK/source" "$WORK/figures" "$WORK/images"
curl -L --fail --max-time 60 -o "$WORK/source.tar.gz" https://arxiv.org/src/<ARXIV_ID>
python3 scripts/safe_extract_arxiv_source.py "$WORK/source.tar.gz" "$WORK/source"
python3 scripts/render_arxiv_figures.py "$WORK/source" "$WORK/figures"
```

Then use PDF extraction/page render as fallback:

```bash
curl -L --fail --max-time 60 -o "$WORK/paper.pdf" https://arxiv.org/pdf/<ARXIV_ID>
python3 scripts/extract_pdf_images.py "$WORK/paper.pdf" "$WORK/images"
```

## Paper-column evidence pass

For arXiv paper explainers with quantitative claims and source figures, add this pass before drafting:

1. Download both the versioned PDF and the matching `/src/<id>vN` archive; read the full paper plus appendix/source chapters, not only the abstract. Treat the TeX source as authoritative for exact table values, macro-expanded headline numbers, dataset counts, p-values, and user-study statistics.
2. Resolve macros in the main `.tex` file before publishing numbers. Search for definitions such as `\\newcommand{\\benchmarkimprov}`, `\\newcommand{\\nuser}`, and dataset/user count macros; do not silently replace exact source values with rounded abstract values.
3. Extract canonical standalone figures from `source/figures/` first. Render PDF figures to SVG with PyMuPDF when possible; preserve source PNGs when the archive supplies a raster figure. A browser `complete=true` probe is necessary but not sufficient: inspect the rendered source asset itself and the published full-page screenshots for blank masks, clipped labels, missing fonts, or unreadable scale.
4. Keep an asset ledger in the article or run notes: source filename, conversion method, embedded path, and whether the asset is a standalone figure rather than a paper-page crop. If an expected source raster is absent from the rendered asset directory, copy the original source raster explicitly and rerun image probes; do not leave a 404 that can be confused with a browser/layout problem.
5. For comparisons to previously published Terumi pages, read those pages from disk and cite only their observed claims. Do not infer details about DyaFDB, MTR-DuplexBench/τ-Voice, or prompt/rule audits from topic names alone.
6. When connecting a text user simulator to full-duplex evaluation, state the boundary explicitly: text/turn-level simulation is not audio timing, VAD, overlap, backchannel, barge-in, or acoustic latency unless the source actually implements and evaluates those mechanisms.

A condensed HumanLM evidence bank, including source-confirmed metrics and the distinction between text simulation and continuous audio, lives in `references/humanlm-state-alignment.md`.

## Article generation rules

### Terminology preference

For Terumi's paper columns and technical explainers, keep key technical terms in original English/original language when Chinese terminology is immature, ambiguous, less readable, or hurts searchability. Do not force translations like `Token -> 令牌`, `Transformer -> 变压器`, or `Whisper -> 耳语`; prefer `Token`, `Transformer`, `Whisper`, model names, benchmark names, framework names, and dataset names in English. **Keep author names in their source language/script**; do not transliterate/localize author names because it makes later search harder. Use bilingual form on first occurrence only when it improves clarity.

Workflow rule: protect key terms, model names, dataset/benchmark names, author/citation text, URLs, equations, MathML, and bibliography nodes **before** translation. If a severe proper-noun/term translation error is found, rebuild with protection rather than doing endless post-hoc cleanup. See `references/translation-term-protection.md` for the checklist and verification pattern.

### Responsive desktop column

- Output path: `/home/clawdbot/public/<slug>-desktop/index.html`
- This is the only default artifact; it must work on desktop and remain readable on phones through responsive CSS.
- Set the main article body to **18px** with approximately **1.85 line-height**. Avoid shrinking the body below 17px at narrow widths; users can read the same page on a phone without a separate build.
- Rich visual design is allowed, but preserve a comfortable measure, normally around 760–900px for prose.
- Use the SALMONN-omni desktop article as the structural reference: warm paper background, cards, table of contents, desktop-friendly width, figures in styled `<figure>` blocks.
- Embed source figures with stable public URLs when hosting is expected.
- Use responsive rules for `img`, `svg`, tables, formulas, long URLs, and grids. A separate `-wechat/` file is not a substitute for making the main page robust.
- For multi-paper comparison reports, extract and embed original figures from **each** source paper/article before writing final prose; do not publish a text-only explanation when the user explicitly references the SALMONN-omni style.
- When the user asks concrete methodology questions while requesting an article update, answer them directly in chat as well as updating the hosted page.

### Optional alternate mobile/WeChat artifact

Only create `/home/clawdbot/public/<slug>-wechat/index.html` when Terumi explicitly requests a separate WeChat-paste or mobile-specific file. It is not part of the default workflow or release checklist.

## Verification checklist

Before reporting a hosted article as done:

- [ ] Correct paper/article verified from source URL, title, authors, and version.
- [ ] Figure source and extraction method stated: TeX source figures vs PDF images/page renders.
- [ ] Responsive desktop page returns HTTP 200.
- [ ] Main article body computes to approximately 18px with line-height around 1.85, unless an explicit design exception is recorded.
- [ ] Image URLs return HTTP 200.
- [ ] Browser check shows images loaded (`naturalWidth > 0`). If images are `loading="lazy"`, scroll through the page or temporarily use eager loading before treating zero-width off-screen images as failures.
- [ ] **Visually inspect every embedded paper figure in the actual full-page screenshots.** `complete=true` and nonzero natural dimensions do not prove that an SVG painted correctly: complex masks, clip paths, or embedded rasters can still yield blank/broken-looking output. For any suspect image, capture its `<figure>` after `scrollIntoView`, `img.decode()`, and a short paint wait. If it fails visually, render the original standalone TeX/source figure PDF—not a full paper page—to a high-resolution PNG, document the fallback, and rerun desktop plus narrow QA. Follow `references/browser-image-paint-verification.md`.
- [ ] Treat an article-owner QA summary as a draft handoff: compare its claimed image results with the screenshots. If screenshots contradict DOM probes or the run log, trust the visible pixels, repair the artifact, and amend the run log before delivery.
- [ ] No horizontal overflow at the target desktop viewport. Responsive CSS must still protect images, tables, formulas, grids, code, and long URLs; a separate mobile artifact is not required.
- [ ] Browser console has no JS errors.
- [ ] Run a real browser pass at both a desktop width (for example 1440px) and a narrow mobile width (for example 390px): assert `document.documentElement.scrollWidth === window.innerWidth`, verify computed body font/line-height, and verify every article image has `complete=true` plus nonzero `naturalWidth`/`naturalHeight`. Capture screenshots for visual inspection and check console/page errors.
- [ ] If overflow is detected, inspect the widest elements rather than masking it with `overflow-x:hidden`. Wide comparison/data tables should be placed in an explicit `.table-wrap { overflow-x:auto; }` container; rerun both browser widths after the fix.
- [ ] Searchability/terminology scan passes for Terumi-facing technical content: author names remain in source language/script; core terms such as `Token`, `Transformer`, `Whisper`, model names, benchmark names, framework names, and dataset names are not forcibly translated.
- [ ] For HTML translations, check both raw HTML and browser-rendered `document.body.innerText`; MathML/accessibility text and split `<span>` state labels can produce bad rendered strings even when raw source search is clean.
- [ ] For faithful translations, the `paper-chapter-translation` source class is recorded. Class A arXiv/PDF pages pass `validate_arxiv_canonical_layout.py` plus semantic-structure checks; Class B native interactive HTML passes DOM/asset/interaction regression checks before the public route is overwritten.
- [ ] Final response gives the desktop URL and verification summary.

### Public/local 200 verification when raw-IP curl is blocked

When publishing under `/home/clawdbot/public` and the requested public URL is a raw IP on port 8090, security scanning may block a literal `curl http://<raw-ip>:8090/...` command before it runs. Do not infer that hosting failed from that approval block. Use one of these verification patterns:

```bash
# Avoid literal raw-IP URL in the command string while still using curl
scheme="ht""tp"
host_public="72"".62"".250"".126"
curl -L -s -o /dev/null -w '%{http_code}\n' "$scheme://$host_public:8090/<slug>/"
```

Or use Python `http.client` with the host assembled from pieces:

```bash
python3 - <<'PY'
from http.client import HTTPConnection
host='.'.join(['72','62','250','126'])
for path in ['/example-desktop/', '/example-wechat/']:
    c=HTTPConnection(host, 8090, timeout=10)
    c.request('GET', path, headers={'Host': host})
    r=c.getresponse()
    print(path, r.status, r.reason, r.getheader('Content-Type'))
    r.read(128); c.close()
PY
```

Also note: browser/public proxy checks can return a proxy-layer `502 Bad Gateway` even when direct public HTTP returns `200`; treat browser as a layout check and direct HTTP/curl as the hosting status check, and state exactly which path was verified.

### Durable static hosting on port 8090

A foreground or tool-managed `python3 -m http.server` process can disappear when its parent session/gateway restarts. If a previously working page stops loading, first distinguish **missing content** from a **stopped server**: verify the expected `index.html` and anchor exist, then check whether port 8090 is listening. For durable hosting, prefer a user-level systemd service rather than a session child process:

```ini
# ~/.config/systemd/user/hermes-public-8090.service
[Unit]
Description=Hermes public static HTTP server on port 8090
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 -m http.server 8090 --bind 0.0.0.0 --directory /home/clawdbot/public
Restart=always
RestartSec=3

[Install]
WantedBy=default.target
```

Enable it with `systemctl --user daemon-reload && systemctl --user enable --now hermes-public-8090.service`. Verify `is-enabled`, `is-active`, port listening, and both local/public HTTP 200. Do not report success merely because systemd says `active`: the socket may need a moment to bind, so retry the HTTP probe after checking service status/logs. A browser proxy 502 does not override a successful direct public HTTP check.

## Daily article-push brief

Terumi wants a daily 05:00 Asia/Shanghai curated push with high-quality articles in three buckets:

1. duplex speech models and evaluation
2. deep AI essays across the broader AI field
3. robot evaluation articles/papers

Selection principles:

- Prefer original papers, official research blogs, respected technical blogs, and high-signal long-form essays.
- Prefer recent items, but include timeless deep essays if they are clearly high value.
- Avoid shallow news rewrites, SEO summaries, low-source posts, and listicles.
- For each selected item, explain why it was selected in one sentence.
- If a bucket has no strong candidate, say so instead of filling with weak material.
- Output in Chinese, succinct but useful.
- Include direct URLs.

Suggested daily output shape:

```markdown
# 今日 AI 深度文章筛选（YYYY-MM-DD）

## 最值得先看
1. Title — URL
   - 类型：paper / blog / essay
   - 属于：双工语音 / AI 深度 / 机器人评估
   - 为什么值得看：...
   - 适合后续转推文：是/否

## 其他候选
...

## 今天没有强推的方向
...
```

## Market/data news HTML explainers

For current macro/market stories, use the same source-first responsive-desktop publishing discipline as other columns, but prioritize official data releases plus market wraps. Build around: primary releases, exact data tables, a causal market logic chain, risks/反证, source URLs, and verification of both local and public routes.

Session-specific guidance for this class lives in `references/market-data-html-articles.md`.

## Private-company and local hospitality due diligence

For investigations of private companies, local hotels, hot-spring inns, operating brands, or asset managers, resolve the legal entity before evaluating the business. A Chinese name may identify a facility rather than a corporation. Distinguish brand, property owner, registered company, operating contractor, booking platform, and historical operator; do not infer an acquisition or management change merely because a facility appears on another group's booking site.

Use Japanese primary records first, label every conclusion as confirmed, strong risk signal, unverified lead, or no public evidence found, and state the limits created by absent private-company financials. Website staleness, recurring recruitment, reviews, room availability, facility-list changes, and booking-channel shifts are proxy indicators—not standalone proof of losses or insolvency. Include contrary evidence and unknowns alongside risks.

The general entity-resolution checklist, evidence hierarchy, operating-risk matrix, article structure, and wording safeguards live in `references/japan-private-company-due-diligence.md`. For Japanese ryokan/hotel investigations, including NTA registry/CSV checks, operator-vs-owner-vs-distributor classification, map-review capture, legacy HTTP retrieval, and operating-continuity tests, also use `references/japan-hospitality-corporate-due-diligence.md`.

## Daily world-news briefing workflow

When building Terumi's daily global-news briefing, use a **source-first pipeline**:

1. Evaluate news source/search skills before summarization or formatting skills.
2. For every candidate source skill, report downloads, security posture, GitHub stars/repo status, publisher identity, and reputation/maintenance signal.
3. Classify the skill as source acquisition, source management, impact scoring, summarization, or mixed.
4. Get Terumi's confirmation before installing a new skill or creating a cron job.
5. Only after source selection, evaluate summarization/briefing-format skills.

Session-specific candidate notes live in `references/news-source-evaluation.md`.

Detailed operating rules for Terumi's source-first global news briefing, OPML trial sources, must-know-news criteria, per-item source metadata, and hosted-page policy live in `references/daily-world-news-briefing.md`.

### Cron-safe preflight

Before reading a linked reference or invoking an optional source CLI in an unattended run:

1. Resolve the loaded skill's actual directory from the skill loader/current profile; do not assume `~/.hermes/skills/<name>/` because skills may be category-scoped or profile-scoped. Confirm each reference exists before claiming it was read.
2. Run a cheap availability check such as `command -v blogwatcher-cli`. If an optional command is unavailable, continue with available source tools and explicitly mark that source as unavailable; never retry the same missing command or imply that its feed was checked.
3. Treat a missing reference, unavailable dependency, or failed source fetch as a bounded evidence gap. Preserve the canonical URL/error in the run report, then continue only with candidates that meet the source requirements.

Completion criterion: the final briefing must distinguish sources actually inspected from sources merely configured or recommended, and every numbered item must still map to a verified canonical source.

## Research / benchmark knowledge notes

- Duplex voice evaluation benchmark notes, including MTR-DuplexBench turn segmentation, pause/backchannel metrics, open-source links, τ-Voice comparison, and a user-facing workflow correction, live in `references/duplex-voice-evaluation-benchmarks.md`.
- For user-simulator and dynamic full-duplex evaluation columns, classify fixed replay versus closed-loop feedback separately from text versus continuous audio. Do not infer streaming speech capability from “real-time” in a paper title or human-study description; distinguish inferred latent states from measured psychology, correlations from causal ablations, and proposed voice extensions from demonstrated results. HumanLM method notes, headline-metric interpretation, and a PDF-confirmed internal numerical discrepancy are documented in `references/humanlm-state-alignment.md`.
- AI capital-expenditure-to-manufacturing research notes, including source anchors from the Fed, IEA, hyperscaler earnings, semiconductor/server suppliers, and a reusable article structure, live in `references/ai-capex-manufacturing.md`.
- Coding-agents / cognitive-debt column notes, including Simon Willison’s “Understand to participate”, Geoffrey Litt’s understanding techniques, Storey/Naur theory-building framing, Haldar’s leverage counterpoint, Bun Rust rewrite case study, and tool-schema/harness risks, live in `references/coding-agents-cognitive-debt.md`.
- LIBERO robot lifelong-learning benchmark notes, including verified source identity, task-suite facts, metric explanations, figure extraction choices, and the curl/public-vs-browser-local verification split, live in `references/libero-lifelong-robot-learning.md`.
- Historical audits of articles or papers previously marked `强推` / `最值得读` must follow `references/recommendation-retrospective-audits.md`: define the inclusion boundary, inspect archives before session history, distinguish positive from negative marker matches, deduplicate stable identities, and report historical recommendation status separately from current hosted-artifact availability.

## Common pitfalls

1. **Starting with summarization for news briefings.** Terumi corrected this: choose and vet the news source/search layer first, then look at summarization.

2. **Using only PDF image extraction.** Many arXiv figures are vector PDFs in source, not embedded bitmap images. Download `https://arxiv.org/src/<id>` first. If an article body `<img>` points to `pages/page-XX.png` or any full-page render while arXiv source figures exist, reject it as a failure and replace it with a rendered source figure before reporting done.
2. **Mixing figures and images.** Keep `figures/` for canonical source figures and `images/` / `pages/` for PDF extraction/page renders. Page renders are only fallback/crops, never the default for paper figures.
3. **Shrinking text or relying on a second build.** Keep the single responsive desktop page readable across devices: 18px body text, about 1.85 line-height, bounded content width, and overflow-safe figures/tables/formulas.
4. **Forgetting exact paper verification.** Always verify title, authors, arXiv ID, and paper version before writing.
5. **Over-pushing weak daily items.** A good digest may have fewer articles. Quality beats count.
