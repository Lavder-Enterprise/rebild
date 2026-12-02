# rebild twice: recipe

Source: `src/CotEditor`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 282.6 |
| run 2, same path | /private/tmp/rebild | ok | 246.0 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 218.0 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | different | 9 of 1940 | 0 of 6 | generated, nibs, resources |
| other path (run 1 vs run 3) | different | 10 of 1940 | 1 of 6 | path-length, code, generated, nibs, resources |

## same path (run 1 vs run 2)

**Verdict: different: see the causes below**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/CotEditor.app | run2/CotEditor.app |
| Version | 7.2.0 (860) | 7.2.0 (860) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 12 | 12 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

1940 files in run1. 1931 identical, 9 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 6 differ. Categories: generated 7, resource 2.

Mach-O files, byte for byte after removing signatures: 6 of 6 identical. Other files that differ: 7 generated, 2 resource.

Removed before comparing: 6 signatures in run1, 6 in run2; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 18219 pages of 12 binary slices. Recomputed over run2: 18204 of the 18204 pages after the load commands match, and 1 of the 15 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 18219 pages of 12 binary slices. Recomputed over run1: 18204 of the 18204 pages after the load commands match, and 1 of the 15 pages that hold the header and load commands (signing changes those).

## Causes

1. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car",
     "Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/Info.plist",
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/NSViewController-uzB-9o-Idl.nib",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/Info.plist",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/NSViewController-bU7-R8-ocO.nib",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/bU7-R8-ocO-view-abc-de-fgh.nib"
   ]
   ```
2. **nibs**: 1 compiled nibs differ in their object graph

   ```
   {
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/uzB-9o-Idl-view-8CD-v6-nsP.nib": [
       "              NSSecondItem -> #135",
       "              NSSecondItem -> #145"
     ]
   }
   ```
3. **resources**: 1 other files differ

   ```
   [
     "Contents/Resources/Metadata.appintents/extract.actionsdata"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 1696 | 9 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_CharacterInfo.bundle | 39 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_FileEncoding.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_LineEnding.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_StringUtils.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/MacUI_ControlUI.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/MacUI_Shortcut.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/Syntax_SyntaxFormat.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/Syntax_SyntaxParsers.bundle | 48 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/NSViewController-uzB-9o-Idl.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/uzB-9o-Idl-view-8CD-v6-nsP.nib | nib | resource | objects [439, 439]; first difference:               NSSecondItem -> #135 /               NSSecondItem -> #145 |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/NSViewController-bU7-R8-ocO.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/bU7-R8-ocO-view-abc-de-fgh.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/Metadata.appintents/extract.actionsdata | file | resource | 2571 vs 2571 bytes, 2 bytes differ; same JSON once the order of list elements is ignored |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/CotEditor.app | run3/CotEditor.app |
| Version | 7.2.0 (860) | 7.2.0 (860) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 12 | 12 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

1940 files in run1. 1930 identical, 10 different, 0 only in run1, 0 only in run3. Mach-O: 1 of 6 differ. Categories: code 1, generated 7, resource 2.

Mach-O files, byte for byte after removing signatures: 5 of 6 identical. In the other 1, 1424 bytes differ: 32 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 1392 anywhere else. Other files that differ: 7 generated, 2 resource.

Removed before comparing: 6 signatures in run1, 6 in run3; files Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 18219 pages of 12 binary slices. Recomputed over run3: 18157 of the 18204 pages after the load commands match, and 1 of the 15 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 18219 pages of 12 binary slices. Recomputed over run1: 18157 of the 18204 pages after the load commands match, and 1 of the 15 pages that hold the header and load commands (signing changes those).

## Causes

1. **path-length**: In x86_64, the only code differences are `mov edx, imm32` operands that all differ by -29: the source paths of run1 are -29 characters shorter (Swift passes the source path length to swift_isEscapingClosureAtFileLocation). Rebuild with a source root of matching length (--root-length)

   ```
   {
     "files": [
       "Contents/MacOS/CotEditor"
     ],
     "delta": -29
   }
   ```
2. **code**: 1 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/CotEditor": [
       "__TEXT,__objc_stubs",
       "__TEXT,__stubs",
       "__TEXT,__text"
     ]
   }
   ```
3. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car",
     "Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/Info.plist",
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/NSViewController-uzB-9o-Idl.nib",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/Info.plist",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/NSViewController-bU7-R8-ocO.nib",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/bU7-R8-ocO-view-abc-de-fgh.nib"
   ]
   ```
4. **nibs**: 1 compiled nibs differ in their object graph

   ```
   {
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/uzB-9o-Idl-view-8CD-v6-nsP.nib": [
       "              NSSecondItem -> #135",
       "              NSSecondItem -> #222"
     ]
   }
   ```
5. **resources**: 1 other files differ

   ```
   [
     "Contents/Resources/Metadata.appintents/extract.actionsdata"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 1696 | 10 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_CharacterInfo.bundle | 39 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_FileEncoding.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_LineEnding.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_StringUtils.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/MacUI_ControlUI.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/MacUI_Shortcut.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/Syntax_SyntaxFormat.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/Syntax_SyntaxParsers.bundle | 48 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/CotEditor | mach-o | code | x86_64: 58584944 vs 58584944 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 58859888 vs 58859888 bytes; changed __TEXT,__objc_stubs, __TEXT,__stubs, __TEXT,__text; load commands LC_UUID |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/NSViewController-uzB-9o-Idl.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/uzB-9o-Idl-view-8CD-v6-nsP.nib | nib | resource | objects [439, 439]; first difference:               NSSecondItem -> #135 /               NSSecondItem -> #222 |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/NSViewController-bU7-R8-ocO.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/bU7-R8-ocO-view-abc-de-fgh.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/Metadata.appintents/extract.actionsdata | file | resource | 2571 vs 2571 bytes, 239 bytes differ; same JSON once the order of list elements is ignored |
