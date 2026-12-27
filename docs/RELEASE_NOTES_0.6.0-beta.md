# IMVY 0.6.0-beta Release Notes

Status: **local patcher build only. Not published yet.**

`IMVY-Patcher-0.6.0-beta.exe` is built on branch `release-0.6.0-beta` and
tested on the build machine. It is not published. Do not share local test
builds until a release is made.

The patcher installer contains only IMVY code and assets, our patcher and
helper executables, the 421-file hash manifest of IMVU 554.10 and NSIS
runtime files. It contains no IMVU client files.

The older local bundled installer `IMVY-0.6.0-beta-554.10.exe` is still on
the build machine. It contains IMVU client files and must stay local. Do not
publish or share it.

## Artifact

- File: `IMVY-Patcher-0.6.0-beta.exe`
- Size: 15,234,388 bytes
- SHA-256:
  `531005573921c02c872c73dc7c200c245ea9e9f6c803463608fba68b49aa8b40`
- Type: NSIS 3 x86-unicode installer (unsigned)
- No Python is needed on the user's machine.

Installer contents (7-Zip listing):

| Entry | Source |
|---|---|
| `$PLUGINSDIR\modern-wizard.bmp` | NSIS wizard image |
| `$PLUGINSDIR\nsDialogs.dll` | NSIS runtime plugin |
| `$PLUGINSDIR\System.dll` | NSIS runtime plugin |
| `$PLUGINSDIR\StartMenu.dll` | NSIS runtime plugin |
| `$PLUGINSDIR\IMVY-Patcher.exe` | Our patcher (embeds our Python 2 patcher code, helper exe, emoji assets and the hash manifest) |
| `IMVY Uninstall.exe` | Generated NSIS uninstaller |

The installer has no `IMVUClient.exe`, `library.zip`, `imvuContent.jar`,
IMVU DLL/OCX/PYD/PYO/SWF files, `devicefingerprint.pyd`, `zero.dll`,
`SceneWindow.dll` or `ui/profile` data. The three DLL files are NSIS
installer runtime plugins, not IMVU files.

## What changed

- **Patcher instead of bundled client.** Setup now verifies the user's
  official IMVU Classic 554.10 by SHA-256 hashes of 421 files. It copies only
  those verified files to `%LOCALAPPDATA%\IMVY` and patches only that copy.
  The official `%APPDATA%\IMVUClient` folder is only read.
- **Stops on mismatch or failed patch.** A missing or different file fails
  verification before any copy. A failed patch removes the incomplete target
  folder. Setup exits with an error. The target folder must be new or empty,
  so uninstall IMVY 0.5 first if it is installed in the default folder. The
  patcher log is `%TEMP%\IMVY-Patcher.log`.
- **No profile data copied.** The copy skips `ui/profile` (cookies, cache,
  history), logs, crash dumps, lock files and stale backup archives.
- **Version 0.6.0-beta** for IMVU Classic 554.10.
- **Reduces analytics and crash reports.** The client no longer sends the
  `client.first_launch` counter request. The `shouldRecordFact` gate blocks
  14 clearly UI/usage fact names (seat change, animations, camera, snapshots,
  chat bubble, tooltip/nag clicks and similar) plus `Chat <mode> 60s` facts.
  Crash-report send paths remain disabled and crash logs stay local. Some
  IMVU telemetry remains, so this is not "no tracking".
- **Device fingerprinting works as in the official client.** Official IMVU
  554.10 uses `imvu/devicefingerprint.pyo`, which runs the official
  `devicefingerprint.exe` with `subprocess.Popen('devicefingerprint',
  stdout=PIPE)` and returns its output. The official install has
  `devicefingerprint.exe` but no `devicefingerprint.pyd`. The patcher copies
  the official `devicefingerprint.exe`, leaves `imvu/devicefingerprint.pyo`
  unchanged, removes the old T5DE `devicefingerprint.pyd` loader patch
  (TELEMETRY_10), and stops deleting `devicefingerprint.exe`. No
  `devicefingerprint.pyd` is shipped or copied, and a target containing one is
  rejected.
- **No `*use` or AP unlocks.** `AccountPatch` has no `ENABLE_CREATOR` patch
  and the original `isCreator()` check is unchanged. Facts for creator mode
  are gated on `isCreator()`.
- **Emoji patch applied.** `library.zip` contains the patched `im/common.py`
  marker and `ui/chrome/imvuContent.jar` contains the emoji picker, cache,
  list, display and suggestion entries.
- **Frame-rate patch applied.** `zero.dll` frame period is `16` ms instead of
  `33` ms at offset `0x29c0c`. This is the only byte that differs from the
  official `zero.dll`; `SceneWindow.dll` is identical to the official file.
- **Uninstaller fix.** The uninstall manifest records nested folders, so
  uninstall removes the complete install folder.
- **Release workflow updated.** It builds the patcher and rejects artifacts
  that contain IMVU files. The workflow was not run in CI for this local
  build.

## What was tested

All results below were observed on the build machine (Windows 11, official
IMVU Classic 554.10 in `%APPDATA%\IMVUClient`).

### Patcher checks

- `IMVY-Patcher.exe --source %APPDATA%\IMVUClient --verify-only`: exit 0,
  `VERIFIED: IMVU Classic 554.10 (421 files match)`, `VERIFY_ONLY_OK`.
- Direct patch to a clean temp folder: exit 0, 421 files copied and patched,
  `IMVY_INSTALL_OK`. No `ui/profile` and no `devicefingerprint.pyd`.
- Mismatch test: running the patcher with a modified/patched folder as
  `--source` returned exit code 1, reported 4 `HASH MISMATCH` errors
  (`checksum.txt`, `library.zip`, `ui/chrome/imvuContent.jar`, `zero.dll`)
  and created no target folder.
- Static checks on the patched copy:
  - Files match manifest: 421; no extra or missing files.
  - `shouldRecordFact` present; `recordFact` and `recordFactOnlyOnce` both
    wrapped by it; blocked fact names present.
  - `chkCreator` absent; `isCreator` original; product save-exception call
    removed.
  - `imvu/devicefingerprint.pyo` byte-identical to official entry;
    `devicefingerprint.exe` SHA-256 identical to official.
  - Emoji common marker present; required emoji jar entries present.
  - `zero.dll` differs from official at offset `0x29c0c` only
    (`21000000` -> `10000000`); `SceneWindow.dll` identical.
- Fingerprint executable test: copied `devicefingerprint.exe` run from the
  patched folder returned 7189 bytes (7187 without trailing newline), with
  the same constant prefix
  `FPv4UEM6V2luZG93czoyLjYuMi4wLjA6Ojo=` and the same 4-part format as the
  official executable. The later parts change on each run, as in the
  official executable. Launching the client with the install folder as its
  working folder resolves `devicefingerprint` through the official module;
  the IMVY shortcut was verified to use the install folder as its working
  folder.

### Installer and uninstall checks

- Silent install (`IMVY-Patcher-0.6.0-beta.exe /S /D=<clean temp folder>`):
  exit 0 (about 4 minutes 19 seconds), 423 files installed (421 manifest
  files + `IMVY Uninstall.exe` + `IMVY Uninstall.dat`). No `ui/profile`, no
  `devicefingerprint.pyd`; `devicefingerprint.exe` present.
  - Shortcuts created for `IMVY.lnk` and `Uninstall IMVY.lnk`, both with
    target and working folder in the install folder.
  - HKCU registry entries created with `DisplayVersion`
    `0.6.0-beta-554.10` and install location matching the test folder.
- Static checks on the installer-installed copy: same results as the direct
  patch copy above (fact blocking, product save exception removed,
  fingerprint module and exe unchanged, no `.pyd`, emoji markers, frame
  period byte, `SceneWindow.dll` identical, fingerprint exe output works).
- Silent uninstall (`IMVY Uninstall.exe /S`): exit 0. Install folder,
  Start Menu folder and HKCU registry keys removed.
- Official install recheck after tests: 421 files still match the manifest.
  The original 0.5 registry entries and shortcuts on the test machine were
  restored after the temp test.

## Not tested yet

- Login, chat, shop, emoji rendering, frame rate and animation speed in the
  live client. These need the user's visual checks.
- The live client's device-fingerprint call was not observed; only the
  copied `devicefingerprint.exe` was run directly.
- Interactive installer wizard pages were not clicked through; silent
  install and uninstall were used.
- Missing-file mismatch and failed-patch cleanup paths were not each tested
  separately; hash mismatch stopping was tested, and the cleanup code runs
  for any failure.
- The updated release workflow was not run in CI.
- Windows 10 and a clean VM were not tested.

## Audit findings (reported only)

These were checked because the request asked to report existing published
release and git history contents. After this report, the owner approved two
follow-up actions on 2026-12-27: delete the v0.5-stable installer asset from
the GitHub release, and update the `master` README. The asset deletion and the
release page edit were done. The `master` README was updated in commit
`3e45628` and pushed to `master` only. No git history was rewritten. The
`release-0.6.0-beta` branch was not pushed.

### Published release

- Only one GitHub release exists for `Syahid-Oz/imvy`: `v0.5-stable`
  ("IMVY 0.5 Public Beta", published 2026-12-24).
- Its asset `IMVY-0.5-stable-554.10.exe` is 132,384,872 bytes, SHA-256
  `6ac47580c56af435885b17e8cad1514ff1efe08f39d04c2bc45a77c657135656`,
  with 702 archive entries.
- The asset contains IMVU client files, including `IMVUClient.exe`,
  `library.zip`, `zero.dll`, `SceneWindow.dll`, DLL/OCX/PYD files and stale
  emoji backup files. It also contains `ui/profile` browser data including
  `cookies.sqlite`, `key3.db`, `places.sqlite`, cache files and journals.
- The asset was deleted from the GitHub release on 2026-12-27, with the
  owner's approval. The release page now shows a security warning and has 0
  assets. The deleted asset is saved locally as
  `release-local/IMVY-0.5-stable-554.10.exe` in this repository's build
  folder, with the SHA-256 above. Do not share or publish it.
- Treat any other copy of that installer as containing IMVU files and user
  profile data.

### Git history

- `scripts/devicefingerprint.pyd` (68,096 bytes, SHA-256
  `e85ba4beed4ea688e8429791783bd53809251d533af754f85cfbf5801986bf4b`,
  Git blob `6183d21b9ec0271df58383d08b3eabc9b0cd536c`) exists in history:
  added in `00bee1d`, removed in `49cd8c0`, re-added in `fd8bcc4`, removed
  in `ca61b58`.
- On GitHub, only `00bee1d` and `49cd8c0` are visible. Both are reached by the
  tag `v0.5-stable` (points at `49cd8c0`). The tag tip has no
  `devicefingerprint.pyd`, but the blob is in the history behind the tag.
  `fd8bcc4` and `ca61b58`, and the local branches `imvy-future` and
  `reduce-tracking-crash-reports`, are local only and were never pushed.
- No other IMVU files were found in the scanned history paths and blobs. The
  largest blobs in history are IMVY's own GIF assets.
- No history rewrite or deletion was done. The `release-0.6.0-beta` tip tree
  has no `devicefingerprint.pyd`.

## Known issues

- The patcher is slow on the test machine (about 4 minutes) because each
  decompile starts the Python 3 helper executable.
- The installer is unsigned; Windows SmartScreen may warn.
- Some Twemoji filenames on jsDelivr return 404; the picker falls back.
- The chat input box shows an emoji code while typing.
- Only IMVU Classic 554.10 is supported.
- Using a modified client may break IMVU's Terms of Service and risk the
  account.
