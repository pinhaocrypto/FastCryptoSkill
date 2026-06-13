#!/usr/bin/env python3
"""Conservative static warnings for Cortex-M4 polynomial kernels.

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
        "M4001",
        re.compile(r"\b(arm_neon\.h|int[0-9]+x[0-9]+_t|uint[0-9]+x[0-9]+_t|vaddq|vsubq|vmulq|vld1q|vst1q|__aarch64__)\b"),
        "AArch64 Neon-looking code in a Cortex-M4 target; do not import Neon lane-layout rules.",
    ),
    (
        "M4002",
        re.compile(r"\b(malloc|calloc|realloc|free|alloca)\s*\("),
        "dynamic allocation or alloca; embedded kernels should use explicit scratch or fixed storage.",
    ),
    (
        "M4003",
        re.compile(r"\b(uint64_t|int64_t|unsigned long long|long long)\b"),
        "64-bit arithmetic/storage; prove it is required and include it in the M4 cost model.",
    ),
    (
        "M4004",
        re.compile(r"[^/%]%[^=%]"),
        "modulo operator; check whether this compiles to expensive division and whether reduction should be explicit.",
    ),
    (
        "M4005",
        re.compile(r"\b(float|double)\b"),
        "floating-point type in integer polynomial arithmetic; confirm this is intentional and portable.",
    ),
    (
        "M4006",
        re.compile(r"\bmemcpy\s*\([^;]*(secret|sk|priv|key)", re.IGNORECASE),
        "secret-looking buffer copy; confirm length and addresses are public and cleanup policy is satisfied.",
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
    parser = argparse.ArgumentParser(description="Emit conservative warnings for Cortex-M4 source patterns.")
    parser.add_argument("paths", nargs="+", help="Source files or directories to scan.")
    args = parser.parse_args()

    count = 0
    for path in iter_files(args.paths):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError as exc:
            print(f"{path}: warning[M4000]: could not read file: {exc}")
            count += 1
            continue
        for lineno, line in enumerate(lines, 1):
            for code, pattern, message in PATTERNS:
                if pattern.search(line):
                    print(f"{path}:{lineno}: warning[{code}]: {message}")
                    count += 1
    if count == 0:
        print("check-m4-patterns: no warnings emitted")
    else:
        print(f"check-m4-patterns: emitted {count} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
