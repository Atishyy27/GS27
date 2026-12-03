/* eslint-disable @typescript-eslint/no-require-imports -- plain Node CommonJS script, run outside the app */
// OCR accuracy spike: Tesseract.js (same engine the browser would run) on real SGSITS paper photos,
// scored against the hand-typed verbatim question text in the packs.
// usage: node scripts/ocr-measure.cjs <packsDir> [raw|<imageDir>] [psm]  (needs tesseract.js)
// 4 Dec 2026: raw 77.6% prose words, 25 of 40 questions >= 90%. Table lines erased first (OpenCV: 2x upscale,
// adaptive threshold 31/15, open with 80x1 and 1x80 kernels, subtract, median 3): 84.7%, 29 of 40.
const fs = require("fs");
const path = require("path");
const { createWorker } = require("tesseract.js");

const PACKS = process.argv[2];
const DIR = process.argv[3] || "raw"; const PRE = DIR !== "raw"; const PSM = process.argv[4];
const SETS = [
  { pack: "ME46327", exam: "End-sem Nov-Dec 2022 (ME46317 Data Science)", imgs: ["e22_p1.jpg", "e22_p2.jpg"] },
  { pack: "ME46327", exam: "End-sem Nov-Dec 2023", imgs: ["e23_p1.jpg", "e23_p2.jpg"] },
  { pack: "ME46327", exam: "End-sem Nov-Dec 2025", imgs: ["e25_p1.jpg", "e25_p2.jpg"] },
  { pack: "ME46220", exam: "MST-1 2 Sep 2026", imgs: ["mst1_2026.jpg"] },
  { pack: "ME46220", exam: "MST-2 15 Oct 2026", imgs: ["mst2_2026.jpg"] },
];

// LaTeX in the ground truth -> plain words, the way it is printed on paper
const detex = (s) => s.replace(/\\(frac|sqrt|left|right|cdot|times|mathbf|text|quad|,)/g, " ").replace(/[$\\{}^_]/g, " ");
const words = (s) => detex(s).toLowerCase().replace(/[^a-z0-9.]+/g, " ").split(" ").map((w) => w.replace(/^\.+|\.+$/g, "")).filter((w) => w.length > 0);
const MATH = new Set(["inf","phi","alpha","beta","sigma","theta","lambda","mu","rho","delta","frac","sqrt","partial","dx","dy","dt","dx2","dy2","d2phi","d2t","sum","exp","log","sin","cos"]);
const prose = (ws) => ws.filter((w) => /^[a-z]{3,}$/.test(w) && !MATH.has(w));
const plainNums = (ws) => ws.filter((w) => /^\d+(\.\d+)?$/.test(w) && w.length >= 2);
const bag = (ws) => ws.reduce((m, w) => m.set(w, (m.get(w) || 0) + 1), new Map());
function recall(gt, ocrBag) {
  const g = bag(gt); let hit = 0, n = 0;
  for (const [w, c] of g) { n += c; hit += Math.min(c, ocrBag.get(w) || 0); }
  return n ? hit / n : 1;
}

(async () => {
  const worker = await createWorker("eng");
  if (PSM) await worker.setParameters({ tessedit_pageseg_mode: PSM });
  const out = [];
  for (const s of SETS) {
    const qs = JSON.parse(fs.readFileSync(path.join(PACKS, s.pack, "pyq-source.json"), "utf8")).filter((q) => q.exam === s.exam);
    let text = "", conf = [];
    const t0 = Date.now();
    for (const img of s.imgs) {
      const { data } = await worker.recognize(PRE ? path.join(__dirname, DIR, img.replace(".jpg", ".png")) : path.join(PACKS, s.pack, "raw", "png", img));
      text += data.text + "\n"; conf.push(data.confidence);
    }
    const ms = Date.now() - t0;
    fs.writeFileSync(path.join(__dirname, `${DIR}-psm${PSM || "def"}-${s.pack}-${s.imgs[0].replace(/\W.*/, "")}.txt`), text);
    const ocrBag = bag(words(text));
    const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 3);
    const junk = lines.filter((l) => (l.match(/[A-Za-z]/g) || []).length / l.replace(/\s/g, "").length < 0.6).length / Math.max(1, lines.length);
    const all = qs.flatMap((q) => words(q.text));
    const nums = plainNums(all);
    const perQ = qs.map((q) => recall(prose(words(q.text)), ocrBag));
    out.push({
      paper: `${s.pack} ${s.exam}`.slice(0, 40), pages: s.imgs.length, questions: qs.length,
      wordRecall: +(recall(prose(all), ocrBag) * 100).toFixed(1),
      numberRecall: nums.length ? +(recall(nums, ocrBag) * 100).toFixed(1) : null,
      questionsAtLeast90: perQ.filter((r) => r >= 0.9).length,
      worstQuestion: +(Math.min(...perQ) * 100).toFixed(0),
      tesseractConf: +(conf.reduce((a, b) => a + b, 0) / conf.length).toFixed(0),
      junkLines: +(junk * 100).toFixed(0), secondsPerPage: +(ms / 1000 / s.imgs.length).toFixed(1),
    });
  }
  await worker.terminate();
  console.table(out);
  const W = out.reduce((a, r) => a + r.wordRecall * r.questions, 0) / out.reduce((a, r) => a + r.questions, 0);
  console.log("question-weighted word recall:", W.toFixed(1) + "%", "| questions >= 90%:", out.reduce((a, r) => a + r.questionsAtLeast90, 0), "of", out.reduce((a, r) => a + r.questions, 0));
})();
