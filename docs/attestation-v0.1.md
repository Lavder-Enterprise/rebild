# rebild rebuild attestation, predicate v0.1

`rebild attest <verify.json>` writes an [in-toto Statement v1](https://github.com/in-toto/attestation/blob/main/spec/v1/statement.md)
about one release file. The subject is the file as distributed, named by its SHA-256. The
predicate is what `rebild verify` found when it rebuilt the app from source and compared the
two.

**The statement is not signed.** `predicate.signed` is always `false` in this version.
An unsigned statement is a record that anyone can recompute, not a proof of who made it.
Signing it (a DSSE envelope, for example through Sigstore) is the job of the public service
that will run rebild; see the roadmap in the README. Do not treat a file produced by this
command as an attestation in the sense of SLSA or of `gh attestation verify`.

Predicate type: `https://github.com/Lavder-Enterprise/rebild/blob/main/docs/attestation-v0.1.md`

## Example

```bash
bin/rebild verify ParetoSecurity.dmg ~/src/pareto-mac --recipe pareto.json --auto --out report/
bin/rebild attest report/verify.json --release ParetoSecurity.dmg \
  --source-uri git+https://github.com/ParetoSecurity/pareto-mac@1.51.0 --out report/
```

```json
{
  "_type": "https://in-toto.io/Statement/v1",
  "subject": [{"name": "ParetoSecurity.dmg", "digest": {"sha256": "f78dc971…"}}],
  "predicateType": "https://github.com/Lavder-Enterprise/rebild/blob/main/docs/attestation-v0.1.md",
  "predicate": {
    "verifier": {"id": "https://github.com/Lavder-Enterprise/rebild", "version": "0.2.0"},
    "signed": false,
    "verdict": "equivalent",
    "app": {"name": "Pareto Security.app", "bundleId": "niteo.co.Pareto", "version": "1.51.0", "build": "16009",
            "architectures": ["x86_64", "arm64"], "cdhash": {"x86_64": "…", "arm64": "…"}},
    "release": {"signedBy": "Developer ID Application: Niteo GmbH (PM784W7B8X)", "teamId": "PM784W7B8X",
                "gatekeeper": {"codesign_verify": "valid", "spctl": "accepted, source=Notarized Developer ID", "stapler": "…"},
                "toolchain": {"DTXcodeBuild": "27B52", "DTSDKBuild": "26B118", "BuildMachineOSBuild": "26A434"},
                "built": "2026-11-29T15:00:22Z"},
    "source": {"uri": "git+https://github.com/ParetoSecurity/pareto-mac@1.51.0", "commit": "271ceb00…"},
    "rebuild": {"started": "2026-12-02T08:49:58+0100", "seconds": 94.4,
                "recipe": {"xcodebuild": {"scheme": "Pareto Security", "configuration": "Release", "action": "archive"}},
                "toolchain": {"Xcode": "27.2", "DTXcodeBuild": "27B52", "DTSDKBuild": "26B118", "BuildMachineOSBuild": "26B131"},
                "toolchainMatches": true, "sourceRootLength": 33,
                "packages": [{"identity": "yams", "version": null, "revision": "df801bc4…"}],
                "packagesPinned": true, "packagesBefore": "2026-11-29T15:00:22Z", "attempts": 3},
    "comparison": {"files": 16, "identical": 9, "different": 7, "onlyInRelease": 0, "onlyInRebuild": 0,
                   "machOFiles": 3, "machODifferent": 2, "byCategory": {"metadata": 7},
                   "causes": ["toolchain", "macho-metadata", "assets"],
                   "signedPages": {"matching": 1369, "total": 1369}},
    "warnings": ["…"]
  }
}
```

## Subject

| Field | Meaning |
|---|---|
| `name` | File name of the release as distributed (`.zip` or `.dmg`) |
| `digest.sha256` | SHA-256 of that file. With `--release FILE` it is computed from the file and must match the report |

An app folder has no single digest, so a report made from a `.app` folder cannot be attested.

## Predicate

| Field | Meaning |
|---|---|
| `verifier.id`, `verifier.version` | The tool and its version |
| `signed` | `false`: this version never signs |
| `verdict` | `identical`: every file matches after removing signatures. `equivalent`: no code differs, only toolchain bookkeeping, build path strings of the same length, or identifiers generated at build time. `different`: anything else. `build-failed`: the source did not build |
| `app` | Name, bundle identifier, version, build number, architectures and CDHash of each architecture, read from the release |
| `release.signedBy`, `release.teamId` | Who signed the release |
| `release.gatekeeper` | What `codesign --verify`, `spctl --assess` and `stapler validate` said about the release |
| `release.toolchain` | The Xcode, SDK and macOS builds recorded in the release's Info.plist |
| `release.built` | Build time of the release, from the timestamp in its asset catalog, when it has one |
| `source.uri` | Where the source is (given with `--source-uri`; rebild does not check it) |
| `source.commit` | The commit of the checkout that was rebuilt |
| `rebuild.recipe` | How it was built: the xcodebuild scheme, configuration and action, or the commands of a recipe |
| `rebuild.toolchain`, `rebuild.toolchainMatches` | The toolchain of the rebuild, and whether it is the one of the release (`null` when the release does not say). When `false`, a `different` verdict says nothing about the source |
| `rebuild.sourceRootLength` | Length of the source path during the build; Swift compiles path lengths into the code |
| `rebuild.packages`, `rebuild.packagesPinned`, `rebuild.packagesBefore` | The Swift packages used, whether a committed `Package.resolved` pinned them, and the date they were moved back to when it did not |
| `rebuild.attempts` | How many rebuilds `verify --auto` needed |
| `comparison` | File counts, differing files by category, the causes rebild named, and how many of the page hashes in the release's own signature match the rebuild (outside the header pages). `null` when the build failed |
| `warnings` | The warnings of the verify report |

## What a consumer should check

1. The SHA-256 of the file you downloaded equals `subject[0].digest.sha256`.
2. `rebuild.toolchainMatches` is `true`; otherwise the verdict is not about the source.
3. `verdict` is `identical` or `equivalent`.
4. Who made the statement. Unsigned, that is a matter of where you got it from; this is the part
   a signature will replace.

The predicate says that the release matches a build of that source commit. It does not say that
the source is safe.
