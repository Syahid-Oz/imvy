# Privacy

This document describes what IMVY does and does not do with data. It separates
IMVY's own behaviour from the behaviour of the original IMVU client.

## Summary

- IMVY is an unofficial modification of the IMVU Classic client.
- IMVY does not add its own telemetry, analytics, or crash reporting.
- IMVY reduces selected IMVU analytics and disables the bugzilla crash
  traceback/log upload. It does not block crash session events: the client
  still sends `session_crash` and similar events to IMVU's log server. Some
  IMVU telemetry remains.
- IMVY still uses the original IMVU client and IMVU's services. IMVU's own
  network activity, account handling, and service behaviour are not removed
  except where a patch explicitly changes them.
- IMVY shares some data and log directories with the original IMVU
  installation. See the section below.

## What IMVY changes

IMVY applies patches to a copy of the IMVU client. The telemetry-related
patches:

- Disable pre-auth connection close recording.
- Disable product edit mode save exception recording.
- Disable "send logs" handling.
- Disable account mode-open recording.
- Clear the room ID sent in one account report.
- Disable bugzilla submission.
- Disable send-logs-on-login.
- Disable SendIMVULogs send and send_internal.
- Clear log records.
- Disable home mode FP edge URL loading.
- Gate fact reporting so creator-mode facts are not recorded unless the user
  is a creator.
- Block 14 clearly UI/usage fact names plus `Chat <mode> 60s` facts in
  `shouldRecordFact`, while `recordFact` and `recordFactOnlyOnce` keep working
  for login, address-space, security, fraud and unclear facts.

IMVY keeps device fingerprinting as in the official IMVU Classic 554.10
client:

- Official 554.10 `imvu/devicefingerprint.pyo` runs the official
  `devicefingerprint.exe` with `subprocess.Popen('devicefingerprint',
  stdout=subprocess.PIPE)` and returns its output.
- The official 554.10 install has `devicefingerprint.exe` but no
  `devicefingerprint.pyd`.
- The patcher copies the official `devicefingerprint.exe` from the user's
  own install and leaves `imvu/devicefingerprint.pyo` unchanged.
- IMVY does not ship, copy or need `devicefingerprint.pyd`. It removed the
  old T5DE `devicefingerprint.pyd` loader patch (TELEMETRY_10) and the old
  `SKIP_FINGERPRINT` patch that deleted `devicefingerprint.exe`.
- The patcher rejects a target folder that contains
  `devicefingerprint.pyd`, and verifies that the fingerprint module entry and
  `devicefingerprint.exe` hash are unchanged from the official source.
- Because the user's own official module and executable are used unchanged,
  fingerprinting behaves as in the official client. A direct test of the
  copied executable returned the same fingerprint format and constant prefix
  as the official executable (7189 bytes with trailing newline). The live
  client's call was not observed yet.

IMVY removes "Shop Together" upsell ads and IMVU tracking-related client ads
(`showClientAds`, `showRoomLoadingAds` return False).

IMVY does not add any new network endpoints beyond those already used by IMVU
and the emoji feature described below.

## External services contacted

- IMVU: The legacy local bundled build flow downloads the official IMVU
  installer from
  `https://static-akm.imvu.com/imvufiles/installers/InstallIMVU_<version>.exe`
  and checks the latest version at `https://www.imvu.com/download.php` during
  the build/patch process. The patcher installer does not download IMVU; it
  reads the official IMVU 554.10 folder already on the user's machine. At
  runtime, the patched client connects to IMVU's normal services as the
  original client does.
- jsDelivr: emoji images (Twemoji) are loaded from jsDelivr on first use and
  then cached locally. Chat with new emoji needs internet access the first
  time.
- GitHub: the installer and source are hosted on GitHub. IMVY itself does not
  contact GitHub at runtime.

## Local data and folders

- The patcher reads `%APPDATA%\IMVUClient`, verifies 421 files by SHA-256,
  and copies only those verified files to `%LOCALAPPDATA%\IMVY`. It patches
  only that copy. It does not write or change the official
  `%APPDATA%\IMVUClient` folder.
- The copy excludes `ui/profile` contents (cookies, cache, history), logs,
  crash dumps, lock files and stale backup archives. Only the 421 files
  listed in the hash manifest are copied. The patcher creates an empty
  `ui/profile` folder in `%LOCALAPPDATA%\IMVY`; the IMVY client writes its
  own profile files there at runtime. This is a separate folder from the
  official client's `ui/profile`.
- Both the IMVY client and the official IMVU client share the same user data
  and log folder: `%APPDATA%\IMVU`.
- Emoji images are cached locally after the first download.
- The patcher writes a progress log to `%TEMP%\IMVY-Patcher.log`. It lists
  file paths and patch steps; it does not write IMVU file contents.
- The old local bundled test build copied the client into a local
  `IMVUClient` folder and packaged it as `IMVY-0.6.0-beta-554.10.exe`. That
  installer is local only and contains IMVU files; it is not for publication.
- Audit note: the published `v0.5-stable` release asset contains bundled
  IMVU files and browser profile data (`cookies.sqlite`, `key3.db`,
  `places.sqlite`, cache). It was reported only and was not changed or
  deleted. See `docs/RELEASE_NOTES_0.6.0-beta.md`.

## Logs

- IMVU client logs are written to `%APPDATA%\IMVU` as in the original client.
- IMVY's telemetry patches reduce what is recorded and sent, but IMVU's own
  logging is not fully removed.
- The patcher prints progress to the console and to
  `%TEMP%\IMVY-Patcher.log`. It does not write a separate telemetry log.

## What IMVY does not do

- IMVY does not add its own analytics or tracking.
- IMVY does not send traceback/log crash uploads through bugzilla (that
  path is patched out). It still sends crash session events (`session_crash`)
  to IMVU, as the official client does.
- IMVY does not add its own fingerprinting; it uses the original IMVU 554.10
  module and executable unchanged (see above).
- IMVY does not run a background service or persist itself beyond the normal
  IMVU client and the installer shortcuts.

## Shared directories note

IMVY intentionally shares `%APPDATA%\IMVU` with the official IMVU client so
that accounts, settings, and cache work in both. This means data created by
one client is visible to the other. If you want to remove IMVY-specific state,
uninstall IMVY and delete `%LOCALAPPDATA%\IMVY`. Shared IMVU data in
`%APPDATA%\IMVU` is also used by the official client; delete it only if you
also want to remove official IMVU data.

## Limits of this statement

These statements are based on source code inspection, built-file checks and
direct executable tests in 0.6.0-beta. Live client checks (login, chat, shop,
emoji, FPS, animation speed and the live fingerprint call) are still pending
user testing. Runtime network traffic was not captured. They are not a formal
security audit. IMVY modifies a third-party client; the original IMVU client
and its services may still collect data according to IMVU's own policies.
