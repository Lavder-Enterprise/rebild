# rebild twice: Maccy

Source: `src/Maccy`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 65.8 |
| run 2, same path | /private/tmp/rebild | ok | 54.6 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 103.7 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | different | 3 of 391 | 1 of 6 | generated, resources |
| other path (run 1 vs run 3) | different | 3 of 391 | 1 of 6 | path-length, code, generated, resources |

## same path (run 1 vs run 2)

**Verdict: different: see the causes below**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/Maccy.app | run2/Maccy.app |
| Version | 2.8.0 (63) | 2.8.0 (63) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 7 | 7 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

391 files in run1. 388 identical, 3 different, 0 only in run1, 0 only in run2. Mach-O: 1 of 6 differ. Categories: generated 2, resource 1.

Removed before comparing: 6 signatures in run1, 6 in run2; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 1085 pages of 12 binary slices. Recomputed over run2: 1069 of the 1071 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 1085 pages of 12 binary slices. Recomputed over run1: 1069 of the 1071 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

## Causes

1. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/MacOS/Maccy",
     "Contents/Resources/Assets.car"
   ]
   ```
2. **resources**: 1 other files differ

   ```
   [
     "Contents/Resources/Metadata.appintents/extract.actionsdata"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 276 | 3 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/Defaults_Defaults.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/KeyboardShortcuts_KeyboardShortcuts.bundle | 18 | 0 | 0 | 0 | identical |
| Contents/Resources/Settings_Settings.bundle | 40 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/Maccy | mach-o | generated | x86_64: same / arm64: 2465904 vs 2465904 bytes; changed __TEXT,__objc_stubs, __TEXT,__stubs; load commands LC_UUID / the linker loads a different GOT slot bound to the same symbol |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/Metadata.appintents/extract.actionsdata | file | resource | 9171 vs 9171 bytes, 6 bytes differ; same JSON once the order of list elements is ignored |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/Maccy.app | run3/Maccy.app |
| Version | 2.8.0 (63) | 2.8.0 (63) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 7 | 7 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

391 files in run1. 388 identical, 3 different, 0 only in run1, 0 only in run3. Mach-O: 1 of 6 differ. Categories: code 1, generated 1, resource 1.

Removed before comparing: 6 signatures in run1, 6 in run3; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 1085 pages of 12 binary slices. Recomputed over run3: 1062 of the 1071 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 1085 pages of 12 binary slices. Recomputed over run1: 1062 of the 1071 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

## Causes

1. **path-length**: In x86_64, the only code differences are `mov edx, imm32` operands that all differ by -29: the source paths of run1 are -29 characters shorter (Swift passes the source path length to swift_isEscapingClosureAtFileLocation). Rebuild with a source root of matching length (--root-length)

   ```
   {
     "files": [
       "Contents/MacOS/Maccy"
     ],
     "delta": -29
   }
   ```
2. **code**: 1 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/Maccy": [
       "__TEXT,__objc_stubs",
       "__TEXT,__stubs",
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
4. **resources**: 1 other files differ

   ```
   [
     "Contents/Resources/Metadata.appintents/extract.actionsdata"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 276 | 3 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/Defaults_Defaults.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/KeyboardShortcuts_KeyboardShortcuts.bundle | 18 | 0 | 0 | 0 | identical |
| Contents/Resources/Settings_Settings.bundle | 40 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/Maccy | mach-o | code | x86_64: 2501080 vs 2501080 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 2465904 vs 2465904 bytes; changed __TEXT,__objc_stubs, __TEXT,__stubs, __TEXT,__text; load commands LC_UUID |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/Metadata.appintents/extract.actionsdata | file | resource | 9171 vs 9171 bytes, 9 bytes differ; same JSON once the order of list elements is ignored |
