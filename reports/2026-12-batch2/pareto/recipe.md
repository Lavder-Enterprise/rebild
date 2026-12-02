# rebild recipe: pareto-mac

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Pareto Security",
    "args": [
      "-clonedSourcePackagesDirPath",
      "SourcePackages"
    ],
    "settings": [
      "CURRENT_PROJECT_VERSION=16009",
      "MARKETING_VERSION=1.51.0"
    ],
    "resolve_packages": true,
    "packages_before": "2026-11-29T15:00:22Z"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27B52"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes and Makefile. Check it against how the release is really built."
}
```

## What can stand in the way

- **secrets**: the release workflow uses secrets that are not about signing: SENTRY_AUTH_TOKEN, SETAPP_AUTOMATION_TOKEN (.github/workflows/release.yml)
- **signing**: 8 signing or notarization secrets are used; rebild does not need them, it removes signatures
- **dependencies**: Swift packages are used but no Package.resolved is committed: dependency versions are not pinned, a rebuild gets the versions of its own day (use --packages-before with the date of the release)
- **dependencies**: 5 package references follow a branch (main, spm), not a version
- **variables**: the build command takes settings from variables rebild cannot see: $(VERSION_FLAGS) (Makefile)
- **variables**: the version and build number are computed in CI: taken from the release (1.51.0, 16009) (Makefile)

## What was read

- Schemes: Pareto Security (archives an app, Release)
- Archive commands in CI: `xcodebuild -project "Pareto Security.xcodeproj" -clonedSourcePackagesDirPath SourcePackages -scheme "Pareto Security" -destination platform=macOS archive -archivePath app.xcarchive -configuration Release -allowProvisioningUpdates $(VERSION_FLAGS)` in Makefile; `xcodebuild -project "Pareto Security.xcodeproj" -clonedSourcePackagesDirPath SourcePackages -scheme "Pareto Security SetApp" -destination platform=macOS archive -archivePath setapp.xcarchive -configuration Release -allowProvisioningUpdates $(VERSION_FLAGS)` in Makefile; `xcodebuild -project "Pareto Security.xcodeproj" -clonedSourcePackagesDirPath SourcePackages -scheme "Pareto Security" -destination platform=macOS archive -archivePath app.xcarchive -configuration Release -allowProvisioningUpdates $(VERSION_FLAGS)` in makefile; `xcodebuild -project "Pareto Security.xcodeproj" -clonedSourcePackagesDirPath SourcePackages -scheme "Pareto Security SetApp" -destination platform=macOS archive -archivePath setapp.xcarchive -configuration Release -allowProvisioningUpdates $(VERSION_FLAGS)` in makefile
- Xcode versions named in CI: ${{; runners: ubuntu-26.04, xcode-27
- Files read: [one workflow file name withheld], .github/workflows/release.yml, .github/workflows/test.yml, .github/workflows/verify-lockfile.yml, Makefile, makefile

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
