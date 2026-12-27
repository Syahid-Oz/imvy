# Decisions

This file records design decisions that affect IMVY behaviour.

## `*use <id>` and the creator-mode patch

- Date: 2026-12-26
- Status: Superseded for the 0.6.0-beta release by the release-scope section
  below. The code remains on branch `imvy-future`.

### Context

IMVY 0.5-stable removed the AccountPatch `ENABLE_CREATOR` unlock. That unlock
is the original T5DE patch that made `isCreator()` return `True`. Removing it
also removed `*use <id>` for arbitrary products, which users reported as a
regression.

### Options

1. Narrow `*use`-only patch.
   Patch only the `*use` command path and leave `isCreator()` unchanged.
   Rejected: arbitrary-product use is gated by creator status in several
   client-side checks, so a narrow client-only patch is not feasible and is
   likely to break on other use paths.
2. Full creator-mode patch.
   Restore the original T5DE `ENABLE_CREATOR` patch in AccountPatch:
   `isCreator()` returns `True`, and the original implementation is kept as
   `chkCreator()`. Accepted.
3. Drop the `*use <id>` request.
   Rejected: the full creator-mode patch is small, reversible, and matches
   the original T5DE behaviour.

### Decision

Use the full creator-mode patch for `*use <id>`. Do not use a narrow
`*use`-only patch. Do not drop the request.

### Consequences

- `isCreator()` returns `True` for every account in IMVY. Creator-mode UI and
  other client-side creator checks are enabled.
- `chkCreator()` keeps the original check, so code that needs the real
  account status can call it.
- `TelemetryPatch` TELEMETRY_13 gates creator-mode facts on `chkCreator()`,
  so telemetry recording keeps using the real creator status.
- The patch is client-side only. IMVU servers can still reject actions that
  need real creator entitlements, including `*use` for some products.
- Runtime confirmation of `*use <id>` was not done because no GUI test was
  performed. Installer and patch output were checked only.
- Account restrictions or termination are still possible, as with any
  modified client.

### Implementation

- `t5de/patches/python/AccountPatch.py`: `ENABLE_CREATOR` patch.
- Branch `restore-enable-creator`, commit `be22473`; merged into
  `imvy-future` in commit `401c34c`.
- Installer `IMVY-0.5-stable-554.10.exe` rebuilt after the merge.

## `devicefingerprint.pyd`: restored or removed

- Date: 2026-12-26
- Status: Superseded on 2026-12-27 by "Official 554.10 fingerprinting and no
  bundled IMVU files" below.

### Context

The original IMVY 0.5-stable goal removed device fingerprinting by deleting
`devicefingerprint.pyd` and its loader patch. A later request asked to restore
`devicefingerprint.pyd` and its loader exactly as in the original client.

### Decision

Keep `devicefingerprint.pyd` restored. The later explicit request overrides
the earlier removal goal.

### Consequences

- `scripts/devicefingerprint.pyd` is kept (SHA-256
  `e85ba4beed4ea688e8429791783bd53809251d533af754f85cfbf5801986bf4b`), and
  the build copies it into the patched client folder.
- `TelemetryPatch` TELEMETRY_10 restores the loader in
  `imvu/devicefingerprint.py` as in original T5DE.
- `devicefingerprint.exe` is still excluded from the client copy and removed
  by the checksum patcher.
- The file is put only in the patched IMVY client folder, not in
  `%APPDATA%\IMVUClient`.
- Runtime behaviour of fingerprinting after the restore was not tested.
- README, PRIVACY.md and SECURITY.md were updated to match this decision.

### Implementation

- `t5de/scripts/devicefingerprint.pyd`, `t5de/Client.py` copy step,
  `TelemetryPatch.py` TELEMETRY_10.
- Branch `reduce-tracking-crash-reports`, commit `fd8bcc4`; merged into
  `imvy-future` in commit `401c34c`.

## Official 554.10 fingerprinting and no bundled IMVU files

- Date: 2026-12-27
- Status: Accepted and implemented for the local 0.6.0-beta patcher build.

### Context

The patcher must not ship IMVU binaries, scripts or assets, including
`devicefingerprint.pyd`. The official IMVU Classic 554.10 install on the test
machine has `devicefingerprint.exe` but no `devicefingerprint.pyd`. Decompiling
the official `imvu/devicefingerprint.pyo` shows:

```python
import os, imvu.fs, subprocess

def get():
    stdout, stderr = subprocess.Popen('devicefingerprint', stdout=subprocess.PIPE).communicate()
    return stdout.strip()
```

The old T5DE fingerprint patch (TELEMETRY_10) rewrote this module to load
`devicefingerprint.pyd`, and `SKIP_FINGERPRINT` deleted `devicefingerprint.exe`.
Both are incompatible with the official 554.10 flow and with the no-IMVU-file
rule.

### Decision

- Keep the official `imvu/devicefingerprint.pyo` module unchanged.
- Copy the user's official `devicefingerprint.exe` as part of the 421-file
  manifest and keep it unchanged in the patched copy.
- Remove TELEMETRY_10 and `SKIP_FINGERPRINT`.
- Do not ship, copy or use `devicefingerprint.pyd`; reject a target that
  contains one.
- Set the IMVY shortcut working folder to the install folder, so the official
  `subprocess.Popen('devicefingerprint', ...)` call resolves to the copied
  official executable.
- Verify the official module entry and executable hash before reporting
  success.

### Consequences

- Fingerprinting uses the same official module and executable as the official
  client, taken from the user's own install. No IMVU file is shipped in the
  patcher artifact.
- `scripts/devicefingerprint.pyd` is no longer needed, copied or used. The old
  local copy can stay untracked/ignored on the build machine only.
- The patcher requires the official IMVU install to contain
  `devicefingerprint.exe` (part of the 421-file manifest). Any other build
  stops at hash verification.
- Direct test: running copied `devicefingerprint.exe` from the patched folder
  returned 7189 bytes (7187 without trailing newline) with the same constant
  prefix and 4-part format as the official executable; later parts change on
  each run. The live client call was not observed yet.

### Implementation

- `t5de/imvu_554_10_manifest.json` (421 files, includes
  `devicefingerprint.exe`).
- `scripts/imvy_patcher.py`: verifies official module entry and exe hash,
  rejects `.pyd`.
- `t5de/patches/python/TelemetryPatch.py`: TELEMETRY_10 removed.
- `t5de/patches/checksum/SkipChecksumPatch.py`: `SKIP_FINGERPRINT` removed.
- `t5de/patchers/ChecksumPatcher.py`: no longer deletes
  `devicefingerprint.exe`.
- `scripts/install.nsi`: shortcut working folder is the install folder.

## 0.6.0-beta release scope

- Date: 2026-12-26 (updated 2026-12-27)

### Decision

The 0.6.0-beta release does not include `*use` or AP unlocks. The
`ENABLE_CREATOR` patch was removed again from `AccountPatch`, and
`TelemetryPatch` TELEMETRY_13 gates on `isCreator()` instead of
`chkCreator()`. The creator-mode work stays on `imvy-future` for a later
decision; it is not part of this release branch.

### No IMVU files in commits or published artifacts

- `scripts/devicefingerprint.pyd` is an IMVU binary. It was removed from Git
  (`git rm --cached`) and from `.gitignore` exceptions. The ignored local copy
  in `scripts/` is not used by the patcher build.
- Implemented the patcher design in `docs/PATCHER_DESIGN.md` for the local
  0.6.0-beta build. The new `IMVY-Patcher-0.6.0-beta.exe` contains only our
  code, patcher/helper executables, our assets, the 421-file hash manifest and
  NSIS runtime files. It contains no IMVU files.
- The old local bundled installer `IMVY-0.6.0-beta-554.10.exe` still contains
  IMVU client files. It is kept local only and is not published.
- The client copy step skips `ui/profile` contents (cookies, cache,
  history), logs, crash dumps, lock files and stale backup archives. The
  patcher then creates an empty `ui/profile` folder in the target so the
  client can write its own profile files at runtime.
- The Git history still contains the old `scripts/devicefingerprint.pyd`
  blob. Per the request, history was not rewritten.

## Published release and git history audit

- Date: 2026-12-27
- Status: Reported only; no release, tag or history was deleted or changed.

### Findings

- `gh release list -R Syahid-Oz/imvy` shows one release: `v0.5-stable`
  ("IMVY 0.5 Public Beta", published 2026-12-24).
- Its asset `IMVY-0.5-stable-554.10.exe` is 132,384,872 bytes, SHA-256
  `6ac47580c56af435885b17e8cad1514ff1efe08f39d04c2bc45a77c657135656`,
  and has 702 archive entries. It contains IMVU client binaries
  (`IMVUClient.exe`, `library.zip`, `zero.dll`, `SceneWindow.dll`), DLL/OCX/
  PYD files and stale emoji backups, plus `ui/profile` browser data including
  `cookies.sqlite`, `key3.db`, `places.sqlite`, cache and journals.
- Git history contains `scripts/devicefingerprint.pyd` (68,096 bytes,
  SHA-256 `e85ba4beed4ea688e8429791783bd53809251d533af754f85cfbf5801986bf4b`,
  blob `6183d21b9ec0271df58383d08b3eabc9b0cd536c`): added in `00bee1d`,
  removed in `49cd8c0`, re-added in `fd8bcc4`, removed in `ca61b58`.
- No other IMVU files were found in git history. The largest blobs are IMVY's
  own GIF assets.

### Action

Report only, per request. Nothing was deleted, rewritten, pushed or published.
