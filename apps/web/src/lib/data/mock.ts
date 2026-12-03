import type { DataSource, ExamDate, MockMode, PastQuestion, PendingPaper, Syllabus } from "./types";

// Synthetic fixtures: made-up questions and a made-up syllabus. No real student, file or exam content.
const QUESTIONS: PastQuestion[] = [
  {
    id: 1, q_no: 1, part: "a", is_or: false, marks: 2, unit: 1, text: "Sample question about a vehicle frame (unit 1).",
    papers: { exam: "End-sem Nov-Dec 2025", year: 2025 },
    solutions: [{ body_md: "**What it asks:** a sample.\n\n1. Step one\n\n**Answer:** sample", version: 1, status: "published" }], repeats: 1,
  },
  {
    id: 2, q_no: 1, part: "a", is_or: false, marks: 2, unit: 1, text: "Sample question about a vehicle frame (unit 1), older paper.",
    papers: { exam: "End-sem Nov-Dec 2024", year: 2024 }, solutions: [], repeats: 1,
  },
  {
    id: 3, q_no: 2, part: "c", is_or: true, marks: 7, unit: 2, text: "Sample long question about steering (unit 2).",
    papers: { exam: "End-sem Nov-Dec 2025", year: 2025 },
    solutions: [
      { body_md: "A suggestion that must never show.", version: 2, status: "suggested" },
      { body_md: "**Answer:** sample long answer", version: 1, status: "published" },
    ], repeats: 0,
  },
];

const SYLLABUS: Syllabus = {
  id: 1, branch: "Mech", code: "ME46018", name: "Sample Vehicle Engineering", scheme_year: "2023-24", ltp: "3-0-2", credits_total: 4,
  prerequisites: "ME 26005 and ME 36509",
  units: [1, 2, 3, 4, 5].map((no) => ({ no, text: `Sample topics for unit ${no}: one, two, three.` })),
  source_url: "https://example.org/sample-syllabus.pdf", source_page: "39", source_note: "Synthetic fixture.",
};

// The one real-shaped date: ME46018 sits on 18 Nov 2026 in the college timetable (seed-data/endsem-2026-11.json).
const EXAM_DATE: ExamDate = {
  code: "ME46018", exam: "End-sem Nov-Dec 2026", exam_date: "2026-11-18", session: "02:00 PM to 5:00 PM",
  source_url: "https://example.org/sample-timetable.pdf",
};

// Papers submitted through the mock flow. On globalThis so the add-paper action, the mock mod page and the mock subject
// page share one list in the same server process (route bundles may each load their own copy of this module).
type Store = { papers: PendingPaper[]; nextId: number };
const g = globalThis as typeof globalThis & { __gs27MockPapers?: Store };
function store(): Store {
  g.__gs27MockPapers ??= { papers: [], nextId: 1001 };
  return g.__gs27MockPapers;
}

/** Test helper: forget every mock-submitted paper. */
export function resetMockPapers() {
  g.__gs27MockPapers = { papers: [], nextId: 1001 };
}

const SUBJECT_NAMES: Record<number, string> = { 1: "Sample subject" };

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export function createMockSource(mode: MockMode = "ok", delayMs = 1500): DataSource {
  const gate = async () => {
    if (mode === "error") throw new Error("mock 500");
    if (mode === "slow") await wait(delayMs);
  };
  return {
    async pastQuestions(subjectId) {
      await gate();
      if (mode === "empty") return [];
      const submitted: PastQuestion[] = store().papers.filter((p) => p.status === "published" && p.subjectId === subjectId)
        .flatMap((p) => p.questions.map((q, i) => ({
          id: p.id * 100 + i, ...q, unit: null, papers: { exam: p.exam, year: p.year }, solutions: [], repeats: 0,
        })));
      return [...QUESTIONS, ...submitted];
    },
    async syllabi(codes) { await gate(); return mode === "empty" ? [] : codes.includes(SYLLABUS.code) ? [SYLLABUS] : []; },
    async examDates(codes) { await gate(); return mode === "empty" ? [] : codes.includes(EXAM_DATE.code) ? [EXAM_DATE] : []; },

    async submitPaper(input) {
      await gate();
      const s = store();
      // like 0017: duplicates are only refused among published papers, when a mod approves
      const id = s.nextId++;
      s.papers.push({
        id, subjectId: input.subjectId, subjectName: SUBJECT_NAMES[input.subjectId] ?? `subject #${input.subjectId}`,
        exam: input.exam, year: input.year, status: "pending", uploader: "mock-student", source: input.source,
        needsCleanup: input.needsCleanup, createdAt: new Date().toISOString(),
        files: input.files.map((path) => ({ path, url: `#${path}` })), questions: input.questions.map((q) => ({ ...q })),
      });
      return { id };
    },

    async pendingPapers() {
      await gate();
      return mode === "empty" ? [] : store().papers.filter((p) => p.status === "pending");
    },

    async reviewPaper(paperId, status) {
      await gate();
      const p = store().papers.find((x) => x.id === paperId && x.status === "pending");
      if (!p) throw new Error("Paper not found, already reviewed, or not your college.");
      if (status === "published" && store().papers.some((x) => x.id !== p.id && x.subjectId === p.subjectId && x.exam === p.exam && x.status === "published")) {
        throw new Error("A published paper for this exam already exists for this subject. Reject this one, or ask the uploader to fix the exam name.");
      }
      p.status = status;
    },
  };
}
