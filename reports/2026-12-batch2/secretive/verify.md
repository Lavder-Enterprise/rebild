# rebild verify: Secretive.app 4.0.0

**Warnings**

- DTXcodeBuild: release 27A266a, this machine 27B52
- DTSDKBuild: release 26A425, this machine 26B118
- BuildMachineOSBuild: release 26A5406e, this machine 26B131
- toolchain: `xcodebuild -version` gave 'Xcode 27.2\nBuild version 27B52', the recipe expects 'Build version 27A266a'
- linker and SDK: arm64: release SDK 27.0, ld 27037.1, rebuild SDK 27.2, ld 27106.1; arm64e: release SDK 27.0, ld 27037.1, rebuild SDK 27.2, ld 27106.1; x86_64: release SDK 27.0, ld 27037.1, rebuild SDK 27.2, ld 27106.1

Release built on 2026-09-21T01:32:22Z (the timestamp in its asset catalog).

## Rebuild

|  |  |
|---|---|
| Source | src/secretive @ 54e0d00d87e207377101b0ea6ddfa624cd1a1c16 |
| Recipe | reports/2026-12-batch2/recipes/secretive.json |
| Scheme | Secretive |
| Work directory | /private/tmp/rebild |
| Result | ok |
| Seconds | 147.4 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project /private/tmp/rebild/src/Sources/Secretive.xcodeproj -scheme Secretive -configuration Release -destination generic/platform=macOS -archivePath /private/tmp/rebild/archive/Secretive.xcarchive -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64 arm64e' ONLY_ACTIVE_ARCH=NO CODE_SIGN_ENTITLEMENTS=
```

- the entitlements need a provisioning profile, which only the developer has: built without the entitlements file (entitlements are stored in the signature, which is removed before comparing)

| Toolchain check | Expected | Got | OK |
|---|---|---|---|
| xcodebuild -version | Build version 27A266a | Xcode 27.2 Build version 27B52 | no |

## Comparison

**Verdict: different: see the causes below**

|  | release | rebuild |
|---|---|---|
| Input | secretive/Secretive.zip | rebuild/Secretive.app |
| Version | 4.0.0 (1.35554366823) | GITHUB_CI_VERSION (GITHUB_BUILD_NUMBER) |
| Xcode (DTXcode / DTXcodeBuild) | 2700 / 27A266a | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26A425 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26A5406e | 26B131 |
| Architectures | x86_64 arm64 arm64e | x86_64 arm64 arm64e |
| Signature | Developer ID Application: Max Goedjen (Z72PRUAWF6) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 62 | 62 |
| Mach-O files | 9 | 9 |
| Build path roots in the main binary | /Users/runner/Library/Developer/Xcode/DerivedData/Secretive-bhwmgvowsfypcafuddduluirnnum/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/ | /tmp/rebild/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/ |

## Summary

1764 files in release. 1687 identical, 77 different, 0 only in release, 0 only in rebuild. Mach-O: 9 of 9 differ. Categories: code 9, generated 1, info 2, metadata 61, resource 4.

Mach-O files, byte for byte after removing signatures: 0 of 9 identical. In the other 9, 0 bytes differ: 0 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 0 anywhere else. 27 slices have another size on the two sides and are not counted: their bytes do not correspond. Other files that differ: 1 generated, 2 info, 61 metadata, 4 resource.

Removed before comparing: 9 signatures in release, 9 in rebuild; files Contents/_CodeSignature/, Contents/embedded.provisionprofile, Contents/Library/LoginItems/SecretAgent.app/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/embedded.provisionprofile, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 5828 pages of 27 binary slices. Recomputed over rebuild: 1268 of the 5792 pages after the load commands match, and 0 of the 36 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 5819 pages of 27 binary slices. Recomputed over release: 1268 of the 5783 pages after the load commands match, and 0 of the 36 pages that hold the header and load commands (signing changes those).

## Causes

1. **toolchain**: Different toolchain or build machine

   ```
   {
     "BuildMachineOSBuild": [
       "26A5406e",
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
       "2700",
       "2720"
     ],
     "DTXcodeBuild": [
       "27A266a",
       "27B52"
     ],
     "linked x86_64": [
       "SDK 27.0, ld 27037.1",
       "SDK 27.2, ld 27106.1"
     ],
     "linked arm64": [
       "SDK 27.0, ld 27037.1",
       "SDK 27.2, ld 27106.1"
     ],
     "linked arm64e": [
       "SDK 27.0, ld 27037.1",
       "SDK 27.2, ld 27106.1"
   ```
2. **build-path**: Absolute build paths are embedded in the binaries and differ

   ```
   {
     "roots_a": [
       "/Users/runner/Library/Developer/Xcode/DerivedData/Secretive-bhwmgvowsfypcafuddduluirnnum/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/"
     ],
     "roots_b": [
       "/tmp/rebild/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/"
     ],
     "files_with_paths": [
       9,
       9
     ]
   }
   ```
3. **info-plist**: Info.plist values differ beyond toolchain keys

   ```
   {
     "CFBundleShortVersionString": [
       "4.0.0",
       "GITHUB_CI_VERSION"
     ],
     "CFBundleVersion": [
       "1.35554366823",
       "GITHUB_BUILD_NUMBER"
     ],
     "GitHubBuildLog": [
       "https://github.com/maxgoedjen/secretive/actions/runs/35554366823",
       "https://GITHUB_BUILD_URL"
     ]
   }
   ```
4. **code**: 9 Mach-O files differ in content (9 of them also embed different paths)

   ```
   {
     "Contents/Library/LoginItems/SecretAgent.app/Contents/MacOS/SecretAgent": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA_CONST,__auth_ptr",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__DATA_CONST,__objc_classlist",
       "__DATA_CONST,__objc_protolist",
       "__DATA_CONST,__objc_protorefs",
       "__LINKEDIT:data_in_code",
       "__LINKEDIT:dyld_chained_fixups"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/MacOS/SecretAgentHostsfileReader": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/MacOS/SecretAgentInputParser": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA_CONST,__auth_ptr",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__DATA_CONST,__objc_protolist",
       "__DATA_CONST,__objc_protorefs",
       "__LINKEDIT:data_in_code",
       "__LINKEDIT:dyld_chained_fixups",
       "__LINKEDIT:dyld_exports_trie"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/MacOS/SecretiveCertificateParser": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/MacOS/SecretiveUpdater": [
       "__DATA,__data",
       "__DATA,__objc_const",
   ```
5. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/en.lproj/Main.storyboardc/MainMenu.nib"
   ]
   ```
6. **assets**: Asset catalogs differ in their renditions

   ```
   {
     "Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/Assets.car": {
       "header": {
         "AssetStorageVersion": [
           "Xcode 27.0 (27A266a) via AssetCatalogAgent-AssetRuntime",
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
           1789954344,
           1796197284
         ]
       },
       "assets": [
         21,
         21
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
7. **icons**: Icon images differ in their pixels (rendered at build time)

   ```
   {
     "Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/AppIcon.icns": [
       "ic07: 1472 of 16384 pixels, largest difference 12 of 255",
       "ic11: 116 of 1024 pixels, largest difference 4 of 255",
       "ic13: 6479 of 65536 pixels, largest difference 10 of 255"
     ],
     "Contents/Resources/AppIcon.icns": [
       "ic07: 1472 of 16384 pixels, largest difference 12 of 255",
       "ic11: 116 of 1024 pixels, largest difference 4 of 255",
       "ic13: 6479 of 65536 pixels, largest difference 10 of 255"
     ]
   }
   ```

## Components

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 36 | 4 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app | 38 | 5 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Common.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SharedXPCServices.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc | 2 | 2 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc | 2 | 2 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc | 2 | 2 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc | 3 | 2 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_Brief.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_Common.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_SettingsKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_SharedXPCServices.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretAgentInputParser.xpc | 2 | 2 | 0 | 0 | different |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveCertificateParser.xpc | 2 | 2 | 0 | 0 | different |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveUpdater.xpc | 3 | 2 | 0 | 0 | different |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 1 | 0 | 0 | equivalent |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 1 | 0 | 0 | equivalent |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Info.plist | info-plist | info | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild, CFBundleShortVersionString, CFBundleVersion, GitHubBuildLog |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Info.plist | info-plist | info | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild, CFBundleShortVersionString |
| Contents/Library/LoginItems/SecretAgent.app/Contents/MacOS/SecretAgent | mach-o | code | x86_64: 2462208 vs 2457392 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 21 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 83 vs 83 / arm64: 2465944 vs 2461128 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 22 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 83 vs 83 / arm64e: 2616480 vs 2611672 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__auth_ptr, __DATA_CONST,__const and 23 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 83 vs 83 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/AppIcon.icns | icon | resource | ic07 1472 of 16384 pixels differ (largest difference 12 of 255); ic11 116 of 1024 pixels differ (largest difference 4 of 255); ic13 6479 of 65536 pixels differ (largest difference 10 of 255) |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/Assets.car | asset-catalog | resource | header keys AssetStorageVersion, Authoring Tool, CoreUIVersion, MainVersion, Timestamp; 5 renditions differ after masking generated names: AppIcon128x128_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon256x256_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon512x512_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon1024x1024_NSAppearanceNameSystem_<generated>.png (SizeOnDisk) |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Brief.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Common.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretAgentKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SharedXPCServices.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/en.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/MacOS/SecretAgentHostsfileReader | mach-o | code | x86_64: 1177496 vs 1174448 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64: 1200408 vs 1197360 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64e: 1249992 vs 1246944 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/MacOS/SecretAgentInputParser | mach-o | code | x86_64: 1684032 vs 1681104 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 20 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64: 1691736 vs 1688808 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 20 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64e: 1791264 vs 1788344 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__auth_ptr, __DATA_CONST,__const and 22 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/MacOS/SecretiveCertificateParser | mach-o | code | x86_64: 1166032 vs 1162976 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64: 1193160 vs 1190112 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64e: 1226376 vs 1223328 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/MacOS/SecretiveUpdater | mach-o | code | x86_64: 1310864 vs 1307376 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 16 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64: 1325376 vs 1321888 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 16 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64e: 1375256 vs 1371768 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__auth_ptr, __DATA_CONST,__const and 17 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/MacOS/Secretive | mach-o | code | x86_64: 3734616 vs 3734912 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 21 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 102 vs 102 / arm64: 3761944 vs 3758152 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 22 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 102 vs 102 / arm64e: 3995288 vs 3991504 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__auth_ptr, __DATA_CONST,__const and 23 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_MAIN, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 102 vs 102 |
| Contents/Resources/AppIcon.icns | icon | resource | ic07 1472 of 16384 pixels differ (largest difference 12 of 255); ic11 116 of 1024 pixels differ (largest difference 4 of 255); ic13 6479 of 65536 pixels differ (largest difference 10 of 255) |
| Contents/Resources/Assets.car | asset-catalog | resource | header keys AssetStorageVersion, Authoring Tool, CoreUIVersion, MainVersion, Timestamp; 5 renditions differ after masking generated names: AppIcon128x128_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon256x256_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon512x512_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon1024x1024_NSAppearanceNameSystem_<generated>.png (SizeOnDisk) |
| Contents/Resources/SecretivePackages_Brief.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_Common.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_SettingsKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_SharedXPCServices.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/MacOS/SecretAgentInputParser | mach-o | code | x86_64: 1684032 vs 1681104 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 20 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64: 1691736 vs 1688808 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 20 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64e: 1791264 vs 1788344 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__auth_ptr, __DATA_CONST,__const and 22 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/MacOS/SecretiveCertificateParser | mach-o | code | x86_64: 1166032 vs 1162976 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64: 1193160 vs 1190112 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64e: 1226376 vs 1223328 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/MacOS/SecretiveUpdater | mach-o | code | x86_64: 1310864 vs 1307376 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 16 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64: 1325376 vs 1321888 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 16 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64e: 1375256 vs 1371768 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__auth_ptr, __DATA_CONST,__const and 17 more; load commands LC_BUILD_VERSION, LC_LOAD_DYLIB, LC_LOAD_WEAK_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild, DTPlatformBuild, DTPlatformVersion, DTSDKBuild, DTSDKName, DTXcode, DTXcodeBuild |
