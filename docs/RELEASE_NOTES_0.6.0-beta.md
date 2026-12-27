# IMVY 0.6.0-beta Release Notes

Status: **local patcher build only. Not published yet.**

`IMVY-Patcher-0.6.0-beta.exe` is built on branch
`release-0.6.0-beta-clean`, which starts from public `master` so no commit
with IMVU files is in its history. It is tested on the build machine and is
not published. Do not share local test builds until a release is made.

The patcher installer contains only IMVY code and assets, our patcher and
helper executables, the 421-file hash manifest of IMVU 554.10 and NSIS
runtime files. It contains no IMVU client files and no `ui/profile` contents.

The older local bundled installer `IMVY-0.6.0-beta-554.10.exe` is still on
the build machine. It contains IMVU client files and must stay local. Do not
publish or share it.

## Artifact

- File: `IMVY-Patcher-0.6.0-beta.exe`
- Size: 15,236,585 bytes
- SHA-256:
  `434032f8c492ace09e36c6cdeb3d14625d130b469851b9da49058b3046f22c10`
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

Embedded archive check (Python 2 PyInstaller archive reader, script
`scripts/check_patcher_archive.py`):

- `IMVY-Patcher.exe`: 20 entries: Python 2 runtime DLLs, PyInstaller
  bootstrap modules, `imvy_patcher`, `imvy-py3-helper.exe`,
  `t5de\imvu_554_10_manifest.json`, `PYZ-00.pyz` and manifests. No profile
  data or IMVU client files.
- `imvy-py3-helper.exe`: 286 entries: Python 3 runtime DLLs, PyInstaller
  modules, `uncompyle6`, `xdis`, `emoji` library and our emoji assets. No
  profile data or IMVU client files.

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
- **No profile data copied; empty `ui/profile` folder created.** The copy
  skips `ui/profile` contents (cookies, cache, history), logs, crash dumps,
  lock files and stale backup archives. The patcher creates an **empty**
  `ui/profile` folder in the target and checks it is empty. The client writes
  its own profile files there at runtime. This fixes the first-launch crash:
  without the folder, the client raised
  `IOError: (3, 'CreateFileW', 'The system cannot find the path specified.')`
  in `imvu\gecko\__init__.pyo` when it copied `cert8.db` to
  `<install>\ui\profile\cert8.db`, then showed the "Oops! IMVU has encountered
  a problem" / `IMVU Error` dialog.
- **Version 0.6.0-beta** for IMVU Classic 554.10.
- **Analytics changes (limited).** The client no longer sends the
  `client.first_launch` counter request. The `shouldRecordFact` gate blocks
  14 clearly UI/usage fact names (seat change, animations, camera, snapshots,
  chat bubble, tooltip/nag clicks and similar) plus `Chat <mode> 60s` facts.
  The bugzilla crash traceback/log upload (`submitImvuBug`) is disabled and
  crash logs stay local. Some IMVU telemetry remains. Crash session events
  are now filtered in the patched code, but this is not proven on the
  network. Do not read this as "no tracking".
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
- **Uninstaller removes runtime profile files.** The uninstall manifest
  records folders, including `ui\profile`, so uninstall removes profile files
  that the client created inside the IMVY install folder. It does not touch
  the official install or `%APPDATA%\IMVU`.
- **Release workflow no longer publishes.** `.github/workflows/release.yml`
  now runs only on manual `workflow_dispatch`. It builds the patcher, checks
  the patcher archives and the NSIS installer listing, and prints the
  SHA-256. It does not upload workflow artifacts, create a release or upload
  release assets, and it has read-only token permissions. A release asset
  must be uploaded by hand. The workflow was not run in CI for this local
  build.

## Crash report network check (2026-12-27)

On a broken test copy without `ui/profile`, the first-launch crash occurred
again. I tracked the client process's TCP endpoints every 15 ms and read the
client log for the same run:

- The client connected to IMVU addresses `204.225.145.59:80`
  (`client-dynamic.imvu.com`) and `204.225.145.58:443` (`secure.imvu.com`)
  during the run. This is connection tracking, not a decrypted packet capture.
- At the crash, the client called
  `test.notifyClientSessionEvent(..., {'event_type': 'session_crash',
  'bugkey': ...})` through `LoggingServerProxy` / `xmlrpclib_transport` and
  the server replied `returned 1` about 0.9 s later. The same run also sent
  `session_ping` and `unclean shutdown` session events and got replies.
- So a crash **event notification** (event type, bug key, account/session
  IDs) did reach IMVU. The traceback/log upload path
  (`imvu.bugreport.reportCrash` -> `submitImvuBug` ->
  `main/bugzilla_submit.py:submitImvuBug`) is disabled by TELEMETRY_6; the
  log showed `submitted new imvu bug: id: None` and no bugzilla HTTP request.
  No `mini.dmp` was written (`No mini.dmp minidump found`).
- Code path: main crash handler -> `imvu.bugreport.notifyCrashEvent` ->
  `notifyClientSessionEvent` -> `imvu.account.notifyClientSessionEvent` ->
  `clientGateway.blocking_notifyClientSessionEvent`.
- Fix applied in the patched code: `imvu/bugreport/__init__.py` now makes
  `notifyCrashEvent` a no-op and filters crash and unclean-shutdown event
  types in `notifyClientSessionEvent`. Bug-report upload stays disabled.
  Crash reporting is disabled in the patched code. A next-launch test with
  a network capture showed no crash or unclean-shutdown session event and
  no bugzilla request. This is a code-path and trace check, not a full
  network proof. The crash log is saved locally only.

## What was tested

All results below were observed on the build machine (Windows 11, official
IMVU Classic 554.10 in `%APPDATA%\IMVUClient`).

### Patcher checks

- `IMVY-Patcher.exe --source %APPDATA%\IMVUClient --verify-only`: exit 0,
  `VERIFIED: IMVU Classic 554.10 (421 files match)`, `VERIFY_ONLY_OK`.
- Build log: `COPIED: 421 files`, `PROFILE: created empty ui/profile folder`,
  `PATCHED: zero.dll (FRAME_PERIOD)`, `FINGERPRINTING: official module and
  devicefingerprint.exe preserved`, `IMVY_INSTALL_OK`.
- Earlier direct patch test: exit 0, 421 files, no `devicefingerprint.pyd`.
- Mismatch test (earlier build): a modified/patched folder as `--source`
  returned exit code 1, reported 4 `HASH MISMATCH` errors (`checksum.txt`,
  `library.zip`, `ui/chrome/imvuContent.jar`, `zero.dll`) and created no
  target folder.
- Static checks on the earlier patched copy: files match manifest 421;
  `shouldRecordFact` present and wrapping `recordFact`/`recordFactOnlyOnce`;
  `chkCreator` absent; `isCreator` original; product save-exception call
  removed; `imvu/devicefingerprint.pyo` byte-identical to official;
  `devicefingerprint.exe` SHA-256 identical; emoji markers present;
  `zero.dll` differs only at `0x29c0c`; `SceneWindow.dll` identical.
- Fingerprint executable test: copied `devicefingerprint.exe` from the
  patched folder returned 7189 bytes (7187 without trailing newline), with
  the same constant prefix `FPv4UEM6V2luZG93czoyLjYuMi4wLjA6Ojo=` and the same
  4-part format as the official executable; later parts change on each run.
- Patcher archive check (`scripts/check_patcher_archive.py`, Python 2.7 +
  PyInstaller 3.6): `IMVY-Patcher.exe` 20 entries, `imvy-py3-helper.exe` 286
  entries. No `ui/profile` contents, profile databases or IMVU files.

### Installer, first launch and uninstall checks

- Silent install to a clean temp folder (`IMVY-diag-install-test`): exit 0
  in about 2 minutes 16 seconds. 423 files installed (421 manifest files +
  `IMVY Uninstall.exe` + `IMVY Uninstall.dat`). `ui/profile` folder present
  and empty before first launch. No `devicefingerprint.pyd`;
  `devicefingerprint.exe` present. Shortcuts and HKCU entries pointed to the
  test folder; shortcut working folder is the install folder.
- First launch of the installed copy: the client logged in, reached
  `ModeManager.showHomeMode()`, opened the main window `Home - IMVU`, and
  created its own UI profile files in the test folder's `ui/profile`
  (`cert8.db`, `blocklist.xml`, `prefs.js`, `places.sqlite`, `permissions.sqlite`,
  `XPC.mfl`, `compreg.dat`, `pluginreg.dat`, `xpti.dat`, `parent.lock`).
  No `ERROR: Error caught in main`, no `session_crash`, no `IMVU Error`
  dialog. The log had the same 404 asset/task errors as the official client.
- Uninstall after the client had created those profile files: exited 0. The
  whole test install folder (including its `ui/profile` files), the Start
  Menu folder and both HKCU keys were removed. Official
  `%APPDATA%\IMVUClient` was unchanged (696 files, 271 profile files before
  and after). `%APPDATA%\IMVU` was unchanged (18 top-level files before and
  after; logs stayed).
- New clean test folder for the owner's checks:
  `%LOCALAPPDATA%\IMVY-0.6.0-beta-test2`. Silent install exit 0; client
  launch reached `Home - IMVU` and created 11 profile files; no crash. This
  install is left in place for the owner's login, chat, shop, emoji, FPS and
  animation speed checks.
- Earlier tests (before the `ui/profile` fix): silent install worked but
  first launch failed with the `ui/profile` crash described above. Old 0.5
  (`%LOCALAPPDATA%\IMVY`) and official 554.10 both opened `Home - IMVU`
  because they already have `ui/profile`.
- Official install recheck after tests: 421 files still match the manifest.

## Not tested yet

- Login, chat, shop, emoji rendering, frame rate and animation speed in the
  live client by the owner. These visual checks are still pending.
- The live client's device-fingerprint call was not observed; only the
  copied `devicefingerprint.exe` was run directly.
- Interactive installer wizard pages were not clicked through; silent
  install and uninstall were used.
- Missing-file mismatch and failed-patch cleanup paths were not each tested
  separately; hash mismatch stopping was tested, and the cleanup code runs
  for any failure.
- The updated release workflow was not run in CI.
- Windows 10 and a clean VM were not tested.
- Blocking the crash event notification is proposed, not applied or tested.

## Audit findings (reported and then partly acted on with approval)

These were checked because the request asked to report existing published
release and git history contents. After this report, the owner approved two
follow-up actions on 2026-12-27: delete the v0.5-stable installer asset from
the GitHub release, and update the `master` README. The asset deletion and the
release page edit were done. The `master` README was updated in commit
`3e45628` and pushed to `master` only. No git history was rewritten. The
`release-0.6.0-beta` branch was not pushed.

### Published release

- Only one published GitHub release exists for `Syahid-Oz/imvy`: `v0.5-stable`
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
- A draft release `IMVY 0.6.0-beta` also existed on GitHub (draft, id
  499072380) with two assets: `IMVY-0.6.0-beta-554.10.exe` (the old bundled
  installer) and `IMVY-Patcher-0.6.0-beta.exe`. It was not changed. Before
  publishing, the bundled installer asset must be removed and only
  `IMVY-Patcher-0.6.0-beta.exe` uploaded to a pre-release for the clean tag.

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
- No history rewrite or deletion was done. The clean release branch
  `release-0.6.0-beta-clean` starts from public `master` (`3e45628`) and has
  no `devicefingerprint.pyd` object in its history.

## Known issues

- The patcher is slow on the test machine (about 2 to 4 minutes) because each
  decompile starts the Python 3 helper executable.
- The installer is unsigned; Windows SmartScreen may warn.
- Some Twemoji filenames on jsDelivr return 404; the picker falls back.
- The chat input box shows an emoji code while typing.
- Only IMVU Classic 554.10 is supported.
- Crash event notifications still reach IMVU until the proposed patch is
  approved and applied.
- Using a modified client may break IMVU's Terms of Service and risk the
  account.
