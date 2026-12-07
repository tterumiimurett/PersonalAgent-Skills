# DOM-node JSON translation checklist

Use this when visible prose is split across DOM text nodes or table spans.

## Before translating

- Read the entire chunk; if a read is truncated, fetch the remainder before writing.
- Read the embedded glossary and any repository-level glossary/rules.
- Capture the exact ID list and count.
- Inspect neighboring nodes for words split by emphasis or styling (`E` + `asy`, citation boundaries, inline math).
- Identify literal Unicode edge whitespace with `repr`-style inspection when needed.

## During translation

- Keep one output entry per source ID, in source order.
- Preserve each node's leading and trailing whitespace exactly.
- Keep protected literals in the same node when possible.
- Translate ordinary prose and table labels; do not translate data codes or protected abbreviations.
- Do not use explanatory parentheticals unless the source contains them.
- When Chinese grammar conflicts with a node boundary, prefer a faithful local construction over moving facts or qualifiers into another node.

## Mechanical validation

1. Parse source and output as UTF-8 JSON.
2. Check required top-level keys and metadata.
3. Compare source and output ID arrays for exact equality.
4. Check ID uniqueness and per-entry field names.
5. Compare Unicode leading/trailing whitespace for every node.
6. Compare counts of protected terms that occur in the source.
7. Scan numeric expressions, ranges, units, URLs, and formulas for losses.
8. Confirm first/last IDs and timestamps.

## Semantic review

Reconstruct adjacent text runs and inspect:

- citation boundaries;
- split words and styled initials;
- list conjunctions;
- table captions and footnotes;
- qualifiers such as “only,” “respectively,” and causal clauses;
- model-name capitalization;
- terminology consistency.

A token-preservation scan is a diagnostic. Hyphenated ordinary words such as `multi-round` may correctly become Chinese; only glossary-protected literals are hard requirements.