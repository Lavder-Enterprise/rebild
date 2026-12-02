# The seven Xcode apps of the second batch: name | release file | source checkout | architectures.
# Sourced by the measure scripts; paths are relative to $LAB. Recipes are in recipes/<name>.json.
# MacPass has no recipe: it needs Carthage, which was not installed for this measurement.
APPS=(
  "pareto|downloads/pareto-mac/ParetoSecurity.dmg|src/pareto-mac|x86_64 arm64"
  "coteditor|downloads/CotEditor/CotEditor_7.2.0.dmg|src/CotEditor|x86_64 arm64"
  "lulu|downloads/LuLu/LuLu_4.6.0.dmg|src/LuLu|x86_64 arm64"
  "secretive|downloads/secretive/Secretive.zip|src/secretive|x86_64 arm64 arm64e"
  "alt-tab|downloads/alt-tab-macos/AltTab-11.10.2.zip|src/alt-tab-macos|x86_64 arm64"
  "monitorcontrol|downloads/MonitorControl/MonitorControl.4.4.0.dmg|src/MonitorControl|x86_64 arm64"
  "macpass|downloads/MacPass/MacPass-0.8.2.zip|src/MacPass|x86_64 arm64"
)
