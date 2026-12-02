# rebild recipe: Maccy

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "Maccy"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 27A9275"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes. Check it against how the release is really built."
}
```

## What can stand in the way

- **release-process**: no workflow or script in the repository builds the release: how it is built is not written down here

## What was read

- Schemes: Maccy (archives an app, Release)
- Archive commands in CI: none
- Xcode versions named in CI: none; runners: none
- Files read: none

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
