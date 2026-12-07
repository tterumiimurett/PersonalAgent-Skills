# Orchestrated paper translation contract

Use this reference when Terumi asks for a full paper/article translation, especially arXiv/native-HTML papers.

## Core lesson

Multi-agent translation improves speed and quality only when the orchestrator is constrained to the right job. The orchestrator must coordinate translation and QA; it must not invent a new page layout or rebuild the paper from Markdown.

## Stable responsibility split

### Layout / publishing layer

The layout layer is deterministic and DOM-preserving:

- source arXiv/native HTML DOM is authoritative;
- figures, tables, citations, MathML/LaTeX, anchors, and reference structure stay in their original DOM positions;
- only allowed visible text nodes and asset URLs may change;
- output is built to staging first;
- DOM-preserving validator and browser checks must pass before promotion.

### Paper orchestrator

The paper orchestrator owns planning, not layout reconstruction:

- verify source identity and version;
- build section map, glossary, protected-term list, and QA gates;
- estimate workload per chunk from text length, figures/tables, equations, citation density, and conceptual difficulty;
- decide how many agents to spawn based on workload, not a fixed number;
- combine small sections and split large/dense ones so runtimes are roughly balanced;
- assign stronger models to orchestration, difficult sections, figures/tables/assets, integration QA, and final QA; use cheaper models for straightforward prose translation when appropriate;
- report per-agent start/end/duration, mean, stdev, coefficient of variation, slowest/fastest tasks, and scheduling lessons.

### Section agents

Section agents produce translation patches or section drafts only. They must not publish HTML or alter layout. Their outputs should include:

- translated prose;
- uncertain terms;
- local protected terms;
- cross-reference/anchor notes;
- local QA notes.

### Figures/tables/assets agent

The figures/tables/assets agent audits structure and captions. It must not move figures/tables to the end or replace tables with prose summaries. Its output is a manifest and QA notes for the DOM-preserving builder.

### Integration / QA

Integration merges text patches into the DOM-preserving staging artifact and normalizes terminology. QA must run both file-level and browser-rendered checks.

## Anti-patterns

Reject these outputs even if the translation text looks fluent:

- a small simplified page where the original was a large arXiv DOM page;
- figures or tables collected into an appendix/end section;
- real tables replaced by summary cards;
- citation classes (`ltx_cite`, `ltx_ref`) gone;
- MathML/LaTeX gone or rendered as broken red text;
- anchors exist but no longer correspond to original source structure;
- fixed high fan-out (e.g. always 15 agents) instead of adaptive scheduling.

## Required promotion gate

Before overwriting the public URL:

1. Build staging.
2. Run `scripts/validate_dom_preserving_translation.py` with document-specific thresholds.
3. Run browser check for images, overflow, anchors, rendered bad terms, and console errors.
4. Only then promote staging to public.

If any gate fails, fix staging or rebuild with DOM preservation. Do not patch the generated bad page into shape.