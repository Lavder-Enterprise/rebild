# rebild twice: recipe

Source: `src/pareto-mac`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 94.4 |
| run 2, same path | /private/tmp/rebild | ok | 100.1 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 87.5 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | equivalent | 1 of 16 | 0 of 3 | assets |
| other path (run 1 vs run 3) | different | 3 of 16 | 2 of 3 | path-length, code, macho-metadata, assets |

## same path (run 1 vs run 2)

**Verdict: equivalent, not identical: no code differs, but some bytes do; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/Pareto Security.app | run2/Pareto Security.app |
| Version | 1.51.0 (16009) | 1.51.0 (16009) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | In architecture: arm64 / rejected / no valid stapled ticket | In architecture: arm64 / rejected / no valid stapled ticket |
| Nested bundles | 4 | 4 |
| Mach-O files | 3 | 3 |
| Build path roots in the main binary | none | none |

## Summary

16 files in run1. 15 identical, 1 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 3 differ. Categories: metadata 1.

Mach-O files, byte for byte after removing signatures: 3 of 3 identical. Other files that differ: 1 metadata.

Removed before comparing: 3 signatures in run1, 3 in run2; files Contents/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 1392 pages of 6 binary slices. Recomputed over run2: 1383 of the 1383 pages after the load commands match, and 0 of the 9 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 1392 pages of 6 binary slices. Recomputed over run1: 1383 of the 1383 pages after the load commands match, and 0 of the 9 pages that hold the header and load commands (signing changes those).

## Causes

1. **assets**: Asset catalogs differ only in their header

   ```
   {
     "Contents/Resources/Assets.car": {
       "header": {
         "Timestamp": [
           1796197611,
           1796197980
         ]
       },
       "assets": [
         42,
         42
       ],
       "renditions": "identical"
     }
   }
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 7 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/LaunchAtLoginHelper.app | 3 | 0 | 0 | 0 | identical |
| Contents/Resources/Alamofire_Alamofire.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/Cache_Cache.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/Defaults_Defaults.bundle | 2 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Resources/Assets.car | asset-catalog | metadata | header keys Timestamp; identical |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/Pareto Security.app | run3/Pareto Security.app |
| Version | 1.51.0 (16009) | 1.51.0 (16009) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | In architecture: arm64 / rejected / no valid stapled ticket | In architecture: arm64 / rejected / no valid stapled ticket |
| Nested bundles | 4 | 4 |
| Mach-O files | 3 | 3 |
| Build path roots in the main binary | none | none |

## Summary

16 files in run1. 13 identical, 3 different, 0 only in run1, 0 only in run3. Mach-O: 2 of 3 differ. Categories: code 1, metadata 2.

Mach-O files, byte for byte after removing signatures: 1 of 3 identical. In the other 2, 70 bytes differ: 64 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 6 anywhere else. Other files that differ: 1 metadata.

Removed before comparing: 3 signatures in run1, 3 in run3; files Contents/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 1392 pages of 6 binary slices. Recomputed over run3: 1381 of the 1383 pages after the load commands match, and 0 of the 9 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 1392 pages of 6 binary slices. Recomputed over run1: 1381 of the 1383 pages after the load commands match, and 0 of the 9 pages that hold the header and load commands (signing changes those).

## Causes

1. **path-length**: In x86_64, the only code differences are `mov edx, imm32` operands that all differ by -29: the source paths of run1 are -29 characters shorter (Swift passes the source path length to swift_isEscapingClosureAtFileLocation). Rebuild with a source root of matching length (--root-length)

   ```
   {
     "files": [
       "Contents/MacOS/Pareto Security"
     ],
     "delta": -29
   }
   ```
2. **code**: 1 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/Pareto Security": [
       "__TEXT,__text"
     ]
   }
   ```
3. **macho-metadata**: Mach-O files that differ only in UUID or build version load commands

   ```
   [
     "Contents/MacOS/ParetoSecurityHelper"
   ]
   ```
4. **assets**: Asset catalogs differ only in their header

   ```
   {
     "Contents/Resources/Assets.car": {
       "header": {
         "Timestamp": [
           1796197611,
           1796198068
         ]
       },
       "assets": [
         42,
         42
       ],
       "renditions": "identical"
     }
   }
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 7 | 3 | 0 | 0 | different |
| Contents/Library/LoginItems/LaunchAtLoginHelper.app | 3 | 0 | 0 | 0 | identical |
| Contents/Resources/Alamofire_Alamofire.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/Cache_Cache.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/Defaults_Defaults.bundle | 2 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/Pareto Security | mach-o | code | x86_64: 4428032 vs 4428032 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 4347880 vs 4347880 bytes; changed __TEXT,__text; load commands LC_UUID |
| Contents/MacOS/ParetoSecurityHelper | mach-o | metadata | x86_64: 38616 vs 38616 bytes; load commands LC_UUID / arm64: 75488 vs 75488 bytes; load commands LC_UUID |
| Contents/Resources/Assets.car | asset-catalog | metadata | header keys Timestamp; identical |
