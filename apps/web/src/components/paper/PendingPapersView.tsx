import type { PendingPaper } from "@/lib/data/types";
import { ago } from "@/lib/time";

const SOURCE_LABEL: Record<string, string> = { "pdf-text": "PDF text", byok: "student's AI key", ocr: "free OCR" };

/** The mod queue of student-submitted papers. Approve/Reject post to a server action with paperId + decision. */
export default function PendingPapersView({ papers, error, reviewAction }: {
  papers: PendingPaper[]; error?: string | null; reviewAction: (formData: FormData) => Promise<void>;
}) {
  return (
    <section className="mt-8" aria-label="Pending papers">
      <h2 className="text-xl font-extrabold">Pending papers <span className="text-sm font-normal text-faint">({papers.length})</span></h2>
      {error && <p role="alert" className="mt-2 text-sm text-accent">Could not load pending papers: {error}</p>}
      {!error && !papers.length && <p className="mt-2 text-sm text-faint">No papers waiting for review.</p>}
      <ul className="mt-4 flex flex-col gap-4">
        {papers.map((p) => (
          <li key={p.id} className="rounded-2xl border border-white/10 bg-card p-4">
            <div className="flex flex-wrap items-center gap-2 text-xs text-dim">
              <span className="font-bold uppercase tracking-wide text-accent">paper #{p.id}</span>
              <span>{p.subjectName}</span>
              <span>·</span>
              <span className="text-fg">{p.exam} ({p.year})</span>
            </div>
            <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-faint">
              <span>by @{p.uploader ?? "unknown"}</span>
              <span>· read by {p.source ? SOURCE_LABEL[p.source] ?? p.source : "unknown"}</span>
              {p.needsCleanup && <span className="rounded-full bg-accent/15 px-2 py-0.5 font-semibold text-accent">needs cleanup</span>}
              <span>· {ago(p.createdAt)}</span>
            </div>
            <p className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-xs">
              {p.files.map((f, i) => (
                <a key={f.path} href={f.url} target="_blank" rel="noopener noreferrer" className="text-accent underline">original page {i + 1}</a>
              ))}
            </p>
            <ol className="mt-3 flex flex-col gap-2 border-t border-white/10 pt-3">
              {p.questions.map((q, i) => (
                <li key={i} className="text-sm">
                  <span className="font-semibold">Q{q.q_no}({q.part}){q.is_or ? " OR" : ""}</span>
                  {q.marks != null && <span className="ml-2 text-xs text-dim">{q.marks} marks</span>}
                  <p className="whitespace-pre-line break-words text-dim">{q.text}</p>
                </li>
              ))}
            </ol>
            <form action={reviewAction} className="mt-3 flex gap-2">
              <input type="hidden" name="paperId" value={p.id} />
              <button name="decision" value="published" className="rounded-lg bg-good px-3 py-1.5 text-sm font-bold text-bg">Approve</button>
              <button name="decision" value="rejected" className="rounded-lg border border-white/20 px-3 py-1.5 text-sm hover:border-accent hover:text-accent">Reject</button>
            </form>
          </li>
        ))}
      </ul>
    </section>
  );
}
