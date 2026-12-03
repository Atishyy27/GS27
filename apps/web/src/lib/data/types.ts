export type Solution = { body_md: string; version: number; status: string };

export type PastQuestion = {
  id: number; q_no: number; part: string; is_or: boolean; marks: number | null; unit: number | null; text: string;
  papers: { exam: string; year: number } | null; solutions: Solution[]; repeats: number;
};

export type SyllabusUnit = { no: number; text: string };

export type Syllabus = {
  id: number; branch: string; code: string; name: string; scheme_year: string; ltp: string | null; credits_total: number | null;
  prerequisites: string | null; units: SyllabusUnit[]; source_url: string | null; source_page: string | null; source_note: string | null;
};

/** One exam sitting of a subject code, from the college's published timetable (0019_exam_dates.sql). */
export type ExamDate = { code: string; exam: string; exam_date: string; session: string | null; source_url: string | null };

export type PaperStatus = "pending" | "published" | "rejected";

/** A student's checked paper, ready to save as pending. Mirrors PaperDraft (src/lib/paper/types.ts) plus where it goes. */
export type PaperSubmission = {
  subjectId: number;
  collegeId: number;
  userId: string;
  exam: string;
  year: number;
  /** storage paths of the originals in the library bucket, in page order */
  files: string[];
  source: "pdf-text" | "byok" | "ocr";
  needsCleanup: boolean;
  questions: { q_no: number; part: string; is_or: boolean; marks: number | null; text: string }[];
};

export type PendingPaper = {
  id: number; subjectId: number; subjectName: string; exam: string; year: number; status: PaperStatus;
  uploader: string | null; source: PaperSubmission["source"] | null; needsCleanup: boolean; createdAt: string;
  files: { path: string; url: string }[];
  questions: PaperSubmission["questions"];
};

/** Everything the library reads for the sections added in the 25 Nov review. One real implementation, one mock. */
export interface DataSource {
  pastQuestions(subjectId: number): Promise<PastQuestion[]>;
  syllabi(codes: string[], collegeId: number): Promise<Syllabus[]>;
  /** Exam dates of these codes at one college, earliest first. */
  examDates(codes: string[], collegeId: number): Promise<ExamDate[]>;
  /** Saves the paper as pending with its questions. Returns the new paper id. */
  submitPaper(input: PaperSubmission): Promise<{ id: number }>;
  /** Pending papers of one college, oldest first, for the mod queue. */
  pendingPapers(collegeId: number): Promise<PendingPaper[]>;
  /** A mod publishes or rejects a pending paper. */
  reviewPaper(paperId: number, status: "published" | "rejected", reviewerId: string): Promise<void>;
}

export type MockMode = "ok" | "empty" | "error" | "slow";
