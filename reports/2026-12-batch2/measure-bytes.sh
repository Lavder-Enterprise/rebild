#!/bin/bash
# Fourth pass: «equivalent» is not «identical». Count the bytes that differ, by cause, for the
# comparisons of both batches that are equivalent or identical, and check on a second project
# what made CotEditor's binaries identical (the length of the DerivedData path, cause 29).
#
# Needs the builds of the first batch in $LAB/runs/2026-12 (measure.sh and measure-paths.sh of
# reports/2026-12). Stats is rebuilt once, in /Users/Shared/rebild, with a source root of 33
# characters and a DerivedData folder of 89: the lengths of /Users/<10 characters>/Projects/stats/
# and of Xcode's default DerivedData folder for that user and project.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REBILD=(/usr/bin/python3 -I "$HERE/../../bin/rebild")
LAB="${REBILD_LAB:?set REBILD_LAB to the folder that holds downloads/ and src/}"
OLD="$LAB/runs/2026-12"
RUNS="$LAB/runs/2026-12-batch2"
REUSE="${REUSE:-}"

again() { # the same comparison as in the first report, now with byte counts
  local name="$1" release="$2" rebuild="$3"
  "${REBILD[@]}" compare "$release" "$rebuild" --labels release,rebuild --out "$RUNS/bytes/$name" > /dev/null
  echo "compare $name exit $?"
  mkdir -p "$HERE/bytes/$name"
  cp "$RUNS/bytes/$name/compare.md" "$RUNS/bytes/$name/compare.json" "$HERE/bytes/$name/"
}
again hidden-bar-matched "$LAB/downloads/hidden/Hidden-Bar-v1.13.4-macos.zip" "$OLD/hidden-bar/verify-matched/rebuild/Hidden Bar.app"
again stats-matched "$LAB/downloads/stats/Stats.dmg" "$OLD/stats/verify-matched/rebuild/Stats.app"

"${REBILD[@]}" verify "$LAB/downloads/stats/Stats.dmg" "$LAB/src/stats" --scheme Stats --root-length 33 --derived-length 89 \
  --workdir /Users/Shared/rebild ${REUSE:+--reuse} --out "$RUNS/stats-lengths/verify" > /dev/null
echo "verify stats (source root 33, DerivedData 89) exit $?"
mkdir -p "$HERE/bytes/stats-lengths"
cp "$RUNS/stats-lengths/verify/verify.md" "$RUNS/stats-lengths/verify/verify.json" "$HERE/bytes/stats-lengths/"
"$HERE/uuid-experiment.sh" > "$HERE/bytes/uuid-experiment.txt"
echo "=== done"
