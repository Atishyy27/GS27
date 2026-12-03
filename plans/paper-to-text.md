# GS27: a student uploads a paper, it becomes text (his goal, 3-4 Dec 2026)

Goal in his words: "upload new papers as OCR text so nobody has to open anything; choose branch, sem, subject and
start learning; for the students by the students". Branch -> sem -> subject browsing already exists
(`/library/[branch]/[sem]` -> `/library/s/[id]`). This plan adds paper -> text.

## Measured first (3 Dec 2026, scripts/ocr-measure.cjs)
Tesseract.js (the free in-browser OCR) on 5 real SGSITS paper photos (8 pages, 40 questions), scored against the
hand-typed verbatim text in the packs: 77.6% of prose words recovered, 25 of 40 questions at >= 90%; equations are
garbled and table borders/paper texture become junk lines. 2x upscale + autocontrast: 77.4%, 27 of 40 (no real gain).
Fixtures: `apps/web/tests/fixtures/ocr/*.tesseract.txt` (real OCR output) and `*.truth.json` (verbatim questions).

Red team (2 Haiku, 4 Dec): the counter reproduced 77.6% and 25/40 exactly; the metric is recall-only (junk is free)
and the average hides the weak MSTs (50%, 57%). The skeptic: holds with caveats, table-line removal and layout modes
were never tried. Tried them (4 Dec, OpenCV: 2x upscale, adaptive threshold, erase horizontal/vertical runs >= 80 px,
median 3): **84.7% prose words, 29 of 40 questions >= 90%**, MST-1 50% -> 95.6%. Layout mode 4 is worse (67.8% raw,
83.6% with line removal); mode 6 is the tesseract.js default. So: line removal goes into the free path (phase 1.5,
in-browser canvas version, no OpenCV); maths stays garbled, so the BYOK path remains the one for photos.

Decision: three extraction paths, best first.
1. PDF with a text layer -> pdf.js text (exact).
2. Photo or scanned PDF + the student's own AI key (BYOK, his 18 Nov decision) -> a vision model transcribes it straight
   into structured questions with LaTeX. The key lives only in the student's browser (localStorage) and the request
   goes browser -> provider directly. GS27's server never sees the key and GS27 pays nothing.
3. No key -> Tesseract.js in the browser as a rough draft, marked "needs cleanup", which the student fixes on the
   confirm screen.
Every path ends on the same confirm screen; nothing is published until a moderator approves.

## Phase 1: the libraries (no UI, no database)  [agent]
Directory `apps/web/src/lib/paper/`. Browser-safe TypeScript, no server imports.
- `types.ts`: `PaperDraft = { header: { code: string|null; exam: string|null; year: number|null }; questions: DraftQuestion[];
  source: "pdf-text"|"byok"|"ocr"; needsCleanup: boolean }`, `DraftQuestion = { q_no: number; part: string; is_or: boolean;
  marks: number|null; text: string }` (fields match `questions` in supabase/migrations/0012_pyq.sql; part 'a' when none).
- `split.ts`: `splitPaper(text: string): PaperDraft` (source and needsCleanup set by the caller). Rule-based, tolerant:
  question starts like `1.` `Q1` `Q.1` `Q 1` `2.,` at line start, parts `(a)` `a)` `(i)`, an `OR` line marks the next
  question/part `is_or`, marks as a trailing integer in a marks column or `[7]` `(7 marks)`. Drop junk lines (mostly
  non-letters, or under 40% letters). Header: code `[A-Z]{2}\s?\d{5}`, year 20xx, exam name from lines with
  MST|Mid Sem|End|Examination.
- `pdf.ts`: `pdfText(file: File): Promise<{ text: string; pages: number; hasText: boolean }>` using `pdfjs-dist`
  (read its docs for the worker setup under Next; lazy `import()` so it is not in the main bundle). `hasText` false when
  under ~40 characters per page (a scan) -> caller renders pages to images: `pdfPageImages(file): Promise<Blob[]>`.
- `ocr.ts`: `ocrImages(images: Blob[], onProgress?): Promise<string>` with `tesseract.js` (lazy import, one worker,
  English, terminate after).
- `byok.ts`: `transcribe(provider: "gemini", key: string, images: Blob[]): Promise<PaperDraft>`. Read the current
  Gemini API docs (ai.google.dev) first: pick the current free-tier Flash model, send the images inline, ask for JSON
  matching `PaperDraft` via the structured-output / response schema feature, maths as LaTeX `$...$`. Validate the reply
  shape before returning; throw a readable error on 400/401/403/429. Key helpers: `getKey()/setKey()/clearKey()` on
  localStorage key `gs27:byok:gemini`.
- `index.ts`: `extractPaper(files: File[], opts: { key?: string; onProgress? }): Promise<PaperDraft>` choosing the path
  above.

Tests (vitest, `apps/web/tests/paper-*.test.ts`):
- split on a clean printed-format text built from each `*.truth.json` (write the builder in the test: "Q1 (a) text 7",
  "OR" lines, MST style "1. text 4"): every question found with the right q_no, part, is_or, marks; text contains the
  first 30 characters of the truth text.
- split on each real `*.tesseract.txt`: print found-vs-truth counts per fixture; assert at least 60% of truth
  questions found with the right q_no (record the real numbers in the progress log, do not tune the threshold to pass).
- byok: mock `fetch`; assert the request goes to the Google endpoint with the key only in the request (header or query
  as the docs say), images inline, schema present; a malformed reply throws; 429 gives a readable message.
- pdf/ocr: unit-test the pure parts only (text-density check). No network in tests.

Checks before done: `pnpm typecheck`, `pnpm lint`, `pnpm test`, `pnpm build` all exit 0. Bundle: the main
`/library` route must not grow by more than 10 kB (pdfjs and tesseract are lazy).

## Phase 1.5: line removal before OCR  [after phase 1]
`src/lib/paper/clean.ts`: `cleanForOcr(img: Blob): Promise<Blob>` on a canvas: grayscale, 2x upscale, local
(adaptive) threshold, erase dark horizontal and vertical runs of 80+ px (scaled), 3x3 median. `ocr.ts` runs it first.
Check: re-run scripts/ocr-measure.cjs logic on the cleaned output; target the 84.7% / 29 of 40 measured with OpenCV.

## Phase 2: the flow  [after phase 1 is reviewed]
- Migration `0017_paper_review.sql`: `papers.status` ('pending','published','rejected') default 'pending'; select
  policy: published, or created_by = auth.uid(), or is_mod_of(college_id); questions follow their paper. Students insert
  only 'pending'.
- `/library/s/[id]/add-paper`: pick files -> extract (progress) -> confirm screen (editable question list, add/remove,
  marks, OR, header) -> save through the DataSource (`savePaper`), mock in tests.
- `/mod`: pending papers list, side by side with the uploaded image, approve or reject.
- Settings: paste/clear your own AI key, with one line on where it goes.
- Browser tests on the mock: upload a fixture, confirm, appears as pending; mod approves; it shows on the subject page.

## Phase 3: go live  [blocked: Supabase project]
The old project (created ~17 Oct) no longer resolves in DNS: deleted or paused away. A new one is needed; creating it
on his account needs his OK (auto mode blocked it on 4 Dec).
