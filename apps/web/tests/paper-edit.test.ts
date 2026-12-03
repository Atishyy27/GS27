import { readFileSync } from "node:fs";
import { beforeEach, describe, expect, it } from "vitest";
import {
  addQuestion, checkSubmission, cleanQuestions, moveQuestion, normaliseDraftQuestions, normalisePart, parseMarks, removeQuestion,
  updateQuestion, validatePaper,
} from "@/lib/paper-edit";
import { itemsToText } from "@/lib/paper/pdf";
import { splitPaper } from "@/lib/paper";
import type { DraftQuestion } from "@/lib/paper";
import { createMockSource, resetMockPapers } from "@/lib/data/mock";

const q = (q_no: number, part: string, text: string, marks: number | null = 7, is_or = false): DraftQuestion => ({ q_no, part, is_or, marks, text });

describe("confirm-screen editing", () => {
  const qs = [q(1, "a", "one"), q(1, "b", "two"), q(2, "a", "three")];

  it("adds a blank question after the given one, continuing the part letter", () => {
    const out = addQuestion(qs, 0);
    expect(out.length).toBe(4);
    expect(out[1]).toEqual({ q_no: 1, part: "b", is_or: false, marks: 7, text: "" });
    expect(addQuestion([], -1)).toEqual([{ q_no: 1, part: "a", is_or: false, marks: null, text: "" }]);
    expect(addQuestion([q(3, "e", "x")])[1]).toMatchObject({ q_no: 4, part: "a" });
  });

  it("removes, moves and updates without touching the input", () => {
    expect(removeQuestion(qs, 1).map((x) => x.text)).toEqual(["one", "three"]);
    expect(moveQuestion(qs, 2, -1).map((x) => x.text)).toEqual(["one", "three", "two"]);
    expect(moveQuestion(qs, 0, -1)).toBe(qs);
    expect(moveQuestion(qs, 2, 1)).toBe(qs);
    expect(updateQuestion(qs, 0, { marks: 9 })[0].marks).toBe(9);
    expect(qs[0].marks).toBe(7);
  });

  it("parses marks strictly", () => {
    expect(parseMarks("9")).toBe(9);
    expect(parseMarks(" 14 ")).toBe(14);
    expect(parseMarks("")).toBeNull();
    expect(parseMarks("7a")).toBeNull();
    expect(parseMarks("101")).toBeNull();
  });

  it("validates header and every question in plain words", () => {
    expect(validatePaper({ exam: "MST-I August 2024", year: 2024, questions: qs })).toEqual([]);
    const errs = validatePaper({ exam: "", year: 1999, questions: [q(6, "z", " ", -1)] });
    expect(errs).toEqual([
      "Give the exam name (for example: End-sem Nov-Dec 2025).", "Give the year (2000-2100).",
      "Question 1: number must be 1 to 5.", "Question 1: part must be a to e.", "Question 1: marks must be 0 to 100.", "Question 1: the text is empty.",
    ]);
    expect(validatePaper({ exam: "End-sem", year: 2025, questions: [] })).toContain("Add at least one question.");
  });

  it("cleans for saving: drops blank questions, trims text", () => {
    expect(cleanQuestions([q(1, "a", "  keep  "), q(1, "b", "   ")])).toEqual([q(1, "a", "keep")]);
  });

  it("normalises splitter output into savable q_no/part", () => {
    expect(normalisePart("(ii)")).toBe("b");
    expect(normalisePart("C")).toBe("c");
    expect(normalisePart("x")).toBe("a");
    expect(normaliseDraftQuestions([q(9, "iv", "t")])[0]).toMatchObject({ q_no: 5, part: "d" });
  });
});

describe("checkSubmission (server-side re-check)", () => {
  const good = {
    subjectId: 1, exam: "MST-I August 2024", year: 2024, files: ["papers/123e4567-e89b-12d3-a456-426614174000/1.pdf"],
    source: "pdf-text", needsCleanup: false, questions: [q(1, "a", "text")],
  };
  it("accepts a well-formed paper", () => expect(checkSubmission(good)).toEqual({ ok: good }));
  it("rejects paths outside papers/<uuid>/", () => {
    expect(checkSubmission({ ...good, files: ["someone-else/1.pdf"] })).toHaveProperty("error");
    expect(checkSubmission({ ...good, files: ["papers/../x/1.pdf"] })).toHaveProperty("error");
    expect(checkSubmission({ ...good, files: [] })).toHaveProperty("error");
  });
  it("rejects a bad source, a bad year, junk input", () => {
    expect(checkSubmission({ ...good, source: "magic" })).toHaveProperty("error");
    expect(checkSubmission({ ...good, year: "2024" })).toHaveProperty("error");
    expect(checkSubmission(null)).toHaveProperty("error");
  });
});

describe("e2e fixture PDF (e2e/fixtures/paper-2q.pdf)", () => {
  it("has a text layer that splits into the 2 questions the browser test expects", async () => {
    const pdfjs = await import("pdfjs-dist/legacy/build/pdf.mjs");
    const data = new Uint8Array(readFileSync(new URL("../e2e/fixtures/paper-2q.pdf", import.meta.url)));
    const doc = await pdfjs.getDocument({ data }).promise;
    const page = await doc.getPage(1);
    const text = itemsToText((await page.getTextContent()).items as { str?: string; hasEOL?: boolean }[]);
    const draft = splitPaper(text);
    expect(draft.header.code).toBe("ME46018");
    expect(draft.header.year).toBe(2024);
    expect(draft.questions.map((x) => [x.q_no, x.part, x.marks])).toEqual([[1, "a", 7], [2, "a", 8]]);
    expect(draft.questions[0].text).toContain("ladder frame");
  });
});

describe("mock source: submit -> pending -> approve -> on the subject", () => {
  beforeEach(() => resetMockPapers());

  it("a submitted paper is pending, hidden from the subject until approved", async () => {
    const src = createMockSource("ok", 0);
    const { id } = await src.submitPaper({
      subjectId: 1, collegeId: 1, userId: "u", exam: "MST-I August 2024", year: 2024, files: ["papers/x/1.pdf"],
      source: "pdf-text", needsCleanup: false, questions: [q(1, "a", "Mock submitted question")],
    });
    expect((await src.pendingPapers(1)).map((p) => p.id)).toEqual([id]);
    expect((await src.pastQuestions(1)).some((x) => x.text === "Mock submitted question")).toBe(false);
    await src.reviewPaper(id, "published", "mod");
    expect(await src.pendingPapers(1)).toEqual([]);
    expect((await createMockSource("ok", 0).pastQuestions(1)).some((x) => x.text === "Mock submitted question")).toBe(true);
    await expect(src.reviewPaper(id, "rejected", "mod")).rejects.toThrow(/already reviewed/);
  });

  it("never lets a pending upload block the same exam, but refuses to publish a second copy", async () => {
    const src = createMockSource("ok", 0);
    const input = {
      subjectId: 1, collegeId: 1, userId: "u", exam: "End-sem dup-check", year: 2025, files: [], source: "ocr" as const, needsCleanup: true,
      questions: [q(1, "a", "t")],
    };
    const first = await src.submitPaper(input);
    const second = await src.submitPaper(input); // a junk or duplicate pending upload must not block the real one
    await src.reviewPaper(first.id, "published", "mod");
    await expect(src.reviewPaper(second.id, "published", "mod")).rejects.toThrow(/already exists/);
    await src.reviewPaper(second.id, "rejected", "mod"); // the mod can still clear it
  });
});
