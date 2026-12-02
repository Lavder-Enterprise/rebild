# rebild verify: Stats.app 3.1.2

**Toolchain warnings**

- release source root /Users/[user]/Projects/stats/ (33 characters); building with the same length

## Rebuild

|  |  |
|---|---|
| Source | src/stats @ fa4235cd83f19f05d9369dd10c3d2ca8ab880fc6 |
| Recipe | none (xcodebuild) |
| Scheme | Stats |
| Work directory | /private/tmp/rebild-p |
| Result | ok |
| Seconds | 103.8 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project /private/tmp/rebild-p/src-xxxxxxxxxxxxxx/Stats.xcodeproj -scheme Stats -destination generic/platform=macOS -archivePath /private/tmp/rebild-p/archive/Stats.xcarchive -derivedDataPath /private/tmp/rebild-p/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO
```

## Comparison

**Verdict: equivalent: no code differs; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | release | rebuild |
|---|---|---|
| Input | stats/Stats.dmg | rebuild/Stats.app |
| Version | 3.1.2 (859) | 3.1.2 (859) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Serhiy Mytrovtsiy (RP2S87B72W) | adhoc (team not set) |
| Notarization ticket | yes | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / ticket valid | valid / rejected / no valid stapled ticket |
| Nested bundles | 14 | 14 |
| Mach-O files | 17 | 17 |
| Build path roots in the main binary | /Users/[user]/Projects/stats/Stats/ | /tmp/rebild-p/src-xxxxxxxxxxxxxx/Stats/ |

## Summary

175 files in release. 157 identical, 18 different, 0 only in release, 0 only in rebuild. Mach-O: 17 of 17 differ. Categories: build-path 11, generated 1, metadata 6.

Removed before comparing: 17 signatures in release, 17 in rebuild; files Contents/CodeResources, Contents/_CodeSignature/, Contents/Frameworks/Battery.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Bluetooth.framework/Versions/A/_CodeSignature/, Contents/Frameworks/CPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Clock.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Disk.framework/Versions/A/_CodeSignature/, Contents/Frameworks/GPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Kit.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/, Contents/Frameworks/RAM.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Remote.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sensors.framework/Versions/A/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLogin.app/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Frameworks/Battery.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Bluetooth.framework/Versions/A/_CodeSignature/, Contents/Frameworks/CPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Clock.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Disk.framework/Versions/A/_CodeSignature/, Contents/Frameworks/GPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Kit.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/, Contents/Frameworks/RAM.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Remote.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sensors.framework/Versions/A/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLogin.app/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 2195 pages of 34 binary slices. Recomputed over rebuild: 2118 of the 2146 pages after the load commands match, and 0 of the 49 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 2195 pages of 34 binary slices. Recomputed over release: 2118 of the 2146 pages after the load commands match, and 0 of the 49 pages that hold the header and load commands (signing changes those).

## Causes

1. **build-path**: Absolute build paths are embedded in the binaries and differ

   ```
   {
     "roots_a": [
       "/Users/[user]/Projects/stats/"
     ],
     "roots_b": [
       "/tmp/rebild-p/src-xxxxxxxxxxxxxx/"
     ],
     "files_with_paths": [
       11,
       11
     ]
   }
   ```
2. **build-path-strings**: Mach-O files whose only changed bytes are embedded build paths of the same length

   ```
   [
     "Contents/Frameworks/Battery.framework/Versions/A/Battery",
     "Contents/Frameworks/Bluetooth.framework/Versions/A/Bluetooth",
     "Contents/Frameworks/CPU.framework/Versions/A/CPU",
     "Contents/Frameworks/Disk.framework/Versions/A/Disk",
     "Contents/Frameworks/GPU.framework/Versions/A/GPU",
     "Contents/Frameworks/Kit.framework/Versions/A/Kit",
     "Contents/Frameworks/Net.framework/Versions/A/Net",
     "Contents/Frameworks/RAM.framework/Versions/A/RAM",
     "Contents/Frameworks/Sensors.framework/Versions/A/Sensors",
     "Contents/MacOS/Stats",
     "Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/Net"
   ]
   ```
3. **macho-metadata**: Mach-O files that differ only in UUID or build version load commands

   ```
   [
     "Contents/Frameworks/Clock.framework/Versions/A/Clock",
     "Contents/Frameworks/Remote.framework/Versions/A/Remote",
     "Contents/Library/LaunchServices/eu.exelban.Stats.SMC.Helper",
     "Contents/Library/LoginItems/LaunchAtLogin.app/Contents/MacOS/LaunchAtLogin",
     "Contents/PlugIns/WidgetsExtension.appex/Contents/MacOS/WidgetsExtension",
     "Contents/Resources/smc"
   ]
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
| (app) | 53 | 4 | 0 | 0 | equivalent |
| Contents/Frameworks/Battery.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Bluetooth.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/CPU.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Clock.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Disk.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/GPU.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Kit.framework | 10 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Net.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/RAM.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Remote.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Sensors.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/LaunchAtLogin.app | 3 | 1 | 0 | 0 | equivalent |
| Contents/PlugIns/WidgetsExtension.appex | 43 | 1 | 0 | 0 | equivalent |
| Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework | 6 | 1 | 0 | 0 | equivalent |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Frameworks/Battery.framework/Versions/A/Battery | mach-o | build-path | x86_64: 212872 vs 212872 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 / arm64: 220536 vs 220536 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Bluetooth.framework/Versions/A/Bluetooth | mach-o | build-path | x86_64: 221104 vs 221104 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 / arm64: 235952 vs 235952 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/CPU.framework/Versions/A/CPU | mach-o | build-path | x86_64: 388464 vs 388464 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 / arm64: 391888 vs 391888 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Clock.framework/Versions/A/Clock | mach-o | metadata | x86_64: 262736 vs 262736 bytes; load commands LC_UUID / arm64: 282840 vs 282840 bytes; load commands LC_UUID |
| Contents/Frameworks/Disk.framework/Versions/A/Disk | mach-o | build-path | x86_64: 536848 vs 536848 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 2 vs 2 / arm64: 526280 vs 526280 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 2 vs 2 |
| Contents/Frameworks/GPU.framework/Versions/A/GPU | mach-o | build-path | x86_64: 327248 vs 327248 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 / arm64: 353144 vs 353144 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Kit.framework/Versions/A/Kit | mach-o | build-path | x86_64: 2270328 vs 2270328 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 7 vs 7 / arm64: 2149632 vs 2149632 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 7 vs 7 |
| Contents/Frameworks/Net.framework/Versions/A/Net | mach-o | build-path | x86_64: 560832 vs 560832 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 2 vs 2 / arm64: 559088 vs 559088 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 2 vs 2 |
| Contents/Frameworks/RAM.framework/Versions/A/RAM | mach-o | build-path | x86_64: 312248 vs 312248 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 / arm64: 331696 vs 331696 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Remote.framework/Versions/A/Remote | mach-o | metadata | x86_64: 399528 vs 399528 bytes; load commands LC_UUID / arm64: 400360 vs 400360 bytes; load commands LC_UUID |
| Contents/Frameworks/Sensors.framework/Versions/A/Sensors | mach-o | build-path | x86_64: 444304 vs 444304 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 / arm64: 462312 vs 462312 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 1 vs 1 |
| Contents/Library/LaunchServices/eu.exelban.Stats.SMC.Helper | mach-o | metadata | x86_64: 76792 vs 76792 bytes; load commands LC_UUID / arm64: 100640 vs 100640 bytes; load commands LC_UUID |
| Contents/Library/LoginItems/LaunchAtLogin.app/Contents/MacOS/LaunchAtLogin | mach-o | metadata | x86_64: 25968 vs 25968 bytes; load commands LC_UUID / arm64: 54528 vs 54528 bytes; load commands LC_UUID |
| Contents/MacOS/Stats | mach-o | build-path | x86_64: 396656 vs 396656 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 3 vs 3 / arm64: 372800 vs 372800 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 3 vs 3 |
| Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/Net | mach-o | build-path | x86_64: 560832 vs 560832 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 2 vs 2 / arm64: 559088 vs 559088 bytes; changed __TEXT,__cstring; load commands LC_UUID; paths 2 vs 2 |
| Contents/PlugIns/WidgetsExtension.appex/Contents/MacOS/WidgetsExtension | mach-o | metadata | x86_64: 55896 vs 55896 bytes; load commands LC_UUID / arm64: 80368 vs 80368 bytes; load commands LC_UUID |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/smc | mach-o | metadata | x86_64: 74296 vs 74296 bytes; load commands LC_UUID / arm64: 94832 vs 94832 bytes; load commands LC_UUID |
