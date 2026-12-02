# rebild twice: Thaw

Source: `src/Thaw`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 163.5 |
| run 2, same path | /private/tmp/rebild | ok | 156.7 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 151.6 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | equivalent | 1 of 109 | 0 of 8 | generated |
| other path (run 1 vs run 3) | different | 4 of 109 | 3 of 8 | path-length, code, generated |

## same path (run 1 vs run 2)

**Verdict: equivalent: no code differs; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/Thaw.app | run2/Thaw.app |
| Version | 2.1.0 (63) | 2.1.0 (63) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 7 | 7 |
| Mach-O files | 8 | 8 |
| Build path roots in the main binary | none | none |

## Summary

109 files in run1. 108 identical, 1 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 8 differ. Categories: generated 1.

Removed before comparing: 8 signatures in run1, 8 in run2; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarCaptureService.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarItemService.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarCaptureService.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarItemService.xpc/Contents/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 4734 pages of 16 binary slices. Recomputed over run2: 4713 of the 4713 pages after the load commands match, and 1 of the 21 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 4734 pages of 16 binary slices. Recomputed over run1: 4713 of the 4713 pages after the load commands match, and 1 of the 21 pages that hold the header and load commands (signing changes those).

## Causes

1. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 48 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/CompactSlider_CompactSlider.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/XPCServices/MenuBarCaptureService.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/XPCServices/MenuBarItemService.xpc | 2 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 1 generated rendition names (pixel data not compared) |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/Thaw.app | run3/Thaw.app |
| Version | 2.1.0 (63) | 2.1.0 (63) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 7 | 7 |
| Mach-O files | 8 | 8 |
| Build path roots in the main binary | none | none |

## Summary

109 files in run1. 105 identical, 4 different, 0 only in run1, 0 only in run3. Mach-O: 3 of 8 differ. Categories: code 3, generated 1.

Removed before comparing: 8 signatures in run1, 8 in run3; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarCaptureService.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarItemService.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarCaptureService.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarItemService.xpc/Contents/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 4734 pages of 16 binary slices. Recomputed over run3: 4705 of the 4713 pages after the load commands match, and 1 of the 21 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 4734 pages of 16 binary slices. Recomputed over run1: 4705 of the 4713 pages after the load commands match, and 1 of the 21 pages that hold the header and load commands (signing changes those).

## Causes

1. **path-length**: In x86_64, the only code differences are `mov edx, imm32` operands that all differ by -29: the source paths of run1 are -29 characters shorter (Swift passes the source path length to swift_isEscapingClosureAtFileLocation). Rebuild with a source root of matching length (--root-length)

   ```
   {
     "files": [
       "Contents/MacOS/Thaw",
       "Contents/XPCServices/MenuBarCaptureService.xpc/Contents/MacOS/MenuBarCaptureService",
       "Contents/XPCServices/MenuBarItemService.xpc/Contents/MacOS/MenuBarItemService"
     ],
     "delta": -29
   }
   ```
2. **code**: 3 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/Thaw": [
       "__TEXT,__text"
     ],
     "Contents/XPCServices/MenuBarCaptureService.xpc/Contents/MacOS/MenuBarCaptureService": [
       "__TEXT,__text"
     ],
     "Contents/XPCServices/MenuBarItemService.xpc/Contents/MacOS/MenuBarItemService": [
       "__TEXT,__text"
     ]
   }
   ```
3. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 48 | 2 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/CompactSlider_CompactSlider.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/XPCServices/MenuBarCaptureService.xpc | 2 | 1 | 0 | 0 | different |
| Contents/XPCServices/MenuBarItemService.xpc | 2 | 1 | 0 | 0 | different |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/Thaw | mach-o | code | x86_64: 13219616 vs 13219616 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 12579824 vs 12579824 bytes; changed __TEXT,__text; load commands LC_UUID |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 1 generated rendition names (pixel data not compared) |
| Contents/XPCServices/MenuBarCaptureService.xpc/Contents/MacOS/MenuBarCaptureService | mach-o | code | x86_64: 322560 vs 322560 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 334344 vs 334344 bytes; changed __TEXT,__text; load commands LC_UUID |
| Contents/XPCServices/MenuBarItemService.xpc/Contents/MacOS/MenuBarItemService | mach-o | code | x86_64: 1027712 vs 1027712 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 1044656 vs 1044656 bytes; changed __TEXT,__text; load commands LC_UUID |
