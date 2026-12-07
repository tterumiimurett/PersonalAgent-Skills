#!/usr/bin/env python3
"""Validate a node-for-node structured JSON translation.

Supported output shapes (auto-detected):
  {"translations": {"n0001": "译文", ...}}
  {"translations": [{"node_id": "n0001", "text": "译文"}, ...]}

The source defaults to:
  {"nodes": [{"node_id": "n0001", "text": "..."}],
   "glossary": {"protected": [...]}}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def edge_ws(value: str) -> tuple[str, str]:
    return (
        re.match(r"^\s*", value).group(),
        re.search(r"\s*$", value).group(),
    )


def load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"top-level JSON must be an object: {path}")
    return value


def output_pairs(
    raw: Any, id_field: str, text_field: str
) -> tuple[list[tuple[str, str]], list[str]]:
    errors: list[str] = []
    pairs: list[tuple[str, str]] = []

    if isinstance(raw, dict):
        for node_id, value in raw.items():
            if isinstance(value, str):
                text = value
            elif isinstance(value, dict) and isinstance(value.get(text_field), str):
                text = value[text_field]
            else:
                errors.append(
                    f"translation {node_id!r} must be a string or contain "
                    f"string field {text_field!r}"
                )
                continue
            pairs.append((node_id, text))
        return pairs, errors

    if isinstance(raw, list):
        for index, value in enumerate(raw):
            if not isinstance(value, dict):
                errors.append(f"translation entry {index} is not an object")
                continue
            node_id = value.get(id_field)
            text = value.get(text_field)
            if not isinstance(node_id, str) or not isinstance(text, str):
                errors.append(
                    f"translation entry {index} requires string fields "
                    f"{id_field!r} and {text_field!r}"
                )
                continue
            pairs.append((node_id, text))
        return pairs, errors

    return [], ["translations must be either an ordered object or a list"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source-list", default="nodes")
    parser.add_argument("--output-list", default="translations")
    parser.add_argument("--id-field", default="node_id")
    parser.add_argument("--source-text-field", default="text")
    parser.add_argument("--output-text-field", default="text")
    parser.add_argument(
        "--require-number-order",
        action="store_true",
        help="require numeric literals to occur in source order within every node",
    )
    args = parser.parse_args()

    source = load(args.source)
    output = load(args.output)
    source_nodes = source[args.source_list]
    raw_output = output[args.output_list]
    pairs, errors = output_pairs(
        raw_output, args.id_field, args.output_text_field
    )

    if not isinstance(source_nodes, list):
        errors.append(f"source field {args.source_list!r} must be a list")
        source_nodes = []

    source_ids = [node[args.id_field] for node in source_nodes]
    output_ids = [node_id for node_id, _ in pairs]
    output_text_by_id = dict(pairs)

    if source_ids != output_ids:
        errors.append("node IDs are missing, extra, or reordered")
    duplicates = [key for key, count in Counter(output_ids).items() if count > 1]
    if duplicates:
        errors.append(f"duplicate node IDs: {duplicates}")

    number_pattern = re.compile(r"\d+(?:\.\d+)?")
    protected = source.get("glossary", {}).get("protected", [])

    for src in source_nodes:
        node_id = src[args.id_field]
        src_text = src[args.source_text_field]
        dst_text = output_text_by_id.get(node_id)
        if not isinstance(dst_text, str):
            continue

        src_ws = edge_ws(src_text)
        dst_ws = edge_ws(dst_text)
        if src_ws != dst_ws:
            errors.append(
                f"edge whitespace mismatch {node_id}: {src_ws!r} != {dst_ws!r}"
            )

        src_numbers = number_pattern.findall(src_text)
        dst_numbers = number_pattern.findall(dst_text)
        if args.require_number_order:
            if src_numbers != dst_numbers:
                errors.append(
                    f"numeric literal order mismatch {node_id}: "
                    f"{src_numbers!r} != {dst_numbers!r}"
                )
        else:
            src_number_counts = Counter(src_numbers)
            dst_number_counts = Counter(dst_numbers)
            if src_number_counts != dst_number_counts:
                errors.append(
                    f"numeric literals changed {node_id}: "
                    f"{src_number_counts!r} != {dst_number_counts!r}"
                )

        for term in protected:
            expected = src_text.count(term)
            actual = dst_text.count(term)
            if expected != actual:
                errors.append(
                    f"protected-term count mismatch {node_id}, {term!r}: "
                    f"{actual} != {expected}"
                )

    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        return 1

    shape = "mapping" if isinstance(raw_output, dict) else "list"
    print(
        f"PASS: {len(pairs)} nodes ({shape} shape); exact ID order; unique IDs; "
        "edge whitespace, protected-term counts, and numeric literals preserved"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
