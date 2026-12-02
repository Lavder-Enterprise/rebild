#!/bin/bash
# What LC_UUID depends on (cause 29).
#
# Xcode links with debug notes: for every object file the linker records its path, its
# modification time and the path of the source it was compiled from. The notes are stripped
# from a release, but the UUID is computed before. This script compiles and links one small C
# program in three folders (two names of the same length, one longer), two seconds apart,
# strips the notes and compares the results: once as clang links by default, once with
# -reproducible, which Xcode passes on every link.
# Nothing is installed or downloaded; it needs clang from Xcode.
set -eu
BASE="$(mktemp -d /private/tmp/rebild-uuid.XXXXXX)"
trap 'rm -rf "$BASE"' EXIT
uuid() { otool -l "$1" | awk '$1 == "uuid" {print $2}'; }
differ() { cmp -l "$1" "$2" | wc -l | tr -d ' '; }

for flag in "" "-Wl,-reproducible"; do
  for name in aaaa bbbb cccccccc; do
    d="$BASE/$name"
    mkdir -p "$d"
    printf 'int twice(int x) { return 2 * x; }\nint main(void) { return twice(21) - 42; }\n' > "$d/main.c"
    clang -g -O1 -c "$d/main.c" -o "$d/main.o"                   # absolute paths, like Xcode
    clang "$d/main.o" -o "$d/app" -Wl,-no_adhoc_codesign $flag   # unsigned by the linker, like Xcode when it signs
    strip -S "$d/app" -o "$d/app.stripped"
    /bin/sleep 2                                                 # another modification time for the next object file
  done
  echo "linker flags: ${flag:-(default)}"
  echo "  aaaa      $(uuid "$BASE/aaaa/app.stripped")"
  echo "  bbbb      $(uuid "$BASE/bbbb/app.stripped")  same length, other name: $(differ "$BASE/aaaa/app.stripped" "$BASE/bbbb/app.stripped") bytes differ from aaaa"
  echo "  cccccccc  $(uuid "$BASE/cccccccc/app.stripped")  four characters longer:  $(differ "$BASE/aaaa/app.stripped" "$BASE/cccccccc/app.stripped") bytes differ from aaaa"
  echo "  string table before strip: $(otool -l "$BASE/aaaa/app" | awk '/strsize/ {print $2}'), $(otool -l "$BASE/bbbb/app" | awk '/strsize/ {print $2}') and $(otool -l "$BASE/cccccccc/app" | awk '/strsize/ {print $2}') bytes"
done
