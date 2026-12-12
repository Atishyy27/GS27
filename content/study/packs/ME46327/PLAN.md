# ME46327 DS/ML study site: plan and progress (exam Thu 3 Dec 2026 14:00 IST)

Goal: the FEA-style site for DS/ML, every PYQ solved as a write-ready exam answer, one-shot + quick revise, live on Vercel.

| Step | Who | Output | Status |
|---|---|---|---|
| S1 render scans | Opus | raw/png/*.jpg | DONE 01:30 |
| S2 transcribe 50 questions word for word | Opus | pyq-source.json (tools/make_source.py) | DONE 01:50 |
| S3 reference numbers (numpy) | Opus | ref-answers.json (tools/ref_answers.py) | DONE 02:00 |
| S4 spec + topic ids + repeats | Opus | SPEC.md, course.json | DONE 02:05 |
| S5 unit writers u1-u5 | 5 Haiku (medium), parallel | units/uN/{unit.json, topic-K.json, pyq-solutions.json}, tools/gen_uN.py | DONE 01:12 (50/50 entries, 273 checks) |
| S6 verify: build, numbers vs ref, KaTeX, read head answers | Opus | BUILD OK, 1205 formulas render, selftest 312/312 | DONE 01:16 |
| S7 one-shot (25 topics) + quick revise + farra cheat sheet | Opus | course.json oneshot, built/farra.html | DONE |
| S8 assemble + deploy | Opus | https://me46327-dsml4k.vercel.app (+ /farra) | DONE 01:18 |

Resume: read this file, then `python tools/build.py --pack ME46327` from college/auto; redo any unit whose build fails.

Regenerate order: gen_u1..gen_u5 (gen_u2a writes u2/pyq-solutions.json, gen_u2b writes part-b; then merge part-b into it), build, assemble to C:/tmp/me46327-dsml4k, copy built/farra.html + vercel.json, selftest (headless-shell, never Edge), vercel deploy --prod --yes.

SSOT (2 Dec 23:30): revision lives ONLY in /scroll (built/../C:/tmp/me46327-dsml4k-new/scroll.html, source copy built/scroll.html). farra retired (redirects to /scroll); #/quick and #/revise forward to /scroll via course.json revisionUrl. Deploy folder is now C:/tmp/me46327-dsml4k-new.
