# rebild measurement, December 2026, second batch

Seven more open source macOS apps built with Xcode, one app built with Tauri and one AI app
that is only inspected. Measured on 2 December 2026, on the same Mac as the
[first measurement](../2026-12/README.md), whose cause numbers (1 to 14) this report continues.

## Summary

- **Three levels, kept apart in this report.** *Identical*: every byte is the same once
  Apple's signatures are removed. *Code matches* (rebild's verdict `equivalent`): no code
  differs, but some bytes do, and rebild counts them. *Different*: anything else. Equivalent is
  not identical, and this report does not call an equivalent rebuild reproduced.
- **Two of the seven Xcode apps were built with the Xcode of this Mac, and in both no code
  differs from the release.**
  - Pareto Security 1.51.0: **code matches**. Of its 3 Mach-O files one is identical; in the
    other two 64 bytes differ, all of them in `LC_UUID`. Five other files differ
    in build records.
  - CotEditor 7.2.0: all 6 Mach-O files are **identical** to the release, byte for byte once
    signatures are removed, `LC_UUID` included. The app as a whole is **different**: 9 of its
    1,940 files differ, none of them code.
- **Why CotEditor's binaries come out identical and the others' do not** (cause 29): the
  linker's UUID follows the lengths of the paths of the source files and of the object files,
  not their names. CotEditor is the one app where both lengths could be matched. Checked on a
  second project: with both lengths matched, the 6 binaries of Stats that differed only in
  `LC_UUID` are identical too.
- **The developers' signatures agree.** 19,573 of 19,573 signed pages of the two releases
  match the rebuilds (1,369 for Pareto Security, 18,204 for CotEditor), outside the header pages.
- **Both needed more than one rebuild, and `verify --auto` found what to change by itself.**
  Pareto Security commits no `Package.resolved` and follows a branch of a dependency that moved
  two days after the release: rebild moved the packages back to the day the release was built,
  which it reads from the release. CotEditor compiles the lengths of three build folders into
  its code: rebild set the length of the source root and of the DerivedData folder.
- **What still differs in CotEditor is not code**: five files with identifiers that ibtool
  generates, two storyboards that carry settings of the build machine (its region and its
  scroll bar preference, which this measurement does not change), and the app icon (cause 7).
- **Five of seven were built with another Xcode and cannot be verified here.** Two of them
  (AltTab, Secretive) build and differ, as expected. Two (LuLu, MonitorControl) do not build
  at all with Xcode 27.2, because their deployment target is below what it supports. MacPass
  needs Carthage, which was not installed.
- **Built twice in the same path, every Mach-O file is identical in the four apps that build.**
  None of the four is identical as a whole: in Pareto Security and Secretive the remaining
  files differ in values generated at build time (code matches), in CotEditor and AltTab a
  compiled storyboard or nib differs (different).
- **First app that is not built with Xcode: Cinny (Tauri 2, Rust and Node).** With the Rust and
  Node versions of the release, 2 of its 3 files are identical and the binary differs. The
  release was linked with another version of Apple's linker and SDK, so the result says nothing
  about the source yet. Two builds in the same path on this Mac are **identical**, all three
  files; a build in another path differs from them in 32 bytes, all in `LC_UUID`.
- **First AI app: Jan 0.8.8.** It ships no model file; it bundles the MLX and ggml libraries
  and names 32 host names of AI services. Between 0.8.7 and 0.8.8 nothing changed in signer,
  permissions, background code or AI components.
- **A first piece of the service**: `rebild watch` follows a list of apps and `rebild attest`
  writes an unsigned in-toto statement. `watch` was run against the 14 repositories without
  downloading anything.
- **15 more causes catalogued** (15 to 29): 9 checked, 5 measured and still open or not
  removed, 1 not run.

## Setup

| | |
|---|---|
| Machine | Apple Silicon Mac (arm64), 16 GB, macOS 27.2.1 (build 26B131), a region that writes decimals with a comma, scroll bars always shown |
| Toolchain | Xcode 27.2 (27B52), macOS SDK 27.2 (26B118); for Cinny: Node 24.13.1, Rust 1.99.1 (58cf8f9c3) with both macOS targets |
| rebild | the commit of this report, Python 3.9.6 (`/usr/bin/python3 -I`) |
| Releases | the files on each project's GitHub releases page, downloaded on 2 December 2026 |
| Sources | each repository cloned at the release tag with `--depth 1` (Cinny with its submodule) |

| App | Repository | Tag, commit | Release file | SHA-256 of the release file |
|---|---|---|---|---|
| Pareto Security 1.51.0 | [ParetoSecurity/pareto-mac](https://github.com/ParetoSecurity/pareto-mac) | `1.51.0`, 271ceb0 | `ParetoSecurity.dmg` | `f78dc9710d03fc6b5d665bead0724d8599e4e84b05acaaad39345225c87c34a2` |
| CotEditor 7.2.0 | [coteditor/CotEditor](https://github.com/coteditor/CotEditor) | `7.2.0`, ffa336f | `CotEditor_7.2.0.dmg` | `7df697c2108e55c1431b6f4563128e1fcb436ee56a7156df9c2846a573d42a27` |
| AltTab 11.10.2 | [lwouis/alt-tab-macos](https://github.com/lwouis/alt-tab-macos) | `v11.10.2`, 2a9cbbb | `AltTab-11.10.2.zip` | `5a2a821a83be1092df0f63d2403359ef2f7d52ad39cec36d930e4c7554cc045b` |
| Secretive 4.0.0 | [maxgoedjen/secretive](https://github.com/maxgoedjen/secretive) | `v4.0.0`, 54e0d00 | `Secretive.zip` | `877517e212938ffb7048bc7b6811e992194ba4b3eaa4dae36405b6303d1ac1fa` |
| LuLu 4.6.0 | [objective-see/LuLu](https://github.com/objective-see/LuLu) | `v4.6.0`, 8847966 | `LuLu_4.6.0.dmg` | `dae17df4829c0974376cba7d4340a6d69f0d54ab02e7f763cac81ba3f735c6f9` |
| MonitorControl 4.4.0 | [MonitorControl/MonitorControl](https://github.com/MonitorControl/MonitorControl) | `v4.4.0`, fa7ed0a | `MonitorControl.4.4.0.dmg` | `e058da598b92f6ca674f4398c0b6fa49b3b5567ccfddccf6c6a5b23c5c625612` |
| MacPass 0.8.2 | [MacPass/MacPass](https://github.com/MacPass/MacPass) | `0.8.2`, 3256bc9 | `MacPass-0.8.2.zip` | `1e130f5322329ee75ed39c921ed4ea366101cd4bfb5c495d15735db90b961a73` |
| Cinny 4.12.8 | [cinnyapp/cinny-desktop](https://github.com/cinnyapp/cinny-desktop) | `v4.12.8`, 5880060 (submodule `cinny` at 1e6412e) | `Cinny_desktop-universal.dmg` | `b869835b68555eedfb3ee1eed02283f3a456d24eecf1847f70814e72027e73b4` |
| Jan 0.8.8 | [janhq/jan](https://github.com/janhq/jan) | `v0.8.8`, not built | `Jan_0.8.8_universal.dmg` | `7467b2c06ab1d2e0812b36ca73aebcbe8377c2d89207edaba266a2a0e39f404b` |
| Jan 0.8.7 | same | `v0.8.7`, not built | `Jan_0.8.7_universal.dmg` | `bda3da88f0c799e4bbe08b95d039937e6f0d504d62b1bb79423b34aaae3aa1da` |

The seven Xcode releases hold 5,176 files and 74 Mach-O files in all.

Building also downloaded what the projects depend on:

- **Pareto Security**: 14 Swift packages, resolved on the day of the build because the project
  commits no `Package.resolved` (Alamofire 5.12.2, Cache 7.4.0, Defaults 9.0.9,
  JWTDecode.swift 2.6.3, LaunchAtLogin 5.0.2, Path.swift 1.6.0, Regex, Setapp-framework 5.5.6,
  SettingsAccess 2.1.0, swift-syntax 604.0.0, SwiftSocket, Version 2.2.1, ViewInspector 0.10.5,
  Yams).
- **CotEditor**: the 30 packages of its `Package.resolved`, among them Sparkle 2.10.1 and the
  SwiftLint build plug-in 0.65.1 (both prebuilt binaries), Yams 6.2.2, WFColorCode 4.0.2,
  swift-tree-sitter 0.10.0 and 20 tree-sitter grammars.
- **MonitorControl**: the 5 packages of its `Package.resolved` (MediaKeyTap, Settings,
  SimplyCoreAudio, Sparkle, swift-atomics); the build stopped after resolving them.
- **AltTab, Secretive, LuLu**: nothing; their dependencies are in the repository.
- **MacPass**: nothing; its Carthage dependencies were not fetched (cause 24).
- **Cinny**: the npm packages of its two lockfiles (90 and 1,058 entries) and the crates of
  `Cargo.lock` (593 entries). `npm ci` runs the install scripts of those packages.

To reproduce: put the release files and the checkouts in a folder, set `REBILD_LAB` to it
and run `measure-inspect.sh`, `measure.sh`, `measure-more.sh`, then
`measure-bytes.sh`. The scripts keep one rebuilt copy per app; with `KEEP_BUILDS=1` they keep
every copy, and `REUSE=1` then redoes only the comparisons. Mind the disk: this measurement
filled it once (see the end of this report). `summarize.py` prints the tables below from the JSON reports. The recipes
are in [recipes/](recipes); every app folder holds the reports (`inspect`, `recipe`, `verify`,
`twice`, each as Markdown and JSON, with a plain-language `*-explained.md`).

## Results

| Release | Xcode / SDK / macOS build of the release | vs this Mac | Archs | Mach-O files | Signed by |
|---|---|---|---|---|---|
| Pareto Security 1.51.0 (16009) | 27B52 / 26B118 / 26A434 | same Xcode | x86_64 arm64 | 3 | Niteo GmbH (PM784W7B8X) |
| CotEditor 7.2.0 (860) | 27B52 / 26B118 / 26B131 | same Xcode | x86_64 arm64 | 6 | Mineko IMANISHI (HT3Z3A72WZ) |
| AltTab 11.10.2 (11.10.2) | 27A9275 / 26A425 / 26B123 | other Xcode | x86_64 arm64 | 5 | Louis Pontoise (QXD7GW8FHY) |
| Secretive 4.0.0 (1.35554366823) | 27A266a / 26A425 / 26A5406e | other Xcode | x86_64 arm64 arm64e | 9 | Max Goedjen (Z72PRUAWF6) |
| LuLu 4.6.0 (4.6.0) | 17F113 / 25F70 / 26B131 | other Xcode | x86_64 arm64 | 3 | Objective-See, LLC (VBG97UB4TA) |
| MonitorControl 4.4.0 (7152) | 17A400 / 25A352 / 25G229 | other Xcode | x86_64 arm64 | 40 | Istvan Toth (299YSU96J7) |
| MacPass 0.8.2 (26031) | 13C100 / 21C46 / 20G415 | other Xcode, not built | x86_64 arm64 | 8 | Michael Starke (55SM4L4Z97) |
| Cinny 4.12.8 (4.12.8) | not an Xcode build; linked with SDK 26.5, ld 1267 | same Rust and Node, other linker and SDK | x86_64 arm64 | 1 | not signed |

| App | Release vs first rebuild | Release vs rebuild after `--auto` | Twice, same path | Twice, other path |
|---|---|---|---|---|
| Pareto Security | **different**: 7/16 files; code 1, metadata 6 | **equivalent**: 7/16 files; Mach-O 2 metadata (of 3); metadata 7 (after 2 more rebuilds) | **equivalent**: 1/16 files; Mach-O none differ (of 3); metadata 1 | **different**: 3/16 files; Mach-O 1 code, 1 metadata (of 3); code 1, metadata 2 |
| CotEditor | **different**: 11/1940 files; code 1, generated 5, resource 5 | **different**: 9/1940 files; Mach-O none differ (of 6); generated 5, resource 4 (after 1 more rebuild) | **different**: 9/1940 files; Mach-O none differ (of 6); generated 7, resource 2 | **different**: 10/1940 files; Mach-O 1 code (of 6); code 1, generated 7, resource 2 |
| AltTab | **different**: 9/134 files; Mach-O 2 code (of 5); code 2, info 1, metadata 3, resource 3 | not tried: other toolchain | **different**: 1/134 files; Mach-O none differ (of 5); resource 1 | **different**: 3/134 files; Mach-O 1 code, 1 metadata (of 5); code 1, metadata 1, resource 1 |
| Secretive | **different**: 77/1764 files; Mach-O 9 code (of 9); code 9, generated 1, info 2, metadata 61, resource 4 | not tried: other toolchain | **equivalent**: 3/1764 files; Mach-O none differ (of 9); generated 3 | **different**: 12/1764 files; Mach-O 9 code (of 9); code 9, generated 3 |
| LuLu | does not build with this Xcode: deployment target 10.15, minimum 12.0 | | | |
| MonitorControl | does not build with this Xcode: deployment target 10.14, minimum 12.0 | | | |
| MacPass | not built: needs Carthage | | | |
| Cinny | **different**: 1/3 files; Mach-O 1 code (of 1); code 1 | not tried: other linker and SDK | **identical**: 0/3 files; Mach-O none differ (of 1) | **equivalent**: 1/3 files; Mach-O 1 metadata (of 1); metadata 1 |

How to read a cell: verdict, then the files that differ out of all files in the app, then the
differing Mach-O files by category (out of all Mach-O files), then all differing files by
category. "After `--auto`" is the last rebuild of the same `verify --auto` command; rebild does
not try again when the release was built with another toolchain. "Twice" compares a first build
with a second one in the same path and with a third one in a longer path.

| App | Signed pages of the release that match the final rebuild | Release: codesign / spctl / stapler |
|---|---|---|
| Pareto Security | 1369 of 1369 (100.0%) | valid / accepted, source=Notarized Developer ID / no valid stapled ticket (the disk image carries the ticket) |
| CotEditor | 18204 of 18204 (100.0%) | valid / accepted, source=Notarized Developer ID / ticket valid |
| AltTab | 424 of 1532 (27.7%) | valid / accepted, source=Notarized Developer ID / ticket valid |
| Secretive | 1268 of 5792 (21.9%) | valid / accepted, source=Notarized Developer ID / no valid stapled ticket |
| Cinny | 326 of 8454 (3.9%): pages of the linker's own signature, the app is not signed | not signed at all / rejected, no usable signature / no ticket |

### How far from identical

`equivalent` is a verdict about code. It does not mean that the files are the same. For every
comparison of the two measurements that is identical or equivalent, and for the other
comparisons of this batch made with the release's toolchain, the table counts what differs:
the Mach-O files that are identical byte for byte once signatures are removed, the bytes that
differ in the others and what those bytes are, and the other files that differ.

| Comparison | Level | Mach-O files identical | Bytes that differ in the others | LC_UUID | other build records | path strings | anything else | Other files that differ |
|---|---|---|---|---|---|---|---|---|
| Hidden Bar 1.13.4, release vs rebuild (source root 127) | code matches, not identical | 5 of 6 | 32 | 32 | 0 | 0 | 0 | 1 generated |
| Stats 3.1.2, release vs rebuild (source root 33) | code matches, not identical | 0 of 17 | 1859 | 539 | 0 | 1320 | 0 | 1 generated |
| Stats 3.1.2, release vs rebuild (source root 33, DerivedData 89) | code matches, not identical | 6 of 17 | 1363 | 351 | 0 | 1012 | 0 | 1 generated |
| Pareto Security, release vs last rebuild | code matches, not identical | 1 of 3 | 64 | 64 | 0 | 0 | 0 | 5 metadata |
| Pareto Security, two builds, same path | code matches, not identical | 3 of 3 | 0 | 0 | 0 | 0 | 0 | 1 metadata |
| Pareto Security, two builds, other path | different | 1 of 3 | 70 | 64 | 0 | 0 | 6 | 1 metadata |
| CotEditor, release vs last rebuild | different | 6 of 6 | 0 | 0 | 0 | 0 | 0 | 5 generated, 4 resource |
| CotEditor, two builds, same path | different | 6 of 6 | 0 | 0 | 0 | 0 | 0 | 7 generated, 2 resource |
| CotEditor, two builds, other path | different | 5 of 6 | 1424 | 32 | 0 | 0 | 1392 | 7 generated, 2 resource |
| AltTab, two builds, same path | different | 5 of 5 | 0 | 0 | 0 | 0 | 0 | 1 resource |
| AltTab, two builds, other path | different | 3 of 5 | not countable: 2 slices have another size |  |  |  |  | 1 resource |
| Secretive, two builds, same path | code matches, not identical | 9 of 9 | 0 | 0 | 0 | 0 | 0 | 3 generated |
| Secretive, two builds, other path | different | 0 of 9 | not countable: 27 slices have another size |  |  |  |  | 3 generated |
| Cinny, two builds, same path | identical, byte for byte | 1 of 1 | 0 | 0 | 0 | 0 | 0 | none |
| Cinny, two builds, other path | code matches, not identical | 0 of 1 | 32 | 32 | 0 | 0 | 0 | none |

How to read it. «LC_UUID» is the 16-byte identifier the linker computes for each architecture
of a binary (one byte in sixteen can be equal by chance, hence 15). «Other build records» are
the other load commands that only describe the build (`LC_BUILD_VERSION` and its older forms).
«Path strings» are bytes inside build paths embedded in the binary, where both sides have a
string of the same length. «Anything else» is code, data, symbol tables and every other load
command. In every comparison whose level is «code matches», that last column is 0: the only
Mach-O bytes that differ are the UUID and the names of the build folders. Bytes are compared
position by position, so a pair of slices of different size cannot be counted.

`rebild compare` and `verify` now print this count in every report, and the verdict reads
«equivalent, not identical».

### Pareto Security: three rebuilds, one command

```bash
bin/rebild verify ParetoSecurity.dmg pareto-mac --recipe recipes/pareto.json --auto --out report/
```

1. First rebuild: **different**. One Mach-O file differs in code; the x86_64 slice is 8,784
   bytes longer than the release's, the arm64 slice 592 bytes.
2. rebild sees that the build resolved its Swift packages on the day of the build, reads from
   the release that it was built on 2026-11-29T15:00:22Z, moves the pins that are newer than
   that back in time (one: Yams, cause 15) and rebuilds: still **different**, now only by
   path length operands.
3. It rebuilds with a source root of 33 characters, as in the release: **equivalent**, which
   is not identical. Two binaries differ in the 64 bytes of `LC_UUID` and nowhere
   else; the other five differing files are the `BuildMachineOSBuild` key of four Info.plist
   files (26A434 on the release machine) and the asset catalog timestamp.

### CotEditor: identical binaries, different app

The first rebuild differs from the release in 33 bytes of x86_64 code and 68 bytes of arm64
code, all operands that hold a path length (cause 17). The second rebuild, in a path without
a symbolic link, with a source root of 46 characters and a DerivedData folder of 91, gives six
Mach-O files identical to the release, byte for byte: the app, the Sparkle framework and its
four helpers. The nine files that still differ:

| Files | Why | Cause |
|---|---|---|
| 5: `MainMenu.nib`, two storyboard `Info.plist`, two view controller nibs | identifiers that ibtool generates, and the order of its tables | 5 |
| `MultipleReplaceView.storyboardc/…view….nib` | one more scroll view corner view than in the release: the scroll bar preference of this Mac | 19 |
| `PrintPanelAccessory.storyboardc/…view….nib` | decimal and grouping separators swapped: the region of this Mac | 18 |
| `AppIcon.icns`, `Assets.car` | the icon is rendered at build time: 328 of 16,384 pixels differ in the 128 pixel image, by at most 4 levels of 255 | 7 |

The verdict stays `different`: rebild does not call a resource equivalent because a cause is
probable. The two preferences were not changed to check, on purpose: a measurement tool should
not need a person to change the settings of their Mac.

### Cinny: a Tauri app

Cinny Desktop 4.12.8 is a Matrix client: a web application (in the `cinny` submodule, built
with Vite) inside a Tauri 2 shell written in Rust. Its release is a universal app of three
files: `Info.plist`, an icon and one binary of 70 MB that also holds the web application. The
app is not signed with a Developer ID and not notarized: `codesign` says «not signed at all»
for the bundle and Gatekeeper rejects it; the binary carries the linker's own signature.

The recipe ([recipes/cinny.json](recipes/cinny.json)) repeats the `macos-universal` job of the
project's workflow: `npm ci` in `cinny/` and at the root, then
`tauri build --target universal-apple-darwin`.

- **Toolchain.** `.node-version` says Node 24.13.1. The workflow takes «stable» Rust, whatever
  it is that day; the release binary names the compiler commit, 58cf8f9c, which is Rust 1.99.1.
  Both were used here, and the three checks of the recipe pass.
- **One step cannot be repeated.** The last step of `tauri build` signs the updater archive
  with the maintainers' private key and fails without it. The app bundle is complete before
  that step, and the recipe accepts the failure when the app is there.
- **Build paths.** The release embeds 2,165 paths of the crates it was built from, under
  `/Users/runner/.cargo`. The recipe sets `CARGO_HOME` to a folder with a name of the same
  length. The rebuild embeds the same 2,165 paths, of the same 102 crates, under that folder.
- **Release vs rebuild: different.** `Info.plist` and the icon are identical. The binary is not:
  the arm64 slice of the rebuild is 8 bytes longer, the x86_64 slice 4,080 bytes.
- **Why, as far as rebild can tell.** `LC_BUILD_VERSION` says that the release was linked with
  the macOS SDK 26.5 and `ld` 1267, the rebuild with SDK 27.2 and `ld` 27106.1 (cause 27). The
  Rust compiler is the same, Apple's linker and SDK underneath it are not, so rebild reports
  «not verifiable on this machine» and does not try further.
- **Twice.** Three builds on this Mac took 437, 406 and 288 seconds. The second, in the same
  path, is identical to the first in all three files. The third, in another path, differs only
  in the 32 bytes of `LC_UUID` (16 per architecture). So on one machine the build carries no
  timestamp, and nothing of the build path apart from what reaches `LC_UUID`.

What rebild cannot explain yet. It compares the binary section by section and sees that
`__TEXT,__const`, where Tauri keeps the web application, has the same size in the arm64 slice
(17,786,000 bytes) and 16.8 million differing bytes. It does not unpack what is inside. A check
by hand, outside rebild: of the 203 compressed files that the rebuild embeds (16,700,470 bytes),
194 are found byte for byte inside the release binary, and 9 are not (2,113,828 bytes): one
HTML page, four JavaScript files and their four source maps (cause 28). So most of the 16.8
million bytes are the same files in another order, and part of the web application really
differs. Neither the reason for those nine files nor how much of the difference in machine
code comes from the linker was found.

### Jan: an AI app, as distributed

Jan is a desktop app to run language models on the computer or through online services. It was
not rebuilt. `rebild inspect` on `Jan_0.8.8_universal.dmg` (296.6 MB installed, 27 files):

- **Signer.** Developer ID Application: JAN AI PTE. LTD. (F8AH6NHVY5), notarized, ticket stapled.
- **Permissions.** Three executables may generate code at run time (`allow-jit`): `Jan-Desktop`,
  `bun` and `uv`. One privacy permission: devices on the local network («Jan connects to model
  servers on your local network.»). No login item, launch agent, helper or extension.
- **Bundled code.** 16 Mach-O files. Only the main one is universal; the other 15 are arm64
  only. Among them `bun` (a JavaScript runtime), `uv` (a Python package manager),
  `jan-llama-worker`, `mlx-server` and eleven `libggml` libraries.
- **AI inventory.** No model file and no tokenizer: models are downloaded later. Libraries:
  MLX and ggml (the library behind llama.cpp). No Apple machine learning framework. The files
  name 32 hosts of services that run models: OpenAI, Azure OpenAI,
  Anthropic, Google Gemini and Vertex AI, Amazon Bedrock, Mistral, Groq, Cohere, DeepSeek, xAI,
  Together, Fireworks AI, OpenRouter, Hugging Face, GitHub Models, NVIDIA NIM, Nebius AI Studio,
  Vercel AI Gateway, AIHubMix, Atlas Cloud, MiniMax, Moonshot AI, Z.ai, Zhipu AI, Alibaba Cloud
  Model Studio, Baidu Qianfan, and Ollama on the same computer.
- **Hosts.** 191 host names in all. Many belong to the bundled tools (package registries,
  documentation). The list is in [jan/inspect.md](jan/inspect.md).

`rebild changes` from 0.8.7 to 0.8.8 ([jan/changes.md](jan/changes.md)):

- Nothing changed in who signs it, what it is allowed to do, what it installs to run in the
  background, or its AI components: same two libraries, same 32 service names.
- 16 of 21 files changed once signatures are removed; the app grew from 274.7 MB to 296.6 MB.
- The ggml libraries went from 0.25.1 to 0.27.0 (two files added, two removed).
- Seven host names appeared (`eslint.org`, `mathiasbynens.github.io`, `nextjs.org`,
  `npm.jsr.io`, `oxc.rs`, `registry.yarnpkg.com`, `variants-schema.wheelnext.dev`) and two
  disappeared (`aka.ms`, `developer.mozilla.org`). They are reported as «worth reading»; by
  their names they belong to the bundled JavaScript and Python tools.

Running the tool on its first real AI app showed two faults, now fixed: host names glued to the
text that follows them in Rust binaries (`api.github.comunable`), and a list of AI services
that knew 16 of the 32 names.

### Recipes proposed from the repositories

| App | Proposed recipe | What can stand in the way |
|---|---|---|
| Pareto Security | scheme Pareto Security, args ["-clonedSourcePackagesDirPath", "SourcePackages"], settings ["CURRENT_PROJECT_VERSION=16009", "MARKETING_VERSION=1.51.0"], resolve_packages true, packages_before 2026-11-29T15:00:22Z | dependencies 2, secrets 1, signing 1, variables 2 |
| CotEditor | scheme CotEditor-Sparkle | release-process 1, schemes 1 |
| AltTab | scheme Release, action build, settings ["CURRENT_PROJECT_VERSION=11.10.2", "MARKETING_VERSION=11.10.2"] | release-process 1, schemes 1, variables 1 |
| Secretive | scheme Secretive, project Sources/Secretive.xcodeproj | schemes 1, secrets 1, signing 1, toolchain 1 |
| LuLu | scheme LuLu, workspace lulu.xcworkspace | release-process 1, schemes 1, toolchain 1 |
| MonitorControl | scheme MonitorControl | build-script 4, dependencies 1, release-process 1, toolchain 1 |
| MacPass | scheme MacPass, action build | build-script 3, release-process 1, toolchain 1 |
| Cinny | `cd cinny && npm ci`; `npm ci`; `npm run tauri build -- --bundles app --target universal-apple-darwin` (accepting the failure of the updater signing step); Node v24.13.1, Rust commit 58cf8f9c, both macOS targets | release-process 1, secrets 1, source 1, toolchain 2 |

Before this measurement `rebild recipe` missed projects in a subfolder (LuLu, Secretive), took
the first `xcodebuild archive` of a Makefile instead of the target the release workflow runs
(Pareto Security: Debug instead of Release), and did not know releases made with
`xcodebuild build` (AltTab: it proposed the scheme `Debug`). After the
changes listed at the end, the proposals for the six apps with a recipe match the recipes
written by hand in scheme, project or workspace, action, arguments and settings. Three
differences: it adds two version settings for AltTab (not tried), it leaves out the
`configuration` when the scheme already archives with it, and it does not see the environment
variable that Secretive's workflow sets before `xcodebuild` (`IDEEnableNewPackagePIFBuilder=NO`). For Cinny it now
proposes the three commands of the recipe written by hand and reads the Node version from
`.node-version` and the Rust compiler from the release binary; the two environment variables
of the recipe (`RUSTUP_TOOLCHAIN`, `CARGO_HOME`) were added by hand. It also reports that
LuLu, MonitorControl and MacPass target a macOS version this Xcode does not build for, before
anything is built.

### The first piece of a service

`rebild watch watchlist.json` was run against the 14 repositories of the two batches, without
`--fetch`: 14 of 14 latest releases found, each with exactly one file matching its pattern. The
status page it wrote is [watch/index.md](watch/index.md). Repeating the run used up the 60
lookups an hour that GitHub gives to anonymous clients; `watch` now asks through the GitHub
CLI when it is installed and signed in. The `--fetch` path (download, `changes`
against the previous release, `verify --auto`, attestation, state) is covered by a test with a
stand-in for GitHub and a small app built through a recipe; it was not run on the real
repositories, because it builds on the machine it runs on.

`rebild attest` wrote [pareto/attestation.json](pareto/attestation.json) and
[coteditor/attestation.json](coteditor/attestation.json) from the two verify reports. They are
**not signed**: see [docs/attestation-v0.1.md](../../docs/attestation-v0.1.md).

## Causes found

Numbers continue from the first report. "Checked" means a rebuild or a direct test confirmed
it; "open" means the effect is measured but its cause is not removed or not known.

### 15. Dependencies that are not pinned move after the release (checked)

Pareto Security commits no `Package.resolved`, and five of its package references follow a
branch (`main`, `spm`) instead of a version. A rebuild gets the packages of its own day.

- The release was built on 29 November 2026 at 15:00:22 UTC (the timestamp in its
  `Assets.car`). On 1 December at 19:02 UTC the commit 3f9d1c9, «Fix duplicate YAML anchor
  names (#491)», landed on the `main` branch of Yams.
- The first rebuild, on 2 December, used Yams at a2bfbce (1 December). Its binary has two
  Objective-C selectors that the release does not have, `issuedAnchorNames` and `issuedAnchors`,
  and the `__objc_methname` section of its x86_64 slice is 48 bytes longer.
- With `--packages-before 2026-11-29T15:00:22Z` rebild lets Xcode resolve the packages, then
  moves every pin that is newer than that date back: Yams to df801bc (26 May 2026), the last
  commit of `main` before the release. The other 13 packages were not newer. The code then
  matches the release.

`verify --auto` does this by itself when a build resolved packages without a resolved file and
the release has a build time.

### 16. The build number is the number of commits (checked in the Makefile, value taken from the release)

Pareto Security's Makefile sets `CURRENT_PROJECT_VERSION` to the commit count plus the version
as a number: 16009 is 909 commits plus 15100. A shallow clone has one commit. The recipe passes
the two values of the release (`CURRENT_PROJECT_VERSION=16009`, `MARKETING_VERSION=1.51.0`), and
`rebild recipe` now proposes them when CI computes the version. This is cause 10 again: a value
that depends on the clone.

### 17. Several build folders, each with its own length (checked)

In CotEditor the path length operands of cause 2 differ from the release by three amounts:
30 (17 operands), 22 (11) and 59 (5). They are three folders:

| Folder | Seen by the compiler in the first rebuild | Length | Length in the release |
|---|---|---|---|
| the app's sources | `/tmp/rebild/src/` | 16 | 46 |
| its local Swift packages (`Packages/`) | `/private/tmp/rebild/src/` | 24 | 46 |
| packages checked out in DerivedData | `/private/tmp/rebild/DerivedData/` | 32 | 91 |

The first two are the same folder: `/tmp` is a symbolic link to `/private/tmp`, Xcode passes
one spelling for the app and Swift Package Manager resolves the other for local packages. No
folder name can give both the length 46. rebild now takes each amount as one folder, moves the
build to `/Users/Shared/rebild`, which has one spelling, and sets the length of the source root
(`--root-length 46`) and of the DerivedData folder (`--derived-length 91`). With all three
lengths equal the binaries are identical, `LC_UUID` included. Why the UUID then matches is
cause 29.

### 18. The region of the build machine is compiled into a storyboard (measured, not removed)

CotEditor's print panel storyboard holds two separator strings of a number formatter. The
release has `.` then `,`; all four rebuilds on this Mac have `,` then `.`. This Mac's region
writes decimals with a comma (its `AppleLocale` carries a region override). The region is
a system setting and was not changed. rebild reports it as a hint (`locale`), not as a verdict.

### 19. Scroll bars again: a corner view (measured, not removed)

In CotEditor's multiple replace storyboard the release nib references one scroll view corner
view, every rebuild on this Mac two. This Mac always shows scroll bars, and a scroll view with
both scroll bars visible has a corner between them. It is cause 8 in another form (there, a
width 17 points smaller). The preference was not changed. rebild reports it as a hint
(`scroll-bars`). For this nib rebild also cannot yet show that two builds on this Mac hold the
same objects: their tables come in an order its comparison does not undo, so «twice, same path»
counts it as a resource difference.

### 20. Entitlements that need a provisioning profile stop a rebuild (checked)

Secretive, CotEditor and LuLu declare entitlements that Xcode only accepts with the developer's
provisioning profile: signed ad hoc, the build stops with «requires a provisioning profile».
rebild now builds once more without the entitlements file (`CODE_SIGN_ENTITLEMENTS=`) and
says so. Entitlements are stored in the signature, which is removed before comparing; CotEditor's
binaries built this way are identical to the release.

### 21. Package plug-ins wait for a person (checked)

CotEditor runs SwiftLint as a Swift package build plug-in. Xcode asks a person to trust a
plug-in the first time; without one, `xcodebuild` stops at «Validate plug-in». rebild now
builds once more with `-skipPackagePluginValidation -skipMacroValidation`, as CI systems do,
and says so.

### 22. A deployment target that the new Xcode no longer builds for (checked)

LuLu targets macOS 10.15, MonitorControl 10.14, MacPass 10.13. Xcode 27.2 builds for 12.0 to
27.2 and stops before compiling anything. Their releases were built with Xcode 17F113, 17A400
and 13C100. For these projects the Xcode of the release is not only needed to get the same
code, it is needed to build at all. `rebild recipe` reads the range from the installed SDK and
reports this without building.

### 23. A release that is not an archive (checked)

AltTab's `scripts/build_app.sh` makes the release with `xcodebuild -scheme Release`, a plain
build, and takes the app from the build products. A recipe can now say `"action": "build"`.

### 24. An older dependency manager (not run)

MacPass gets five dependencies through Carthage (KeePassKit 3.2.1, KissXML, TransformerKit,
HNHUi 6.0, Sparkle 1.27.1) and one through a git submodule (DDHotKey). Carthage was not
installed and was not on the list of approved downloads, so MacPass was not built. With an
Xcode 13 release and a 10.13 deployment target it could not have been verified here anyway.

### 25. Once in a while ibtool lays out a view differently (measured, open)

AltTab builds Sparkle 1 from source. In one of four builds of the same source on this Mac, a
view of `SUUpdatePermissionPrompt.nib` has the frame `{{0, 4}, {437, 59}}`; in the other three,
and in the release, it has `{437, 59}`. Nothing else differs between two builds in the same
path. What made that one build different is not known.

### 26. The icon again, now with the same macOS (measured, cause 7 still open)

CotEditor was built with the same Xcode and on the same macOS build (26B131) as this Mac, and
its icon still differs from the release in 328 of 16,384 pixels (128 pixel image), 1,358 of
65,536 (256) and 11 of 1,024 (32), by at most 4 levels of 255. The macOS version is therefore
not what changes the rendering; the hardware remains a candidate. Pareto Security, which has
no Icon Composer icon, shows no such difference.

### 27. For an app not built with Xcode, Apple's linker and SDK are still part of the toolchain (checked)

Cinny's recipe pins what the project pins, Node and Rust, and both match the release. The
binary still records, in `LC_BUILD_VERSION` of its arm64 slice, the SDK and the linker of the
machine that built it: SDK 26.5 and `ld` 1267 for the release, SDK 27.2 and `ld` 27106.1 here.
The release workflow runs on `macos-latest`, whatever Xcode that image has. rebild now reads
both values from the two binaries, lists them as toolchain, and treats the release as not
verifiable on this machine. AltTab and Secretive show the same pair of values for their
other Xcode (SDK 27.0, `ld` 27037.1).

### 28. Part of the embedded web application differs (measured, open)

Nine of the 203 files that Cinny's rebuild embeds are not in the release binary: `index.html`,
four JavaScript files and their source maps. The other 194, among them fonts, sounds, images,
WebAssembly and style sheets, are there byte for byte. Three builds on this Mac give the same
nine files, so it is not chance. What differs on the release machine was not found; candidates
that were not tested are environment variables that the web build reads and the version of npm.

### 29. LC_UUID follows the lengths of the build paths, not their names (checked)

Asked after the first draft of this report: why are CotEditor's binaries identical to the
release, UUID included, when in every other app the UUID changed with the build path
(cause 4)? It is not a setting of CotEditor's project.

- **What Xcode does.** In all nine apps built in the two measurements, every link command has
  `-Xlinker -reproducible` (CotEditor: 110 of 110 link commands; Hidden Bar and Rectangle 4 of
  4; Stats 32 of 32; Pareto Security 30 of 30).
- **What that flag changes** ([uuid-experiment.sh](uuid-experiment.sh), output in
  [bytes/uuid-experiment.txt](bytes/uuid-experiment.txt)). A linked binary first carries debug
  notes: the path of every object file, its modification time and the path of its source. A
  release is stripped of them, but the UUID is computed before. One small C program was
  compiled and linked in three folders, two seconds apart, and stripped:

  | Linker flags | `aaaa` vs `bbbb` (same length, other name) | `aaaa` vs `cccccccc` (4 characters longer) |
  |---|---|---|
  | default | other UUID, 16 bytes differ | other UUID, 16 bytes differ |
  | `-reproducible` | **same UUID, 0 bytes differ** | other UUID, 16 bytes differ |

  With `-reproducible` the linker leaves the contents of the notes (names, times) out of the
  UUID. Their size stays in: the string table is 128 bytes for the two short names and 136 for
  the long one, and that size is written in the load commands.
- **In an Xcode build** the source files are under the source root and the object files under
  DerivedData. With both lengths equal to the release's, the notes have the same size and the
  UUID is the same, whatever the folders are called. In the first measurement only the source
  root was matched, so the UUID still differed.
- **CotEditor** is the one app where the release shows both lengths (cause 17).
- **Checked on a second project, Stats.** Its release embeds source paths under
  `/Users/<10 characters>/Projects/stats/`. Xcode's default DerivedData folder for that user and
  project is 89 characters long. Rebuilt in `/Users/Shared/rebild` with a source root of 33 and
  a DerivedData folder of 89 characters: the 6 binaries that differed from the release only in
  `LC_UUID` are now identical, byte for byte. The other 11 embed path strings, which are content:
  they differ in 1,012 bytes of path strings and 351 bytes of `LC_UUID`, and in nothing else.
  With only the source root matched, the same comparison had 17 of 17 binaries differing, in
  1,859 bytes (539 of `LC_UUID`, 1,320 of path strings).

So a release whose binaries embed no build path can be rebuilt to identical binaries by anyone
who knows two numbers. For Pareto Security, Hidden Bar and Rectangle the second number is not
known: nothing in those releases records the length of the DerivedData folder.

## What this measurement does not show

- It ran on one Mac, by the author, not in a clean virtual machine.
- Five of the seven Xcode apps could not be verified: four need another Xcode (27.1, a 27.0
  beta, 17.x), one also needs Carthage. Nothing here says that they do or do not match.
- CotEditor's last two resource causes (18, 19) are read from the files; they were not
  confirmed by rebuilding with the other region and scroll bar preference.
- `--packages-before` picks, for a version pin, the highest tag of the same major version
  before the date. That is an approximation of the project's own version rule. In this
  measurement only a branch pin had to move.
- The build time of a release comes from its asset catalog. An app without one (AltTab) gives
  no date.
- Moving the build to `/Users/Shared/rebild` and the folder lengths are inferred from operands;
  CotEditor's binaries then matched byte for byte, which confirms them for CotEditor. For Stats
  the DerivedData length was a guess from the user name in its paths, confirmed the same way.
- rebild finds the length of the DerivedData folder only when the release shows it. For an
  equivalent result without it (Pareto Security, Hidden Bar) the UUID stays different.
- The byte counts compare normalized copies: signatures removed, and universal files rewritten
  with every slice at a 16 KiB boundary. They say nothing about the signed files as distributed,
  which only the developer's certificate can produce.
- Cinny was rebuilt with the Rust and Node of its release but with another Apple linker and
  SDK. rebild does not unpack the web application embedded in a Tauri binary, so it cannot say
  whether that part is the same.
- Jan was not rebuilt. `inspect` and `changes` read what the files declare and contain; a host
  name in a file is not proof that the app connects to it.
- `watch --fetch` and the attestations were tested, not operated: no release was processed
  end to end from GitHub, and nothing is signed.
- The model functions (`--llm-command`) were again tested with stand-in commands only.

## The disk

During this measurement the Mac's disk filled up and a test run failed with «No space left on
device». The builds had left their work directories behind: about 3.5 GB for each universal
Cinny build, 5 GB for CotEditor's DerivedData, and a copy of every rebuilt app for every
comparison. rebild now refuses to start a build with less than 20 GB free (`--min-free-gb`),
deletes its work directory after every build (`--keep-workdir` keeps it), keeps one rebuilt
copy per `verify` and none of the copies `twice` builds (`--keep-builds` keeps them all), and
points compilers at a temporary folder inside the work directory. The tests do the same, after
leaving thousands of empty folders of clang in the system's temporary folder. At the end of
the measurement the laboratory folder holds 1.6 GB: 0.4 GB of releases, 0.4 GB of sources and
0.8 GB of reports, logs and one rebuilt copy per app.

## Changes to rebild made during this measurement

| Seen in | Change | Test |
|---|---|---|
| Pareto Security | `--packages-before DATE`; `verify --auto` moves unpinned packages back to the release's build time, read from `Assets.car` | `test_pins_move_back_to_a_date` |
| CotEditor | several path lengths in one binary; `--derived-length`; `--auto` moves the build out of `/private/tmp` when one folder has two spellings | covered by the measurement; `test_path_length_immediate` for the operands |
| CotEditor, Secretive, LuLu | a failed build is repeated without the entitlements file, or without the plug-in trust prompt, and the report says so | covered by the measurement |
| CotEditor | hints `scroll-bars` and `locale` for nib differences | `test_build_machine_settings_are_hinted`, `test_real_change` |
| AltTab, Secretive, Cinny | when the release was built with another toolchain, `verify` says «not verifiable on this machine» and does not try further; the SDK and linker in `LC_BUILD_VERSION` count as toolchain | `test_sdk_in_binary_only_is_equivalent` |
| AltTab, Pareto Security, LuLu, Secretive | recipes: `action`, `args`, `resolve_packages`, `packages_before`, `env` for xcodebuild; the app named like the scheme is taken from an archive with several apps | `test_project_in_a_subfolder_makefile_and_old_deployment_target`, `test_release_made_with_xcodebuild_build` |
| all seven | `recipe` finds projects in subfolders and workspaces, Makefile targets, releases made with `xcodebuild build`, unpinned packages, versions computed in CI, deployment targets below the SDK's minimum | the same two tests |
| Jan | host names glued to the next string are cleaned; 17 more AI services; `changes` lists the files added and removed | `test_glued_host_names`, `test_changes_lists_facts` |
| Cinny | the Tauri proposal of `recipe` reads the workflow, the Node version file and the release; `inspect` names the Rust compiler commit of a binary; recipe toolchain checks run in the recipe's environment | `test_tauri_proposal_reads_the_release_and_the_workflow` |
| all comparisons | `compare` counts the bytes that differ in Mach-O files by what they are (LC_UUID, other build records, path strings, anything else) and the other differing files by category; the verdict reads «equivalent, not identical» | `test_sdk_in_binary_only_is_equivalent`, `test_same_length_build_path_is_equivalent` |
| the disk | free space check before a build; work directories, earlier attempts and the copies of `twice` are deleted; `TMPDIR` inside the work directory | `test_build_refuses_a_full_disk_and_can_keep_its_workdir`, `test_recipe_build_and_twice`, `test_verify_auto_matches_the_release_path_length` |
| service | `watch`, `attest`, the SHA-256 and build time of a release in `inspect` | `test_watch_looks_then_fetches`, `test_attest_writes_an_unsigned_statement`, `test_watch_refuses_names_that_are_not_names` |
