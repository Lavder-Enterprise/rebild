# rebild verify: Thaw.app 2.1.0

**Toolchain warnings**

- DTXcodeBuild: release 27B5028f, this machine 27B52
- DTSDKBuild: release 26B5091g, this machine 26B118
- BuildMachineOSBuild: release 26A434, this machine 26B131

## Provenance attestation

Verified with `gh attestation verify` (Thaw/Thaw.dmg.intoto.jsonl).

| Repository | Ref | Commit | Signer workflow | Subject SHA-256 |
|---|---|---|---|---|
| https://github.com/thaw-app/Thaw | refs/heads/development | c5ec1337b684d185b3cb3e7f3b75358ec036c412 | https://github.com/thaw-app/Thaw/.github/workflows/attest-build-provenance.yml@refs/heads/development | 46d0ce2beecab27f9cfae290a53f300e5d4af2ff777ccf9c2cbeea5541ef6456 |

## Rebuild

|  |  |
|---|---|
| Source | src/Thaw @ c5ec1337b684d185b3cb3e7f3b75358ec036c412 |
| Recipe | none (xcodebuild) |
| Scheme | Thaw |
| Work directory | /private/tmp/rebild |
| Result | ok |
| Seconds | 163.5 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project /private/tmp/rebild/src/Thaw.xcodeproj -scheme Thaw -destination generic/platform=macOS -archivePath /private/tmp/rebild/archive/Thaw.xcarchive -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO
```

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| axswift6 | 0.5.2 | 798afe6d2929 | https://github.com/thaw-app/AXSwift6 |
| compactslider | 2.1.0 | 52a01bd09156 | https://github.com/buh/CompactSlider |
| ifrit | 4.0.0 | 7c889a67bad9 | https://github.com/ukushu/Ifrit |
| launchatlogin-modern | 1.1.0 | a04ec1c363be | https://github.com/sindresorhus/LaunchAtLogin-Modern |
| sparkle | 2.10.0 | eef1a539a373 | https://github.com/sparkle-project/Sparkle |
| swift-algorithms | 1.2.1 | 87e50f483c54 | https://github.com/apple/swift-algorithms |
| swift-async-algorithms | 1.1.5 | 3da39bbc4e68 | https://github.com/apple/swift-async-algorithms |
| swift-collections | 1.6.0 | a0cb0954ecb2 | https://github.com/apple/swift-collections |
| swift-numerics | 1.1.1 | 0c0290ff6b24 | https://github.com/apple/swift-numerics.git |
| swift-subprocess | 1.0.0 | b3937ab85dd3 | https://github.com/swiftlang/swift-subprocess |
| swift-system | 1.8.1 | 869129b7bf4e | https://github.com/apple/swift-system |

## Comparison

**Verdict: different: see the causes below**

|  | release | rebuild |
|---|---|---|
| Input | Thaw/Thaw.dmg | rebuild/Thaw.app |
| Version | 2.1.0 (63) | 2.1.0 (63) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B5028f | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B5091g | 26B118 |
| Build machine (BuildMachineOSBuild) | 26A434 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Toni Foerster (456BPWQ6U5) | adhoc (team not set) |
| Notarization ticket | yes | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / ticket valid | valid / rejected / no valid stapled ticket |
| Nested bundles | 7 | 7 |
| Mach-O files | 8 | 8 |
| Build path roots in the main binary | none | none |

## Summary

109 files in release. 99 identical, 10 different, 0 only in release, 0 only in rebuild. Mach-O: 3 of 8 differ. Categories: code 3, generated 1, info 4, metadata 2.

Removed before comparing: 8 signatures in release, 8 in rebuild; files Contents/CodeResources, Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/, Contents/Resources/CompactSlider_CompactSlider.bundle/Contents/_CodeSignature/, Contents/XPCServices/MenuBarCaptureService.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarItemService.xpc/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarCaptureService.xpc/Contents/_CodeSignature/, Contents/XPCServices/MenuBarItemService.xpc/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 4723 pages of 16 binary slices. Recomputed over rebuild: 324 of the 4702 pages after the load commands match, and 0 of the 21 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 4734 pages of 16 binary slices. Recomputed over release: 324 of the 4713 pages after the load commands match, and 0 of the 21 pages that hold the header and load commands (signing changes those).

## Causes

1. **toolchain**: Different toolchain or build machine

   ```
   {
     "BuildMachineOSBuild": [
       "26A434",
       "26B131"
     ],
     "DTPlatformBuild": [
       "26B5091g",
       "26B118"
     ],
     "DTSDKBuild": [
       "26B5091g",
       "26B118"
     ],
     "DTXcodeBuild": [
       "27B5028f",
       "27B52"
     ]
   }
   ```
2. **info-plist**: Info.plist values differ beyond toolchain keys

   ```
   {
     "GitCommitSHA": [
       "c5ec1337",
       "c5ec133"
     ],
     "LSMinimumSystemVersion": [
       "26.0",
       "12.0"
     ]
   }
   ```
3. **code**: 3 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/Thaw": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA,__objc_stublist",
       "__DATA,__s_async_hook",
       "__DATA,__swift56_hooks",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__DATA_CONST,__objc_catlist",
       "__DATA_CONST,__objc_classlist",
       "__DATA_CONST,__objc_protolist"
     ],
     "Contents/XPCServices/MenuBarCaptureService.xpc/Contents/MacOS/MenuBarCaptureService": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__LINKEDIT:dyld_exports_trie",
       "__LINKEDIT:function_starts",
       "__TEXT,__const",
       "__TEXT,__constg_swiftt",
       "__TEXT,__eh_frame",
       "__TEXT,__objc_methlist"
     ],
     "Contents/XPCServices/MenuBarItemService.xpc/Contents/MacOS/MenuBarItemService": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA,__s_async_hook",
       "__DATA,__swift56_hooks",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__DATA_CONST,__objc_classlist",
       "__DATA_CONST,__objc_protolist",
   ```
4. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car"
   ]
   ```

## Components

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 48 | 5 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/CompactSlider_CompactSlider.bundle | 2 | 1 | 0 | 0 | different |
| Contents/XPCServices/MenuBarCaptureService.xpc | 2 | 2 | 0 | 0 | different |
| Contents/XPCServices/MenuBarItemService.xpc | 2 | 2 | 0 | 0 | different |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Info.plist | info-plist | info | keys: BuildMachineOSBuild, DTPlatformBuild, DTSDKBuild, DTXcodeBuild, GitCommitSHA |
| Contents/MacOS/Thaw | mach-o | code | x86_64: 13187200 vs 13219616 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA,__objc_stublist, __DATA,__s_async_hook and 36 more; load commands structure / arm64: 12543320 vs 12579824 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA,__objc_stublist, __DATA,__s_async_hook and 37 more; load commands structure |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys AssetStorageVersion, Authoring Tool, MainVersion, Timestamp; same after masking 1 generated rendition names (pixel data not compared) |
| Contents/Resources/CompactSlider_CompactSlider.bundle/Contents/Info.plist | info-plist | info | keys: BuildMachineOSBuild, DTPlatformBuild, DTSDKBuild, DTXcodeBuild, LSMinimumSystemVersion |
| Contents/Resources/Metadata.appintents/extract.actionsdata | file | metadata | differs only in toolchain version strings |
| Contents/Resources/Metadata.appintents/version.json | file | metadata | differs only in toolchain version strings |
| Contents/XPCServices/MenuBarCaptureService.xpc/Contents/Info.plist | info-plist | info | keys: BuildMachineOSBuild, DTPlatformBuild, DTSDKBuild, DTXcodeBuild, GitCommitSHA |
| Contents/XPCServices/MenuBarCaptureService.xpc/Contents/MacOS/MenuBarCaptureService | mach-o | code | x86_64: 322560 vs 322560 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 10 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_UUID / arm64: 334344 vs 334344 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 12 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_UUID |
| Contents/XPCServices/MenuBarItemService.xpc/Contents/Info.plist | info-plist | info | keys: BuildMachineOSBuild, DTPlatformBuild, DTSDKBuild, DTXcodeBuild, GitCommitSHA |
| Contents/XPCServices/MenuBarItemService.xpc/Contents/MacOS/MenuBarItemService | mach-o | code | x86_64: 1022688 vs 1027712 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA,__s_async_hook, __DATA,__swift56_hooks and 29 more; load commands structure / arm64: 1043736 vs 1044656 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA,__s_async_hook, __DATA,__swift56_hooks and 29 more; load commands structure |
