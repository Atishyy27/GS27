# Course study sites: how to keep them alive

Five SGSITS Mechanical 7th-semester subjects have a full study site inside GS27. Each opens on its subject page in the
library (`/library/s/<id>`) and directly at `/study/<code>/`.

| Code | Subject | Past questions |
|---|---|---|
| ME46018 | Automobile Engineering | end-sem + MST |
| ME46020 | Finite Element Analysis | end-sem + MST + assignments |
| ME46327 | Data Science and Machine Learning | end-sem + MST |
| ME46220 | Computational Fluid Dynamics | end-sem + MST + assignments |
| ME46051 | Vibration and Noise Control | end-sem + MST |

Every site has the same pages: units and topics, Past Qs (every question unit-wise with a worked solution), Quick
revise (formulas, keyword triggers, unit maps), self-tests and mock papers. The syllabus does not change often, so the
units stay; what needs adding each year is the new papers.

## Where things are

```
content/study/
  packs/<CODE>/            the source of one subject (text only, no raw scans, no textbook images)
    course.json            name, exam date, units, menu links, extra data files
    pyq-source.json        every past question, word for word, with year, exam, marks and unit
    units/uN/unit.json     unit map, numerical types, revision sheet
    units/uN/topic-K.json  topic notes, formulas, examples, figures
    units/uN/pyq-solutions.json  the worked solution of every past question in that unit
    tools/                 the generators that wrote the unit files (Python, numbers checked in code)
    extra/                 pages and data made once (mock papers, graphs, plain-text sheets, print pages, images)
  site/                    the page template every subject is built into
  tools/build.py           checks a pack (schema, links, every numerical check) and writes packs/<CODE>/built/
  tools/assemble.py        turns a checked pack into a site in content/study/out/<CODE>/
  tools/publish.py         build -> assemble -> extra -> copy into apps/web/public/study/<code>/
apps/web/study-engine/     app.js + app.css, the one engine every subject runs on
apps/web/scripts/import_study_sites.py   the last step of publish (engine, link fixes, unused images)
```

## Add a new year's paper (the usual job)

1. Type the new questions into `packs/<CODE>/pyq-source.json`, copying an existing entry: `id` (for example
   `26-3b` for 2026 Q3(b), `m26a-2` for an MST), `year`, `exam`, `label`, `marks`, `slotUnit` (u1..u5), `text`
   word for word. If a figure is unclear, say so in `unclear`.
2. Add its solution to `packs/<CODE>/units/<unit>/pyq-solutions.json` under the same id. Follow the shape of the
   other entries: `asks`, `given`, `find`, `formulas`, `why`, `steps` (each step says what and why), `answer`,
   `checklist`. For a numerical, add a `check` entry so the build recomputes your number.
3. From the repo root run `python content/study/tools/publish.py <CODE>`. It stops with the exact line if anything
   is wrong. It ends with PASS.
4. Open `apps/web/public/study/<code>/index.html` through `pnpm dev` (or any static server) and look at Past Qs.
5. Run `npx vitest run tests/study-sites.test.tsx` in `apps/web`, commit, open a PR.

Writing solutions with an AI is fine, but every number goes through a `check` and a person reads every solution
before it is merged. Wrong answers on a study site do real damage the night before an exam.

## Change the engine

Edit `apps/web/study-engine/app.js` or `app.css`, bump `ENGINE_TAG` in `import_study_sites.py`, then
`python content/study/tools/publish.py all`. Every subject gets the change.

## Add a new subject

Copy the smallest pack (ME46220) as a starting shape, replace course.json and the units, add the code to `SITES` in
`import_study_sites.py` and a row in `apps/web/src/data/study-sites.ts`, publish, and add the code to the test.
Read `packs/ME46051/SPEC.md` first: it is the writing standard (Given / To find / formulas / why on every step /
a check line, LaTeX for every formula).

## Rules

- No textbook pages or textbook figures, and no scans of whole books. Past papers and our own drawings are fine.
- `pyq-source.json` text stays word for word as printed. Fix a misprint only in the solution, and say so.
- Generator scripts in `packs/*/tools` were written on one laptop and some have absolute paths at the top; change the
  path before running them. Their output is already in the pack, so most updates never need them.
- `extra/` holds files nobody regenerates (mock papers, graphs, text sheets). Edit them by hand if needed.

## Known gaps

- ME46327's revision page (scroll.html) shows one formula that KaTeX cannot read.
- ME46018 (Automobile) had its textbook figures and textbook numericals removed for this public copy; a few figure
  links in its solutions point to figures that are no longer here and are skipped.
