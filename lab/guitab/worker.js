// Fretline Lab: Guitab note finder in a Web Worker (audio 22.05 kHz mono -> CQT -> E25 model -> string/fret notes). Same steps as Guitab's own
// docs/js/worker.js up to the notes (no beats, chords or .gp5: the Lab has its own). The model bytes come from the page, which keeps them cached.
import { cqtFeature } from "./dsp.js";
import { extractNotes, predict } from "./notes.js";
self.onmessage = async ({ data }) => {
  try {
    const { audio, ortBase, model, threads } = data;
    const ort = await import(`${ortBase}ort.webgpu.min.mjs`);
    ort.env.wasm.wasmPaths = ortBase; ort.env.wasm.numThreads = threads || 1; ort.env.logLevel = "error";
    const dsp = await (await fetch(new URL("dsp.json", import.meta.url))).json();
    self.postMessage({ type: "progress", frac: 0, text: "spectrogram" });
    const feat = cqtFeature(audio, dsp, (f) => self.postMessage({ type: "progress", frac: 0.25 * f, text: "spectrogram" }));
    const session = await ort.InferenceSession.create(model, { executionProviders: ["wasm"] });
    const win = 432, nBins = dsp.n_bins;
    const probs = await predict(feat.data, feat.frames, nBins, async (x) => {
      const out = await session.run({ x: new ort.Tensor("float32", x, [1, win, nBins]) });
      return { tab: await out.tab.getData(), onset: await out.onset.getData() };
    }, (f) => self.postMessage({ type: "progress", frac: 0.25 + 0.75 * f, text: "notes" }), win);
    const notes = extractNotes(probs, { onset: 0.45 }); // E25's own setting
    self.postMessage({ type: "done", notes });
  } catch (e) { self.postMessage({ type: "error", message: e && e.message ? e.message : String(e) }); }
};
