# In plain words: building Stats more than once

**Building the same source twice in the same folder gives the same program code.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 175 files were compared, 17 of them program files, after removing Apple's signatures from both copies. 174 are exactly the same.
- The signature on the run1 covers its program code page by page. 2146 of 2146 of those pages are the same in the run2.
- 1 file differs only in values that Apple's tools generate anew on every build.

## other path (run 1 vs run 3)

- 175 files were compared, 17 of them program files, after removing Apple's signatures from both copies. 157 are exactly the same.
- The signature on the run1 covers its program code page by page. 980 of 2146 of those pages are the same in the run3.
- 13 files are program files whose code differs (Battery, Bluetooth, CPU, Clock).
- 1 file differs only in values that Apple's tools generate anew on every build.
- 4 files differ only in records of which Mac and which developer tools built them.
- The two copies were built in different folders, and the folder names are written into the program files.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
