# Bright Steps: handover

Bright Steps is a learning app for kindergarten and first grade: letters, phonics, number sense, and addition and subtraction. It ships as an Android APK, built automatically on every push to `main`. This document covers what's built, how it works, how to build and release it, where every sound came from, why it was designed this way, and what's left to do.

Status as of build 16 (30 Nov 2026): all five games, recorded letter sounds and names, pre-recorded narration, printable worksheets and in-app updates are working. The parent tested build 16 on a phone and reported that it "sounds and looks great".

---

## 1. What the app does

| Area | What's in it |
|---|---|
| **Letter Lab** | Letter name and sound taught together, in 6 groups (`s a t p` / `i n m d` / `g o c k` / `e u r h` / `b f l j` / `v w x y z q`). Common letters come first; b/d and p/q are in different groups. Pick-the-letter by sound or by name, finger writing with a stroke-order demo (green start dot), and a faint guide on the first two tries. |
| **Word Builder** | Short-vowel CVC words (a, i, o, u, e, then mixed). Three task types: build the word you hear in sound boxes, change one letter (cat → hat), and read a word then pick its picture. The picture stays hidden until the word is decoded. |
| **Sound Teams** | Letter teams and patterns in phonics order: ck → sh/ch/th → blends at the start → blends at the end → magic e (with cap→cape contrast; the child places the silent e) → vowel teams ee/oa/ai. Teams fill one sound box; each blend letter gets its own box. Tasks: meet the team, which-letters-make-this-sound (practice only, not counted for leveling), build the word from its spoken name only, read and pick the picture (wrong choices look like the word: goat/boat). Words are written as sound units in `TL` (e.g. `sh.i.p`, `c.a~.k+e`). Long vowels and oa/ai use the letter-name recordings. |
| **Number Path** | Straight numbered path (to 10, 20, 30, 50, 100). Quick-look dice (subitizing), then the child taps squares while counting on from their own square. From the path to 20, "Where will you land?" comes before counting. On phones it shows 10 squares at a time. |
| **Story Math** | Spoken story problems with ten-frames and the equation shown together: add to 5, take away, missing part (subtraction as "how many are hiding?"), counting on to 10, missing part to 10, doubles and make-ten to 20. Hints show a strategy (count all, count on, make ten). |
| **Across the app** | 6-turn rounds with a natural stopping point. Level-up after 4 of 5 right on the first try (3 in a row on arrival). About 1 in 4 turns reviews an earlier step; missed items come back about 3 turns in 10 until right. After two misses in a row, the next item is easier. Effort/strategy praise. No ads, timers, streaks or purchases. |
| **Grown-ups area** | Behind a times-table question. Holds: progress per game, "extra practice on" list, play-together tips, phone-voice picker, **Printable activities** (8 worksheet types, level-matched, with answer keys, printed through Android print / Save as PDF), **Record letter sounds** (a parent's recording overrides any letter), **App updates**, and reset. |

The research behind these choices is in section 8.

---

## 1b. Two apps in one (build 20)
The start screen offers **Bright Steps K** (yellow) and **Bright Steps 1** (blue). The editions are configured in `ED` near the top of the script.

| Edition | Games | Steps used |
|---|---|---|
| K | Letter Lab, Word Builder, Number Path, Story Math | Number Path 1–4 (to 30); Story Math 1–5 (to 10) |
| 1 | Word Builder (review), Number Path, Story Math, Sound Teams | Number Path 3–6 (20 to 100); Story Math 4–6 (counting on, missing parts, doubles and make ten) |

- **Separate progress:** K uses `bright-steps-v1`, so pre-split progress lives there; Grade 1 uses `bright-steps-g1-v1`.
- **Levels stay in range:** `edMin` and `edMax` keep each game inside its grade's steps.
- **Navigation:** "Change app" and the Back button return to the start screen.
- **Principle:** the app encourages reading with a parent or sibling and never replaces it. The start screen says so, and new reading features should invite a grown-up in.

## 1c. Child profiles (build 21)
- **Profiles:** stored in `bright-steps-profiles` (`[{id, name}]`). The current one is in `bright-steps-profile`. Each child's button shows the first letter of their name.
- **Saved progress per child and app:** `progKey(edition, id)`. The first child, `p1`, keeps the original keys (`bright-steps-v1`, `bright-steps-g1-v1`, `bright-steps-edition`), so pre-profile progress is theirs. Other children use `<key>:<id>`.
- **Start screens:** with 2 or more children, the app opens on "Who's playing?", then the K/1 choice. Back goes home → K/1 choice → Who's playing.
- **Grown-ups only:** adding, renaming and removing children. Removing deletes that child's progress in both apps. The last child can't be removed.
- **Shared by all children:** voice recordings and settings. Printables use the playing child's name.

## 1d. ABC Start, Letter Lab fixes, grown-up letter, privacy, warm-up (build 22)
Why: a Letter Lab audit showed a child who knows no letters gets about 2 of 3 first tries wrong, and pure guessing could pass a step. Three research reports (beginner alphabet science, app/curriculum design, Letter Lab audit) shaped this.
- **ABC Start** (`abc`, first game in K, `custom:abcPlay` bypasses `play()`):
  - **Letter Peek** on first entry (and from Grown-ups): name-initial warm-up that always succeeds, then 4 capitals + 4 small letters (2 from s a t p). Grown-up mode: child names it, grown-up taps Said it / Not yet (pass ≥4/8). Solo: 3 cards (pass ≥6/8). Stops kindly after 4 if 0–1 right. Recommends ABC Start or Letter Lab; the grown-up chooses.
  - **Round = 4 turns.** Turn types: meet (picture + "This is S. It says /s/ like sun"), find (2 big cards; 3 for checks), twins (capital→small), hunt (tap every S, mixed fonts), my letter (hunt with the child's name shown), write (capital strokes `USTROKES`, shared `writePad`). Errorless glow: strong on first exposure, faint on second, none after; returns if accuracy < 70%.
  - **Order:** letters of the child's name first, then Letter Lab's `GROUPS`. Capitals first; small letters follow once the capital is known (same-shape ones like c/o/s sooner). Max 2 new letters a day, max 4 in progress, none if accuracy < 70%. Look-alikes (`CONF`) never together.
  - **Letter record per child:** `bright-steps-letters:<pid>` (`lrec()`), keys `S`/`s`. Known = first-try, uncued success in 3 rounds on ≥2 days incl. one 3-card check. Spaced review at 1/3/7/14 days; a miss steps back.
  - **Graduation:** 15 capitals + 10 small letters incl. s a t p → celebration, `placeLetterLab()` sets Letter Lab's step. Grown-ups can also mark it done.
  - End of round: remembering question + grown-up mission ("Find S on a cereal box"). ABC song button (letter names light up; LMNOP slowed).
  - Grown-ups: **Letter garden** (known/practicing/later), monthly re-peek nudge, a gentle "worth asking the teacher/doctor" note only after ~8 weeks with very little progress. Printable **My ABC Book**.
- **Letter Lab fixes:** step needs each letter right twice with 3 cards (`lhits`) plus 4 of last 5 (no 3-in-a-row fast track, `a.ready`); new letters two at a time once earlier ones are answered; letters known in ABC Start skip intros; sound prompts say the keyword and show its picture ("like sun?"); short feedback ("Listen. /s/"), answer pulses after 2nd miss; lowercase only; weak keys `s:x`/`n:x`; `llOpts` tops up choices so there are always 3.
- **Welcome letter + privacy** (`LETTER_HTML`, `PRIVACY_HTML`): shown once before first use (`bright-steps-welcome`), re-openable and printable from Grown-ups. The letter asks grown-ups to sit with the child and teaches remembering techniques (ask before telling, come back tomorrow, "How do you know?", picture links, let them teach you). The privacy notice explains privacy over convenience: no accounts or cloud, so no backup; online only for update checks and "online" phone voices; asks parents to use nicknames, on-phone voices, screen pinning.
- **ABC warm-up** (`warmup()`): before play each time the app is opened, per child. Deliberately **silent** (the parent asked for no music): grown-up and child sing together; letters can light up at a steady pace to point along. Toggle in Grown-ups (`bright-steps-warmup`).
- **Remembering prompts:** every end-of-round screen shows a question for the grown-up (`RECALL`).

## 2. Repository layout

```
web/index.html            The whole app: HTML, CSS, JS, fonts and letter audio embedded (~1.7 MB)
web/voice/                Pre-recorded narration: ~1,273 Ogg Opus clips + manifest.js (~5 MB)
android/                  Minimal Android wrapper (Java, no AndroidX)
  app/src/main/java/com/brightsteps/app/
    MainActivity.java     WebView host, JS bridge (TTS, voices, mic, print, updates), Back button
    Updater.java          In-app updates from GitHub Releases
  app/brightsteps.p12     Release signing key (see section 5)
  app/build.gradle        versionCode = GitHub run number
.github/workflows/build-apk.yml   Builds the signed APK and publishes a GitHub Release on every push to main
tools/audio/              Scripts that produced the audio (section 6)
tools/tests/              Headless browser checks (section 7)
README.md                 Short user-facing readme with install steps and credits
```

---

## 3. How it works

### Web app (`web/index.html`)
- **Single file, no build step.** Plain JS inside one `{ … }` block. The main pieces, in order:
  - speech/audio engine;
  - progress storage;
  - the four activities (`letters`, `words`, `numbers`, `math`);
  - screens (`home`, `play`, `levelUp`, `parent`, `voiceScreen`, `printScreen`);
  - printable worksheets;
  - updates.
- **Each activity** is an object with the same parts:
  - `levels` (shown name + spoken "next up" text);
  - `gen(level, easy, P, review)`, which returns an item;
  - `render(item, stage, P, token)`, which resolves `true` (right first try), `false`, or `null` (unscored);
  - optional `key / label / fromKey`, which drive the "missed items" review;
  - `play(k)` runs the round loop, mastery checks and review mixing.
- **Speech:** `say(parts)` / `tell(parts, shownText)`. A part is a sentence string, a letter clip `S('s')` (sound) or `N('s')` (name), or `{pause: ms}`. For sentence strings, `speakText()`:
  1. splits the string into sentences;
  2. looks each one up in `VOICE_MAP` (pre-recorded clips);
  3. falls back to the phone's voice for the whole utterance if any sentence is missing, so the voice never switches mid-sentence.
- **"N and M more is T."** is assembled from three slot clips (`#mid:N`, `#and_more_is:M`, the plain number `T`).
- **Letter clips** live in `const CLIPS={…}` as base64 WAV data URIs (`a`–`z` sounds, `n:a`–`n:z` names). A parent's own recordings are in localStorage and take priority.
- **Stored on the device** (WebView localStorage, lost on uninstall):

  | Key | What it holds |
  |---|---|
  | `bright-steps-v1` | Progress per activity: level, history, mastered, stats, missed-item keys (`weak`), Number Path position |
  | `bright-steps-voice` | Parent-recorded letter sounds (WAV data URIs) |
  | `bright-steps-name` | Child's name for printables |

  The chosen phone voice is stored natively, in SharedPreferences `brightsteps/voice`.
- **Fonts:** Fredoka (UI) and Andika (letters; single-story a/g, designed for early readers), both SIL OFL. They are subsetted and embedded as base64 woff2, so the app works offline.

### Android wrapper
- **`MainActivity`** loads `file:///android_asset/index.html` in a WebView and exposes the bridge `window.AndroidTTS`:

  | Method | What it does |
  |---|---|
  | `speak(text, rate, id)` / `stop()` | Android TextToSpeech, pitch 1.0. Completion calls `window.__ttsDone(id)`. |
  | `listVoices()` / `chooseVoice(name)` / `getMoreVoices()` | Phone-voice picker. Default is the best installed en-US voice (on-phone first, then quality). If a network voice fails, it falls back to a local one. |
  | `printPage(jobName)` | Android PrintManager on the WebView (US Letter). CSS `@media print` shows only `#printroot`. |
  | `appVersion()`, `checkForUpdate()`, `installUpdate(url)`, `updateProgress()`, `openReleasesPage()` | See Updater. |

- **Microphone:** `WebChromeClient.onPermissionRequest` grants RECORD_AUDIO after the runtime prompt. Used only by "Record letter sounds".
- **Back button:** asks `window.__back()`. In a game it goes home, on the recording or printables screen it goes to the grown-ups page, and on home it closes the app.
- **`Updater`:**
  1. GETs `api.github.com/repos/Slickhoz-bit/ABC-Game/releases/latest`;
  2. compares the `build-N` tag with `versionCode`;
  3. downloads the `.apk` asset with DownloadManager (only URLs starting with this repo's releases path are allowed);
  4. opens the installer with `ACTION_VIEW` on the download's content URI.

  The first time, Android asks for "Allow from this source" (REQUEST_INSTALL_PACKAGES). The parent confirmed this works on a real phone.
- **Permissions:** INTERNET, ACCESS_NETWORK_STATE, RECORD_AUDIO, MODIFY_AUDIO_SETTINGS, REQUEST_INSTALL_PACKAGES. The manifest also declares a `<queries>` entry for the TTS service.
- **SDK:** minSdk 26, targetSdk/compileSdk 34. AGP 8.5.2, Gradle 8.9, Java 17.

---

## 4. Building and releasing

- **Every push to `main`** runs `.github/workflows/build-apk.yml`:
  1. copies `web/index.html` and `web/voice/` into `android/app/src/main/assets/`;
  2. runs `gradle assembleRelease` (signed);
  3. uploads the artifact;
  4. creates a GitHub Release `build-<run number>` with `BrightSteps.apk`.
- **versionCode = run number.** So each push produces an update the app's **Check for updates** button will offer.
- **No local Android SDK is needed.** The runner's preinstalled SDK is used. To build locally:

  ```
  mkdir -p android/app/src/main/assets && cp web/index.html android/app/src/main/assets/ && cp -r web/voice android/app/src/main/assets/
  cd android && gradle assembleRelease
  ```

- **Try the web app in a desktop browser:** open `web/index.html`. Speech falls back to the browser's speechSynthesis; printing uses `window.print()`; updates and the phone-voice picker are hidden.
- **Install:** download `BrightSteps.apk` from the latest release, or use **Grown-ups → App updates** inside the app.

---

## 5. Signing key (important)

- **Key details:** `android/app/brightsteps.p12` (PKCS12, alias `brightsteps`, password `brightsteps`) signs every build. That's why updates install over the old app and keep progress. **Don't change or lose it:** a new key means every family must uninstall (and lose progress) once.
- **Risk:** the key is committed to a public repo, so anyone could sign an APK as "Bright Steps". That's acceptable for a family sideload. Before sharing widely, either:
  - move it into a GitHub secret (base64 the file, decode it in the workflow), keeping the same key;
  - or switch to Play App Signing.
- **History:** builds 1–2 were debug-signed, so anyone on those must uninstall once.

---

## 6. Audio: sources, licenses, processing

| Audio | Source | License / credit |
|---|---|---|
| Letter sounds a–z (except s, f, h, x as noted) | Feed the Monster, Curious Learning: [`ftm-languagepacks/USENGLISH/sounds/letters`](https://github.com/curiouslearning/ftm-languagepacks). Human, US English. Used as recorded: silence trimmed, peak-normalised, 22,050 Hz WAV. `q` uses `qu.WAV`. | CC BY (per the FeedTheMonsterJS README); repo LICENSE is BSD-2. Credit "Curious Learning" (shown in the grown-ups area and README). |
| f, h, x | Same FTM recordings, background hiss removed (expander), set 12–15 dB below the vowels | same |
| s | Michelle Hall for Phoenicia: [`GLEXP-Common-Audio/letters/en_us/s-phoneme.ogg`](https://github.com/XPRIZE/GLEXP-Common-Audio). FTM's /s/ was close to white noise ("burst pipe"). High-pass 2.5 kHz, low-pass 9.5 kHz, 14 dB below the vowels. | **CC BY-SA 3.0**: credit Michelle Hall / Phoenicia; this file and edits of it stay CC BY-SA. |
| Team sounds sh, ch, ee | Feed the Monster `sh.wav`, `ch.wav`, `ee.wav` (sh softened like s) | CC BY, credit Curious Learning |
| Team sound th (voiceless) | onebillion onecourse `is_th.m4a` (UK voice; a sound that doesn't vary by accent), filtered and level-matched | Repo is Apache 2.0, but the license isn't explicit for the audio. Replace it if the app is distributed widely. |
| Letter names a–z | Michelle Hall / Phoenicia `{a..z}-name.ogg` | **CC BY-SA 3.0** (same) |
| Narration (instructions, stories, praise, numbers) | Kokoro-82M (kokoro-onnx, int8 model from `thewh1teagle/kokoro-onnx` GitHub release `model-files-v1.0`), voice `af_heart`, speed 0.95. Ogg Opus 24 kbps. | Apache 2.0 (model) |
| Fonts | Fredoka, Andika (Google Fonts, subsetted) | SIL OFL 1.1 |

Scripts (in `tools/audio/`):
- **`letter_sounds.py FTM_REPO PHOEN_REPO [--write]`** rebuilds every letter sound and name in `CLIPS` from the two source repos, exactly as shipped. Run it without `--write` first for a dry run.
- **`fix_fricative.py`** has the filtering and level-matching used for s/f/h/x.
- **Sound Teams sentences** were added to `sentences.json` directly (build 18); `inventory.py` doesn't generate them yet.
- **`inventory.py` → `sentences.py`** lists every spoken sentence the app can say and writes `sentences.json` (2,213 sentences). **The templates are copied by hand from index.html: if you change any spoken text, update `inventory.py` too.**
- **`render_narration.py PART NPARTS`** renders the clips with Kokoro (set `KOKORO_DIR` to the folder with `kokoro.onnx` and `voices.bin`).
  - Clip file names are a hash of voice + speed + text, so only changed sentences produce new files.
  - It resumes if interrupted.
  - Merge `manifest_*.json` into `web/voice/manifest.js` (`window.VOICE_MAP={...}`).
  - It took about 1.5 h on 2 CPUs for all clips.

Lessons learned (please don't repeat them):
1. **Neural TTS can't make isolated phonics sounds.** Kokoro fed single phonemes, Kokoro syllable cuts, and the eSpeak formant synthesizer were all rejected by the parent. Real recordings fixed it.
2. **MP3 compression garbles very short sounds.** Keep letter sounds as WAV.
3. **Don't peak-normalise fricatives.** /s/ at vowel loudness sounds like a burst pipe; it belongs about 14 dB below vowels.
4. **Don't trim the "uh" off stops by algorithm.** Clipped p/t/k/b/d/g sounded cut off; the recordings as made sounded right.
5. **The phone's voice sounded robotic partly because of our settings.** Pitch 1.1 and a slow 0.85 rate made it worse; now pitch 1.0, rate 0.9.
6. **Nobody can judge audio by measurement alone.** Every audio change needs a person to listen before it ships.

---

## 7. Testing

- **There are no unit tests.** Checks are headless-Chrome scripts in `tools/tests/` (Python Playwright, `CHROME=/path/to/chrome`):

  | Script | What it checks |
  |---|---|
  | `narration_coverage.py` | Bot-plays all four games and confirms every spoken sentence is in `sentences.json` (595/595 at build 16) |
  | `printables_preview.py` | Renders all 8 worksheets as images and makes a print-mode PDF (must be 1 US Letter page per sheet) |
  | `update_flow.py` | Stubs the Android bridge and walks the update UI states |

- **They stub `window.AndroidTTS`** to simulate the Android app.
- **Before every push,** also check that the page script parses:

  ```
  python3 -c "import re;s=open('web/index.html').read();open('/tmp/a.js','w').write(re.findall(r'<script>(.*?)</script>',s,re.S)[0])" && node --check /tmp/a.js
  ```

- **Verified on a real phone by the parent:** in-app update, narration, letter sounds and names, overall look.
- **Not yet verified on a device:** printing through Android's print screen, the microphone recording flow, the phone-voice picker list.

---

## 8. Research basis (summary)

Five research reports shaped the design. The main points and sources:
- **Reading:**
  - Systematic phonics in a fixed order, mastery-gated: NRP; IES/WWC Practice Guide 21.
  - Phonemic awareness tied to letters; Elkonin boxes; word chains.
  - Never cue guessing from pictures: WWC; Shanahan on three-cueing.
  - Heart-word approach for irregular words: Ehri's orthographic mapping.
  - E-book distractions hurt and synced highlighting helps: Takacs, Swart & Bus 2015.
  - Solo-play apps underperform without adult involvement: GraphoGame EEF trial.
- **Letters:**
  - Names + sounds together beat either alone: Piasta & Wagner.
  - 2–4 letters a week, not one: Sunde et al. 2020.
  - Embedded mnemonics; self-produced writing beats tracing: James 2017.
  - Separate confusable letters.
- **Number:**
  - Developmental progression: WWC "Teaching Math to Young Children".
  - Linear number board games, counting on from the current square: Siegler & Ramani 2008; Laski & Siegler 2014.
  - Brief-flash subitizing.
  - Virtual manipulatives are as good as physical ones: Moyer-Packenham meta-analysis.
- **Operations:**
  - Learning trajectory, count all → count on → derived facts: CCSS Progressions; Clements & Sarama.
  - CGI problem types; concrete → pictorial → symbolic; number paths: WWC intervention guide.
  - Subtraction as a missing addend; strategy-based fact practice; no timed tests in K: NCTM.
- **App design:**
  - Four pillars, active/engaged/meaningful/social: Hirsh-Pasek et al.
  - Scaffolded spoken feedback: Callaghan & Reich.
  - Effort praise: Dweck.
  - Avoid tangible rewards and streaks: Deci, Koestner & Ryan; Radesky on dark patterns.
  - Adaptive mastery: My Math Academy RCT.
  - Expanding spaced review: Vlach et al.
  - 2 cm touch targets and spoken instructions: NN/g.
  - COPPA basics: no data leaves the device.

---

## 9. Known issues and limits

- **Number Path stitching:** sentences like "23 and 5 more is 28" are joined from three clips and may sound slightly stitched.
- **Untested on a device:** printing and microphone recording (see section 7).
- **Progress is stored per device in WebView localStorage.** It's lost on uninstall, with no sync or backup.
- **First-run update permission:** the in-app updater needs "Allow from this source" once. If DownloadManager's content URI is refused on some phone, **Open download page** is the fallback.
- **Size:** `index.html` is 1.7 MB because the letter audio and fonts are embedded. The APK is about 6.3 MB.
- **Picture ambiguity:** some in-app pictures can be named differently (🐀 rat/mouse, 👮 cop/police). The audio prompt resolves it in the app; printables use only unambiguous pictures.
- **Missing-item review** isn't done for Number Path (it uses position, not items).
- **Keyword pictures in Letter Lab** come from the emoji set: k = key 🔑, y = yam 🍠.

## 10. Suggested next steps

1. **Sound Teams, next:** word chains and minimal pairs (fog→frog, ship→chip, cap→cape, cot→coat); voiced th (this, that), wh, ng/nk; ai/ay, ee/ea, oa/ow; short decodable sentences with a few heart words; a cumulative review mixing in CVC words. Sources: UFLI scope and sequence, IES Rec. 3, McCandliss et al. 2003.
2. **First-grade reading content:** digraphs (sh/ch/th/ck), blends, silent-e, vowel teams; heart words with the tricky letters marked; short decodable stories with synced word highlighting. FTM's language pack already has blend and rime recordings (`sh.wav`, `bl.wav`, `ap.WAV`, …).
2. **First-grade math:** teen numbers as 10 + n, comparing (more/less, >, <), +0/+1 fact families, compare-type word problems.
3. **Spaced review across games:** day-spaced review (1/3/7/14) exists in ABC Start; extend it to the other games.
4. **Optional progress export/backup:** for example, a code or file in the grown-ups area.
5. **Signing key:** move it to a GitHub secret before sharing the app widely (section 5).
6. **Narration for new text:** whenever spoken text changes, update `inventory.py`, regenerate `sentences.json`, and render only the new clips.

---

## 11. Build history (highlights)

| Build | Change |
|---|---|
| 1–2 | First APK. Android TTS bridge (WebView has no speechSynthesis). Debug-signed. |
| 3 | Bundled fonts, Back button, permanent signing key, older-phone-safe pictures |
| 4 | Bigger number squares on phones, "Where will you land?", missed-item review, stroke-order demo, grown-ups question gate |
| 5 | Parent can record letter sounds |
| 6–7 | Kokoro and then eSpeak letter-sound experiments (rejected by the parent) |
| 8–9 | Feed the Monster human recordings; computer voice removed; untrimmed stops |
| 10–11 | Softer, cleaner s (Phoenicia); de-hissed f/h/x |
| 12 | In-app updates |
| 13 | Natural phone voice settings and voice picker |
| 14 | Human letter names (Phoenicia) |
| 15 | Printable activities |
| 16 | Pre-recorded Kokoro narration |
| 17 | Same app (docs-only change triggered a build) |
| 22 | ABC Start for beginners, Letter Lab mastery fixes, grown-up letter, privacy notice, silent ABC warm-up, remembering prompts |
| 21 | Child profiles (Who's playing?), managed in Grown-ups |
| 20 | Start screen: Bright Steps K and Bright Steps 1 in one app, separate progress and look |
| 19 | Sound Teams moved to the bottom of the home screen (below the two math games) |
| 18 | Sound Teams game; build prompts say only the whole word and "Help me sound it out" no longer counts as first try (also in Word Builder) |
