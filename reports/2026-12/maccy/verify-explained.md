# In plain words: Maccy.app 2.8.0

**Not confirmed: this Mac has a different version of Apple's developer tools than the one that built the release, so the program code comes out different. The check has to be repeated with the same version.**

## What was checked

- The file as published (Maccy.app.zip) against a rebuild from the source code at commit 7c1644bfbed1.
- macOS accepts the published app: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.
- 391 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 382 are exactly the same.
- The signature on the release covers its program code page by page. 312 of 1069 of those pages are the same in the rebuild.
- 1 file is a program file whose code differs (Maccy).
- 3 files are other files (images, interface files, data) with different content (AppIcon.icns, Assets.car, extract.actionsdata).
- 5 files differ only in records of which Mac and which developer tools built them.

## Why they differ

- The two copies were built with different versions of Apple's developer tools (Xcode build 27A9275 and 27B52).
- The app icon was drawn again during the build and came out with slightly different pixels.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
