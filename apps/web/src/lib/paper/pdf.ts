// PDF -> text (when the PDF has a text layer) or PDF -> page images (when it is a scan).
// pdfjs-dist is loaded with import() on first use, so it never lands in the main bundle. Browser only.

type PdfJs = typeof import("pdfjs-dist");

/** Below this many characters per page a PDF is treated as a scan (images with no usable text layer). */
export const MIN_CHARS_PER_PAGE = 40;

export function hasTextLayer(text: string, pages: number): boolean {
  if (pages <= 0) return false;
  const chars = text.replace(/\s+/g, "").length;
  return chars / pages >= MIN_CHARS_PER_PAGE;
}

type TextPiece = { str?: string; hasEOL?: boolean };

/** Join pdf.js text items into lines: items carry their own trailing line breaks (hasEOL). */
export function itemsToText(items: TextPiece[]): string {
  let out = "";
  for (const it of items) {
    if (typeof it.str !== "string") continue; // marked-content entries carry no text
    out += it.str;
    if (it.hasEOL) out += "\n";
    else if (it.str && !out.endsWith(" ")) out += " ";
  }
  return out
    .split("\n")
    .map((l) => l.replace(/[ \t]+/g, " ").trim())
    .join("\n")
    .trim();
}

let pdfjsPromise: Promise<PdfJs> | null = null;

function loadPdfJs(): Promise<PdfJs> {
  pdfjsPromise ??= import("pdfjs-dist").then((pdfjs) => {
    // pdf.js documents setting workerSrc explicitly; the bundler resolves this URL to the copied worker file
    if (!pdfjs.GlobalWorkerOptions.workerSrc) {
      pdfjs.GlobalWorkerOptions.workerSrc = new URL("pdfjs-dist/build/pdf.worker.min.mjs", import.meta.url).toString();
    }
    return pdfjs;
  });
  return pdfjsPromise;
}

// pdfjs-dist 6: destroy() lives on the loading task (PDFDocumentProxy no longer has it)
async function open(file: Blob) {
  const pdfjs = await loadPdfJs();
  const data = new Uint8Array(await file.arrayBuffer());
  const task = pdfjs.getDocument({ data });
  return { task, doc: await task.promise };
}

export async function pdfText(file: File): Promise<{ text: string; pages: number; hasText: boolean }> {
  const { task, doc } = await open(file);
  try {
    const parts: string[] = [];
    for (let n = 1; n <= doc.numPages; n++) {
      const page = await doc.getPage(n);
      const content = await page.getTextContent();
      parts.push(itemsToText(content.items as TextPiece[]));
      page.cleanup();
    }
    const text = parts.join("\n");
    return { text, pages: doc.numPages, hasText: hasTextLayer(text, doc.numPages) };
  } finally {
    await task.destroy();
  }
}

/** Render each page to a PNG (about 2x of 72 dpi, enough for OCR and vision models). */
export async function pdfPageImages(file: File, scale = 2): Promise<Blob[]> {
  const { task, doc } = await open(file);
  try {
    const out: Blob[] = [];
    for (let n = 1; n <= doc.numPages; n++) {
      const page = await doc.getPage(n);
      const viewport = page.getViewport({ scale });
      const canvas = document.createElement("canvas");
      canvas.width = Math.ceil(viewport.width);
      canvas.height = Math.ceil(viewport.height);
      await page.render({ canvas, viewport }).promise;
      const blob = await new Promise<Blob>((resolve, reject) =>
        canvas.toBlob((b) => (b ? resolve(b) : reject(new Error(`could not render page ${n}`))), "image/png"),
      );
      out.push(blob);
      page.cleanup();
    }
    return out;
  } finally {
    await task.destroy();
  }
}
