#!/bin/bash
# First pass, no build: which toolchain built each release, and a proposed recipe.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REBILD=(/usr/bin/python3 -I "$HERE/../../bin/rebild")
LAB="${REBILD_LAB:?set REBILD_LAB to the folder that holds downloads/ and src/}"
RUNS="$LAB/runs/2026-12-batch2"
. "$HERE/apps.sh"
for row in "${APPS[@]}"; do
  IFS="|" read -r name release src archs <<< "$row"
  mkdir -p "$HERE/$name"
  "${REBILD[@]}" inspect "$LAB/$release" --out "$RUNS/$name/inspect" > /dev/null
  echo "inspect $name exit $?"
  cp "$RUNS/$name/inspect/inspect.md" "$RUNS/$name/inspect/inspect.json" "$HERE/$name/"
  "${REBILD[@]}" recipe "$LAB/$src" --release "$LAB/$release" --out "$RUNS/$name/recipe" > /dev/null
  echo "recipe $name exit $?"
  cp "$RUNS/$name/recipe/recipe.md" "$RUNS/$name/recipe/recipe.json" "$HERE/$name/" 2>/dev/null
done
echo "=== done"
