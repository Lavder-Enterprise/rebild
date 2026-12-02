# rebild recipe: alt-tab-macos

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Release",
    "action": "build",
    "settings": [
      "CURRENT_PROJECT_VERSION=11.10.2",
      "MARKETING_VERSION=11.10.2"
    ]
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27A9275"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes and Scripts/build_app.sh. Check it against how the release is really built."
}
```

## What can stand in the way

- **release-process**: the release is made with `xcodebuild build`, not `archive`: the app is taken from the build products (scripts/build_app.sh)
- **variables**: the version and build number are computed in CI: taken from the release (11.10.2, 11.10.2) (Scripts/build_app.sh)
- **schemes**: several schemes archive an app: Debug, Release; proposed Release

## What was read

- Schemes: Debug (archives an app, Debug), Release (archives an app, Release), Test (archives no app, Release)
- Archive commands in CI: `xcodebuild -project alt-tab-macos.xcodeproj -scheme Release -derivedDataPath DerivedData` in Scripts/build_app.sh; `xcodebuild -project alt-tab-macos.xcodeproj -scheme Release -derivedDataPath DerivedData` in scripts/build_app.sh
- Xcode versions named in CI: 27.1; runners: xcode-27
- Files read: .github/workflows/ci_cd.yml, scripts/build_app.sh, scripts/copy_sparkle_helpers.sh, scripts/determine_next_version.sh, scripts/ensure_generated_files_are_up_to_date.sh, scripts/extract_latest_changelog.sh, scripts/package_and_notarize_release.sh, scripts/print_env.sh, scripts/replace_environment_variables_in_app.sh, scripts/run_tests.sh, scripts/update_appcast.sh, scripts/update_readme_and_website.sh, scripts/update_website.sh, scripts/upload_symbols_to_appcenter.sh, Scripts/build_app.sh, Scripts/copy_sparkle_helpers.sh, Scripts/determine_next_version.sh, Scripts/ensure_generated_files_are_up_to_date.sh, Scripts/extract_latest_changelog.sh, Scripts/package_and_notarize_release.sh, Scripts/print_env.sh, Scripts/replace_environment_variables_in_app.sh, Scripts/run_tests.sh, Scripts/update_appcast.sh, Scripts/update_readme_and_website.sh, Scripts/update_website.sh, Scripts/upload_symbols_to_appcenter.sh

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
