# LuLu.app

|  |  |
|---|---|
| Input | LuLu/LuLu_4.6.0.dmg (dmg) |
| Bundle | LuLu.app com.objective-see.lulu.app |
| Version | 4.6.0 (4.6.0) |
| Minimum macOS | 10.15 |
| BuildMachineOSBuild | 26B131 |
| DTCompiler | com.apple.compilers.llvm.clang.1_0 |
| DTPlatformBuild | 25F70 |
| DTPlatformName | macosx |
| DTPlatformVersion | 26.5 |
| DTSDKBuild | 25F70 |
| DTSDKName | macosx26.5 |
| DTXcode | 2660 |
| DTXcodeBuild | 17F113 |
| Architectures | x86_64 arm64 |
| Signature | Developer ID Application: Objective-See, LLC (VBG97UB4TA) |
| Hardened runtime / flags | runtime |
| Signing timestamp | 27 Nov 2026 at 03:59:42 |
| Notarization ticket stapled | yes |
| Build path roots in the main binary | /Users/[user]/Objective-See/LuLu/build/DerivedData/Build/Intermediates.noindex/LuLu.build/Release/LuLu.build/Objects-normal/ |
| Disk image signature | Developer ID Application: Objective-See, LLC (VBG97UB4TA) |
| Disk image contents | .DS_Store, .VolumeIcon.icns, .background/, Applications@ -> /Applications, LuLu.app/ |
| codesign --verify --deep --strict | valid |
| spctl --assess | accepted, source=Notarized Developer ID |
| stapler validate | ticket valid |
| CDHash (x86_64) | 90547ebba01609017922c2d59ae30be8f909532e |
| CDHash (arm64) | fbdb2c2978729c566708295aeac7f5c8cd171c30 |

- x86_64: UUID E0C02325-9AD2-3CC2-97EE-94C4BE6CF8C6, minos 10.15, sdk 26.5, ld 1267.0
- arm64: UUID 685F3D64-682F-3A12-B954-19766A18E0B1, minos 11.0, sdk 26.5, ld 1267.0

## Nested code

| Path | Kind | Architectures |
|---|---|---|
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension | systemextension |  |
| Contents/Resources/Netiquette.app | app |  |
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension/Contents/MacOS/com.objective-see.lulu.extension | mach-o | x86_64 arm64 |
| Contents/MacOS/LuLu | mach-o | x86_64 arm64 |
| Contents/Resources/Netiquette.app/Contents/MacOS/Netiquette | mach-o | x86_64 arm64 |

## What it is allowed to do

| Executable | Entitlement | Value | Meaning |
|---|---|---|---|
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension/Contents/MacOS/com.objective-see.lulu.extension | com.apple.application-identifier | VBG97UB4TA.com.objective-see.lulu.extension |  |
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension/Contents/MacOS/com.objective-see.lulu.extension | com.apple.developer.endpoint-security.client | True | watch system security events |
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension/Contents/MacOS/com.objective-see.lulu.extension | com.apple.developer.networking.networkextension | ['content-filter-provider-systemextension'] | filter or tunnel network traffic |
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension/Contents/MacOS/com.objective-see.lulu.extension | com.apple.developer.team-identifier | VBG97UB4TA |  |
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension/Contents/MacOS/com.objective-see.lulu.extension | com.apple.security.application-groups | ['VBG97UB4TA.com.objective-see.lulu'] | share data with the developer's other apps |
| Contents/Library/SystemExtensions/com.objective-see.lulu.extension.systemextension/Contents/MacOS/com.objective-see.lulu.extension | com.apple.security.temporary-exception.files.absolute-path.read-write | ['/private/var/db/mds/'] |  |
| Contents/MacOS/LuLu | com.apple.application-identifier | VBG97UB4TA.com.objective-see.lulu.app |  |
| Contents/MacOS/LuLu | com.apple.developer.networking.networkextension | ['content-filter-provider-systemextension'] | filter or tunnel network traffic |
| Contents/MacOS/LuLu | com.apple.developer.system-extension.install | True | install system extensions |
| Contents/MacOS/LuLu | com.apple.developer.team-identifier | VBG97UB4TA |  |
| Contents/MacOS/LuLu | com.apple.security.application-groups | ['VBG97UB4TA.com.objective-see.lulu'] | share data with the developer's other apps |

## What it installs to run in the background

| Kind | Name | Detail |
|---|---|---|
| system extension | com.objective-see.lulu.extension.systemextension |  |

## System frameworks

11 public, 1 private.
Among them: NetworkExtension (network filtering and VPN), SystemExtensions (system extensions).
Private: NetworkStatistics.

## Hosts it names

api.github.com (1), certs.apple.com (2), github.com (1), objective-see.org (2), www.iec.ch (6), www.patreon.com (2), www.virustotal.com (1)

The number is how many files contain the name. A name in a file is not proof that the app connects to it.

## AI components

No model files, on-device ML frameworks, ML libraries or AI service names found.
