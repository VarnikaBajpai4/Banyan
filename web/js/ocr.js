// Reads the text in a screenshot on the phone with Tesseract.js. The library and its English and
// Hindi data come from a CDN the first time someone adds a screenshot, then the browser caches
// them; the picture itself never leaves the phone.
const TESSERACT = "https://cdn.jsdelivr.net/npm/tesseract.js@7.0.0/dist/tesseract.esm.min.js";

let worker = null;
let report = () => {};

export async function readImage(file, onProgress) {
  report = onProgress;
  if (!worker) {
    const { createWorker } = (await import(TESSERACT)).default;
    worker = await createWorker(["eng", "hin"], 1, {
      logger: (m) => report(m.status === "recognizing text" ? "reading" : "loading", m.progress),
    });
  }
  const { data } = await worker.recognize(file);
  return data.text;
}
