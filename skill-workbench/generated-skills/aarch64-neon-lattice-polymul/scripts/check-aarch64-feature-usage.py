#!/usr/bin/env python3
"""Warn about optional or out-of-scope AArch64 feature usage.

This checker is conservative. It emits warnings only and never rewrites code.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SOURCE_SUFFIXES = {".c", ".h", ".cc", ".cpp", ".s", ".S", ".inc"}

FEATURE_PATTERNS = [
    (
        "FEAT001",
        "SVE/SVE2",
        re.compile(r"\b(arm_sve\.h|svbool_t|svint|svuint|sv[a-zA-Z0-9_]*|__ARM_FEATURE_SVE|SVE2?)\b"),
        "out of scope for Neon-only guidance unless explicitly requested.",
    ),
    (
        "FEAT002",
        "SME",
        re.compile(r"\b(SME|__ARM_FEATURE_SME|__arm_streaming|__arm_inout|za[0-9]?\b|smstart|smstop)\b"),
        "out of scope for Neon-only guidance unless explicitly requested.",
    ),
    (
        "FEAT003",
        "Crypto/PMULL",
        re.compile(r"\b(pmull|pmull2|poly64|poly128|vmull_p|aes[deimc]*|sha1|sha256|__ARM_FEATURE_CRYPTO)\b", re.IGNORECASE),
        "optional feature; gate it and prove the instruction semantics match the coefficient domain.",
    ),
    (
        "FEAT004",
        "Dot product",
        re.compile(r"\b(sdot|udot|usdot|__ARM_FEATURE_DOTPROD)\b"),
        "optional feature; provide a baseline Neon path or explicit build requirement.",
    ),
    (
        "FEAT005",
        "Matrix/BF16/FP16",
        re.compile(r"\b(ummla|smmla|usmmla|bfdot|bfmmla|fmlal|__ARM_FEATURE_MATMUL_INT8|__ARM_FEATURE_BF16|__ARM_FEATURE_FP16)\b"),
        "optional/non-core feature; avoid unless explicitly required and validated.",
    ),
    (
        "FEAT006",
        "CRC",
        re.compile(r"\b(crc32|__ARM_FEATURE_CRC32)\b", re.IGNORECASE),
        "optional feature; should not be needed for polynomial multiplication kernels.",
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
    parser = argparse.ArgumentParser(description="Emit warnings for AArch64 optional feature usage.")
    parser.add_argument("paths", nargs="+", help="Source files or directories to scan.")
    args = parser.parse_args()

    count = 0
    for path in iter_files(args.paths):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError as exc:
            print(f"{path}: warning[FEAT000]: could not read file: {exc}")
            count += 1
            continue
        for lineno, line in enumerate(lines, 1):
            for code, feature, pattern, message in FEATURE_PATTERNS:
                if pattern.search(line):
                    print(f"{path}:{lineno}: warning[{code}]: {feature}: {message}")
                    count += 1
    if count == 0:
        print("check-aarch64-feature-usage: no warnings emitted")
    else:
        print(f"check-aarch64-feature-usage: emitted {count} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
