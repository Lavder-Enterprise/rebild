# AltTab.app

|  |  |
|---|---|
| Input | alt-tab-macos/AltTab-11.10.2.zip (zip) |
| Bundle | AltTab.app com.lwouis.alt-tab-macos |
| Version | 11.10.2 (11.10.2) |
| Minimum macOS | 12.0 |
| BuildMachineOSBuild | 26B123 |
| DTCompiler | com.apple.compilers.llvm.clang.1_0 |
| DTPlatformBuild | 26A425 |
| DTPlatformName | macosx |
| DTPlatformVersion | 27.0 |
| DTSDKBuild | 26A425 |
| DTSDKName | macosx27.0 |
| DTXcode | 2710 |
| DTXcodeBuild | 27A9275 |
| Architectures | x86_64 arm64 |
| Signature | Developer ID Application: Louis Pontoise (QXD7GW8FHY) |
| Hardened runtime / flags | runtime |
| Signing timestamp | 16 Nov 2026 at 16:34:11 |
| Notarization ticket stapled | yes |
| Build path roots in the main binary | /Users/runner/work/alt-tab-macos/alt-tab-macos/ |
| codesign --verify --deep --strict | valid |
| spctl --assess | accepted, source=Notarized Developer ID |
| stapler validate | ticket valid |
| CDHash (x86_64) | 1027ddff25b7bed83650352d161a7119d94f3069 |
| CDHash (arm64) | 2a0fa7a772f82ff21c022b46464fb1ab2e25d30c |

- x86_64: UUID 6D5F60FC-7F24-3DA6-B8DF-EF246CB234DA, minos 12.0, sdk 27.0, ld 27037.1
- arm64: UUID C77B407C-56E0-3EC1-8056-93B972913A74, minos 12.0, sdk 27.0, ld 27037.1

## Nested code

| Path | Kind | Architectures |
|---|---|---|
| Contents/Frameworks/CrashReporter.framework | framework |  |
| Contents/Frameworks/Sparkle.framework | framework |  |
| Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app | app |  |
| Contents/Resources/ShortcutRecorder_ShortcutRecorder.bundle | bundle |  |
| Contents/Frameworks/CrashReporter.framework/Versions/A/CrashReporter | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/A/Autoupdate | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/A/Sparkle | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/MacOS/Updater | mach-o | x86_64 arm64 |
| Contents/MacOS/AltTab | mach-o | x86_64 arm64 |

## What it is allowed to do

| Executable | Entitlement | Value | Meaning |
|---|---|---|---|
| Contents/Frameworks/Sparkle.framework/Versions/A/Autoupdate | com.apple.security.app-sandbox | False | runs inside the App Sandbox |
| Contents/Frameworks/Sparkle.framework/Versions/A/Autoupdate | com.apple.security.cs.disable-library-validation | True | load code signed by anyone |
| Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/MacOS/Updater | com.apple.security.app-sandbox | False | runs inside the App Sandbox |
| Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/MacOS/Updater | com.apple.security.cs.disable-library-validation | True | load code signed by anyone |
| Contents/MacOS/AltTab | com.apple.security.app-sandbox | False | runs inside the App Sandbox |
| Contents/MacOS/AltTab | com.apple.security.cs.disable-library-validation | True | load code signed by anyone |

## What it installs to run in the background

Nothing.

## System frameworks

23 public, 1 private.
Among them: ScreenCaptureKit (screen recording), ServiceManagement (login items and background helpers).
Private: SkyLight.

## Hosts it names

certs.apple.com (5), github.com (3), in.appcenter.ms (1), mobile.events.data.microsoft.com (1), sparkle-project.org (2), www.andymatuschak.org (1)

The number is how many files contain the name. A name in a file is not proof that the app connects to it.

## AI components

No model files, on-device ML frameworks, ML libraries or AI service names found.
