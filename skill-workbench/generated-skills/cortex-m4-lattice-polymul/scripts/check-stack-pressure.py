#!/usr/bin/env python3
"""Conservative stack-pressure warnings for Cortex-M4 C-like sources.

This checker estimates obvious local/static array declarations and simple
recursive calls. It emits warnings only and never rewrites code.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SOURCE_SUFFIXES = {".c", ".h", ".cc", ".cpp"}

TYPE_SIZES = {
    "int8_t": 1,
    "uint8_t": 1,
    "int16_t": 2,
    "uint16_t": 2,
    "int32_t": 4,
    "uint32_t": 4,
    "int64_t": 8,
    "uint64_t": 8,
    "int": 4,
    "unsigned": 4,
    "long": 4,
    "long long": 8,
}

ARRAY_RE = re.compile(
    r"\b(?P<type>u?int(?:8|16|32|64)_t|uint(?:8|16|32|64)_t|int|unsigned|long long|long)"
    r"\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*\[(?P<size>[^\]]+)\]"
)
FUNC_RE = re.compile(r"^\s*(?:static\s+)?(?:inline\s+)?[A-Za-z_][A-Za-z0-9_\s\*]*\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*\([^;]*\)\s*\{")


def iter_files(paths: list[str]):
    for item in paths:
        path = Path(item)
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file() and child.suffix in SOURCE_SUFFIXES:
                    yield child
        elif path.is_file():
            yield path


def parse_size(expr: str) -> int | None:
    expr = expr.strip()
    if re.fullmatch(r"[0-9]+", expr):
        return int(expr)
    return None


def warn_arrays(path: Path, lines: list[str], threshold: int) -> int:
    count = 0
    for lineno, line in enumerate(lines, 1):
        if "static const" in line or line.lstrip().startswith("const "):
            continue
        for match in ARRAY_RE.finditer(line):
            type_name = match.group("type")
            elem_size = TYPE_SIZES.get(type_name, 4)
            size_expr = match.group("size")
            count_expr = parse_size(size_expr)
            if count_expr is None:
                print(f"{path}:{lineno}: warning[STACK001]: variable-length or symbolic array '{match.group('name')}[{size_expr}]'; bound stack/scratch explicitly.")
                count += 1
                continue
            bytes_used = elem_size * count_expr
            if bytes_used >= threshold:
                print(f"{path}:{lineno}: warning[STACK002]: array '{match.group('name')}' is about {bytes_used} bytes; consider caller scratch or stack budget.")
                count += 1
    return count


def warn_simple_recursion(path: Path, lines: list[str]) -> int:
    count = 0
    current = None
    depth = 0
    for lineno, line in enumerate(lines, 1):
        if current is None:
            match = FUNC_RE.match(line)
            if match:
                current = match.group("name")
                depth = line.count("{") - line.count("}")
            continue
        depth += line.count("{") - line.count("}")
        if re.search(rf"\b{re.escape(current)}\s*\(", line):
            print(f"{path}:{lineno}: warning[STACK003]: possible recursive call to '{current}'; bound recursion depth and stack use.")
            count += 1
        if depth <= 0:
            current = None
            depth = 0
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Emit conservative Cortex-M4 stack-pressure warnings.")
    parser.add_argument("--threshold", type=int, default=512, help="Warn on arrays at or above this many bytes. Default: 512.")
    parser.add_argument("paths", nargs="+", help="Source files or directories to scan.")
    args = parser.parse_args()

    total = 0
    for path in iter_files(args.paths):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError as exc:
            print(f"{path}: warning[STACK000]: could not read file: {exc}")
            total += 1
            continue
        total += warn_arrays(path, lines, args.threshold)
        total += warn_simple_recursion(path, lines)
    if total == 0:
        print("check-stack-pressure: no warnings emitted")
    else:
        print(f"check-stack-pressure: emitted {total} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
