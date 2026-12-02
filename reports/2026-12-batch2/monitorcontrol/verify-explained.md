# In plain words: MonitorControl.app 4.4.0

**The app could not be rebuilt from its source code, so nothing could be compared.**

## What was checked

- The file as published (MonitorControl.4.4.0.dmg) against a rebuild from the source code at commit fa7ed0abef68.
- macOS accepts the published app as it is: signature valid, Gatekeeper accepted, source=Notarized Developer ID, ticket valid.

## What this does not tell you

- This check compares the download with the public source code. It does not review the source code: if the source contains something harmful, the download contains it too.
- It ran on one computer. A second, independent rebuild would make the result stronger.
