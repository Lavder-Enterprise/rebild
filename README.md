# rebild

[![tests](https://github.com/Lavder-Enterprise/rebild/actions/workflows/tests.yml/badge.svg)](https://github.com/Lavder-Enterprise/rebild/actions/workflows/tests.yml)

Check the Mac apps you depend on: were they built from their published source code, and what
changed in the last update?

A Developer ID signature tells you who signed an app. It does not tell you that the app
matches the code on GitHub, or what an update quietly added. Linux distributions and F-Droid
check the first routinely; for Mac apps only a few projects do, each with its own script.
rebild is a general tool for it, meant for people who look after the computers of a small
organization and for the maintainers of the apps they use.

It answers three questions:

1. **Verified.** Does the download match its public source? rebild rebuilds the app, removes
   Apple's signatures and the notarization ticket from both copies, compares them file by
   file, architecture by architecture and Mach-O section by section, and says why they differ:
   toolchain, build path, a script that wrote into Info.plist, values the build tools generate
   at random, a prebuilt dependency, or code. It also checks the release's own signature
   against the rebuild, page by page. (`verify`, `twice`, `compare`)
2. **Changed.** What changed between two versions, as distributed? Who signs the app, what it
   is allowed to do, what it installs to run in the background, which hosts it names, which
   AI models and services it carries. No source needed, so it works for closed apps too.
   (`changes`, `inspect`)
3. **Explained.** What does a report mean in plain words? (`explain`)

And a first piece of a service around them: `watch` follows a list of apps and checks every
new release, `attest` turns a result into a machine-readable statement about the release file.

rebild reports facts. It does not call an app safe or unsafe, it does not scan your Mac and
it is not an antivirus: it checks that an app is what its source and its previous version
say it is. If harmful code is in the public source, rebild will say that the download matches.

Status: prototype (December 2026). Measured on twelve open source apps built with Xcode, one
built with Tauri and one AI app: see [reports/2026-12](reports/2026-12/README.md) and
[reports/2026-12-batch2](reports/2026-12-batch2/README.md). Of the five releases built with
the Xcode of the measuring Mac, none differs from its rebuild in code. That is «equivalent»,
not «identical»: the reports count the bytes that still differ.

## Which apps

- **Comparing, inspecting and listing changes** work on any macOS `.app` bundle, however it
  was built: rebild opens `.app`, `.zip` and `.dmg` files and does not care whether the app
  comes from Xcode, Electron, Tauri, PyInstaller, Qt or a Makefile.
- **Rebuilding** uses `xcodebuild archive` by default. Any other build system works through a
  recipe (below) that lists the build commands. One real app that is not built with Xcode was
  rebuilt through a recipe so far: Cinny, a Tauri app (Rust and Node), see the second report.
  Electron, PyInstaller and Qt apps were not tried.

## Requirements

- macOS with the toolchain that built the release. For Xcode apps `rebild inspect` reads the
  Xcode, SDK and macOS builds from the release's Info.plist, and `verify` warns when this Mac
  has other ones; for recipes, the recipe states the toolchain and rebild checks it.
- Python 3.9 or later. No third-party packages.
- Optional: the GitHub CLI (`gh`), to check a release's build provenance attestation.

## Usage

```bash
bin/rebild inspect Stats.dmg
```

```bash
bin/rebild verify Stats.dmg ~/src/stats --scheme Stats --auto --out report/
```

```bash
bin/rebild changes Stats-3.1.1.dmg Stats-3.1.2.dmg --out changes/
```

```bash
bin/rebild explain report/verify.json
```

| Command | What it does |
|---|---|
| `inspect <app\|zip\|dmg>` | Version, toolchain, architectures, signer, CDHash, `codesign --verify`, `spctl --assess` and `stapler validate`, the disk image's top-level items, nested code; then what the app is allowed to do (entitlements, privacy permissions), what it installs to run in the background, the system frameworks it links, the hosts its files name, and its AI components |
| `changes <old> <new>` | What changed between two versions as distributed, with the changes worth reading first. Files are compared after removing signatures |
| `verify <release> <src>` | `inspect` + `build` (with the release's architectures) + `compare`, with warnings when the toolchain differs. `--auto` rebuilds again when what stands in the way is something rebild can line up: Swift packages that the project does not pin (moved back to the day the release was built), then the lengths of the build paths. `--attestation OWNER/REPO` also checks the release's GitHub build provenance and its source commit |
| `twice <src>` | Builds three times: twice in the same path, once in another path. Measures the project's own determinism, independently of any release |
| `compare <a> <b>` | Normalizes both copies, explains every difference, counts the bytes that differ in the Mach-O files by what they are, and recomputes the page hashes signed in each copy over the other |
| `build <src>` | Copies the source to a fixed path (`/private/tmp/rebild/src`) and builds it there: `xcodebuild archive` with a fixed DerivedData path and `-onlyUsePackageVersionsFromResolvedFile`, or the commands of a recipe. When the build fails only because nobody is there to trust a package plug-in, or because the entitlements need the developer's provisioning profile, it builds once more without that step and says so |
| `recipe <src>` | Proposes a build recipe from the project's Xcode schemes (also in subfolders and workspaces), CI workflows, Makefile targets, release scripts and build phases, and lists what can stand in the way of reproducing the release. Builds nothing |
| `explain <report.json>` | Says what a report means in plain words |
| `watch <watchlist.json>` | Looks up the latest GitHub release of every app in a list and says which ones are new. With `--fetch` it downloads each new release and its source at the tag, runs `changes` against the previous release and `verify --auto`, and writes a status page (`index.md`, `index.json`) |
| `attest <verify.json>` | Writes an unsigned in-toto Statement v1: the release file's SHA-256 as subject, the verify result as predicate ([docs/attestation-v0.1.md](docs/attestation-v0.1.md)) |

Every command prints Markdown, or JSON with `--json`; `--out DIR` also writes both to files.
`compare` and `verify` exit with 0 when the apps are identical or equivalent, 1 when they
differ, 2 on errors. `changes` exits with 0 unless `--fail-on-notable` is given.

Useful options for `build`, `twice` and `verify`:

- `--scheme`, `--project`, `--workspace`, `--configuration`, `--setting KEY=VALUE` for Xcode.
- `--recipe FILE` builds with a recipe; without it, rebild uses `rebild.json` at the source
  root when there is one.
- `--sign adhoc` (default) lets Xcode sign with the ad-hoc identity wherever the project
  signs, and leaves unsigned the targets the project does not sign. `--sign none` sets
  `CODE_SIGNING_ALLOWED=NO`; the linker then adds its own signature to every arm64 binary and
  moves its code by 16 bytes, so the rebuild cannot match a signed release.
- `--root-length N` names the source copy so that the source root path has N characters.
  Swift embeds source paths, and sometimes only their length, into the code. Building with a
  root of the same length as the release's makes everything else line up. `verify --auto`
  finds the length (from the paths embedded in the release, or from the code operands that
  differ) and rebuilds with it; `verify --match-path` does the first of the two up front.
- `--derived-length N` does the same for the DerivedData folder, where Xcode checks out Swift
  packages: the length of their paths is compiled into the code too. When the operands differ
  by several amounts, `verify --auto` takes each amount as one folder and sets both lengths.
  Under `/private/tmp` the compiler sees the app's sources as `/tmp/...` and local Swift
  packages as `/private/tmp/...`, two lengths for one folder; `--auto` then builds in
  `/Users/Shared/rebild`, which has one spelling.
- Disk space. A build writes several gigabytes. rebild does not start one with less than
  20 GB free (`--min-free-gb N`, or `REBILD_MIN_FREE_GB`), deletes its work directory when the
  build ends (`--keep-workdir` keeps it, to look inside), and keeps only what a report needs:
  `verify` the last rebuilt copy, `twice` none of the copies it built (`--keep-builds` keeps
  them all; `--reuse` needs them).
- `--packages-before DATE` is for projects that commit no `Package.resolved` or follow a
  branch: rebild lets Xcode resolve the packages, then moves every pin that is newer than
  the date back to what it was then (the last commit of the branch before the date, or the
  highest version tag of the same major version before it), and builds with those. `verify`
  reads the date from the release: the timestamp in its asset catalog.

## Recipes

A recipe is a JSON file that tells rebild how a project builds its release, for apps that are
not built with a plain `xcodebuild archive`, or that need fixed settings. Projects can ship it
as `rebild.json` at the root of their repository. Two forms:

```json
{
  "commands": ["npm ci", "npm run make -- --arch=universal"],
  "app": "out/*/MyApp.app",
  "env": {"SOURCE_DATE_EPOCH": "1764547200"},
  "toolchain": [
    {"command": "node --version", "expect": "v22.11.0"},
    {"command": "xcodebuild -version", "expect": "Build version 27B52"}
  ],
  "notes": "How the maintainers build the release."
}
```

```json
{
  "xcodebuild": {"scheme": "Hidden Bar", "configuration": "Release-Direct", "settings": ["KEY=VALUE"]}
}
```

More keys of `xcodebuild`, for projects that do not release with a plain archive:
`project` or `workspace` (relative to the source root), `action` (`"build"` when the release
is the product of `xcodebuild build`), `args` (extra xcodebuild options, for example
`["-clonedSourcePackagesDirPath", "SourcePackages"]`; relative paths are relative to the source
copy), `resolve_packages` (`true` when no `Package.resolved` is committed) and
`packages_before` (a date, see `--packages-before`). `env` and `toolchain` work in both forms.
The recipes used for the measurements are in
[reports/2026-12-batch2/recipes](reports/2026-12-batch2/recipes).

- `commands` run one after the other with `/bin/sh -c` in the source copy, which is also in
  `$REBILD_SOURCE`; the build stops at the first failure. `app` is a glob, relative to the
  source root, that must match exactly one `.app`.
- `env` adds environment variables. `toolchain` lists commands whose output must contain the
  expected text; a mismatch is reported in `build.json` and as a `verify` warning.
- A recipe runs commands from the source tree, like any build: read it before you run it.

`rebild recipe <src> --release <file>` writes a first version for you. It reads how the
project builds its own release and reports what it found: the scheme and configuration the
release workflow archives (through the Makefile target it runs, when there is one), a release
made with `xcodebuild build`, build steps that run in actions outside the repository, secrets
that are not about signing, build phases that read git or the clock, tools that are not
pinned, packages that are not pinned or follow a branch, a version number computed in CI, a
deployment target that the installed Xcode no longer builds for, a missing release workflow.
`--write FILE` saves the proposed recipe.

## Watching releases

```bash
bin/rebild watch watchlist.json
```

```bash
bin/rebild watch watchlist.json --fetch --state ~/rebild-watch
```

```json
{"apps": [
  {"name": "coteditor", "repo": "coteditor/CotEditor", "asset": "CotEditor_*.dmg", "scheme": "CotEditor-Sparkle"},
  {"name": "pareto", "repo": "ParetoSecurity/pareto-mac", "asset": "ParetoSecurity.dmg", "recipe": "recipes/pareto.json"},
  {"name": "jan", "repo": "janhq/jan", "asset": "Jan_*_universal.dmg"}
]}
```

- Each app has a `name`, a GitHub `repo`, an `asset` (a pattern that must match exactly one
  file of the release) and, to be rebuilt, a `scheme` or a `recipe` (a path relative to the
  watchlist; `project`, `workspace`, `configuration` and `submodules` are optional). An app
  with neither is only compared with its previous release, which is all a closed app allows.
- Without `--fetch` nothing is downloaded: rebild asks the GitHub API for the latest release
  and marks it `new` or `processed`.
- With `--fetch`, each new release goes into a new, empty folder `<state>/<app>/<tag>/`:
  the release file (its SHA-256 is checked against the one GitHub lists), the source cloned
  at the tag, `changes/` against the release processed before, `verify/`, and an unsigned
  `attestation.json`. The state is saved after every app.
- `index.md` and `index.json` in the state folder are the status page: latest release, status,
  changes worth reading, rebuild verdict. [An example](reports/2026-12-batch2/watch/index.md),
  from a run without `--fetch`.
- Building runs the project's own build scripts. Run `watch --fetch` where that is acceptable:
  a virtual machine, not the Mac you work on.

`rebild attest` writes the statement by itself for any `verify` report. It is **not signed**:
see [docs/attestation-v0.1.md](docs/attestation-v0.1.md) for the predicate and for what a
signature will add.

## What "equal" means

Before comparing, rebild removes from both copies what only exists because of signing:

1. `codesign --remove-signature` on every Mach-O file;
2. `_CodeSignature/` directories, `Contents/CodeResources` (the stapled notarization ticket)
   and `embedded.provisionprofile`;
3. the `__LINKEDIT` vmsize, which still reflects the removed signature, is set to the file
   size rounded to 16 KiB, the rule `codesign` itself follows;
4. universal files are rewritten with every slice at a 16 KiB boundary, because `codesign`
   moves slices when it signs.

Then every difference gets a category:

| Category | Meaning |
|---|---|
| `metadata` | Build machine bookkeeping: Info.plist `DT*` and `BuildMachineOSBuild` keys, `LC_UUID` and `LC_BUILD_VERSION` when nothing else in the binary changed, the asset catalog header, files that differ only by the Xcode or SDK build string |
| `build-path` | A Mach-O file whose only changed bytes are embedded build paths of the same length |
| `generated` | Identical once values that the build tools generate are masked: storyboard UUIDs, the order of a nib's connection and object tables, asset rendition names ending in `<UUID>-<pid>-<time>`, arm64 stubs that load another GOT slot bound to the same symbol |
| `info` | Other Info.plist values: version, build number, keys written by build scripts |
| `code` | Any other change in a Mach-O file |
| `resource` | Any other file |
| `structure` | A file present on one side only, a different file type, or different permission bits |

The verdict is `identical` when nothing differs, `equivalent` when only `metadata`,
`build-path` and `generated` differences remain, and `different` otherwise. These are three
levels and rebild keeps them apart:

- **identical**: every byte of every file is the same once signatures are removed;
- **equivalent**: the code matches, the files do not. An equivalent rebuild cannot reproduce
  the release's file hashes or CDHash, but no instruction and no resource content differs;
- **different**: anything else, also when every binary is identical and one image differs.

Because equivalent is not identical, every report counts what is left: how many Mach-O files
are identical byte for byte, how many bytes differ in the others and what they are (`LC_UUID`,
other load commands that record the build, build path strings, anything else), and which other
files differ, by category. In the measurements so far, every equivalent comparison has 0
bytes in «anything else».

`LC_UUID` is the last thing between equivalent and identical binaries. Xcode links with
`-reproducible`, and then the UUID depends on the lengths of the paths of the source and
object files, not on their names: with the source root and the DerivedData folder as long as
the release's (`--root-length`, `--derived-length`), binaries that embed no path come out
identical. See cause 29 in the second report. The report lists the causes, a verdict per
nested bundle (for example `Sparkle.framework: identical`) and every differing file with the
Mach-O sections that changed.

### Checking against the release's signature

A Developer ID signature stores a hash of every page of each binary. Before removing the
signatures, rebild reads those hashes and recomputes them over the other copy's unsigned
files. The pages that hold the header and load commands are counted apart, because signing
changes them. When every other page matches, the developer's own signature covers the bytes
you rebuilt.

## What `inspect` and `changes` read

Everything comes from the files as distributed:

- **Signer**: team, certificate, hardened runtime, notarization ticket, Gatekeeper's answer.
- **Permissions**: the entitlements signed into each executable and the privacy permissions
  declared in Info.plist, with their meaning (microphone, location, control of other apps...).
- **Background code**: login items, launch agents and daemons, privileged helpers, system
  extensions, app extensions, XPC services.
- **Components**: nested bundles and their versions, public and private system frameworks.
- **Hosts**: host names in URLs found in any file, and the update feed.
- **AI components**: model files (Core ML, GGUF, safetensors, ONNX, TensorFlow Lite, PyTorch)
  with size, SHA-256 and the metadata the file carries; on-device ML frameworks and libraries
  (Core ML, MLX, llama.cpp, ONNX Runtime...); names of AI services (OpenAI, Anthropic, Gemini,
  Mistral, Hugging Face, a local Ollama...) and the files that name them.
  `inspect --hf OWNER/REPO` says whether a model file is byte for byte a file published in
  that Hugging Face repository.

A name in a file is not proof of use, and a name built at run time is not found. `changes`
marks as worth reading the changes in signer, permissions, background code, hosts and AI
components; it lists the rest below them.

## Plain words, and where a language model fits

`rebild explain` turns a report into a short text for a person who is not a programmer. The
text is generated from the report with fixed rules, so it says nothing the report does not say.

A language model can help in two places, and only there:

- `explain --llm-command CMD --language Italian` pipes the text and the facts to a command of
  your choice (a local model or a remote one) and adds its rewrite under a clear label, with a
  list of any number it wrote that is not in the report.
- `recipe --llm-command CMD` asks for a second recipe proposal from the same material. rebild
  validates it (no signing settings, no downloads) and reports it. It is never run.

The result of a check never depends on a model: a model proposes and explains, the bytes
decide, and whatever a model proposes is tested by a rebuild. rebild works the same without
one. Both model paths are tested with stand-in commands only so far.

## Limits

- **Same toolchain.** A rebuild matches only with the Xcode (or compiler, Node, Python...)
  that built the release. rebild tells you which one the release used, warns when yours
  differs and then reports «not verifiable on this machine» instead of trying further; it does
  not install toolchains. Older and beta Xcode versions need an Apple ID. A project whose
  deployment target is below what the installed Xcode supports does not build at all. For
  apps not built with Xcode, the Apple linker and SDK underneath the compiler count too:
  rebild reads them from `LC_BUILD_VERSION`.
- **Dependencies.** Swift packages are taken from the committed `Package.resolved`. When
  there is none, `--packages-before` approximates the versions of the release's day; it reads
  git history, not the project's version rules. Carthage and CocoaPods projects were not tried.
- **Public build only.** Everything the build needs must be in the source and the recipe. A
  release that depends on secrets, private repositories, settings kept in a CI service or in
  an external workflow, or files on the maintainer's machine cannot be rebuilt by others.
  Signing certificates are not needed: rebild removes the signatures.
- **No App Store apps.** iOS apps from the App Store are encrypted by Apple (FairPlay) and
  cannot be compared. Mac App Store apps are re-signed by Apple and were not tested; rebild is
  meant for apps distributed outside the stores.
- **One Mac, no virtual machine yet.** rebild builds in a fixed path on the current Mac, with
  whatever package caches the user has.
- **Build paths.** Paths fully embedded in a release (for example `/Users/<developer>/…`)
  can be matched in length, not in content, unless you can create the same directory.
- **Resources.** Compiled nibs (NIBArchive) are compared as object graphs; ignoring the order
  of a nib's bookkeeping tables is strong evidence, not a proof, of the same graph. Icons
  (`.icns`) are compared pixel by pixel. Asset catalogs are compared through
  `assetutil --info`: names, sizes and digests of the renditions, not their pixels.
- **The build machine's preferences.** At least two settings of the user (scroll bar
  visibility and the region, with its decimal separator) change what ibtool compiles. rebild
  does not control them; it names them as hints (`scroll-bars`, `locale`) when a nib differs
  in that way, and leaves the verdict `different`.
- **Unattended builds.** When a build stops because nobody is there to trust a package
  plug-in, or because entitlements need the developer's provisioning profile, rebild builds
  once more without that step and says so in the report. Plug-ins and macros then run
  without Xcode's trust prompt: one more reason to build where that is acceptable.
- **Not signed.** `attest` writes statements that nobody signed, and `watch` has only been
  run against GitHub without downloading.
- **What an app does.** `inspect` and `changes` read declarations and names in files. They do
  not run the app, and they do not replace a review of its code or behavior.
- **Code that does the same thing.** Apart from the GOT slot choice, any changed instruction
  is reported as `code`, even when the program behaves the same.
- Extended attributes are not compared.

## Roadmap

What a prototype does not give, and the project still needs:

- builds in a clean macOS virtual machine with the exact Xcode of each release, and with the
  region and appearance settings under control: 7 of the 12 Xcode apps measured so far were
  built with an Xcode that the measuring Mac does not have;
- many more apps, starting from the ones that small organizations use for sensitive work
  (password managers, messengers, VPN clients), chosen with them;
- recipes tried on real Electron, PyInstaller and Qt apps, and on more Tauri apps; Carthage
  and CocoaPods projects; a way to compare the web application embedded in a Tauri binary;
- the public service: `watch` and `attest` are its first piece. Still missing: running
  `watch --fetch` on a schedule in virtual machines, signing the statements (Sigstore), a
  transparency log, and a page that anyone can check and re-run;
- work with maintainers to go from equivalent to identical: fixed build paths, detached
  signatures, scripts that do not depend on the clone;
- support for these file formats in diffoscope.

## Prior art

rebild builds on what a few projects already do for their own apps. No code was copied from
them; where an idea comes from one of them, the source says so.

| Project | What it does | What rebild takes from it |
|---|---|---|
| [Electrum](https://github.com/spesmilo/electrum/blob/master/contrib/osx/README.md) (MIT) | `compare_dmg` checks that a release DMG holds the same top-level items as an unsigned build, then `codesign_replay.py` copies the release signatures onto the unsigned app and compares a manifest of every file, symlink and permission bit | The list of a disk image's top-level items, permission bits in the comparison, and the `__LINKEDIT` vmsize rule, which its source documents from Apple's `codesign_alloc.cpp` |
| [Secluso](https://github.com/secluso/core/blob/main/releases/README.md) | Its macOS verifier checks the signed release with `codesign`, `spctl` and `stapler`, then recomputes the stable CodeDirectory page hashes over the unsigned local build | The same three Gatekeeper checks in `inspect`, and the signed page check in `compare` |
| [Bitcoin Core](https://github.com/bitcoin/bitcoin/blob/master/contrib/guix/README.md) and [signapple](https://github.com/achow101/signapple) | Build macOS binaries reproducibly with Guix from Linux, and attach the Apple signature as a detached signature | The idea that the signature is a separate layer to remove before comparing; a detached signature is how a maintainer could publish a release that anyone can reproduce bit for bit |
| [diffoscope](https://diffoscope.org) and [issue #313](https://salsa.debian.org/reproducible-builds/diffoscope/-/issues/313) | Compares build outputs of any kind; on Mach-O files, code signatures and padding get in the way (issue opened in 2022 by the App Fair project, which rebuilt iOS and macOS apps to verify them) | The normalization steps above address exactly those signatures and paddings |
| [cdhash-verify](https://github.com/mthburnsbarber-web/cdhash-verify) | Uses the CDHash as the identity of a signed binary | `inspect` prints the CDHash of each architecture |
| [rebuilderd](https://github.com/kpcyrd/rebuilderd) and [OSS Rebuild](https://github.com/google/oss-rebuild) | Independent rebuilders for Linux distributions and for package registries, which publish what they verified | Recipes, and machine-readable reports meant to be published |
| [Thaw](https://github.com/thaw-app/Thaw/blob/development/docs/VERIFYING_RELEASES.md) | Publishes Sigstore signatures and GitHub build provenance attestations for its releases | `verify --attestation` runs `gh attestation verify` and compares the attested commit with the rebuilt source |

## Tests

```bash
python3 -m unittest discover -s tests
```

The tests build tiny universal C programs with clang, wrap them in app bundles, sign,
staple a fake ticket, zip and pack them in disk images, build through a recipe, encode
synthetic nibs, icons and model files, compare two versions, move package pins back in small
git repositories, watch a stand-in for GitHub through two releases, write an attestation, and
check the results. They run on GitHub's macOS runners at every push, with whatever Xcode the
runner has.

## License

Apache License 2.0, see [LICENSE](LICENSE). Copyright 2026 Lavder Enterprise.
