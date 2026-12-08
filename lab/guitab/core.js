// Fretline Lab: Guitab note finder (shared by worker.js and the page's no-worker fallback) (audio 22.05 kHz mono -> CQT -> E25 model -> string/fret notes). Same steps as Guitab's own
// docs/js/worker.js up to the notes (no beats, chords or .gp5: the Lab has its own). The model bytes come from the page, which keeps them cached.
import { cqtFeature } from "./dsp.js";
import { extractNotes, predict } from "./notes.js";
import { suggestChordsFull } from "./chords.js";
export async function runGuitab(data, post) {
  try {
    const { audio, ortBase, model, threads, chord } = data; // chord: {model, beats, downs} (seconds) asks for chord names too
    const ort = await import(`${ortBase}ort.webgpu.min.mjs`);
    ort.env.wasm.wasmPaths = ortBase; ort.env.wasm.numThreads = threads || 1; ort.env.logLevel = "error";
    const dsp = await (await fetch(new URL("dsp.json", import.meta.url))).json();
    post({ type: "progress", frac: 0, text: "spectrogram" });
    const feat = cqtFeature(audio, dsp, (f) => post({ type: "progress", frac: 0.25 * f, text: "spectrogram" }));
    const session = await ort.InferenceSession.create(model, { executionProviders: ["wasm"] });
    const win = 432, nBins = dsp.n_bins;
    const probs = await predict(feat.data, feat.frames, nBins, async (x) => {
      const out = await session.run({ x: new ort.Tensor("float32", x, [1, win, nBins]) });
      return { tab: await out.tab.getData(), onset: await out.onset.getData() };
    }, (f) => post({ type: "progress", frac: 0.25 + 0.75 * f, text: "notes" }), win);
    const notes = extractNotes(probs, data.params || { onset: 0.45 }); // E25's own setting (data.params only for the threshold sweep in tools/lab-tests)
    // v1.171: a second, more sensitive reading (onset .25) for heavily distorted guitar, where E25 at .45 finds only about a third of the notes; the page decides
    const notesLow = data.params ? null : extractNotes(probs, { onset: 0.25 });
    let chords = null, chordP = null;
    if (chord && chord.model && chord.beats && chord.beats.length > 1) {
      try {
        const cs = await ort.InferenceSession.create(chord.model, { executionProviders: ["wasm"] });
        const full = await suggestChordsFull(notes, chord.beats, chord.downs || [], 0, async (f) => {
          const out = await cs.run({ pcf: new ort.Tensor("float32", f.pcf, [1, f.n, 6, 12]), glob: new ort.Tensor("float32", f.glob, [1, f.n, 6]) });
          return await out.logits.getData();
        }, dsp.chord_bigram);
        chords = full.spans; chordP = full.P;
      } catch (e) { chords = null; chordP = null; }
    }
    post({ type: "done", notes, notesLow, chords, chordP, probs: data.dumpProbs ? probs : undefined });
  } catch (e) { post({ type: "error", message: e && e.message ? e.message : String(e) }); }
}
