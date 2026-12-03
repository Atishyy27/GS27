# Stage C: IT and EI syllabus seeds, progress log

2026-12-04 03:11 IST | read plans/sgsits-sources.md, gen_syllabus_seed.py, mech pilot JSON, 0015, syllabus-seed.test.ts, review 12.4 | DONE | branch super-site
2026-12-04 03:11 IST | list syllabus files from the downloads API (2 requests) | DONE | IT: 6 files, semester 3..8, academic_year 2026-27; EI: 3 files (II, III, IV year Sem-A, July-Dec 2026), semester field null
2026-12-04 03:12 IST | download 9 PDFs once into scratchpad/it-ei-agent/pdf | DONE | 9 files, IT 0.44-0.82 MB, EI 6.2-11.1 MB
2026-12-04 03:12 IST | text-layer check with pypdf | DONE | IT: clean text on all 119 pages; EI: 0 characters on all 51 pages (scans)
2026-12-04 03:14 IST | IT: parse PyMuPDF text into subjects and units; replace U+FFFD from PyMuPDF with the character pypdf reads at the same spot | DONE | 43 subjects, all 5 units, 215 units; header L-T-P and credits read by hand from each table
2026-12-04 03:15 IST | IT: page images for the two unclear tables (II B p9, III A p15) | DONE | IT28841 L blank, T 2, P 2, credit 3; IT38452 P 2, credit 1
2026-12-04 03:16 IST | EI: read all 51 page images (contact sheets at 45 dpi to find subject pages, 130-150 dpi to read) | DONE | 14 subjects with a printed code, 65 units; 4 subjects left out because the PDF masks the code (MA****** Applied Mathematics, EI xxx Microprocessor & Microcontroller system, EI-47xxx Fiber Optics & Photonics, EI47XXX Internet of Things)
2026-12-04 03:19 IST | build syllabus-it-2026.json and syllabus-ei-2026.json | DONE | IT 43 (sem 3:4, 4:6, 5:6, 6:6, 7:11, 8:10); EI 14 (sem 3:4, 5:6, 7:4)
2026-12-04 03:19 IST | generate 0021_seed_syllabus_it.sql and 0022_seed_syllabus_ei.sql with the unchanged generator | DONE | IT 43 subjects 215 units; EI 14 subjects 65 units
2026-12-04 03:20 IST | tests/syllabus-it-ei.test.ts | DONE | 14 tests pass
2026-12-04 03:21 IST | spot-check 3 IT + 3 EI subjects from page images (code, name, semester, unit 1) | DONE | IT48302, IT38001, IT48052, EI27012, EI27514, EI27013 all match
2026-12-04 03:22 IST | pnpm typecheck / lint / test | DONE | exit 0 / 0 (2 old warnings) / 0 (142 passed, 1 expected fail)
