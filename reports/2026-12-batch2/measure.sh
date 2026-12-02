#!/bin/bash
# Second batch, December 2026: rebuild each app with its recipe and compare it with the release
# (verify --auto), then build twice more to measure the project's own determinism (twice).
#
# Inputs:  $LAB/downloads/<app>/...  the release files as published
#          $LAB/src/<app>            the source, cloned at the release tag with --depth 1
# Builds run one at a time in /private/tmp/rebild (wiped before each build).
# Outputs: $LAB/runs/2026-12-batch2/<app>/{verify,twice}, reports copied next to this script.
# Disk: rebild deletes each work directory after its build and refuses to start with less
# than 20 GB free. This script then keeps one rebuilt copy per app, the last one.
# KEEP_BUILDS=1 keeps every copy (about 1.3 GB for this batch); REUSE=1 then redoes only the
# comparisons from those copies.
# Usage: measure.sh [app]
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REBILD=(/usr/bin/python3 -I "$HERE/../../bin/rebild")
LAB="${REBILD_LAB:?set REBILD_LAB to the folder that holds downloads/ and src/}"
RUNS="$LAB/runs/2026-12-batch2"
REUSE="${REUSE:-}"
KEEP="${KEEP_BUILDS:-}"
ONLY="${1:-}"
. "$HERE/apps.sh"

for row in "${APPS[@]}"; do
  IFS="|" read -r name release src archs <<< "$row"
  if [ -n "$ONLY" ] && [ "$ONLY" != "$name" ]; then continue; fi
  recipe="$HERE/recipes/$name.json"
  [ -f "$recipe" ] || { echo "=== $name: no recipe, not built"; continue; }
  echo "=== $name $(date '+%H:%M:%S')"
  # The first rebuild is also run 1 of `twice`, so verify keeps its attempts until then.
  "${REBILD[@]}" verify "$LAB/$release" "$LAB/$src" --recipe "$recipe" --auto --keep-builds ${REUSE:+--reuse} \
    --out "$RUNS/$name/verify" > /dev/null
  echo "verify exit $?"
  "${REBILD[@]}" twice "$LAB/$src" --recipe "$recipe" --archs "$archs" --first "$RUNS/$name/verify/rebuild" \
    ${REUSE:+--reuse} ${KEEP:+--keep-builds} --out "$RUNS/$name/twice" > /dev/null
  echo "twice exit $?"
  mkdir -p "$HERE/$name"
  cp "$RUNS/$name/verify/verify.md" "$RUNS/$name/verify/verify.json" "$HERE/$name/"
  cp "$RUNS/$name/twice/twice.md" "$RUNS/$name/twice/twice.json" "$HERE/$name/"
  if [ -z "$KEEP" ]; then
    # One rebuilt copy per app: the last attempt, the one the verdict is about.
    last=""
    for d in "$RUNS/$name/verify"/rebuild*; do ls -d "$d"/*.app > /dev/null 2>&1 && last="$d"; done
    for d in "$RUNS/$name/verify"/rebuild*; do [ "$d" != "$last" ] && rm -rf "$d"/*.app; done
  fi
done
echo "=== done $(date '+%H:%M:%S')"
