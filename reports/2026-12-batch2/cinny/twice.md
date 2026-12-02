# rebild twice: recipe

Source: `src/cinny-desktop`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild-c | ok | 437.0 |
| run 2, same path | /private/tmp/rebild-c | ok | 405.8 |
| run 3, other path | /private/tmp/rebild-c-elsewhere/a/much/longer/path | ok | 288.1 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | identical | 0 of 3 | 0 of 1 |  |
| other path (run 1 vs run 3) | equivalent | 1 of 3 | 1 of 1 | macho-metadata |

## same path (run 1 vs run 2)

**Verdict: identical: every file is byte for byte the same after removing signatures**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/Cinny.app | run2/Cinny.app |
| Version | 4.12.8 (4.12.8) | 4.12.8 (4.12.8) |
| Xcode (DTXcode / DTXcodeBuild) | None / None | None / None |
| SDK (DTSDKBuild) | None | None |
| Build machine (BuildMachineOSBuild) | None | None |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | code object is not signed at all / rejected, source=no usable signature / no valid stapled ticket | code object is not signed at all / rejected, source=no usable signature / no valid stapled ticket |
| Nested bundles | 0 | 0 |
| Mach-O files | 1 | 1 |
| Build path roots in the main binary | none | none |

## Summary

3 files in run1. 3 identical, 0 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 1 differ. Categories: none.

Mach-O files, byte for byte after removing signatures: 1 of 1 identical. Other files that differ: none.

Removed before comparing: 1 signatures in run1, 1 in run2; files none (run1) and none (run2).

Signed pages: the code signatures in run1 hash 8455 pages of 1 binary slices. Recomputed over run2: 8454 of the 8454 pages after the load commands match, and 0 of the 1 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 8455 pages of 1 binary slices. Recomputed over run1: 8454 of the 8454 pages after the load commands match, and 0 of the 1 pages that hold the header and load commands (signing changes those).

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 3 | 0 | 0 | 0 | identical |

## other path (run 1 vs run 3)

**Verdict: equivalent, not identical: no code differs, but some bytes do; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/Cinny.app | run3/Cinny.app |
| Version | 4.12.8 (4.12.8) | 4.12.8 (4.12.8) |
| Xcode (DTXcode / DTXcodeBuild) | None / None | None / None |
| SDK (DTSDKBuild) | None | None |
| Build machine (BuildMachineOSBuild) | None | None |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | code object is not signed at all / rejected, source=no usable signature / no valid stapled ticket | code object is not signed at all / rejected, source=no usable signature / no valid stapled ticket |
| Nested bundles | 0 | 0 |
| Mach-O files | 1 | 1 |
| Build path roots in the main binary | none | none |

## Summary

3 files in run1. 2 identical, 1 different, 0 only in run1, 0 only in run3. Mach-O: 1 of 1 differ. Categories: metadata 1.

Mach-O files, byte for byte after removing signatures: 0 of 1 identical. In the other 1, 32 bytes differ: 32 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 0 anywhere else. Other files that differ: none.

Removed before comparing: 1 signatures in run1, 1 in run3; files none (run1) and none (run3).

Signed pages: the code signatures in run1 hash 8455 pages of 1 binary slices. Recomputed over run3: 8454 of the 8454 pages after the load commands match, and 0 of the 1 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 8455 pages of 1 binary slices. Recomputed over run1: 8454 of the 8454 pages after the load commands match, and 0 of the 1 pages that hold the header and load commands (signing changes those).

## Causes

1. **macho-metadata**: Mach-O files that differ only in UUID or build version load commands

   ```
   [
     "Contents/MacOS/cinny"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 3 | 1 | 0 | 0 | equivalent |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/cinny | mach-o | metadata | x86_64: 35464072 vs 35464072 bytes; load commands LC_UUID / arm64: 34628944 vs 34628944 bytes; load commands LC_UUID |
