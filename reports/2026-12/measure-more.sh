#!/bin/bash
# Third pass: what changed between two published versions, recipe proposals, plain-language
# explanations. Needs the previous releases next to the current ones:
#   $LAB/downloads/stats-3.1.1/Stats.dmg                          (exelban/stats v3.1.1)
#   $LAB/downloads/hidden-1.13.3/Hidden-Bar-v1.13.3-macos.zip     (consolelabs/hidden v1.13.3)
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REBILD=(/usr/bin/python3 -I "$HERE/../../bin/rebild")
LAB="${REBILD_LAB:?set REBILD_LAB to the folder that holds downloads/ and src/}"
RUNS="$LAB/runs/2026-12"

changes() {
  local name="$1" old="$2" new="$3"
  "${REBILD[@]}" changes "$old" "$new" --out "$RUNS/$name/changes" > /dev/null
  echo "changes $name exit $?"
  cp "$RUNS/$name/changes/changes.md" "$RUNS/$name/changes/changes.json" "$HERE/$name/"
  "${REBILD[@]}" explain "$HERE/$name/changes.json" > "$HERE/$name/changes-explained.md"
}
changes stats "$LAB/downloads/stats-3.1.1/Stats.dmg" "$LAB/downloads/stats/Stats.dmg"
changes hidden-bar "$LAB/downloads/hidden-1.13.3/Hidden-Bar-v1.13.3-macos.zip" "$LAB/downloads/hidden/Hidden-Bar-v1.13.4-macos.zip"

recipe() {
  local name="$1" src="$2" release="$3"
  "${REBILD[@]}" recipe "$src" --release "$release" --out "$RUNS/$name/recipe" > /dev/null
  echo "recipe $name exit $?"
  cp "$RUNS/$name/recipe/recipe.md" "$RUNS/$name/recipe/recipe.json" "$HERE/$name/"
}
recipe rectangle "$LAB/src/Rectangle" "$LAB/downloads/Rectangle/Rectangle2.0.5.zip"
recipe hidden-bar "$LAB/src/hidden" "$LAB/downloads/hidden/Hidden-Bar-v1.13.4-macos.zip"
recipe stats "$LAB/src/stats" "$LAB/downloads/stats/Stats.dmg"
recipe thaw "$LAB/src/Thaw" "$LAB/downloads/Thaw/Thaw.dmg"
recipe maccy "$LAB/src/Maccy" "$LAB/downloads/Maccy/Maccy.app.zip"

for name in rectangle hidden-bar stats thaw maccy; do
  for report in verify verify-matched verify-matched-scrollbars verify-auto twice; do
    [ -f "$HERE/$name/$report.json" ] && "${REBILD[@]}" explain "$HERE/$name/$report.json" > "$HERE/$name/$report-explained.md"
  done
done
echo "=== done"
