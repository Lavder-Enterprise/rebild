# Cinny.app

|  |  |
|---|---|
| Input | cinny-desktop/Cinny_desktop-universal.dmg (dmg) |
| Bundle | Cinny.app in.cinny.app |
| Version | 4.12.8 (4.12.8) |
| Minimum macOS | 10.13 |
| Architectures | x86_64 arm64 |
| Signature | adhoc (team not set) |
| Hardened runtime / flags | adhoc,linker-signed |
| Signing timestamp |  |
| Notarization ticket stapled | no |
| Build path roots in the main binary | none |
| Disk image signature | not signed |
| Disk image contents | .DS_Store, .VolumeIcon.icns, Applications@ -> /Applications, Cinny.app/ |
| codesign --verify --deep --strict | code object is not signed at all |
| spctl --assess | rejected, source=no usable signature |
| stapler validate | no valid stapled ticket |
| CDHash (arm64) | 95a08e10c60934a0c64918db95caca0500029a1d |

- x86_64: UUID ABE456ED-E8D8-31A9-9380-3CBD6EF38676, minos None, sdk None, 
- arm64: UUID DDCEF655-3293-3242-9055-9AFC3FF6EFF7, minos 11.0, sdk 26.5, ld 1267.0

Built with Rust: compiler commit 58cf8f9c35b355199727627d07ae34a4e2846d67 (compare with `rustc --version --verbose`).

## Nested code

| Path | Kind | Architectures |
|---|---|---|
| Contents/MacOS/cinny | mach-o | x86_64 arm64 |

## What it is allowed to do

No entitlements.

## What it installs to run in the background

Nothing.

## System frameworks

13 public, 0 private.

## Hosts it names

docs.rs (1), dummy.testdummy (1), github.com (1), ipc.localhosthttp (1), www.css (1), www.hortcut (1), www.icon (1), www.interpretation (1), www.language (1), www.recent (1), www.style (1), www.wencodeuricomponent (1), www.world (1), www.years (1)

The number is how many files contain the name. A name in a file is not proof that the app connects to it.

## AI components

No model files, on-device ML frameworks, ML libraries or AI service names found.
