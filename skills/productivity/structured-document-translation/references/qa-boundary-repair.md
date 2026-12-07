# Independent QA for Misaligned Fragmented Chunks

Use this recipe when a segmented translation has exact counts/IDs but numbers, formulas, Figure references, or sentence fragments appear on neighboring nodes.

## Procedure

1. Parse source and output JSON and assert exact `node_id` order before judging prose. A passing count does not prove semantic alignment.
2. Build a small indexed window around the first suspicious node. Compare source text, output text, numeric literals, protected terms, and dangling punctuation in rendered order.
3. Do not apply a blind tail shift. Fragmented chunks can contain multiple local omissions, merges, or split translations; a global offset may fix one window while corrupting another.
4. Rebuild the affected range from an explicit source-ID mapping. For each node, assign only the lexical material belonging to that source node. Preserve dangling boundaries such as `top-` / `个概念`, `Figure` / caption text, and formula fragments.
5. Treat a merged final entry as two separate repairs: restore the first node's lexical fragment and put all numeric/protected content belonging to the following node back there. This is especially important for percentages, layer ranges, Figure numbers, and arithmetic values.
6. Re-run the full structural validator after every manual patch. Numeric multiset/order failures must be fixed at the node boundary, not suppressed by changing or duplicating numbers.
7. Review late chunks node-by-node, not only representative samples, when they contain long captions, quoted grading prompts, or many claims. Check capitalization of protected terms such as `Token` in addition to meaning.

## Useful diagnostics

```bash
python3 scripts/verify_node_translation_json.py SOURCE.json OUTPUT.json
```

When the validator reports a numeric mismatch, print a narrow source/output window around the first mismatch and inspect the concatenated rendered run. A common repair pattern is that a translation list has one or two missing fragments early in a run and later combines a prefix with the final sentence; repair both ends explicitly rather than padding or truncating entries.
