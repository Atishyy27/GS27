# What sgsits.ac.in publishes, and how to read it (surveyed 4 Dec 2026)

The college site is a single-page app (Vite/React). The HTML is an empty shell, robots.txt returns that shell (no
crawl rules published). Content comes from a JSON API on the same host, `https://www.sgsits.ac.in/api/v1/...`.
Files live under `https://www.sgsits.ac.in/uploads/...` (the API returns paths starting with /uploads).

## Public endpoints (no login, read with a plain GET; keep it to a few requests, 1 s apart)
| Endpoint | What it holds (4 Dec) |
|---|---|
| `/api/v1/departments` | 26 departments: slug, name, HoD, contacts (no files) |
| `/api/v1/downloads?pageSize=500` (or `?department_slug=<slug>`) | 63 files: 11 Syllabus, 48 Form, 2 General, 1 Lab Manual, 1 Notes |
| `/api/v1/downloads/sections` | download section tree |
| `/api/v1/notices?pageSize=500` | 44 notices (8 EXAM): timetables, detention lists, circulars |
| `/api/v1/settings` | address and contacts |
| `/api/v1/exam/timetables`, `/api/v1/exam/documents` | public but empty on 4 Dec |
| `/api/v1/departments/<slug>/sections/timetables` | class timetables per department (not yet read) |

Login-only (401, do not try to get around it): `/api/v1/academic/subjects`, `/api/v1/academic/courses`, `/api/v1/files`.

## Syllabus files on the live site (category Syllabus)
- Computer Engineering: B.Tech syllabus 2023-24 (`/uploads/downloads/Syllabus_B_Tech_2023-24_1784009303678.pdf`), M.Tech 2022-23.
- Information Technology: one file per semester, 3 to 8 (`II_Year_Sem_A` ... `IV_Year_Sem_B`).
- Electronics & Instrumentation: II, III and IV year Sem-A, July-Dec 2026.
- Mechanical: not on the live site; the 2023-24 PDF is on the Internet Archive (see super-site.md, stage C).
- None found for: Electrical, Civil, Electronics & Telecom, Industrial & Production, Biomedical, First Year.

## Other useful files
- End-sem timetable Nov-Dec 2026, all branches: `/uploads/notices/Updated_Time_Table_End_Sem_Nov-Dec_2026_1794920527711.pdf`
  (9 pages, CamScanner images, no text layer: needs a vision read). Gives subject code, name, branch, semester and exam
  date for every branch: the source for the subject list and the exam date on each subject page.
- First Year UG-PG exam timetable (notice of 23 Nov), First Year mid-term timetable, ATKT timetables.
- "Main Examination Question Paper Format" (downloads, General): the official paper layout, useful for the splitter.
- Subject codes seen in notices: IT38004, EI27024 (pattern: branch letters + 5 digits).
