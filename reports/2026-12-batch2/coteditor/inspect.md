# CotEditor.app

|  |  |
|---|---|
| Input | CotEditor/CotEditor_7.2.0.dmg (dmg) |
| Bundle | CotEditor.app com.coteditor.CotEditor |
| Version | 7.2.0 (860) |
| Minimum macOS | 26.0 |
| BuildMachineOSBuild | 26B131 |
| DTCompiler | com.apple.compilers.llvm.clang.1_0 |
| DTPlatformBuild | 26B118 |
| DTPlatformName | macosx |
| DTPlatformVersion | 27.2 |
| DTSDKBuild | 26B118 |
| DTSDKName | macosx27.2 |
| DTXcode | 2720 |
| DTXcodeBuild | 27B52 |
| Architectures | x86_64 arm64 |
| Signature | Developer ID Application: Mineko IMANISHI (HT3Z3A72WZ) |
| Hardened runtime / flags | runtime |
| Signing timestamp | 23 Nov 2026 at 13:44:23 |
| Notarization ticket stapled | yes |
| Build path roots in the main binary | none |
| Disk image signature | not signed |
| Disk image contents | .DS_Store, .fseventsd/, .gitignore, CotEditor.app/ |
| codesign --verify --deep --strict | valid |
| spctl --assess | accepted, source=Notarized Developer ID |
| stapler validate | ticket valid |
| CDHash (x86_64) | f08a802e2e802efeaad99d6cb2637b56f240bfd3 |
| CDHash (arm64) | 39f23bc1fcdfdd8315d4c29f4a95a9baeaad03dd |

- x86_64: UUID E31EDD38-C119-33A7-8691-DFF1078C0854, minos 26.0, sdk 27.2, ld 27106.1
- arm64: UUID 5D77257D-EC25-38FB-B045-63B8D4DF1484, minos 26.0, sdk 27.2, ld 27106.1

## Nested code

| Path | Kind | Architectures |
|---|---|---|
| Contents/Frameworks/Sparkle.framework | framework |  |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app | app |  |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc | xpc |  |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc | xpc |  |
| Contents/Resources/EditorCore_CharacterInfo.bundle | bundle |  |
| Contents/Resources/EditorCore_FileEncoding.bundle | bundle |  |
| Contents/Resources/EditorCore_LineEnding.bundle | bundle |  |
| Contents/Resources/EditorCore_StringUtils.bundle | bundle |  |
| Contents/Resources/MacUI_ControlUI.bundle | bundle |  |
| Contents/Resources/MacUI_Shortcut.bundle | bundle |  |
| Contents/Resources/Syntax_SyntaxFormat.bundle | bundle |  |
| Contents/Resources/Syntax_SyntaxParsers.bundle | bundle |  |
| Contents/Frameworks/Sparkle.framework/Versions/B/Autoupdate | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/B/Sparkle | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/B/Updater.app/Contents/MacOS/Updater | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc/Contents/MacOS/Downloader | mach-o | x86_64 arm64 |
| Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc/Contents/MacOS/Installer | mach-o | x86_64 arm64 |
| Contents/MacOS/CotEditor | mach-o | x86_64 arm64 |

## What it is allowed to do

| Executable | Entitlement | Value | Meaning |
|---|---|---|---|
| Contents/Frameworks/Sparkle.framework/Versions/B/Autoupdate | com.apple.application-identifier | org.sparkle-project.Sparkle.Autoupdate |  |
| Contents/MacOS/CotEditor | com.apple.application-identifier | HT3Z3A72WZ.com.coteditor.CotEditor |  |
| Contents/MacOS/CotEditor | com.apple.developer.icloud-container-environment | Production |  |
| Contents/MacOS/CotEditor | com.apple.developer.icloud-container-identifiers | ['iCloud.com.coteditor.CotEditor'] |  |
| Contents/MacOS/CotEditor | com.apple.developer.icloud-services | ['CloudDocuments'] |  |
| Contents/MacOS/CotEditor | com.apple.developer.team-identifier | HT3Z3A72WZ |  |
| Contents/MacOS/CotEditor | com.apple.developer.ubiquity-container-identifiers | ['iCloud.com.coteditor.CotEditor'] |  |
| Contents/MacOS/CotEditor | com.apple.security.app-sandbox | True | runs inside the App Sandbox |
| Contents/MacOS/CotEditor | com.apple.security.files.user-selected.executable | True |  |
| Contents/MacOS/CotEditor | com.apple.security.files.user-selected.read-write | True | read and write files the user picks |
| Contents/MacOS/CotEditor | com.apple.security.hardened-process | True |  |
| Contents/MacOS/CotEditor | com.apple.security.hardened-process.checked-allocations | True |  |
| Contents/MacOS/CotEditor | com.apple.security.hardened-process.checked-allocations.no-tagged-receive | True |  |
| Contents/MacOS/CotEditor | com.apple.security.hardened-process.dyld-ro | True |  |
| Contents/MacOS/CotEditor | com.apple.security.hardened-process.enhanced-security-version-string | 2 |  |
| Contents/MacOS/CotEditor | com.apple.security.hardened-process.hardened-heap | True |  |
| Contents/MacOS/CotEditor | com.apple.security.hardened-process.platform-restrictions-string | 2 |  |
| Contents/MacOS/CotEditor | com.apple.security.network.client | True | open outgoing network connections |
| Contents/MacOS/CotEditor | com.apple.security.network.server | True | accept incoming network connections |
| Contents/MacOS/CotEditor | com.apple.security.print | True |  |
| Contents/MacOS/CotEditor | com.apple.security.temporary-exception.mach-lookup.global-name | ['com.coteditor.CotEditor-spks', 'com.coteditor.CotEditor-spki'] |  |

| Asks for | Key | Text shown to the user |
|---|---|---|
| control of other apps | NSAppleEventsUsageDescription | CotEditor needs your approval to control other applications with AppleScript. |

## What it installs to run in the background

| Kind | Name | Detail |
|---|---|---|
| XPC service | Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Downloader.xpc |  |
| XPC service | Contents/Frameworks/Sparkle.framework/Versions/B/XPCServices/Installer.xpc |  |

## System frameworks

30 public, 0 private.
Among them: AVFoundation (camera, microphone and media), ServiceManagement (login items and background helpers).

## Hosts it names

aki-null.net (1), apps.apple.com (2), bibtex.tug.org (1), blog.livedoor.jp (1), blogs.dion.ne.jp (1), certs.apple.com (7), coteditor.com (143), d.hatena.ne.jp (1), dart.dev (1), decayed-sea.sakura.ne.jp (1), developer.apple.com (2), dlang.org (1), docutils.sourceforge.io (1), doratex.hatenablog.jp (1), drumsoft.com (2), github.com (19), go.dev (1), gururi.com (1), gururi.macj.net (1), hetima.com (2), jamlog.podzone.org (1), julialang.org (1), kapeli.com (2), kirika.la.coocan.jp (1), konn-san.com (1), kotlinlang.org (1), mahonet.info (1), mount-q.com (1), naotaka.com (1), onevcat.com (1), pisces-319.seesaa.net (1), shiki.inmu.pro (1), sites.google.com (1), sparkle-project.org (6), support.apple.com (14), travel-lab.info (1), tree-sitter.github.io (2), twitter.com (2), unicode-org.github.io (3), wolfrosch.com (2), www.andymatuschak.org (1), www.aynimac.com (1), www.bbcode.org (1), www.daemonology.net (1), www.drycarbon.com (1), www.fan.gr.jp (2), www.haskell.org (1), www.lua.org (1), www.m-m-j.com (1), www.nasm.us (1), www.rottel.net (1), www.rust-lang.org (1), www.scala-lang.org (1), www.tomapd.net (1), www.zim.jp (1), www001.upp.so-net.ne.jp (1), zumuya.com (1)

The number is how many files contain the name. A name in a file is not proof that the app connects to it.

## AI components

No model files, on-device ML frameworks, ML libraries or AI service names found.
