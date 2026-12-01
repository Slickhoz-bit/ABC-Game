# Bright Steps

A learning app for kindergarten and first grade: letters, phonics, number sense, and addition and subtraction. Every activity follows research on how young children learn these skills.

| Game | What it practices |
|---|---|
| **Letter Lab** | Letter names and sounds together, common letters first, b/d and p/q kept apart, finger writing |
| **Word Builder** | Building words from sounds you hear, one-letter word chains, reading words before seeing pictures |
| **Number Path** | Quick-look dice (how many dots without counting), counting on along a straight numbered path to 10 → 100 |
| **Story Math** | Story problems with counters and equations: adding, taking away, missing parts, counting on, doubles, making ten |

Every game speaks its instructions. A child moves up a step after 4 of 5 right on the first try, older steps come back for review, and wrong answers get a spoken hint that shows a strategy. There are no ads, timers, streaks or purchases. A grown-ups area (press and hold for 2 seconds) shows progress and play-together tips.

## Install on Android

1. Open the **[latest release](../../releases/latest)** on your phone or tablet.
2. Download **BrightSteps.apk** and open it.
3. If Android asks, allow your browser to install apps, then tap **Install**.

Letter sounds are human recordings from [Feed the Monster](https://github.com/curiouslearning/ftm-languagepacks) by Curious Learning (CC BY), used as recorded (silence trimmed, volume matched). The /s/ sound and the letter names are by Michelle Hall for Phoenicia ([GLEXP-Common-Audio](https://github.com/XPRIZE/GLEXP-Common-Audio), CC BY-SA 3.0); those clips, as trimmed and level-matched here, are shared under CC BY-SA 3.0. Other speech uses the phone's own text-to-speech engine. If you hear nothing, check that the media volume is up and that a text-to-speech engine is installed (Settings → Accessibility → Text-to-speech output). Speech Services by Google is the usual one.

## Narration

Instructions, stories and praise are pre-recorded with the Kokoro-82M voice model (voice `af_heart`, Apache 2.0) and stored in `web/voice/` (about 1,270 short Ogg Opus clips, 5 MB). `voice/manifest.js` maps each sentence to its clip; anything not found falls back to the phone's voice.

## Updating

On Android: **Grown-ups → App updates → Check for updates**. The app downloads the newest release from this repo and opens Android's installer (the first time, Android asks you to allow installs from Bright Steps). Progress is kept.

## How it's built

For developers: see **[HANDOVER.md](HANDOVER.md)** for architecture, build/release, audio sources and licenses, research basis, known issues and next steps.


- `web/index.html` — the whole app in one file. It also runs in a desktop browser.
- `android/` — a small Android app that shows the web app full screen and connects it to Android's text-to-speech.
- `.github/workflows/build-apk.yml` — every push to `main` builds a new APK and publishes it as a release.

Progress is saved on the device only. Every build is signed with the same key (`android/app/brightsteps.p12`), so new versions install over old ones and keep progress. The key is in this repo, which is fine for a family app but means anyone could sign an app as "Bright Steps"; move it to a GitHub secret before sharing the app widely.
