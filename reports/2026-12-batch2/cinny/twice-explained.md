# In plain words: building the app more than once

**Building the same source twice in the same folder gives exactly the same app.**
**Building it in another folder gives the same program code, though not the same files byte for byte.**

## same path (run 1 vs run 2)

- 3 files were compared, 1 of them program files, after removing Apple's signatures from both copies. 3 are exactly the same.
- The signature on the run1 covers its program code page by page. 8454 of 8454 of those pages are the same in the run2.

## other path (run 1 vs run 3)

- 3 files were compared, 1 of them program files, after removing Apple's signatures from both copies. 2 are exactly the same.
- The signature on the run1 covers its program code page by page. 8454 of 8454 of those pages are the same in the run3.
- 1 file differs only in records of which Mac and which developer tools built it.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
