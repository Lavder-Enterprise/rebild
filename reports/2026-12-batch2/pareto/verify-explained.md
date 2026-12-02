# In plain words: Pareto Security.app 1.51.0

**No program code differs between the app you can download and a rebuild from its public source code. The two are equivalent, not identical: some bytes that are not code differ.**

## What was checked

- The file as published (ParetoSecurity.dmg) against a rebuild from the source code at commit 271ceb0090b4.
- macOS accepts the published app as it is: signature valid, Gatekeeper accepted, source=Notarized Developer ID, no valid stapled ticket.
- 16 files were compared, 3 of them program files, after removing Apple's signatures from both copies. 9 are exactly the same.
- The signature on the release covers its program code page by page. 1369 of 1369 of those pages are the same in the rebuild.
- 7 files differ only in records of which Mac and which developer tools built them.

## Why they differ

- The two copies were built on different versions of macOS or of the developer tools.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
- The two copies are not identical file for file, so their checksums differ. The differences are the bookkeeping listed above. In the program files 64 bytes differ, 0 of them outside the build records and the folder names.
