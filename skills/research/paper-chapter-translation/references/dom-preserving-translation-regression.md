# DOM-preserving translation regression

Use this checklist before publishing Terumi's arXiv/native-HTML paper translations.

## Failure this prevents

A paper orchestrator once rebuilt an arXiv paper as a simplified Markdown/HTML page. It looked superficially clean but broke the actual artifact:

- figures moved from their original locations to the end of the document;
- real tables were replaced with short summary cards;
- `ltx_cite` / bracketed citations disappeared;
- MathML/LaTeX structure was simplified or rendered as broken red text;
- anchors existed but no longer corresponded to the original paper structure.

This is a workflow failure, not a translation-polish issue.

## Required architecture

For arXiv HTML/native HTML papers:

1. Treat the source DOM as authoritative layout.
2. Translate only allowed text nodes.
3. Skip/protect `script`, `style`, `svg`, `math`, `annotation`, `semantics`, `pre`, `code`, bibliography, citation spans, formulas, URLs, author names, model names, dataset names, benchmark names, and state labels.
4. Replace figure asset URLs only when using a better source-derived SVG/PNG at the same DOM location.
5. Never let an integration agent rebuild the article from Markdown.
6. Never move figures/tables to an appendix unless the source did so.
7. Never replace a real table with a prose summary.

## Staging rule

Do not overwrite the public route first. Build to staging, for example:

```text
/home/clawdbot/public/<slug>-translation-desktop-staging/index.html
```

Then run:

```bash
python ~/.hermes/skills/research/paper-chapter-translation/scripts/validate_dom_preserving_translation.py \
  /home/clawdbot/public/<slug>-translation-desktop-staging/index.html \
  --min-size 400000 \
  --min-figures 5 \
  --min-tables 7 \
  --min-cites 20 \
  --require-id S4.F3 \
  --require-id S5.T2 \
  --require-id S8.T7
```

Promotion is allowed only after the validator passes and browser checks pass.

## Minimum invariants

For arXiv HTML papers with good source HTML, check:

- `article.ltx_document` or an equivalent original article container exists;
- expected figure count remains present in the body;
- expected table count remains present in the body;
- citation/reference classes such as `ltx_cite` / `ltx_ref` remain present;
- MathML or LaTeX equation containers remain present;
- source anchors such as `S4.F3`, table ids, and section ids exist;
- no generated-only appendix section is the sole holder of figures/tables;
- file size is in the expected range for a DOM-preserving page, not a tiny summary page;
- rendered browser `innerText` has no bad term regressions.

## Full-duplex survey known-good expectations

For arXiv:2606.19453v1 full-duplex survey, a DOM-preserving page should roughly satisfy:

```text
file size: around 500KB, not ~130KB
figures: 5, in original positions
tables: 7, real tables in original positions
anchors: S4.F3, S5.T2, S8.T7
citations: ltx_cite / ltx_ref present
bad terms: 耳语, 令牌, 变压器, 法学硕士, Idle/听 all absent
```

If these fail, do not patch the bad generated page. Rebuild with the DOM-preserving script/pipeline.