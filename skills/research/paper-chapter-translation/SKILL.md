---
name: paper-chapter-translation
description: Use when translating a full paper, arXiv article, or technical long-form article chapter-by-chapter into faithful desktop HTML while preserving original structure, figures, formulas, citations, tables, and source provenance.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [papers, translation, arxiv, html, figures, formulas]
    related_skills: [column-article, arxiv, ocr-and-documents, humanizer]
---

# Paper Chapter Translation

## Overview

This skill produces a **faithful, chapter-by-chapter Chinese translation** of a paper or technical article as a **desktop HTML reading page**. It is the translation sibling of `column-article`: reuse the source-first figure/asset discipline, but do **not** turn the source into a commentary article, summary, or interpretation.

The target artifact is a readable desktop page that preserves the source document's structure and evidence trail: title, authors, version, abstract, sections, figures, captions, formulas, tables, algorithms/code blocks, citations, appendix notes, and source URLs.

**Scope boundary:** this skill defaults to one desktop HTML artifact and desktop-only release QA. Do not create, test, or delay publication for a mobile version unless Terumi explicitly asks for one. A responsive CSS fallback in the shared template is defensive compatibility, not a separate deliverable. Use `column-article` for authored commentary, explainers, research columns, and daily hosted pushes.

## When to Use

Use this skill when Terumi asks to:

- translate a full paper/article rather than summarize it;
- do a “完整版本翻译”, “逐章翻译”, or “忠实翻译稿”;
- keep formulas, figures, tables, citations, and original section structure;
- produce only a desktop version, not WeChat/mobile;
- test or develop the paper translation workflow.

Do **not** use this skill for:

- short news explainers, daily briefings, or subjective 专栏 / 解读 / 影响分析 — use `column-article` or the news workflow;
- translating casual chat instructions — if input looks like a voice-recognition error, silently normalize it when clear and never quote the ASR error as source content.

## Mandatory Source Classification and Rendering Policy

Classify the source **before** extraction or translation. The classification determines the rendering path and must be recorded in the run log.

### Class A — arXiv papers and ordinary PDF papers

All arXiv papers, including papers for which arXiv exposes LaTeXML HTML, must use Terumi's **canonical warm-paper desktop layout**. arXiv's HTML is a semantic extraction source, not the visual-design authority.

Canonical visual reference and reusable shell:

```text
Reference artifact: /home/clawdbot/public/full-duplex-survey-translation-v2-desktop/index.html
Reference URL:      http://72.62.250.126:8090/full-duplex-survey-translation-v2-desktop/
Required template:  templates/arxiv-paper-desktop.html
Layout validator:   scripts/validate_arxiv_canonical_layout.py
```

The template is mandatory for new Class A builds unless an existing Class A renderer demonstrably produces the same shell. Before promotion, run:

```bash
python3 scripts/validate_arxiv_canonical_layout.py /path/to/staging/index.html
```

A nonzero result blocks publication.

Required layout contract:

- warm paper gradient background and warm off-white content surfaces;
- hero block with translation type, arXiv ID/version, Chinese title, original title, authors, date, source link, and translation note;
- desktop grid with a left sticky table of contents and a centered main reading column;
- main article width around 900px, readable Chinese typography, generous line-height, and restrained brown/teal accents;
- unified heading hierarchy, abstract card, figure/caption styling, table overflow handling, formula overflow handling, and bibliography styling;
- the shared template may retain a defensive single-column fallback, but mobile rendering is not a release gate for this desktop workflow;
- figures and tables remain in the same semantic order as the paper;
- stable source anchors or a deterministic source-anchor mapping must be retained so citations, references, and deep links continue to work.

The builder may reuse arXiv HTML/LaTeXML as a **semantic intermediate representation** for sections, paragraphs, citations, MathML, tables, figures, and anchors, but must render the final page inside the canonical template. Do not publish raw arXiv/LaTeXML chrome or treat arXiv CSS/DOM layout as the desired reading experience. Structural preservation means preserving paper content, order, identifiers/mappings, citations, formulas, tables, and figures—not preserving arXiv's presentation DOM byte-for-byte.

Completion criterion: the staging page uses the canonical reference for the page shell, typography, spacing, TOC behavior, and content width, but does **not** copy component defects from that artifact. The reference page is not normative for lists, footnotes, links, figures, or tables: component behavior must satisfy `references/canonical-paper-renderer-components.md` and the current validators/fixtures. A visual resemblance check never substitutes for semantic and component-level QA.

### Class B — native authored HTML and interactive articles

For original web articles whose native presentation is part of the work—personal/research blogs, Distill-style pages, Transformer Circuits/Anthropic articles, pages with GIFs, custom diagrams, interactive visualizations, or meaningful CSS/JS behavior—the original DOM, CSS, JS, custom elements, assets, and interaction behavior are authoritative.

Translate only authored visible text nodes and preserve the native page shell. Do not restyle these pages into the canonical arXiv template unless Terumi explicitly asks for a redesign.

Completion criterion: computed layout, interactive behavior, GIFs/visualizations, assets, and authored reading order match the original page while translated text is visible and usable.

### Ambiguous sources

If a source is both an academic paper and a purpose-built interactive website, classify by the artifact Terumi supplied:

- arXiv/PDF URL → Class A canonical paper template;
- original interactive article URL → Class B native-DOM preservation.

If both versions are supplied, prefer the native interactive article for fidelity unless Terumi explicitly asks for a paper-formatted edition.

## Output Contract

Default output paths:

```text
Public root: /home/clawdbot/public
Desktop HTML: /home/clawdbot/public/<slug>-translation-desktop/index.html
Assets: /home/clawdbot/public/<slug>-translation-assets/
Base URL: http://72.62.250.126:8090/<slug>-translation-desktop/
```

The final page must include:

1. Source metadata: title, authors, source URL, arXiv ID/version when relevant.
2. Translation note: “忠实翻译稿”, what was translated, what was preserved, and any exclusions.
3. Table of contents following the original section order.
4. Full translated body, section by section.
5. Preserved figures with translated captions and original numbering/labels when possible.
6. Preserved formulas as MathJax/LaTeX or source code blocks; do not paraphrase formulas.
7. Tables/algorithms/code/PDDL blocks preserved structurally, with surrounding explanatory text translated.
8. References/source note: references may remain in original language unless user asks for reference-list translation.

### Optional offline-book export

When the user asks for a downloadable reading file, prefer EPUB 3 before PDF if the source is semantic HTML. Preserve the original hosted HTML; export to a separate artifact rather than replacing or deleting the page. Package XHTML, CSS, local SVG/images, navigation, metadata, tables, anchors, and MathML where supported. Validate at minimum: EPUB ZIP integrity, uncompressed first `mimetype` entry with `application/epub+zip`, parseable `container.xml`/OPF/nav/content XML, all packaged image references present, and representative headings/anchors/technical terms retained. See `references/html-to-epub-export.md`.

Delivery is a separate verification step: a valid local EPUB is not proof that a messaging-platform attachment arrived. Use an ASCII-only delivery basename when Feishu rejects a non-ASCII filename, and require an API/CLI success result with a message ID before reporting delivery.

## Required Multi-Agent Workflow for Long Papers

For long papers or full-article translations, do **not** assign one subagent to translate the whole paper from start to finish. Terumi explicitly corrected this as a quality failure mode: after the early sections, translation quality degrades and terminology/layout errors accumulate.

Use a paper-level orchestration pattern. **Rendering depends on source class:** Class A arXiv/PDF papers are integrated into the canonical warm-paper template; Class B native authored HTML keeps its original DOM and presentation. In both classes, multi-agent workers translate and QA text only. They must not rebuild the paper as Markdown, summarize real tables, move figures, drop citations, simplify formulas, or reorder source content.

**Translation-engine rule for Terumi:** do not use Google Translate / `deep_translator.GoogleTranslator` as the primary translator for full-paper outputs. The translation layer must be section-agent based: extract eligible semantic text nodes with stable IDs, group them by section/logical chunk, spawn agents to translate those chunks, then integrate their `node_id -> translated_text` patches. For Class A, integration renders the translated semantic structure into the canonical paper template. For Class B, integration writes patches back into the original DOM. Machine translation may be used only as a last-resort fallback for tiny non-critical fragments, and must be disclosed.

**Worker provenance is a separate release gate from JSON coverage.** Every section-worker prompt must explicitly require translation by the worker's own LLM reasoning and prohibit external translation APIs/services, Google Translate, and dictionary/glossary substitution as the translation engine. If a worker reports a quota-triggered fallback, glossary-based generation, decoding failure without a valid artifact, or any other unauthorized engine, reject and redispatch that chunk even when the returned ID coverage appears complete. A completed subagent status is not proof of an acceptable translation. After all chunks arrive, independently review every self-reported problem chunk plus at least one late substantive chunk for fragmented-node continuity, number/citation boundaries, omissions, and fluency. Any QA repair requires deterministic reintegration and a full rerun of DOM, browser, public-route, and hash gates. See `references/native-interactive-provenance-and-runtime-qa.md`.

1. **Paper orchestrator**
   - Use the strongest available reasoning model for the orchestrator when possible (for example current top model with high reasoning), because orchestration quality determines task partitioning, scheduling, QA, and final coherence.
   - Builds the source map, section map, glossary, terminology-protection list, output contract, and validation checklist.
   - Extracts translatable DOM text nodes with stable IDs (`n0001`, `n0002`, ...), skipping bibliography/citation/math/code/script/style and preserving whitespace-sensitive nodes. When using BeautifulSoup, explicitly exclude `Comment` and `Doctype` objects even though they are `NavigableString` subclasses. If extraction traverses multiple roots, deduplicate by stable DOM path/node identity before assigning IDs so overlapping roots cannot delegate the same source node twice.
   - Splits the paper into balanced translation units by estimated workload, not mechanically one agent per section. Estimate workload from character count, node count, table/figure density, equations, cross-references, code/listing density, text-fragmentation, and technical difficulty. Many short table-cell or cross-reference fragments can take much longer than a prose chunk with the same character count; use prior run-time variance to recalibrate weights. For ordinary papers, one agent per major section is usually the right default; split unusually dense/long sections and merge tiny frontmatter/limitations chunks.
   - Spawns only as many agents as the task needs. Do not treat 15 workers as a default; high fan-out is for large workloads or when previous batching is the bottleneck.
   - Assigns section work in parallel where useful, aiming for similar subagent runtimes. Combine small/easy sections and split large/dense sections so work units are roughly balanced.
   - Uses model tiers intentionally when configurable: cheaper/lower models can handle straightforward prose translation; stronger models should handle orchestration, figures/tables/assets, difficult technical sections, integration, and QA.
   - Maintains a shared glossary and style guide; later section agents must receive it.
   - Records per-subagent start/end times, durations, mean/stdev/coefficient of variation, slowest/fastest tasks, wall-clock time, and scheduling lessons for the next run. Save a **concrete run-log file** near the working artifacts (for example `logs/run-log.json` or `logs/run-log.md`), not merely a directory containing scattered validator outputs. Write and update that file throughout the run so execution-budget exhaustion cannot leave the requested run-log path missing. It must identify source class/version, main and delegated model provenance, chunk coverage, asset decisions, hierarchy repairs, validator commands/results, promotion time, final hash, and public verification. Capture the batch dispatch timestamp before calling delegation and each completion timestamp as results arrive; file-mtime-minus-duration is only a labeled fallback when observed timestamps were not recorded.

2. **Section translation agents**
   - One agent per major section or logical chunk.
   - Each agent receives only its section source, local context, the shared glossary, protected terms, neighboring-section summaries, and the JSON list of DOM text nodes for its chunk.
   - Output must be valid UTF-8 JSON containing every input node exactly once, for example `{ "section_id": "S3", "translations": { "n0123": "中文译文" } }`, plus optional short translator notes. Do not return prose-only translations.
   - Agents must not merge, drop, reorder, or invent node IDs; the integration pass depends on exact `node_id` coverage.
   - Agents must not translate author/citation names, model names, datasets, benchmarks, equations, URLs, state labels, or protected technical terms such as `Token` / `Transformer` when English is preferred for searchability.
   - Each agent should self-check valid JSON, missing/extra node IDs, empty translations, and known bad terms before handing off.

3. **Figures/tables/assets agent**
   - Separately extracts and verifies figures, tables, captions, labels, image paths, SVG/PDF/PNG choices, and table structure.
   - Produces a figure/table manifest for the orchestrator.
   - Captions are translated with term protection; figure/table numbering and anchors stay stable.

4. **Integration agent / orchestrator pass**
   - Class A arXiv/PDF: applies translations to the semantic paper representation, then renders it through the canonical warm-paper template. It must preserve section order, anchors or deterministic anchor mappings, citations, formulas, real tables, figures, captions, and bibliography content.
   - Class B native HTML: applies translations back into the original DOM without replacing the native page shell, CSS, JS, custom elements, or interactive behavior.
   - Normalizes terminology, heading labels, references, figures, tables, and glossary usage without changing the source's semantic ordering.
   - Keeps figures/tables/citations/math in their original flow. Never collect figures/tables into a final appendix unless the source does.
   - Checks continuity between sections so the page reads like one coherent translation rather than stitched fragments.
   - Rejects outputs where citations/references/math structures disappear, tables become summary cards, bracket citations vanish, figures move to the end, or LaTeX source renders visibly as broken red text.

5. **QA agent / final verification**
   - Runs raw HTML and browser-rendered `innerText` bad-term scans.
   - Checks images, anchors, formulas, tables, horizontal overflow, HTTP 200, and public route.
   - Reviews at least one later section manually because late-section degradation is the known failure mode. If the authoritative paper has no appendix, explicitly record that fact and use the latest substantive section as the anchored late-content visual gate rather than inventing or silently skipping an appendix.
   - During same-paper link QA, require zero absolute arXiv links inside the translated article body while allowing and separately reporting the intentional hero/source-card link to the original paper.
   - Treat console errors as a release gate, including an implicit `/favicon.ico` 404. For self-contained static pages, add an inline empty favicon declaration in the per-paper builder, rebuild, and rerun both validators plus browser QA.

If platform delegation cannot do nested orchestration, the main Hermes session must act as the paper orchestrator and spawn the section agents directly. For multiple papers, each paper should have its own orchestrator plan; if nested subagents are unavailable, simulate this with separate top-level batches per paper/section.

If the native delegation tool is not exposed, use isolated one-shot `hermes chat -q` processes as leaf agents rather than abandoning the multi-agent contract. Give every subprocess absolute input/output paths, restricted toolsets, a leaf-only JSON-patch contract, and a unique source tag. Verify the exact output file and strict ID-set equality after exit; process success or a prose completion claim is not a handoff. If a large Appendix/results chunk fails late, split it into smaller contiguous node ranges with new chunk identities and record both the failed attempt and retry timings. See `references/leaf-agent-fallback-and-handoff-hardening.md`.

When Terumi explicitly asks for independent completion or says not to involve a parent agent, the current Hermes session is the paper orchestrator and production owner. It may delegate section-level leaf translation and asset audits as this workflow requires, but must not hand orchestration, integration, publishing, or final verification back to a parent session. Do not pause to request parent participation.

### Delegation model-routing constraint

Hermes currently applies `delegation.provider` / `delegation.model` to **all** `delegate_task` children, regardless of whether their role is `leaf` or `orchestrator`; per-call model selection is not available. Therefore, when the desired setup is a stronger main model for orchestration/integration/QA and a cheaper delegated model for translation, keep the **main Hermes session as the paper orchestrator** and spawn only section-level `leaf` translation agents. Do not spawn a delegated orchestrator unless using the delegated model for orchestration is intentional. Record the effective main and delegation provider/model in the run log before dispatching work.

## Source-First Pipeline

### 1. Verify identity

Before translation, verify the exact source:

- title;
- authors;
- version/date;
- source URL;
- arXiv ID / DOI / project page if available.

Completion criterion: final page can say exactly which source and version it translated.

### 2. Prefer arXiv TeX source

For arXiv papers, download source first and extract safely:

```bash
WORK=/home/clawdbot/public/<slug>-translation-assets
mkdir -p "$WORK/source" "$WORK/figures" "$WORK/images"
curl -L --fail --max-time 60 -o "$WORK/source.tar.gz" https://arxiv.org/src/<ARXIV_ID>
python3 scripts/safe_extract_arxiv_source.py "$WORK/source.tar.gz" "$WORK/source"
```

If a helper script from `column-article` is available, reuse it. Otherwise, safe-extract with path traversal checks.

Completion criterion: every `.tex` file that contributes to the paper body is listed.

### 3. Map the section graph

Find the main `.tex` file and all `\input{}` / `\include{}` files. Build a section map before translating:

```text
main.tex
content/abstract.tex
content/intro.tex
content/background.tex
content/method.tex
content/experiment.tex
content/related.tex
content/conclusion.tex
content/appendix.tex
```

Do not translate only the abstract or visible arXiv page when the user asked for complete translation.

Completion criterion: the final translation coverage statement names included and excluded sections.

### 4. Extract figures and assets

Reuse the `column-article` asset policy:

- `figures/` = canonical source figures from TeX source;
- `images/` / `pages/` = PDF extraction/page-render fallback.

For source figures that are PDF/vector, prefer exporting **SVG** and embedding it with a normal `<img src="...svg">`. SVG preserves vector sharpness, lets the reader's device render the figure, and is usually smaller/faster than high-DPI PNG. Use PNG/WebP only when SVG conversion fails, the figure is inherently raster, or the target environment cannot render SVG reliably. Keep original figure filenames when possible and use stable relative URLs.

Completion criterion: every `<img>` in the page returns HTTP 200 and loads with `naturalWidth > 0` when browser validation is available.

## Translation Rules

### Faithfulness first

Translate the source content, not the topic. Do not add commentary, future impact analysis, explanations, or “解读” unless the user explicitly asks for a separate interpretive section.

Allowed translator notes:

- mark them explicitly as `译注`;
- use sparingly for unavoidable ambiguity, terminology, or source-format limitations;
- never use notes to insert opinions.

### Preserve technical objects

- Do not translate or alter LaTeX commands, labels, references, citation keys, equation numbers, variable names, file names, model names, dataset names, benchmark suite names, code identifiers, or URLs.
- Formula text stays as LaTeX/MathJax or verbatim source block.
- Translate prose around formulas, captions, and tables.
- For huge or fragile tables, preserve the source TeX/code block and add a concise Chinese title/说明; do not drop rows or numbers.
- For algorithms, PDDL, code, configs, and prompts, preserve the code block and translate comments/introductory prose only when safe.

### Terminology consistency

Build a small glossary before translating the full body. Keep recurring terms consistent. Terumi's standing preference: if a key technical term is immature, awkward, more readable in English, or searchability matters, keep the original language rather than forcing a Chinese translation. Examples: keep `Token` instead of `令牌`, keep `Transformer` instead of `变压器`, and keep `Whisper` instead of `耳语`; keep model/benchmark/framework names in English. **Author names must stay in the source language/script** (do not transliterate or localize names), because translated names make search harder. Use bilingual form on first occurrence only when it helps, then keep the original term.

Workflow rule: protect key terms, model names, dataset/benchmark names, author/citation text, URLs, equations, MathML, and bibliography nodes before translation. If a severe proper-noun/term translation error is found, rebuild with protection rather than doing endless post-hoc cleanup. See `references/translation-term-protection.md`.

Especially watch:

```text
lifelong learning -> 终身学习
knowledge transfer -> 知识迁移
procedural knowledge -> 程序性知识
 declarative knowledge -> 陈述性知识
robot manipulation -> 机器人操作 / 机械臂操作
benchmark -> 基准 / 评测基准
forward transfer -> 前向迁移
catastrophic forgetting -> 灾难性遗忘
```

If the field has an established English term, keep bilingual form on first occurrence: `终身机器人学习（lifelong robot learning）`.

### Voice-input and ASR hygiene

Terumi often uses voice input. If a user-provided term looks like an ASR error and the intended technical term is clear from context, silently normalize the term for the article/translation. Do **not** write the recognition error into the translated article. Only discuss the error if the user asks about the error itself.

## HTML Presentation

For **Class A arXiv/PDF papers**, the canonical visual reference is the published Full-Duplex Survey v2 desktop page—not raw arXiv styling and not a generic SALMONN card page. Reuse its page shell and design tokens consistently:

- warm paper gradient background and warm off-white surfaces;
- hero metadata block and restrained translation note;
- left sticky table of contents on desktop;
- centered main article column around 900px;
- consistent Chinese heading scale, spacing, abstract card, figures, captions, tables, formulas, citations, and bibliography;
- responsive single-column fallback below approximately 900px;
- no arXiv navigation chrome, feedback controls, or raw LaTeXML page furniture.

Do not use SALMONN or the reference paper as an analytical frame or label. The reference controls presentation only.

For **Class B native authored HTML**, do not apply the canonical paper shell. Preserve its original DOM/CSS/JS presentation and interactions.

Recommended technical features for Class A:

- MathJax or preserved MathML for formulas;
- `pre`/`code` blocks for TeX/PDDL/algorithm fragments;
- semantic `figure`/`figcaption` markup;
- contained horizontal overflow for large tables and formulas;
- source links and translation coverage note near the top;
- deterministic anchor preservation/mapping for source sections, figures, tables, equations, citations, and references.

For arXiv papers, `references/arxiv-html-full-paper-translation.md` may still be used for semantic extraction, TeX source figures, citations, MathML, tables, and terminology checks. Its DOM guidance must be interpreted as **semantic-structure preservation**, not visual-DOM preservation. Final rendering must use the canonical Class A template.

**Class A stability rule:** never publish the raw arXiv/LaTeXML page as the final design. Preserve the paper's semantic structure and evidence trail while rendering it into the canonical template. Do not move figures/tables to an appendix, replace real tables with summaries, remove citations, simplify formulas, or reorder sections.

### Mandatory Class A semantic-renderer boundary

A designed warm-paper shell is not, by itself, a paper renderer. For Class A builds, separate:

1. a source adapter that types and preserves source IDs, labels, references, citations, figures, tables, lists, footnotes, formulas, and bibliography targets;
2. a deterministic shared renderer that normalizes those structures into paper components and rewrites links/assets consistently;
3. the visual design layer, which controls typography, color, hero, TOC, spacing, reading width, and responsive behavior.

`claude-design` may inform or produce the third layer only. It must not decide citation semantics, TeX asset selection, footnote structure, table containment, or figure-panel normalization. Do not copy LaTeXML DOM into a new shell after discarding the source CSS and assume a few generic `figure/table/list` rules are sufficient; this hybrid approach causes footnotes to leak into prose, nested panels to collapse, tables to clip, and citations to jump back to arXiv.

Required renderer behavior:

- normalize same-paper arXiv links to local fragments and fail on every missing internal target;
- preserve genuine external URLs as external links;
- build a TeX-derived figure manifest and enforce SVG-first handling for source SVG/vector PDF/EPS, with a documented reason for every raster fallback;
- classify outer numbered figures, nested panels, minipages, wraptables, and table figures instead of adding one generic class to every `<figure>`;
- render wide data tables with a dedicated inner scroll container while keeping captions outside it;
- normalize LaTeXML list markers and footnotes rather than depending on discarded source CSS;
- use one shared component grammar across papers; per-paper scripts may supply mappings and documented repairs, but must not invent incompatible reference/table/list behavior.

The shell validator is only one gate. A release also requires component-level link, fragment, vector-asset, table, list, footnote, and anchored-browser checks. Root/body overflow of zero is not proof of containment when global `overflow-x:hidden` can conceal a clipped descendant. An anchored screenshot is valid only when the intended component is visibly present; explicitly `scrollIntoView({behavior:'instant'})` and wait before capture because one-shot `#fragment` screenshots can silently remain at the hero.

Detailed component rules, DOM shapes, and release fixtures are in `references/canonical-paper-renderer-components.md` and are mandatory for new or repaired Class A pages.

The shared implementation lives in:

- `scripts/canonical_paper_renderer.py` — reusable citation/BibTeX, footnote, figure/table/equation, LaTeXML-error, same-paper-link, TOC, and warm-paper shell functions;
- `scripts/validate_canonical_paper_components.py` — source-ID, fragment, citation, footnote, table/equation, SVG-manifest, list, external-link, and overflow release gate.

A per-paper Class A builder must import the shared renderer rather than duplicate or fork those component rules. Typical flow after translated node patches are integrated:

```python
from canonical_paper_renderer import normalize_components, render_warm_paper_page
report = normalize_components(article, soup, arxiv_id="2604.21406", bib_file="source/mybib.bib")
page = render_warm_paper_page(..., article=article)
```

Then run the generic gate with source-specific expected counts:

```bash
python scripts/validate_canonical_paper_components.py \
  --html staging/index.html --source source.html --arxiv-id 2604.21406 \
  --expect data_tables=2 --expect equation_tables=3 --expect footnotes=3
```

Keep a source-specific validator only for invariants the generic gate cannot infer (for example exact expected citation count, a known figure label, or a paper-specific LaTeXML repair). Compare semantic preservation, not raw DOM equality: renderer-normalized structures may add a documented `.paper-footnotes` section while retaining every source section ID. Allow such a delta only when the added component and source footnote counts match and all source IDs, citations, refs, figures, tables, math, bibliography, order, and ancestry still pass. Do not weaken the generic validator for arbitrary section-count drift. A successful ad hoc pilot is not sufficient: after updating this skill, rerun the pilot through the shared skill implementation and require the same or stronger QA result before promoting the renderer to other papers.

**Class B stability rule:** the original native HTML DOM is authoritative. Final publishing replaces only eligible authored text nodes and safe asset URLs; it must retain the original page shell and behavior.

Before overwriting a public route, publish to staging. For Class A, validate both semantic invariants and visual-template conformance. For Class B, run DOM-invariant and interaction regression checks. Promotion is allowed only after the applicable gate passes.

When parsing arXiv/LaTeXML HTML as a Class A semantic source, exclude `Comment` and `Doctype` objects from translatable nodes. Strip arXiv conversion chrome, repair source asset paths, retain stable semantic IDs/mappings, and validate every image's browser-resolved `currentSrc` plus `naturalWidth`. See `references/arxiv-dom-edge-cases.md`; apply its extraction and asset lessons without inheriting raw arXiv page styling.

LaTeXML may catastrophically misparse TeX listing/verbatim environments: later appendix sections and consecutive code blocks can become descendants of an earlier `<code class="ltx_verbatim">`, producing blank code boxes and progressively narrower appendices even while root/body overflow remains zero. Detect this during asset audit by comparing the TeX include/listing graph with HTML ancestry. Rebuild appendix hierarchy from stable section IDs, restore literal listing bodies from authoritative TeX, and visually inspect a late appendix. Generated IDs inside malformed verbatim pseudo-DOM are conversion artifacts; preserve all semantic IDs outside that subtree plus each listing block's own ID. Follow `references/latex-verbatim-nesting-repair.md`.

LaTeXML can also catastrophically nest later sections inside ordinary table/figure flex panels even when no verbatim block is involved. Source-ID preservation and zero overflow do not detect this: tables may swallow later subsections, conclusion, bibliography, and appendices while the page still looks superficially usable. Compare authoritative TeX section/float order with HTML parent IDs, then reparent the existing semantic Tag subtrees by stable IDs before component normalization. Verify expected parent IDs, TOC-label uniqueness, an affected table region, and a late appendix. Follow `references/latex-float-section-nesting-repair.md`.

If LaTeXML emits stable in-paper `<img>` IDs but empty `src` values, recover the figures from active TeX `\\includegraphics` statements rather than dropping them or using substitutes. Preserve each image ID and semantic position, render PDF assets to a web format when needed, retain original PDFs, and make dense figures openable at full resolution. Count semantic figures, actual image nodes, active TeX assets, and commented/unreachable assets separately. The concrete recovery recipe, PyMuPDF fallback, structural-count caveat, and WebArena mapping are in `references/webarena-arxiv-figure-recovery.md`.

For long papers, use the team-based orchestration checklist in `references/multi-agent-paper-translation-orchestration.md` and the stricter contract in `references/orchestrated-paper-translation-contract.md`: paper-level orchestrator, balanced/adaptive section agents, figures/tables/assets agent, class-appropriate integration, staging validation, and final QA.

For section-agent translation, use stable semantic node IDs and JSON patches (`node_id -> translated_text`). Do not spawn one agent per text node; group by section or balanced chunk. Class A patches feed the canonical renderer; Class B patches feed the native-DOM integrator.

Use `references/arxiv-dom-extraction-and-promotion-gates.md` for arXiv keyword extraction and promotion-budget requirements, while applying the new Class A canonical-layout rule. Coverage counts must include supplemental front-matter nodes delegated after initial extraction. For long multi-agent runs, also use `references/release-budget-and-route-freeze.md`: create the deterministic release bundle early and run its browser→promotion→final HTTP→hash transaction immediately once all required patches exist.

For the final staging-to-public transaction, use `references/final-release-browser-qa-hardening.md`. It covers final-relative asset geometry during staging QA, fresh Chromium image/link/table/console probes, no-appendix late-section fallback, atomic promotion, raw-IP-safe public probing, and three-way staging/formal/public hash equality.

For direct work on pre-extracted results-dense JSON chunks, use `references/dense-dom-node-translation.md` for exact ID/order/whitespace preservation, citation boundaries, calibrated wording, and deterministic validation.

## Handling Non-arXiv Articles

### Native HTML articles with good original layout

When the source is already a well-designed HTML article (for example Transformer Circuits / Distill-style pages), **do not rebuild it from Markdown**. Terumi explicitly corrected this: Markdown extraction and re-rendering can destroy width, tables, figures, and interactive visualizations. Preferred workflow:

1. Mirror the original `index.html` plus same-origin CSS, JS, images, SVGs, JSON, parquet, HTML snippets, and other data assets needed by the page. For inline `script[type="module"]`, recursively discover static/dynamic imports and their data/assets until the dependency graph reaches a fixed point; ordinary page-requisite mirroring does not see these imports.
2. Keep the original DOM structure, class names, CSS, JS, and figure/table markup intact.
3. Translate only authored visible text nodes in the DOM. Skip `script`, `style`, `pre`, `code`, `svg`, MathJax/KaTeX/math containers, data blobs, URLs, emails, model identifiers, filenames, variables, and machine-readable data.
4. Preserve any English strings used internally by visualization code or caption-highlighting scripts when translating them would break the visualization. Harmless `colorCaption no match` warnings after Chinese caption translation are acceptable if layout/reading is intact.
5. Use a persistent DOM-text translation cache keyed by stable hashes so retries do not restart the whole article.
6. Add only minimal CSS safety rules that do not change the original reading experience, e.g. `overflow-wrap:anywhere` for prose and grid/table containment if translated text creates a small overflow.
7. For Distill/Transformer Circuits pages, explicitly mirror root-path dependencies such as `/anthropic-serve/distill.template.v2-relative.js`, `/anthropic-serve/katex/katex.min.js`, `/anthropic-serve/katex/katex.min.css`, and KaTeX fonts. Missing the Distill root script makes custom tags render as inline HTML: `d-article` loses `display:grid`, `d-contents` becomes a detached full-width block, and `d-math` formulas fail.
8. Compare computed styles against the original page, not just screenshots. For Transformer Circuits pages, a healthy translated page should keep `d-article` as `display:grid`, paragraphs around the original desktop width (about 704px in the tested viewport), side contents in the left column, `d-math` with nonzero dimensions, and body scroll width no larger than the viewport.
9. Verify against the original-page contract: public HTTP 200; original CSS/JS/data assets load; images have `naturalWidth > 0`; `document.body.scrollWidth <= document.documentElement.clientWidth + small tolerance`; no user-visible JS errors; no weird rebuilt tables or page-wide horizontal scrolling. For Observable/inline-module articles, also require zero missing same-origin module responses and verify active visualization placeholders acquire nonzero dimensions and rendered children after an explicit wait. A full-page screenshot can look correct while every interactive is empty. Static `src`/`href` inventories are not enough: capture browser `response` and `requestfailed` events, mirror dynamically requested same-origin CSS/JSON/parquet/HTML/module assets from the authoritative article base, and repeat to dependency closure. On very heavy D3 pages, keep browser-evaluation payloads bounded, truncate `data:` URLs, use late-component geometry plus targeted viewport screenshots instead of relying on a giant full-page screenshot, and do not fail zero-size math that exists only inside a hidden Distill footnote. See `references/native-interactive-provenance-and-runtime-qa.md`.
10. If replacing an existing broken published page, first publish a `-v2` route for review; only overwrite the old URL after user approval or an explicitly approved filesystem replacement.

Detailed session-specific checklist and console probes live in `references/interactive-html-article-translation.md`. Distill/Observable recursive mirroring, browser interaction gates, comment/doctype exclusion, duplicate-path handling, and deterministic DOM-patch integration are documented in `references/distill-observable-mirroring-and-dom-patching.md`.

Session-derived guidance for preserving searchable technical terms, citation names, author names, and SVG-first figure handling lives in `references/term-preservation-and-figure-workflow.md`. Use it before publishing paper translations for Terumi.

Session-specific QA notes from the full-duplex survey rebuild live in `references/full-duplex-survey-translation-qa.md`: after any machine-assisted DOM translation, run rendered `innerText` bad-term scans, manually patch high-signal abstract/framework sections when MathML or split spans defeat global replacements, then re-run overflow/image/console/public-HTTP verification before reporting done.

### Markdown/gist/blog sources

For Markdown/gist/blog sources:

1. Fetch the raw/source URL, not the rendered page with comments.
2. Translate only the authored main text unless user asks for comments.
3. Preserve heading hierarchy, links, file names, commands, and code blocks.
4. Output a single desktop HTML page with “忠实翻译稿” metadata.
5. If the extracted Markdown begins with duplicate placeholder metadata (for example “Not published yet / No DOI yet” followed by the real article header), do not translate the stale placeholder block into the body. Preserve the authoritative metadata in the custom hero/header and start the translated article body at the real published header.
6. For very long Markdown translations, batch independent paragraphs with stable markers and a persistent translation cache, but protect URLs, image Markdown, LaTeX/math fragments, code spans, model names, and identifiers before sending text to a translator. When restoring protected spans, handle translator-inserted whitespace or zero-width characters inside markers so placeholders cannot leak into the final HTML.
7. After Markdown-to-HTML conversion, explicitly repair any image Markdown that was converted into malformed links (for example `!<a href="../assets/img.png"></a>`) back into `<img>` tags, then verify there are no marker leaks or image-link mangles before final delivery.
8. Browser `naturalWidth` checks can report 0 for lazy images that have not entered the viewport yet. For validation, combine file-existence checks for all local image paths with either disabling lazy loading temporarily, scrolling through the page, or querying after images are loaded; do not report a false image failure based only on initial offscreen lazy-load state.

For PDFs without TeX source:

1. Try `ocr-and-documents` / PyMuPDF extraction.
2. Extract page images only when needed for figures or layout.
3. State limitations clearly if section boundaries, formulas, or tables could not be recovered reliably.

## Blind stability qualification mode

When Terumi explicitly asks to test whether the current skill works **without parent-agent assistance**, use `references/blind-stability-qualification.md`. This mode is stricter than ordinary production orchestration:

- freeze and record the exact pre-test skill revision before dispatch;
- assign each source to an independent paper-level orchestrator in parallel;
- provide only the source URL, an instruction to use this skill's default workflow, and the ordinary publication/evidence delivery contract;
- do not reveal expected source class, presentation style, likely defects, validators, fixes, or evaluator acceptance criteria;
- the parent may perform read-only supervision but must not translate, edit, repair, add per-paper hints, take over browser QA, or rescue promotion;
- before integration, the paper orchestrator must parse every section-agent result as strict UTF-8 JSON and require exact input/output `node_id` set equality, no duplicate or empty translations, and the expected chunk/section identity; workers should write to a temporary file and atomically rename only after this validation succeeds, so partially written JSON is never mistaken for a completed handoff;
- if a chunk is malformed or incomplete, the orchestrator's own QA must detect and regenerate it; in a blind test the parent records the failure but must not provide the error location or repair instructions;
- treat an unassisted failure as a failed qualification rather than silently completing the artifact;
- require both orchestrator self-verification and Terumi's inspection of the public pages;
- create a rollback checkpoint only after both gates pass, pointing to the exact frozen revision that was actually tested. If the skill changes during the run, the new revision is not qualified without a fresh test.

This mode is an explicit exception to the normal takeover guidance below: it measures workflow stability rather than maximizing completion at any cost.

## Parallel multi-paper workflow

When the user asks for multiple full-paper translations in one request:

1. Do source identity and PDF/TeX download for all papers first, in parallel where possible.
2. Render PDF pages to images as a layout/figure fallback before translation, especially for scanned or OCR-heavy PDFs.
3. It is acceptable to delegate each paper to a separate background subagent, but treat subagent completion as a draft handoff: verify the actual written files, HTTP routes, and image loading yourself before reporting links.
4. Keep each paper in its own class-level slug:
   - `/home/clawdbot/public/<slug>-translation-assets/`
   - `/home/clawdbot/public/<slug>-translation-desktop/index.html`
5. If OCR cannot reliably recover figures, acoustic tracks, semantic trees, or dense diagrams, preserve them as rendered PDF page images and translate the figure captions plus extraction limitation note.
6. Do not wait passively for a delegation batch completion event when shared artifacts already show the work is ready. At staging, translation-JSON, and deterministic-QA checkpoints, inspect the expected shared paths and distinguish `translating`, `staging built`, `validated`, and `published`.
7. If the user asks for status—especially after roughly 15–20 minutes—report exact per-paper coverage and remaining gates, not a generic “still running.” If translation JSON and staging are complete and deterministic QA passes, the main session should immediately take over browser QA and promotion.
8. Reserve execution budget for the final mandatory sequence: canonical-layout/semantic validation, browser image/overflow/console checks, atomic promotion, hash/readback comparison, and final-route verification. Never let background orchestration consume the calls needed to publish.
9. If several paper owners exhaust their tool-call budgets after translation/validators but before publication, do **not** restart extraction or translation and do not deliver staging URLs. Dispatch fresh, narrowly scoped finishers in parallel with exact staging, asset, log, and intended formal paths. Their scope is browser QA, paper-local fixes, atomic promotion, consolidated run-log completion, and public readback; they must not modify the shared skill or retranslate accepted patches.
10. If a finisher publishes successfully but omits one deterministic closure artifact (for example the consolidated run-log or independent HTTP-body hash), the supervising session should create or run only that missing artifact from verified logs rather than launch another full paper agent.
11. Before delivering a multi-paper batch, run one cross-paper formal-route sweep and require for every page: HTTP 200, non-empty HTML, local/public byte equality, local/public SHA-256 equality, and expected content type. Distinguish reused current-version translations from newly built pages in the final handoff.

See `references/multi-paper-latency-and-takeover.md` for the status-response contract, fresh-finisher recovery, evidence-closure requirements, takeover triggers, promotion gates, and worked examples. The pre-patch text is preserved in `references/baseline-parallel-multi-paper-workflow-2026-07-13.md` for rollback.

## Existing-artifact readback acceptance

When Terumi asks to process a paper but a formal translation already exists, decide **reuse versus rebuild before translating anything**. Do not regenerate a current, compliant artifact merely to reproduce evidence.

1. Fetch current arXiv metadata/PDF and establish the exact latest version, title, authors, dates, and source hash. Compare the latest version with the version declared in the formal page, source cache, translation chunks, asset manifest, builder, and prior logs.
2. Establish actual renderer provenance from the builder: the formal artifact is reusable only if its builder imports the shared `normalize_components` and `render_warm_paper_page`, not merely because the page carries a renderer marker or resembles the warm-paper shell.
3. Strictly validate saved section-agent JSON patches: every input node appears exactly once in output, with no missing, extra, duplicate, or empty IDs. Report exact translated/eligible counts and percentage.
4. Re-run the **current** layout and component validators against the formal artifact and cached semantic source. Old PASS logs are historical evidence, not a substitute for fresh validation after the skill or validator changes.
5. Browser-check the **public formal route itself** with a unique cache-busting query. Re-run image decode, fragment, visible-term, formula, table-scroller, overflow, and console probes. Capture fresh anchored screenshots of at least one numbered figure and a late appendix/section, and visually inspect the target pixels.
6. Re-probe the public formal page and every published external figure asset for HTTP 200 and non-empty bodies. Recompute the formal HTML SHA-256 and compare it with the prior final hash.
7. If the formal artifact passes all current gates, leave its HTML and assets untouched. It is acceptable—and required when absent—to add a consolidated **readback acceptance run log** under the asset logs directory. The log must state `reuse`, `rebuilt: false`, source identity, coverage, renderer and translation provenance, fresh validator/browser/public results, visual observations, final hash, and any provenance gaps. Do not pretend an old “run-log directory” is the concrete run-log file required by the output contract.
8. Rebuild through staging only when the source version changed, renderer provenance is noncompliant, coverage is incomplete, or any current release gate fails.

Readback subtleties:

- Scan both raw HTML and rendered `innerText`, but classify raw-only hits before failing. Sentinel-like text can occur coincidentally inside base64 `data:` payloads or hidden source inventories; a raw substring is a blocker only when it reflects leaked translation state, unsafe content, or visible output. Record the classification.
- An object appearing after a late appendix heading is not automatically a hierarchy regression. Compare its order with authoritative TeX first: unsectioned algorithms/floats may legitimately follow the final appendix prose. Fail only when ancestry or order diverges from TeX, the component narrows/collapses, or content is blank/clipped.
- Historical delegation metadata may omit the delegated model. Record `unknown/not recorded` rather than inventing provenance; recover the main orchestrator model from trustworthy session/run metadata when available.
- Readback evidence files may be new, but the formal HTML mtime/hash should remain unchanged in a reuse decision. Verify and report that distinction.

## Verification Checklist

For deterministic pre-browser checks, use `scripts/verify_published_translation.py`: it verifies a non-empty HTML artifact, reports section/figure/table counts, resolves local image paths after removing URL query strings and fragments, and probes both local and public URLs for HTTP 200 with non-empty bodies. This is especially useful when a raw-IP `curl` command is held for security approval or an external browser proxy returns its own gateway error; a direct Python `urllib` probe from the publishing host distinguishes origin reachability from proxy behavior. Browser checks for `naturalWidth`, rendered overflow, MathJax completion, and console errors remain mandatory and separate.

For short TeX-only papers, the main session may act as the single owner: translate directly with the LLM, but still build an explicit source map and coverage checklist before authoring HTML. If one numbered figure is assembled in TeX from multiple `\\includegraphics` panels, preserve those source panels and reproduce their order as one numbered HTML figure (CSS layout or lossless composite), documenting the method in the translation coverage note rather than misreporting them as separate paper figures.

Before final response:

- [ ] Source identity verified: title, authors, version/date, URL.
- [ ] Translation coverage statement present.
- [ ] Every intended section is included or explicitly excluded.
- [ ] Figures copied/rendered and image URLs return HTTP 200.
- [ ] Browser image check shows `naturalWidth > 0` when available.
- [ ] **Visually inspect every numbered figure, especially Figure 1.** HTTP 200, `naturalWidth > 0`, and zero page overflow prove only that an image loaded—not that it is legible or renders correctly. Check intrinsic dimensions, aspect ratio, DPI metadata, visible content bounds, rendered CSS dimensions, cropping, excessive whitespace, and text readability at the actual page width.
- [ ] For extremely large/high-DPI raster source figures (for example multi-thousand-pixel images near 800–1000 DPI), preserve an untouched original backup and publish a web-optimized copy at roughly 1400–2000 px wide / about 144 DPI using high-quality downsampling. Preserve the complete content and aspect ratio; do not crop merely to reduce size. Re-check the optimized figure visually.
- [ ] When replacing an asset at the same public path, use a versioned filename or add a cache-busting query such as `figure.png?v=2`; then verify in the browser that `currentSrc`, `naturalWidth`, and `naturalHeight` match the replacement rather than a cached copy.
- [ ] If using `loading="lazy"`, either scroll through the document or temporarily switch key figures to eager loading before judging `naturalWidth`; lazy off-screen images can look like failed loads in a quick console check.
- [ ] Check horizontal overflow with the browser console. Long formulas, SVG text, URLs, MathJax output, or unbroken source spans can create hidden sideways scroll; add `overflow-wrap:anywhere`, `word-break:break-word`, `pre/code { white-space: pre-wrap; overflow-x:auto }`, `img/svg { max-width:100% }`, and `minmax(0,1fr)` grid columns as needed.
- [ ] Formulas preserved; no formula paraphrase introduced.
- [ ] Tables/code/algorithms are not silently omitted.
- [ ] No “解读” or commentary added unless requested.
- [ ] No ASR/user-token errors are quoted as article content.
- [ ] Desktop page returns local HTTP 200.
- [ ] Public route verified with raw-IP-safe curl pattern if needed.
- [ ] Searchability/terminology scan passes: author/citation names remain in source language/script; `Token`, `Transformer`, `Whisper`, model names, benchmark names, framework names, and dataset names are not forcibly translated.
- [ ] Structural preservation scan passes: figures/tables remain in source flow; table rows/cells are preserved; bracket citations/`ltx_cite`, references/`ltx_ref`, MathML/`ltx_Math`/equation structures have not collapsed to zero or obvious source-loss counts.
- [ ] Semantic ancestry scan passes: authoritative TeX top-level sections, subsections, bibliography, appendices, and independent numbered floats have the expected parent IDs; no later section is accidentally swallowed by a table/figure/listing; TOC labels are unique and map to the intended direct headings. See `references/latex-float-section-nesting-repair.md`.
- [ ] A concrete run-log file exists at the exact path that will be returned to the user; it includes provenance, coverage, agent timing statistics, repairs, validation results, promotion, final hash, and public-route verification.
- [ ] Link audit passes: zero same-paper absolute arXiv links remain in article content; every local fragment target exists; citation/cross-reference clicks remain on the translated route; genuine external URLs remain external.
- [ ] Figure manifest passes SVG-first policy: source SVG is used when available; vector PDF/EPS was tested for clean SVG export; every raster fallback has a recorded source-specific reason.
- [ ] Every data table is either confirmed to fit or contained by a dedicated inner `.table-scroll`; captions stay outside the scroller. Inspect component `scrollWidth/clientWidth` and computed overflow—root/body overflow zero is insufficient.
- [ ] Representative simple/nested/MathML list items keep marker and first paragraph on the same row; footnote content is normalized into local notes and never concatenated directly into prose.
- [ ] Visually inspect at least one late appendix at its actual reading width. Zero root/body overflow does not detect malformed nested sections, blank verbatim blocks, or progressive width collapse. Compare appendix section ancestry and listing counts/content against authoritative TeX.
- [ ] No generated appendix of all figures/tables was introduced unless the source has one.
- [ ] No malformed citation italics or visible broken LaTeX source/red TeX fragments appear in rendered text.
- [ ] For HTML translations, check both raw HTML and browser-rendered `document.body.innerText`; MathML/accessibility text and split `<span>` state labels can produce bad rendered strings even when raw source search is clean.
- [ ] If a previously published `http://<ip>:8090/.../index.html` page stops loading, distinguish content loss from server loss: check that `/home/clawdbot/public/<slug>-translation-desktop/index.html` exists, check whether port 8090 is listening, then restart the static server from `/home/clawdbot/public` if needed (`python3 -m http.server 8090 --bind 0.0.0.0`). Re-verify both `127.0.0.1:8090` and the public URL return HTTP 200.

## External Tool / Skill Evaluation

When surveying existing translation tools or skills, report at minimum:

- downloads/usage when available;
- GitHub stars/forks/watchers;
- recent activity and releases;
- license and license risk;
- contributor structure and bus factor;
- reputation/口碑 and whether there are real before/after examples;
- source trust/safety posture;
- fit to Terumi's target artifact: chapter-by-chapter faithful desktop HTML.

Session-specific findings live in `references/translation-tool-survey-2026-07.md`.

## Session-derived procedures

### Rebuilding a broken full-duplex/arXiv survey translation as a new test route

When rebuilding an existing arXiv translation, do not overwrite the previous route first. Build a versioned route such as `<slug>-translation-v2-desktop/`, reuse source-derived assets and semantic mappings, render through the canonical Class A warm-paper template, and run semantic-structure plus browser/template-conformance probes before reporting the link.

For arXiv:2606.19453v1 / the Full-Duplex Survey, the published v2 route is the **canonical Class A layout reference**. Its warm-paper shell, hero, sticky TOC, approximately 900px reading column, heading rhythm, abstract/figure/table treatment, and responsive fallback should be reused for all future arXiv/PDF translations. Its semantic content also demonstrates required preservation: 5 source-derived SVG figures, 7 real tables, citations/references, MathML/formulas, and stable deep-link anchors. More detailed QA notes live in `references/full-duplex-survey-translation-qa.md`.

After machine translation with protected placeholders, scan for leaked sentinel-like strings beyond just `【P...】`. Google Translate may leak terms as `【Step-Audio R1.11】`, `【SALMONN-omni0】`, `【OmniFlatten6】`, etc.; repair them by comparing the paragraph's original arXiv DOM text rather than guessing from the corrupted Chinese. Also scan rendered/visible text for validator bad terms and split-span state labels: `抽象的`→`摘要`, `发货`→`发布`, `闲置的`→`Idle`, `双重的`→`Dual`, malformed roman enumerators `(我)/(二)/(三)`→`(i)/(ii)/(iii)`, and concatenations like `Full-duplexspoken`.

For public-route verification, if raw-IP `curl` is blocked by security approval, use the browser route and browser console as the public verification path. Confirm: page loaded, `document.images` all `complete && naturalWidth > 0`, `document.body.scrollWidth <= document.documentElement.clientWidth + 2`, required anchors exist, and DOM counts still match the validator. If starting a static server fails with `Address already in use`, treat that as a signal to probe the existing server rather than restarting blindly.

## Common Pitfalls

1. **Turning translation into commentary.** A full translation is not a 专栏. Keep analysis out unless the user asks for it separately.

2. **Using only the arXiv abstract page.** The abstract page is metadata plus abstract, not the full paper. Use TeX source/PDF for full translation.

3. **Dropping appendices or large tables silently.** Either translate them, preserve them as source blocks with Chinese headings, or state exactly what was excluded.

4. **Breaking formulas while translating.** Treat formulas, citation keys, labels, macros, and code identifiers as protected spans.

5. **Confusing visual style with analytic lens.** SALMONN-omni is a desktop page style reference, not a universal explanation style.

6. **Quoting ASR mistakes.** If a term is clearly a voice-recognition error, normalize it; do not write the error into the artifact.

7. **Reporting delegated work before verifying artifacts.** Background/subagent output is only a draft handoff. Give subprocess leaf agents absolute input/output paths because their effective file-tool root may differ from the shell `cwd`; this applies especially to the assets audit. After exit, verify the exact requested path exists and validate its contents—an exit code of zero or a prose “completed” message is insufficient. Check that the exact expected `index.html` exists, has nontrivial size, returns HTTP 200 locally/publicly, and passes browser image/overflow checks before telling Terumi it is done. If a delegated translation stalls or writes only partial assets, finish from the cached source yourself rather than waiting indefinitely.

8. **Confusing semantic preservation with visual-DOM preservation.** For Class A arXiv/PDF papers, preserve sections, order, anchors/mappings, citations, formulas, tables, figures, captions, and bibliography—but render them through the canonical warm-paper template. Publishing raw arXiv/LaTeXML layout is a failure. For Class B native interactive HTML, preserve the original DOM/CSS/JS and translate only authored text. In either class, reject outputs where figures/tables move, tables become summaries, citations disappear, or formulas break.

9. **No rollback point before skill edits.** Skill edits alter future behavior across sessions. Before significant skill patches, ensure the skill directory has a git baseline/commit or timestamped backup so bad workflow rules can be reverted.

10. **Misreporting translation provenance or delivering a legacy artifact as if it satisfied the current workflow.** Before sending an existing translation, establish its actual provenance from run logs, chunk outputs, builders, or other verifiable artifacts. Distinguish: machine translator (`deep_translator`/GoogleTranslator), LLM section agents, script/orchestrator integration, and final QA. If provenance is absent, say `unknown/not recorded`; never infer subagent use from page quality, filenames, or a polished native/warm-paper shell. Do not use generic language like “subagents finished” unless subagents actually produced the translations integrated into that exact published artifact. If Terumi asks to redo a legacy translation with subagents, preserve the old route, build a versioned route, require strict `node_id -> translated_text` coverage, and label the new route as subagent-translated only after integration and release verification pass.

   **Section-boundary extraction trap:** native HTML often nests heading text inside `<a>` or other inline elements. Checking only `node.parent.name == "h2"` can collapse an entire article into one pseudo-section and produce badly balanced chunks. Detect the nearest heading ancestor for heading text, carry the active heading forward in document order, and inspect the pre-delegation section/chunk manifest for plausible heading coverage and balanced character counts. A single catch-all section is acceptable only when the source truly has no usable heading hierarchy.

11. **Finishing QA but exhausting execution budget before promotion.** A validated staging file is not a published deliverable. Freeze the paper-derived final slug, final directory, asset directory, and relative asset prefix before delegation; record them in a concrete run-log file created at source-classification time. Budget the workflow so the last mandatory calls remain reserved as one indivisible release transaction: update run log, rebuild fresh staging, run both validators, browser-test that exact staging route, back up and atomically promote, compare staging/final hashes, then verify local/public HTTP and browser behavior on the cache-busted final URL. Do not spend this reserve on optional screenshots or late cosmetic route renames. If a route or asset prefix changes after browser QA, the previous browser evidence is invalid and the exact new staging route must be rebuilt and retested. If promotion did not happen, report staging status explicitly and do not present the public route as complete. See `references/release-budget-and-route-freeze.md` for the full transaction checklist and delegated-agent fallback pattern.

12. **Mistaking section-agent provenance or a warm-paper shell for current-renderer provenance.** Translation provenance and rendering provenance are separate. An older ad hoc builder may reuse valid `node_id -> translated_text` patches and copy `article.ltx_document` into the canonical-looking template while leaving empty bibliography output, raw citation keys, footnotes, LaTeXML errors, malformed links, and hidden overflow. Before repairing or promoting an existing Class A page, identify the actual builder/run log and require a fresh rebuild with the current shared renderer. Both `validate_arxiv_canonical_layout.py` and `validate_canonical_paper_components.py` must pass on the same fresh staging artifact; either failure blocks promotion. If the shared renderer fails its own layout validator, treat it as class-level renderer/validator drift, establish a Git rollback point, fix the shared contract, rebuild, and rerun both gates rather than adding a per-paper workaround. See `references/renderer-provenance-and-dual-gate.md` for the diagnosis and release procedure.

13. **Treating a healthy screenshot as proof that an interactive article works.** Distill/Observable pages can retain the correct grid, typography, figures, formulas, and full-page appearance while all inline-module notebook requests return 404 and every visualization placeholder is empty. Recursively mirror imports declared inside inline module scripts, then gate release on browser network/console results and nonempty rendered interactives. See `references/distill-observable-mirroring-and-dom-patching.md`.
