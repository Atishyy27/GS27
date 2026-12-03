"use client";

import Link from "next/link";
import { useState } from "react";
import { extractPaper, type DraftQuestion, type PaperSource } from "@/lib/paper";
import { getKey } from "@/lib/paper/byok";
import {
  PARTS, addQuestion, cleanQuestions, moveQuestion, normaliseDraftQuestions, parseMarks, removeQuestion, updateQuestion, validatePaper,
} from "@/lib/paper-edit";

export type SubmitPaperInput = {
  subjectId: number; exam: string; year: number; files: string[]; source: PaperSource; needsCleanup: boolean; questions: DraftQuestion[];
};
export type SubmitPaperResult = { id?: number; error?: string };

const MAX_FILES = 20;
const MAX_BYTES = 25 * 1024 * 1024; // the library bucket limit (0001_init.sql)
const TYPES: Record<string, string> = { "application/pdf": "pdf", "image/png": "png", "image/jpeg": "jpg", "image/webp": "webp" };

export const PATH_LABEL: Record<PaperSource, string> = {
  "pdf-text": "Read from the PDF text",
  byok: "Read by your AI key",
  ocr: "Rough draft from free OCR: please check every line",
};

function extOf(f: File): string | null {
  if (TYPES[f.type]) return TYPES[f.type];
  const m = /\.(pdf|png|jpe?g|webp)$/i.exec(f.name);
  return m ? m[1].toLowerCase().replace("jpeg", "jpg") : null;
}

type Step = "pick" | "reading" | "confirm" | "saving" | "done";

export default function AddPaperForm({ subjectId, subjectCode, mock = false, submitAction, doneHref, doneLabel }: {
  subjectId: number; subjectCode: string | null; mock?: boolean;
  submitAction: (input: SubmitPaperInput) => Promise<SubmitPaperResult>;
  doneHref: string; doneLabel: string;
}) {
  const [step, setStep] = useState<Step>("pick");
  const [files, setFiles] = useState<File[]>([]);
  const [progress, setProgress] = useState<{ stage: string; progress: number }>({ stage: "", progress: 0 });
  const [source, setSource] = useState<PaperSource>("ocr");
  const [needsCleanup, setNeedsCleanup] = useState(false);
  const [code, setCode] = useState("");
  const [exam, setExam] = useState("");
  const [year, setYear] = useState("");
  const [qs, setQs] = useState<DraftQuestion[]>([]);
  const [errors, setErrors] = useState<string[]>([]);

  function pick(list: FileList | null) {
    if (!list) return;
    const picked = [...files, ...Array.from(list)];
    const bad = picked.find((f) => !extOf(f));
    if (bad) return setErrors([`${bad.name}: only PDF, PNG, JPG or WEBP.`]);
    const big = picked.find((f) => f.size > MAX_BYTES);
    if (big) return setErrors([`${big.name} is over 25 MB.`]);
    if (picked.length > MAX_FILES) return setErrors([`At most ${MAX_FILES} files.`]);
    setErrors([]);
    setFiles(picked);
  }

  async function read() {
    if (!files.length) return setErrors(["Choose at least one photo or PDF."]);
    setErrors([]);
    setStep("reading");
    setProgress({ stage: "starting", progress: 0 });
    try {
      const draft = await extractPaper(files, { key: getKey() ?? undefined, onProgress: setProgress });
      setSource(draft.source);
      setNeedsCleanup(draft.needsCleanup);
      setCode(draft.header.code ?? subjectCode ?? "");
      setExam(draft.header.exam ?? "");
      setYear(draft.header.year ? String(draft.header.year) : "");
      setQs(draft.questions.length ? normaliseDraftQuestions(draft.questions) : addQuestion([]));
      setStep("confirm");
    } catch (e) {
      setErrors([`Could not read the files: ${e instanceof Error ? e.message : "unknown error"}. You can type the questions in instead.`]);
      setStep("pick");
    }
  }

  function typeIt() {
    setSource("ocr");
    setNeedsCleanup(true);
    setCode(subjectCode ?? "");
    setQs(addQuestion([]));
    setErrors([]);
    setStep("confirm");
  }

  async function submit() {
    const yearNum = /^\d{4}$/.test(year.trim()) ? Number(year.trim()) : null;
    const clean = cleanQuestions(qs);
    const errs = validatePaper({ exam, year: yearNum, questions: clean });
    if (!files.length) errs.push("Attach the photos or PDF of the paper, so a moderator can check it.");
    if (errs.length) return setErrors(errs);
    setErrors([]);
    setStep("saving");

    const folder = `papers/${crypto.randomUUID()}`;
    const paths = files.map((f, i) => `${folder}/${i + 1}.${extOf(f)}`);
    if (!mock) {
      const { createClient } = await import("@/lib/supabase/client");
      const supabase = createClient();
      for (let i = 0; i < files.length; i++) {
        const up = await supabase.storage.from("library").upload(paths[i], files[i], { contentType: files[i].type || undefined });
        if (up.error) {
          setErrors([`Upload of ${files[i].name} failed: ${up.error.message}`]);
          return setStep("confirm");
        }
      }
    }
    const res = await submitAction({ subjectId, exam: exam.trim(), year: yearNum!, files: paths, source, needsCleanup, questions: clean })
      .catch((e: unknown) => ({ error: e instanceof Error ? e.message : "Saving failed." }) as SubmitPaperResult);
    if (res.error) {
      setErrors([res.error]);
      return setStep("confirm");
    }
    setStep("done");
  }

  const input = "w-full min-w-0 rounded-lg border border-white/15 bg-bg px-3 py-2 text-sm text-fg";

  if (step === "done") {
    return (
      <section className="mt-6 rounded-2xl border border-good/30 bg-good/5 p-5">
        <h2 className="font-bold">Sent for review</h2>
        <p className="mt-2 text-sm text-dim">A moderator checks it against your photos before it shows on the subject page. Thanks for adding it.</p>
        <Link href={doneHref} className="mt-3 inline-block text-sm text-accent hover:underline">{doneLabel}</Link>
      </section>
    );
  }

  if (step === "pick" || step === "reading") {
    const reading = step === "reading";
    return (
      <section className="mt-6 flex flex-col gap-4 rounded-2xl border border-white/10 bg-card p-4 sm:p-5">
        <label className="flex flex-col gap-2 text-sm text-dim">Photos or PDF of the paper, in page order
          <input type="file" multiple disabled={reading} accept=".pdf,.png,.jpg,.jpeg,.webp,application/pdf,image/png,image/jpeg,image/webp"
            onChange={(e) => { pick(e.target.files); e.target.value = ""; }} className="w-full min-w-0 text-sm text-dim" />
        </label>
        {files.length > 0 && (
          <ol className="flex flex-col gap-2" aria-label="Chosen files">
            {files.map((f, i) => (
              <li key={`${f.name}-${i}`} className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-sm">
                <span className="text-faint">{i + 1}.</span>
                <span className="min-w-0 flex-1 truncate">{f.name}</span>
                <button type="button" disabled={reading || i === 0} onClick={() => setFiles(moveItem(files, i, -1))} aria-label={`Move ${f.name} up`} className="px-1 text-dim disabled:opacity-30">↑</button>
                <button type="button" disabled={reading || i === files.length - 1} onClick={() => setFiles(moveItem(files, i, 1))} aria-label={`Move ${f.name} down`} className="px-1 text-dim disabled:opacity-30">↓</button>
                <button type="button" disabled={reading} onClick={() => setFiles(files.filter((_, j) => j !== i))} aria-label={`Remove ${f.name}`} className="px-1 text-dim hover:text-accent">✕</button>
              </li>
            ))}
          </ol>
        )}
        {reading ? (
          <div>
            <p className="text-sm text-dim">Reading the paper… <span className="text-faint">{progress.stage}</span></p>
            <div role="progressbar" aria-label="Reading progress" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(progress.progress * 100)}
              className="mt-2 h-2 w-full overflow-hidden rounded-full bg-white/10">
              <div className="h-full bg-accent transition-all" style={{ width: `${Math.round(Math.min(1, Math.max(0, progress.progress)) * 100)}%` }} />
            </div>
          </div>
        ) : (
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={read} disabled={!files.length} className="rounded-lg bg-accent px-4 py-2 text-sm font-bold text-bg disabled:opacity-50">Read the paper</button>
            <button type="button" onClick={typeIt} className="rounded-lg border border-white/15 px-4 py-2 text-sm text-dim hover:text-fg">Type it in myself</button>
          </div>
        )}
        <p className="text-xs text-faint">
          A PDF with real text is read exactly. Photos are read by your own AI key if you saved one, otherwise by free OCR as a rough draft.{" "}
          <Link href="/me" className="text-accent hover:underline">How to add your own AI key</Link>
        </p>
        <Errors errors={errors} />
      </section>
    );
  }

  const saving = step === "saving";
  return (
    <section className="mt-6 flex flex-col gap-4 rounded-2xl border border-white/10 bg-card p-4 sm:p-5">
      <p className={`text-sm font-semibold ${needsCleanup ? "text-accent" : "text-good"}`}>{PATH_LABEL[source]}</p>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-[140px_1fr_100px]">
        <label className="flex min-w-0 flex-col gap-1 text-xs text-dim">Subject code
          <input value={code} onChange={(e) => setCode(e.target.value)} maxLength={20} className={input} />
        </label>
        <label className="flex min-w-0 flex-col gap-1 text-xs text-dim">Exam
          <input value={exam} onChange={(e) => setExam(e.target.value)} maxLength={120} placeholder="End-sem Nov-Dec 2025" className={input} />
        </label>
        <label className="flex min-w-0 flex-col gap-1 text-xs text-dim">Year
          <input value={year} onChange={(e) => setYear(e.target.value)} inputMode="numeric" maxLength={4} placeholder="2025" className={input} />
        </label>
      </div>
      {subjectCode && code.trim() && code.replace(/\s/g, "").toUpperCase() !== subjectCode.toUpperCase() && (
        <p className="text-xs text-accent">The paper says {code}, but this subject is {subjectCode}. Check it is the right subject.</p>
      )}

      <ol className="flex flex-col gap-3" aria-label="Questions">
        {qs.map((q, i) => {
          const n = i + 1;
          return (
            <li key={i} className="rounded-xl border border-white/10 p-3">
              <div className="flex flex-wrap items-end gap-2">
                <label className="flex flex-col gap-1 text-xs text-dim">Q
                  <select aria-label={`Number of question ${n}`} value={q.q_no} onChange={(e) => setQs(updateQuestion(qs, i, { q_no: Number(e.target.value) }))} className={input}>
                    {[1, 2, 3, 4, 5].map((x) => <option key={x} value={x}>{x}</option>)}
                  </select>
                </label>
                <label className="flex flex-col gap-1 text-xs text-dim">Part
                  <select aria-label={`Part of question ${n}`} value={q.part} onChange={(e) => setQs(updateQuestion(qs, i, { part: e.target.value }))} className={input}>
                    {PARTS.map((x) => <option key={x} value={x}>{x}</option>)}
                  </select>
                </label>
                <label className="flex w-20 flex-col gap-1 text-xs text-dim">Marks
                  <input aria-label={`Marks for question ${n}`} inputMode="numeric" value={q.marks ?? ""} maxLength={3}
                    onChange={(e) => setQs(updateQuestion(qs, i, { marks: parseMarks(e.target.value) }))} className={input} />
                </label>
                <label className="flex items-center gap-1 pb-2 text-xs text-dim">
                  <input type="checkbox" aria-label={`Question ${n} is an OR choice`} checked={q.is_or} onChange={(e) => setQs(updateQuestion(qs, i, { is_or: e.target.checked }))} /> OR
                </label>
                <div className="ml-auto flex gap-1 pb-1">
                  <button type="button" disabled={i === 0} onClick={() => setQs(moveQuestion(qs, i, -1))} aria-label={`Move question ${n} up`} className="px-1 text-dim disabled:opacity-30">↑</button>
                  <button type="button" disabled={i === qs.length - 1} onClick={() => setQs(moveQuestion(qs, i, 1))} aria-label={`Move question ${n} down`} className="px-1 text-dim disabled:opacity-30">↓</button>
                  <button type="button" onClick={() => setQs(removeQuestion(qs, i))} aria-label={`Remove question ${n}`} className="px-1 text-dim hover:text-accent">✕</button>
                </div>
              </div>
              <textarea aria-label={`Text of question ${n}`} value={q.text} rows={3} maxLength={4000}
                onChange={(e) => setQs(updateQuestion(qs, i, { text: e.target.value }))} className={`${input} mt-2`} />
              <button type="button" onClick={() => setQs(addQuestion(qs, i))} className="mt-1 text-xs text-accent hover:underline">+ Add a question below</button>
            </li>
          );
        })}
      </ol>
      {qs.length === 0 && <button type="button" onClick={() => setQs(addQuestion([]))} className="self-start text-sm text-accent hover:underline">+ Add a question</button>}

      <div className="flex flex-wrap gap-2">
        <button type="button" onClick={submit} disabled={saving} className="rounded-lg bg-accent px-4 py-2 text-sm font-bold text-bg disabled:opacity-50">
          {saving ? "Sending…" : "Send for review"}
        </button>
        <button type="button" disabled={saving} onClick={() => setStep("pick")} className="rounded-lg border border-white/15 px-4 py-2 text-sm text-dim hover:text-fg">Back to files</button>
      </div>
      <p className="text-xs text-faint">Nothing is public until a moderator approves it.</p>
      <Errors errors={errors} />
    </section>
  );
}

function moveItem<T>(xs: T[], i: number, dir: -1 | 1): T[] {
  const j = i + dir;
  if (j < 0 || j >= xs.length) return xs;
  const out = xs.slice();
  [out[i], out[j]] = [out[j], out[i]];
  return out;
}

function Errors({ errors }: { errors: string[] }) {
  if (!errors.length) return null;
  return (
    <ul role="alert" className="flex flex-col gap-1 text-sm text-accent">
      {errors.map((e, i) => <li key={i}>{e}</li>)}
    </ul>
  );
}
