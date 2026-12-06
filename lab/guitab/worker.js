// Fretline Lab: Guitab note finder in a Web Worker. The work is in core.js (also used by the page if a worker cannot start).
import { runGuitab } from "./core.js";
self.onmessage = ({ data }) => runGuitab(data, (m) => self.postMessage(m));
