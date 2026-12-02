# In plain words: building the app more than once

**Building the same source twice in the same folder gives the same program code, though not the same files byte for byte.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 16 files were compared, 3 of them program files, after removing Apple's signatures from both copies. 15 are exactly the same.
- The signature on the run1 covers its program code page by page. 1383 of 1383 of those pages are the same in the run2.
- 1 file differs only in records of which Mac and which developer tools built it.

## other path (run 1 vs run 3)

- 16 files were compared, 3 of them program files, after removing Apple's signatures from both copies. 13 are exactly the same.
- The signature on the run1 covers its program code page by page. 1381 of 1383 of those pages are the same in the run3.
- 1 file is a program file whose code differs (Pareto Security).
- 2 files differ only in records of which Mac and which developer tools built them.
- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
