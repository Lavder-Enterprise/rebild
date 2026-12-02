#!/bin/bash
# Second pass: rebuild with a source root of the same length as the release's.
#
# Stats embeds its full build path in the binaries, so --match-path reads it.
# Rectangle and Hidden Bar embed no path, only the length of one: Swift passes
# the source file path length to swift_isEscapingClosureAtFileLocation as an
# immediate. Comparing that immediate in the release and in a first rebuild gives
# the length of the release's source root (see README.md, "Build path length").
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REBILD=(/usr/bin/python3 -I "$HERE/../../bin/rebild")
LAB="${REBILD_LAB:?set REBILD_LAB to the folder that holds downloads/ and src/}"
RUNS="$LAB/runs/2026-12"
WORK=/private/tmp/rebild-p
REUSE="${REUSE:-}"
ONLY="${1:-}"

matched() {
  local name="$1" release="$2" src="$3"
  shift 3
  if [ -n "$ONLY" ] && [ "$ONLY" != "$name" ]; then return; fi
  echo "=== $name $(date '+%H:%M:%S')"
  "${REBILD[@]}" verify "$release" "$src" "$@" --workdir "$WORK" ${REUSE:+--reuse} \
    --out "$RUNS/$name/verify-matched" > /dev/null
  echo "verify (matched path length) exit $?"
  mkdir -p "$HERE/$name"
  cp "$RUNS/$name/verify-matched/verify.md" "$HERE/$name/verify-matched.md"
  cp "$RUNS/$name/verify-matched/verify.json" "$HERE/$name/verify-matched.json"
}

matched rectangle "$LAB/downloads/Rectangle/Rectangle2.0.5.zip" "$LAB/src/Rectangle" --scheme Rectangle --root-length 37

# Rectangle once more with the scroll bar preference of the release machine (see README.md,
# cause 8). The build itself is not redone here: it needs
#   defaults write -g AppleShowScrollBars -string WhenScrolling
# before the build, no ibtoold left running from earlier builds, and the old value restored after.
if [ -z "$ONLY" ] || [ "$ONLY" = rectangle ]; then
  if [ -d "$RUNS/rectangle/verify-matched-scrollbars/rebuild" ]; then
    "${REBILD[@]}" verify "$LAB/downloads/Rectangle/Rectangle2.0.5.zip" "$LAB/src/Rectangle" --scheme Rectangle \
      --build "$RUNS/rectangle/verify-matched-scrollbars/rebuild" --out "$RUNS/rectangle/verify-matched-scrollbars" > /dev/null
    echo "verify (matched path length, scroll bars when scrolling) exit $?"
    cp "$RUNS/rectangle/verify-matched-scrollbars/verify.md" "$HERE/rectangle/verify-matched-scrollbars.md"
    cp "$RUNS/rectangle/verify-matched-scrollbars/verify.json" "$HERE/rectangle/verify-matched-scrollbars.json"
  fi
fi
matched hidden-bar "$LAB/downloads/hidden/Hidden-Bar-v1.13.4-macos.zip" "$LAB/src/hidden" --scheme "Hidden Bar" --root-length 127
matched stats "$LAB/downloads/stats/Stats.dmg" "$LAB/src/stats" --scheme Stats --match-path
echo "=== done $(date '+%H:%M:%S')"
