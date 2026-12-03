import { describe, expect, it } from "vitest";
import { LINE_RUN, cleanGray } from "@/lib/paper/clean";

// A light page (value 230) with dark (20) table lines and small dark text-like blobs.
function page(w: number, h: number) {
  const g = new Uint8ClampedArray(w * h).fill(230);
  const rect = (x0: number, y0: number, rw: number, rh: number) => {
    for (let y = y0; y < y0 + rh; y++) for (let x = x0; x < x0 + rw; x++) g[y * w + x] = 20;
  };
  return { g, rect };
}
const dark = (out: Uint8ClampedArray, w: number, x0: number, y0: number, rw: number, rh: number) => {
  let n = 0;
  for (let y = y0; y < y0 + rh; y++) for (let x = x0; x < x0 + rw; x++) if (out[y * w + x] === 0) n++;
  return n / (rw * rh);
};

describe("cleanGray (table-line removal)", () => {
  const w = 400, h = 300;
  const { g, rect } = page(w, h);
  rect(10, 50, 380, 3); // horizontal table line
  rect(10, 200, 380, 2);
  rect(100, 10, 3, 280); // vertical table line
  rect(300, 10, 2, 280);
  const blobs = [
    [150, 100, 6, 12], // letter-sized strokes
    [165, 100, 10, 3],
    [180, 95, 4, 20],
    [200, 120, 30, 4], // a short underline-ish stroke, well under the run length
  ] as const;
  for (const [x, y, bw, bh] of blobs) rect(x, y, bw, bh);
  const out = cleanGray(g, w, h);

  it("returns black-on-white, same size", () => {
    expect(out.length).toBe(w * h);
    expect(out.every((v) => v === 0 || v === 255)).toBe(true);
  });

  it("erases long horizontal and vertical lines", () => {
    expect(dark(out, w, 20, 50, 70, 3)).toBe(0);
    expect(dark(out, w, 110, 200, 180, 2)).toBe(0);
    expect(dark(out, w, 100, 20, 3, 25)).toBe(0);
    expect(dark(out, w, 300, 210, 2, 70)).toBe(0);
  });

  it("keeps small text-like blobs", () => {
    for (const [x, y, bw, bh] of blobs) {
      // the 3x3 median trims stroke ends a little, so most, not all, of each blob survives
      expect(dark(out, w, x, y, bw, bh)).toBeGreaterThan(0.5);
    }
    expect(dark(out, w, 130, 70, 150, 20)).toBe(0); // plain paper stays white
  });

  it("uses an 80 px run at 2x scale", () => expect(LINE_RUN).toBe(80));

  it("rejects a buffer of the wrong size", () => {
    expect(() => cleanGray(new Uint8ClampedArray(10), 3, 3)).toThrow();
  });

  it("cleans a 2800x4000 page in under 2 s", () => {
    const W = 2800, H = 4000;
    const p = page(W, H);
    for (let y = 200; y < H; y += 400) p.rect(100, y, 2600, 3);
    for (let x = 100; x < W; x += 900) p.rect(x, 100, 3, 3800);
    for (let y = 250; y < H - 100; y += 60) for (let x = 200; x < W - 200; x += 40) p.rect(x, y, 8, 14);
    const t0 = performance.now();
    const o = cleanGray(p.g, W, H);
    const ms = performance.now() - t0;
    console.log(`cleanGray 2800x4000: ${ms.toFixed(0)} ms`);
    expect(o.length).toBe(W * H);
    expect(ms).toBeLessThan(2000);
  });
});
