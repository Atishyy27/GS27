// Images -> rough text with Tesseract.js, in the browser, with no key and no server.
// tesseract.js is loaded with import() on first use, so it never lands in the main bundle.
import type { ProgressFn } from "./types";

/** Overall 0..1 progress across several images, from one image's own 0..1 progress. */
export function overallProgress(index: number, total: number, imageProgress: number): number {
  if (total <= 0) return 1;
  const p = Math.min(1, Math.max(0, imageProgress));
  return Math.min(1, (index + p) / total);
}

export type OcrOptions = {
  /** Erase table lines first (clean.ts). Default true; falls back to the original image when there is no canvas. */
  clean?: boolean;
};

async function prepare(img: Blob, clean: boolean): Promise<Blob> {
  if (!clean) return img;
  try {
    const { cleanForOcr } = await import("./clean");
    return await cleanForOcr(img);
  } catch {
    return img; // no canvas / createImageBitmap (old browser, tests): OCR the original
  }
}

export async function ocrImages(images: Blob[], onProgress?: ProgressFn, opts: OcrOptions = {}): Promise<string> {
  const clean = opts.clean ?? true;
  if (!images.length) return "";
  const { createWorker } = await import("tesseract.js");
  let current = 0;
  // one English worker for every page, terminated after (tesseract.js docs: createWorker(langs, oem, options))
  const worker = await createWorker("eng", undefined, {
    logger: (m) => {
      if (m.status === "recognizing text") onProgress?.({ stage: "ocr", progress: overallProgress(current, images.length, m.progress) });
    },
  });
  try {
    const pages: string[] = [];
    for (let i = 0; i < images.length; i++) {
      current = i;
      const { data } = await worker.recognize(await prepare(images[i], clean));
      pages.push(data.text);
      onProgress?.({ stage: "ocr", progress: overallProgress(i, images.length, 1) });
    }
    return pages.join("\n");
  } finally {
    await worker.terminate();
  }
}
