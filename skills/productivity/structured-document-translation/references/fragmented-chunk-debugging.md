# Fragmented chunk debugging

Use this when a large translation chunk is stored as many short text nodes and a validator reports a shifted number, protected term, or whitespace mismatch.

1. Parse the source and output JSON and compare the ordered `node_id` lists. Confirm count, order, and uniqueness before reviewing prose.
2. Print a small window of adjacent source/output nodes around the failing ID. Validators often identify the first node where a clause or literal crossed a boundary, not the node where the semantic error began.
3. Restore one-to-one boundaries. A source node containing a number must retain that number in its corresponding output node; punctuation-only fragments and citation/link fragments must remain separate even when Chinese syntax would be smoother if merged.
4. Prefer an explicit `node_id`-keyed output mapping over a manually counted translation list. If a list is used temporarily, assert `len(source)==len(translations)` and `list(output)==source_ids` before writing.
5. After a manual patch, validate the final output file directly. Do not rerun a generator that would overwrite the corrected artifact unless the generator itself has been fixed first.

Useful diagnostic pattern:

```python
for i, node in enumerate(source["nodes"]):
    if node["node_id"] in suspect_ids:
        print(i, node["node_id"], repr(node["text"]), repr(output["translations"].get(node["node_id"])))
```

The durable lesson is boundary fidelity: grammatical Chinese is secondary to preserving each source node's exact structural contract.