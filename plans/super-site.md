# GS27 super site: every course site moved into GS27 (his ask, 3 Dec 2026)

Goal: one GS27 site holds every subject of every branch. The standalone course sites (one Vercel project each)
move in and are retired. Approach (his pick, 3 Dec): staged. Stage A serves the old engine from GS27 unchanged;
stage B rebuilds it as GS27 pages one part at a time, the old engine kept as the fallback until each part matches.

## Stage A: one site (done 3 Dec, branch super-site)
- `apps/web/scripts/import_study_sites.py` copies the clean deployed copies into `public/study/<code>/`:
  ME46018 (Automobile), ME46020 (FEA), ME46327 (DS/ML, the 2 Dec scroll copy). 98 MB in, 38 MB kept:
  62.4 MB of another course's images in the ME46327 copy were referenced by nothing and dropped.
- `/study/<code>` redirects to `/study/<code>/index.html` (same pattern as `/2023`); proxy skips study/ and 2023/.
- Old blob progress sync off in the copies (`SYNC_ON = false`): progress stays on the device until stage B.
- Subject page frame and link now same-origin; ME46327 added.
- Checks: 44 unit tests, 17 browser tests (each site boots, no missing file, no 404, no page error), copies
  byte-identical to the live sites except that one line.

## Stage B: native pages (next)
1. Pack JSON -> typed data in the repo (`src/data/courses/<code>/`), one loader, a test per pack.
2. Subject page sections from that data, in value order: units and topics, past questions with solutions,
   revision pack, then figures, timer and progress (per-user once Supabase is live).
3. Each section: browser check that counts match the old engine for the same subject, then the old engine
   link stays only as "classic view" until all sections match.
4. ME46220 (pack has past questions only) goes straight to stage B.

## Stage C: every branch, every subject
Syllabus seed for every SGSITS branch from the official scheme PDFs, the way the 10-subject Mechanical pilot
was done (0016). Count per branch checked against its PDF.

Sources found 4 Dec (Haiku sweep of web.archive.org; the full-domain CDX listing returned 503 twice, so files with
unusual names may be missing):
- Mech: full 2023-24 syllabus, confirmed (the pilot's source).
- CSE: 2023-24 scheme only (some semesters), confirmed: .../20250918035502/https://www.sgsits.ac.in/files/Departments/Computer_Engineering/scheme/23-24_B.pdf
- EI: 2023-27 all-year, confirmed (partial read): .../20241213090719/https://www.sgsits.ac.in/files/Departments/Elex__Instrumentation/2023-27_all_year.pdf
- ECE: 2023-24 scheme on the live site only, unconfirmed: sgsits.ac.in/files/Departments/Elex__TC/B_Tech_Scheme_2023-24.pdf
- IT, EE, Civil, IP, BME: nothing found.
Plan: seed subject lists from what exists (Mech, CSE, EI, ECE once confirmed); retry the CDX listing; the missing
branches fill in through student uploads (syllabus is a resource kind already).

## Stage D: retire the old URLs (blocked on him)
Needs GS27 live: Supabase project, Vercel project and login (his hand). Then each old Vercel project gets a
redirect to its GS27 subject page. Before that: export his progress from each old site's blob, because
browser storage does not move across domains.
