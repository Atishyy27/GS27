# Sem 7 syllabus for every branch (13 Dec 2026)

Goal: every 7th-semester subject in the Nov-Dec 2026 end-sem timetable gets its 5-unit syllabus in GS27, from an
official SGSITS PDF, word for word.

Targets: 107 sem-7 codes have no syllabus yet (BME 13, CSE 9, Civil 14, ECE 16, EE 12, EI 14, IP 10, IT 3, Mech 16).

Sources (one per branch, newest found): college downloads API (EI, IT, CSE) or Internet Archive copies of
sgsits.ac.in/files (BME 2023-24, Civil 2021-22 + IV year scheme 2025-26, ECE 2022-23, EE IV year, IP IV year,
Mech 2023-24 + 4th year). Page text and page images are prepared per branch with an INDEX.json listing, for each
target code, the pages where that exact code is printed.

Rule: a subject is filled only when the source prints its exact code. No matching by name, no guessing. A code the
source does not print goes in `not_found` with the reason.

Steps
1. One Haiku agent per branch writes `apps/web/supabase/seed-data/syllabus-sem7-<branch>.json` in the shape of
   `syllabus-it-2026.json` (meta + subjects[{code,name,semester:7,page,ltp,credits_total,prerequisites,units[{no,text}]}]
   + not_found[{code,reason}]).
2. `python apps/web/supabase/gen/check_syllabus_json.py <file> <INDEX.json>` checks schema, targets, 5 units, and for
   text sources that at least 85% of each unit's words occur on the cited page.
3. Opus reads every output, spot-checks units against the pages, then runs gen_syllabus_seed.py for the migrations.
4. Applying migrations to the live database waits for Atishay's go.
