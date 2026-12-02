# rebild recipe: cinny-desktop

## Proposed rebild.json

```json
{
  "commands": [
    "cd cinny && npm ci",
    "npm ci",
    "npm run tauri build -- --bundles app --target universal-apple-darwin || test -d src-tauri/target/universal-apple-darwin/release/bundle/macos/*.app"
  ],
  "app": "src-tauri/target/universal-apple-darwin/release/bundle/macos/*.app",
  "toolchain": [
    {
      "command": "node --version",
      "expect": "v24.13.1"
    },
    {
      "command": "rustc --version --verbose",
      "expect": "commit-hash: 58cf8f9c35b355199727627d07ae34a4e2846d67"
    },
    {
      "command": "rustup target list --installed",
      "expect": "x86_64-apple-darwin"
    }
  ],
  "notes": "Proposed by rebild for a Tauri project from its files. Check it, and fill in the tool versions it could not read."
}
```

## What can stand in the way

- **release-process**: no workflow or script in the repository builds the release: how it is built is not written down here
- **source**: the source has git submodules: clone it with --recurse-submodules
- **secrets**: tauri build signs the updater archive with the maintainers' private key (TAURI_SIGNING_PRIVATE_KEY) and fails without it, after the app bundle is complete: the proposed command accepts that failure when the app is there
- **toolchain**: CI takes the stable Rust of the day and no rust-toolchain file pins it: the release binary names the compiler commit (rebild inspect)
- **toolchain**: Apple's linker and SDK are part of the toolchain of a Rust app: rebild reads them from the release (LC_BUILD_VERSION), the recipe cannot install them

## What was read

- Schemes: none
- Archive commands in CI: none
- Xcode versions named in CI: none; runners: macos-latest, ubuntu-22.04, ubuntu-latest, windows-latest
- Files read: .github/workflows/archive.yml, .github/workflows/cla.yml, .github/workflows/lockfile.yml, .github/workflows/pr-title.yml, .github/workflows/tauri.yml, .github/workflows/tauri2.yml, .github/workflows/test.yml

Nothing was built. Read the recipe, then test it with `rebild twice` and `rebild verify`.
