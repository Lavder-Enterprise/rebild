# rebild recipe: stats

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Stats"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27B52"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes and .github/workflows/release.yaml. Check it against how the release is really built."
}
```

## What can stand in the way

- **signing**: 6 signing or notarization secrets are used; rebild does not need them, it removes signatures
- **toolchain**: CI does not pin an Xcode version: read the one that built a release from its Info.plist (rebild inspect)
- **build-script**: build phase «Set widgets extension version» writes values into a plist (Stats.xcodeproj)
- **build-script**: build phase «ShellScript» needs a tool that the repository may not pin (Stats.xcodeproj)
- **schemes**: several schemes archive an app: Stats, WidgetsExtension; proposed Stats

## What was read

- Schemes: SMC (archives no app, Release), Stats (archives an app, Release), WidgetsExtension (archives an app, Release)
- Archive commands in CI: `xcodebuild -scheme Stats -destination 'platform=macOS' -configuration Release archive -archivePath build/Stats.xcarchive` in .github/workflows/release.yaml; `xcodebuild -scheme Stats -destination 'platform=macOS' -configuration Release archive CODE_SIGNING_ALLOWED=NO` in .github/workflows/build.yaml; `xcodebuild  -scheme $(APP)  -destination 'platform=OS X,arch=x86_64'  -configuration Release archive  -archivePath $(BUILD_PATH)/$(APP).xcarchive` in Makefile; `xcodebuild  -scheme $(APP)  -destination 'platform=OS X,arch=x86_64'  -configuration Release archive  -archivePath $(BUILD_PATH)/$(APP).xcarchive` in makefile
- Xcode versions named in CI: none; runners: macos-latest, ubuntu-latest
- Files read: .github/workflows/build.yaml, .github/workflows/i18n.yaml, .github/workflows/issue-template.yaml, .github/workflows/linter.yaml, .github/workflows/release.yaml, .github/workflows/smc-tests.yaml, Makefile, makefile

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
