# Build

This document describes how to build the IMVY patcher installer from source.

## Requirements

- Windows.
- Python 2.7 with `requirements.txt` and PyInstaller 3.6:
  `python2.7 -m pip install -r requirements.txt pyinstaller==3.6 dis3`
- Python 3.7+ with `requirements-py3.txt` and PyInstaller:
  `python3 -m pip install -r requirements-py3.txt pyinstaller`
  (`uncompyle6>=3.9.3`). `--collect-all` is used for uncompyle6 and xdis, so
  use a current PyInstaller 6.x.
- NSIS 3 (`makensis`).
- 7-Zip to inspect the installer (optional).
- Official IMVU Classic 554.10 installed for patcher tests only (not needed
  to build the patcher installer).

No local `scripts/devicefingerprint.pyd` is needed. The patcher manifest
`t5de/imvu_554_10_manifest.json` stores 421 file paths and SHA-256 hashes
from official IMVU 554.10; it does not store IMVU file contents.

## Patch helper build

Run from the repository root (`t5de`). Build the Python 3 helper first:

```bat
python3 -m PyInstaller --noconfirm --clean --onefile --console --name imvy-py3-helper ^
  --distpath release-local\build ^
  --workpath release-local\pyinstaller-work\py3 ^
  --specpath release-local\pyinstaller-spec ^
  --paths scripts ^
  --collect-all uncompyle6 --collect-all xdis ^
  --add-data "scripts\emoji\assets;emoji/assets" ^
  scripts\imvy_py3_helper.py
```

Then build the Python 2 patcher with the helper embedded:

```bat
python2.7 -m PyInstaller --noconfirm --clean --onefile --console --name IMVY-Patcher ^
  --distpath release-local\build ^
  --workpath release-local\pyinstaller-work\py2 ^
  --specpath release-local\pyinstaller-spec ^
  --paths . ^
  --add-data "t5de\imvu_554_10_manifest.json;t5de" ^
  --add-binary "release-local\build\imvy-py3-helper.exe;." ^
  scripts\imvy_patcher.py
```

PowerShell uses backtick line continuation instead of `^`. The `;` in
`--add-data` and `--add-binary` separates source and destination for Windows.

Note: `pyinstaller==3.6` on Python 2.7 needs `dis3` (installed above) and
does not support `--collect-all`; the helper is built with Python 3
PyInstaller instead. The patcher's manifest is added as data and the helper
as a binary at the archive root.

## Installer build

Set the environment variables and run NSIS from the `scripts` folder:

```bat
set IMVU_VERSION=554.10
set IMVY_VERSION=0.6.0-beta
set APP_VERSION=0.6.0-beta-554.10
set OUTFILE_NAME=IMVY-Patcher-0.6.0-beta.exe
set IMVY_PATCHER=%CD%\release-local\build\IMVY-Patcher.exe

cd scripts
makensis install.nsi
cd ..
```

`IMVY_PATCHER` must be a full Windows path with backslashes. Forward-slash
paths failed locally with `File ... no files found`. The output is
`IMVY-Patcher-0.6.0-beta.exe` in the repository root.

The previous local bundled build flow (`python2.7 -m t5de --patch` and
`scripts/apply_emoji.py`, then `makensis install.nsi` without the new
variables) is still available for local testing only. It produces
`IMVY-0.6.0-beta-554.10.exe`, which contains IMVU client files. Keep it
local and do not publish or share it.

## What the patcher does

- Reads `t5de/imvu_554_10_manifest.json` (421 official IMVU 554.10 files).
- Checks every manifest file in `%APPDATA%\IMVUClient` (or `--source`) by
  SHA-256 and stops on any missing or different file.
- Requires a new or empty target folder (default `%LOCALAPPDATA%\IMVY`).
- Copies only the 421 manifest files and verifies each copy.
- Applies InterfacePatcher, PythonPatcher, ChecksumPatcher, BinaryPatcher and
  the Python 3 emoji step to the target only.
- Creates an empty `ui/profile` folder in the target. No profile files are
  copied. The client needs this folder to write its own `cert8.db` and other
  profile files at startup.
- Keeps the official `imvu/devicefingerprint.pyo` and
  `devicefingerprint.exe` unchanged and rejects `devicefingerprint.pyd`.
- Removes the target folder on any failure.

## Verification

```bat
release-local\build\IMVY-Patcher.exe --source "%APPDATA%\IMVUClient" --verify-only
7z l IMVY-Patcher-0.6.0-beta.exe
sha256sum IMVY-Patcher-0.6.0-beta.exe
```

The verify-only run must print `VERIFIED: IMVU Classic 554.10 (421 files
match)` and exit 0. The archive listing should have 6 entries and no IMVU
client files (only `$PLUGINSDIR\modern-wizard.bmp`, the three NSIS plugin
DLLs, `$PLUGINSDIR\IMVY-Patcher.exe`, and `IMVY Uninstall.exe`). The build
log must show `PATCHING: zero.dll (FRAME_PERIOD)` when applying the patcher,
and emoji must print `DONE`. The patcher log must show
`PROFILE: created empty ui/profile folder`. The patched target must have an
empty `ui/profile` folder before the first client start, and the client must
open its main window without the `IMVU Error` dialog.

## Notes

- A full patch takes about 4 minutes on the build machine.
- The installer is unsigned; Windows SmartScreen may warn.
- Builds are not claimed to be reproducible.
- Some Twemoji filenames on jsDelivr return 404; the picker falls back.
- The old local bundled installer and the published v0.5-stable release
  contain IMVU files. Do not publish the old bundled build.
