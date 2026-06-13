#!/usr/bin/env python3
"""Conservative static warnings for AArch64 Neon polynomial kernels.

This checker emits warnings only. It does not rewrite code and it exits with
status 0 even when warnings are found.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SOURCE_SUFFIXES = {".c", ".h", ".cc", ".cpp", ".s", ".S", ".inc"}

PATTERNS = [
    (
        "NEON001",
        re.compile(r"\b(arm_sve\.h|svbool_t|svint|svuint|sv[a-zA-Z0-9_]*|SVE2?|SME|__ARM_FEATURE_SVE)\b"),
        "SVE/SVE2/SME token in a Neon-only target; keep scalable/tile extensions out unless explicitly requested.",
    ),
    (
        "NEON002",
        re.compile(r"\b(vtbl|vtbx|vqtbl|vqtbx|tbl|tbx)[a-zA-Z0-9_]*\b"),
        "table/permutation instruction; confirm indices are public and coefficient index mapping is documented.",
    ),
    (
        "NEON003",
        re.compile(r"\b(vzip|vuzp|vtrn|vrev|vext|zip1|zip2|uzp1|uzp2|trn1|trn2|ext)[a-zA-Z0-9_]*\b"),
        "cross-lane or transpose operation; include shuffle cost and tagged-index validation.",
    ),
    (
        "NEON004",
        re.compile(r"\b(vget_lane|vgetq_lane|vset_lane|vsetq_lane|dup\s+v|ins\s+v)[a-zA-Z0-9_.,\s]*"),
        "lane extract/insert/broadcast; check it is not secret-dependent or in a costly inner loop.",
    ),
    (
        "NEON005",
        re.compile(r"\b(vmovn|vqmovn|vshrn|vqshrn|sqxtn|uqxtn|xtn|shrn)[a-zA-Z0-9_]*\b"),
        "narrowing operation; attach a range proof for every narrowed lane.",
    ),
    (
        "NEON006",
        re.compile(r"\b(vqrdmulh|vqdmulh|sqrdmulh|sqdmulh|sqr?dmulh)[a-zA-Z0-9_]*\b"),
        "rounding/high multiply pattern; prove signedness, rounding, and modulus-specific reduction bounds.",
    ),
]


def iter_files(paths: list[str]):
    for item in paths:
        path = Path(item)
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and child.suffix in SOURCE_SUFFIXES:
                    yield child
        elif path.is_file():
            yield path


def main() -> int:
    parser = argparse.ArgumentParser(description="Emit conservative warnings for AArch64 Neon source patterns.")
    parser.add_argument("paths", nargs="+", help="Source files or directories to scan.")
    args = parser.parse_args()

    count = 0
    for path in iter_files(args.paths):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError as exc:
            print(f"{path}: warning[NEON000]: could not read file: {exc}")
            count += 1
            continue
        for lineno, line in enumerate(lines, 1):
            for code, pattern, message in PATTERNS:
                if pattern.search(line):
                    print(f"{path}:{lineno}: warning[{code}]: {message}")
                    count += 1
    if count == 0:
        print("check-neon-patterns: no warnings emitted")
    else:
        print(f"check-neon-patterns: emitted {count} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
