# rebild verify: Cinny.app 4.12.8

**Warnings**

- linker and SDK: arm64: release SDK 26.5, ld 1267.0, rebuild SDK 27.2, ld 27106.1

## Rebuild

|  |  |
|---|---|
| Source | src/cinny-desktop @ 58800607f734f7625bcb4f6cb1d4e16f18f002d9 |
| Recipe | reports/2026-12-batch2/recipes/cinny.json |
| Scheme | - |
| Work directory | /private/tmp/rebild-c |
| Result | ok |
| Seconds | 437.0 |
| Xcode | 27.2 (27B52) |
| SDK | 26B118 |
| macOS build | 26B131 |

```
cd cinny && npm ci
npm ci
npm run tauri -- build --target universal-apple-darwin --bundles app || test -d src-tauri/target/universal-apple-darwin/release/bundle/macos/Cinny.app
```

| Toolchain check | Expected | Got | OK |
|---|---|---|---|
| node --version | v24.13.1 | v24.13.1 | yes |
| rustc --version | rustc 1.99.1 (58cf8f9c3 | rustc 1.99.1 (58cf8f9c3 2026-10-13) | yes |
| rustup target list --installed | x86_64-apple-darwin | aarch64-apple-darwin x86_64-apple-darwin | yes |

## Comparison

**Verdict: different: see the causes below**

|  | release | rebuild |
|---|---|---|
| Input | cinny-desktop/Cinny_desktop-universal.dmg | rebuild/Cinny.app |
| Version | 4.12.8 (4.12.8) | 4.12.8 (4.12.8) |
| Xcode (DTXcode / DTXcodeBuild) | None / None | None / None |
| SDK (DTSDKBuild) | None | None |
| Build machine (BuildMachineOSBuild) | None | None |
| Architectures | x86_64 arm64 | x86_64 arm64 |
| Signature | adhoc (team not set) | adhoc (team not set) |
| Notarization ticket | no | no |
| Gatekeeper (codesign / spctl / stapler) | code object is not signed at all / rejected, source=no usable signature / no valid stapled ticket | code object is not signed at all / rejected, source=no usable signature / no valid stapled ticket |
| Nested bundles | 0 | 0 |
| Mach-O files | 1 | 1 |
| Build path roots in the main binary | none | none |

## Summary

3 files in release. 2 identical, 1 different, 0 only in release, 0 only in rebuild. Mach-O: 1 of 1 differ. Categories: code 1.

Mach-O files, byte for byte after removing signatures: 0 of 1 identical. In the other 1, 0 bytes differ: 0 in LC_UUID, 0 in other load commands that record the build, 0 inside build path strings, 0 anywhere else. 2 slices have another size on the two sides and are not counted: their bytes do not correspond. Other files that differ: none.

Removed before comparing: 1 signatures in release, 1 in rebuild; files none (release) and none (rebuild).

Signed pages: the code signatures in release hash 8455 pages of 1 binary slices. Recomputed over rebuild: 326 of the 8454 pages after the load commands match, and 0 of the 1 pages that hold the header and load commands (signing changes those).

Signed pages: the code signatures in rebuild hash 8455 pages of 1 binary slices. Recomputed over release: 326 of the 8454 pages after the load commands match, and 0 of the 1 pages that hold the header and load commands (signing changes those).

## Causes

1. **toolchain**: Different toolchain or build machine

   ```
   {
     "linked arm64": [
       "SDK 26.5, ld 1267.0",
       "SDK 27.2, ld 27106.1"
     ]
   }
   ```
2. **code**: 1 Mach-O files differ in content (0 of them also embed different paths)

   ```
   {
     "Contents/MacOS/cinny": [
       "__DATA,__const",
       "__DATA,__data",
       "__DATA,__got",
       "__DATA,__la_symbol_ptr",
       "__DATA_CONST,__const",
       "__DATA_CONST,__got",
       "__DATA_CONST,__mod_init_func",
       "__LINKEDIT:bind_info",
       "__LINKEDIT:export_info",
       "__LINKEDIT:function_starts",
       "__LINKEDIT:indirect_symbols",
       "__LINKEDIT:lazy_bind_info"
     ]
   }
   ```

## Components

| Component | Files | Different | Only release | Only rebuild | Verdict |
|---|---|---|---|---|---|
| (app) | 3 | 1 | 0 | 0 | different |

## Differing files

| File | Kind | Category | Detail |
|---|---|---|---|
| Contents/MacOS/cinny | mach-o | code | x86_64: 35459992 vs 35464072 bytes; changed __DATA,__const, __DATA,__data, __DATA,__got, __LINKEDIT:bind_info, __LINKEDIT:export_info, __LINKEDIT:function_starts and 12 more; load commands LC_DATA_IN_CODE, LC_DYLD_INFO_ONLY, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID, LC_VERSION_MIN_MACOSX / arm64: 34628936 vs 34628944 bytes; changed __DATA,__data, __DATA,__la_symbol_ptr, __DATA_CONST,__const, __DATA_CONST,__got, __DATA_CONST,__mod_init_func, __LINKEDIT:bind_info and 12 more; load commands LC_BUILD_VERSION, LC_DATA_IN_CODE, LC_DYLD_INFO_ONLY, LC_DYSYMTAB, LC_FUNCTION_STARTS, LC_LOAD_DYLIB, LC_SEGMENT_64, LC_SYMTAB, LC_UUID |
