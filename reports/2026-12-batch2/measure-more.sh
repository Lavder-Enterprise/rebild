#!/bin/bash
# Third pass of the second batch: the Tauri app, the AI app, attestations, plain-language
# explanations and the watch status page.
#
#   Cinny (Tauri 2): $LAB/downloads/cinny-desktop/Cinny_desktop-universal.dmg, $LAB/src/cinny-desktop
#     cloned at v4.12.8 with --recurse-submodules. Needs Node 24.13.1 and Rust 1.99.1 with the
#     aarch64-apple-darwin and x86_64-apple-darwin targets (see recipes/cinny.json). The build
#     downloads the npm packages and crates of the lockfiles and runs their install scripts.
#   Jan: $LAB/downloads/jan/Jan_0.8.8_universal.dmg and $LAB/downloads/jan-0.8.7/Jan_0.8.7_universal.dmg.
# REUSE=1 only redoes the comparisons, from builds kept with KEEP_BUILDS=1 (see measure.sh).
# A universal Tauri build writes about 3.5 GB in its work directory; rebild deletes it after
# each build. The Rust toolchain itself is about 600 MB (`rustup toolchain uninstall 1.99.1`
# removes it), the cargo registry in /private/tmp/rbcargo about 250 MB.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REBILD=(/usr/bin/python3 -I "$HERE/../../bin/rebild")
LAB="${REBILD_LAB:?set REBILD_LAB to the folder that holds downloads/ and src/}"
RUNS="$LAB/runs/2026-12-batch2"
REUSE="${REUSE:-}"
KEEP="${KEEP_BUILDS:-}"
. "$HERE/apps.sh"

# Cinny: built in its own work directory, three times in all.
CINNY_DMG="$LAB/downloads/cinny-desktop/Cinny_desktop-universal.dmg"
mkdir -p "$HERE/cinny" "$HERE/jan"
"${REBILD[@]}" inspect "$CINNY_DMG" --out "$RUNS/cinny/inspect" > /dev/null
"${REBILD[@]}" recipe "$LAB/src/cinny-desktop" --release "$CINNY_DMG" --out "$RUNS/cinny/recipe" > /dev/null
"${REBILD[@]}" verify "$CINNY_DMG" "$LAB/src/cinny-desktop" --recipe "$HERE/recipes/cinny.json" --auto \
  --workdir /private/tmp/rebild-c ${REUSE:+--reuse} --out "$RUNS/cinny/verify" > /dev/null
echo "verify cinny exit $?"
"${REBILD[@]}" twice "$LAB/src/cinny-desktop" --recipe "$HERE/recipes/cinny.json" --workdir /private/tmp/rebild-c \
  --first "$RUNS/cinny/verify/rebuild" ${REUSE:+--reuse} ${KEEP:+--keep-builds} --out "$RUNS/cinny/twice" > /dev/null
echo "twice cinny exit $?"
for f in inspect/inspect recipe/recipe verify/verify twice/twice; do
  cp "$RUNS/cinny/$f.md" "$RUNS/cinny/$f.json" "$HERE/cinny/"
done

# Jan: no build. What it is, and what changed between two releases.
"${REBILD[@]}" inspect "$LAB/downloads/jan/Jan_0.8.8_universal.dmg" --out "$RUNS/jan/inspect" > /dev/null
"${REBILD[@]}" changes "$LAB/downloads/jan-0.8.7/Jan_0.8.7_universal.dmg" "$LAB/downloads/jan/Jan_0.8.8_universal.dmg" \
  --out "$RUNS/jan/changes" > /dev/null
echo "changes jan exit $?"
cp "$RUNS/jan/inspect/inspect.md" "$RUNS/jan/inspect/inspect.json" "$RUNS/jan/changes/changes.md" "$RUNS/jan/changes/changes.json" "$HERE/jan/"

# Unsigned attestations for the releases that were verified with their own toolchain.
attest() {
  local name="$1" release="$2" uri="$3"
  "${REBILD[@]}" attest "$RUNS/$name/verify/verify.json" --release "$LAB/$release" --source-uri "$uri" --out "$RUNS/$name/attest" > /dev/null
  echo "attest $name exit $?"
  cp "$RUNS/$name/attest/attestation.json" "$RUNS/$name/attest/attestation.md" "$HERE/$name/"
}
attest pareto downloads/pareto-mac/ParetoSecurity.dmg "git+https://github.com/ParetoSecurity/pareto-mac@1.51.0"
attest coteditor downloads/CotEditor/CotEditor_7.2.0.dmg "git+https://github.com/coteditor/CotEditor@7.2.0"

for dir in "$HERE"/*/; do
  for report in verify twice changes; do
    [ -f "$dir$report.json" ] && "${REBILD[@]}" explain "$dir$report.json" > "$dir$report-explained.md"
  done
done

# The status page, from a look at GitHub only: nothing is downloaded.
"${REBILD[@]}" watch "$HERE/watchlist.json" --state "$HERE/watch" > /dev/null
echo "watch exit $?"
echo "=== done"
