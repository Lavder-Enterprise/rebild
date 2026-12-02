# In plain words: building the app more than once

**Building the same source twice in the same folder gives a different result.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 1940 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 1931 are exactly the same.
- The signature on the run1 covers its program code page by page. 18204 of 18204 of those pages are the same in the run2.
- 2 files are other files (images, interface files, data) with different content (uzB-9o-Idl-view-8CD-v6-nsP.nib, extract.actionsdata).
- 7 files differ only in values that Apple's tools generate anew on every build.

## other path (run 1 vs run 3)

- 1940 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 1930 are exactly the same.
- The signature on the run1 covers its program code page by page. 18157 of 18204 of those pages are the same in the run3.
- 1 file is a program file whose code differs (CotEditor).
- 2 files are other files (images, interface files, data) with different content (uzB-9o-Idl-view-8CD-v6-nsP.nib, extract.actionsdata).
- 7 files differ only in values that Apple's tools generate anew on every build.
- The only code differences come from the length of the folder name where the app was built. Rebuilding in a folder with a name of the same length should remove them.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
