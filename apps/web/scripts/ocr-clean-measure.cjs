/* eslint-disable @typescript-eslint/no-require-imports -- plain Node CommonJS script, run outside the app */
// Parity check for phase 1.5: the SAME cleanGray the browser runs (src/lib/paper/clean.ts, loaded through Node's
// built-in TypeScript stripping, Node >= 22.18), on the 8 real paper photos, OCR'd with tesseract.js and scored with
// the metric from scripts/ocr-measure.cjs (copied below: that script runs on load, so it cannot be required).
// OpenCV reference (4 Dec 2026): 84.7% prose words, 29 of 40 questions >= 90%. Raw photos: 77.6%, 25 of 40.
// usage (from apps/web): node scripts/ocr-clean-measure.cjs <packsDir> [--raw] [--keep <dir>]
//   <packsDir> = .../cnc/college/auto/packs ; --raw skips cleaning (baseline) ; --keep writes the cleaned PNGs
const fs = require("fs");
const path = require("path");
const { createWorker } = require("tesseract.js");
const { cleanGray } = require("../src/lib/paper/clean.ts");

// sharp is not a direct dependency; next pulls it in, so load it from the pnpm store.
function loadSharp() {
  try {
    return require("sharp");
  } catch {
    const store = path.join(__dirname, "..", "node_modules", ".pnpm");
    const dir = fs.existsSync(store) && fs.readdirSync(store).find((d) => d.startsWith("sharp@"));
    if (!dir) throw new Error("sharp not found in node_modules; this check needs it (no Python fallback built).");
    return require(path.join(store, dir, "node_modules", "sharp"));
  }
}
const sharp = loadSharp();

const args = process.argv.slice(2);
const PACKS = args[0];
const RAW = args.includes("--raw");
const KEEP = args.includes("--keep") ? args[args.indexOf("--keep") + 1] : null;
if (!PACKS) throw new Error("usage: node scripts/ocr-clean-measure.cjs <packsDir> [--raw] [--keep <dir>]");
const FIX = path.join(__dirname, "..", "tests", "fixtures", "ocr");
const SETS = [
  { truth: "me46327-endsem-2022", pack: "ME46327", imgs: ["e22_p1.jpg", "e22_p2.jpg"] },
  { truth: "me46327-endsem-2023", pack: "ME46327", imgs: ["e23_p1.jpg", "e23_p2.jpg"] },
  { truth: "me46327-endsem-2025", pack: "ME46327", imgs: ["e25_p1.jpg", "e25_p2.jpg"] },
  { truth: "me46220-mst1-2026", pack: "ME46220", imgs: ["mst1_2026.jpg"] },
  { truth: "me46220-mst2-2026", pack: "ME46220", imgs: ["mst2_2026.jpg"] },
];

// --- metric, verbatim from scripts/ocr-measure.cjs ---
const detex = (s) => s.replace(/\\(frac|sqrt|left|right|cdot|times|mathbf|text|quad|,)/g, " ").replace(/[$\\{}^_]/g, " ");
const words = (s) => detex(s).toLowerCase().replace(/[^a-z0-9.]+/g, " ").split(" ").map((w) => w.replace(/^\.+|\.+$/g, "")).filter((w) => w.length > 0);
const MATH = new Set(["inf","phi","alpha","beta","sigma","theta","lambda","mu","rho","delta","frac","sqrt","partial","dx","dy","dt","dx2","dy2","d2phi","d2t","sum","exp","log","sin","cos"]);
const prose = (ws) => ws.filter((w) => /^[a-z]{3,}$/.test(w) && !MATH.has(w));
const bag = (ws) => ws.reduce((m, w) => m.set(w, (m.get(w) || 0) + 1), new Map());
function recall(gt, ocrBag) {
  const g = bag(gt); let hit = 0, n = 0;
  for (const [w, c] of g) { n += c; hit += Math.min(c, ocrBag.get(w) || 0); }
  return n ? hit / n : 1;
}
// --- end metric ---

// photo -> 2x upscale (bilinear, like a canvas drawImage) -> grayscale -> cleanGray -> PNG buffer
async function prepare(file) {
  if (RAW) return fs.readFileSync(file);
  const meta = await sharp(file).metadata();
  const w = meta.width * 2, h = meta.height * 2;
  const { data, info } = await sharp(file).resize(w, h, { kernel: "linear" }).grayscale().raw().toBuffer({ resolveWithObject: true });
  if (info.channels !== 1) throw new Error(`expected 1 channel, got ${info.channels}`);
  const t0 = Date.now();
  const clean = cleanGray(new Uint8ClampedArray(data.buffer, data.byteOffset, data.length), w, h);
  const ms = Date.now() - t0;
  const png = await sharp(Buffer.from(clean.buffer), { raw: { width: w, height: h, channels: 1 } }).png().toBuffer();
  return Object.assign(png, { cleanMs: ms, size: `${w}x${h}` });
}

(async () => {
  const worker = await createWorker("eng");
  if (KEEP) fs.mkdirSync(KEEP, { recursive: true });
  const out = [];
  for (const s of SETS) {
    const qs = JSON.parse(fs.readFileSync(path.join(FIX, `${s.truth}.truth.json`), "utf8")).questions;
    let text = "";
    const cleanMs = [];
    for (const img of s.imgs) {
      const buf = await prepare(path.join(PACKS, s.pack, "raw", "png", img));
      if (buf.cleanMs != null) cleanMs.push(`${buf.size} ${buf.cleanMs}ms`);
      if (KEEP) fs.writeFileSync(path.join(KEEP, img.replace(".jpg", ".png")), buf);
      const { data } = await worker.recognize(buf);
      text += data.text + "\n";
    }
    const ocrBag = bag(words(text));
    const perQ = qs.map((q) => recall(prose(words(q.text)), ocrBag));
    out.push({
      paper: s.truth, questions: qs.length,
      wordRecall: +(recall(prose(qs.flatMap((q) => words(q.text))), ocrBag) * 100).toFixed(1),
      questionsAtLeast90: perQ.filter((r) => r >= 0.9).length,
      worstQuestion: +(Math.min(...perQ) * 100).toFixed(0),
      clean: cleanMs.join(", ") || "-",
    });
  }
  await worker.terminate();
  console.table(out);
  const N = out.reduce((a, r) => a + r.questions, 0);
  const W = out.reduce((a, r) => a + r.wordRecall * r.questions, 0) / N;
  console.log(`${RAW ? "raw" : "cleaned"}: question-weighted word recall: ${W.toFixed(1)}% | questions >= 90%: ${out.reduce((a, r) => a + r.questionsAtLeast90, 0)} of ${N}`);
})();
