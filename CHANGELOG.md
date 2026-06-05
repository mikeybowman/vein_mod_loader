# Changelog

## v2.0.0

A significant overhaul focused on reliability, correctness, and a cleaner experience overall. A lot of things that looked like they worked didn't actually work right under the hood — this release fixes that.

---

### Bug Fixes

**Mods in subfolders weren't copying correctly**
The old enable logic built the source path as `mod_folder\filename`, which only works if every mod sits directly in the root of your mod folder. If you had any subfolders, the copy would fail silently. The loader now builds a full path registry when scanning your mod folder, so it always knows exactly where each `.pak` came from regardless of how deep it sits.

**Disable All was nuking vanilla game files**
This was a bad one. The old implementation listed everything in the game's Paks folder ending in `.pak` and deleted it — no filtering, no awareness of what it had actually installed. If the game had its own `.pak` files in there, they were gone. The new version cross-references against the mod registry and only removes files it knows it put there.

**Profile switching was losing unsaved changes**
Switching profiles didn't save your current state first, so any paths or settings you'd changed since the last save were silently discarded. The active profile is now saved before the switch happens.

**Right-click context menu was acting on the wrong mod**
Classic Python closure bug — the lambda functions inside the context menu were capturing variables by reference, not by value. By the time you clicked a menu item, those variables had already been reassigned by whatever you right-clicked last. Fixed by binding all captured values as lambda defaults.

**Config path failing in non-standard Windows environments**
`os.environ['APPDATA']` throws a KeyError if that environment variable isn't set, which can happen in certain Windows configurations. Switched to `os.path.expandvars('%APPDATA%')` which handles it gracefully.

**Default profile could go missing after manual config edits**
If someone hand-edited their `config.json` and accidentally removed the Default profile entry, the app would behave unpredictably. The loader now ensures Default always exists on startup regardless of what's in the file.

**Search filter was scrambling mod sort order**
Clearing the search after filtering could leave mods reattached in a different order than they loaded. The list is now rebuilt from scratch on every refresh rather than trying to reattach detached tree items in place.

---

### New Features

**Mod path registry**
Every time the mod list loads, the app builds an internal map of filename to full source path. This is what fixed the subfolder copy bug, and it also means future features that need to know where a mod lives have a reliable source of truth.

**Status bar**
Added a persistent status bar at the bottom of the window that shows what the app last did. Cuts down on the number of popups you have to click through for routine operations like enabling a mod or switching profiles.

**Update checker**
On startup, a background thread hits the GitHub releases API and checks if a newer version is tagged. If one is found, a clickable label appears in the status bar that takes you straight to the releases page. It runs silently — if there's no internet or the request fails for any reason, nothing happens.

**Mod count**
Shows the total number of mods found next to the search bar so you know at a glance how many the app is seeing.

**Confirmation on bulk operations**
Enable All and Disable All now show a confirmation dialog with the affected count before doing anything. Easy to fat-finger those buttons.

**Profile list is now interactive**
Double-clicking a profile in the Profiles tab switches to it directly. Previously the list was display-only and switching required using the dropdown.

**Launch reports PID**
When the game launches successfully, the status bar shows the process ID. Minor thing but useful for debugging if something goes wrong.

**`get_sha.bat`**
Drag any file onto it to compute its SHA256 and copy the result to your clipboard. Uses certutil which ships with every version of Windows — no dependencies.

**`verify_checksum.bat`**
Drop it next to `Vein_Mod_Loader.exe` and run it to confirm the file is authentic. Compares against the expected hash and tells you pass or fail.

---

### Changes

**Default mod folder moved out of Documents**
Fresh installs were defaulting the mod folder to `Documents\VEIN_Mods`, which on most modern Windows setups lands inside OneDrive. That causes unnecessary cloud syncing of potentially large `.pak` files. The default is now `%LOCALAPPDATA%\VEIN_Mods`.

**Auto-detect no longer overwrites existing paths**
Previously, clicking Auto-Detect would overwrite whatever paths you'd already set. It now only fills in fields that are currently empty.

**Build script validates output**
`build.bat` now checks that `Vein_Mod_Loader.exe` actually exists in the dist folder before reporting a successful build. Previously it would print success even if PyInstaller had quietly failed.

---

## v1.5.0

Focused on getting the image pipeline working correctly for both source and compiled builds, and fixing the GitHub URL.

### Bug Fixes

- Splash screen was loading `vein.png` instead of `vein_splash.png`
- Splash window was hardcoded to 400x300 regardless of actual image size — now reads real dimensions
- Window icon path in `vein_app.spec` was lowercase (`vein.ico`) which caused build failures on case-sensitive systems — corrected to `VEIN.ico`
- GitHub button was pointing to a placeholder URL

### New Features

- `resource_path()` helper added — resolves image and asset paths correctly whether running from source or as a PyInstaller bundle
- Window icon now tries `VEIN.ico` first via `iconbitmap`, falls back to `VEIN.png` via `iconphoto` if the ico fails
- All four images load through the resource path helper

### Changes

- Config path switched from `os.environ['APPDATA']` to `os.path.expandvars` for safer handling
- Version bumped to 1.5.0 across all files including `version_info.py`

---

## v1.0.0

Initial release.

- Steam auto-detection via registry and `libraryfolders.vdf`
- `.pak` mod enable/disable via file copy to game data folder
- Profile system supporting up to 10 named profiles
- Mod list with search and filter
- Double-click to toggle mod status
- Custom game launch arguments
- Settings tab with config folder relocation
- PyInstaller build support via `vein_app.spec` and `build.bat`
- Splash screen on startup
