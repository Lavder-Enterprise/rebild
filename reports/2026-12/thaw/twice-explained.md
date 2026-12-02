# In plain words: building Thaw more than once

**Building the same source twice in the same folder gives the same program code.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 109 files were compared, 8 of them program files, after removing Apple's signatures from both copies. 108 are exactly the same.
- The signature on the run1 covers its program code page by page. 4713 of 4713 of those pages are the same in the run2.
- 1 file differs only in values that Apple's tools generate anew on every build.

## other path (run 1 vs run 3)

- 109 files were compared, 8 of them program files, after removing Apple's signatures from both copies. 105 are exactly the same.
- The signature on the run1 covers its program code page by page. 4705 of 4713 of those pages are the same in the run3.
- 3 files are program files whose code differs (Thaw, MenuBarCaptureService, MenuBarItemService).
- 1 file differs only in values that Apple's tools generate anew on every build.
- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
