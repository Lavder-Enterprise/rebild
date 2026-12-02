# rebild recipe: CotEditor

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "CotEditor-Sparkle"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27B52"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes. Check it against how the release is really built."
}
```

## What can stand in the way

- **release-process**: no workflow or script in the repository builds the release: how it is built is not written down here
- **schemes**: several schemes archive an app: CotEditor-Sparkle, CotEditor; proposed CotEditor-Sparkle

## What was read

- Schemes: CotEditor-Sparkle (archives an app, Release-Sparkle), CotEditor (archives an app, Release), Update Help Index (archives no app, Release)
- Archive commands in CI: none
- Xcode versions named in CI: 27.0; runners: xcode-27
- Files read: .github/workflows/codeql.yml, .github/workflows/test.yml, scripts/removeTreeSitterBundles.sh, scripts/updateHelpindex.sh, Scripts/removeTreeSitterBundles.sh, Scripts/updateHelpindex.sh

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
