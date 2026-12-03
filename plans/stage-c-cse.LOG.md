# Stage C, CSE syllabus 2023-24: progress log

2026-12-04 03:10 IST | read plans/sgsits-sources.md, gen_syllabus_seed.py, mech pilot JSON, 0015, syllabus-seed.test.ts, review 12.4 | DONE | branch super-site, no 0019/0020 present
2026-12-04 03:11 IST | download PDF (1 request to sgsits.ac.in) into scratchpad/cse-agent/pdf | DONE | HTTP 200, 1,676,408 bytes, 128 pages (footers say "of 136")
2026-12-04 03:11 IST | check text layer with pypdf | DONE | clean text (only lost fi ligatures, e.g. "veri able"); no images needed for extraction
2026-12-04 03:12 IST | find scheme table | DONE | none in the PDF; semester read from each page header (II Year Sem-A=3 ... IV Year Sem-B=8); I Year pages have no semester
2026-12-04 03:13 IST | list subject pages | DONE | 63 subject pages: 33 with a printed code, 30 electives with a blank code (CO 3____/CO 4____), kept out of the seed and listed under "not_seeded"
2026-12-04 03:14 IST | extract 33 subjects (25 theory x 5 units, 8 practical-only with units []) | DONE | images checked for Cloud Computing (credits printed '-'), Cyber Security, IoT headers
2026-12-04 03:15 IST | write seed-data/syllabus-cse-2023-24.json and generate 0020 with the unchanged generator | DONE | "subjects 33", "units 125", 31 offering rows
2026-12-04 03:16 IST | pnpm typecheck / lint / test (apps/web) | DONE | exit 0 / 0 (2 old warnings) / 0 (12 files, 113 passed, 1 expected fail)
2026-12-04 03:16 IST | spot-check 5 random subjects from page images (seed 20261204) | DONE | CO10507 p2, CO24009 p8, CO34554 p37, CO34298 p55, CO44706 p119: code, name, semester, L-T-P, credits, unit 1 all match
