# In plain words: Secretive.app 4.0.0

**Not confirmed: this Mac has a different version of Apple's developer tools than the one that built the release, so the program code comes out different. The check has to be repeated with the same version.**

## What was checked

- The file as published (Secretive.zip) against a rebuild from the source code at commit 54e0d00d87e2.
- macOS accepts the published app as it is: signature valid, Gatekeeper accepted, source=Notarized Developer ID, no valid stapled ticket.
- 1764 files were compared, 9 of them program files, after removing Apple's signatures from both copies. 1687 are exactly the same.
- The signature on the release covers its program code page by page. 1268 of 5792 of those pages are the same in the rebuild.
- 9 files are program files whose code differs (SecretAgent, SecretAgentHostsfileReader, SecretAgentInputParser, SecretiveCertificateParser).
- 4 files are other files (images, interface files, data) with different content (AppIcon.icns, Assets.car, AppIcon.icns, Assets.car).
- 2 files are settings files with different values, such as a build number (Info.plist, Info.plist).
- 1 file differs only in values that Apple's tools generate anew on every build.
- 61 files differ only in records of which Mac and which developer tools built them.

## Why they differ

- The two copies were built with different versions of Apple's developer tools (Xcode build 27A266a and 27B52).
- The two copies were built in different folders, and the folder names are written into the program files.
- Some settings differ: CFBundleShortVersionString, CFBundleVersion, GitHubBuildLog.
- The app icon was drawn again during the build and came out with slightly different pixels.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
