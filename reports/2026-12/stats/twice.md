# rebild twice: Stats

Source: `src/stats`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 91.8 |
| run 2, same path | /private/tmp/rebild | ok | 71.2 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 73.7 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | equivalent | 1 of 175 | 0 of 17 | generated |
| other path (run 1 vs run 3) | different | 18 of 175 | 17 of 17 | build-path, code, macho-metadata, generated |

## same path (run 1 vs run 2)

**Verdict: equivalent: no code differs; only toolchain metadata (Info.plist DT* keys, LC_UUID, LC_BUILD_VERSION, asset catalog header), embedded build path strings of the same length, or identifiers generated at build time**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/Stats.app | run2/Stats.app |
| Version | 3.1.2 (859) | 3.1.2 (859) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 14 | 14 |
| Mach-O files | 17 | 17 |
| Build path roots in the main binary | /tmp/rebild/src/Stats/ | /tmp/rebild/src/Stats/ |

## Summary

175 files in run1. 174 identical, 1 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 17 differ. Categories: generated 1.

Removed before comparing: 17 signatures in run1, 17 in run2; files Contents/_CodeSignature/, Contents/Frameworks/Battery.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Bluetooth.framework/Versions/A/_CodeSignature/, Contents/Frameworks/CPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Clock.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Disk.framework/Versions/A/_CodeSignature/, Contents/Frameworks/GPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Kit.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/, Contents/Frameworks/RAM.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Remote.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sensors.framework/Versions/A/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLogin.app/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Battery.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Bluetooth.framework/Versions/A/_CodeSignature/, Contents/Frameworks/CPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Clock.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Disk.framework/Versions/A/_CodeSignature/, Contents/Frameworks/GPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Kit.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/, Contents/Frameworks/RAM.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Remote.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sensors.framework/Versions/A/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLogin.app/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 2195 pages of 34 binary slices. Recomputed over run2: 2146 of the 2146 pages after the load commands match, and 0 of the 49 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 2195 pages of 34 binary slices. Recomputed over run1: 2146 of the 2146 pages after the load commands match, and 0 of the 49 pages that hold the header and load commands (signing changes those).

## Causes

1. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 53 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Battery.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Bluetooth.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/CPU.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Clock.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Disk.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/GPU.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Kit.framework | 10 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Net.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/RAM.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Remote.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sensors.framework | 6 | 0 | 0 | 0 | identical |
| Contents/Library/LoginItems/LaunchAtLogin.app | 3 | 0 | 0 | 0 | identical |
| Contents/PlugIns/WidgetsExtension.appex | 43 | 0 | 0 | 0 | identical |
| Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework | 6 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/Stats.app | run3/Stats.app |
| Version | 3.1.2 (859) | 3.1.2 (859) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 14 | 14 |
| Mach-O files | 17 | 17 |
| Build path roots in the main binary | /tmp/rebild/src/Stats/ | /tmp/rebild-elsewhere/a/much/longer/path/src/Stats/ |

## Summary

175 files in run1. 157 identical, 18 different, 0 only in run1, 0 only in run3. Mach-O: 17 of 17 differ. Categories: code 13, generated 1, metadata 4.

Removed before comparing: 17 signatures in run1, 17 in run3; files Contents/_CodeSignature/, Contents/Frameworks/Battery.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Bluetooth.framework/Versions/A/_CodeSignature/, Contents/Frameworks/CPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Clock.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Disk.framework/Versions/A/_CodeSignature/, Contents/Frameworks/GPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Kit.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/, Contents/Frameworks/RAM.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Remote.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sensors.framework/Versions/A/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLogin.app/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/Battery.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Bluetooth.framework/Versions/A/_CodeSignature/, Contents/Frameworks/CPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Clock.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Disk.framework/Versions/A/_CodeSignature/, Contents/Frameworks/GPU.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Kit.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/, Contents/Frameworks/RAM.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Remote.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sensors.framework/Versions/A/_CodeSignature/, Contents/Library/LoginItems/LaunchAtLogin.app/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/_CodeSignature/, Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 2195 pages of 34 binary slices. Recomputed over run3: 980 of the 2146 pages after the load commands match, and 0 of the 49 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 2196 pages of 34 binary slices. Recomputed over run1: 980 of the 2147 pages after the load commands match, and 0 of the 49 pages that hold the header and load commands (signing changes those).

## Causes

1. **build-path**: Absolute build paths are embedded in the binaries and differ

   ```
   {
     "roots_a": [
       "/tmp/rebild/src/"
     ],
     "roots_b": [
       "/tmp/rebild-elsewhere/a/much/longer/path/src/"
     ],
     "files_with_paths": [
       11,
       11
     ]
   }
   ```
2. **code**: 13 Mach-O files differ in content (11 of them also embed different paths)

   ```
   {
     "Contents/Frameworks/Battery.framework/Versions/A/Battery": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__LINKEDIT:dyld_exports_trie",
       "__TEXT,__const",
       "__TEXT,__constg_swiftt",
       "__TEXT,__cstring",
       "__TEXT,__eh_frame",
       "__TEXT,__objc_methlist"
     ],
     "Contents/Frameworks/Bluetooth.framework/Versions/A/Bluetooth": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__LINKEDIT:dyld_exports_trie",
       "__TEXT,__const",
       "__TEXT,__constg_swiftt",
       "__TEXT,__cstring",
       "__TEXT,__eh_frame",
       "__TEXT,__objc_methlist"
     ],
     "Contents/Frameworks/CPU.framework/Versions/A/CPU": [
       "__DATA,__data",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_selrefs",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__LINKEDIT:dyld_exports_trie",
       "__LINKEDIT:symbol_table",
       "__TEXT,__const",
       "__TEXT,__constg_swiftt",
   ```
3. **macho-metadata**: Mach-O files that differ only in UUID or build version load commands

   ```
   [
     "Contents/Frameworks/Remote.framework/Versions/A/Remote",
     "Contents/Library/LoginItems/LaunchAtLogin.app/Contents/MacOS/LaunchAtLogin",
     "Contents/PlugIns/WidgetsExtension.appex/Contents/MacOS/WidgetsExtension",
     "Contents/Resources/smc"
   ]
   ```
4. **generated**: Files that are the same once values generated at build time are masked (storyboard UUIDs, nib table order, asset rendition names)

   ```
   [
     "Contents/Resources/Assets.car"
   ]
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 53 | 4 | 0 | 0 | different |
| Contents/Frameworks/Battery.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/Bluetooth.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/CPU.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/Clock.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/Disk.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/GPU.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/Kit.framework | 10 | 1 | 0 | 0 | different |
| Contents/Frameworks/Net.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/RAM.framework | 6 | 1 | 0 | 0 | different |
| Contents/Frameworks/Remote.framework | 6 | 1 | 0 | 0 | equivalent |
| Contents/Frameworks/Sensors.framework | 6 | 1 | 0 | 0 | different |
| Contents/Library/LoginItems/LaunchAtLogin.app | 3 | 1 | 0 | 0 | equivalent |
| Contents/PlugIns/WidgetsExtension.appex | 43 | 1 | 0 | 0 | equivalent |
| Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework | 6 | 1 | 0 | 0 | different |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Frameworks/Battery.framework/Versions/A/Battery | mach-o | code | x86_64: 212872 vs 212872 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA_CONST,__const, __DATA_CONST,__got, __LINKEDIT:dyld_exports_trie and 10 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 / arm64: 220536 vs 220536 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 11 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Bluetooth.framework/Versions/A/Bluetooth | mach-o | code | x86_64: 221104 vs 221104 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA_CONST,__const, __DATA_CONST,__got, __LINKEDIT:dyld_exports_trie and 11 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 / arm64: 235952 vs 235952 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 12 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/CPU.framework/Versions/A/CPU | mach-o | code | x86_64: 388464 vs 388464 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA_CONST,__const, __DATA_CONST,__got, __LINKEDIT:dyld_exports_trie and 16 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 / arm64: 391888 vs 391888 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 17 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Clock.framework/Versions/A/Clock | mach-o | code | x86_64: 262736 vs 262736 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 282840 vs 282840 bytes; changed __TEXT,__text; load commands LC_UUID |
| Contents/Frameworks/Disk.framework/Versions/A/Disk | mach-o | code | x86_64: 536848 vs 536848 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 17 more; load commands LC_SEGMENT_64, LC_UUID; paths 2 vs 2 / arm64: 526280 vs 526280 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 17 more; load commands LC_SEGMENT_64, LC_UUID; paths 2 vs 2 |
| Contents/Frameworks/GPU.framework/Versions/A/GPU | mach-o | code | x86_64: 327248 vs 327248 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 17 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 / arm64: 353144 vs 353144 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 17 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Kit.framework/Versions/A/Kit | mach-o | code | x86_64: 2270328 vs 2270328 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA_CONST,__const, __DATA_CONST,__got, __LINKEDIT:dyld_exports_trie and 12 more; load commands LC_SEGMENT_64, LC_UUID; paths 7 vs 7 / arm64: 2149632 vs 2149632 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__s_async_hook, __DATA_CONST,__const, __DATA_CONST,__got and 15 more; load commands LC_SEGMENT_64, LC_UUID; paths 7 vs 7 |
| Contents/Frameworks/Net.framework/Versions/A/Net | mach-o | code | x86_64: 560832 vs 560832 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 17 more; load commands LC_SEGMENT_64, LC_UUID; paths 2 vs 2 / arm64: 559088 vs 559088 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA,__s_async_hook, __DATA_CONST,__const and 21 more; load commands LC_SEGMENT_64, LC_UUID; paths 2 vs 2 |
| Contents/Frameworks/RAM.framework/Versions/A/RAM | mach-o | code | x86_64: 312248 vs 312248 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 16 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 / arm64: 331696 vs 331696 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 16 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 |
| Contents/Frameworks/Remote.framework/Versions/A/Remote | mach-o | metadata | x86_64: 399528 vs 399528 bytes; load commands LC_UUID / arm64: 400360 vs 400360 bytes; load commands LC_UUID |
| Contents/Frameworks/Sensors.framework/Versions/A/Sensors | mach-o | code | x86_64: 444304 vs 444304 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA_CONST,__const, __DATA_CONST,__got, __LINKEDIT:dyld_exports_trie and 10 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 / arm64: 462312 vs 462312 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA_CONST,__const, __DATA_CONST,__got, __LINKEDIT:dyld_exports_trie and 10 more; load commands LC_SEGMENT_64, LC_UUID; paths 1 vs 1 |
| Contents/Library/LaunchServices/eu.exelban.Stats.SMC.Helper | mach-o | code | x86_64: 76792 vs 76792 bytes; changed __TEXT,__text; load commands LC_UUID / arm64: 100640 vs 100640 bytes; changed __TEXT,__text; load commands LC_UUID |
| Contents/Library/LoginItems/LaunchAtLogin.app/Contents/MacOS/LaunchAtLogin | mach-o | metadata | x86_64: 25968 vs 25968 bytes; load commands LC_UUID / arm64: 54528 vs 54528 bytes; load commands LC_UUID |
| Contents/MacOS/Stats | mach-o | code | x86_64: 396656 vs 400752 bytes; changed __DATA,__data, __DATA,__la_symbol_ptr, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_protorefs, __DATA,__objc_selrefs and 22 more; load commands LC_DATA_IN_CODE, LC_DYLD_INFO_ONLY, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 3 vs 3 / arm64: 372800 vs 372800 bytes; changed __DATA,__data, __DATA,__objc_data, __DATA,__s_async_hook, __DATA_CONST,__const, __LINKEDIT:function_starts, __TEXT,__constg_swiftt and 11 more; load commands LC_SEGMENT_64, LC_UUID; paths 3 vs 3 |
| Contents/PlugIns/WidgetsExtension.appex/Contents/Frameworks/Net.framework/Versions/A/Net | mach-o | code | x86_64: 560832 vs 560832 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA_CONST,__const, __DATA_CONST,__got and 17 more; load commands LC_SEGMENT_64, LC_UUID; paths 2 vs 2 / arm64: 559088 vs 559088 bytes; changed __DATA,__data, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_selrefs, __DATA,__s_async_hook, __DATA_CONST,__const and 21 more; load commands LC_SEGMENT_64, LC_UUID; paths 2 vs 2 |
| Contents/PlugIns/WidgetsExtension.appex/Contents/MacOS/WidgetsExtension | mach-o | metadata | x86_64: 55896 vs 55896 bytes; load commands LC_UUID / arm64: 80368 vs 80368 bytes; load commands LC_UUID |
| Contents/Resources/Assets.car | asset-catalog | generated | header keys Timestamp; same after masking 7 generated rendition names (pixel data not compared) |
| Contents/Resources/smc | mach-o | metadata | x86_64: 74296 vs 74296 bytes; load commands LC_UUID / arm64: 94832 vs 94832 bytes; load commands LC_UUID |
