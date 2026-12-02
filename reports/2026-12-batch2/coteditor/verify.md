# rebild verify: CotEditor.app 7.2.0

**Warnings**

- --auto: the previous rebuild was different; the release was built from a source root of 46 characters, this rebuild's has 16, and with a DerivedData folder of 91 characters, this rebuild's has 32; building in /Users/Shared/rebild, where every folder has one spelling, then rebuilt

Release built on 2026-11-23T12:42:46Z (the timestamp in its asset catalog).

## Rebuild

|  |  |
|---|---|
| Source | src/CotEditor @ ffa336f08dc7627c32059f23a3868b52ec696851 |
| Recipe | reports/2026-12-batch2/recipes/coteditor.json |
| Scheme | CotEditor-Sparkle |
| Work directory | /Users/Shared/rebild |
| Result | ok |
| Seconds | 363.2 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
xcodebuild archive -project /Users/Shared/rebild/src-xxxxxxxxxxxxxxxxxxxx/CotEditor.xcodeproj -scheme CotEditor-Sparkle -destination generic/platform=macOS -archivePath /Users/Shared/rebild/archive/CotEditor-Sparkle.xcarchive -derivedDataPath /Users/Shared/rebild/DD-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx -onlyUsePackageVersionsFromResolvedFile 'CODE_SIGN_IDENTITY=$(REBILD_ID_$(REBILD_HAS_$(inherited:identifier):default=YES))' REBILD_HAS_=NO REBILD_ID_NO= REBILD_ID_YES=- CODE_SIGN_STYLE=Manual PROVISIONING_PROFILE_SPECIFIER= PROVISIONING_PROFILE= 'ARCHS=x86_64 arm64' ONLY_ACTIVE_ARCH=NO -skipPackagePluginValidation -skipMacroValidation CODE_SIGN_ENTITLEMENTS=
```

- the project uses package plug-ins or macros: they ran without Xcode's trust prompt
- the entitlements need a provisioning profile, which only the developer has: built without the entitlements file (entitlements are stored in the signature, which is removed before comparing)

| Toolchain check | Expected | Got | OK |
|---|---|---|---|
| xcodebuild -version | Build version 27B52 | Xcode 27.2 Build version 27B52 | yes |

Swift packages resolved by xcodebuild:

| Package | Version | Revision | Location |
|---|---|---|---|
| sparkle | 2.10.1 | ab7d71291238 | https://github.com/sparkle-project/Sparkle |
| swift-argument-parser | 1.8.2 | 6a52f3251125 | https://github.com/apple/swift-argument-parser |
| swift-numerics | 1.1.1 | 0c0290ff6b24 | https://github.com/apple/swift-numerics.git |
| swift-tree-sitter | 0.10.0 | f97df5852969 | https://github.com/tree-sitter/swift-tree-sitter |
| swiftlintplugins | 0.65.1 | ef7d692fc670 | https://github.com/SimplyDanny/SwiftLintPlugins |
| tree-sitter | 0.25.10 | da6fe9beb4f7 | https://github.com/tree-sitter/tree-sitter |
| tree-sitter-bash | 0.25.1 | a06c2e4415e9 | https://github.com/tree-sitter/tree-sitter-bash |
| tree-sitter-c | 0.24.2 | b780e47fc780 | https://github.com/tree-sitter/tree-sitter-c |
| tree-sitter-c-sharp | 0.24.0 | d4bbe18103c3 | https://github.com/tree-sitter/tree-sitter-c-sharp |
| tree-sitter-cpp | 0.23.4 | f41e1a044c8a | https://github.com/tree-sitter/tree-sitter-cpp |
| tree-sitter-css | None | c094c8650aeb | https://github.com/1024jp/tree-sitter-css |
| tree-sitter-go | 0.25.0 | 1547678a9da5 | https://github.com/tree-sitter/tree-sitter-go |
| tree-sitter-html | 0.23.2 | 5a5ca8551a17 | https://github.com/tree-sitter/tree-sitter-html |
| tree-sitter-java | 0.23.5 | 94703d5a6bed | https://github.com/tree-sitter/tree-sitter-java |
| tree-sitter-javascript | None | 0f459c8e007c | https://github.com/1024jp/tree-sitter-javascript |
| tree-sitter-kotlin | 0.3.8 | e1a2d5ad1f61 | https://github.com/fwcd/tree-sitter-kotlin |
| tree-sitter-latex | None | e27d10e475cb | https://github.com/1024jp/tree-sitter-latex |
| tree-sitter-lua | None | 2dd49fe55355 | https://github.com/1024jp/tree-sitter-lua |
| tree-sitter-make | 1.1.1 | 5e9e8f8ff338 | https://github.com/tree-sitter-grammars/tree-sitter-make |
| tree-sitter-markdown | 0.5.4 | 41ff24a6c775 | https://github.com/tree-sitter-grammars/tree-sitter-markdown |
| tree-sitter-php | 0.25.2 | c1e13490bd65 | https://github.com/tree-sitter/tree-sitter-php |
| tree-sitter-python | None | 42b752e6e26c | https://github.com/1024jp/tree-sitter-python |
| tree-sitter-ruby | 0.23.1 | 71bd32fb7607 | https://github.com/tree-sitter/tree-sitter-ruby |
| tree-sitter-rust | 0.24.2 | 77a3747266f4 | https://github.com/tree-sitter/tree-sitter-rust |
| tree-sitter-scala | 0.26.13 | e8728b1c62ea | https://github.com/tree-sitter/tree-sitter-scala |
| tree-sitter-sql | None | 2d088525f3f9 | https://github.com/DerekStride/tree-sitter-sql |
| tree-sitter-swift | None | 82bb3a533e08 | https://github.com/alex-pinkus/tree-sitter-swift |
| tree-sitter-typescript | 0.23.2 | f975a621f4e7 | https://github.com/tree-sitter/tree-sitter-typescript |
| wfcolorcode | 4.0.2 | 4c0805e43224 | https://github.com/1024jp/WFColorCode |
| yams | 6.2.2 | a27b21e0c81c | https://github.com/jpsim/Yams |

## Comparison

**Verdict: different: see the causes below**

|  | release | rebuild |
|---|---|---|
| Input | CotEditor/CotEditor_7.2.0.dmg | rebuild-matched/CotEditor.app |
| Version | 7.2.0 (860) | 7.2.0 (860) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | Developer ID Application: Mineko IMANISHI (HT3Z3A72WZ) | adhoc (team not set) |
| Notarization ticket | yes | no |
| Gatekeeper (codesign / spctl / stapler) | valid / accepted, source=Notarized Developer ID / ticket valid | valid / rejected / no valid stapled ticket |
| Nested bundles | 12 | 12 |
| Mach-O files | 6 | 6 |
| Build path roots in the main binary | none | none |

## Summary

1940 files in release. 1931 identical, 9 different, 0 only in release, 0 only in rebuild. Mach-O: 0 of 6 differ. Categories: generated 5, resource 4.

Mach-O files, byte for byte after removing signatures: 6 of 6 identical. Other files that differ: 5 generated, 4 resource.

Removed before comparing: 6 signatures in release, 6 in rebuild; files Contents/CodeResources, Contents/_CodeSignature/, Contents/embedded.provisionprofile, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (release) and Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/_CodeSignature/ (rebuild).

Signed pages: the code signatures in release hash 18219 pages of 12 binary slices. Recomputed over rebuild: 18204 of the 18204 pages after the load commands match, and 1 of the 15 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 18219 pages of 12 binary slices. Recomputed over release: 18204 of the 18204 pages after the load commands match, and 1 of the 15 pages that hold the header and load commands (signing changes those).

## Causes

1. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/Info.plist",
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/NSViewController-uzB-9o-Idl.nib",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/Info.plist",
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/NSViewController-bU7-R8-ocO.nib"
   ]
   ```
2. **nibs**: 2 compiled nibs differ in their object graph

   ```
   {
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/uzB-9o-Idl-view-8CD-v6-nsP.nib": [
       "              NSScrollAmts = data:412000004120000041d0000041d00000",
       "              NSCornerView -> (child)"
     ],
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/bU7-R8-ocO-view-abc-de-fgh.nib": [
       "                        NS.bytes = str:.",
       "                        NS.bytes = str:,"
     ]
   }
   ```
3. **scroll-bars**: 1 compiled nibs differ in the layout of a scroll view (a corner view present on one side only, or a size 15 to 17 points apart): ibtool compiles in the scroll bar preference of the build machine (System Settings > Appearance > Show scroll bars). Not a proof: rebuild with the release machine's preference to check

   ```
   [
     "Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/uzB-9o-Idl-view-8CD-v6-nsP.nib"
   ]
   ```
4. **locale**: 1 compiled nibs hold the decimal and grouping separators in swapped places: ibtool compiles number formatters with the region of the build machine (decimal point or decimal comma). Not a proof: rebuild with the release machine's region to check

   ```
   [
     "Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/bU7-R8-ocO-view-abc-de-fgh.nib"
   ]
   ```
5. **assets**: Asset catalogs differ in their renditions

   ```
   {
     "Contents/Resources/Assets.car": {
       "header": {
         "Timestamp": [
           1795437766,
           1796197283
         ]
       },
       "assets": [
         709,
         709
       ],
       "renditions": "6 renditions differ after masking generated names",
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
       "ic07: 328 of 16384 pixels, largest difference 4 of 255",
       "ic11: 11 of 1024 pixels, largest difference 1 of 255",
       "ic13: 1358 of 65536 pixels, largest difference 2 of 255"
     ]
   }
   ```

## Components

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 1696 | 9 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework | 48 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | 3 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_CharacterInfo.bundle | 39 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_FileEncoding.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_LineEnding.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/EditorCore_StringUtils.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/MacUI_ControlUI.bundle | 2 | 0 | 0 | 0 | identical |
| Contents/Resources/MacUI_Shortcut.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/Syntax_SyntaxFormat.bundle | 20 | 0 | 0 | 0 | identical |
| Contents/Resources/Syntax_SyntaxParsers.bundle | 48 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Resources/AppIcon.icns | icon | resource | ic07 328 of 16384 pixels differ (largest difference 4 of 255); ic11 11 of 1024 pixels differ (largest difference 1 of 255); ic13 1358 of 65536 pixels differ (largest difference 2 of 255) |
| Contents/Resources/Assets.car | asset-catalog | resource | header keys Timestamp; 6 renditions differ after masking generated names: AppIcon128x128_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon256x256_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon512x512_NSAppearanceNameSystem_<generated>.png (SizeOnDisk), AppIcon1024x1024_NSAppearanceNameSystem_<generated>.png (SizeOnDisk) |
| Contents/Resources/Base.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/NSViewController-uzB-9o-Idl.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/Base.lproj/MultipleReplaceView.storyboardc/uzB-9o-Idl-view-8CD-v6-nsP.nib | nib | resource | objects [439, 439]; first difference:               NSScrollAmts = data:412000004120000041d0000041d00000 /               NSCornerView -> (child) |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/Info.plist | info-plist | generated | keys: NSViewControllerIdentifiersToUUIDs |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/NSViewController-bU7-R8-ocO.nib | nib | generated | same object graph except identifiers generated at build time (UUIDs) |
| Contents/Resources/Base.lproj/PrintPanelAccessory.storyboardc/bU7-R8-ocO-view-abc-de-fgh.nib | nib | resource | objects [689, 689]; first difference:                         NS.bytes = str:. /                         NS.bytes = str:, |
