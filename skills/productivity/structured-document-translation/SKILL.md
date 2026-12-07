---
name: structured-document-translation
description: Faithfully translate structured document artifacts such as DOM-node JSON, segmented HTML text, subtitle-like spans, and table/caption nodes while preserving IDs, order, boundaries, whitespace, protected terms, numbers, and machine-readable schemas. Use when translation must be written back as JSON or another structure-preserving format rather than plain prose.
---

# Structured Document Translation

Translate document fragments without damaging the structure that downstream renderers, patchers, or validators depend on.

## Core principle

Treat the source as two coupled layers:

1. **Semantic content** — translate faithfully and technically, without added interpretation.
2. **Structural contract** — preserve node identity, ordering, boundaries, whitespace, punctuation context, and protected literals as required by the task.

A fluent paragraph is not a successful result if its JSON or DOM contract is broken.

## Workflow

### 1. Inspect the source and governing rules

Read the complete source artifact, including any continuation pages or truncated sections. Locate adjacent glossary, rules, schema, README, or prior output examples. Record:

- required top-level keys and their order, if fixed;
- source node field names and output translation field names;
- node count and exact `node_id` sequence;
- protected names, abbreviations, URLs, mathematical expressions, numbers, and units;
- whitespace and segmentation requirements;
- required timestamps and output path.

Do not infer an output schema from habit when a local example or rule file exists.

### 2. Translate node by node

Translate every source node exactly once and retain source order.

- Do not merge, split, omit, add, or reorder IDs.
- Prefer an explicit `node_id` → translation mapping or a keyed structure over a bare positional list. If using a positional list, assert its length against the source before writing output; a single omitted fragment silently shifts every later translation.
- Keep model names, dataset names, benchmark names, abbreviations, URLs, numeric values, units, and mathematical notation unchanged when rules require it.
- Preserve numeric literals exactly, including digits embedded in layer ranges, model/version names, ratios, percentages, and quoted outputs. Do not convert source number words such as “twenty” into digits when strict numeric checks are enabled; use Chinese number words instead.
- Preserve leading and trailing whitespace exactly, including NBSP and unusual Unicode spacing.
- Preserve empty nodes if present.
- Translate headings, captions, prose, and ordinary table labels; retain protected table abbreviations and data codes.
- Avoid moving protected tokens into neighboring nodes merely to improve Chinese word order.

### 3. Handle cross-node fragments deliberately

DOM styling often splits one visible word across spans, for example `E` + `asy`. Interactive or math-heavy documents may also omit formula/variable nodes from the translation payload while retaining the surrounding text nodes. Reconstruct adjacent nodes—and, when available, inspect the source DOM or source map—before translating.

For omitted inline math, write down the reconstructed rendered sequence (for example, `text node → λ → text node → L → text node`) before choosing Chinese phrasing. Parentheses, colons, or appositive phrasing can preserve the hidden variable order without moving content across node boundaries.

When a node ends mid-phrase because a citation, formula, figure number, or other inline node is omitted, preserve that dangling boundary exactly. Do not add a grammatical completion to the current translation or create a synthetic node for omitted content. Translate only the lexical material present in that source node; keep the following source node aligned to its own text. For long chunks, maintain an explicit source index → output entry alignment and, after any count mismatch, inspect the first semantic drift before changing later entries.

Preferred handling:

- preserve the original fragments when they are also data labels or table codes;
- translate the surrounding sentence around those fragments;
- keep each fragment in its original node;
- explain the retained fragments briefly in `translator_notes` when useful.

Do not duplicate a fragment, silently collapse nodes, or add parenthetical glosses that change rendered text.

### 4. Write strict UTF-8 output

Write only the requested structure. Avoid commentary outside the designated notes field. Use ISO-8601 timestamps when requested, obtaining the current time from a tool rather than guessing.

### 5. Validate before reporting completion

Always parse the written artifact and verify:

For large segmented chunks, build the output from an explicit `node_id`-keyed mapping or a source/output join, not an unverified positional list. If a generated intermediate is used, assert the count and exact ID sequence before writing. Before declaring success, perform a semantic alignment pass over every source/output pair (at minimum the first, middle, last, and every fragment around a mismatch), because a mapping can pass ID/count and protected-literal checks while still placing one node's translation on its neighbor. In particular, do not translate a sentence by combining adjacent nodes and then assign the combined prose to one node: each output entry may contain only the lexical material belonging to its source node, with minimal Chinese bridge wording only when needed to preserve a dangling fragment. When an offset is found, rebuild the affected range from explicit IDs; do not repair it by shifting the whole tail or padding/truncating entries. After any manual semantic or boundary patch, validate the final artifact directly; do not rerun an earlier generator that would overwrite the correction. If counts differ, stop and repair the source-to-output alignment; never make counts pass by truncating, padding, concatenating adjacent translations, or assigning a surplus/shortfall entry to the final node. A passing JSON parse or ID-count check is not sufficient when numeric/protected-literal checks fail: inspect the first mismatch in a small source/output window and rebuild from explicit IDs before proceeding. The concrete debugging recipe is in `references/fragmented-chunk-debugging.md`. For independent QA of already-produced subagent chunks—especially local numeric/formula boundary drift, merged tail fragments, and late-chunk review—use `references/qa-boundary-repair.md`.

When validation reports a protected literal or numeric value on the wrong node, inspect a small window of adjacent source/output nodes around the first mismatch and move the translated clause back to the exact source boundary. Do not merge, pad, truncate, or append content merely to make counts pass.

- Build the output from an explicit node-id-to-translation mapping or a one-to-one indexed pass over the source nodes. Never hand-maintain a free-standing translation list without checking its index against every source node; one omitted fragment can silently shift all later translations onto the wrong IDs.
- Do not repair validation failures by truncating, padding, or folding surplus translations into another node; likewise, never append missing numbers or protected terms to arbitrary nodes, replace terms with aliases, or otherwise make counts pass mechanically. Fix the node alignment and translation at the source of the mismatch. Fragmented prose, figure labels, and inline math must remain in their original node boundaries even when a sentence reads across nodes. If an offset is detected, inspect paired source/output entries around the first mismatch and rebuild from explicit IDs before writing the artifact.
- exact top-level schema;
- source/output node count equality;
- exact ID order equality;
- uniqueness of output IDs;
- entry-level schema;
- exact leading/trailing whitespace per node;
- preservation of numeric expressions and protected terms;
- first and last IDs;
- UTF-8 JSON validity;
- timestamp fields and output path.

Use `scripts/verify_node_translation_json.py` for the common JSON shapes. Invoke it with positional source and output paths:

```bash
python3 scripts/verify_node_translation_json.py SOURCE.json OUTPUT.json
```

It auto-detects both ordered `translations` mappings (`node_id` → translated string) and lists of translation objects. For the default list shape, each entry must use `node_id` plus `text`; pass `--output-text-field translation` only when the output intentionally uses `translation` instead of `text`. Confirm this against the validator or canonical template before writing, rather than assuming `translation` is accepted. Use `--require-number-order` when the contract requires literals to remain in source order. Adapt checks if field names differ. See `references/dom-json-checklist.md` for edge cases and review guidance.

After every manual semantic patch, rerun the complete validator. Punctuation or parenthetical restructuring can accidentally change a node's required leading or trailing whitespace even when the JSON remains valid. For chunks with dozens of nodes, also inspect the first and last few entries plus every validator-reported mismatch by ID; a passing count/ID check does not prove that clauses stayed on the correct fragmented node.

## Quality review

After mechanical validation, read reconstructed runs of adjacent nodes, especially around citations, inline spans, captions, and table labels. Confirm that:

- the concatenated Chinese is faithful and grammatical enough within structural constraints;
- content has not migrated to the wrong node;
- causal clauses and qualifications remain in their original logical order;
- terminology follows the glossary consistently;
- capitalization of protected proper names matches the governing glossary unless fidelity rules explicitly require preserving a source typo.

## Pitfalls

- **Whitespace-only output is not a safe translation of a nonempty source node.** If a source node has lexical content, do not translate it to an empty core merely to improve Chinese order across a hidden inline element. Besides losing meaning, concatenated leading/trailing whitespace can make edge-whitespace validation ambiguous. Use a minimal lexical bridge such as “矩阵” or restructure neighboring fragments without crossing node boundaries.
- **Hidden inline math must be reviewed in rendered order.** A mechanically valid set of fragments can produce nonsense such as placing `λ`, `L`, or a coefficient count in the wrong Chinese syntactic slot. Reconstruct each math-heavy sentence with placeholders after translation, then adjust with punctuation or apposition while preserving each node's edge whitespace.
- **Valid JSON is not sufficient.** Semantic omissions and ID reorderings can survive parsing.
- **Whitespace means Unicode whitespace.** A normal space and NBSP are not interchangeable.
- **Chinese reordering can violate node fidelity.** Prefer slightly less elegant phrasing over moving protected content across nodes.
- **Regex checks can over-report hyphenated ordinary English.** Treat the glossary as authoritative; use token scans as diagnostics, not blindly as translation rules.
- **Split words may be intentional styling.** Inspect neighboring nodes before translating a fragment in isolation.
- **Do not normalize model-name casing casually.** Follow the glossary and explicit fidelity requirements unless they explicitly require preserving the source spelling, including a source typo.
- **Sibling outputs are evidence, not authority.** In parallel translation jobs, neighboring files may use inconsistent schemas because they are still being produced or were generated by different workers. Prefer an explicit task contract or canonical template; if neither exists, inspect several completed siblings, choose the dominant validated shape, and record the assumption rather than copying the first file found.
- **Value preservation and order preservation are different checks.** A numeric multiset check catches loss or invention, while a per-node sequence check also catches clause reordering. Enable strict number-order validation only when required by the contract or when preserving logical order is important; do not mistake stylistic Chinese reordering for a changed value.

## Translation quality gate and provider failures

Structural validation is necessary but not sufficient. Before writing the final artifact, inspect representative beginning, middle, and end nodes for actual target-language prose. Do not use a substring-replacement dictionary as a translation substitute: it corrupts words, produces mixed-language text, and can silently damage technical meaning. If an external translation provider is rate-limited or over quota, stop and report the blocker, or switch to a genuinely capable translation model/provider; do not label a heuristic fallback as a completed faithful translation. A valid JSON file containing untranslated or mangled prose is not a successful deliverable.

When a provider imposes a per-request character limit, split long nodes at sentence or clause boundaries, preserve the original node boundary, retry with bounded backoff, and persist progress only if resumption is implemented safely. After translation, compare protected literals and inspect reconstructed adjacent runs for semantic omissions, not merely key counts.

## Completion report

Report the output path, translated node count, and concrete validation results. Do not claim completion until the saved artifact has been parsed, checked, and passed the target-language quality gate.