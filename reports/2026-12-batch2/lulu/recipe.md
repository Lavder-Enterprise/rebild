# rebild recipe: LuLu

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "LuLu",
    "workspace": "lulu.xcworkspace"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 17F113"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes. Check it against how the release is really built."
}
```

## What can stand in the way

- **release-process**: no workflow or script in the repository builds the release: how it is built is not written down here
- **toolchain**: the project targets macOS 10.15; the installed Xcode builds for 12.0 or later and refuses it: this project needs the older Xcode that built the release
- **schemes**: several schemes archive an app: Extension, LuLu; proposed LuLu

## What was read

- Schemes: Extension (archives an app, Release), LuLu (archives an app, Release)
- Archive commands in CI: none
- Xcode versions named in CI: none; runners: none
- Files read: none

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
