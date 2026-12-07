# Multi-paper translation latency and takeover protocol

## Trigger

Use this protocol when two or more long paper translations are delegated in parallel, or when the user asks for status before the delegation batch completion event arrives.

## Durable lesson

The batch completion notification is not the only evidence of progress. Shared staging files, translation JSON, manifests, and deterministic QA logs may already be complete while an orchestrator is spending additional time on browser QA or its final summary. Do not answer a status question with a generic “still running.” Inspect the expected shared artifact paths and report concrete coverage and remaining gates.

## Status response contract

When the user asks whether the work is done:

1. Inspect each expected assets directory, staging `index.html`, translation chunks, and QA/run logs.
2. Report per-paper state in one line: identity/extraction, translated node coverage, deterministic QA, browser QA, promotion.
3. Distinguish clearly among `translating`, `staging built`, `validated`, and `published`.
4. If all translation JSON and staging artifacts exist and deterministic QA passes, the main session should take over remaining browser QA and promotion instead of waiting for a delegation completion message.
5. Avoid repeated “still processing” updates. Give a concrete blocker or finish the remaining gates immediately.

## Time-budget checkpoints

For a multi-paper request, reserve main-session execution capacity for finalization from the start:

- checkpoint after source maps and chunk dispatch;
- checkpoint when translation JSON appears;
- checkpoint when staging is built;
- final reserved calls: canonical-layout validator, semantic QA, browser images/overflow/console, atomic promotion, hash/readback, final local/public route check.

If elapsed wall time becomes visibly long (roughly 15–20 minutes for an interactive request), inspect artifacts proactively rather than waiting silently. If the user messages during this period, acknowledge the delay directly, provide exact progress, and take over finalization when possible.

## Promotion rule

A staging page is not a deliverable. Publish only after all applicable gates pass. After promotion, compare the final file to staging by hash or byte comparison and open the final route. If a public-browser proxy fails while the origin-local route is healthy, state the distinction precisely; do not equate proxy failure with origin failure.

## Fresh-finisher recovery when paper owners exhaust their call budget

A common multi-paper failure mode is that each paper owner completes translation, integration, and deterministic validation but reaches its tool-call ceiling immediately before browser QA or promotion. Treat this as an unfinished batch, not as four independent failures and not as permission to hand staging URLs to the user.

Recovery procedure:

1. Read each owner's exact handoff paths and validation logs. Do not restart extraction or translation when strict node coverage and both deterministic validators already pass.
2. Dispatch a fresh, narrow **finisher** per unfinished paper, in parallel. Its scope is browser QA, paper-local fixes, rerunning affected gates, atomic promotion, final run-log completion, and public readback. It must not modify the shared skill or retranslate accepted patches.
3. Give the finisher exact staging, asset, log, and intended formal paths. Require anchored checks for representative figures/tables/references and the latest appendix or latest substantive section when no appendix exists.
4. If a finisher again returns with one missing administrative artifact—typically a consolidated run-log or independent HTTP-body hash—complete that deterministic closure in the supervising session instead of launching a third full paper run.
5. Before delivery, perform one cross-paper readback pass over every formal route: HTTP 200, non-empty body, local/public byte count, local/public SHA-256 equality, and expected content type.
6. Deliver links only after every paper is formally published. Clearly identify reused current-version translations versus newly built pages.

This recovery pattern preserves expensive section-agent work while giving publication a fresh execution budget. It also prevents the misleading state where all translations are complete but the user receives no usable links.

## Evidence-closure contract

Each published paper must finish with a concrete consolidated run-log. If an owner produced scattered validator/browser/promotion logs but omitted the consolidated file, synthesize it from those verified artifacts and include:

- source identity and exact version;
- translation method and exact node coverage;
- asset decisions and vector/raster counts;
- layout/component validator results;
- browser image, fragment, table-scroll, overflow, console/network, and anchored-visual results;
- atomic promotion method;
- formal path, public URL, byte count, SHA-256, and public-body hash equality;
- provenance paths to detailed logs and any retries.

Do not claim “fully complete” while this evidence closure is missing. Conversely, do not rerun translation merely to create the missing summary file.

## Session example (2026-07-13)

Two Class A papers were delegated in parallel. At the user's 20-minute status check:

- WebArena already had 864/864 translated nodes, canonical-layout PASS, semantic QA PASS, browser QA PASS, and a complete staging file.
- UniClawBench already had 480/480 translated nodes, canonical-layout PASS, semantic QA PASS, and a complete staging file; only final browser/promotion work remained.

The correct recovery was to inspect those artifacts, report exact progress, run the remaining validators and browser probes in the main session, promote both pages, compare hashes, and open the final routes—rather than continue waiting for the batch completion notification.
