# rebild recipe: hidden

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Hidden Bar"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27B52"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes and Scripts/release.sh. Check it against how the release is really built."
}
```

## What can stand in the way

- **toolchain**: CI does not pin an Xcode version: read the one that built a release from its Info.plist (rebild inspect)
- **schemes**: several schemes archive an app: Hidden Bar App Store, Hidden Bar; proposed Hidden Bar

## What was read

- Schemes: Hidden Bar App Store (archives an app, Release), Hidden Bar (archives an app, Release-Direct)
- Archive commands in CI: `xcodebuild archive -project "$PROJECT" -scheme "$SCHEME" -configuration Release  -archivePath "$out/HiddenBar.xcarchive" -derivedDataPath "$out/dd"  DEVELOPMENT_TEAM="$TEAM_ID" CODE_SIGN_STYLE=Automatic "${AUTH[@]}"` in Scripts/release-mas.sh; `xcodebuild archive -project "$PROJECT" -scheme 'Hidden Bar' -configuration Release-Direct -archivePath "$archive"  -onlyUsePackageVersionsFromResolvedFile CODE_SIGN_STYLE=Manual CODE_SIGN_IDENTITY='Developer ID Application'  DEVELOPMENT_TEAM="$TEAM_ID" OTHER_CODE_SIGN_FLAGS=--timestamp` in Scripts/release.sh; `xcodebuild archive -project "$PROJECT" -scheme "$SCHEME" -configuration Release  -archivePath "$out/HiddenBar.xcarchive" -derivedDataPath "$out/dd"  DEVELOPMENT_TEAM="$TEAM_ID" CODE_SIGN_STYLE=Automatic "${AUTH[@]}"` in scripts/release-mas.sh; `xcodebuild archive -project "$PROJECT" -scheme 'Hidden Bar' -configuration Release-Direct -archivePath "$archive"  -onlyUsePackageVersionsFromResolvedFile CODE_SIGN_STYLE=Manual CODE_SIGN_IDENTITY='Developer ID Application'  DEVELOPMENT_TEAM="$TEAM_ID" OTHER_CODE_SIGN_FLAGS=--timestamp` in scripts/release.sh
- Xcode versions named in CI: none; runners: ubuntu-24.04, xcode-27
- Files read: .github/workflows/ci.yml, scripts/install-local.sh, scripts/release-mas.sh, scripts/release.sh, scripts/test-install-local.sh, scripts/test-release-mas.sh, scripts/test-release.sh, scripts/test.sh, Scripts/install-local.sh, Scripts/release-mas.sh, Scripts/release.sh, Scripts/test-install-local.sh, Scripts/test-release-mas.sh, Scripts/test-release.sh, Scripts/test.sh

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
