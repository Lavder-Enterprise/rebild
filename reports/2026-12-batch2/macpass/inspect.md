# MacPass.app

|  |  |
|---|---|
| Input | MacPass/MacPass-0.8.2.zip (zip) |
| Bundle | MacPass.app com.hicknhacksoftware.MacPass |
| Version | 0.8.2 (26031) |
| Minimum macOS | 10.13 |
| BuildMachineOSBuild | 20G415 |
| DTCompiler | com.apple.compilers.llvm.clang.1_0 |
| DTPlatformBuild | 13C100 |
| DTPlatformName | macosx |
| DTPlatformVersion | 12.1 |
| DTSDKBuild | 21C46 |
| DTSDKName | macosx12.1 |
| DTXcode | 1321 |
| DTXcodeBuild | 13C100 |
| Architectures | x86_64 arm64 |
| Signature | Developer ID Application: Michael Starke (55SM4L4Z97) |
| Hardened runtime / flags | runtime |
| Signing timestamp | 2 Sep 2026 at 15:40:55 |
| Notarization ticket stapled | yes |
| Build path roots in the main binary | /Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/clang/13.0.0/lib/darwin/, /var/folders/d7/xywnx2jx0cbdnwng56q2lsmr0000gp/T/Build/Intermediates.noindex/MacPass.build/Release/MacPass.build/Objects-normal/ |
| codesign --verify --deep --strict | valid |
| spctl --assess | accepted, source=Notarized Developer ID |
| stapler validate | ticket valid |
| CDHash (x86_64) | ee9111e3673a61613529a63283a184235dcacad0 |
| CDHash (arm64) | d0c70faf4681abda0db8ab6e48235c85772854ef |

- x86_64: UUID ABE009FA-0579-3E2C-AB8A-77962653E865, minos None, sdk None, 
- arm64: UUID 0087F7AD-B09B-35C0-A0C1-CE658ECBD54A, minos 11.0, sdk 12.1, ld 711.0

## Nested code

| Path | Kind | Architectures |
|---|---|---|
| Contents/Frameworks/HNHUi.framework | framework |  |
| Contents/Frameworks/KeePassKit.framework | framework |  |
| Contents/Frameworks/KissXML.framework | framework |  |
| Contents/Frameworks/Sparkle.framework | framework |  |
| Contents/Frameworks/TransformerKit.framework | framework |  |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Autoupdate.app | app |  |
| Contents/Frameworks/HNHUi.framework/Versions/A/HNHUi | mach-o | x86_64 arm64 |
| Contents/Frameworks/KeePassKit.framework/Versions/A/KeePassKit | mach-o | x86_64 arm64 |
| Contents/Frameworks/KissXML.framework/Versions/A/KissXML | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/A/Sparkle | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Autoupdate.app/Contents/MacOS/Autoupdate | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Autoupdate.app/Contents/MacOS/fileop | mach-o | x86_64 arm64 |
| Contents/Frameworks/TransformerKit.framework/Versions/A/TransformerKit | mach-o | x86_64 arm64 |
| Contents/MacOS/MacPass | mach-o | x86_64 arm64 |

## What it is allowed to do

| Executable | Entitlement | Value | Meaning |
|---|---|---|---|
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Autoupdate.app/Contents/MacOS/Autoupdate | com.apple.security.automation.apple-events | True | control other apps (Apple Events) |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Autoupdate.app/Contents/MacOS/Autoupdate | com.apple.security.cs.disable-library-validation | True | load code signed by anyone |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Autoupdate.app/Contents/MacOS/fileop | com.apple.security.automation.apple-events | True | control other apps (Apple Events) |
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/Autoupdate.app/Contents/MacOS/fileop | com.apple.security.cs.disable-library-validation | True | load code signed by anyone |
| Contents/MacOS/MacPass | com.apple.security.automation.apple-events | True | control other apps (Apple Events) |
| Contents/MacOS/MacPass | com.apple.security.cs.disable-library-validation | True | load code signed by anyone |

| Asks for | Key | Text shown to the user |
|---|---|---|
| control of other apps | NSAppleEventsUsageDescription | MacPass might use AppleEvents to perform Autotype functionality |
| the Desktop folder | NSDesktopFolderUsageDescription | MacPass accesses the Desktop to load and save your databases and/or key files there |
| the Documents folder | NSDocumentsFolderUsageDescription | MacPass accesses the Documents folder to load and save your databases and/or key files there |
| the Downloads folder | NSDownloadsFolderUsageDescription | MacPass accesses the Downloads folder to load and save your databases and/or key files there |
| ? | NSNetworkVolumesUsageDescription | MacPass needs access to Network Volumes to load and save your databases and/or key files there |
| ? | NSRemovableVolumesUsageDescription | MacPass needs access to Removable Volumes to load and save your databases and/or key files there |

## What it installs to run in the background

Nothing.

## System frameworks

16 public, 0 private.

## Hosts it names

Update feed: https://raw.githubusercontent.com/MacPass/MacPassUpdates/master/appcast_macpass.xml

github.com (3), icons.duckduckgo.com (1), iiro.jappinen.me (1), macpass.app (2), raw.githubusercontent.com (1), sparkle-project.org (1), sparkle.andymatuschak.org (1), stackoverflow.com (1), www.andymatuschak.org (1), www.cocoadev.com (1), www.google.com (1), www.iec.ch (3), www.webii.pl (1)

The number is how many files contain the name. A name in a file is not proof that the app connects to it.

## AI components

No model files, on-device ML frameworks, ML libraries or AI service names found.
