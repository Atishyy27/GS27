import { describe, expect, it } from "vitest";
import { choosePath, isPdf } from "@/lib/paper";
import { overallProgress } from "@/lib/paper/ocr";
import { MIN_CHARS_PER_PAGE, hasTextLayer, itemsToText } from "@/lib/paper/pdf";

// Pure parts only: pdf.js and tesseract.js themselves are never loaded here.
describe("pdf text-density check", () => {
  it("treats under ~40 characters per page as a scan", () => {
    expect(MIN_CHARS_PER_PAGE).toBe(40);
    expect(hasTextLayer("", 1)).toBe(false);
    expect(hasTextLayer("a".repeat(39), 1)).toBe(false);
    expect(hasTextLayer("a".repeat(40), 1)).toBe(true);
    expect(hasTextLayer("a".repeat(60), 2)).toBe(false); // 30 per page
    expect(hasTextLayer(" \n ".repeat(100), 1)).toBe(false); // whitespace does not count
    expect(hasTextLayer("anything", 0)).toBe(false);
  });

  it("joins pdf.js text items into lines", () => {
    const text = itemsToText([
      { str: "Q1", hasEOL: false },
      { str: "(a) Find", hasEOL: false },
      { str: "the root.", hasEOL: true },
      { type: "beginMarkedContent" } as { str?: string },
      { str: "OR", hasEOL: true },
      { str: "(b)  Explain", hasEOL: true },
    ]);
    expect(text).toBe("Q1 (a) Find the root.\nOR\n(b) Explain");
  });
});

describe("ocr progress", () => {
  it("spreads progress across images", () => {
    expect(overallProgress(0, 2, 0.5)).toBe(0.25);
    expect(overallProgress(1, 2, 1)).toBe(1);
    expect(overallProgress(1, 4, 2)).toBe(0.5); // clamped
    expect(overallProgress(0, 0, 0)).toBe(1);
  });
});

describe("extract path choice", () => {
  it("prefers pdf text, then the student's key, then OCR", () => {
    expect(choosePath({ allPdfWithText: true, key: "k" })).toBe("pdf-text");
    expect(choosePath({ allPdfWithText: false, key: "k" })).toBe("byok");
    expect(choosePath({ allPdfWithText: false, key: "  " })).toBe("ocr");
    expect(choosePath({ allPdfWithText: false })).toBe("ocr");
  });
  it("spots PDFs by type or name", () => {
    expect(isPdf(new File([], "x.PDF"))).toBe(true);
    expect(isPdf(new File([], "x", { type: "application/pdf" }))).toBe(true);
    expect(isPdf(new File([], "x.jpg", { type: "image/jpeg" }))).toBe(false);
  });
});
