# Pareto Security.app

|  |  |
|---|---|
| Input | pareto-mac/ParetoSecurity.dmg (dmg) |
| Bundle | Pareto Security.app niteo.co.Pareto |
| Version | 1.51.0 (16009) |
| Minimum macOS | 13.0 |
| BuildMachineOSBuild | 26A434 |
| DTCompiler | com.apple.compilers.llvm.clang.1_0 |
| DTPlatformBuild | 26B118 |
| DTPlatformName | macosx |
| DTPlatformVersion | 27.2 |
| DTSDKBuild | 26B118 |
| DTSDKName | macosx27.2 |
| DTXcode | 2720 |
| DTXcodeBuild | 27B52 |
| Architectures | x86_64 arm64 |
| Signature | Developer ID Application: Niteo GmbH (PM784W7B8X) |
| Hardened runtime / flags | runtime |
| Signing timestamp | 29 Nov 2026 at 15:59:53 |
| Notarization ticket stapled | no |
| Build path roots in the main binary | none |
| Disk image signature | Developer ID Application: Niteo GmbH (PM784W7B8X) |
| Disk image contents | .DS_Store, .VolumeIcon.icns, .background/, Applications@ -> /Applications, Pareto Security.app/ |
| codesign --verify --deep --strict | valid |
| spctl --assess | accepted, source=Notarized Developer ID |
| stapler validate | no valid stapled ticket |
| CDHash (x86_64) | d192bbb25597f4e76e2c98cdf2e6f4150774a27b |
| CDHash (arm64) | ecd1622d5d2956b7816633454322faf202aadd99 |

- x86_64: UUID E2E3B689-7A41-31E6-8E0E-5D5F80460C0D, minos 13.0, sdk 27.2, ld 27106.1
- arm64: UUID FAFB6599-91AB-3DC6-A0DD-A60E5580D633, minos 13.0, sdk 27.2, ld 27106.1

## Nested code

| Path | Kind | Architectures |
|---|---|---|
| Contents/Library/LoginItems/LaunchAtLoginHelper.app | app |  |
| Contents/Resources/Alamofire_Alamofire.bundle | bundle |  |
| Contents/Resources/Cache_Cache.bundle | bundle |  |
| Contents/Resources/Defaults_Defaults.bundle | bundle |  |
| Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/MacOS/LaunchAtLoginHelper | mach-o | x86_64 arm64 |
| Contents/MacOS/Pareto Security | mach-o | x86_64 arm64 |
| Contents/MacOS/ParetoSecurityHelper | mach-o | x86_64 arm64 |

## What it is allowed to do

| Executable | Entitlement | Value | Meaning |
|---|---|---|---|
| Contents/Library/LoginItems/LaunchAtLoginHelper.app/Contents/MacOS/LaunchAtLoginHelper | com.apple.security.app-sandbox | True | runs inside the App Sandbox |
| Contents/MacOS/Pareto Security | com.apple.security.app-sandbox | False | runs inside the App Sandbox |
| Contents/MacOS/Pareto Security | com.apple.security.automation.apple-events | True | control other apps (Apple Events) |
| Contents/MacOS/Pareto Security | com.apple.security.network.client | True | open outgoing network connections |
| Contents/MacOS/Pareto Security | com.apple.security.temporary-exception.apple-events | ['com.apple.systemevents'] |  |
| Contents/MacOS/Pareto Security | com.apple.security.temporary-exception.files.absolute-path.read-only | ['/Library/Preferences/com.apple.alf.plist'] |  |
| Contents/MacOS/ParetoSecurityHelper | com.apple.application-identifier | PM784W7B8X.co.niteo.ParetoSecurityHelper |  |

| Asks for | Key | Text shown to the user |
|---|---|---|
| control of other apps | NSAppleEventsUsageDescription | Pareto needs access to your System Events to run some checks |
| system administration | NSSystemAdministrationUsageDescription | The requested operation in Pareto Security requires elevation to be executed |

## What it installs to run in the background

| Kind | Name | Detail |
|---|---|---|
| launch daemon | co.niteo.ParetoSecurityHelper.plist | Contents/MacOS/ParetoSecurityHelper |
| login item | LaunchAtLoginHelper.app |  |

## System frameworks

14 public, 0 private.
Among them: CoreWLAN (Wi-Fi information), ServiceManagement (login items and background helpers).

## Hosts it names

api.example.com (1), armmf.adobe.com (1), certs.apple.com (3), cloud.paretosecurity.com (1), config.teams.microsoft.com (1), desktop.docker.com (1), download-mac.grammarly.com (1), download.anydesk.com (1), endoflife.date (1), gdmf.apple.com (1), iterm2.com (1), itunes.apple.com (1), objective-see.com (1), pareto-cache.team-niteo.workers.dev (1), paretosecurity.com (1), pkgs.tailscale.com (1), product-details.mozilla.org (1), proton.me (1), protonvpn.com (1), releases.1password.com (1), support.apple.com (1), support.zoom.com (1), update.code.visualstudio.com (1), updates.bravesoftware.com (1), updates.signal.org (1), version.cyberduck.io (1), versionhistory.googleapis.com (1), www.sublimetext.com (1)

The number is how many files contain the name. A name in a file is not proof that the app connects to it.

## AI components

No model files, on-device ML frameworks, ML libraries or AI service names found.
