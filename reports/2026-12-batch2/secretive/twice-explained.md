# In plain words: building the app more than once

**Building the same source twice in the same folder gives the same program code, though not the same files byte for byte.**
**Building it in another folder gives a different result.**

## same path (run 1 vs run 2)

- 1764 files were compared, 9 of them program files, after removing Apple's signatures from both copies. 1761 are exactly the same.
- The signature on the run1 covers its program code page by page. 5783 of 5783 of those pages are the same in the run2.
- 3 files differ only in values that Apple's tools generate anew on every build.

## other path (run 1 vs run 3)

- 1764 files were compared, 9 of them program files, after removing Apple's signatures from both copies. 1752 are exactly the same.
- The signature on the run1 covers its program code page by page. 5167 of 5783 of those pages are the same in the run3.
- 9 files are program files whose code differs (SecretAgent, SecretAgentHostsfileReader, SecretAgentInputParser, SecretiveCertificateParser).
- 3 files differ only in values that Apple's tools generate anew on every build.
- The two copies were built in different folders, and the folder names are written into the program files.

A project whose builds differ from each other cannot be checked against a release until the cause is removed or explained.
