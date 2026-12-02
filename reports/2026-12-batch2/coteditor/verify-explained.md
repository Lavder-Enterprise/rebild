# In plain words: CotEditor.app 7.2.0

**The program code matches the public source code. Some other files differ.**

## What was checked

- The file as published (CotEditor_7.2.0.dmg) against a rebuild from the source code at commit ffa336f08dc7.
- macOS accepts the published app as it is: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.
- 1940 files were compared, 6 of them program files, after removing Apple's signatures from both copies. 1931 are exactly the same.
- The signature on the release covers its program code page by page. 18204 of 18204 of those pages are the same in the rebuild.
- 4 files are other files (images, interface files, data) with different content (AppIcon.icns, Assets.car, uzB-9o-Idl-view-8CD-v6-nsP.nib, bU7-R8-ocO-view-abc-de-fgh.nib).
- 5 files differ only in values that Apple's tools generate anew on every build.

## Why they differ

- An interface file differs in the layout of a scrolling area. Apple's interface compiler follows the «Show scroll bars» setting of the Mac it runs on, so this points to that setting, not to the source. It was not confirmed by changing the setting.
- An interface file holds the decimal point and the thousands separator the other way round. Apple's interface compiler takes them from the region of the Mac it runs on, so this points to that setting, not to the source. It was not confirmed by changing the region.
- The app icon was drawn again during the build and came out with slightly different pixels.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
