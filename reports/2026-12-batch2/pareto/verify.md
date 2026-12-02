# rebild verify: Pareto Security.app 1.51.0

**Warnings**

- BuildMachineOSBuild: release 26A434, this machine 26B131
- --auto: the previous rebuild was different; the project pins no package versions and the release was built on 2026-11-29T15:00:22Z; packages moved back to that date, then rebuilt
- --auto: the previous rebuild was different; the release was built from a source root of 33 characters, this rebuild's has 16, then rebuilt

Release built on 2026-11-29T15:00:22Z (the timestamp in its asset catalog).

## Rebuild

|  |  |
|---|---|
| Source | src/pareto-mac @ 271ceb0090b4b994b072ef61688d74f1c78ccb36 |
| Recipe | reports/2026-12-batch2/recipes/pareto.json |
| Scheme | Pareto Security |
| Work directory | /private/tmp/rebild |
| Result | ok |
| Seconds | 94.4 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project '/private/tmp/rebild/src-xxxxxxxxxxxxxxxx/Pareto Security.xcodeproj' -scheme 'Pareto Security' -configuration Release -destination generic/platform=macOS -archivePath '/private/tmp/rebild/archive/Pareto Security.xcarchive' -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile -clonedSourcePackagesDirPath SourcePackages 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO CURRENT_PROJECT_VERSION=16009 MARKETING_VERSION=1.51.0
```

| Toolchain check | Expected | Got | OK |
|---|---|---|---|
| xcodebuild -version | Build version 27B52 | Xcode 27.2 Build version 27B52 | yes |

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| alamofire | 5.12.2 | bda9ed57d729 | https://github.com/Alamofire/Alamofire |
| cache | 7.4.0 | 24e47109e31b | https://github.com/hyperoslo/Cache |
| defaults | 9.0.9 | 00a7465a0668 | https://github.com/sindresorhus/Defaults |
| jwtdecode.swift | 2.6.3 | 3cd207fb9e94 | https://github.com/auth0/JWTDecode.swift.git |
| launchatlogin | 5.0.2 | 9a894d799269 | https://github.com/sindresorhus/LaunchAtLogin |
| path.swift | 1.6.0 | 74ec90bbe50a | https://github.com/mxcl/Path.swift.git |
| regex | None | b16037215af3 | https://github.com/sindresorhus/Regex |
| setapp-framework | 5.5.6 | 3510910bbb40 | https://github.com/MacPaw/Setapp-framework.git |
| settingsaccess | 2.1.0 | 08e80c35501f | https://github.com/orchetect/SettingsAccess |
| swift-syntax | 604.0.0 | 050f1a346fbb | https://github.com/swiftlang/swift-syntax |
| swiftsocket | None | 471a78f22bbd | https://github.com/ParetoSecurity/SwiftSocket |
| version | 2.2.1 | 3043fcd2a503 | https://github.com/mxcl/Version.git |
| viewinspector | 0.10.5 | 2dacb6e514be | https://github.com/nalexn/ViewInspector |
| yams | None | df801bc4f158 | https://github.com/jpsim/Yams.git |

Packages moved back to 2026-11-29T15:00:22Z:

| Package | Branch or version | Resolved today | Used instead |
|---|---|---|---|
| yams | main | a2bfbce1e81b (2026-12-01T19:40:56Z) | df801bc4f158 (2026-05-26T20:54:08Z) |

## Comparison

**Verdict: equivalent, not identical: no code differs, but some bytes do; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | release | rebuild |
|---|---|---|
| Input | pareto-mac/ParetoSecurity.dmg | rebuild-matched-2/Pareto Security.app |
| Version | 1.51.0 (16009) | 1.51.0 (16009) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26A434 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Niteo GmbH (PM784W7B8X) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / no valid stapled ticket | In architecture: arm64 / rejected / no valid stapled ticket |
| Nested bundles | 4 | 4 |
| Mach-O files | 3 | 3 |
| Build path roots in the main binary | none | none |

## Summary

16 files in release. 9 identical, 7 different, 0 only in release, 0 only in rebuild. Mach-O: 2 of 3 differ. Categories: metadata 7.

Mach-O files, byte for byte after removing signatures: 1 of 3 identical. In the other 2, 64 bytes differ: 64 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 0 anywhere else. Other files that differ: 5 metadata.

Removed before comparing: 3 signatures in release, 3 in rebuild; files Contents/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 1377 pages of 6 binary slices. Recomputed over rebuild: 1369 of the 1369 pages after the load commands match, and 0 of the 8 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 1389 pages of 6 binary slices. Recomputed over release: 1380 of the 1380 pages after the load commands match, and 0 of the 9 pages that hold the header and load commands (signing changes those).

## Causes

1. **toolchain**: Different toolchain or build machine

   ```
   {
     "BuildMachineOSBuild": [
       "26A434",
       "26B131"
     ]
   }
   ```
2. **macho-metadata**: Mach-O files that differ only in UUID or build version load commands

   ```
   [
     "Contents/MacOS/Pareto Security",
     "Contents/MacOS/ParetoSecurityHelper"
   ]
   ```
3. **assets**: Asset catalogs differ only in their header

   ```
   {
     "Contents/Resources/Assets.car": {
       "header": {
         "Timestamp": [
           1795964422,
           1796197861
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

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 7 | 4 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/LaunchAtLoginHelper.app | 3 | 0 | 0 | 0 | identical |
| Contents/Resources/Alamofire_Alamofire.bundle | 2 | 1 | 0 | 0 | equivalent |
| Contents/Resources/Cache_Cache.bundle | 2 | 1 | 0 | 0 | equivalent |
| Contents/Resources/Defaults_Defaults.bundle | 2 | 1 | 0 | 0 | equivalent |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild |
| Contents/MacOS/Pareto Security | mach-o | metadata | x86_64: 4419248 vs 4419248 bytes; load commands LC_UUID / arm64: 4347288 vs 4347288 bytes; load commands LC_UUID |
| Contents/MacOS/ParetoSecurityHelper | mach-o | metadata | x86_64: 38616 vs 38616 bytes; load commands LC_UUID / arm64: 75488 vs 75488 bytes; load commands LC_UUID |
| Contents/Resources/Alamofire_Alamofire.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild |
| Contents/Resources/Assets.car | asset-catalog | metadata | header keys Timestamp; identical |
| Contents/Resources/Cache_Cache.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild |
| Contents/Resources/Defaults_Defaults.bundle/Contents/Info.plist | info-plist | metadata | keys: BuildMachineOSBuild |
