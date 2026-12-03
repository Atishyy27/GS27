// Shapes for a paper turned into text, before it is saved. DraftQuestion mirrors public.questions
// (supabase/migrations/0012_pyq.sql): q_no 1-5, part 'a'-'e' ('a' when the question has no parts), is_or, marks, text.

export type QuestionPart = "a" | "b" | "c" | "d" | "e";

export type DraftQuestion = {
  q_no: number;
  part: string;
  is_or: boolean;
  marks: number | null;
  text: string;
};

export type PaperHeader = {
  code: string | null;
  exam: string | null;
  year: number | null;
};

export type PaperSource = "pdf-text" | "byok" | "ocr";

export type PaperDraft = {
  header: PaperHeader;
  questions: DraftQuestion[];
  source: PaperSource;
  needsCleanup: boolean;
};

export type ProgressFn = (info: { stage: string; progress: number }) => void;
