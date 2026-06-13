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
BRANCH_RE = re.compile(r"^\s*(b(?:\.[a-z]+)?|br|blr|ret|cbz|cbnz|tbz|tbnz)\b", re.IGNORECASE)
LOAD_STORE_RE = re.compile(r"^\s*(?:ld[0-9a-z]*|st[0-9a-z]*)\b", re.IGNORECASE)
REGISTER_OFFSET_RE = re.compile(r"\[[^\]]*,\s*[wx](?:[0-9]|[12][0-9]|30)\b[^\]]*\]")
SECRET_WORD_RE = re.compile(r"\b(secret|priv|private|sk|key|coeff|coef|poly|challenge|nonce)\b", re.IGNORECASE)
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
        in_region = False
        region_start_line = None
        region_has_live_in = False
        region_has_live_out = False
        region_has_range = False
        region_has_reserved = False
        for lineno, line in enumerate(lines, 1):
            label = LABEL_RE.match(line)
            if label and "slothy_start" in label.group(1):
                in_region = True
                region_start_line = lineno
                region_has_live_in = False
                region_has_live_out = False
                region_has_range = False
                region_has_reserved = False
                continue
            if label and "slothy_end" in label.group(1):
                if in_region:
                    if not region_has_live_in:
                        print(f"{path}:{region_start_line}: warning[SYM006]: Slothy region has no live-in comment.")
                        total += 1
                    if not region_has_live_out:
                        print(f"{path}:{region_start_line}: warning[SYM007]: Slothy region has no live-out comment.")
                        total += 1
                    if not region_has_range:
                        print(f"{path}:{region_start_line}: warning[SYM008]: Slothy region has no coefficient range comment.")
                        total += 1
                    if not region_has_reserved:
                        print(f"{path}:{region_start_line}: warning[SYM009]: Slothy region has no reserved physical register comment.")
                        total += 1
                in_region = False
                region_start_line = None
                continue

            lower_line = line.lower()
            if in_region:
                if "live-in" in lower_line or "live in" in lower_line:
                    region_has_live_in = True
                if "live-out" in lower_line or "live out" in lower_line:
                    region_has_live_out = True
                if "range" in lower_line or "coefficient bounds" in lower_line or "bounds before" in lower_line:
                    region_has_range = True
                if "reserved" in lower_line and ("reg" in lower_line or "physical" in lower_line):
                    region_has_reserved = True

            code = strip_comment(line)
            if in_region and BRANCH_RE.search(code):
                mnemonic = BRANCH_RE.search(code).group(1).lower()
                if mnemonic != "ret":
                    print(f"{path}:{lineno}: warning[SYM010]: branch-like instruction inside Slothy region; verify it is public and supported.")
                    total += 1
                else:
                    print(f"{path}:{lineno}: warning[SYM011]: ret inside Slothy region; keep ABI scaffolding outside the optimized region unless intentional.")
                    total += 1
            if in_region and LOAD_STORE_RE.search(code):
                if REGISTER_OFFSET_RE.search(code):
                    print(f"{path}:{lineno}: warning[SYM012]: register-indexed load/store inside Slothy region; verify address is public and memory contract allows it.")
                    total += 1
                if SECRET_WORD_RE.search(line) and "[" in code and "]" in code:
                    print(f"{path}:{lineno}: warning[SYM013]: secret/coefficient-looking memory access; verify no secret-dependent address.")
                    total += 1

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
