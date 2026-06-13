#!/usr/bin/env python3
"""Warn about physical registers in Slothy symbolic regions.

This checker emits warnings only. It does not rewrite code and exits with
status 0 even when warnings are emitted.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SOURCE_SUFFIXES = {".s", ".S", ".asm", ".inc"}
LABEL_RE = re.compile(r"^\s*([A-Za-z_.$][A-Za-z0-9_.$]*):")
VECTOR_RE = re.compile(r"\b[vq](?:[0-9]|[12][0-9]|3[01])(?:\.[0-9]+[bhsdq])?\b", re.IGNORECASE)
CALLEE_GPR_RE = re.compile(r"\bx(?:1[89]|2[0-8]|29|30)\b")


def iter_files(paths: list[str]):
    for item in paths:
        path = Path(item)
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and child.suffix in SOURCE_SUFFIXES:
                    yield child
        elif path.is_file():
            yield path


def strip_comment(line: str) -> str:
    return line.split("//", 1)[0].split("@", 1)[0]


def main() -> int:
    parser = argparse.ArgumentParser(description="Emit warnings for physical register use inside Slothy regions.")
    parser.add_argument("paths", nargs="+", help="Assembly files or directories to scan.")
    parser.add_argument("--allow-callee-gprs", action="store_true", help="Do not warn about x18-x30 usage.")
    args = parser.parse_args()

    total = 0
    for path in iter_files(args.paths):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError as exc:
            print(f"{path}: warning[PHYS000]: could not read file: {exc}")
            total += 1
            continue

        in_region = False
        for lineno, line in enumerate(lines, 1):
            label = LABEL_RE.match(line)
            if label and "slothy_start" in label.group(1):
                in_region = True
                continue
            if label and "slothy_end" in label.group(1):
                in_region = False
                continue
            if not in_region:
                continue

            code = strip_comment(line)
            for match in VECTOR_RE.finditer(code):
                print(f"{path}:{lineno}: warning[PHYS001]: physical vector register '{match.group(0)}' inside Slothy region; use symbolic Q<name>/V<name> unless explicitly reserved.")
                total += 1
            if not args.allow_callee_gprs:
                for match in CALLEE_GPR_RE.finditer(code):
                    print(f"{path}:{lineno}: warning[PHYS002]: callee-saved or platform-sensitive GPR '{match.group(0)}' inside region; verify ABI/reserved-register policy.")
                    total += 1

    if total == 0:
        print("check-physical-reg-leaks: no warnings emitted")
    else:
        print(f"check-physical-reg-leaks: emitted {total} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
