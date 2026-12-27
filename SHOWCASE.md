# IMVY Showcase

A modified IMVU Classic client that unlocks useful features.

<p align="center">
  <img src="t5de/assets/Banner.png" alt="IMVY banner" />
</p>

## What changed in IMVY

- Unlocked photo mode in the shop (including `*hiressnap` and `*hiresnobg`)
- New room list filters: "Non-Empty" and "1 Person"
- Reduced IMVU tracking: device fingerprinting kept as in the official IMVU
  Classic 554.10 client; crash report upload disabled; crash session events
  filtered in the patched code; other telemetry is still sent. Crash logs are
  saved locally.
- Removed "Shop Together" upsell ads
- Modern emoji in chat (Twemoji pictures, emoji picker, text shortcuts)
- Smoother 60 FPS gameplay (frame-rate patch; actual FPS not yet measured)
- Installs to its own folder and leaves your official IMVU untouched

## Screenshots

<p align="center">
  <img src="t5de/assets/ChatEmoji.gif" alt="Chat with emoji" />
</p>

<p align="center">
  <img src="t5de/assets/EmojiPicker.gif" alt="Emoji picker" />
</p>

<p align="center">
  <img src="t5de/assets/FPS.gif" alt="60 FPS" />
</p>

<p align="center">
  <img src="t5de/assets/PhotoMode.gif" alt="Photo mode" />
</p>

## Changes from the original README text

- "Removed IMVU tracking: no device fingerprinting, no crash reports" was
  updated to reflect the current client: device fingerprinting is kept as in
  the official client, crash report upload is disabled, crash session events
  are filtered in the patched code, and other telemetry is still sent.
- "Smoother 60 FPS gameplay" now notes that the frame-rate patch is applied
  but actual FPS has not yet been measured.
- Image paths use the tracked files under `t5de/assets/` with their exact
  filename case.
