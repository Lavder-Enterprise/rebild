# rebild verify: AltTab.app 11.10.2

**Warnings**

- DTXcodeBuild: release 27A9275, this machine 27B52
- DTSDKBuild: release 26A425, this machine 26B118
- BuildMachineOSBuild: release 26B123, this machine 26B131
- toolchain: `xcodebuild -version` gave 'Xcode 27.2\nBuild version 27B52', the recipe expects 'Build version 27A9275'
- linker and SDK: arm64: release SDK 27.0, ld 27037.1, rebuild SDK 27.2, ld 27106.1; x86_64: release SDK 27.0, ld 27037.1, rebuild SDK 27.2, ld 27106.1
- not verifiable on this machine: the release was built with another toolchain, so a different result says nothing about the source; no further attempts

## Rebuild

|  |  |
|---|---|
| Source | src/alt-tab-macos @ 2a9cbbb5462fbd0a76bb3f5f50d71b357823d6ab |
| Recipe | reports/2026-12-batch2/recipes/alt-tab.json |
| Scheme | Release |
| Work directory | /private/tmp/rebild |
| Result | ok |
| Seconds | 75.8 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild build -project /private/tmp/rebild/src/alt-tab-macos.xcodeproj -scheme Release -destination generic/platform=macOS -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO
```

| Toolchain check | Expected | Got | OK |
|---|---|---|---|
| xcodebuild -version | Build version 27A9275 | Xcode 27.2 Build version 27B52 | no |

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| appcenter | None |  | /tmp/rebild/src/vendor/AppCenter |
| shortcutrecorder | None |  | /tmp/rebild/src/vendor/ShortcutRecorder |
| sparkle | None |  | /tmp/rebild/src/vendor/Sparkle |

## Comparison

**Verdict: different: see the causes below**

|  | release | rebuild |
|---|---|---|
| Input | alt-tab-macos/AltTab-11.10.2.zip | rebuild/AltTab.app |
| Version | 11.10.2 (11.10.2) | None (None) |
| Xcode (DTXcode / DTXcodeBuild) | 2710 / 27A9275 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26A425 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B123 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Louis Pontoise (QXD7GW8FHY) | adhoc (team not set) |
| Notarization ticket | yes | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / ticket valid | valid / rejected / no valid stapled ticket |
| Nested bundles | 4 | 4 |
| Mach-O files | 5 | 5 |
| Build path roots in the main binary | /Users/runner/work/alt-tab-macos/alt-tab-macos/ | /private/tmp/rebild/src/vendor/AppCenter/Sources/, /tmp/rebild/src/src/ |

## Summary

134 files in release. 125 identical, 9 different, 0 only in release, 0 only in rebuild. Mach-O: 2 of 5 differ. Categories: code 2, info 1, metadata 3, resource 3.

Mach-O files, byte for byte after removing signatures: 3 of 5 identical. In the other 2, 78 bytes differ: 32 in LC_UUID, 4 in other load commands that record the build, 0 inside build path strings, 42 anywhere else. 2 slices have another size on the two sides and are not counted: their bytes do not correspond. Other files that differ: 1 info, 3 metadata, 3 resource.

Removed before comparing: 5 signatures in release, 5 in rebuild; files Contents/CodeResources, Contents/_CodeSignature/, Contents/Frameworks/CrashReporter.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Frameworks/CrashReporter.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 1545 pages of 10 binary slices. Recomputed over rebuild: 424 of the 1532 pages after the load commands match, and 0 of the 13 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 1545 pages of 10 binary slices. Recomputed over release: 424 of the 1532 pages after the load commands match, and 0 of the 13 pages that hold the header and load commands (signing changes those).

## Causes

1. **toolchain**: Different toolchain or build machine

   ```
   {
     "BuildMachineOSBuild": [
       "26B123",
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
     ],
     "linked x86_64": [
       "SDK 27.0, ld 27037.1",
       "SDK 27.2, ld 27106.1"
     ],
     "linked arm64": [
       "SDK 27.0, ld 27037.1",
       "SDK 27.2, ld 27106.1"
     ]
   }
   ```
2. **build-path**: Absolute build paths are embedded in the binaries and differ

   ```
   {
     "roots_a": [
       "/Users/runner/work/alt-tab-macos/alt-tab-macos/"
     ],
     "roots_b": [
       "/private/tmp/rebild/src/vendor/AppCenter/Sources/",
       "/tmp/rebild/src/src/"
     ],
     "files_with_paths": [
       1,
       1
     ]
   }
   ```
3. **info-plist**: Info.plist values differ beyond toolchain keys

   ```
   {
     "AppCenterSecret": [
       "6b453477-5608-4083-afa1-f88d696a061d",
       ""
     ],
     "CFBundleShortVersionString": [
       "11.10.2",
       "<absent>"
     ],
     "CFBundleVersion": [
       "11.10.2",
       "<absent>"
     ]
   }
   ```
4. **code**: 2 Mach-O files differ in content (1 of them also embed different paths)

   ```
   {
     "Contents/Frameworks/Sparkle.framework/Versions/A/Sparkle": [],
     "Contents/MacOS/AltTab": [
       "__DATA,__data",
       "__DATA,__la_symbol_ptr",
       "__DATA,__objc_classrefs",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_protorefs",
       "__DATA,__objc_selrefs",
       "__DATA,__objc_superrefs",
       "__DATA,__s_async_hook",
       "__DATA_CONST,__cfstring",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got"
     ]
   }
   ```
5. **nibs**: 3 compiled nibs differ in their object graph

   ```
   {
     "Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUStatus.nib": [
       "                      NSControlBorderShape = 2",
       "                      #41 NSString"
     ],
     "Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdateAlert.nib": [
       "                        NSControlBorderShape = 2",
       "                        #27 NSString"
     ],
     "Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdatePermissionPrompt.nib": [
       "                          NSvFlags = 256",
       "                          NSvFlags = -2147483392"
     ]
   }
   ```
6. **assets**: Asset catalogs differ only in their header

   ```
   {
     "Contents/Resources/ShortcutRecorder_ShortcutRecorder.bundle/Contents/Resources/Assets.car": {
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
           1794843226,
           1796195953
         ]
       },
       "assets": [
         156,
         156
       ],
       "renditions": "identical"
     }
   }
   ```

## Components

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 69 | 2 | 0 | 0 | different |
| Contents/Frameworks/CrashReporter.framework | 5 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework | 33 | 5 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app | 4 | 0 | 0 | 0 | identical |
| Contents/Resources/ShortcutRecorder_ShortcutRecorder.bundle | 23 | 2 | 0 | 0 | equivalent |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUStatus.nib | nib | resource | objects [194, 194]; first difference:                       NSControlBorderShape = 2 /                       #41 NSString |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdateAlert.nib | nib | resource | objects [330, 330]; first difference:                         NSControlBorderShape = 2 /                         #27 NSString |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdatePermissionPrompt.nib | nib | resource | objects [485, 485]; first difference:                           NSvFlags = 256 /                           NSvFlags = -2147483392 |
| Contents/Frameworks/Sparkle.framework/Versions/A/Sparkle | mach-o | code | x86_64: 662904 vs 662904 bytes; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_UUID / arm64: 702960 vs 702960 bytes; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_UUID |
| Contents/Info.plist | info-plist | info | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild, AppCenterSecret, CFBundleShortVersionString, CFBundleVersion |
| Contents/MacOS/AltTab | mach-o | code | x86_64: 3700048 vs 3700200 bytes; changed __DATA,__data, __DATA,__la_symbol_ptr, __DATA,__objc_classrefs, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_protorefs and 44 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_INFO_ONLY, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 47 vs 47 / arm64: 3402984 vs 3403128 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_protorefs, __DATA,__objc_selrefs, __DATA,__s_async_hook and 36 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 47 vs 47 |
| Contents/Resources/ShortcutRecorder_ShortcutRecorder.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/ShortcutRecorder_ShortcutRecorder.bundle/Contents/Resources/Assets.car | asset-catalog | metadata | header keys AssetStorageVersion, Authoring Tool, CoreUIVersion, MainVersion, Timestamp; identical |
