# rebild verify: Hidden Bar.app 1.13.4

**Toolchain warnings**

- --auto: the first rebuild was different; rebuilt with a source root of 127 characters, as in the release

## Rebuild

|  |  |
|---|---|
| Source | src/hidden @ 45966562c4678062ac74bd228e18a46512780004 |
| Recipe | none (xcodebuild) |
| Scheme | Hidden Bar |
| Work directory | /private/tmp/rebild-auto |
| Result | ok |
| Seconds | 32.8 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project '/private/tmp/rebild-auto/src-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx/Hidden Bar.xcodeproj' -scheme 'Hidden Bar' -destination generic/platform=macOS -archivePath '/private/tmp/rebild-auto/archive/Hidden Bar.xcarchive' -derivedDataPath /private/tmp/rebild-auto/DerivedData -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO
```

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| hotkey | 0.1.3 | c13662730cb5 | https://github.com/soffes/HotKey/ |
| sparkle | 2.10.1 | ab7d71291238 | https://github.com/sparkle-project/Sparkle |

## Comparison

**Verdict: equivalent: no code differs; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | release | rebuild |
|---|---|---|
| Input | hidden/Hidden-Bar-v1.13.4-macos.zip | rebuild-matched/Hidden Bar.app |
| Version | 1.13.4 (25) | 1.13.4 (25) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Dwarves Foundation Company Limited (W777S7V8TN) | adhoc (team not set) |
| Notarization ticket | yes | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / ticket valid | valid / rejected / no valid stapled ticket |
| Nested bundles | 4 | 4 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

87 files in release. 85 identical, 2 different, 0 only in release, 0 only in rebuild. Mach-O: 1 of 6 differ. Categories: generated 1, metadata 1.

Removed before comparing: 6 signatures in release, 6 in rebuild; files Contents/CodeResources, Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 677 pages of 12 binary slices. Recomputed over rebuild: 663 of the 663 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 677 pages of 12 binary slices. Recomputed over release: 663 of the 663 pages after the load commands match, and 0 of the 14 pages that hold the header and load commands (signing changes those).

## Causes

1. **macho-metadata**: Mach-O files that differ only in UUID or build version load commands

   ```
   [
     "Contents/MacOS/Hidden Bar"
   ]
   ```
2. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib"
   ]
   ```

## Components

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 32 | 2 | 0 | 0 | equivalent |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/Hidden Bar | mach-o | metadata | x86_64: 1173560 vs 1173560 bytes; load commands LC_UUID / arm64: 1086704 vs 1086704 bytes; load commands LC_UUID |
| Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
