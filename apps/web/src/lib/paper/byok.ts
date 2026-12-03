// Bring-your-own-key transcription: the student's own Gemini key, kept only in their browser (localStorage).
// The request goes browser -> Google directly; GS27's server never sees the key.
// API shape from the Gemini API reference (aistudio.google.com/api-reference/generate-content, read 4 Dec 2026):
// POST /v1beta/models/{model}:generateContent, key in the x-goog-api-key header, images as inlineData parts,
// JSON output via generationConfig.responseMimeType + responseJsonSchema.
import type { DraftQuestion, PaperDraft } from "./types";

export const GEMINI_MODEL = "gemini-3.8-flash"; // stable Flash with a free tier (aistudio.google.com/docs/models, /docs/pricing)
export const GEMINI_ENDPOINT = `https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent`;
export const KEY_STORAGE = "gs27:byok:gemini";

export type Provider = "gemini";

function storage(): Storage | null {
  try {
    return typeof window !== "undefined" && window.localStorage ? window.localStorage : null;
  } catch {
    return null; // storage blocked (private mode, sandboxed frame)
  }
}

export function getKey(): string | null {
  return storage()?.getItem(KEY_STORAGE) ?? null;
}

export function setKey(key: string): void {
  const k = key.trim();
  if (k) storage()?.setItem(KEY_STORAGE, k);
}

export function clearKey(): void {
  storage()?.removeItem(KEY_STORAGE);
}

/** JSON Schema for the reply: the PaperDraft fields the model fills (source/needsCleanup are set here). */
export const PAPER_SCHEMA = {
  type: "object",
  properties: {
    header: {
      type: "object",
      properties: {
        code: { type: ["string", "null"], description: "Subject code like ME46327, no space" },
        exam: { type: ["string", "null"], description: "Exam name as printed, e.g. MST-1 or End Sem Examination" },
        year: { type: ["integer", "null"] },
      },
      required: ["code", "exam", "year"],
    },
    questions: {
      type: "array",
      items: {
        type: "object",
        properties: {
          q_no: { type: "integer", minimum: 1, maximum: 5 },
          part: { type: "string", enum: ["a", "b", "c", "d", "e"] },
          is_or: { type: "boolean", description: "true when this question or part is printed after an OR line" },
          marks: { type: ["integer", "null"] },
          text: { type: "string", description: "Verbatim question text; maths as LaTeX between $...$" },
        },
        required: ["q_no", "part", "is_or", "marks", "text"],
      },
    },
  },
  required: ["header", "questions"],
} as const;

const PROMPT = [
  "These images are pages of one university exam question paper.",
  "Transcribe every question verbatim into the JSON schema.",
  "q_no is the question number (1-5); part is its sub-part letter, 'a' when the question has no parts.",
  "Set is_or true for a question or part printed right after an OR line (an internal choice).",
  "marks is the number in the marks column, or null if none is printed.",
  "Write mathematics as LaTeX between $...$ and tables as plain rows. Leave out the CO, BL and PI columns.",
].join(" ");

async function toBase64(blob: Blob): Promise<string> {
  const bytes = new Uint8Array(await blob.arrayBuffer());
  let bin = "";
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

function httpError(status: number, detail: string): Error {
  const tail = detail ? ` (Google said: ${detail})` : "";
  if (status === 400) return new Error(`Gemini could not read this request (400). The images may be too large or the key malformed${tail}.`);
  if (status === 401 || status === 403)
    return new Error(`Gemini did not accept your API key (${status}). Check the key in Settings, or make a new one in Google AI Studio${tail}.`);
  if (status === 429) return new Error(`Gemini's rate limit for your key was reached (429). Wait a minute and try again${tail}.`);
  return new Error(`Gemini request failed (${status})${tail}.`);
}

/** Check the model's JSON against the PaperDraft shape; throws on anything that does not fit. */
export function parseDraft(value: unknown): Pick<PaperDraft, "header" | "questions"> {
  const bad = (why: string) => new Error(`Gemini's reply was not a usable paper: ${why}.`);
  if (!value || typeof value !== "object") throw bad("not an object");
  const v = value as Record<string, unknown>;
  const h = v.header as Record<string, unknown> | undefined;
  if (!h || typeof h !== "object") throw bad("no header");
  const strOrNull = (x: unknown) => x === null || x === undefined || typeof x === "string";
  if (!strOrNull(h.code) || !strOrNull(h.exam)) throw bad("header code/exam not text");
  if (!(h.year === null || h.year === undefined || Number.isInteger(h.year))) throw bad("header year not a number");
  if (!Array.isArray(v.questions)) throw bad("no question list");
  const questions: DraftQuestion[] = v.questions.map((raw, i) => {
    const q = raw as Record<string, unknown>;
    if (!q || typeof q !== "object") throw bad(`question ${i + 1} is not an object`);
    if (!Number.isInteger(q.q_no) || (q.q_no as number) < 1 || (q.q_no as number) > 5) throw bad(`question ${i + 1} has no q_no 1-5`);
    if (typeof q.part !== "string" || !/^[a-e]$/.test(q.part)) throw bad(`question ${i + 1} has no part a-e`);
    if (typeof q.is_or !== "boolean") throw bad(`question ${i + 1} has no is_or`);
    if (!(q.marks === null || q.marks === undefined || Number.isInteger(q.marks))) throw bad(`question ${i + 1} marks not a number`);
    if (typeof q.text !== "string" || !q.text.trim()) throw bad(`question ${i + 1} has no text`);
    return { q_no: q.q_no as number, part: q.part, is_or: q.is_or, marks: (q.marks as number | null) ?? null, text: q.text.trim() };
  });
  return {
    header: { code: (h.code as string | null) ?? null, exam: (h.exam as string | null) ?? null, year: (h.year as number | null) ?? null },
    questions,
  };
}

export async function transcribe(provider: Provider, key: string, images: Blob[]): Promise<PaperDraft> {
  if (provider !== "gemini") throw new Error(`Unknown provider ${provider as string}`);
  if (!key.trim()) throw new Error("No Gemini API key set.");
  if (!images.length) throw new Error("No pages to transcribe.");

  const parts: unknown[] = [{ text: PROMPT }];
  for (const img of images) parts.push({ inlineData: { mimeType: img.type || "image/jpeg", data: await toBase64(img) } });

  const res = await fetch(GEMINI_ENDPOINT, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-goog-api-key": key.trim() },
    body: JSON.stringify({
      contents: [{ role: "user", parts }],
      generationConfig: { responseMimeType: "application/json", responseJsonSchema: PAPER_SCHEMA },
    }),
  });

  if (!res.ok) {
    let detail = "";
    try {
      const body = (await res.json()) as { error?: { message?: string } };
      detail = body.error?.message ?? "";
    } catch {
      /* no JSON body */
    }
    throw httpError(res.status, detail);
  }

  const body = (await res.json()) as {
    candidates?: { content?: { parts?: { text?: string }[] }; finishReason?: string }[];
    promptFeedback?: { blockReason?: string };
  };
  if (body.promptFeedback?.blockReason) throw new Error(`Gemini refused these images (${body.promptFeedback.blockReason}).`);
  const text = (body.candidates?.[0]?.content?.parts ?? []).map((p) => p.text ?? "").join("");
  if (!text) throw new Error(`Gemini returned no text${body.candidates?.[0]?.finishReason ? ` (${body.candidates[0].finishReason})` : ""}.`);

  let json: unknown;
  try {
    json = JSON.parse(text);
  } catch {
    throw new Error("Gemini's reply was not a usable paper: not valid JSON.");
  }
  const draft = parseDraft(json);
  return { ...draft, source: "byok", needsCleanup: false };
}
