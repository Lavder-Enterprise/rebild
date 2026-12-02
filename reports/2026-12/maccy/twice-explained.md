# In plain words: building Maccy more than once

**Building the same source twice in the same folder gives a different result.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 391 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 388 are exactly the same.
- The signature on the run1 covers its program code page by page. 1069 of 1071 of those pages are the same in the run2.
- 1 file is another kind of file (image, interface file, data) with different content (extract.actionsdata).
- 2 files differ only in values that Apple's tools generate anew on every build.

## other path (run 1 vs run 3)

- 391 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 388 are exactly the same.
- The signature on the run1 covers its program code page by page. 1062 of 1071 of those pages are the same in the run3.
- 1 file is a program file whose code differs (Maccy).
- 1 file is another kind of file (image, interface file, data) with different content (extract.actionsdata).
- 1 file differs only in values that Apple's tools generate anew on every build.
- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
