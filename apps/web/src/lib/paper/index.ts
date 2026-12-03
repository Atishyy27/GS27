// Paper files -> PaperDraft, by the best path available:
// 1. PDFs with a text layer -> pdf.js text (exact)
// 2. photos / scans + the student's own key -> vision model (byok)
// 3. photos / scans, no key -> Tesseract.js rough draft, marked needsCleanup
// The heavy libraries are imported lazily, so importing this module costs only the splitter.
import { splitPaper } from "./split";
import type { PaperDraft, ProgressFn } from "./types";

export type { DraftQuestion, PaperDraft, PaperHeader, PaperSource, ProgressFn } from "./types";
export { splitPaper } from "./split";

export type ExtractPath = "pdf-text" | "byok" | "ocr";

export function isPdf(file: File): boolean {
  return file.type === "application/pdf" || /\.pdf$/i.test(file.name);
}

/** Which path a set of files takes once it is known whether every file is a PDF with real text. */
export function choosePath(opts: { allPdfWithText: boolean; key?: string }): ExtractPath {
  if (opts.allPdfWithText) return "pdf-text";
  return opts.key?.trim() ? "byok" : "ocr";
}

export async function extractPaper(files: File[], opts: { key?: string; onProgress?: ProgressFn } = {}): Promise<PaperDraft> {
  if (!files.length) throw new Error("No files to read.");
  const { onProgress } = opts;
  const pdfs = files.filter(isPdf);

  // try the exact path first: every file a PDF and every PDF with a text layer
  if (pdfs.length === files.length) {
    const { pdfText } = await import("./pdf");
    const texts: string[] = [];
    let allText = true;
    for (const f of pdfs) {
      onProgress?.({ stage: "pdf-text", progress: texts.length / pdfs.length });
      const r = await pdfText(f);
      if (!r.hasText) {
        allText = false;
        break;
      }
      texts.push(r.text);
    }
    if (choosePath({ allPdfWithText: allText }) === "pdf-text") {
      onProgress?.({ stage: "pdf-text", progress: 1 });
      return { ...splitPaper(texts.join("\n")), source: "pdf-text", needsCleanup: false };
    }
  }

  // otherwise everything becomes page images, in the order the files were given
  const images: Blob[] = [];
  for (const f of files) {
    if (isPdf(f)) {
      onProgress?.({ stage: "render", progress: images.length / Math.max(1, files.length) });
      const { pdfPageImages } = await import("./pdf");
      images.push(...(await pdfPageImages(f)));
    } else {
      images.push(f);
    }
  }

  if (choosePath({ allPdfWithText: false, key: opts.key }) === "byok") {
    onProgress?.({ stage: "byok", progress: 0 });
    const { transcribe } = await import("./byok");
    const draft = await transcribe("gemini", opts.key!, images);
    onProgress?.({ stage: "byok", progress: 1 });
    return draft;
  }

  const { ocrImages } = await import("./ocr");
  const text = await ocrImages(images, onProgress);
  return { ...splitPaper(text), source: "ocr", needsCleanup: true };
}
