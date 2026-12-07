# Leaf-agent fallback and handoff hardening

Use this when the native `delegate_task` tool is unavailable but a full-paper translation still requires section-level leaf agents.

## Fallback hierarchy

1. Prefer native `delegate_task` with `role="leaf"`.
2. If it is not exposed, spawn isolated one-shot Hermes processes with `hermes chat -q`, restricted to the `file,terminal` toolsets and given a leaf-only prompt.
3. External coding CLIs may be tried only when already authenticated; do not spend the publication budget repeatedly retrying a stale standalone OAuth session. Hermes subprocesses can use Hermes-managed provider credentials and preserve the required independent-agent boundary.

Example shape:

```bash
hermes chat -Q --yolo \
  -q "Read /absolute/path/chunk-S3.json ... write /absolute/path/patch-S3.json ..." \
  -t file,terminal --max-turns 10 --source paper-translation-leaf
```

Run independent leaf processes concurrently, but capture each process's start time, end time, duration, exit code, stdout/stderr log, and expected output path.

## Absolute-path contract

Subprocess agents may inherit a different effective file-tool root even when the parent process sets a shell `cwd`. Every leaf prompt must therefore name absolute input and output paths. This is especially important for the assets agent: relative paths can cause a correct audit to be written under the public asset tree instead of the orchestrator workspace.

After each leaf exits, verify the exact requested output path exists. An exit code of zero or a prose claim such as “completed” is not a handoff.

## Chunk-size recovery

Large Appendix/result chunks can fail late at transport or output time even when ordinary sections succeed. Recovery procedure:

1. Keep the failed original chunk immutable for provenance.
2. Split it deterministically into smaller contiguous node ranges; do not repartition by free-form prose.
3. Give each retry a new `section_id` and output filename.
4. Dispatch the retry chunks independently.
5. Validate each patch as strict UTF-8 JSON with exact input/output `node_id` set equality, no duplicates, no extras, and no empty values.
6. Integrate the successful retry patches in original node order and record the failed attempt plus retry timings in the run log.

Treat character count only as a scheduling heuristic. Node fragmentation, table cells, formulas, and required JSON output size also affect reliability. When a roughly 17k–22k-character chunk fails while smaller chunks succeed, split to two or three contiguous units rather than repeatedly sending the same payload.

## Publication-budget guard

Before dispatch, reserve a non-negotiable finalization budget for:

- fresh staging rebuild;
- strict patch validation and coverage calculation;
- both Class A validators on the same artifact;
- browser QA, including anchored late-section inspection;
- atomic staging-to-final promotion;
- final local and public HTTP checks;
- promoted-file readback and SHA-256;
- concrete consolidated run-log update.

If a platform tool-call ceiling is approaching, stop optional diagnostics and execute this sequence. Never let a successful translation batch consume the calls needed to publish.