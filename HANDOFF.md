# Fretline: status (5 Dec 2026 · web v1.170 · Android APK last rebuilt at v1.80)

One-page status for a new session. The full history (every version since v1.51, long research notes, the old
"Where things stand") is in `docs/HANDOFF_ARCHIVE.md`; search it with `grep -n "v1.1xx"`. **Update this file after every
change (owner's standing rule): add one line under "Recent changes", keep everything else true.**

## What it is
- A guitar trainer for an Android phone, built by one person. **Web app = `index.html`** (one file, ~4,800 lines) on
  GitHub Pages (`robdevora.github.io/Fretline/`, repo `RobDeVora/Fretline`, public). `sw.js` = network-first service worker.
- **Android app** = `android-app/` (Capacitor), loads the live site, so web fixes reach the phone without a new APK.
  Phone-only: native mic, on-device Demucs on all cores, per-song folders, keep-alive. These no-op on the web, so a web
  test does not prove them. New APK only when `android-app/` changes (workflow `android.yml` builds it).
- **Lesson player is the product** (play vs wait, finger guide, strums, parts, lyrics, backing band, export in My Songs ⤓).
  **Lab (`lab/stems.html`) is a research bench**: split a recording, line up the owner's own sheet, or auto-transcribe.
- Library: 352 public-domain/CC songs only. Commercial audio and sheets the owner supplies are used for scoring and
  testing, never committed.

## Release routine
1. Edit. 2. Bump `APP_VERSION` in `index.html` and `CACHE` in `sw.js` together (**cache number = minor version − 10**,
   so 1.170 ↔ `fretline-v160`; CI checks this). 3. Run `python3 tools/ci/run_checks.py` (needs playwright, Chrome,
   `SAMPLES=` the tonejs acoustic guitar mp3 dir; see `tools/detection-tests/README.md`). 4. Update this file.
5. Commit with the two trailer lines, `git push origin HEAD:main`. GitHub Actions also runs the checks on every push
   (`.github/workflows/checks.yml`); a red X on a commit means one failed. 6. Owner updates via Settings › App ›
   Check for updates. Use `/* */`, not `//`, in single-line code. Never rewrite sw.js with a one-liner that reads and
   writes the same file (it once shipped empty).

## Regression gate (`tools/ci/run_checks.py`, 22 checks, all pass at v1.168)
Syntax of index.html / lab/stems.html / sw.js; handoff header = APP_VERSION; cache = minor−10; fretboard sweep
(strings A D G B e: 18/18 each, no early, no wrong pops); wrong-note sweep (flat notes: 0/18); strummed chords with
dead strings (all hit except the one with a dead G); export dialog; chord editor; Lab worker under the service worker. Other tests in `tools/detection-tests` and
`tools/lab-tests` are run by hand (replay bench `replay_run.py` is faithful, 56/64).

## How detection works (short; detail in the archive, "How note detection works now")
`detectFrame` → `update` → `matchEvent`. Path 1 = `stableMidi` + fresh pick. Path 2 = `targetInfo` score ≥ 0.63 with
`rose`/`rose2` and `pickedHere`. A `block` rule drops a note when the octave below carries > 3.3× the target's
energy. Overtone-aware templates, per-note tuning follower, timing windows. Every recent fix came from an owner's
phone report ("📋 Copy detection report") and a test that reproduces it.

## Lab: what is in it (v1.158)
- **Sheet path (reliable):** the owner's MIDI / Guitar Pro / MusicXML / PDF / chord sheet is lined up with the
  recording (`makeSheetSong`). This is the path to trust.
- **Audio-only path (not reliable enough to replace a sheet):** Demucs 6-stem split in the browser → note finder →
  `cleanNotes`/`quantise`/`placeEvents` → beats by Beat This! (ONNX, old `findBeats` as fallback) → song saved.
  **Note finder dropdown** (remembered): Basic Pitch (default) / Guitab (`lab/guitab/`, MIT) / **Guitab checked by
  Basic Pitch ("mix")** = per song: if Basic Pitch agrees with < 45% of Guitab's notes keep all Guitab notes, else keep only the notes both hear (v1.162; v1.158–161 rule was: keep a Guitab note if its score ≥ 0.6 or Basic Pitch has the same pitch within 60 ms) /
  Both (saves two songs). Guitab and mix also save a second song "(Guitab chords)" from Guitab's chord model.
- **Measured (F1, first 59 s, pitch + 50 ms; `tools/lab-tests/sweep_mix_rule.py`, 7 songs, cleanNotes with the v1.161 octave fix):**

| Song (stem) | Basic Pitch | Guitab | **mix (v1.162 rule)** | BP agrees | lead-only F1 (BP / GT / mix) |
|---|---|---|---|---|---|
| Tysk, fingerpicked lead (Demucs) | 0.382 | 0.357 | **0.443** | 52% | 0.32 / 0.31 / 0.41 |
| Last Thing You Need (MVSep) | 0.642 | 0.589 | **0.677** | 67% | 0.65 / 0.60 / 0.67 |
| Out Of Sight, strummed (Demucs) | 0.378 | 0.527 | **0.527** | 40% | 0.24 / 0.30 / 0.30 |
| Hotel California, 12-string (Demucs) | 0.359 | 0.375 | **0.375** | 43% | 0.23 / 0.24 / 0.24 |
| Sweet Child O' Mine, electric (Demucs) | 0.266 | 0.399 | **0.399** | 32% | 0.38 / 0.43 / 0.43 |
| Stairway to Heaven, acoustic fingerstyle (Demucs) | 0.411 | 0.438 | **0.476** | 63% | 0.38 / 0.49 / 0.47 |
| Midland synth (clean) | 0.864 | 0.909 | **0.824** | 81% | 0.68 / 0.68 / 0.68 |
| **mean (7 songs)** | 0.472 | 0.513 | **0.532** | | 0.41 / 0.44 / 0.46 |

  The v1.162 rule (Basic Pitch agrees with < 45% of Guitab's notes → keep all Guitab notes, else keep only the notes
  both hear) is the closed rule: +0.02 over Guitab alone, wins on fingerpicked songs, ties on strummed/electric.
  Do not retune it. Numbers from `tools/lab-tests/highway_scores.py` (first 59 s; they differ from the old sweep by
  ≤ .004 because that one cut at 60 s). Better stems lift Guitab alone, not the mix.
- **Measurement pass (7 Dec, no rule changes):** 41% of the tab's notes are found by neither finder; only 14% by
  Guitab alone and 5% by Basic Pitch alone (hit split GT-only / BP-only / both / neither: .14 / .05 / .39 / .41), so an
  "add Basic Pitch notes Guitab lacks" rule can gain at most a few points of recall and was not built. Chord names
  at offset 0: Out Of Sight .82, Tysk .44 (.60 within ±1 s), synth 1.00; no chord sheet exists for the other songs.
  String+fret: only Out Of Sight has a tab with one channel per string: 72% of Guitab's matched notes sit on the same
  string (n=166; Tysk has a capo/tuning offset and does not count). Hotel California, Sweet Child and Stairway tabs
  have 2 channels per track (voices, not strings): no string truth. 74–89% of the tab's notes are chord tones of the
  chord Guitab names; the notes left after removing them are only .22–.60 precise (mean F1 .32 against the tab's own
  leftovers), so a "chords + lead" merge makes the highway shorter, not much more correct. Guitab notes within 60 ms
  of a note on another string: 69–99% (tab: 20–99%); in fingerpicked songs Guitab runs notes together far more than
  the tab does (Tysk 72% vs 20%; the app only merges ≤ 0.03 beat apart with ≥ 3 pitches, so the real merge is smaller).
- **Decision (5 Dec, owner + review):** note-finder experiments are frozen at the mix rule. Do not keep tuning
  thresholds on five commercial songs; revisit only with a new idea or a phone report.

## Scoring set (kept out of the repo; rebuild if /tmp is gone)
Tab `.mid` + audio pairs from the owner: Tysk, Last Thing You Need, Out Of Sight, Hotel California (+ Midland synth).
Truth = guitar tracks of the tab, aligned to the audio by a scale/offset grid search against Guitab's notes (offsets
−0.34…+3.7 s, scale 0.99–1.01). Hotel California's .mid needs `mido` with `clip=True`. Scripts: `tools/lab-tests/`
`score_transcribe.py` (AUD=, TRUTH=, DATA=file), `guitab_run.py`, `combine_finders.py`, `sweep_mix_rule.py`,
`tune_clean4.py`, `chord_eval.py` (trust the offset-0 and ±1 s numbers). The real Demucs model is
`/tmp/model/htdemucs_6s.onnx` (mirror: GitHub release `lab-model`).

## Open / ideas
- **Crazy Train (Ozzy, Randy Rhoads) isolated guitar + Songsterr-style .mid + full mix (7 Dec; nothing built).** The tab is a constant 135 BPM (lead guitar 1,588 notes, first at 17.8 s; rhythm guitar enters at 142 s); the recording runs about 137 BPM (best single fit: audio = tab × 0.984 + 4.35 s), so one scale/offset only roughly fits and the tab drifts about 2 s over 100 s (needs per-bar alignment before it counts as exact truth). First note lines up (tab 17.8 s ↔ audio 21.7 s). On the isolated track over the first 120 s at that rough fit: Basic Pitch F1 .316 (precision .37, recall .28), Guitab F1 .156 (recall .10): Guitab finds only 162 notes against the tab's 733 and BP's 544, i.e. Guitab under-finds heavily distorted guitar. All 7 earlier songs had Guitab/BP note-count ratio ≥ 1.0; Crazy Train is 0.30. One song only; if more distorted examples agree, a rule "Guitab finds under half as many notes as Basic Pitch → use Basic Pitch" is the candidate (not built). The 282 s isolated mp3 is shorter than the 296 s full mix. Next: Demucs on the full mix vs the isolated track.
- **Stem-route cost (7 Dec; `guitarset_band_mix.py` + `/tmp/song_stem.py` + `guitab_run.py`).** Same 8 GuitarSet clips mixed with a synthetic guitar-free band (kick, snare, hi-hat, bass at the guitar's loudness), run through the Lab's Demucs split and Guitab: note F1 .878 clean → .845 after separation on the 7 clips that finished first; with all 8 see the log below. String right 96.0% → 92.9%, string+fret F1 .841 → .780. So separating a simple band costs only ~.03–.06 F1. Real songs score ~.5 because of what a synthetic band lacks: vocals, other guitars/keys, distortion and reverb, plus the tab being an arrangement rather than a transcription of the recording. Midland synth (exact tab, plain mix) already scored .90. Limits: no vocals/keys in the test band, one SNR, 8 clips.
- **GuitarSet check (7 Dec; `tools/lab-tests/guitarset_guitab_score.py`, CC BY 4.0, 15 clips: 8 accompaniment + 7 solo, mic recordings, exact string+fret truth, no alignment).** Guitab alone: note F1 **.905** (comp .891, solo .920), string right on 97.9% of matched notes, string+fret F1 .883; its score marks wrong notes (low third 77% right, top third 97%). So the model is strong on clean isolated guitar; our ~.5 on commercial songs is the audio (mix + stem separation) and tab-vs-recording mismatch, not the note model. Next experiment if wanted: mix a GuitarSet clip into a backing track, run Demucs + Guitab, and see how much F1 the separation costs (gives a real ceiling for the stem route).
- **String/fret model survey (7 Dec, nothing built).** Our heuristic string choice, given the tab's true pitches (`score_frets.py`): Tysk lead 99%, Out Of Sight strummed rhythm 61%, 66.5% over 3,830 notes. Published symbolic models reach ~73% on real tabs vs ~62% for Guitar Pro / MuseScore (MIDI-to-Tab 2408.05024; Fretting-Transformer 2506.14223: 98% GuitarToday, 72% Leduc, 80% DadaGP). Only weights found: `mylonasc/open-fret-tab` (T5, 3.6M params, 14 MB, MIT code but training-data rights "not established", no accuracy reported, no ONNX). Estimated gain: ~+5–10 points on chord-heavy parts, none on single lines; Guitab's own strings are used when present. Not worth integrating until the licence is clear and a one-off offline test on Out Of Sight shows a real gain.
- Phone test of the Lab's mix finder, chords song and beat model (nothing validated on the phone yet).
- Pick the finder per song from pick density (needs more songs). Save Guitab's own string/fret choices.
- Chord truth for Tysk is unproven (Chordify .mid not aligned to the clip).
- #59-type early-pick timing misses; pYIN pass for bends/slides; causal Basic Pitch confirmation.
- Keystore: `android-app/android/app/fretline.keystore` and its passwords are committed. **Decision (5 Dec): leave it**
  (app is on the owner's phone only). If the app ever goes to another device or the Play Store, make a new key
  (needs an uninstall/reinstall; export My Songs first).
- Split `index.html` only where it hurts (detection, song import, Lab) if it keeps growing.

## Owner and working style
Tests on an Android phone and sends reports/screenshots. Standing preferences: make changes from his input without
asking; do the quicker option first when there is a task list; update this handoff after every change without being
asked; report honestly (including when a number was wrong); explain plainly. Check this file and
`docs/HANDOFF_ARCHIVE.md` before reversing a past decision. Sandbox network: GitHub, PyPI, npm, Hugging Face CDN and
a few hosts the owner allowed (mvsep.com, zenodo, pytorch); everything else is refused. Commit trailers:
`Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` and `Claude-Session: <session URL>`.

## Recent changes (newest first)
- **v1.170.** The chord model no longer names a chord over silence (it put an A over the 20 s quiet intro of the Crazy Train isolated-guitar track): chord spans with no note sounding in them are dropped (`suggestChordsFull`). Out Of Sight .82 and Tysk .44 chord scores unchanged. The owner supplied an isolated guitar track for Crazy Train (Randy Rhoads, 282 s); Guitab finds 91 notes in the first 60 s (riff starts at 21.7 s, F# minor, plausible) but there is no tab/full mix yet to score it.
- **v1.169: unsure marks.** Fix chords and Fix notes now show a ? on the items the finders were unsure about, with a count on the button, and the notes dialog has "Next ?" to jump to the next unsure bar. Notes: Guitab's own score (stored as `v` on songs with `recFinder` containing guitab): below .70 → ?. Measured on 3,038 Guitab notes (7 songs): low third right 31%, middle 60%, top third 86%; Basic Pitch also hearing the note: 77% vs 37% without. Dropping low-score notes does NOT raise F1 (mean .513 → .517 at .5, .487 at .7), so this only marks, never deletes. Chords: mean saved probability of the chosen chord over its stretch (`chConfs`), < .8 → ?; on Out Of Sight + Tysk ≥ .8 right 80%, .6–.8 right 58% (only 29 chords: a hint, not proof). A note you move counts as checked (score set to .95). Songs made before recChordP/recFinder get no marks. Phone check pending.
- **v1.168 (stage 4).** New "✎ Fix notes" button (note songs from the Lab, i.e. `recNotes` and no `events`): pick a bar, tap a note, delete it or move it to another string/fret for the same pitch. Edits go to `recNotes` and, through `n.r`, to `recRaw` (`x:1` = deleted, `s/f` = position) so a tempo change keeps them (`recRetime` now carries `s/f/r` and skips `x`). Lab saves `r` on each note and `s/f` in `recRaw`; songs made before v1.168 can be edited but lose the edit on a tempo change (no `r`). Test `tools/detection-tests/test_note_edit.py` (in CI). Phone check pending. Editor is a bar-by-bar list, no tapping on the fretboard yet.
- **v1.167.** Owner's phone: Fix chords with re-reading changed the next chord wrongly. Cause (older than v1.165): the Lab dropped steps before bar 1 from `events` (placeEvents `q<0`) but kept their times in `recEvT`, so `recEvT[i]` was the time of `events[i-1]`. Now `placeEvents` returns `.kept` (times of the kept steps) and every save uses it (chords song, sheet song, parts). Older songs are handled in the app (`chResettle` drops the extra leading times). Likely also affected tempo retime on those songs by one step. Test uses a real Hotel California run (the hand-made probabilities missed it). Phone check pending.
- **v1.166.** Bug in v1.165: the Lab computed `recChordP` but never put it on the "(Guitab chords)" song (only on the sheet song), so neighbour re-reading could not run on phone-made songs. The owner's phone report (song 3 KB, single-chord fix OK) showed it. Fixed + CI check that the field is wired. Songs made on v1.165 stay single-chord-fix only. Phone check of re-reading still pending.
- **v1.165 (stage 3).** Guitab chords songs now save the chord model's top-5 probabilities per segment (`recChordP`, ~6 KB). After ✎ Fix chords → Apply, `chResettle` runs `redecode` (lab/guitab/chords.js: Viterbi with the fixed span forced) and re-labels neighbouring chords the model now reads differently; fixes kept in `recFixes`. Tests: `tools/lab-tests/test_redecode.py` (reproduces 18/18 and 25/25 chords; forced chord holds), `tools/detection-tests/test_chord_resettle.py` (in CI). Songs made before v1.165 have no `recChordP`, so they only get the single-chord fix. Next: stage 4 (notes), phone check of this.
- 6 Dec (no code change): **owner phone-tested ✎ Fix chords and ♩ Tempo: both work, edits persist after closing and reopening** (so the `recRetime` worry in v1.163 did not materialise). Stages 1–2 of the editable chord strip are phone-verified. Next: stage 3 (re-decode neighbours), stage 4 (notes).
- 6 Dec (no code change): **phone check of v1.164 passed.** Hotel California, first 60 s, Both mode, Galaxy S-series Android 17 (8 cores, single-thread page): Demucs native 59 s (0.94× real time), **Guitab ran in the worker in 24 s (494 notes, no "running it on the page" line)**, beat model 73.66 BPM (tab 73), three songs saved (Basic Pitch 292 notes, Guitab 494, "(Guitab chords)" 17 chords, 5 of 18 with the heard fingering, same 5/18 as the laptop test). The Lab is now usable end to end on the phone. Speed note: **Basic Pitch on WebGL took 250 s for these 60 s** (366 s for the whole 391 s song earlier), the slowest step by far, 10× Guitab; any mix/Both run pays it. Idea if it bothers the owner: try Basic Pitch on wasm or a smaller window, or skip it in Guitab-only mode (already the case). Still to check on the phone: ✎ Fix chords, Tempo after a chord edit, and the mix finder's log line.
- v1.164 (6 Dec): **fix for the phone report "Guitab could not run (worker: could not start)"** (first phone run of the Lab, Hotel California, Both mode, page v1.163; Demucs native 1.25× song length; Basic Pitch on WebGL 367 s for 391 s; beat model 73.15 BPM; the Basic Pitch song saved fine). Cause reproduced in headless Chrome by allowing the service worker: `sw.js` makes /lab/ pages cross-origin isolated (COEP require-corp) for threads, and a module Worker started from such a page must itself arrive with the COEP header, otherwise the browser refuses to start it with an empty error. My earlier tests all ran with the service worker blocked, so never saw it. Fixes: (1) `sw.js` adds `Cross-Origin-Embedder-Policy: require-corp` to worker-script responses under /lab/ (`isLabWorker`); (2) the Guitab code moved to `lab/guitab/core.js` (`runGuitab`), `worker.js` is a 3-line wrapper, and `transcribeGuitab` runs it **on the page if the worker will not start** (log line "running it on the page instead"; may stall the screen on a long song); (3) tests: `tools/detection-tests/test_lab_worker_sw.py` (in CI) and a no-worker fallback case in `test_guitab_finder.py`. Not yet re-tried on the phone. Remaining unknown: the ONNX runtime is loaded from a CDN inside the worker; under COEP that needs the CDN's CORP header (jsdelivr sends it; the beat model already loads the same way on the page). SW cache fretline-v154.
- v1.163 (6 Dec): **heard voicing + chord editor (stages 1–2 of the editable chord strip).** (1) Lab "(Guitab chords)" song: each chord now uses the fingering Guitab heard in its span when it is trustworthy (≥4 strings, every note a chord tone, frets within a 4-fret reach), else the standard shape; the name stays the label. Event flag `heard:true`; `retuneEvents` keeps it while every note still fits the tuning, else falls back to the standard shape. Used for 15–60% of chords depending on the song (oos 9/14, stair 15/26, lty 11/37, tysk 10/32, hc 5/18, scom 2/9); examples are sensible (G [3,5,0,0,3,3], C [-1,-1,5,5,5,8]). A first looser version (75% of notes in the chord, ≥3 strings) produced wrong shapes, e.g. an "Am" with an F# in it, so it was tightened. tools/lab-tests/test_heard_voicing.py. (2) **✎ Fix chords** button in the player (only for My Songs recordings with ≥2 strum/chord events): lists the chords with bar.beat, tap one, pick root + type (major, minor, 7, m7, maj7, sus4, sus2, dim, power 5), Apply or Remove; the edit goes into `def.events` (and the open part's events, and `recEvT` on remove), saved with `store.set('songs')`, then the song reopens. tools/detection-tests/test_chord_edit.py (in CI). **Not done: stage 3, re-decoding the neighbouring chords through the chord model's bigram** (needs the per-beat probabilities saved with the song: `suggestChords` only returns the final list today), and stage 4 (delete notes / change a fret). Not phone-tested. `recRetime` (Tempo button) rebuilds from the note list and would drop chord edits on a chords-only song; untested. SW cache fretline-v153.
- v1.162 (6 Dec): **mix finder chooses per song from Basic Pitch's agreement.** agree = share of Guitab's notes that Basic Pitch also has (same pitch, ±60 ms). agree < 0.45 → Basic Pitch is struggling (strums, distortion) → keep ALL Guitab notes; else keep only the notes both hear. Agreement per song: Sweet Child .32, Out Of Sight .40, Hotel California .43 (→ Guitab); Tysk .52, Stairway .62, Last Thing .67, synth .81 (→ confirm-only). 7-song mean F1 .513 → **.528** (Guitab alone .509, confirm-only .483, best-possible per song .540); same result for any cut between .40 and .50. Pick-density (share of notes in ≥3-note clusters) did NOT predict the best finder (Last Thing .78 wants confirm, Sweet Child .47 wants Guitab). Weakness: synth (agree .81) now gets confirm-only .818 instead of Guitab .902; real songs are the target. The log line says which branch ran. tools/lab-tests/density_rule.py. SW cache fretline-v152.
- 6 Dec (no app change): **Stairway to Heaven added as the fingerstyle truth.** Owner's tab .mid (f588765e), truth = track 1 'Acoustic Guitar' (first tempo 71 BPM holds for the first 135 s; the file has 26 tempo changes later), 182 notes in the first 59 s; scale 0.996, offset −0.21 s, consistent in all four 15 s windows (53–93% of tab notes hit), so it is a valid truth, unlike Croce. F1: BP .407, Guitab .434, confirm-only .474, th .6 .454, th .9 .478. Fingerpicked/acoustic songs again favour the Basic Pitch check, electric/strummed favour Guitab; th .6 stays (7-song mean .514 vs best .514). Electric = Sweet Child, fingerstyle/acoustic = Stairway, so the requested two truth files now exist.
- v1.161 (5 Dec): **two Lab tweaks, both measured on the 6-song set.** (1) `cleanNotes` no longer drops a note just because it shares a pitch class with the loudest note in the pick (`P.oct=1`: only an identical pitch is dropped), so quiet octaves/12-string notes stay: Basic Pitch+clean mean F1 over 5 songs .511 → .522 (synth .832→.858, Out Of Sight .359→.378, Hotel California .342→.358, Tysk/Last Thing flat). `tools/lab-tests/tune_oct.py` (also showed ampRatio .6/.5 and maxPerPick 4 are not better overall). (2) mix rule threshold 0.8 → **0.6** after the electric song (Sweet Child O' Mine: Guitab .396, mix at .8 only .293, at .6 .364). New truth: Sweet Child tab .mid (guitar tracks 3, 4, 6 = lead + two rhythm guitars; scale 0.972, offset +0.9 s; 185 of Guitab's notes hit; stem = Demucs of the first 60 s). **Jim Croce – Box #10 could NOT be used:** the tab .mid does not stay aligned with the recording (best offset in four 15 s windows was +0.4, −3.2, +4.0, +5.0 s; 15–20% of tab notes hit, about the chance level), so it is a different arrangement/timing; no fingerstyle truth yet. `sweep_mix_rule.py` has the cluster variants.
- v1.160 (5 Dec): **Guitab's own string/fret now survive into the saved song.** `quantise` used to keep only midi/beat/dur/v, so the app re-chose strings with `assignStrings` (lowest fret). Now `recNotes` carry `s` (0 = low E … 5 = high e; Guitab numbers 1 = high e … 6 = low E, converted in `transcribeGuitab`) and `f`; `eventsFromNotes` already used them when they fit the tuning. On Guitab's notes the original fingering is reproduced 100% vs 91–99% before (hc 98→100, oos 99→100, tysk 95→100, lty 91→100; tools/lab-tests/test_guitab_fingering.py). Only affects songs made with the Guitab / mix finder (not Basic Pitch notes, not already-saved songs). Prompted by an outside review of the Lab (5 Dec). Review points checked but NOT done yet: (1) the "(Guitab chords)" song builds textbook shapes from the chord NAME (`core.strumEvent`), not the voicing Guitab heard; (2) `cleanNotes` drops any note with the same pitch class as the loudest note in the pick (line ~331 `n.midi%12!==g[0].midi%12`), which deletes real octaves (12-string); (3) per-onset fusion (several notes within 60 ms on different strings = keep Guitab's cluster, don't run it through cleanNotes; single notes need Basic Pitch to agree) instead of the per-note mix rule; (4) the written tab snaps to 1/48 beat, a chart would snap to the trusted beat grid and split into chords + lead; (5) tappable chord strip with re-decode through the bigram, ghost-note delete; (6) score three numbers per song (lead F1, chord frame, string/fret) instead of one F1. SW cache fretline-v150.
- v1.159 (5 Dec): **no app behaviour change.** Added `tools/ci/run_checks.py` + `.github/workflows/checks.yml` (the
  regression gate above); handoff rewritten to this page, the old file moved to `docs/HANDOFF_ARCHIVE.md`
  (its top "Where things stand" section is stale: it still says v1.106 and an APK from v1.80). SW cache fretline-v149.
- v1.158: mix rule = Guitab note kept if score ≥ 0.8 or Basic Pitch confirms (v1.157's confirm-only lost on the strummed
  song). v1.157: confirm-only (reverted). v1.156: mix finder added. v1.155: Guitab chord names as a "(Guitab chords)"
  song. v1.154: Guitab as a Lab finder. v1.153: Beat This! beat tracker. v1.152: export (Tab .txt, ChordPro, MIDI, copy).
  v1.151: `rose2` clause. Details of all of these: archive.
