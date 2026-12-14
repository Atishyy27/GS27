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
    questions/<id>.md      every past question: YAML (year, exam, marks, unit, worked solution) + the question text
    units/uN/unit.json     unit map, numerical types, revision sheet
    units/uN/topic-K.json  topic notes, formulas, examples, figures
    tools/                 the generators that wrote the unit files (Python, numbers checked in code)
    extra/                 pages and data made once (mock papers, graphs, plain-text sheets, print pages, images)
  site/                    the page template every subject is built into
  tools/build.py           checks a pack (schema, links, every numerical check) and writes packs/<CODE>/built/
  tools/assemble.py        turns a checked pack into a site in content/study/out/<CODE>/
  tools/questions_md.py    Markdown questions <-> the JSON the build reads (export / import / check)
  tools/draft_solutions.py drafts a new paper with your own AI key (always draft: true)
  tools/publish.py         Markdown -> build -> assemble -> extra -> copy into apps/web/public/study/<code>/
apps/web/study-engine/     app.js + app.css, the one engine every subject runs on
apps/web/scripts/import_study_sites.py   the last step of publish (engine, link fixes, unused images)
```

## Who keeps a subject alive

Each subject has a maintainer: the class rep (or any student) of the batch that is about to sit the exam. They
get the site for their own preparation, their name goes on the subject, and they hand it to the next batch. Two
moderators (the GS27 team) review and merge. Nobody else needs to install anything.

## Add a new year's paper (the usual job, all on GitHub)

Every past question is one Markdown file: `packs/<CODE>/questions/<id>.md`. The top part between `---` lines is
YAML (year, exam, marks, unit, and the worked solution); below it is the question exactly as printed.

1. On GitHub open `content/study/packs/<CODE>/questions/`, copy any file of the same type, name it after the new
   question (`26-3b.md` for 2026 Q3(b), `m26a-2.md` for an MST question), and edit it in the web editor: the
   question text word for word, year, exam, label, marks, unit, then the solution. For every number add a `check`
   line so the build recomputes it.
2. Open a pull request. The `study-sites` check converts and builds every subject; a wrong number, a missing
   field or a broken formula fails it and says which file and line.
3. A moderator reads it and merges. On merge the same workflow rebuilds the sites into `apps/web/public/study`
   and commits them; the next deploy carries the change.

The JSON files (`pyq-source.json`, `units/*/pyq-solutions.json`) are made from these Markdown files by
`tools/questions_md.py import` and are not stored in git.

## Draft with your own AI (optional)

`python content/study/tools/draft_solutions.py --pack <CODE> --paper paper.pdf --exam "End-sem Nov-Dec 2026" --year 2026`
uses your own key (`GEMINI_API_KEY`, free from aistudio.google.com, or `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`) and
writes one draft file per question with `draft: true`. Drafts never reach the site. Read each one against the paper,
redo every number with a `check`, remove `draft: true`, then open the pull request. `--dry-run` shows what would be
sent without sending it. GS27 never sees or stores your key.

## Publish by hand (moderators)

`python content/study/tools/publish.py <CODE>` (or `all`) from the repo root: Markdown -> JSON -> build ->
assemble -> copy into `apps/web/public/study/<code>/`. It ends with PASS or stops at the first error.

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
- The question text below the `---` lines stays word for word as printed. Fix a misprint only in the solution, and say so.
- Generator scripts in `packs/*/tools` were written on one laptop and some have absolute paths at the top; change the
  path before running them. Their output is already in the pack, so most updates never need them.
- `extra/` holds files nobody regenerates (mock papers, graphs, text sheets). Edit them by hand if needed.

## Known gaps

- ME46327's revision page (scroll.html) shows one formula that KaTeX cannot read.
- ME46018 (Automobile) had its textbook figures and textbook numericals removed for this public copy; a few figure
  links in its solutions point to figures that are no longer here and are skipped.
