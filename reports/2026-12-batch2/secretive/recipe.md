# rebild recipe: secretive

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Secretive",
    "project": "Sources/Secretive.xcodeproj"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27A266a"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes and .github/workflows/release.yml. Check it against how the release is really built."
}
```

## What can stand in the way

- **secrets**: the release workflow uses secrets that are not about signing: AGENT_PROFILE_DATA, HOST_PROFILE_DATA (.github/workflows/nightly.yml)
- **signing**: 6 signing or notarization secrets are used; rebild does not need them, it removes signatures
- **toolchain**: CI does not pin an Xcode version: read the one that built a release from its Info.plist (rebild inspect)
- **schemes**: several schemes archive an app: SecretAgent, Secretive; proposed Secretive

## What was read

- Schemes: PackageTests (archives no app, Release), SecretAgent (archives an app, Release), Secretive (archives an app, Release)
- Archive commands in CI: `xcodebuild -project Sources/Secretive.xcodeproj -scheme Secretive -configuration Release -archivePath Archive.xcarchive archive` in .github/workflows/release.yml; `xcodebuild -project Sources/Secretive.xcodeproj -scheme Secretive -configuration Release -archivePath Archive.xcarchive archive` in .github/workflows/nightly.yml; `xcodebuild -project Sources/Secretive.xcodeproj -scheme Secretive -configuration Release -archivePath Archive.xcarchive archive` in .github/workflows/oneoff.yml
- Xcode versions named in CI: none; runners: xcode-27
- Files read: .github/workflows/codeql.yml, .github/workflows/nightly.yml, .github/workflows/oneoff.yml, .github/workflows/release.yml, .github/workflows/test.yml, configure_team_id.sh

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
