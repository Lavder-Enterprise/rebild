# rebild twice: recipe

Source: `src/secretive`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 147.4 |
| run 2, same path | /private/tmp/rebild | ok | 99.1 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 88.6 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | equivalent | 3 of 1764 | 0 of 9 | generated |
| other path (run 1 vs run 3) | different | 12 of 1764 | 9 of 9 | build-path, code, generated |

## same path (run 1 vs run 2)

**Verdict: equivalent, not identical: no code differs, but some bytes do; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/Secretive.app | run2/Secretive.app |
| Version | GITHUB_CI_VERSION (GITHUB_BUILD_NUMBER) | GITHUB_CI_VERSION (GITHUB_BUILD_NUMBER) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 arm64e | x86_64 arm64 arm64e |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 62 | 62 |
| Mach-O files | 9 | 9 |
| Build path roots in the main binary | /tmp/rebild/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/ | /tmp/rebild/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/ |

## Summary

1764 files in run1. 1761 identical, 3 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 9 differ. Categories: generated 3.

Mach-O files, byte for byte after removing signatures: 9 of 9 identical. Other files that differ: 3 generated.

Removed before comparing: 9 signatures in run1, 9 in run2; files Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 5819 pages of 27 binary slices. Recomputed over run2: 5783 of the 5783 pages after the load commands match, and 0 of the 36 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 5819 pages of 27 binary slices. Recomputed over run1: 5783 of the 5783 pages after the load commands match, and 0 of the 36 pages that hold the header and load commands (signing changes those).

## Causes

1. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/Assets.car",
     "Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/en.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/Assets.car"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 36 | 1 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app | 38 | 2 | 0 | 0 | equivalent |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SharedXPCServices.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc | 3 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SettingsKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SharedXPCServices.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc | 2 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc | 3 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/en.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/Secretive.app | run3/Secretive.app |
| Version | GITHUB_CI_VERSION (GITHUB_BUILD_NUMBER) | GITHUB_CI_VERSION (GITHUB_BUILD_NUMBER) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 arm64e | x86_64 arm64 arm64e |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 62 | 62 |
| Mach-O files | 9 | 9 |
| Build path roots in the main binary | /tmp/rebild/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/ | /tmp/rebild-elsewhere/a/much/longer/path/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/ |

## Summary

1764 files in run1. 1752 identical, 12 different, 0 only in run1, 0 only in run3. Mach-O: 9 of 9 differ. Categories: code 9, generated 3.

Mach-O files, byte for byte after removing signatures: 0 of 9 identical. In the other 9, 0 bytes differ: 0 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 0 anywhere else. 27 slices have another size on the two sides and are not counted: their bytes do not correspond. Other files that differ: 3 generated.

Removed before comparing: 9 signatures in run1, 9 in run3; files Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretAgentInputParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/_CodeSignature/, Contents/XPCServices/SecretiveUpdater.xpc/Contents/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 5819 pages of 27 binary slices. Recomputed over run3: 5167 of the 5783 pages after the load commands match, and 0 of the 36 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 5827 pages of 27 binary slices. Recomputed over run1: 5167 of the 5791 pages after the load commands match, and 0 of the 36 pages that hold the header and load commands (signing changes those).

## Causes

1. **build-path**: Absolute build paths are embedded in the binaries and differ

   ```
   {
     "roots_a": [
       "/tmp/rebild/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/"
     ],
     "roots_b": [
       "/tmp/rebild-elsewhere/a/much/longer/path/DerivedData/Build/Intermediates.noindex/ArchiveIntermediates/Secretive/IntermediateBuildFilesPath/"
     ],
     "files_with_paths": [
       9,
       9
     ]
   }
   ```
2. **code**: 9 Mach-O files differ in content (9 of them also embed different paths)

   ```
   {
     "Contents/Library/LoginItems/SecretAgent.app/Contents/MacOS/SecretAgent": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/MacOS/SecretAgentHostsfileReader": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/MacOS/SecretAgentInputParser": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/MacOS/SecretiveCertificateParser": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/MacOS/SecretiveUpdater": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/MacOS/Secretive": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/XPCServices/SecretAgentInputParser.xpc/Contents/MacOS/SecretAgentInputParser": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/MacOS/SecretiveCertificateParser": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ],
     "Contents/XPCServices/SecretiveUpdater.xpc/Contents/MacOS/SecretiveUpdater": [
       "__LINKEDIT:string_table",
       "__LINKEDIT:symbol_table"
     ]
   }
   ```
3. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/Assets.car",
     "Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/en.lproj/Main.storyboardc/MainMenu.nib",
     "Contents/Resources/Assets.car"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 36 | 2 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app | 38 | 3 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SharedXPCServices.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc | 2 | 1 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc | 2 | 1 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc | 2 | 1 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc | 3 | 1 | 0 | 0 | different |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SecureEnclaveSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SettingsKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SharedXPCServices.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/Resources/SecretivePackages_SmartCardSecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc | 2 | 1 | 0 | 0 | different |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Common.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretAgentKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc | 2 | 1 | 0 | 0 | different |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc | 3 | 1 | 0 | 0 | different |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Brief.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_CertificateKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_Formatters.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SSHProtocolKit.bundle | 31 | 0 | 0 | 0 | identical |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/Resources/SecretivePackages_SecretKit.bundle | 31 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Library/LoginItems/SecretAgent.app/Contents/MacOS/SecretAgent | mach-o | code | x86_64: 2457392 vs 2461536 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 83 vs 83 / arm64: 2461128 vs 2465272 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 83 vs 83 / arm64e: 2611672 vs 2615816 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 83 vs 83 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Library/LoginItems/SecretAgent.app/Contents/Resources/en.lproj/Main.storyboardc/MainMenu.nib | nib | generated | same objects, values and references once UUIDs are masked; ibtool wrote the connection and object tables in a different order |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentHostsfileReader.xpc/Contents/MacOS/SecretAgentHostsfileReader | mach-o | code | x86_64: 1174448 vs 1176336 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64: 1197360 vs 1199248 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64e: 1246944 vs 1248832 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretAgentInputParser.xpc/Contents/MacOS/SecretAgentInputParser | mach-o | code | x86_64: 1681104 vs 1683800 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64: 1688808 vs 1691504 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64e: 1788344 vs 1791040 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/MacOS/SecretiveCertificateParser | mach-o | code | x86_64: 1162976 vs 1164864 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64: 1190112 vs 1192000 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64e: 1223328 vs 1225216 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 |
| Contents/Library/LoginItems/SecretAgent.app/Contents/XPCServices/SecretiveUpdater.xpc/Contents/MacOS/SecretiveUpdater | mach-o | code | x86_64: 1307376 vs 1309552 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64: 1321888 vs 1324064 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64e: 1371768 vs 1373944 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 |
| Contents/MacOS/Secretive | mach-o | code | x86_64: 3734912 vs 3740160 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 102 vs 102 / arm64: 3758152 vs 3763400 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 102 vs 102 / arm64e: 3991504 vs 3996760 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 102 vs 102 |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/XPCServices/SecretAgentInputParser.xpc/Contents/MacOS/SecretAgentInputParser | mach-o | code | x86_64: 1681104 vs 1683800 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64: 1688808 vs 1691504 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 / arm64e: 1788344 vs 1791040 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 53 vs 53 |
| Contents/XPCServices/SecretiveCertificateParser.xpc/Contents/MacOS/SecretiveCertificateParser | mach-o | code | x86_64: 1162976 vs 1164864 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64: 1190112 vs 1192000 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 / arm64e: 1223328 vs 1225216 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 37 vs 37 |
| Contents/XPCServices/SecretiveUpdater.xpc/Contents/MacOS/SecretiveUpdater | mach-o | code | x86_64: 1307376 vs 1309552 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64: 1321888 vs 1324064 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 / arm64e: 1371768 vs 1373944 bytes; changed __LINKEDIT:string_table, __LINKEDIT:symbol_table; load commands LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 43 vs 43 |
