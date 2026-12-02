# rebild recipe: Thaw

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Thaw"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27B5028f"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes. Check it against how the release is really built."
}
```

## What can stand in the way

- **external-step**: a build step runs in an action or workflow outside this repository: thaw-app/org-ci/actions/build (.github/workflows/build-dmg.yml, .github/workflows/release.yml)
- **external-step**: a build step runs in an action or workflow outside this repository: thaw-app/org-ci/actions/export-and-package (.github/workflows/build-dmg.yml, .github/workflows/release.yml)
- **external-step**: a build step runs in an action or workflow outside this repository: thaw-app/org-ci/actions/pr-build-command (.github/workflows/pr-trigger.yml)
- **secrets**: the release workflow uses secrets that are not about signing: LEGACY_APPCAST_TOKEN (.github/workflows/release.yml)
- **signing**: 8 signing or notarization secrets are used; rebild does not need them, it removes signatures
- **toolchain**: CI does not pin an Xcode version: read the one that built a release from its Info.plist (rebild inspect)
- **build-script**: build phase «Stamp Git SHA» reads git: a shallow clone or another history gives other values (Thaw.xcodeproj)
- **build-script**: build phase «Stamp Git SHA» writes values into a plist (Thaw.xcodeproj)
- **build-script**: build phase «SwiftLint» needs a tool that the repository may not pin (Thaw.xcodeproj)

## What was read

- Schemes: MenuBarCaptureService (archives no app, Release), MenuBarItemService (archives no app, Release), Thaw (archives an app, Release)
- Archive commands in CI: none
- Xcode versions named in CI: 26.6, latest; runners: macos-26, ubuntu-latest, ubuntu-slim, xcode-27
- Files read: .github/workflows/assign-agentic-issues.yml, .github/workflows/attest-build-provenance.yml, .github/workflows/block-translation.yml, .github/workflows/build-dmg.yml, .github/workflows/ci.yml, .github/workflows/codeql.yml, .github/workflows/copilot-setup-steps.yml, .github/workflows/dependency-sca.yml, .github/workflows/fuzz.yml, .github/workflows/issue-triage.lock.yml, .github/workflows/pr-cache-cleanup.yml, .github/workflows/pr-metadata.yml, .github/workflows/pr-trigger.yml, .github/workflows/promote.yml, .github/workflows/release.yml, .github/workflows/remove.yml, .github/workflows/scorecard.yml, .github/workflows/stale.yml, scripts/generate-swiftlint-inputs.sh, scripts/release.sh, Scripts/generate-swiftlint-inputs.sh, Scripts/release.sh

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
