# Stage C: end-sem timetable Nov-Dec 2026 -> exam dates and subject pages (progress log)

2026-12-04 03:20 IST | download timetable PDF (1 request to sgsits.ac.in) | DONE | 200, 3,897,115 bytes, 9 pages, CamScanner, no text layer
2026-12-04 03:20 IST | render pages at 200 dpi, read pass 1 | DONE | pages 1-6 B.Tech (+B.Pharm column), 7 MCA, 8-9 MBA; B.Tech cells print codes only, no names
2026-12-04 03:20 IST | pass 2 from 300 dpi half-table crops, diff | DONE | 1 disagreement (p1 EE 09-Dec EE22562 vs EC22562), resolved at 450 dpi: EC22562
2026-12-04 03:20 IST | seed-data/endsem-2026-11.json | DONE | 559 B.Tech rows, 24 uncertain; skipped B.Pharm 36, MCA 8, MBA 37 codes
2026-12-04 03:20 IST | gen_timetable_seed.py -> 0019_exam_dates.sql | DONE | 533 exam_dates codes from 535 certain rows; 535 offering rows, 0 named
2026-12-04 03:20 IST | data layer examDates + ExamDates card + both subject pages | DONE | types/real/mock, components/library/ExamDates.tsx
2026-12-04 03:20 IST | tests | DONE | tests/timetable-seed.test.ts 15 pass; e2e/exam-dates.spec.ts 5 pass
2026-12-04 03:20 IST | checks typecheck, lint, test, build, test:e2e | DONE | exit 0, 0, 0, 0, 0 (lint: 2 old warnings); vitest 128 pass; playwright 25 pass
