# Changelog

All notable changes to this project are documented in this file.

## [0.6.0-beta] - 2026-12-27 (in preparation)

### Changed
- Replaced the bundled-client installer with a patcher installer
  (`IMVY-Patcher-0.6.0-beta.exe`, local build, not published). The
  installer contains only IMVY code, our patcher/helper executables, our
  assets, the 421-file hash manifest of IMVU 554.10 and NSIS runtime files.
  It contains no IMVU binaries, scripts, UI assets, `.pyd` files or profile
  data.
- New patcher (`scripts/imvy_patcher.py`) verifies the user's official IMVU
  Classic 554.10 by SHA-256 hashes of 421 files, stops on any missing or
  different file, copies only the verified manifest files to a new or empty
  target folder, and patches only that copy. The official
  `%APPDATA%\IMVUClient` folder is only read.
- The copy skips `ui/profile` (cookies, cache, history), logs, crash dumps,
  lock files and stale backup archives.
- Failed patch or failed verification removes the incomplete target folder.
  The target folder must be new or empty.
- Added `scripts/imvy_py3_helper.py` (decompile and emoji helper) built with
  PyInstaller as `imvy-py3-helper.exe`, embedded in `IMVY-Patcher.exe`.
- Device fingerprinting now stays as in the official IMVU Classic 554.10
  client. Removed the TELEMETRY_10 `devicefingerprint.pyd` loader patch and
  `SKIP_FINGERPRINT`; the checksum patcher no longer deletes
  `devicefingerprint.exe`. The patcher copies the official
  `devicefingerprint.exe` and leaves `imvu/devicefingerprint.pyo` unchanged.
  No `devicefingerprint.pyd` is shipped, copied or needed, and the patcher
  rejects a target containing one.
- Reduces analytics and crash reports: removed the `client.first_launch`
  counter request and blocked clearly UI/usage analytics facts (tooltip
  clicks, snapshot usage, animation, chat, seat change, etc.) in
  `shouldRecordFact`. Some IMVU telemetry remains.
- Removed `ENABLE_CREATOR` from `AccountPatch`. `*use` and AP unlocks are
  not included in 0.6.0-beta.
- `TelemetryPatch` TELEMETRY_13 gates creator-mode facts on `isCreator()`.
- Fixed frozen patcher import by removing the GUI `Client` import from
  `t5de/__init__.py`.
- Fixed uninstall manifest recursion so uninstall removes nested folders and
  all installed files.
- Updated `scripts/install.nsi` to package and run the patcher only, and
  updated `.github/workflows/release.yml` to build the patcher and reject
  artifacts that contain IMVU files.
- Added `docs/PATCHER_DESIGN.md` implementation details and updated
  README, release notes, privacy, decisions, build and testing docs to match
  what was actually tested.

### Tested
- Patcher verify-only on official IMVU 554.10: 421 files match.
- Direct patch to a clean temp folder: 421 files, no `ui/profile`, no
  `devicefingerprint.pyd`, static patch checks passed.
- Mismatch test: patched/modified source returned exit code 1, reported 4
  hash mismatches and created no target folder.
- Silent installer install into a clean temp folder: exit 0, 423 files
  (421 manifest files plus our uninstaller files), registry entries and
  shortcuts created; shortcut working folder is the install folder.
- Silent uninstall: exit 0, install folder, shortcuts and HKCU registry
  entries removed.
- Copied `devicefingerprint.exe` from the patched folder returned 7189
  bytes of fingerprint output with the same format and constant prefix as the
  official executable. The official `imvu/devicefingerprint.pyo` and
  `devicefingerprint.exe` hashes were unchanged.
- Installer contents listing: 6 entries, no IMVU client files.

### Audit findings (reported only, not changed)
- Git history contains `scripts/devicefingerprint.pyd` (68,096 bytes,
  SHA-256 `e85ba4beed4ea688e8429791783bd53809251d533af754f85cfbf5801986bf4b`,
  Git blob `6183d21b9ec0271df58383d08b3eabc9b0cd536c`) added in `00bee1d`,
  removed in `49cd8c0`, re-added in `fd8bcc4` and removed in `ca61b58`.
  No other IMVU files were found in git history.
- The published `v0.5-stable` release asset
  `IMVY-0.5-stable-554.10.exe` (132,384,872 bytes, SHA-256
  `6ac47580c56af435885b17e8cad1514ff1efe08f39d04c2bc45a77c657135656`,
  702 entries) contains bundled IMVU binaries, libraries, PYD files and
  `ui/profile` browser data including `cookies.sqlite`, `key3.db` and
  `places.sqlite`. It was not deleted or modified.

### Kept
- `recordFact` / `recordFactOnlyOnce` still work for login, address-space,
  security, fraud and unclear facts.
- Native telemetry unchanged.
- Crash logs still saved locally; crash reports still not sent.

### Known issues
- Login, chat, shop, emoji rendering, frame rate and animation speed were
  not verified in the live client for this build. These checks need the
  user.
- The live client's device-fingerprint call was not observed; only the
  copied `devicefingerprint.exe` was run directly.
- The old local bundled installer `IMVY-0.6.0-beta-554.10.exe` contains IMVU
  client files and must stay local.
- Installer is unsigned.

## [0.5-stable] - 2026-12-24

### Changed
- Rebranded T5DE to IMVY 0.5 stable.
- Installer renamed to `IMVY-0.5-stable-554.10.exe`.
- Install folder changed to `%LOCALAPPDATA%\IMVY`.
- Removed AP visibility and `*use` unlocks from AccountPatch.
- TelemetryPatch uses `isCreator()` instead of `chkCreator()`.
- TELEMETRY_13 writes an actual newline in `return True`.
- Removed `scripts/devicefingerprint.pyd` and its loader patch.
- Removed `.github/workflows/t5de.yml`.
- Removed stale workflow badge and note from README.
- Frame-rate patch keeps frame period 33 -> 16 only; frame clock and HUD
  indicator stay at 33.0.
