# rebild measurement, December 2026

Five open source macOS apps, rebuilt from source with rebild and compared with the files
their maintainers publish. Measured on 1 December 2026.

A [second batch](../2026-12-batch2/README.md) of 2 December 2026 adds seven Xcode apps, a
Tauri app and an AI app, and continues the list of causes from 15.

## Summary

- **Same Xcode as the release: no code differs.** Rectangle 2.0.5, Hidden Bar 1.13.4 and
  Stats 3.1.2 were built with Xcode 27.2 (27B52), the version on this Mac. Rebuilt with a
  source root as long as the release's, none of their 29 Mach-O files differs in code: 10 are
  byte for byte identical, 8 differ only in `LC_UUID`, 11 (Stats) only in embedded build path
  strings. Hidden Bar and Stats are **equivalent** to their releases.
- **Rectangle is down to its icon.** With the build machine's scroll bar preference set as on
  the release machine, the only files that still differ are the app icon and its renditions:
  the same picture, with at most 3 levels out of 255 of difference in about 2% of the pixels.
- **rebild finds the build path length by itself.** For Rectangle (37 characters) and Hidden
  Bar (127) it reads it from one instruction operand that differs; for Stats (33) from the paths
  embedded in the release. `verify --auto` then rebuilds once more with that length: on Hidden
  Bar the first attempt is `different`, the second `equivalent`, in one command.
- **The release signatures agree.** Recomputed over the rebuilds with the same path length,
  3,787 of the 3,815 page hashes in the developers' Developer ID signatures match; the other 28
  pages hold Stats' build path strings.
- **Different Xcode: different code, as expected.** Thaw 2.1.0 (Xcode 27.2 beta) and Maccy
  2.8.0 (Xcode 27.1) cannot be verified without their Xcode; rebild names the toolchain and
  the other causes. The prebuilt `Sparkle.framework` is identical to the release in all four
  apps that ship it.
- **Two builds in the same path: no code differs in any app.** Four of five are equivalent;
  Maccy differs only in the order of two entries in a JSON file that Xcode generates. In two
  of the five pairs the linker chose between two equivalent GOT entries; rebild recognizes it.
- **Builds in another path: all five differ**, and only because of the path: the length
  immediates in four apps, the embedded paths in Stats.
- **Updates, without the source.** Between Stats 3.1.1 and 3.1.2 and between Hidden Bar 1.13.3
  and 1.13.4 nothing changed in signer, permissions, background helpers, host names or AI
  components; in Hidden Bar the bundled Sparkle is byte for byte the same in both versions.
- **Recipes proposed from the repositories** name the right scheme for all five apps and point
  at the obstacles that were found by hand: Thaw's build steps in an external action and its
  script that reads git, Maccy's missing release workflow.
- **14 causes catalogued**: 13 checked, 1 measured but still open (below).

## Setup

| | |
|---|---|
| Machine | Apple Silicon Mac (arm64), 16 GB, macOS 27.2.1 (build 26B131) |
| Toolchain | Xcode 27.2 (27B52), macOS SDK 27.2 (26B118) |
| rebild | the commit of this report, Python 3.9.6 (`/usr/bin/python3 -I`) |
| Releases | the files on each project's GitHub releases page, downloaded on 1 December 2026 |
| Sources | each repository cloned at the release tag with `--depth 1` |

| App | Repository | Tag, commit | Release file | SHA-256 of the release file |
|---|---|---|---|---|
| Rectangle 2.0.5 | [rxhanson/Rectangle](https://github.com/rxhanson/Rectangle) | `v2.0.5`, 1a48978 | `Rectangle2.0.5.zip` | `783ed9edc3ab1fc3627011a8c9ebb974074fab10fee2c3748d556b688e985a50` |
| Hidden Bar 1.13.4 | [consolelabs/hidden](https://github.com/consolelabs/hidden) | `v1.13.4`, 4596656 | `Hidden-Bar-v1.13.4-macos.zip` | `3aeacbeacdcc52b6095da6084d1c7f7c4df2e0c6d09421ff3ebbc0b4717c7d09` |
| Stats 3.1.2 | [exelban/stats](https://github.com/exelban/stats) | `v3.1.2`, fa4235c | `Stats.dmg` | `9fb5b95bc5dbe28767e88aff3c54e033cb25d5ca14332ac40e24f03a82f2bc44` |
| Thaw 2.1.0 | [thaw-app/Thaw](https://github.com/thaw-app/Thaw) | `2.1.0`, c5ec133 | `Thaw.dmg` (its published `.sha256` matches) | `46d0ce2beecab27f9cfae290a53f300e5d4af2ff777ccf9c2cbeea5541ef6456` |
| Maccy 2.8.0 | [p0deje/Maccy](https://github.com/p0deje/Maccy) | `2.8.0`, 7c1644b | `Maccy.app.zip` | `e684e1ce0c60d7cffd3a2b182dc37bd7e88c29967a64a431a2c71be65b1d27e0` |

Building also downloads the Swift packages pinned in each project's `Package.resolved`
(for example Sparkle, sindresorhus packages, apple/swift-* packages); each build report lists
them with version and revision.

To reproduce: put the release files and the checkouts in a folder, set `REBILD_LAB` to it
and run `measure.sh`, then `measure-paths.sh` and `measure-more.sh`. `REUSE=1` redoes only the
comparisons. `summarize.py` prints the tables below from the JSON reports. The Thaw run also
checks the release's provenance attestation, which needs the GitHub CLI (`gh`).

## Results

| Release | Xcode / SDK / macOS build of the release | vs this Mac | Archs | Mach-O files | Rebuild time |
|---|---|---|---|---|---|
| Rectangle 2.0.5 (112) | 27B52 / 26B118 / 26B131 | same | x86_64 arm64 | 6 | 43.1 s |
| Hidden Bar 1.13.4 (25) | 27B52 / 26B118 / 26B131 | same | x86_64 arm64 | 6 | 37.5 s |
| Stats 3.1.2 (859) | 27B52 / 26B118 / 26B131 | same | x86_64 arm64 | 17 | 91.8 s |
| Thaw 2.1.0 (63) | 27B5028f / 26B5091g / 26A434 | different | x86_64 arm64 | 8 | 163.5 s |
| Maccy 2.8.0 (63) | 27A9275 / 26A425 / 26A434 | different | x86_64 arm64 | 6 | 65.8 s |

Rebuild time is the first build of each app; some builds ran at the same time as others, so
times are indicative.

| App | Release vs rebuild | Release vs rebuild, same path length | Twice, same path | Twice, other path |
|---|---|---|---|---|
| Rectangle | **different**: 8/151 files; Mach-O 1 code (of 6); code 1, generated 4, resource 3 | **different**: 8/151 files; Mach-O 1 metadata (of 6); generated 4, metadata 1, resource 3 | **equivalent**: 5/151 files; Mach-O none differ (of 6); generated 5 | **different**: 6/151 files; Mach-O 1 code (of 6); code 1, generated 5 |
| Hidden Bar | **different**: 2/87 files; Mach-O 1 code (of 6); code 1, generated 1 | **equivalent**: 2/87 files; Mach-O 1 metadata (of 6); generated 1, metadata 1 | **equivalent**: 2/87 files; Mach-O 1 generated (of 6); generated 2 | **different**: 2/87 files; Mach-O 1 code (of 6); code 1, generated 1 |
| Stats | **different**: 18/175 files; Mach-O 13 code, 4 metadata (of 17); code 13, generated 1, metadata 4 | **equivalent**: 18/175 files; Mach-O 11 build-path, 6 metadata (of 17); build-path 11, generated 1, metadata 6 | **equivalent**: 1/175 files; Mach-O none differ (of 17); generated 1 | **different**: 18/175 files; Mach-O 13 code, 4 metadata (of 17); code 13, generated 1, metadata 4 |
| Thaw | **different**: 10/109 files; Mach-O 3 code (of 8); code 3, generated 1, info 4, metadata 2 | not run: different Xcode | **equivalent**: 1/109 files; Mach-O none differ (of 8); generated 1 | **different**: 4/109 files; Mach-O 3 code (of 8); code 3, generated 1 |
| Maccy | **different**: 9/391 files; Mach-O 1 code (of 6); code 1, metadata 5, resource 3 | not run: different Xcode | **different**: 3/391 files; Mach-O 1 generated (of 6); generated 2, resource 1 | **different**: 3/391 files; Mach-O 1 code (of 6); code 1, generated 1, resource 1 |

How to read a cell: verdict, then the files that differ out of all files in the app, then the
differing Mach-O files by category (out of all Mach-O files), then all differing files by
category. "Same path length" rebuilds use `--root-length 37` (Rectangle), `--root-length 127`
(Hidden Bar) and `--match-path` (Stats); they are not run for Thaw and Maccy, whose code
differs because of the toolchain. "Twice" builds compare a first build in `/tmp/rebild/src/`
with a second one in the same path and with a third one in a path 29 characters longer. The
full reports are in this folder: `<app>/verify.md`, `<app>/verify-matched.md`,
`<app>/twice.md`, each with its JSON and a plain-language version (`*-explained.md`).

| Extra run | Release vs rebuild |
|---|---|
| Rectangle, same path length and scroll bars set to «when scrolling» | **different**: 7/151 files; Mach-O 1 metadata (of 6); generated 4, metadata 1, resource 2 |
| Hidden Bar with `verify --auto` (first attempt different, then 127 characters) | **equivalent**: 2/87 files; Mach-O 1 metadata (of 6); generated 1, metadata 1 |

The two files that still differ in Rectangle are `AppIcon.icns` and `Assets.car` (cause 7).
The Hidden Bar run starts from nothing but the release and the source: rebild builds, sees
that the only code differences are path length operands, and builds again.

### The release's own signature, checked against the rebuild

| App | Signed pages that match the rebuild | Same, same path length | Release: codesign / spctl / stapler |
|---|---|---|---|
| Rectangle | 1004 of 1006 (99.8%) | 1006 of 1006 (100.0%) | valid / accepted, source=Notarized Developer ID / ticket valid |
| Hidden Bar | 657 of 663 (99.1%) | 663 of 663 (100.0%) | valid / accepted, source=Notarized Developer ID / ticket valid |
| Stats | 991 of 2146 (46.2%) | 2118 of 2146 (98.7%) | valid / accepted, source=Notarized Developer ID / ticket valid |
| Thaw | 324 of 4702 (6.9%) | not run | valid / accepted, source=Notarized Developer ID / ticket valid |
| Maccy | 312 of 1069 (29.2%) | not run | valid / accepted, source=Notarized Developer ID / ticket valid |

A Developer ID signature stores a hash of every page of each binary (4 KiB on x86_64,
16 KiB on arm64). rebild reads those hashes from the release before removing the signature
and recomputes them over the rebuild, as Secluso's verifier does. The pages that hold the
header and load commands are left out (14 to 49 per app), because signing changes them. For
the three apps built with the same Xcode and a build path of the same length, 3,787 of the
3,815 signed pages match. The 28 that do not are all in Stats, and every one of them contains
a build path string. Outside the header pages and those strings, the developers' own
signatures cover exactly the bytes rebuilt here. Gatekeeper accepts all five releases as
notarized Developer ID apps with a valid stapled ticket.

Thaw also publishes a GitHub build provenance attestation. `gh attestation verify` accepts it
for `Thaw.dmg` (SHA-256 `46d0ce2b…`) and names commit `c5ec1337`, the commit rebuilt here,
built by `.github/workflows/attest-build-provenance.yml` on the `development` branch.

### What changed between two published versions

| App | Versions | Changes worth reading | Files, signatures removed | Bundled components unchanged |
|---|---|---|---|---|
| Hidden Bar | 1.13.3 (24) to 1.13.4 (25) | 0 | 71 same, 16 changed, 0 added, 0 removed | Sparkle.framework, Updater.app, Downloader.xpc, Installer.xpc |
| Stats | 3.1.1 (858) to 3.1.2 (859) | 0 | 77 same, 57 changed, 41 added, 0 removed | LaunchAtLogin.app |

`rebild changes` needs no source. It reads both files as published and lists what changed in
who signs the app, the entitlements and privacy permissions it declares, what it installs to
run in the background, the host names in its files, its bundled components and its AI
components. Files are compared after removing signatures, so a component that was only signed
again counts as unchanged. Previous versions: `Stats.dmg` v3.1.1 (SHA-256 `2fbe6469…`) and
`Hidden-Bar-v1.13.3-macos.zip` (SHA-256 `e6168b27…`), from the same release pages. Reports:
`stats/changes.md`, `hidden-bar/changes.md`.

None of the five apps carries model files, on-device ML frameworks, ML libraries or names of
AI services. The inventory was tested on synthetic apps (see the tests).

### Recipes proposed from the repositories

| App | Proposed scheme | Toolchain the recipe expects | What can stand in the way |
|---|---|---|---|
| Rectangle | Rectangle | Build version 27B52 | toolchain 1 |
| Hidden Bar | Hidden Bar | Build version 27B52 | schemes 1, toolchain 1 |
| Stats | Stats | Build version 27B52 | build-script 2, schemes 1, signing 1, toolchain 1 |
| Thaw | Thaw | Build version 27B5028f | build-script 3, external-step 3, secrets 1, signing 1, toolchain 1 |
| Maccy | Maccy | Build version 27A9275 | release-process 1 |

`rebild recipe` builds nothing: it reads the Xcode schemes, the CI workflows, the release
scripts and the build phases, proposes a `rebild.json` and lists what can stand in the way.
For Thaw it reports the build steps that run in `thaw-app/org-ci` and the «Stamp Git SHA»
phase that reads git (causes 10 and 11 below, found by hand first); for Maccy, that no
workflow or script in the repository builds the release. Reports: `<app>/recipe.md`.

## Causes found

Each cause below was seen in at least one of the five apps. "Checked" means a rebuild or a
direct test confirmed it; "open" means the effect is measured but what produces it is not known.

### 1. How the binary is signed changes the arm64 layout (checked)

When Xcode does not sign a target, the linker adds its own ad-hoc signature, and on arm64
it reserves the 16 bytes of `LC_CODE_SIGNATURE` before laying out the code: `__TEXT,__text`
and everything after it move by 16 bytes, so every pointer into them changes. When Xcode
signs, it passes `-no_adhoc_codesign` to the linker and `codesign` later puts the load
command into the header padding, without moving anything.

- Rectangle built with `CODE_SIGNING_ALLOWED=NO`: arm64 `__text` at offset 0x1b90 instead of
  0x1b80, and 23 sections and `__LINKEDIT` tables changed. Built with Xcode's ad-hoc signing:
  the shift is gone.
- Stats: nine module frameworks have `CODE_SIGN_IDENTITY = ""` in the project, so Xcode does
  not sign them and the linker does. Forcing ad-hoc signing on every target moved their arm64
  code by 16 bytes against the release; leaving them unsigned, as the project does, matches.

rebild therefore signs ad hoc exactly where the project signs (`--sign adhoc`, the default).

### 2. The length of the source path is compiled into Swift code (checked)

For escaping closures Swift emits a call to `swift_isEscapingClosureAtFileLocation`. In
these release builds the call receives a pointer to an empty string together with the
length of the source file's absolute path, as an immediate operand. The path is gone, its
length is not.

- Rectangle, x86_64, `Rectangle/Snapping/FootprintWindow.swift` line 300: the release
  passes 77, the rebuild in `/tmp/rebild/src/` passes 56. One byte of `__text` differs.
  77 − 40 = 37, so the release was built from a source root of 37 characters.
- Hidden Bar, x86_64: four calls pass 175 in the release and 64 in the rebuild, a source
  root of 16 + 111 = 127 characters.
- Thaw built in `/tmp/rebild/src/` and in a path 29 characters longer: the only code
  differences are 1 to 4 bytes of `__text` per binary; in the main x86_64 binary they are two
  such calls passing 55 and 84 (84 − 55 = 29).

Rebuilt with a source root of the same length (`--root-length 37`, `--root-length 127`),
every Mach-O file of Rectangle and Hidden Bar is identical to the release except `LC_UUID`.

### 3. Full build paths are embedded as strings (checked)

Stats embeds `#file` paths such as `/Users/[user]/Projects/stats/Kit/helpers.swift` in
11 of its 17 binaries, so the release names the developer's home directory. A rebuild in
another path of a different length shifts `__TEXT,__cstring` and everything after it.
`verify --match-path` reads the source root from the release (33 characters) and builds in a
root of the same length: then the only bytes that differ in those 11 binaries are inside the
path strings, and rebild classifies them as `build-path`.

### 4. `LC_UUID` changes with the build path (checked)

Two builds in the same path have the same UUIDs. Builds in different paths, and the release
compared with any rebuild, differ in `LC_UUID` even when every other byte is the same: the
build path enters the linker's UUID computation (which input exactly was not isolated).
rebild counts a binary that differs only in `LC_UUID` as `metadata`.

### 5. Storyboards are compiled with random identifiers and in random order (checked)

`ibtool` gives each storyboard view controller a new random UUID on every build
(`NSViewControllerIdentifiersToUUIDs` in the storyboard's Info.plist, and the same UUIDs in
its nibs), and writes the connection, object and oid tables of `NSIBObjectData` in an order
that changes from build to build. Built twice in the same path, Hidden Bar differs in one
such nib (and in the linker's GOT choice, cause 12), Rectangle in four storyboard files and
its asset catalog (cause 6). rebild reads the NIBArchive format and compares the object
graphs; once the UUIDs are masked and those tables are compared as sets, they are the same.
Plain `.xib` files compiled to `.nib` were identical in the test of 25 November.

### 6. Asset catalogs carry a timestamp and generated rendition names (checked)

`Assets.car` records the build time in its header. When the app icon comes from an
Icon Composer `.icon` file, Xcode renders the icon sizes at build time and names each
rendition `AppIcon16x16_..._<UUID>-<pid>-<time>.png`; the rendition digest changes with the
name. Rectangle, Stats, Thaw and Maccy use an `.icon` file and show this in every build;
Hidden Bar does not, and its `Assets.car` was identical in every build. rebild masks these
names; the pixel data inside `Assets.car` is not compared byte for byte (sizes are).

### 7. The app icon is rendered again at build time, with slightly different pixels (measured, cause open)

Rectangle's `AppIcon.icns` and five icon renditions in `Assets.car` differ between the release
and the rebuild, but are identical between rebuilds on this Mac. rebild decodes the PNG images
inside the `.icns` and compares their pixels: in the 128, 256 and 32 pixel images, 380 of
16,384, 1,553 of 65,536 and 14 of 1,024 pixels differ, by at most 3 levels out of 255. It is
the same picture with rendering noise. (The 16 pixel image uses another encoding and is not
decoded.) The icon is rendered from `AppIcon.icon` by Xcode's icon tools. Stats and Thaw,
which also render an `.icon`, match their releases. What on the release machine changes the
rendering is not known; the graphics hardware and the display color profile are candidates
that were not tested. With Maccy, built with another Xcode, the difference is larger (up to
21 of 255).

### 8. The scroll bar preference of the build machine is compiled into a storyboard (checked)

In Rectangle's log viewer storyboard, the release nib stores a text container width of 480;
rebuilds on this Mac stored 463, and an extra string `{463, 270}`. The storyboard source says
480 and places a 17-point scroller at x = 463. This Mac shows scroll bars always
(`AppleShowScrollBars = Always`). With the preference set to `WhenScrolling` for the duration
of the build, and no `ibtoold` process left running from earlier builds, the nib comes out
identical to the release. A user's appearance preference reaches the build output through
ibtool. (A separate preferences home for ibtool alone did not change the result: the daemon
keeps the preference it started with.)

### 9. Different Xcode (checked)

Thaw 2.1.0 was built with Xcode 27.2 beta (27B5028f) and Maccy 2.8.0 with Xcode 27.1
(27A9275); this Mac has Xcode 27.2 (27B52). Besides the Info.plist `DT*` keys, the toolchain
shows up in the asset catalog header, in `Metadata.appintents` (`toolsVersion`), and in the
code of every Swift binary. rebild counts files that differ only by the Xcode or SDK build
string as `metadata`; the binaries stay `code`. These two apps cannot be verified without the
matching Xcode.

### 10. Build scripts write values that depend on the clone (checked)

Thaw's "Stamp Git SHA" phase writes `git rev-parse --short HEAD` into three Info.plist files.
Git picks the length of a short hash from the number of objects in the repository: the
release (a full clone on CI) has `c5ec1337`, the shallow clone used here gives `c5ec133`.

### 11. Settings that live outside the repository (checked)

Thaw's release workflow passes a `deployment-target` input to an external build action
(`thaw-app/org-ci`) whose code is not in the repository. The `CompactSlider` package bundle
in the release says `LSMinimumSystemVersion` 26.0; built from the repository alone it says
12.0, the package's own minimum. The release recipe is not entirely in the repository.

### 12. The linker picks between duplicate GOT entries (checked)

Maccy built twice in the same path: the x86_64 slice is identical, the arm64 slice differs in
354 bytes of `__TEXT,__objc_stubs` and 1 byte of `__TEXT,__stubs`. The arm64 binary has two
GOT entries bound to `libobjc/_objc_msgSend` (0x1001EB350 and 0x1001EB358, per
`dyld_info -fixups`), and the objc stubs load from one in the first build and from the other
in the second. Hidden Bar showed the same in one of its two same-path pairs (422 bytes), not
in the other, so it does not happen on every build. The program does the same thing either
way. rebild decodes the arm64 `ADRP`+`LDR` pairs of the stub sections, resolves the GOT slot
each one loads through `dyld_info -fixups`, and classifies the binary as `generated` when every
changed stub loads a slot bound to the same symbol.

### 13. App Intents metadata lists types in varying order (checked)

`Metadata.appintents/extract.actionsdata` (Maccy) is JSON written at build time. Between two
builds in the same path the order of two entries in a parameter type list swaps (6 bytes).
Against the release it also carries the Xcode build (`"version":"27A9275"`).

### 14. Prebuilt dependencies verify easily (checked)

Sparkle comes as a prebuilt, signed binary through Swift Package Manager. After removing
signatures, every file of `Sparkle.framework` (Autoupdate, Updater.app, the Downloader and
Installer XPC services) is identical to the release in all four apps that ship it. rebild
can only say that the release ships the same Sparkle binary as the package; rebuilding Sparkle
itself is a separate verification.

## What this measurement does not show

- It ran on one Mac, by the author, not in a clean virtual machine. Swift packages came from
  the network through each project's `Package.resolved`.
- Equivalent is not identical. `LC_UUID` still differs, so a rebuild cannot reproduce the
  release's file hashes or CDHash; the release signature can be checked only page by page,
  outside the header pages, as above.
- The path length for Rectangle and Hidden Bar is inferred from x86_64 operands that all
  differ by the same amount; the rebuild with that length then matched, which confirms it.
- Pixel data inside `Assets.car` is not compared, only rendition names, sizes and digests.
- The nib comparison that ignores the order of ibtool's tables is strong evidence, not a
  proof, that the two object graphs are the same.
- The GOT check trusts `dyld_info -fixups` for the symbol behind each slot.
- Thaw and Maccy were not rebuilt with their own Xcode: getting Xcode 27.1 and the 27.2 beta
  needs an Apple ID download that was not done.
- The sources were shallow clones, which matters for scripts that read git (cause 10).
- `rebild changes` reads what the files declare and contain. It does not run the app, and a
  host name in a file is not proof that the app connects to it.
- The model rewrite of `rebild explain` and the model proposal of `rebild recipe`
  (`--llm-command`) were tested with stand-in commands only, not with a real language model.
- Recipes for Electron, Tauri, PyInstaller, CMake and Flutter projects are proposals from file
  names. None was run on a real app.

