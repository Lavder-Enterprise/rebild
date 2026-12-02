# rebild verify: LuLu.app 4.6.0

**Warnings**

- DTXcodeBuild: release 17F113, this machine 27B52
- DTSDKBuild: release 25F70, this machine 26B118
- toolchain: `xcodebuild -version` gave 'Xcode 27.2\nBuild version 27B52', the recipe expects 'Build version 17F113'

Release built on 2026-11-25T06:16:17Z (the timestamp in its asset catalog).

## Rebuild

|  |  |
|---|---|
| Source | src/LuLu @ 88479660fe27086ff6572f859376c852d283dd25 |
| Recipe | reports/2026-12-batch2/recipes/lulu.json |
| Scheme | LuLu |
| Work directory | /private/tmp/rebild |
| Result | xcodebuild failed, see the log |
| Seconds | 7.8 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -workspace /private/tmp/rebild/src/lulu.xcworkspace -scheme LuLu -destination generic/platform=macOS -archivePath /private/tmp/rebild/archive/LuLu.xcarchive -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO CODE_SIGN_ENTITLEMENTS=
```

- the entitlements need a provisioning profile, which only the developer has: built without the entitlements file (entitlements are stored in the signature, which is removed before comparing)

| Toolchain check | Expected | Got | OK |
|---|---|---|---|
| xcodebuild -version | Build version 17F113 | Xcode 27.2 Build version 27B52 | no |

```
/tmp/rebild/src/LuLu/LuLu.xcodeproj: error: The macOS deployment target 'MACOSX_DEPLOYMENT_TARGET' is set to 10.15, but the range of supported deployment target versions is 12.0 to 27.2.x. (in target 'LuLu' from project 'LuLu')
/tmp/rebild/src/LuLu/LuLu.xcodeproj: error: "LuLu" requires a provisioning profile. Enable development signing and select a provisioning profile in the Signing & Capabilities editor. (in target 'LuLu' from project 'LuLu')
/tmp/rebild/src/LuLu/LuLu.xcodeproj: error: The macOS deployment target 'MACOSX_DEPLOYMENT_TARGET' is set to 10.15, but the range of supported deployment target versions is 12.0 to 27.2.x. (in target 'Extension' from project 'LuLu')
/tmp/rebild/src/LuLu/LuLu.xcodeproj: error: "Extension" requires a provisioning profile. Enable development signing and select a provisioning profile in the Signing & Capabilities editor. (in target 'Extension' from project 'LuLu')
/tmp/rebild/src/LuLu/LuLu.xcodeproj: error: The macOS deployment target 'MACOSX_DEPLOYMENT_TARGET' is set to 10.15, but the range of supported deployment target versions is 12.0 to 27.2.x. (in target 'Extension' from project 'LuLu')
/tmp/rebild/src/LuLu/LuLu.xcodeproj: error: The macOS deployment target 'MACOSX_DEPLOYMENT_TARGET' is set to 10.15, but the range of supported deployment target versions is 12.0 to 27.2.x. (in target 'LuLu' from project 'LuLu')
```
