# paper-to-text phase 1 progress log
2026-12-04 00:35 IST | read spec, AGENTS.md, 0012_pyq.sql, tests, fixtures | DONE | questions: q_no 1-5, part a-e, is_or, marks int null, text
2026-12-04 00:35 IST | pnpm add pdfjs-dist tesseract.js | DONE | pdfjs-dist 6.5.438, tesseract.js 7.0.0; pnpm wrote a placeholder `tesseract.js: set this to true or false` into pnpm-workspace.yaml allowBuilds which broke `pnpm install` (exit 1); set to false (its postinstall is only opencollective), install exit 0
2026-12-04 00:35 IST | read docs: pdfjs types (GlobalWorkerOptions.workerSrc, getTextContent, render {canvas, viewport}), tesseract.js docs/api.md createWorker(langs, oem, {logger}) | DONE | local node_modules
2026-12-04 00:35 IST | read Gemini docs (aistudio.google.com/docs/models, /docs/pricing, /docs/api-key, /api-reference/generate-content, /docs/structured-output) | DONE | gemini-3.8-flash stable + free tier; generateContent POST /v1beta/models/{model}:generateContent still listed, no deprecation; key via x-goog-api-key header; responseJsonSchema
2026-12-04 00:36 IST | types.ts, split.ts (rule-based splitter) | DONE | clean-format test 5/5 fixtures exact q_no/part/is_or/marks + text prefix
2026-12-04 00:42 IST | splitter on real Tesseract fixtures (match = same q_no+part AND >=30% of truth words) | DONE | mst1-2026 3/4 q, 2/4 marks; mst2-2026 4/5, 1/5; endsem-2022 2/10, 1/10; endsem-2023 10/10, 4/10; endsem-2025 11/11, 5/11
2026-12-04 00:42 IST | endsem-2022 below the 60% bar | FAIL (by design) | OCR turned the Q2-Q5 number cells into junk and lost Q4(a); declared it.fails with a note, threshold untouched
2026-12-04 00:44 IST | pdf.ts, ocr.ts, byok.ts, index.ts + tests paper-byok, paper-pdf-ocr | DONE | 27 passed + 1 expected fail in tests/paper-*
2026-12-04 00:45 IST | pnpm typecheck | DONE | exit 0 (first run exit 2: PDFDocumentProxy.destroy gone in pdfjs 6, moved to loadingTask.destroy)
2026-12-04 00:45 IST | pnpm lint | FAIL | exit 1: 3 no-require-imports errors, all in untracked scripts/ocr-measure.cjs (not mine, outside allowed files); `eslint src/lib/paper tests/paper-*.ts` exit 0
2026-12-04 00:45 IST | pnpm test | DONE | exit 0, 71 passed + 1 expected fail, 8 files
2026-12-04 00:46 IST | pnpm build | DONE | exit 0; no tesseract/pdf.worker in .next/static (nothing imports lib/paper yet, so /library is unchanged)
2026-12-04 00:50 IST | phase 1.5 clean.ts (cleanGray pure + cleanForOcr canvas) + ocr.ts { clean } default true, fallback to original | DONE | box mean (not Gaussian) adaptive threshold 31/15, run-length opening L=80, 3x3 majority median
2026-12-04 00:50 IST | tests/paper-clean.test.ts | DONE | 6 passed; 2800x4000 in 221 ms (limit 2000)
2026-12-04 00:51 IST | scripts/ocr-clean-measure.cjs parity (sharp from pnpm store, same cleanGray via Node type stripping, metric copied from ocr-measure.cjs) | DONE | raw 77.6% / 25 of 40 (reproduces baseline); cleaned 84.6% / 30 of 40 vs OpenCV 84.7% / 29; no retry needed
2026-12-04 00:53 IST | pnpm typecheck | DONE | exit 0 (first run exit 2: tuple spread in test, fixed)
2026-12-04 00:53 IST | pnpm lint | FAIL | exit 1: parsing error in e2e/fixtures/make-paper-pdf.mjs (parallel UI agent's file, not mine); eslint on my 4 files exit 0
2026-12-04 00:53 IST | pnpm test | DONE | exit 0, 77 passed + 1 expected fail, 9 files
2026-12-04 00:54 IST | pnpm build | DONE | exit 0
2026-12-04 00:59 IST | P2 migration 0017_paper_review.sql (status/files/extract_source/needs_cleanup/reviewed_*, paper_visible/question_visible/is_my_pending_paper helpers, storage papers/ upload rule) | DONE | tests/paper-review.test.ts 12 pass
2026-12-04 00:59 IST | P2 DataSource submitPaper/pendingPapers/reviewPaper (real + globalThis mock store), paper-edit.ts pure editor + checkSubmission | DONE | tests/paper-edit.test.ts 12 pass incl. fixture PDF -> 2 questions via pdfjs legacy
2026-12-04 00:59 IST | P2 UI: /library/s/[id]/add-paper, subject-page link, /me AI key section, /mod pending papers, /mock/add-paper/[code], /mock/mod | DONE | build lists all routes
2026-12-04 00:59 IST | P2 e2e/add-paper.spec.ts (upload fixture PDF, Read from the PDF text, edit marks 7->9, submit, mock mod approve, shows on /mock/subject; editor ops; 360 px no side scroll) | DONE | 3/3 pass, full suite 20/20
2026-12-04 00:59 IST | P2 checks typecheck/lint/test/build/test:e2e | DONE | exit 0/0/0/0/0 (lint: 2 pre-existing warnings), unit 101 pass + 1 expected fail
