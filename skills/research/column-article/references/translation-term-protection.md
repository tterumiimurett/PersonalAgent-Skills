# Translation term-protection workflow

Use for Terumi's paper translations, technical columns, and hosted HTML pages.

## Durable lesson

Do not rely on post-hoc search-and-replace after machine translation. Protect key terms before translation so the translator never sees them as translatable text. Post-hoc cleanup misses cases like `Whisper -> 耳语` and citation/name transliterations.

## Multi-agent translation architecture

For full-paper translations, term protection is necessary but not sufficient. Do not send an entire long paper to one subagent/translator and expect consistent quality. Use a paper-level orchestrator that builds a section map and glossary, then delegates balanced chunks to section agents as needed, with a separate figures/tables/assets agent. The orchestrator merges outputs, normalizes terminology, and runs final QA. For multiple papers, each paper gets its own orchestrator/team; if nested delegation is unavailable, the main Hermes session simulates the hierarchy by spawning the section agents directly.

The orchestrator must not treat the concurrency cap as a target. Spawn only as many agents as the workload needs, balance expected runtimes, and report per-agent duration mean/stdev/CV so future scheduling improves. Use stronger models for orchestration, hard sections, figures/tables/assets, integration, and QA; cheaper models may handle straightforward prose translation when configurable.

## DOM/layout preservation rule

For arXiv/native HTML pages, the source DOM is the layout authority. Agents may translate text and captions, but integration must apply translations back into the original DOM or a DOM-preserving builder output. Do not rebuild the article as Markdown or a simplified HTML page. Never move figures/tables/citations/math out of their source positions. If figures/tables are clustered at the end, tables are summarized instead of preserved, bracket citations vanish, `ltx_cite`/`ltx_ref`/math structure collapses, or LaTeX renders as visible red source text, reject the output and rebuild from source DOM.

## Protect before translation

Before sending text to any translation service/model, replace these classes with placeholders or skip their nodes entirely:

- Author names and citation text (`Radford et al.`, `Défossez et al.`, `Chen and Yu`).
- Model/product names (`Whisper`, `Moshi`, `MinMo`, `FireRedChat`, `Qwen2.5-Omni`, `GPT-4o`).
- Dataset/benchmark/framework names (`Fisher`, `Switchboard`, `FD-Bench`, `MTR-DuplexBench`).
- Core technical terms where English is more readable/searchable (`Token`, `Transformer`, `LLM`, `backchannel`, `full-duplex`, `realization gap`).
- State/action labels and ontology names (`Idle/Listen/Speak/Wait/Dual`, `T×I×R Interaction Ontology`, `Decision State Machine`).
- URLs, arXiv IDs, equations, MathML annotations, code, and reference list entries.

For HTML papers, skip translation for `cite`, bibliography/reference sections, `math`, `annotation`, `code`, `pre`, and SVG/script/style nodes. Rewrite the visible author block from source metadata if needed.

## Rebuild strategy

If the user flags a severe proper-noun/term translation error, prefer rebuilding with term protection over incremental cleanup. Incremental cleanup is acceptable only for a small number of obvious visible strings.

## Verification checklist

After publishing, verify both the source HTML and rendered browser `innerText`:

- Bad terms absent: `耳语`, `令牌`, `变压器`, `法学硕士`, forced transliterations of model names/authors, placeholder remnants.
- Good terms present: `Whisper`, `Token`, `Transformer`, author names, model names.
- Browser rendered text can reveal MathML/accessibility or split-span issues that raw HTML search misses; inspect `document.body.innerText` and, if needed, locate offending text nodes/elements.
- Figures and assets still load; check bad image count and public `200 OK` for page/assets.
