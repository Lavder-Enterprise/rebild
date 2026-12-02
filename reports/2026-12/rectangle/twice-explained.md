# In plain words: building Rectangle more than once

**Building the same source twice in the same folder gives the same program code.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 151 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 146 are exactly the same.
- The signature on the run1 covers its program code page by page. 1006 of 1006 of those pages are the same in the run2.
- 5 files differ only in values that Apple's tools generate anew on every build.

## other path (run 1 vs run 3)

- 151 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 145 are exactly the same.
- The signature on the run1 covers its program code page by page. 1004 of 1006 of those pages are the same in the run3.
- 1 file is a program file whose code differs (Rectangle).
- 5 files differ only in values that Apple's tools generate anew on every build.
- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
