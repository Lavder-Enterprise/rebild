#!/bin/bash
# Reproduce the December 2026 measurement of rebild on five macOS apps.
#
# Inputs (downloaded once, see README.md in this folder):
#   $LAB/downloads/<app>/...   the release files as published
#   $LAB/src/<app>             the source, checked out at the release tag
# Builds run one at a time in /private/tmp/rebild (wiped before each build).
# Outputs: $LAB/runs/2026-12/<app>/{verify,twice}, reports copied next to this script.
# REUSE=1 keeps the builds already in $LAB/runs and only redoes the comparisons.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REBILD=(/usr/bin/python3 -I "$HERE/../../bin/rebild")
LAB="${REBILD_LAB:?set REBILD_LAB to the folder that holds downloads/ and src/}"
RUNS="$LAB/runs/2026-12"
REUSE="${REUSE:-}"
ONLY="${1:-}"

measure() {
  local name="$1" release="$2" src="$3"
  shift 3
  if [ -n "$ONLY" ] && [ "$ONLY" != "$name" ]; then return; fi
  echo "=== $name $(date '+%H:%M:%S')"
  local attest=()
  # Thaw publishes a GitHub build provenance attestation next to its DMG.
  [ "$name" = thaw ] && attest=(--attestation thaw-app/Thaw)
  "${REBILD[@]}" verify "$release" "$src" "$@" ${attest[@]+"${attest[@]}"} ${REUSE:+--reuse} --out "$RUNS/$name/verify" > /dev/null
  echo "verify exit $?"
  "${REBILD[@]}" twice "$src" "$@" --archs "x86_64 arm64" --first "$RUNS/$name/verify/rebuild" ${REUSE:+--reuse} --keep-builds \
    --out "$RUNS/$name/twice" > /dev/null
  echo "twice exit $?"
  mkdir -p "$HERE/$name"
  cp "$RUNS/$name/verify/verify.md" "$RUNS/$name/verify/verify.json" "$HERE/$name/"
  cp "$RUNS/$name/twice/twice.md" "$RUNS/$name/twice/twice.json" "$HERE/$name/"
}

measure rectangle "$LAB/downloads/Rectangle/Rectangle2.0.5.zip" "$LAB/src/Rectangle" --scheme Rectangle
measure hidden-bar "$LAB/downloads/hidden/Hidden-Bar-v1.13.4-macos.zip" "$LAB/src/hidden" --scheme "Hidden Bar"
measure stats "$LAB/downloads/stats/Stats.dmg" "$LAB/src/stats" --scheme Stats
measure thaw "$LAB/downloads/Thaw/Thaw.dmg" "$LAB/src/Thaw" --scheme Thaw
measure maccy "$LAB/downloads/Maccy/Maccy.app.zip" "$LAB/src/Maccy" --scheme Maccy
echo "=== done $(date '+%H:%M:%S')"
