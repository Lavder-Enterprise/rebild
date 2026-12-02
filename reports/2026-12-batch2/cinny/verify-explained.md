# In plain words: Cinny.app 4.12.8

**Not confirmed: this Mac has a different version of Apple's developer tools than the one that built the release, so the program code comes out different. The check has to be repeated with the same version.**

## What was checked

- The file as published (Cinny_desktop-universal.dmg) against a rebuild from the source code at commit 58800607f734.
- macOS does not accept the published app as it is: signature code object is not signed at all, Gatekeeper rejected, source=no usable signature, no valid stapled ticket.
- 3 files were compared, 1 of them program files, after removing Apple's signatures from both copies. 2 are exactly the same.
- The signature on the release covers its program code page by page. 326 of 8454 of those pages are the same in the rebuild.
- 1 file is a program file whose code differs (cinny).

## Why they differ

- The two copies were put together by different versions of Apple's linker and system libraries (SDK 26.5, ld 1267.0; SDK 27.2, ld 27106.1), even though the compiler named in the recipe is the same.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
