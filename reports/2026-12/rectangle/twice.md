# rebild twice: Rectangle

Source: `src/Rectangle`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 43.1 |
| run 2, same path | /private/tmp/rebild | ok | 42.1 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 43.6 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | equivalent | 5 of 151 | 0 of 6 | generated |
| other path (run 1 vs run 3) | different | 6 of 151 | 1 of 6 | path-length, code, generated |

## same path (run 1 vs run 2)

**Verdict: equivalent: no code differs; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/Rectangle.app | run2/Rectangle.app |
| Version | 2.0.5 (112) | 2.0.5 (112) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 5 | 5 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

151 files in run1. 146 identical, 5 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 6 differ. Categories: generated 5.

Removed before comparing: 6 signatures in run1, 6 in run2; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 1020 pages of 12 binary slices. Recomputed over run2: 1006 of the 1006 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 1020 pages of 12 binary slices. Recomputed over run1: 1006 of the 1006 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

## Causes

1. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car",
     "Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/LogViewer.storyboardc/Info.plist",
     "Contents/Resources/LogViewer.storyboardc/LogViewController.nib",
     "Contents/Resources/LogViewer.storyboardc/LogWindowController.nib"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 79 | 5 | 0 | 0 | equivalent |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/MASShortcut_MASShortcut.bundle | 17 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/LogViewer.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/LogViewer.storyboardc/LogViewController.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/LogViewer.storyboardc/LogWindowController.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/Rectangle.app | run3/Rectangle.app |
| Version | 2.0.5 (112) | 2.0.5 (112) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 5 | 5 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

151 files in run1. 145 identical, 6 different, 0 only in run1, 0 only in run3. Mach-O: 1 of 6 differ. Categories: code 1, generated 5.

Removed before comparing: 6 signatures in run1, 6 in run3; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 1020 pages of 12 binary slices. Recomputed over run3: 1004 of the 1006 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 1020 pages of 12 binary slices. Recomputed over run1: 1004 of the 1006 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

## Causes

1. **path-length**: In x86_64, the only code differences are `mov edx, imm32` operands that all differ by -29: the source paths of run1 are -29 characters shorter (Swift passes the source path length to swift_isEscapingClosureAtFileLocation). Rebuild with a source root of matching length (--root-length)

   ```
   {
     "files": [
       "Contents/MacOS/Rectangle"
     ],
     "delta": -29
   }
   ```
2. **code**: 1 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/Rectangle": [
       "__TEXT,__text"
     ]
   }
   ```
3. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car",
     "Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/LogViewer.storyboardc/Info.plist",
     "Contents/Resources/LogViewer.storyboardc/LogViewController.nib",
     "Contents/Resources/LogViewer.storyboardc/LogWindowController.nib"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 79 | 6 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/MASShortcut_MASShortcut.bundle | 17 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/Rectangle | mach-o | code | x86_64: 2343776 vs 2343776 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 2026608 vs 2026608 bytes; changed __TEXT,__text; load commands LC_UUID |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/LogViewer.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/LogViewer.storyboardc/LogViewController.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/LogViewer.storyboardc/LogWindowController.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
