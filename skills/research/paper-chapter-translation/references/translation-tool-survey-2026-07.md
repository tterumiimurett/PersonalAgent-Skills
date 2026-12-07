# Translation tool / skill survey — 2026-07

Context: Terumi asked whether an existing skill/tool can support faithful chapter-by-chapter paper translation while preserving figures/formulas, or whether to build a new Hermes translation skill alongside `column-article`.

## Target requirement

- Full paper/article translation, chapter by chapter.
- Desktop HTML only; no mobile/WeChat version required.
- Preserve figures, formulas, citations, tables, algorithms/code blocks, source provenance.
- Faithful translation: no commentary, no summary expansion, no “解读”.
- Prefer arXiv TeX source when available; fallback to PDF extraction only when necessary.

## Evaluated projects

### PDFMathTranslate / PDFMathTranslate

- URL: https://github.com/PDFMathTranslate/PDFMathTranslate
- Direction: scientific PDF translation preserving layout.
- GitHub: ~35.4k stars, ~3.2k forks, 120 watchers, 139 open issues.
- License: AGPL-3.0.
- Activity observed: updated 2026-07-04; pushed 2026-05-25; many releases/contributors.
- PyPI package: `pdf2zh`; pypistats observed around last day 513, last week 3,681, last month 16,142. README also claims 222k+ downloads in its citation text.
- Reputation/safety: high community signal, EMNLP 2025 Demo claim, CLI/GUI/Docker/Zotero ecosystem. AGPL means do not copy code into a permissive local skill.
- Fit: strong for PDF bilingual/layout translation; weak for Terumi's desired chapter-by-chapter desktop HTML reading translation.

### funstory-ai / BabelDOC

- URL: https://github.com/funstory-ai/BabelDOC
- Direction: PDF scientific paper translation and bilingual comparison library.
- GitHub: ~8.8k stars, 710 forks, 42 watchers, 72 open issues.
- License: AGPL-3.0.
- Activity observed: updated 2026-07-04; pushed 2026-06-03; many tags/releases.
- PyPI package: `BabelDOC` version 0.6.3; pypistats was rate-limited/404 for some capitalization variants. Related `pdf2zh-next` observed around last day 380, last week 2,313, last month 10,758.
- Reputation/safety: credible and active; related to Immersive Translate/PDFMathTranslate ecosystem. AGPL limits code reuse.
- Fit: good as an external PDF/document translation backend; not a direct desktop HTML chapter translation workflow.

### SUSYUSTC / MathTranslate

- URL: https://github.com/SUSYUSTC/MathTranslate
- Direction: translate LaTeX documents, especially arXiv scientific papers, preserving math expressions.
- GitHub: ~1.4k stars, 95 forks, 8 watchers, 31 open issues.
- License: Apache-2.0.
- Activity observed: updated 2026-07-01; pushed 2025-09-26.
- PyPI package: `mathtranslate`; observed pypistats around last day 5, last week 32, last month 869.
- Reputation/safety: older, focused, permissive license; lower current activity than PDFMathTranslate/BabelDOC.
- Fit: strong conceptual fit for LaTeX source translation and formula preservation; still PDF/LaTeX-output oriented rather than desktop HTML.

### yrom / arxiv-paper-translator

- URL: https://github.com/yrom/arxiv-paper-translator
- Direction: Agent Skill for translating arXiv papers to Chinese from LaTeX source.
- GitHub: 33 stars, 3 forks, 0 watchers, 2 open issues.
- License: MIT.
- Activity observed: created 2026-02-04; pushed 2026-02-28; updated 2026-07-01.
- Install: `npx skills add yrom/arxiv-paper-translator`.
- Reputation/safety: small community, one main contributor; MIT. Most similar existing skill by workflow.
- Fit: closest existing skill for arXiv source + section-selective translation; output target is translated PDF, not Terumi's desktop HTML. Good structural reference, not a drop-in replacement.

### Overdue-Lin / pdf-translate-skill

- URL: https://github.com/Overdue-Lin/pdf-translate-skill
- Direction: PDF translation skill with arXiv mode and local PDF mode.
- GitHub: 6 stars, 0 forks, 0 watchers, 0 open issues.
- License: not declared.
- Activity observed: created 2026-03-04; pushed 2026-04-04.
- Reputation/safety: low public validation and no license; do not adopt.
- Fit: feature description overlaps, but insufficient trust and not tailored to desktop HTML.

### wshuyi / translate-pdf-skill

- URL: https://github.com/wshuyi/translate-pdf-skill
- Direction: PDF text in-place translation preserving layout/styling.
- GitHub: 17 stars, 0 forks.
- License: MIT.
- Activity observed: created/pushed 2026-01-01; updated 2026-06-26.
- Reputation/safety: small/low validation.
- Fit: PDF-layout focused; not arXiv source or chapter HTML focused.

### deusyu / translate-book

- URL: https://github.com/deusyu/translate-book
- Direction: Claude Code skill for translating entire books (PDF/DOCX/EPUB) using parallel subagents.
- GitHub: 837 stars, 102 forks, 1 watcher, 29 open issues.
- License: MIT.
- Activity observed: pushed 2026-07-02; updated 2026-07-04.
- Reputation/safety: good engineering signals; strong long-document workflow with chunks, glossary, validation, resume/fingerprint concepts.
- Fit: useful ideas for chunking and terminology consistency; not paper-specific, not figure/formula/arXiv-source focused, not desktop HTML by default.

## Recommendation

Build and use a local `paper-chapter-translation` skill rather than adopting a third-party skill directly.

Reasoning:

- The strongest tools solve PDF layout translation, not Terumi's desired desktop HTML reading artifact.
- The closest agent skill (`yrom/arxiv-paper-translator`) targets translated PDF compilation and has limited adoption.
- AGPL projects are safe as external tools but not suitable for copying implementation details into a local MIT-style skill.
- The desired workflow is simpler than full PDF layout translation: source-first TeX extraction + figure rendering + faithful section translation + desktop HTML verification.

## Future evaluation criteria

For future external skills/tools, report:

1. downloads/usage;
2. GitHub stars/forks/watchers/open issues;
3. maintenance activity and releases;
4. reputation/口碑 and before/after examples;
5. source trust/safety posture;
6. license risk;
7. contributor structure/bus factor;
8. fit to the target artifact, not just feature overlap.
