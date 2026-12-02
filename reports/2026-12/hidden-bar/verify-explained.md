# In plain words: Hidden Bar.app 1.13.4

**Not confirmed yet: the program code differs only because of the length of the build folder's name. Running the check again with --auto removes that difference.**

## What was checked

- The file as published (Hidden-Bar-v1.13.4-macos.zip) against a rebuild from the source code at commit 45966562c467.
- macOS accepts the published app: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.
- 87 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 85 are exactly the same.
- The signature on the release covers its program code page by page. 657 of 663 of those pages are the same in the rebuild.
- 1 file is a program file whose code differs (Hidden Bar).
- 1 file differs only in values that Apple's tools generate anew on every build.

## Why they differ

- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
