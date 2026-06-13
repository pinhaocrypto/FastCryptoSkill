#!/bin/sh
# Conservative secret-independence grep checks for AArch64 Neon code.
# Emits warnings only. Does not rewrite code.

if [ "$#" -eq 0 ]; then
  echo "usage: sh scripts/check-secret-independent.sh <file-or-dir>..." >&2
  exit 0
fi

warn_count=0

scan_file() {
  file="$1"
  if [ ! -f "$file" ]; then
    return
  fi

  patterns='if[[:space:]]*\(.*(secret|priv|sk|key|coeff|coef|poly|a\[|b\[|f\[|g\[)
while[[:space:]]*\(.*(secret|priv|sk|key|coeff|coef|poly|a\[|b\[|f\[|g\[)
\?.*:
\[[^]]*(secret|priv|sk|key|coeff|coef)[^]]*\]
(table|twiddle|root|zetas?)[A-Za-z0-9_]*[[:space:]]*\[[^]]*(coeff|coef|secret|priv|sk|key)[^]]*\]'

  echo "$patterns" | while IFS= read -r pattern; do
    [ -z "$pattern" ] && continue
    grep -nE "$pattern" "$file" 2>/dev/null | while IFS= read -r line; do
      printf '%s:%s: warning[CT001]: review possible secret-dependent branch, select, or memory access\n' "$file" "$line"
    done
  done
}

scan_target() {
  target="$1"
  if [ -d "$target" ]; then
    find "$target" -type f \( -name '*.c' -o -name '*.h' -o -name '*.cc' -o -name '*.cpp' -o -name '*.s' -o -name '*.S' \) -print |
      while IFS= read -r file; do scan_file "$file"; done
  else
    scan_file "$target"
  fi
}

for target in "$@"; do
  scan_target "$target"
done

exit 0
