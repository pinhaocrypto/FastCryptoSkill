#!/usr/bin/env python3
"""Conservative static warnings for Slothy symbolic assembly.

This checker emits warnings only. It does not rewrite code and exits with
status 0 even when warnings are emitted.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SOURCE_SUFFIXES = {".s", ".S", ".asm", ".inc"}
SYMBOLIC_RE = re.compile(r"\b(?:Q|V|D|S|H|B|X|W)?<([A-Za-z_][A-Za-z0-9_]*)>")
ANGLE_RE = re.compile(r"<[^>]*>")
LABEL_RE = re.compile(r"^\s*([A-Za-z_.$][A-Za-z0-9_.$]*):")
INSTR_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_.]*)\b")
LIKELY_DEF_MNEMONICS = {
    "ldr", "ld1", "ld2", "ld3", "ld4",
    "add", "sub", "mul", "mla", "mls", "smull", "umull",
    "sqrdmulh", "sqdmulh", "sqrshrn", "shrn", "xtn",
    "and", "orr", "eor", "bic", "movi", "dup", "ext",
    "zip1", "zip2", "uzp1", "uzp2", "trn1", "trn2",
}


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


def is_instruction(line: str) -> bool:
    stripped = strip_comment(line).strip()
    if not stripped or stripped.startswith(".") or stripped.endswith(":"):
        return False
    return bool(INSTR_RE.match(stripped))


def main() -> int:
    parser = argparse.ArgumentParser(description="Emit warnings for Slothy symbolic assembly style.")
    parser.add_argument("paths", nargs="+", help="Assembly files or directories to scan.")
    args = parser.parse_args()

    total = 0
    for path in iter_files(args.paths):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError as exc:
            print(f"{path}: warning[SYM000]: could not read file: {exc}")
            total += 1
            continue

        start_count = sum(1 for line in lines if "slothy_start" in line and LABEL_RE.match(line))
        end_count = sum(1 for line in lines if "slothy_end" in line and LABEL_RE.match(line))
        if start_count == 0 or end_count == 0:
            print(f"{path}: warning[SYM001]: no Slothy start/end label pair found.")
            total += 1
        elif start_count != end_count:
            print(f"{path}: warning[SYM002]: Slothy start/end label count mismatch: {start_count} start, {end_count} end.")
            total += 1

        defined: set[str] = set()
        for lineno, line in enumerate(lines, 1):
            code = strip_comment(line)
            for angle in ANGLE_RE.findall(code):
                if not SYMBOLIC_RE.fullmatch(angle):
                    print(f"{path}:{lineno}: warning[SYM003]: unusual symbolic token '{angle}'. Use names like Q<a0> or V<a0>.8h.")
                    total += 1

            symbols = SYMBOLIC_RE.findall(code)
            if not symbols or not is_instruction(code):
                continue

            instr = INSTR_RE.match(code.strip())
            mnemonic = instr.group(1).lower() if instr else ""
            first_symbol = symbols[0]

            if mnemonic in LIKELY_DEF_MNEMONICS:
                for sym in symbols[1:]:
                    if sym not in defined:
                        print(f"{path}:{lineno}: warning[SYM004]: symbolic value '{sym}' may be used before a visible definition.")
                        total += 1
                defined.add(first_symbol)
            else:
                for sym in symbols:
                    if sym not in defined:
                        print(f"{path}:{lineno}: warning[SYM005]: symbolic value '{sym}' appears in an instruction this checker cannot classify; verify definition/use manually.")
                        total += 1

    if total == 0:
        print("check-symbolic-asm: no warnings emitted")
    else:
        print(f"check-symbolic-asm: emitted {total} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
