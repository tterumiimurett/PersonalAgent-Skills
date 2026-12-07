# Blind stability qualification

Use this protocol only when Terumi explicitly asks to test whether the current `paper-chapter-translation` skill works without parent-agent assistance.

## Purpose

A blind qualification tests the skill's own source classification, orchestration, rendering, validation, and publishing behavior. Parent-agent hints or repairs invalidate the result, even if the resulting pages look correct.

## Freeze and dispatch

1. Confirm the skill directory is Git-tracked and clean for this skill. Record the exact pre-test repository HEAD and, when useful, the most recent commit affecting the skill. Do not edit the skill while qualification is running.
2. Preserve the exact prompt sent to each child. Assign each source to a separate paper-level orchestrator and dispatch all papers in parallel.
3. Give each orchestrator only:
   - the source URL;
   - an instruction to use the current `paper-chapter-translation` skill and its default workflow independently;
   - the ordinary delivery contract: publish the result and return the public URL, artifact paths, run log, and verification evidence.
4. Do not disclose the evaluator's expected source class, layout, DOM behavior, likely failure points, validators, component counts, fixes, or acceptance targets. The skill must infer them.

## Supervisor boundary

The parent Hermes session is a strict supervisor, not an emergency integrator:

- may perform read-only progress checks on shared artifacts and self-authored logs;
- may count completed chunks, parse submitted JSON, compare input/output `node_id` sets, and verify that delivered files and URLs exist;
- must not translate nodes, edit HTML/CSS/JS, repair assets, regenerate chunks, rerun builders with custom expectations, add per-paper prompts, or take over browser QA/promotion;
- must not turn observed defects into hints sent back to the orchestrator;
- must report an unassisted failure as a qualification failure rather than silently rescue it.

This is an explicit exception to the normal multi-paper takeover rule. Normal production work prioritizes completing the artifact; blind qualification prioritizes measuring the unassisted skill.

## Read-only monitoring discipline

Report meaningful phase transitions rather than second-by-second polling:

1. source identity/assets acquired;
2. stable node map and chunk plan created;
3. section-agent outputs arriving;
4. all patches structurally complete;
5. staging built;
6. deterministic QA passed;
7. browser/public QA passed;
8. final route published.

Intermediate files are in flight. A malformed JSON file can be a partial write rather than a final handoff. Record it as provisional, do not reveal its error location to the child, and observe whether the orchestrator's own QA replaces it. For a completed chunk, strict read-only structural checks are appropriate:

- valid UTF-8 JSON;
- expected chunk/section identity;
- exact input/output `node_id` set equality;
- no duplicate, extra, missing, or empty translations.

The production workflow should validate to a temporary file and atomically rename only after these checks pass, preventing supervisors/integrators from seeing half-written JSON as complete.

## Qualification blockers

A run has not passed merely because a warm shell or staging file exists. The child must independently catch and resolve blockers such as:

- citations exist but bibliography output is zero or citation targets are unresolved;
- missing internal fragments, figures, tables, equations, footnotes, assets, or late appendices;
- incorrect Class A/Class B rendering path;
- staging-only output, missing public route, or public/local hash mismatch;
- validator-only success without browser inspection of representative formulas, figures, wide tables, references, and late content.

The supervisor records these states but does not supply repair instructions during the blind run.

## Acceptance and checkpoint

Qualification has two gates:

1. Every orchestrator independently publishes and passes the checks required by the skill, without supervisor intervention.
2. Terumi inspects every public page and explicitly accepts it.

Only after both gates pass:

1. Confirm the skill tree still matches the frozen candidate.
2. Create a durable annotated Git tag/checkpoint pointing to the exact frozen revision actually tested.
3. Put the test source URLs, final public URLs, acceptance date, run-log paths, and concise verification summaries in the checkpoint annotation or a qualification record—not persistent user memory.
4. Verify the tag resolves to the intended commit and record the rollback command.
5. Do not checkpoint a dirty tree or a revision modified during the run. If the skill changed, checkpoint only the frozen candidate or restart qualification against the new revision.
