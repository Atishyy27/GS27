# ME46220 CFD study site: plan (exam Wed 9 Dec 2026, 14:00)

| Step | Status |
|---|---|
| S1 syllabus (Syllabus_2025-26.pdf p107-108) + MST-1/MST-2 2026 transcribed (9 questions) | DONE 3 Dec 20:40 |
| S2 end-sem papers 2022-2025 | BLOCKED: not on the laptop; he collects photos |
| S3 reference numbers (numpy) + spec + Haiku writers (beginner style: type, basics, every step, LaTeX) | after S2 (can start on MSTs) |
| S4 scroll (farra boxes, type rows, types lists), site, print PDFs | after S3 |
| S5 his plan: write by hand from day 1, one paper per day, 3 timed mocks 7-8 Dec | 4-8 Dec |

Lessons carried from DS/ML (memory exam-prep-method-lessons): write by hand, not read; scroll = the only revision page; LaTeX everywhere; questions that come back word for word first.

## 8 Dec 14:10 IST update: all docs in, the paper shape is known

Shape (from sir's April 2025 question paper + his handwritten solution): 5 questions, one per unit, every part 7 marks: (a) theory, then (b) numerical OR (c) numerical. 5 x (7+7) = 70. Every numerical is an assignment problem (A1 Q1-Q3, A2 Q1-Q3, A3 Q1-Q2, Q4-Q6). Unit 5 (SIMPLE) never appeared in the 2026 MSTs, so it is the likeliest gap; A3 Q4/Q5 carry the same data as April Q5(b)/(c).

Docs (all in C:/Users/Atishay Jain/Downloads unless noted):
- USE: packs/ME46220/built/ME46220_CFD_exam_pack.pdf (12 pp: 6 theory answers + every assignment solved in sir's layout). USE: packs/ME46220/built/ME46220_CFD_answer_key.pdf (8 pp: the 2026 MST questions in sir's method).
- USE as writing template: ME46207#Solution.pdf (40 scanned pp, sir's April 2025 paper solved). Page map: Q1a p1, Q1b p2, Q1c p3, Q2a p4, Q2b pp5-7, Q2c pp8-11, Q3a p12, Q3b pp13-15, Q3c pp16-20, Q4a pp21-22, Q4b pp23-26, Q4c pp27-30, Q5a p31, Q5b pp32-35, Q5c pp36-40.
- USE: ME46707_Question Paper.pdf (4 pp, the April 2025 paper) and ME46220#Assignment-1/2/3.pdf (2+2+3 pp, the question bank).
- REFERENCE only: ME46207_MST Paper Solution.pdf (75 slides, MST-1/MST-2 solved, same method), Whatsapp Scan 5 December 2026 at 17.46.43.pdf (the MST-1 and MST-2 question papers).
- OPTIONAL: CFD Notes.pdf (33 pp, a classmate's notes of all 5 units in sir's layout), CFD_Assignment_1/2/3.pdf (8+9+13 pp, a classmate's solved assignments; cell-centred layout, so temperatures differ from sir's boundary-node layout; their SIMPLE Q4 pressures are off by 10 Pa).
- DO NOT READ: the three slide decks (Units I-II 100 slides, III-IV 119, V 11 scanned pp): everything examinable from them is already in the pack.
- Not CFD: MoralOne_Investor_Budget_Expenses_Funding_Proposal.pdf (m4 lane).

Route (time-blocks, write by hand, never read-only): A theory x6 (1.5 blocks: read once, cover, write; pack pp2-4) | B SIMPLE A3 Q4 and Q5 twice, Q6 once (1 block) | C CDS + UDS (1 block) | D steady FDM + steady FVM (1 block) | E transient FDM implicit + explicit, FVM unsteady (1 block) | F PDE types (half block) | next morning: 4 timed redos from a blank page (SIMPLE 20 min, CDS 25, steady FDM 25, steady FVM 25), then headings only of the theory. From each OR pair prepare (b) first, (c) only if time. Optional and last: A2 Q2 fin, A3 Q3 QUICK (not in sir's notes or April paper), A3 Q6.

Site (8 Dec 15:20 IST): the study site is at C:/Users/Atishay Jain/Desktop/codes masti/padhai masti/Sem 7/CFD/ME46220-study-site/index.html (copy of packs/ME46220/built/site; rebuild with python -I tools/build_site.py). 7 blocks, 19 self-check practice problems, sir's 40 April 2025 pages embedded, progress ticks in the browser. Always open that one copy so the ticks persist.

Live copy (8 Dec 16:55 IST): https://cfd-study.vercel.app, public build without sir's scans, deployed from C:/Users/Atishay Jain/Desktop/cfd-study. Redeploy: python -I tools/build_site.py public; copy built/site-public into that folder; vercel deploy --prod --yes (run from that folder, never from inside codes masti).

REAL SITE (8 Dec 19:55 IST): standard platform pack built from SPEC.md (units/u1..u5, ref-answers.json). Rebuild: cd college/auto; python -I tools/build.py --pack ME46220; python -I tools/assemble.py --pack ME46220 --out <dir>. Local: padhai masti/Sem 7/CFD/ME46220-site/index.html. Live: https://cfd-study.vercel.app (deploy folder C:/Users/Atishay Jain/Desktop/cfd-study with img/ trimmed to an empty dims.js; vercel deploy --prod --yes from that folder). The older custom sites (tools/build_site.py, build_units.py) are superseded.

LOCAL-ONLY (8 Dec 21:45 IST): sir's own pages inside each solution: after tools/assemble.py run python -I tools/add_sir_pages.py <out dir> (April 2025 handwritten pages + MST solution slides per question; never for the public deploy). Mid-sem merged PDF (questions + sir's MST solution + my key, 85 pages): padhai masti/Sem 7/CFD/ME46220_MST_questions_plus_solutions.pdf, also uploaded to the 78001 Drive and the link mailed to atishayjain78001@gmail.com.
