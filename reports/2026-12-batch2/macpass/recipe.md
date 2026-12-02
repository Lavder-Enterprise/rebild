# rebild recipe: MacPass

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "MacPass",
    "action": "build"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 13C100"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes and Scripts/prepare_release.sh. Check it against how the release is really built."
}
```

## What can stand in the way

- **release-process**: the release is made with `xcodebuild build`, not `archive`: the app is taken from the build products (scripts/prepare_release.sh)
- **build-script**: build phase «Versioning» reads git: a shallow clone or another history gives other values (MacPass.xcodeproj)
- **build-script**: build phase «Versioning» reads the clock: the output changes at every build (MacPass.xcodeproj)
- **build-script**: build phase «Versioning» writes values into a plist (MacPass.xcodeproj)
- **toolchain**: the project targets macOS 10.13; the installed Xcode builds for 12.0 or later and refuses it: this project needs the older Xcode that built the release

## What was read

- Schemes: MacPass (archives an app, Release)
- Archive commands in CI: `xcodebuild build -configuration Release -project MacPass.xcodeproj -scheme MacPass CODE_SIGNING_REQUIRED=NO -derivedDataPath "${DERIVED_DATA_FOLDER}"` in Scripts/prepare_release.sh; `xcodebuild build -configuration Release -project MacPass.xcodeproj -scheme MacPass CODE_SIGNING_REQUIRED=NO -derivedDataPath "${DERIVED_DATA_FOLDER}"` in scripts/prepare_release.sh
- Xcode versions named in CI: none; runners: macos-10.15
- Files read: .github/workflows/nightly.yml, scripts/extract_localizeables.sh, scripts/list_of_contributors.sh, scripts/prepare_release.sh, scripts/update_continous_release.sh, scripts/update_plugin_repository.sh, Scripts/extract_localizeables.sh, Scripts/list_of_contributors.sh, Scripts/prepare_release.sh, Scripts/update_continous_release.sh, Scripts/update_plugin_repository.sh

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
