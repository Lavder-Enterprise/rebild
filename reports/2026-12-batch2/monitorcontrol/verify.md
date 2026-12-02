# rebild verify: MonitorControl.app 4.4.0

**Warnings**

- DTXcodeBuild: release 17A400, this machine 27B52
- DTSDKBuild: release 25A352, this machine 26B118
- BuildMachineOSBuild: release 25G229, this machine 26B131
- toolchain: `xcodebuild -version` gave 'Xcode 27.2\nBuild version 27B52', the recipe expects 'Build version 17A400'

Release built on 2026-09-15T09:17:08Z (the timestamp in its asset catalog).

## Rebuild

|  |  |
|---|---|
| Source | src/MonitorControl @ fa7ed0abef68c3e5320936259779775f22d40dbb |
| Recipe | reports/2026-12-batch2/recipes/monitorcontrol.json |
| Scheme | MonitorControl |
| Work directory | /private/tmp/rebild |
| Result | xcodebuild failed, see the log |
| Seconds | 17.7 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project /private/tmp/rebild/src/MonitorControl.xcodeproj -scheme MonitorControl -destination generic/platform=macOS -archivePath /private/tmp/rebild/archive/MonitorControl.xcarchive -derivedDataPath /private/tmp/rebild/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO
```

| Toolchain check | Expected | Got | OK |
|---|---|---|---|
| xcodebuild -version | Build version 17A400 | Xcode 27.2 Build version 27B52 | no |

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| mediakeytap | None | 22293b608bb9 | https://github.com/MonitorControl/MediaKeyTap |
| settings | None | 879ea83a7bbc | https://github.com/sindresorhus/Settings |
| simplycoreaudio | None | 75970285e247 | https://github.com/rnine/SimplyCoreAudio |
| sparkle | None | 9042c8dbd9c6 | https://github.com/sparkle-project/Sparkle |
| swift-atomics | 0.0.3 | 3e95ba32cd1b | https://github.com/apple/swift-atomics.git |

```
/tmp/rebild/src/MonitorControl.xcodeproj: error: The macOS deployment target 'MACOSX_DEPLOYMENT_TARGET' is set to 10.14, but the range of supported deployment target versions is 12.0 to 27.2.x. (in target 'MonitorControlHelper' from project 'MonitorControl')
/tmp/rebild/src/MonitorControl.xcodeproj: error: The macOS deployment target 'MACOSX_DEPLOYMENT_TARGET' is set to 10.14, but the range of supported deployment target versions is 12.0 to 27.2.x. (in target 'MonitorControl' from project 'MonitorControl')
```
