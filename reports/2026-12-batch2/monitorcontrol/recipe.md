# rebild recipe: MonitorControl

## Proposed rebild.json

```json
{
  "xcodebuild": {
    "scheme": "MonitorControl"
  },
  "toolchain": [
    {
      "command": "xcodebuild -version",
      "expect": "Build version 17A400"
    }
  ],
  "notes": "Proposed by rebild from the Xcode schemes. Check it against how the release is really built."
}
```

## What can stand in the way

- **release-process**: no workflow or script in the repository builds the release: how it is built is not written down here
- **build-script**: build phase «[Format] Run SwiftFormat» needs a tool that the repository may not pin (MonitorControl.xcodeproj)
- **build-script**: build phase «Increase Build Number» writes values into a plist (MonitorControl.xcodeproj)
- **build-script**: build phase «Sync Version Numbers» writes values into a plist (MonitorControl.xcodeproj)
- **build-script**: build phase «[Lint] Run SwiftLint» needs a tool that the repository may not pin (MonitorControl.xcodeproj)
- **dependencies**: 3 package references follow a branch (2.x, main, master), not a version
- **toolchain**: the project targets macOS 10.14; the installed Xcode builds for 12.0 or later and refuses it: this project needs the older Xcode that built the release

## What was read

- Schemes: MonitorControl (archives an app, Release)
- Archive commands in CI: none
- Xcode versions named in CI: none; runners: none
- Files read: none

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
