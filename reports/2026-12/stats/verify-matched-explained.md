# In plain words: Stats.app 3.1.2

**No program code differs between the app you can download and a rebuild from its public source code.**

## What was checked

- The file as published (Stats.dmg) against a rebuild from the source code at commit fa4235cd83f1.
- macOS accepts the published app: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.
- 175 files were compared, 17 of them program files, after removing Apple's signatures from both copies. 157 are exactly the same.
- The signature on the release covers its program code page by page. 2118 of 2146 of those pages are the same in the rebuild.
- 11 files differ only in the name of the folder where they were built.
- 1 file differs only in values that Apple's tools generate anew on every build.
- 6 files differ only in records of which Mac and which developer tools built them.

## Why they differ

- The two copies were built in different folders, and the folder names are written into the program files.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
- The two copies are not identical file for file, so their checksums differ. The differences are the bookkeeping listed above.
