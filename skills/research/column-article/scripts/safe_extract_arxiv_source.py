#!/usr/bin/env python3
"""Safely extract an arXiv source tarball into a destination directory.
Rejects absolute paths and parent-directory traversal before extraction.
"""
from __future__ import annotations

import pathlib
import shutil
import sys
import tarfile


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: safe_extract_arxiv_source.py SOURCE_TAR_GZ DEST_DIR", file=sys.stderr)
        return 2
    src = pathlib.Path(sys.argv[1]).expanduser().resolve()
    dest = pathlib.Path(sys.argv[2]).expanduser().resolve()
    if not src.exists():
        raise SystemExit(f"source not found: {src}")
    with tarfile.open(src, "r:*") as tf:
        bad: list[str] = []
        for member in tf.getmembers():
            p = pathlib.PurePosixPath(member.name)
            if p.is_absolute() or ".." in p.parts:
                bad.append(member.name)
        if bad:
            raise SystemExit(f"unsafe archive paths: {bad[:10]}")
        # Validate the complete archive before replacing a prior extraction.
        # A rejected or malformed download must not destroy a known-good tree.
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True, exist_ok=True)
        tf.extractall(dest)
    print(f"extracted {src} -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
