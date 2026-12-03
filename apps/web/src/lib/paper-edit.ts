// Pure helpers for the confirm screen of the add-paper flow, shared by the browser form and the server action.
// Limits follow public.questions (0012_pyq.sql): q_no 1-5, part 'a'-'e', text not null.
import type { DraftQuestion } from "@/lib/paper";

export const PARTS = ["a", "b", "c", "d", "e"] as const;
export const MAX_QUESTIONS = 60;
export const MAX_TEXT = 4000;

export function blankQuestion(after?: DraftQuestion): DraftQuestion {
  if (!after) return { q_no: 1, part: "a", is_or: false, marks: null, text: "" };
  const i = PARTS.indexOf(after.part as (typeof PARTS)[number]);
  if (i >= 0 && i < PARTS.length - 1) return { q_no: after.q_no, part: PARTS[i + 1], is_or: false, marks: after.marks, text: "" };
  return { q_no: Math.min(5, after.q_no + 1), part: "a", is_or: false, marks: null, text: "" };
}

/** Adds a blank question after index i (or at the end when i is omitted). */
export function addQuestion(qs: DraftQuestion[], i = qs.length - 1): DraftQuestion[] {
  const at = Math.max(-1, Math.min(i, qs.length - 1));
  return [...qs.slice(0, at + 1), blankQuestion(qs[at]), ...qs.slice(at + 1)];
}

export function removeQuestion(qs: DraftQuestion[], i: number): DraftQuestion[] {
  return qs.filter((_, j) => j !== i);
}

/** Moves question i one step up (-1) or down (+1); out-of-range moves return the list unchanged. */
export function moveQuestion(qs: DraftQuestion[], i: number, dir: -1 | 1): DraftQuestion[] {
  const j = i + dir;
  if (i < 0 || i >= qs.length || j < 0 || j >= qs.length) return qs;
  const out = qs.slice();
  [out[i], out[j]] = [out[j], out[i]];
  return out;
}

export function updateQuestion(qs: DraftQuestion[], i: number, patch: Partial<DraftQuestion>): DraftQuestion[] {
  return qs.map((q, j) => (j === i ? { ...q, ...patch } : q));
}

/** "7" -> 7, "" -> null, junk -> null. Marks are whole numbers 0-100. */
export function parseMarks(v: string): number | null {
  const t = v.trim();
  if (!/^\d{1,3}$/.test(t)) return null;
  const n = Number(t);
  return n <= 100 ? n : null;
}

export type PaperFields = { exam: string; year: number | null; questions: DraftQuestion[] };

/** Every problem that stops a save, in plain words. Empty list = OK to submit. */
export function validatePaper(p: PaperFields): string[] {
  const errs: string[] = [];
  const exam = p.exam.trim();
  if (exam.length < 3) errs.push("Give the exam name (for example: End-sem Nov-Dec 2025).");
  if (exam.length > 120) errs.push("The exam name is too long.");
  if (p.year == null || !Number.isInteger(p.year) || p.year < 2000 || p.year > 2100) errs.push("Give the year (2000-2100).");
  if (!p.questions.length) errs.push("Add at least one question.");
  if (p.questions.length > MAX_QUESTIONS) errs.push(`At most ${MAX_QUESTIONS} questions in one paper.`);
  p.questions.forEach((q, i) => {
    const n = `Question ${i + 1}`;
    if (!Number.isInteger(q.q_no) || q.q_no < 1 || q.q_no > 5) errs.push(`${n}: number must be 1 to 5.`);
    if (!PARTS.includes(q.part as (typeof PARTS)[number])) errs.push(`${n}: part must be a to e.`);
    if (q.marks != null && (!Number.isInteger(q.marks) || q.marks < 0 || q.marks > 100)) errs.push(`${n}: marks must be 0 to 100.`);
    if (!q.text.trim()) errs.push(`${n}: the text is empty.`);
    if (q.text.length > MAX_TEXT) errs.push(`${n}: the text is over ${MAX_TEXT} characters.`);
  });
  return errs;
}

/** Trimmed copy for saving: blank questions dropped, text trimmed, booleans and numbers normalised. */
export function cleanQuestions(qs: DraftQuestion[]): DraftQuestion[] {
  return qs.filter((q) => q.text.trim()).map((q) => ({
    q_no: q.q_no, part: q.part, is_or: Boolean(q.is_or), marks: q.marks ?? null, text: q.text.trim(),
  }));
}

/** The splitter may return parts outside a-e or numbers above 5; clamp them so the editor starts from savable values. */
export function normaliseDraftQuestions(qs: DraftQuestion[]): DraftQuestion[] {
  return qs.map((q) => ({
    ...q,
    q_no: Math.min(5, Math.max(1, Math.round(q.q_no) || 1)),
    part: normalisePart(q.part),
  }));
}

const ROMAN = ["i", "ii", "iii", "iv", "v"];

/** 'b' -> 'b', '(ii)' -> 'b', 'B' -> 'b'; anything else -> 'a'. */
export function normalisePart(part: string): string {
  const p = part.toLowerCase().replace(/[^a-z]/g, "");
  if (PARTS.includes(p as (typeof PARTS)[number])) return p;
  const r = ROMAN.indexOf(p);
  return r >= 0 ? PARTS[r] : "a";
}

const FILE_PATH = /^papers\/[0-9a-f-]{36}\/\d{1,2}\.(pdf|png|jpg|webp)$/;
const SOURCES = ["pdf-text", "byok", "ocr"] as const;

export type SubmitShape = {
  subjectId: number; exam: string; year: number; files: string[]; source: string; needsCleanup: boolean; questions: DraftQuestion[];
};

/** Server-side re-check of what the browser sends (a server action is a public POST endpoint). */
export function checkSubmission(raw: unknown): { ok: SubmitShape } | { error: string } {
  const r = raw as Partial<SubmitShape> | null;
  if (!r || typeof r !== "object") return { error: "Bad request." };
  if (!Number.isInteger(r.subjectId) || (r.subjectId as number) < 1) return { error: "Bad subject." };
  if (!Array.isArray(r.files) || !r.files.length || r.files.length > 20 || !r.files.every((f) => typeof f === "string" && FILE_PATH.test(f))) {
    return { error: "Attach the photos or PDF of the paper." };
  }
  if (!SOURCES.includes(r.source as (typeof SOURCES)[number])) return { error: "Bad source." };
  if (!Array.isArray(r.questions)) return { error: "Bad questions." };
  const questions = cleanQuestions(r.questions.map((q) => ({
    q_no: Number(q?.q_no), part: String(q?.part ?? ""), is_or: Boolean(q?.is_or),
    marks: q?.marks == null ? null : Number(q.marks), text: String(q?.text ?? ""),
  })));
  const exam = String(r.exam ?? "").trim();
  const year = typeof r.year === "number" ? r.year : null;
  const errs = validatePaper({ exam, year, questions });
  if (errs.length) return { error: errs.join(" ") };
  return { ok: { subjectId: r.subjectId as number, exam, year: year!, files: r.files, source: r.source as string, needsCleanup: Boolean(r.needsCleanup), questions } };
}
