# IMVY

[![Download v0.6.0-beta](https://img.shields.io/badge/Download-v0.6.0--beta-2ea44f?style=for-the-badge)](https://github.com/Syahid-Oz/imvy/releases/tag/v0.6.0-beta)

See [SHOWCASE.md](SHOWCASE.md) for screenshots and the feature list.

## Banner

![Banner](t5de/assets/Banner.png)

## Chat with emoji

![Chat with emoji](t5de/assets/ChatEmoji.gif)

## Emoji picker

![Emoji picker](t5de/assets/EmojiPicker.gif)

## 60 FPS

![60 FPS](t5de/assets/FPS.gif)

## Photo mode

![Photo mode](t5de/assets/PhotoMode.gif)

IMVY is an independent, open-source patch set for IMVU Classic 554.10 on
Windows. It adds usability, performance and chat features. IMVY is not
affiliated with or endorsed by IMVU.

**Important:** using a modified client may break IMVU's Terms of Service and
put your account at risk. Account restrictions or termination are possible.
Use IMVY at your own risk.

IMVY 0.6.0-beta is published as a GitHub pre-release. The patcher installer
`IMVY-Patcher-0.6.0-beta.exe` (SHA-256:
`434032f8c492ace09e36c6cdeb3d14625d130b469851b9da49058b3046f22c10`)
was tested locally on the build machine. The older local bundled installer
`IMVY-0.6.0-beta-554.10.exe` stays local only and must not be published; it
contains IMVU client files.

## Features

- Reduces selected analytics. It removes the `client.first_launch` counter
  request and blocks selected UI/usage analytics facts. The bugzilla crash
  traceback/log upload is disabled. Crash session events are filtered in the
  patched code, but this is not proven on the network. Other telemetry is
  still sent, as in the official client, so this is not "no tracking".
  Crash logs are saved locally.
- Device fingerprinting works as in the official IMVU Classic 554.10 client.
  The patcher keeps the official `imvu/devicefingerprint.pyo` module and the
  official `devicefingerprint.exe` from your IMVU install unchanged. IMVY
  does not ship, copy or need `devicefingerprint.pyd`. The official module
  starts `devicefingerprint` from the install folder, and the IMVY shortcut
  uses the install folder as its working folder. A direct test of the copied
  `devicefingerprint.exe` returned the same fingerprint format and constant
  prefix as the official executable (7189 bytes with trailing newline). The
  live client call is still for user visual checks.
- Patcher verifies your official IMVU 554.10 by SHA-256 hashes of 421 files
  before it copies or patches anything. On any missing or different file or
  failed patch it stops and removes the incomplete target. It patches only a
  new copy in `%LOCALAPPDATA%\IMVY`; the official `%APPDATA%\IMVUClient`
  folder is never written.
- The patcher installer contains only IMVY code and assets, our executable
  patcher and helper, the 421-file hash manifest and NSIS runtime files. It
  contains no IMVU binaries, scripts, UI assets, `.pyd` files or profile data.
- The patcher creates an empty `ui/profile` folder in the IMVY install folder
  and copies no profile data into it. The client writes its own profile files
  there at runtime.
- Unlocked photo mode in the shop (including `*hiressnap` and `*hiresnobg`)
- New room list filters: "Non-Empty" and "1 Person"
- Removed "Shop Together" upsell ads
- Modern emoji in chat (Twemoji pictures, emoji picker, text shortcuts)
- Mute and Boot buttons always shown in the avatar safety dialog
- Frame-rate patch for smoother gameplay (actual FPS not yet measured)
- No `*use` command unlock and no AP unlock patches are included in
  0.6.0-beta
- Installs to its own folder and leaves your official IMVU untouched

## Requirements

- Windows 10 or Windows 11 (64-bit recommended).
- An IMVU account.
- Official IMVU Classic 554.10 installed in `%APPDATA%\IMVUClient`
  (required for the patcher). The old local bundled installer is for local
  testing only.
- An empty or new install folder. Uninstall an old IMVY 0.5 install in
  `%LOCALAPPDATA%\IMVY` first, or choose a different folder in setup.
- Internet access for the first emoji image download.
- About 300 MB free disk space.

## Installation

### Patcher install (local test build, not published)

1. Install and sign in to official IMVU Classic 554.10 once.
2. Close official IMVU and IMVY.
3. If IMVY 0.5 is installed in `%LOCALAPPDATA%\IMVY`, uninstall it first or
   choose a new empty folder in setup. The patcher stops if the target folder
   is not empty.
4. Run `IMVY-Patcher-0.6.0-beta.exe` from this machine. Do not share it until
   a release is published.
5. Setup verifies the official folder (default `%APPDATA%\IMVUClient`) by
   file hashes, copies 421 verified files to `%LOCALAPPDATA%\IMVY`, applies
   IMVY patches to that copy and leaves the official folder unchanged. The
   copy skips `ui/profile` contents (cookies, cache, history), logs, crash
   dumps, lock files and stale backup archives. Setup creates an empty
   `ui/profile` folder in the target so the client can create its own profile
   files there.
6. Start Menu gets an `IMVY` shortcut and an uninstaller, and HKCU registry
   entries are written. The shortcut working folder is the install folder.
7. Setup stops with an error and removes the incomplete target if the IMVU
   files do not match 554.10 or a patch fails. The patcher log is
   `%TEMP%\IMVY-Patcher.log`. You do not need Python to run setup.

### Legacy local bundled installer (not for publication)

`IMVY-0.6.0-beta-554.10.exe` is the previous local test installer. It
contains a bundled copy of the IMVU client and must stay on this machine. Do
not share or publish it.

## Uninstall

1. Close IMVY.
2. Open the Start Menu and run "IMVY Uninstall", or use Windows Settings >
   Apps > Installed apps > IMVY > Uninstall.
3. The uninstaller removes the files it added in the install folder, its
   shortcuts and its HKCU registry entries.
4. Shared data in `%APPDATA%\IMVU` is also used by official IMVU. Delete it
   only if you also want to remove official IMVU data.

## Build from source

See `docs/BUILD.md`. Short version for the patcher build:

```bat
python2.7 -m pip install -r requirements.txt pyinstaller==3.6 dis3
python3 -m pip install -r requirements-py3.txt pyinstaller

python3 -m PyInstaller --noconfirm --clean --onefile --console --name imvy-py3-helper ^
  --distpath release-local\build --workpath release-local\pyinstaller-work\py3 ^
  --specpath release-local\pyinstaller-spec --paths scripts ^
  --collect-all uncompyle6 --collect-all xdis ^
  --add-data "scripts\emoji\assets;emoji/assets" scripts\imvy_py3_helper.py

python2.7 -m PyInstaller --noconfirm --clean --onefile --console --name IMVY-Patcher ^
  --distpath release-local\build --workpath release-local\pyinstaller-work\py2 ^
  --specpath release-local\pyinstaller-spec --paths . ^
  --add-data "t5de\imvu_554_10_manifest.json;t5de" ^
  --add-binary "release-local\build\imvy-py3-helper.exe;." scripts\imvy_patcher.py

set IMVU_VERSION=554.10
set IMVY_VERSION=0.6.0-beta
set APP_VERSION=0.6.0-beta-554.10
set OUTFILE_NAME=IMVY-Patcher-0.6.0-beta.exe
set IMVY_PATCHER=%CD%\release-local\build\IMVY-Patcher.exe
cd scripts
makensis install.nsi
cd ..
```

No local `scripts/devicefingerprint.pyd` is needed. The old local bundled
build flow (`python2.7 -m t5de --patch` and the emoji step) still exists for
local testing only; it produces an installer with IMVU files that must not be
published.

## Privacy overview

IMVY does not add its own telemetry or analytics. It reduces selected IMVU
analytics and disables the bugzilla crash traceback/log upload. It does not
block crash session events or all telemetry; the client still sends
`session_crash` notifications to IMVU. Device fingerprinting is kept as in
the official IMVU
554.10 client: the official module and `devicefingerprint.exe` are copied
from the user's own IMVU install and left unchanged. IMVY shares
`%APPDATA%\IMVU` with the official IMVU client. Full details:
`docs/PRIVACY.md`.

## Security overview

IMVY is unsigned. Windows SmartScreen may warn on run. No formal third-party
security audit has been performed. Vulnerabilities can be reported per
`SECURITY.md`.

## Known limitations

- First launch, login and the home screen were checked on the build machine:
  the installed client opened `Home - IMVU` and wrote its own profile files.
  Chat, shop, emoji rendering, frame rate and animation speed were not yet
  checked in the running client for 0.6.0-beta. These visual checks need the
  user.
- Device fingerprinting was tested by running the copied
  `devicefingerprint.exe` from the patched folder, not yet inside the live
  client.
- A full patch took about 4 minutes 19 seconds on the build machine because
  the helper starts for each decompile.
- Interactive installer wizard pages were not clicked through; silent install
  and uninstall were tested.
- New emoji need internet access the first time.
- Some Twemoji filenames on jsDelivr return 404; the picker falls back.
- The chat input box shows an emoji code (for example `01F60A`) while typing;
  the emoji image appears after sending.
- IMVY is not signed; SmartScreen may warn.
- This patcher build is not published. The old local bundled test installer
  contains IMVU files and is not for publication.
- Audit finding: the published v0.5-stable release asset contained bundled
  IMVU files and browser profile data under `ui/profile`. On 2026-12-27 the
  owner approved removal. The asset was deleted from the GitHub release and
  the release notes now show a warning. A local copy of the deleted asset is
  kept in `release-local/`. See `docs/RELEASE_NOTES_0.6.0-beta.md`.
- Only the latest release is supported.

## IMVU compatibility

IMVY targets IMVU Classic 554.10 only. Other versions are not supported. The
patcher checks 421 file hashes and stops on any mismatch.

## Credits

- IMVY is based on T5DE by dhkatz and contributors:
  https://github.com/dhkatz/t5de
- Emoji fix by JSukar (IMVU-TOOLKIT, MIT license):
  https://github.com/JSukar/IMVU-TOOLKIT

## Licence

This project keeps the MPL-2.0 `LICENSE` from T5DE, including existing
copyright notices. The emoji code from IMVU-TOOLKIT is used under its MIT
license (see `scripts/emoji/LICENSE`). Third-party components keep their own
licences. See `docs/DEPENDENCIES.md`.
