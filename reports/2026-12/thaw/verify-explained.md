# In plain words: Thaw.app 2.1.0

**Not confirmed: this Mac has a different version of Apple's developer tools than the one that built the release, so the program code comes out different. The check has to be repeated with the same version.**

## What was checked

- The file as published (Thaw.dmg) against a rebuild from the source code at commit c5ec1337b684.
- macOS accepts the published app: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.
- The publisher's build attestation is valid and names the same source commit.
- 109 files were compared, 8 of them program files, after removing Apple's signatures from both copies. 99 are exactly the same.
- The signature on the release covers its program code page by page. 324 of 4702 of those pages are the same in the rebuild.
- 3 files are program files whose code differs (Thaw, MenuBarCaptureService, MenuBarItemService).
- 4 files are settings files with different values, such as a build number (Info.plist, Info.plist, Info.plist, Info.plist).
- 1 file differs only in values that Apple's tools generate anew on every build.
- 2 files differ only in records of which Mac and which developer tools built them.

## Why they differ

- The two copies were built with different versions of Apple's developer tools (Xcode build 27B5028f and 27B52).
- Some settings differ: GitCommitSHA, LSMinimumSystemVersion.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
