// Table-line removal before OCR (phase 1.5). Measured with OpenCV on 8 real paper photos: 77.6% -> 84.7% prose
// words, 25 -> 29 of 40 questions >= 90% (plans/paper-to-text.md, "Measured first").
// The steps, on a page already upscaled 2x:
//   1. adaptive threshold, inverted (ink = 1): pixel <= local mean over a 31x31 block - 15.
//      Box mean, not OpenCV's Gaussian-weighted mean: box sums are two running sums, cheap and linear.
//   2. lines = morphological opening with 80x1 and 1x80 rectangles. For a 1-D rectangle that is exactly
//      "ink pixels inside a horizontal (or vertical) run of >= 80 consecutive ink pixels".
//   3. ink minus lines, then a 3x3 median (on a binary image: majority of the 9 neighbours), then invert back.
// cleanGray is pure (no DOM) so it runs in tests and Node scripts; cleanForOcr is the browser wrapper.

export const BLOCK = 31;
export const C = 15;
export const LINE_RUN = 80;

/** 8-bit grayscale (w*h, row-major) -> black text on white with long straight lines erased. */
export function cleanGray(gray: Uint8ClampedArray, w: number, h: number): Uint8ClampedArray {
  if (gray.length !== w * h) throw new Error(`cleanGray: buffer is ${gray.length}, expected ${w}x${h}`);
  const n = w * h;
  const ink = adaptiveInk(gray, w, h);
  const lines = runMask(ink, w, h, LINE_RUN);
  for (let i = 0; i < n; i++) if (lines[i]) ink[i] = 0;
  return medianInvert(ink, w, h);
}

const clamp = (v: number, hi: number) => (v < 0 ? 0 : v > hi ? hi : v);

/** Step 1: ink = 1 where the pixel is at least C darker than its BLOCKxBLOCK box mean (edges replicated). */
function adaptiveInk(g: Uint8ClampedArray, w: number, h: number): Uint8Array {
  const r = (BLOCK - 1) >> 1;
  const area = BLOCK * BLOCK;
  // horizontal running sums per row (max 31*255 fits a Uint16)
  const rows = new Uint16Array(w * h);
  for (let y = 0; y < h; y++) {
    const o = y * w;
    let s = 0;
    for (let k = -r; k <= r; k++) s += g[o + clamp(k, w - 1)];
    for (let x = 0; x < w; x++) {
      rows[o + x] = s;
      s += g[o + clamp(x + r + 1, w - 1)] - g[o + clamp(x - r, w - 1)];
    }
  }
  // vertical running sums, one accumulator per column, walked row by row (cache friendly)
  const col = new Int32Array(w);
  for (let k = -r; k <= r; k++) {
    const o = clamp(k, h - 1) * w;
    for (let x = 0; x < w; x++) col[x] += rows[o + x];
  }
  const ink = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    const o = y * w;
    for (let x = 0; x < w; x++) if (g[o + x] <= col[x] / area - C) ink[o + x] = 1;
    const add = clamp(y + r + 1, h - 1) * w;
    const sub = clamp(y - r, h - 1) * w;
    for (let x = 0; x < w; x++) col[x] += rows[add + x] - rows[sub + x];
  }
  return ink;
}

/** Step 2: 1 for ink pixels inside a horizontal or vertical run of >= L ink pixels (= opening with Lx1 and 1xL). */
function runMask(ink: Uint8Array, w: number, h: number, L: number): Uint8Array {
  const m = new Uint8Array(w * h);
  // horizontal runs
  for (let y = 0; y < h; y++) {
    const o = y * w;
    let start = -1;
    for (let x = 0; x <= w; x++) {
      const on = x < w && ink[o + x] === 1;
      if (on && start < 0) start = x;
      else if (!on && start >= 0) {
        if (x - start >= L) m.fill(1, o + start, o + x);
        start = -1;
      }
    }
  }
  // vertical runs, with a per-column run length so the scan stays row-major
  const run = new Int32Array(w);
  for (let y = 0; y <= h; y++) {
    for (let x = 0; x < w; x++) {
      if (y < h && ink[y * w + x] === 1) run[x]++;
      else if (run[x]) {
        if (run[x] >= L) for (let yy = y - run[x]; yy < y; yy++) m[yy * w + x] = 1;
        run[x] = 0;
      }
    }
  }
  return m;
}

/** Step 3: 3x3 median of a 0/1 image (5 of 9 = ink, edges replicated), written back as black ink on white. */
function medianInvert(ink: Uint8Array, w: number, h: number): Uint8ClampedArray {
  const out = new Uint8ClampedArray(w * h);
  const v = new Uint8Array(w); // vertical 3-sums of the current row
  for (let y = 0; y < h; y++) {
    const a = clamp(y - 1, h - 1) * w, b = y * w, c = clamp(y + 1, h - 1) * w;
    for (let x = 0; x < w; x++) v[x] = ink[a + x] + ink[b + x] + ink[c + x];
    for (let x = 0; x < w; x++) {
      const s = v[clamp(x - 1, w - 1)] + v[x] + v[clamp(x + 1, w - 1)];
      out[b + x] = s >= 5 ? 0 : 255;
    }
  }
  return out;
}

type Canvas2D = OffscreenCanvasRenderingContext2D | CanvasRenderingContext2D;

/** Browser only: decode, upscale 2x, grayscale, cleanGray, PNG. Throws when there is no canvas. */
export async function cleanForOcr(img: Blob): Promise<Blob> {
  const bmp = await createImageBitmap(img);
  const w = bmp.width * 2, h = bmp.height * 2;
  let ctx: Canvas2D | null;
  let toBlob: () => Promise<Blob>;
  if (typeof OffscreenCanvas !== "undefined") {
    const canvas = new OffscreenCanvas(w, h);
    ctx = canvas.getContext("2d");
    toBlob = () => canvas.convertToBlob({ type: "image/png" });
  } else {
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    ctx = canvas.getContext("2d");
    toBlob = () => new Promise((ok, fail) => canvas.toBlob((b) => (b ? ok(b) : fail(new Error("canvas.toBlob gave nothing"))), "image/png"));
  }
  if (!ctx) throw new Error("No 2D canvas context.");
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = "high";
  ctx.drawImage(bmp, 0, 0, w, h);
  bmp.close();
  const data = ctx.getImageData(0, 0, w, h);
  const px = data.data;
  const gray = new Uint8ClampedArray(w * h);
  // same luma weights as OpenCV's BGR2GRAY
  for (let i = 0, j = 0; i < gray.length; i++, j += 4) gray[i] = 0.299 * px[j] + 0.587 * px[j + 1] + 0.114 * px[j + 2];
  const clean = cleanGray(gray, w, h);
  for (let i = 0, j = 0; i < clean.length; i++, j += 4) {
    px[j] = px[j + 1] = px[j + 2] = clean[i];
    px[j + 3] = 255;
  }
  ctx.putImageData(data, 0, 0);
  return toBlob();
}
