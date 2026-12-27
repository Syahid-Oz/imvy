# Dependencies and Licences

## Patcher build (Python 2.7)

| Package | Version | Purpose | Licence | Required |
|---|---|---|---|---|
| PyInstaller | 3.6 | Builds `IMVY-Patcher.exe` | GPL-2.0 with bootloader exception (see package) | Build time |
| dis3 | 0.1.3 | PyInstaller 3.6 dependency on Python 2.7 | MIT (see package) | Build time |
| altgraph, pefile, pywin32-ctypes | as installed | PyInstaller 3.6 dependencies | see packages | Build time |
| autogui | 0.1.8 | Automates the legacy IMVU installer UI during local bundled build | see package | Legacy build only |
| requests | 2.27.1 | Downloads IMVU installer and version page for legacy build | Apache-2.0 | Legacy build only |
| typing | 3.10.0.0 | Type hints backport for Python 2.7 | PSF | Legacy build only |
| python-dotenv | 0.18.0 | Loads environment variables | BSD-3 | Legacy build only |
| beautifulsoup4 | 4.9.3 | Parses IMVU version page for legacy build | MIT | Legacy build only |

## Helper build (Python 3)

| Package | Version | Purpose | Licence | Required |
|---|---|---|---|---|
| uncompyle6 | >=3.9.3 | Decompiles IMVU Python files for diff/patch | GPL-3.0 | Build time |
| xdis | as installed | uncompyle6 dependency | MIT (see package) | Build time |
| PyInstaller | current 6.x | Builds `imvy-py3-helper.exe` | GPL-2.0 with bootloader exception (see package) | Build time |

The helper and patcher executables include Python runtimes and the packages
above; the helper embeds our emoji assets.

## Installer runtime

| Component | Purpose | Licence | Required |
|---|---|---|---|
| NSIS 3 runtime, plugins (`nsDialogs.dll`, `System.dll`, `StartMenu.dll`) and wizard image | Patcher installer/uninstaller runtime | zlib/libpng and plugin licences (see NSIS) | Runtime |

The patcher installer contains no IMVU files. The legacy local bundled
installer contains IMVU files and must not be published.

## Third-party code

- IMVU client: proprietary, owned by IMVU. IMVY patches a copy of the user's
  own official IMVU Classic 554.10 install and does not redistribute it. The
  legacy local bundled build downloads it from IMVU at build time and is for
  local testing only.
- Twemoji: emoji images loaded at runtime from jsDelivr. MIT licence.
- IMVU-TOOLKIT by JSukar: emoji patch code. MIT licence. See
  `scripts/emoji/LICENSE`.
- T5DE by dhkatz: base project. MPL-2.0.

## Project licence

IMVY keeps the MPL-2.0 `LICENSE` from T5DE, including existing copyright
notices. Third-party components keep their own licences. The emoji code is
MIT. The project is not covered by a single licence.
