# Multi-agent DOM-preserving paper translation orchestration

Use this when translating a long paper or technical article for Terumi.

## Durable lessons from corrections

1. A single agent translating a whole long paper tends to degrade in later sections: terminology drifts, captions/tables get worse, and section-specific structure is lost.
2. More agents is not automatically better. The orchestrator must choose agent count adaptively, balance work units, and report runtime variance so future scheduling improves.
3. For arXiv/native HTML papers, the original document DOM is the layout authority. Multi-agent translation improves text quality, but section agents and integration agents must not rebuild the article as Markdown or a new simplified HTML page.

A bad integration pass that rebuilds HTML can destroy the artifact even when translation terms pass QA. In the full-duplex survey case, rebuilding caused:

- figures and tables moved to the end instead of source positions;
- original `ltx_cite` / `ltx_ref` bracket citations lost;
- MathML/LaTeX rendered as broken red source text;
- tables degraded into summary cards rather than preserved rows/columns;
- inappropriate italics from malformed citation/prose conversion.

The correct pipeline is **DOM-preserving translation + agent-assisted text QA**, not agent-authored page reconstruction.

## Required architecture

```text
main Hermes / paper orchestrator
  ├─ source-map + glossary + protected-term plan
  ├─ balanced section agents chosen by workload
  ├─ figures/tables/assets agent
  ├─ DOM-preserving integration pass
  └─ QA agent(s)
```

For multiple papers, each paper gets its own orchestrator/team. If nested delegation is available, spawn an orchestrator subagent and let it create section agents. If nested delegation is unavailable, the main Hermes session must simulate the hierarchy by spawning section agents directly.

## Configuration note

Nested delegation may require `delegation.max_spawn_depth >= 2` in `~/.hermes/config.yaml` or the relevant Hermes profile config. If `delegate_task(role="orchestrator")` is silently forced to leaf, check this setting. Config changes usually apply to new subagents/new sessions; restart if the running process cached config.

`delegation.max_concurrent_children` is a ceiling, not a target. Do not fill it by default.

## Orchestrator responsibilities

1. Verify paper identity: title, authors, arXiv/DOI/version/source URL.
2. Build a section/source map before translation. Do not translate from a flat full-text dump.
3. Build a shared glossary and protected-term list before any agent translates.
4. Estimate workload from character count, equation density, figure/table density, cross-references, terminology difficulty, and known hard sections.
5. Assign balanced chunks: merge small/easy sections and split dense sections so expected runtimes are similar.
6. Use model tiers intentionally when configurable: stronger model for orchestration, difficult sections, figures/tables/assets, integration, and QA; cheaper models can handle straightforward prose translation.
7. Give section agents only their source chunk, local context, neighboring summaries if needed, glossary, protected terms, and output contract.
8. Assign figures/tables/assets separately: captions, IDs, image paths, table structure, anchors, SVG/PDF/PNG decisions.
9. Merge outputs into the original DOM or a DOM-preserving builder output. Do not create a fresh simplified page.
10. Run final QA on both raw HTML and browser-rendered text.
11. Report per-agent start/end/duration, mean, standard deviation, coefficient of variation, slowest/fastest tasks, and scheduling lessons.

## DOM builder responsibilities

The DOM builder owns structure and layout:

- Fetch arXiv HTML / native HTML.
- Keep `article.ltx_document` and source section/figure/table/math/citation nodes intact.
- Replace only eligible visible text nodes.
- Swap figure image URLs to high-quality SVG assets in place.
- Never move figures/tables/citations/math blocks unless the source does.

## Section agent output contract

Each section agent should produce:

- original section ID/title;
- translated heading hierarchy;
- faithful translated prose or text-node-level translations;
- preserved citations, equations, labels, URLs, model names, dataset/benchmark names, and author names;
- list of uncertain terms or places requiring orchestrator review;
- local QA note confirming forbidden bad translations are absent.

Section agents must not create the final HTML.

## Figures/tables agent output contract

The figures/tables/assets agent should produce:

- figure/table ID and original label;
- original caption text;
- translated caption/title with protected terms preserved;
- asset path or remote source;
- table structure notes;
- anchor/ID notes;
- special QA for state labels such as `Idle/Listen/Speak/Wait/Dual` and ontology names such as `T×I×R Interaction Ontology`.

It must not collect all figures/tables into an appendix unless the source does.

## Integration reject criteria

Reject and rebuild from source DOM if any of these happen:

- figures/tables appear clustered at the end when source interleaves them;
- table content is summarized instead of preserving rows/cells;
- bracket citations disappear or author-year citations become malformed italics;
- LaTeX source appears visibly in red or inline source form;
- `ltx_cite`/`ltx_ref`/math structural counts collapse compared with source.

## Verification probes

Run both raw HTML and rendered-browser checks.

Raw HTML structural checks:

```python
from pathlib import Path
s = Path('/home/clawdbot/public/<slug>-translation-desktop/index.html').read_text(encoding='utf-8', errors='ignore')
print('figures', s.count('<figure'))
print('tables', s.count('<table'))
print('ltx_ref', s.count('ltx_ref'))
print('ltx_cite', s.count('ltx_cite'))
print('math-ish', s.count('<math') + s.count('ltx_Math') + s.count('ltx_equation'))
print('S4.F3', 'id="S4.F3"' in s or "id='S4.F3'" in s)
```

Rendered checks:

```javascript
(() => ({
  badTerms: ['耳语','令牌','变压器','法学硕士','抽象的','发货','思考者','说话者','代币','莫希','莫西','咪咪','敏莫','火红聊天','闲置的','ZXQ','【P','Idle/听'].filter(t => document.body.innerText.includes(t)),
  badImgs: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).length,
  overflow: document.body.scrollWidth - document.documentElement.clientWidth,
  hasS4F3: !!document.getElementById('S4.F3')
}))()
```

## Final QA checklist

- Bad translations absent in raw HTML and rendered `document.body.innerText`: `耳语`, `令牌`, `变压器`, `法学硕士`, forced transliterations, leaked placeholders, split state-label strings such as `Idle/听`.
- Good terms present: `Whisper`, `Token`, `Transformer`, `LLM`, key model names, author names.
- Images load (`naturalWidth > 0`) and public/local routes return HTTP 200.
- No horizontal overflow.
- Anchors for requested fragments (for example `#S4.F3`) exist.
- Structural preservation checks pass: citations, refs, math, figures, and tables remain in the original flow.
- Later sections get explicit review because late-section quality degradation is the known failure mode.

## Timing / efficiency measurement

For tasks where the user asks to test speed, record:

- setup/source-map time;
- section-agent wall-clock times;
- integration time;
- QA time;
- total elapsed time from start marker;
- per-agent mean/stdev/CV and slowest/fastest tasks.

Report parallelization realistically: use wall-clock elapsed time and runtime distribution, not the sum of subagent durations.

## Skill-edit safety lesson

Before modifying skills for a task like this, create a rollback point. If the skill directory is not already in git, initialize tracking or create a timestamped backup before patching. Skill edits must be recoverable because a bad workflow rule can degrade future runs across sessions.
