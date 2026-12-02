# rebild recipe: Rectangle

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Rectangle"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27B52"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes and .github/workflows/build.yml. Check it against how the release is really built."
}
```

## What can stand in the way

- **toolchain**: CI does not pin an Xcode version: read the one that built a release from its Info.plist (rebild inspect)

## What was read

- Schemes: Rectangle (archives an app, Release)
- Archive commands in CI: `xcodebuild -project "$XCODE_PROJECT" -scheme "$XCODE_SCHEME" archive CODE_SIGN_IDENTITY="$CODE_SIGN_IDENTITY" -archivePath "$BUILD_DIR/$XCODE_ARCHIVE"` in .github/workflows/build.yml
- Xcode versions named in CI: none; runners: xcode-27
- Files read: .github/workflows/build.yml

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
