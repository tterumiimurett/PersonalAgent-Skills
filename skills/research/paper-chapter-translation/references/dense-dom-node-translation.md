# Dense DOM-node translation chunks

Use this procedure when translating a pre-extracted JSON chunk whose contract is `node_id -> translated_text`, especially dense experimental-results sections.

## Workflow

1. Read the chunk and its embedded/shared glossary before translating.
2. Determine the exact output schema from an existing sibling translation artifact when available. A common contract is:

```json
{
  "chunk_id": "C6_experiment_results",
  "translations": {
    "n0241": "译文"
  },
  "translator_notes": []
}
```

Do not guess between an object map and an array if a sibling artifact can establish the contract.
3. Translate every node independently but read adjacent nodes as one DOM sentence. Inline references, citations, equations, or links may sit between two extracted text nodes.
4. Preserve node order, IDs, leading/trailing whitespace (including NBSP), embedded newlines, numbers, units, abbreviations, model/dataset/benchmark names, URLs, and protected terms.
5. Keep experiment-result language evidentially calibrated: preserve distinctions such as “suggesting”, “possibly”, “likely”, “appears tied to”, relative versus absolute change, and metric direction. Do not add causal interpretation.
6. Write strict UTF-8 JSON, then run deterministic validation before reporting completion.

## Inline-reference punctuation

Inspect the source DOM around nodes that end with text such as `Table `, `Fig. `, or `see `. The citation/link itself may be excluded from the translation node, while punctuation remains outside or in the following node.

Translate around that boundary so the rendered Chinese remains grammatical without moving or swallowing the reference. For example, if the source DOM is:

```html
... IDs 5-7 from table <a>2</a>.
```

prefer a node translation ending with:

```text
……即 ID 5-7，详见表 
```

This renders naturally as `……即 ID 5-7，详见表 2。`. Avoid opening unmatched Chinese parentheses before an excluded reference.

## Deterministic validation

Validate at least:

- JSON parses as UTF-8;
- top-level keys match the established schema;
- `chunk_id` matches the source;
- translation keys exactly equal source node IDs in source order;
- every ID appears once, with no missing/extra IDs;
- source and translation have identical leading/trailing whitespace sequences;
- every protected term present in a source node remains present in its translation;
- every numeric literal remains present;
- `translator_notes` follows the expected type (usually an array).

A compact Python validator can compare the ordered ID lists and use `^\s*` / `\s*$` to catch ordinary spaces, newlines, and NBSP. Numeric/protected-term checks are necessary but not sufficient; manually review dense result prose for directionality, hedging, metric attribution, and cross-node continuity.

## Pitfalls

- Translating each node without adjacent DOM context, producing broken text around citations.
- Preserving visible text but losing an NBSP at a node boundary.
- Returning the right translations in the wrong JSON shape.
- “Improving” the paper by replacing cautious association with confident causality.
- Reporting completion after writing JSON but before checking exact ID coverage and parseability.
