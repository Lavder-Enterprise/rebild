# In plain words: AltTab.app 11.10.2

**Not confirmed: this Mac has a different version of Apple's developer tools than the one that built the release, so the program code comes out different. The check has to be repeated with the same version.**

## What was checked

- The file as published (AltTab-11.10.2.zip) against a rebuild from the source code at commit 2a9cbbb5462f.
- macOS accepts the published app as it is: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.
- 134 files were compared, 5 of them program files, after removing Apple's signatures from both copies. 125 are exactly the same.
- The signature on the release covers its program code page by page. 424 of 1532 of those pages are the same in the rebuild.
- 2 files are program files whose code differs (Sparkle, AltTab).
- 3 files are other files (images, interface files, data) with different content (SUStatus.nib, SUUpdateAlert.nib, SUUpdatePermissionPrompt.nib).
- 1 file is a settings file with different values, such as a build number (Info.plist).
- 3 files differ only in records of which Mac and which developer tools built them.

## Why they differ

- The two copies were built with different versions of Apple's developer tools (Xcode build 27A9275 and 27B52).
- The two copies were built in different folders, and the folder names are written into the program files.
- Some settings differ: AppCenterSecret, CFBundleShortVersionString, CFBundleVersion.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
