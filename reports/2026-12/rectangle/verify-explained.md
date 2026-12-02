# In plain words: Rectangle.app 2.0.5

**Not confirmed yet: the program code differs only because of the length of the build folder's name. Running the check again with --auto removes that difference.**

## What was checked

- The file as published (Rectangle2.0.5.zip) against a rebuild from the source code at commit 1a48978e7d3a.
- macOS accepts the published app: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.
- 151 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 143 are exactly the same.
- The signature on the release covers its program code page by page. 1004 of 1006 of those pages are the same in the rebuild.
- 1 file is a program file whose code differs (Rectangle).
- 3 files are other files (images, interface files, data) with different content (AppIcon.icns, Assets.car, PiU-lX-bsA-view-ptq-Cu-Bka.nib).
- 4 files differ only in values that Apple's tools generate anew on every build.

## Why they differ

- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.
- The app icon was drawn again during the build and came out with slightly different pixels.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
