# IMVY Patcher Design

Status: **implemented for the local 0.6.0-beta build (2026-12-27). Not
published yet.**

## Problem with the old installer

`IMVY-0.5-stable-554.10.exe` and the old local 0.6.0-beta test build contain
a complete patched copy of the IMVU client. They include IMVU binaries,
DLLs, scripts, UI assets (`library.zip`, `ui/chrome/imvuContent.jar`) and
other IMVU files. The old copy step also took the browser profile (cookies,
cache, history) in older builds. IMVY must not redistribute those files.

## Goals

- Publish only IMVY code, patch definitions, our own assets, the patcher
  program and a hash manifest. No IMVU binaries, scripts or assets in the
  repository commit or in a published artifact.
- Apply the patches to the user's own existing IMVU Classic 554.10 install.
- Never change `%APPDATA%\IMVUClient` (the official install).
- Never copy the user's profile data (cookies, cache, history, sessions)
  into the IMVY install or an artifact.
- Keep uninstall safe: remove only files that IMVY created.

## Implemented user flow

1. The user installs official IMVU Classic 554.10 and closes it.
2. The user uninstalls an old IMVY in `%LOCALAPPDATA%\IMVY` or picks a new
   empty folder. The patcher requires a new or empty target folder.
3. The user runs `IMVY-Patcher-0.6.0-beta.exe`.
4. NSIS extracts `IMVY-Patcher.exe` to `$PLUGINSDIR` and runs it with
   `--target "$INSTDIR"`. The source defaults to
   `%APPDATA%\IMVUClient`; `--source` can override it.
5. The patcher verifies all 421 files in
   `t5de/imvu_554_10_manifest.json` by SHA-256. The manifest stores paths
   and hashes only, not IMVU contents. It includes `devicefingerprint.exe`
   and excludes `ui/profile`, `*.log`, `*.dmp`, `*.lock`, and stale backup
   archives.
6. Any missing or different file stops the patcher with exit code 1 before
   any copy. Setup shows an error (or sets error level 1 in silent mode) and
   aborts.
7. The patcher copies only the 421 manifest files to the target and checks
   each copied hash. It applies the interface, Python, checksum, binary and
   emoji patches to that copy only.
8. After patching, it checks required files, rejects
   `devicefingerprint.pyd`, and confirms that the official
   `imvu/devicefingerprint.pyo` entry and `devicefingerprint.exe` are
   unchanged from the source.
9. Any failure during copy or patch removes the incomplete target folder.
   On success it prints `IMVY_INSTALL_OK` and exits 0. Setup then writes the
   uninstaller, uninstall manifest, shortcuts and HKCU registry entries.
10. The official `%APPDATA%\IMVUClient` folder is only read, never written.

The patcher log defaults to `%TEMP%\IMVY-Patcher.log`. A copy or full patch
takes about 4 minutes on the build machine because the helper executable
starts for each decompile.

## Implemented artifact contents

`IMVY-Patcher-0.6.0-beta.exe` (local build) contains six entries:

- `$PLUGINSDIR\IMVY-Patcher.exe` — PyInstaller Python 2 single-file patcher.
  It embeds:
  - our `t5de` patch code and `scripts/imvy_patcher.py`;
  - `imvy-py3-helper.exe` — PyInstaller Python 3 helper for decompile and
    emoji steps, with our emoji assets;
  - `t5de/imvu_554_10_manifest.json` — 421 paths and SHA-256 hashes only.
- `$PLUGINSDIR\modern-wizard.bmp` — NSIS wizard image.
- `$PLUGINSDIR\nsDialogs.dll`, `$PLUGINSDIR\System.dll`,
  `$PLUGINSDIR\StartMenu.dll` — NSIS runtime plugins.
- `IMVY Uninstall.exe` — generated NSIS uninstaller.

The artifact does not contain `IMVUClient.exe`, IMVU DLL/OCX/PYD/PYO/SWF
files, `library.zip`, `imvuContent.jar`, `zero.dll`, `SceneWindow.dll`,
`devicefingerprint.exe`, `devicefingerprint.pyd` or profile data. The three
DLL files above are NSIS runtime plugins.

The old local bundled installer `IMVY-0.6.0-beta-554.10.exe` remains on the
build machine only. It must not be published.

## Device fingerprinting

Official IMVU Classic 554.10 handles fingerprinting with
`imvu/devicefingerprint.pyo`:

```python
import os, imvu.fs, subprocess

def get():
    stdout, stderr = subprocess.Popen('devicefingerprint', stdout=subprocess.PIPE).communicate()
    return stdout.strip()
```

The official install has `devicefingerprint.exe` but no
`devicefingerprint.pyd`. Therefore the old T5DE `devicefingerprint.pyd`
loader patch is not needed and was removed, along with the old
`SKIP_FINGERPRINT` checksum patch that deleted `devicefingerprint.exe`.

Implementation:

- Copy the official `devicefingerprint.exe` as part of the 421-file manifest.
- Keep `imvu/devicefingerprint.pyo` unchanged.
- Do not ship, copy or create `devicefingerprint.pyd`; reject a target that
  has one.
- Set the Start Menu shortcut working folder to the install folder, so
  `devicefingerprint` resolves to the copied official executable.
- Verify the fingerprint module entry and executable hash before success.

Tested directly: running the copied `devicefingerprint.exe` from the patched
folder returned 7189 bytes (7187 without trailing newline), with the same
constant prefix and 4-part format as the official executable; later parts
change on each run as in the official executable. The live client's call was
not observed yet.

## Build and release checks

- `scripts/install.nsi` packages only the patcher executable, NSIS runtime
  files and generated uninstaller. It runs the patcher during install and
  aborts on failure.
- `.github/workflows/release.yml` builds `imvy-py3-helper.exe` and
  `IMVY-Patcher.exe` with PyInstaller, builds the NSIS installer, and checks
  the archive listing for IMVU files and unexpected entries before upload.
  The workflow was updated but not run in CI. Do not publish without
  reviewing its output.
- `release-local/` and all `*.exe` files are ignored by Git. Keep the old
  bundled installer out of releases.
- Local checks: `docs/BUILD.md`, `docs/RELEASE_NOTES_0.6.0-beta.md`.

## Known open work

- User visual checks in the live client: login, chat, shop, emoji rendering,
  FPS and animation speed, and the live fingerprint call.
- Interactive installer wizard pages were not clicked through.
- CI release workflow test and a Windows 10/clean VM test.
- Published v0.5-stable release and git history still contain IMVU files.
  They were reported only and left unchanged per request.
