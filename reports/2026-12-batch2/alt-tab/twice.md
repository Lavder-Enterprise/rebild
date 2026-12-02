# rebild twice: recipe

Source: `src/alt-tab-macos`

| Build | Path | Result | Seconds |
|---|---|---|---|
| run 1 (reused) | /private/tmp/rebild | ok | 75.8 |
| run 2, same path | /private/tmp/rebild | ok | 70.4 |
| run 3, other path | /private/tmp/rebild-elsewhere/a/much/longer/path | ok | 114.9 |

| Pair | Verdict | Files different | Mach-O different | Causes |
|---|---|---|---|---|
| same path (run 1 vs run 2) | different | 1 of 134 | 0 of 5 | nibs |
| other path (run 1 vs run 3) | different | 3 of 134 | 2 of 5 | build-path, code, macho-metadata, nibs |

## same path (run 1 vs run 2)

**Verdict: different: see the causes below**

|  | run1 | run2 |
|---|---|---|
| Input | rebuild/AltTab.app | run2/AltTab.app |
| Version | None (None) | None (None) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 4 | 4 |
| Mach-O files | 5 | 5 |
| Build path roots in the main binary | /private/tmp/rebild/src/vendor/AppCenter/Sources/, /tmp/rebild/src/src/ | /private/tmp/rebild/src/vendor/AppCenter/Sources/, /tmp/rebild/src/src/ |

## Summary

134 files in run1. 133 identical, 1 different, 0 only in run1, 0 only in run2. Mach-O: 0 of 5 differ. Categories: resource 1.

Mach-O files, byte for byte after removing signatures: 5 of 5 identical. Other files that differ: 1 resource.

Removed before comparing: 5 signatures in run1, 5 in run2; files Contents/_CodeSignature/, Contents/Frameworks/CrashReporter.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/CrashReporter.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/_CodeSignature/ (run2).

Signed pages: the code signatures in run1 hash 1545 pages of 10 binary slices. Recomputed over run2: 1532 of the 1532 pages after the load commands match, and 0 of the 13 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run2 hash 1545 pages of 10 binary slices. Recomputed over run1: 1532 of the 1532 pages after the load commands match, and 0 of the 13 pages that hold the header and load commands (signing changes those).

## Causes

1. **nibs**: 1 compiled nibs differ in their object graph

   ```
   {
     "Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdatePermissionPrompt.nib": [
       "            NSFrame -> (child)",
       "            NSFrameSize -> (child)"
     ]
   }
   ```

## Components

| Component | Files | Different | Only run1 | Only run2 | Verdict |
|---|---|---|---|---|---|
| (app) | 69 | 0 | 0 | 0 | identical |
| Contents/Frameworks/CrashReporter.framework | 5 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework | 33 | 1 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app | 4 | 0 | 0 | 0 | identical |
| Contents/Resources/ShortcutRecorder_ShortcutRecorder.bundle | 23 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdatePermissionPrompt.nib | nib | resource | objects [485, 485]; first difference:             NSFrame -> (child) /             NSFrameSize -> (child) |

## other path (run 1 vs run 3)

**Verdict: different: see the causes below**

|  | run1 | run3 |
|---|---|---|
| Input | rebuild/AltTab.app | run3/AltTab.app |
| Version | None (None) | None (None) |
| Xcode (DTXcode / DTXcodeBuild) | 2720 / 27B52 | 2720 / 27B52 |
| SDK (DTSDKBuild) | 26B118 | 26B118 |
| Build machine (BuildMachineOSBuild) | 26B131 | 26B131 |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | valid / rejected / no valid stapled ticket | valid / rejected / no valid stapled ticket |
| Nested bundles | 4 | 4 |
| Mach-O files | 5 | 5 |
| Build path roots in the main binary | /private/tmp/rebild/src/vendor/AppCenter/Sources/, /tmp/rebild/src/src/ | /private/tmp/rebild-elsewhere/a/much/longer/path/src/vendor/AppCenter/Sources/, /tmp/rebild-elsewhere/a/much/longer/path/src/src/ |

## Summary

134 files in run1. 131 identical, 3 different, 0 only in run1, 0 only in run3. Mach-O: 2 of 5 differ. Categories: code 1, metadata 1, resource 1.

Mach-O files, byte for byte after removing signatures: 3 of 5 identical. In the other 2, 32 bytes differ: 32 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 0 anywhere else. 2 slices have another size on the two sides and are not counted: their bytes do not correspond. Other files that differ: 1 resource.

Removed before comparing: 5 signatures in run1, 5 in run3; files Contents/_CodeSignature/, Contents/Frameworks/CrashReporter.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/_CodeSignature/ (run1) and Contents/_CodeSignature/, Contents/Frameworks/CrashReporter.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/_CodeSignature/, Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app/Contents/_CodeSignature/ (run3).

Signed pages: the code signatures in run1 hash 1545 pages of 10 binary slices. Recomputed over run3: 472 of the 1532 pages after the load commands match, and 0 of the 13 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in run3 hash 1547 pages of 10 binary slices. Recomputed over run1: 472 of the 1534 pages after the load commands match, and 0 of the 13 pages that hold the header and load commands (signing changes those).

## Causes

1. **build-path**: Absolute build paths are embedded in the binaries and differ

   ```
   {
     "roots_a": [
       "/private/tmp/rebild/src/vendor/AppCenter/Sources/",
       "/tmp/rebild/src/src/"
     ],
     "roots_b": [
       "/private/tmp/rebild-elsewhere/a/much/longer/path/src/vendor/AppCenter/Sources/",
       "/tmp/rebild-elsewhere/a/much/longer/path/src/src/"
     ],
     "files_with_paths": [
       1,
       1
     ]
   }
   ```
2. **code**: 1 Mach-O files differ in content (1 of them also embed different paths)

   ```
   {
     "Contents/MacOS/AltTab": [
       "__DATA,__data",
       "__DATA,__objc_classrefs",
       "__DATA,__objc_const",
       "__DATA,__objc_data",
       "__DATA,__objc_protorefs",
       "__DATA,__objc_selrefs",
       "__DATA,__objc_superrefs",
       "__DATA,__s_async_hook",
       "__DATA_CONST,__cfstring",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__DATA_CONST,__objc_arraydata"
     ]
   }
   ```
3. **macho-metadata**: Mach-O files that differ only in UUID or build version load commands

   ```
   [
     "Contents/Frameworks/Sparkle.framework/Versions/A/Sparkle"
   ]
   ```
4. **nibs**: 1 compiled nibs differ in their object graph

   ```
   {
     "Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdatePermissionPrompt.nib": [
       "            NSFrame -> (child)",
       "            NSFrameSize -> (child)"
     ]
   }
   ```

## Components

| Component | Files | Different | Only run1 | Only run3 | Verdict |
|---|---|---|---|---|---|
| (app) | 69 | 1 | 0 | 0 | different |
| Contents/Frameworks/CrashReporter.framework | 5 | 0 | 0 | 0 | identical |
| Contents/Frameworks/Sparkle.framework | 33 | 2 | 0 | 0 | different |
| Contents/Frameworks/Sparkle.framework/Versions/A/Updater.app | 4 | 0 | 0 | 0 | identical |
| Contents/Resources/ShortcutRecorder_ShortcutRecorder.bundle | 23 | 0 | 0 | 0 | identical |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/Frameworks/Sparkle.framework/Versions/A/Resources/SUUpdatePermissionPrompt.nib | nib | resource | objects [485, 485]; first difference:             NSFrame -> (child) /             NSFrameSize -> (child) |
| Contents/Frameworks/Sparkle.framework/Versions/A/Sparkle | mach-o | metadata | x86_64: 662904 vs 662904 bytes; load commands LC_UUID / arm64: 702960 vs 702960 bytes; load commands LC_UUID |
| Contents/MacOS/AltTab | mach-o | code | x86_64: 3700200 vs 3704296 bytes; changed __DATA,__data, __DATA,__objc_classrefs, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_protorefs, __DATA,__objc_superrefs and 29 more; load commands LC_DATA_IN_CODE, LC_DYLD_INFO_ONLY, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 47 vs 47 / arm64: 3403128 vs 3419512 bytes; changed __DATA,__data, __DATA,__objc_classrefs, __DATA,__objc_const, __DATA,__objc_data, __DATA,__objc_protorefs, __DATA,__objc_selrefs and 32 more; load commands LC_DATA_IN_CODE, LC_DYLD_CHAINED_FIXUPS, LC_DYLD_EXPORTS_TRIE, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_SEGMENT_64, LC_SYMTAB, LC_UUID; paths 47 vs 47 |
