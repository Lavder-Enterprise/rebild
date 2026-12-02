# rebild verify: Rectangle.app 2.0.5

**Toolchain warnings**

- rebuild with --root-length 37 (this rebuild's source root has 16 characters), or use --auto

## Rebuild

|  |  |
|---|---|
| Source | src/Rectangle @ 1a48978e7d3a5a83d1a0c2aa20d94c8ab7ff5dc1 |
| Recipe | none (xcodebuild) |
| Scheme | Rectangle |
| Work directory | /private/tmp/rebild |
| Result | ok |
| Seconds | 43.1 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project /private/tmp/rebild/src/Rectangle.xcodeproj -scheme Rectangle -destination generic/platform=macOS -archivePath /private/tmp/rebild/archive/Rectangle.xcarchive -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO
```

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| masshortcut | None | b92c12ab2af9 | https://github.com/rxhanson/MASShortcut |
| sparkle | 2.10.1 | ab7d71291238 | https://github.com/sparkle-project/Sparkle |

## Comparison

**Verdict: different: see the causes below**

|  | release | rebuild |
|---|---|---|
| Input | Rectangle/Rectangle2.0.5.zip | rebuild/Rectangle.app |
| Version | 2.0.5 (112) | 2.0.5 (112) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Ryan Hanson (XSYZ3E4B7D) | adhoc (team not set) |
| Notarization ticket | yes | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / ticket valid | valid / rejected / no valid stapled ticket |
| Nested bundles | 5 | 5 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

151 files in release. 143 identical, 8 different, 0 only in release, 0 only in rebuild. Mach-O: 1 of 6 differ. Categories: code 1, generated 4, resource 3.

Removed before comparing: 6 signatures in release, 6 in rebuild; files Contents/CodeResources, Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/, Contents/Resources/MASShortcut_MASShortcut.bundle/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 1020 pages of 12 binary slices. Recomputed over rebuild: 1004 of the 1006 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 1020 pages of 12 binary slices. Recomputed over release: 1004 of the 1006 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

## Causes

1. **path-length**: In x86_64, the only code differences are `mov edx, imm32` operands that all differ by 21: the source paths of release are 21 characters longer (Swift passes the source path length to swift_isEscapingClosureAtFileLocation). Rebuild with a source root of matching length (--root-length)

   ```
   {
     "files": [
       "Contents/MacOS/Rectangle"
     ],
     "delta": 21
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
     "Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/LogViewer.storyboardc/Info.plist",
     "Contents/Resources/LogViewer.storyboardc/LogViewController.nib",
     "Contents/Resources/LogViewer.storyboardc/LogWindowController.nib"
   ]
   ```
4. **nibs**: 1 compiled nibs differ in their object graph

   ```
   {
     "Contents/Resources/LogViewer.storyboardc/PiU-lX-bsA-view-ptq-Cu-Bka.nib": [
       "                        NS.bytes = str:{480, 270}",
       "                        NS.bytes = str:{463, 270}"
     ]
   }
   ```
5. **assets**: Asset catalogs differ in their renditions

   ```
   {
     "Contents/Resources/Assets.car": {
       "header": {
         "Timestamp": [
           1795188158,
           1796147957
         ]
       },
       "assets": [
         148,
         148
       ],
       "renditions": "5 renditions differ after masking generated names",
       "changed": [
         {
           "name": "AppIcon128x128_NSAppearanceNameSystem_<generated>.png",
           "fields": [
             "SizeOnDisk"
           ]
         },
         {
           "name": "AppIcon256x256_NSAppearanceNameSystem_<generated>.png",
           "fields": [
             "SizeOnDisk"
           ]
         },
         {
           "name": "AppIcon512x512_NSAppearanceNameSystem_<generated>.png",
           "fields": [
             "SizeOnDisk"
           ]
         },
         {
           "name": "AppIcon1024x1024_NSAppearanceNameSystem_<generated>.png",
           "fields": [
             "SizeOnDisk"
           ]
         },
         {
           "name": "ZZZZPackedAsset-2.0.0-gamut0",
   ```
6. **icons**: Icon images differ in their pixels (rendered at build time)

   ```
   {
     "Contents/Resources/AppIcon.icns": [
       "ic07: 380 of 16384 pixels, largest difference 2 of 255",
       "ic11: 14 of 1024 pixels, largest difference 1 of 255",
       "ic13: 1553 of 65536 pixels, largest difference 3 of 255"
     ]
   }
   ```

## Components

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 79 | 8 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/MASShortcut_MASShortcut.bundle | 17 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/Rectangle | mach-o | code | x86_64: 2343776 vs 2343776 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 2026608 vs 2026608 bytes; changed __TEXT,__text; load commands LC_UUID |
| Contents/Resources/AppIcon.icns | icon | resource | ic07 380 of 16384 pixels differ (largest difference 2 of 255); ic11 14 of 1024 pixels differ (largest difference 1 of 255); ic13 1553 of 65536 pixels differ (largest difference 3 of 255) |
| Contents/Resources/Assets.car | asset-catalog | resource | header keys Timestamp; 5 renditions differ after masking generated names: AppIcon128x128_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon256x256_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon512x512_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon1024x1024_NSAppearanceNameSystem_<generated>.png (SizeOnDisk) |
| Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/LogViewer.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/LogViewer.storyboardc/LogViewController.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/LogViewer.storyboardc/LogWindowController.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/LogViewer.storyboardc/PiU-lX-bsA-view-ptq-Cu-Bka.nib | nib | resource | objects [84, 85]; first difference:                         NS.bytes = str:{480, 270} /                         NS.bytes = str:{463, 270} |
