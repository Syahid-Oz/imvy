# Public Beta Testing Guide and Validation Plan

## Supported Windows versions

- Windows 10 and Windows 11 (64-bit recommended).

## Requirements

- An IMVU account.
- Official IMVU Classic 554.10 installed in `%APPDATA%\IMVUClient`.
- An empty or new install folder. Uninstall IMVY 0.5 first if it is in
  `%LOCALAPPDATA%\IMVY`, or choose a new folder in setup.
- Internet access for the first emoji image download.
- About 300 MB free disk space.

## Test environments

- Environment A: Clean Windows 11 VM, no IMVU installed. The patcher should
  stop with a clear error because the official IMVU folder is missing. Not
  tested yet.
- Environment B: Windows 11 with official IMVU Classic 554.10 installed. Used
  for the tests below.

## A. Installation test plan (Environment B)

1. Fresh patcher installation.
   - Procedure: Run `IMVY-Patcher-0.6.0-beta.exe`, accept defaults, or run
     silent setup to a clean temp folder.
   - Expected: Installs to `%LOCALAPPDATA%\IMVY` (or chosen empty folder);
     Start Menu entries and HKCU registry entries created; official IMVU
     folder unchanged.
   - Actual: Silent install to a clean temp folder exited 0 in about 4
     minutes 16 seconds and created 423 files (421 manifest files +
     `IMVY Uninstall.exe` + `IMVY Uninstall.dat`). It created an empty
     `ui/profile` folder and no `devicefingerprint.pyd`; `devicefingerprint.exe`
     present. Shortcuts and
     HKCU registry entries created with the test install path; shortcut
     working folder is the install folder. The interactive wizard was not
     clicked through.
   - Status: Partial pass (silent install).

2. Official IMVU verification.
   - Procedure: Run the patcher with `--verify-only` on the official folder,
     then try a modified source folder.
   - Expected: Official 554.10 passes 421 hashes; modified source stops with
     exit 1 and leaves no target.
   - Actual: Official folder passed (`421 files match`, exit 0). A
     modified/patched source folder reported 4 hash mismatches and exit 1,
     with no target folder created. Official folder rechecked after tests:
     still 421 files match.
   - Status: Pass (hash mismatch path). Missing-file path not tested
     separately.

3. First launch.
   - Procedure: Launch IMVY from Start Menu.
   - Expected: Client starts without crash.
   - Actual: Not performed (needs user visual check).
   - Status: Pending.

4. Login.
   - Procedure: Log in with a test account.
   - Expected: Login succeeds.
   - Actual: Not performed (needs user).
   - Status: Pending.

5. Room entry and chat.
   - Procedure: Enter a room and send chat.
   - Expected: Room loads and chat works.
   - Actual: Not performed (needs user visual check).
   - Status: Pending.

6. Shop.
   - Procedure: Open the shop and test photo mode/unlocked options if needed.
   - Expected: Shop works; photo mode available.
   - Actual: Not performed (needs user visual check).
   - Status: Pending.

7. Emoji rendering.
   - Procedure: Open emoji picker, send emoji.
   - Expected: Twemoji images render in chat.
   - Actual: Static check only: common marker and required jar entries
     present. Not viewed in the running client (needs user).
   - Status: Pending visual check.

8. Frame-rate behaviour.
   - Procedure: Observe frame pacing in a room.
   - Expected: Smoother than 33 FPS baseline; no stutter.
   - Actual: Static check only: `zero.dll` frame period byte changed at
     `0x29c0c`; `SceneWindow.dll` identical; no FPS measured. Needs user.
   - Status: Pending visual check.

9. Animation speed.
   - Procedure: Compare walking/avatar animation speed with official IMVU.
   - Expected: Acceptable animation speed.
   - Actual: Not performed (needs user visual check). `SceneWindow.dll` is
     identical to official.
   - Status: Pending visual check.

10. Device fingerprinting.
    - Procedure: Run copied `devicefingerprint.exe` from the patched folder;
       optionally check logs in the live client.
    - Expected: Same behaviour as official `imvu/devicefingerprint.pyo` and
      official `devicefingerprint.exe`; no `devicefingerprint.pyd`.
    - Actual: Copied executable returned 7189 bytes (7187 without trailing
      newline) with same constant prefix and 4-part format as official;
      later parts change each run. Module entry and exe hash unchanged. No
      `.pyd`. Live client call not observed (needs user check).
    - Status: Partial pass (direct executable test).

11. Application restart.
    - Procedure: Close and reopen IMVY.
    - Expected: Restart succeeds, settings persist.
    - Actual: Not performed (needs user).
    - Status: Pending.

12. Uninstallation.
    - Procedure: Run "IMVY Uninstall".
    - Expected: Install folder removed; shortcuts and HKCU entries removed;
      official IMVU untouched.
    - Actual: Silent uninstall exited 0 and removed the temp install folder,
      shortcuts and HKCU registry entries. Official folder rechecked: 421
      hashes match.
    - Status: Pass (silent uninstall).

## B. Existing IMVU compatibility (Environment B)

1. Official IMVU still launches.
   - Actual: Not performed. Status: Pending.
2. IMVY launches.
   - Actual: Installed copy launched and reached `ModeManager.showHomeMode()`
     with main window title `Home - IMVU`. No `IMVU Error` dialog. Status:
     Pass (build machine, 2026-12-27).
3. Authentication works in both.
   - Actual: Not performed. Status: Pending.
4. Shared session data behaves correctly.
   - Actual: Not performed. Status: Pending.
5. No unexpected data deletion or corruption.
   - Actual: Official folder hashes matched before and after tests (696
     files). The IMVY copy has an empty `ui/profile` folder created by the
     patcher before the first launch; the client wrote 11 profile files
     there. Uninstall removed them. Status: Pass (build machine).
6. Old IMVY 0.5 install in `%LOCALAPPDATA%\IMVY`.
   - Expected: Patcher stops with a target-not-empty error; user must
     uninstall old version or choose another folder.
   - Actual: Not tested with the old folder; code path checks for non-empty
     target. On the test machine the original 0.5 files were left untouched.

## C. Runtime performance

Record (not yet measured):
- Average FPS.
- Frame-time consistency.
- CPU usage.
- GPU usage.
- Memory usage.

Compare original IMVU and IMVY under equivalent conditions. Status: Pending.
Installer patch time on this machine: about 4 minutes 19 seconds.

## D. Installer integrity

1. SHA-256 checksum.
   - Expected/Actual:
     `cd28ad9492eeca9d63c3a3e76cde50f36ec23f0c519afedaa733906cf180563e`
     for `IMVY-Patcher-0.6.0-beta.exe` (15,233,415 bytes). Verified locally.
   - Status: Pass (local build not yet published).
2. Installer contents.
   - Actual: 6 entries: `$PLUGINSDIR\modern-wizard.bmp`,
     `$PLUGINSDIR\nsDialogs.dll`, `$PLUGINSDIR\System.dll`,
     `$PLUGINSDIR\StartMenu.dll`, `$PLUGINSDIR\IMVY-Patcher.exe`,
     `IMVY Uninstall.exe`. No IMVU binaries, scripts, UI assets, PYD/PYO
     files, `library.zip`, `imvuContent.jar` or profile data. The three DLLs
     are NSIS runtime plugins. The embedded `IMVY-Patcher.exe` (20 entries)
     and `imvy-py3-helper.exe` (286 entries) were also checked with
     `scripts/check_patcher_archive.py`; no profile data or IMVU files.
   - Status: Pass.
3. Old local bundled installer (not for publication).
   - File `IMVY-0.6.0-beta-554.10.exe`, 86,112,097 bytes, SHA-256
     `4ae94358384af872db5640d3a2eb46e5e845abc90fc2d92505a5ef2fa1873086`.
     Contains IMVU client files; must stay local.
   - Status: Local only, do not publish.
4. Installer architecture.
   - Expected: x86-unicode NSIS.
   - Actual: Verified from build log.
   - Status: Pass.
5. Installer signature status.
   - Expected: Unsigned.
   - Actual: Unsigned (no Authenticode).
   - Status: Informational.
6. Build provenance.
   - Expected: Attestation available from CI when released.
   - Actual: Not generated in this local build; workflow not run in CI.
   - Status: Pending.
7. Required dependencies.
   - Expected: No Python needed to run.
   - Actual: Installer is self-contained (PyInstaller patcher and helper).
   - Status: Pass.

## E. Release manifest

See `docs/release-manifest.json`.

## Audit findings (2026-12-27, reported only)

- Published release `v0.5-stable` asset `IMVY-0.5-stable-554.10.exe`
  (132,384,872 bytes, SHA-256
  `6ac47580c56af435885b17e8cad1514ff1efe08f39d04c2bc45a77c657135656`,
  702 entries) contains bundled IMVU files (for example `IMVUClient.exe`,
  `library.zip`, PYD files) and `ui/profile` data (`cookies.sqlite`,
  `key3.db`, `places.sqlite`, cache). It was not changed or deleted.
- Git history contains `scripts/devicefingerprint.pyd` (68,096 bytes,
  SHA-256 `e85ba4beed4ea688e8429791783bd53809251d533af754f85cfbf5801986bf4b`)
  at commits `00bee1d` and `fd8bcc4`; removed at `49cd8c0` and `ca61b58`.
  No other IMVU files were found in history. No history rewrite was done.

## Known limitations

- IMVY is unofficial and may violate IMVU's Terms of Service.
- Account bans are possible.
- New emoji need internet access the first time.
- Some Twemoji files on jsDelivr return 404; the picker falls back.
- The chat input box shows an emoji code while typing.
- Builds are not claimed to be reproducible.
- Installer is unsigned; SmartScreen may warn.
- Live client login, chat, shop, emoji, FPS and animation speed checks are
  still pending user testing.

## Installation

There is no public installer for 0.6.0-beta yet.

Local test steps:
1. Close official IMVU and any old IMVY. Uninstall IMVY 0.5 if it is in
   `%LOCALAPPDATA%\IMVY`, or choose a new empty folder.
2. Run `IMVY-Patcher-0.6.0-beta.exe` on the build/test machine. Do not share
   it.
3. Setup verifies official IMVU 554.10 in `%APPDATA%\IMVUClient`, copies and
   patches only the new copy. Your official IMVU is not changed.
4. Check `%TEMP%\IMVY-Patcher.log` if setup reports a failure.

## Compatibility warnings

- IMVY targets IMVU Classic 554.10 only. Other versions stop at hash
  verification.
- Do not run IMVY and the official IMVU client at the same time if they
  conflict over shared data in `%APPDATA%\IMVU`.

## Reporting bugs

Open a GitHub issue with:
- IMVY version and Windows version.
- Steps to reproduce.
- Expected and actual behaviour.
- Relevant log excerpts from `%APPDATA%\IMVU` or
  `%TEMP%\IMVY-Patcher.log`.

Do not include passwords, tokens, cookies, or other sensitive data.

## Crash triage note (observed 2026-12-25)

- Crash type: `EXCEPTION_ACCESS_VIOLATION` (c0000005).
- Location: `imvu/scene/modeldefinitionbuilder.pyo` while building a material
  definition, called from `imvu/scene/avatarpresenter.pyo`.
- Bug key reported by the client: `d0509586`.
- Intel graphics driver version at the time: 32.0.101.8331 (26 Nov 2025).
- No `ImportError` or device-fingerprint reference was found in the log.
- To compare with the official client:
  1. Close IMVY.
  2. Launch the official IMVU client from `%APPDATA%\IMVUClient`.
  3. Log in with the same account.
  4. Enter the same room and equip the same avatar and outfit.
  5. Check `%APPDATA%\IMVU\IMVULog.log` for the same access violation.
- If the official client also crashes, the issue is not IMVY-specific.
- If it does not crash, the issue may be related to IMVY's changes.
- Updating the Intel driver is recommended before further testing.

## Uninstalling safely

1. Use "IMVY Uninstall" from the Start Menu.
2. Optionally delete the install folder (default `%LOCALAPPDATA%\IMVY`).
3. Shared data in `%APPDATA%\IMVU` is also used by official IMVU; delete it
   only if you also want to remove official IMVU data.
