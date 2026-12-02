# In plain words: building the app more than once

**Building the same source twice in the same folder gives a different result.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 134 files were compared, 5 of them program files, after removing Apple's signatures from both copies. 133 are exactly the same.
- The signature on the run1 covers its program code page by page. 1532 of 1532 of those pages are the same in the run2.
- 1 file is another kind of file (image, interface file, data) with different content (SUUpdatePermissionPrompt.nib).

## other path (run 1 vs run 3)

- 134 files were compared, 5 of them program files, after removing Apple's signatures from both copies. 131 are exactly the same.
- The signature on the run1 covers its program code page by page. 472 of 1532 of those pages are the same in the run3.
- 1 file is a program file whose code differs (AltTab).
- 1 file is another kind of file (image, interface file, data) with different content (SUUpdatePermissionPrompt.nib).
- 1 file differs only in records of which Mac and which developer tools built it.
- The two copies were built in different folders, and the folder names are written into the program files.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
