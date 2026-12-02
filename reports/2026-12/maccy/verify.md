# rebild verify: Maccy.app 2.8.0

**Toolchain warnings**

- DTXcodeBuild: release 27A9275, this machine 27B52
- DTSDKBuild: release 26A425, this machine 26B118
- BuildMachineOSBuild: release 26A434, this machine 26B131

## Rebuild

|  |  |
|---|---|
| Source | src/Maccy @ 7c1644bfbed1dd0d703ecdbaf4a1b9a3a1d0b295 |
| Recipe | none (xcodebuild) |
| Scheme | Maccy |
| Work directory | /private/tmp/rebild |
| Result | ok |
| Seconds | 65.8 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project /private/tmp/rebild/src/Maccy.xcodeproj -scheme Maccy -destination generic/platform=macOS -archivePath /private/tmp/rebild/archive/Maccy.xcarchive -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO
```

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| defaults | 9.0.9 | 00a7465a0668 | https://github.com/sindresorhus/Defaults |
| fuse-swift | 1.4.0 | 26ba868691b2 | https://github.com/krisk/fuse-swift |
| keyboardshortcuts | 3.1.0 | 772133d9dbe8 | https://github.com/sindresorhus/KeyboardShortcuts |
| launchatlogin-modern | 1.1.0 | a04ec1c363be | https://github.com/sindresorhus/LaunchAtLogin-Modern |
| sauce | 2.5.2 | 1fce89ccc9cb | https://github.com/Clipy/Sauce |
| settings | 3.1.2 | f41475771f65 | https://github.com/sindresorhus/Settings.git |
| sparkle | 2.10.0 | eef1a539a373 | https://github.com/sparkle-project/Sparkle |
| swift-log | 1.15.1 | 9c6fb14227f5 | https://github.com/apple/swift-log |
| swift-syntax | 604.0.0 | 050f1a346fbb | https://github.com/swiftlang/swift-syntax |
| swifthexcolors | 1.4.1 | 1f886cb20fed | https://github.com/thii/SwiftHEXColors |

## Comparison

**Verdict: different: see the causes below**

|  | release | rebuild |
|---|---|---|
| Input | Maccy/Maccy.app.zip | rebuild/Maccy.app |
| Version | 2.8.0 (63) | 2.8.0 (63) |
| Xcode (DTXcode / DTXcodeBuild) | 2710 / 27A9275 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26A425 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26A434 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Alexey Rodionov (MN3X4648SC) | adhoc (team not set) |
| Notarization ticket | yes | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / ticket valid | valid / rejected / no valid stapled ticket |
| Nested bundles | 7 | 7 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

391 files in release. 382 identical, 9 different, 0 only in release, 0 only in rebuild. Mach-O: 1 of 6 differ. Categories: code 1, metadata 5, resource 3.

Removed before comparing: 6 signatures in release, 6 in rebuild; files Contents/CodeResources, Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 1083 pages of 12 binary slices. Recomputed over rebuild: 312 of the 1069 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 1085 pages of 12 binary slices. Recomputed over release: 312 of the 1071 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

## Causes

1. **toolchain**: Different toolchain or build machine

   ```
   {
     "BuildMachineOSBuild": [
       "26A434",
       "26B131"
     ],
     "DTPlatformBuild": [
       "26A425",
       "26B118"
     ],
     "DTPlatformVersion": [
       "27.0",
       "27.2"
     ],
     "DTSDKBuild": [
       "26A425",
       "26B118"
     ],
     "DTSDKName": [
       "macosx27.0",
       "macosx27.2"
     ],
     "DTXcode": [
       "2710",
       "2720"
     ],
     "DTXcodeBuild": [
       "27A9275",
       "27B52"
     ]
   }
   ```
2. **code**: 1 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/Maccy": [
       "__DATA,__data",
       "__DATA,__objc_classrefs",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_protorefs",
       "__DATA,__objc_selrefs",
       "__DATA,__s_async_hook",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__DATA_CONST,__objc_classlist",
       "__DATA_CONST,__objc_protolist",
       "__LINKEDIT:data_in_code"
     ]
   }
   ```
3. **assets**: Asset catalogs differ in their renditions

   ```
   {
     "Contents/Resources/Assets.car": {
       "header": {
         "AssetStorageVersion": [
           "Xcode 27.1 (27A9275) via AssetCatalogAgent-AssetRuntime",
           "Xcode 27.2 (27B52) via AssetCatalogAgent-AssetRuntime"
         ],
         "Authoring Tool": [
           "@(#)PROGRAM:CoreThemeDefinition  PROJECT:CoreThemeDefinition-664 [LAR] [IIO-2851][LAR] AppleJPEG[1][32]  CMPhoto[1][218]...",
           "@(#)PROGRAM:CoreThemeDefinition  PROJECT:CoreThemeDefinition-664 [LAR] [IIO-2851.1.8][LAR] AppleJPEG[1][32]  CMPhoto[1][..."
         ],
         "CoreUIVersion": [
           1010,
           1011
         ],
         "MainVersion": [
           "@(#)PROGRAM:CoreUI  PROJECT:CoreUI-1010 [LAR]",
           "@(#)PROGRAM:CoreUI  PROJECT:CoreUI-1011.4 [LAR]"
         ],
         "Timestamp": [
           1793027859,
           1796147748
         ]
       },
       "assets": [
         55,
         55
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
   ```
4. **icons**: Icon images differ in their pixels (rendered at build time)

   ```
   {
     "Contents/Resources/AppIcon.icns": [
       "ic07: 1116 of 16384 pixels, largest difference 21 of 255",
       "ic11: 40 of 1024 pixels, largest difference 2 of 255",
       "ic13: 7491 of 65536 pixels, largest difference 13 of 255"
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

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 276 | 6 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/Defaults_Defaults.bundle | 2 | 1 | 0 | 0 | equivalent |
| Contents/Resources/KeyboardShortcuts_KeyboardShortcuts.bundle | 18 | 1 | 0 | 0 | equivalent |
| Contents/Resources/Settings_Settings.bundle | 40 | 1 | 0 | 0 | equivalent |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/MacOS/Maccy | mach-o | code | x86_64: 2496664 vs 2501080 bytes; changed __DATA,__data, __DATA,__objc_classrefs, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_protorefs, __DATA,__objc_selrefs and 32 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID / arm64: 2449160 vs 2465904 bytes; changed __DATA,__data, __DATA,__objc_classrefs, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_protorefs, __DATA,__objc_selrefs and 33 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID |
| Contents/Resources/AppIcon.icns | icon | resource | ic07 1116 of 16384 pixels differ (largest difference 21 of 255); ic11 40 of 1024 pixels differ (largest difference 2 of 255); ic13 7491 of 65536 pixels differ (largest difference 13 of 255) |
| Contents/Resources/Assets.car | asset-catalog | resource | header keys AssetStorageVersion, Authoring Tool, CoreUIVersion, MainVersion, Timestamp; 5 renditions differ after masking generated names: AppIcon128x128_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon256x256_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon512x512_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon1024x1024_NSAppearanceNameSystem_<generated>.png (SizeOnDisk) |
| Contents/Resources/Defaults_Defaults.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/KeyboardShortcuts_KeyboardShortcuts.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/Metadata.appintents/extract.actionsdata | file | resource | 9173 vs 9171 bytes, 77 bytes differ; same JSON once the order of list elements and toolchain strings is ignored |
| Contents/Resources/Metadata.appintents/version.json | file | metadata | differs only in toolchain version strings |
| Contents/Resources/Settings_Settings.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
