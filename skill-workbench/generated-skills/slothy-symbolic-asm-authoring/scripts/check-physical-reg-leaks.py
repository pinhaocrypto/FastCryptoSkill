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
GPR_RE = re.compile(r"\b[wx](?:[0-9]|[12][0-9]|30)\b")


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
    parser.add_argument("--allow-reg", action="append", default=[], help="Physical register allowed inside regions. May be repeated, e.g. --allow-reg x0 --allow-reg x1.")
    parser.add_argument("--allow-frame-regs", action="store_true", help="Allow x29/w29 and x30/w30 for frame/link-register scaffolding.")
    args = parser.parse_args()
    allowed = {r.lower() for r in args.allow_reg}
    allowed.update({"x0", "w0", "x1", "w1", "x2", "w2", "x3", "w3", "x4", "w4", "x5", "w5", "x6", "w6", "x7", "w7", "sp"})
    if args.allow_frame_regs:
        allowed.update({"x29", "w29", "x30", "w30"})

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
                reg = match.group(0).split(".", 1)[0].lower()
                if reg not in allowed:
                    print(f"{path}:{lineno}: warning[PHYS001]: physical vector register '{match.group(0)}' inside Slothy region; use symbolic Q<name>/V<name> unless explicitly reserved.")
                    total += 1
            for match in GPR_RE.finditer(code):
                reg = match.group(0).lower()
                if reg not in allowed:
                    print(f"{path}:{lineno}: warning[PHYS002]: physical GPR '{match.group(0)}' inside region; verify ABI input/output or pass --allow-reg if explicitly reserved.")
                    total += 1

    if total == 0:
        print("check-physical-reg-leaks: no warnings emitted")
    else:
        print(f"check-physical-reg-leaks: emitted {total} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
