# Automobile (ME46018) learning platform: data contract

One folder, no build tools, opens from `file://`. Content is JSON authored per unit, merged by `tools/build.py` into `site/data/uN.js` (`window.UNITS.uN = {...}`), which `index.html` loads with plain `<script>` tags. The shell (`site/index.html`, `site/assets/app.js`, `site/assets/app.css`) only reads `window.COURSE`, `window.UNITS`, `window.RESOURCES`, `window.FIGURES`.

Run `python tools/build.py` from `college/auto`. It validates, merges, recomputes every `check`, and prints a report. Exit code 0 only if there are no errors.

## Authoring rules (all content agents)

1. Author JSON only in `site/data/src/uN/`. Never edit `site/data/uN.js` or `src/pyq-source.json`.
2. **Math**: inline `$...$`, display `$$...$$`. Inside JSON every LaTeX backslash is doubled: `"$\\frac{W b}{l}$"`. A raw tab/newline/formfeed in a string is a build error (it means a single backslash like `\times` or `\frac` slipped through).
3. **Text**: plain strings. `**bold**` and `*italic*` and `` `code` `` are rendered. Paragraphs are separate array items, 1-4 lines each. No raw newlines inside strings.
4. **PYQ wording is never authored.** The build injects the verbatim text from `src/pyq-source.json` by id. You only write solutions, classification and diagram refs.
5. **Every number must be recomputable.** Any worked example, numerical practice item or PYQ numerical carries `check: [{name, py, expect, tol}]`. `py` is a Python expression using `math` functions (`sqrt, sin, cos, tan, atan, radians, degrees, pi, log, exp`), no other names. The build evals it and compares with `expect` within `tol` (absolute). Check the final answer(s) and the key intermediates.
6. **Sources**: classroom class notes (`img/notes/pNN.jpg`), lab manual (`img/lab/pNN.jpg`), Heisler book (printed page = PDF page - 9), Instinct notebook text (`instinct-notebook.txt`), the existing `unit1.html`/`unit2.html` (Units 1-2 only: migrate, do not drop). Do not invent textbook references, component labels or PYQs. If source material is insufficient, add `"gap": "what is missing"` to that section instead of padding.
7. Units are: u1 Structure & Ride, u2 Steering & Suspension, u3 Tyres & Brakes, u4 Clutch, Electrical & Miscellaneous, u5 Transmission & Performance.
8. Units: SI in worked calculations. If the paper uses imperial (lb, in, ft, mph), solve in imperial exactly as the paper and say so.
9. IDs: topic `uN-tK`; figure `uN-fK` (unique across the whole site); example `uN-tK-eK`; recall numerical `uN-tK-nK`; mcq `uN-tK-mK`; short `uN-tK-sK`.

## Files per unit (`site/data/src/uN/`)

* `unit.json`      unit meta, numerical types, revision pack
* `topic-K.json`   one file per topic (K = 1, 2, ...)
* `pyq-solutions.json`  object keyed by PYQ id (ids from `src/pyq-source.json`, `slotUnit` or reassign)

### `unit.json`
```json
{
  "id": "u1", "no": 1, "title": "Structure & Ride",
  "syllabus": "one paragraph copy of the syllabus text for the unit (from instinct-notebook.txt AUTO 2-4)",
  "blurb": "one line: what this unit is about and why it matters",
  "weight": "Q1 slot: 2+2+3 marks and one 7-mark (with OR). Faculty: each 7-mark is a lab layout or a numerical.",
  "topicOrder": ["u1-t1", "u1-t2"],
  "numericalTypes": [
    {"id": "N1", "name": "Static and dynamic axle loads", "formula": "$R_f = \\frac{Wb}{l}$", "asked": ["25-1e", "23-1d"], "how": "one-line recipe"}
  ],
  "revision": {
    "formulas":   [{"name": "...", "latex": "$...$", "symbols": "one line of symbols and SI units"}],
    "definitions":[{"term": "...", "def": "one or two lines"}],
    "mustDraw":   [{"title": "...", "figure": "u1-f3", "marks": "7", "hint": "what to label"}],
    "repeatedPYQs":[{"pyq": "25-1d", "note": "asked 2023, 2024, 2025"}],
    "twoMarkers": [{"q": "...", "a": "2-3 line answer"}],
    "sevenMarkers":[{"title": "...", "steps": ["marking point 1", "marking point 2"], "keywords": ["..."]}],
    "numericalPatterns":[{"type": "N1", "recipe": "..."}],
    "checklist":  ["last-minute check 1"]
  }
}
```

### `topic-K.json`
```json
{
  "id": "u1-t1", "unit": "u1", "order": 1, "title": "Frames and the ladder chassis",
  "priority": "high",                       // high | medium | low  (high = asked 2+ times or 7 marks)
  "intro": {"what": "...", "why": "...", "where": "...", "learn": ["after this you can ...", "..."]},
  "beginner": [{"h": "short heading", "body": ["2-4 line paragraph"], "analogy": "optional one-line everyday analogy", "terms": [{"t": "chassis", "d": "plain definition"}]}],
  "figures": [
    {"id": "u1-f1", "kind": "img", "src": "img/notebook/nb00.png", "alt": "accessible description", "caption": "what you are looking at", "explain": ["numbered explanation of labels/arrows"], "source": "lab manual Exp 1 / Heisler fig 1.5 p8 / own diagram"},
    {"id": "u1-f2", "kind": "svg", "svg": "<svg viewBox='0 0 400 200'>...</svg>", "alt": "...", "caption": "...", "explain": ["..."], "source": "own simplified schematic"}
  ],
  "academic": {
    "construction": ["..."], "working": ["step 1", "step 2"],
    "types": [{"name": "...", "desc": "..."}], "functions": ["..."],
    "advantages": ["..."], "disadvantages": ["..."], "applications": ["..."], "terms": ["keyword", "keyword"]
  },
  "definitions": {"dense": "...", "book": "... (page)", "simple": "...", "real": "..."},
  "formulas": [{"id": "u1-t1-F1", "name": "...", "latex": "$$...$$", "symbols": [{"sym": "$W$", "meaning": "weight", "unit": "N"}], "when": "...", "conditions": "...", "mistakes": ["..."]}],
  "examples": [{
    "id": "u1-t1-e1", "level": "easy",            // easy | exam
    "question": "...", "given": [{"sym": "$l$", "val": "2.5", "unit": "m"}], "find": "...",
    "formulaRef": "u1-t1-F1", "why": "why this formula applies",
    "steps": [{"say": "Convert units.", "latex": "$$v = 54/3.6 = 15\\ \\mathrm{m/s}$$"}],
    "answer": {"text": "Rf = 6592 N, Rr = 5180 N"}, "interpret": "physical meaning",
    "check": [{"name": "Rf", "py": "11772*1.4/2.5", "expect": 6592.3, "tol": 1}],
    "source": "own | book p123 | class notes p127"
  }],
  "exam": {
    "two":   {"format": "how to answer a 2-mark: 2-3 lines or one labelled sketch", "keywords": ["..."], "drawing": "which small sketch"},
    "three": {"format": "...", "keywords": ["..."], "drawing": "..."},
    "seven": {"format": "...", "keywords": ["..."], "drawing": "which labelled diagram earns the marks", "structure": ["intro line", "diagram", "working", "closing line"]},
    "mistakes": ["likely mistake"]
  },
  "recall": {
    "short": [{"id": "u1-t1-s1", "marks": 2, "q": "...", "a": "..."}],
    "mcq": [{"id": "u1-t1-m1", "marks": 1, "q": "...", "options": ["A", "B", "C", "D"], "answer": 2, "why": ["why A is wrong", "why B is wrong", "why C is right", "why D is wrong"]}],
    "numerical": [{"id": "u1-t1-n1", "marks": 3, "level": "medium", "question": "fresh values", "given": [], "find": "...", "steps": [{"say": "...", "latex": "..."}], "answer": {"text": "..."}, "check": [{"name": "...", "py": "...", "expect": 0, "tol": 0.01}]}]
  },
  "summary": {"takeaways": ["exactly 5 key points"], "formulas": ["u1-t1-F1"], "mustDraw": ["u1-f1"], "oneMinute": "a 4-6 line recap to read in a minute"},
  "resources": {"pdf": [{"key": "lab", "label": "Lab manual Exp 1", "page": "p1"}], "yt": [{"id": "MIukdf8lYF4", "label": "Chassis bending moment"}]},
  "pyqRefs": ["25-1d", "24-1d"],
  "sources": ["class notes p127", "Heisler p1-9"]
}
```
Minimum per topic: intro, >=2 beginner blocks, >=1 figure (prefer real drawings: lab/notebook images; add an own SVG only when no real drawing exists), definitions (4 kinds), >=1 easy and >=1 exam example if the topic has any calculation (otherwise omit `examples`), exam (two/three/seven), recall with >=3 short, >=3 mcq, >=1 numerical if calculable, summary with exactly 5 takeaways. Keys with no honest content: omit or use `"gap"`.

Valid `pdf.key` values: `lab`, `notes`, `scan`, `heisler`, `course`, `gillespie`, `syllabus`. YouTube ids only from the list in `site/data/resources.js`.

### `pyq-solutions.json`
```json
{
  "25-1e": {
    "topic": "u1-t3",
    "kind": "numerical",                   // numerical | sketch | theory | mixed
    "repeat": {"type": "concept", "of": "23-1d", "note": "same weight-transfer method, new numbers"},   // type: none | exact | concept | extension
    "solution": {
      "why": "why this method applies",
      "steps": [{"say": "Static loads.", "latex": "$$R_f = \\frac{Wb}{l}$$"}],
      "answer": "final answer with units",
      "figures": ["u1-f4"],                // diagram refs the answer needs
      "checklist": ["marking point 1", "marking point 2"],
      "assumptions": ["only if the paper omits data, state your assumption"]
    },
    "check": [{"name": "Rf static", "py": "29430*1100/2400", "expect": 13487.5, "tol": 1}]
  }
}
```
Rules: classify honestly. `exact` = same wording or same question; `concept` = same method with new data or a new diagram of the same system; `extension` = adds a new idea. The first occurrence (in order 2023, 2024, 2025, MSTs) has `"type": "none"`. For `exact`/`concept` repeats keep the solution short but complete (point to the first solution, give the new numbers and the answer). Sketch questions: `steps` list what to draw in order, `figures` points to the real drawing. Every PYQ id in `src/pyq-source.json` whose unit is yours must have an entry (use `topic` to attach it). Mid-sem questions are `source: condensed`: say so in `assumptions` where wording is unclear. Do not invent the missing paper data; state the assumption.

## Figure catalog

`site/img/catalog.json` (written by the catalog agent) lists every real drawing/page: `{id, file, desc, source, units, topics}`. Real images: `img/notebook/nbNN.ext` (36 hand-drawn lab drawings and Heisler figures), `img/lab/pNN.jpg` (20 lab-manual pages), `img/notes/pNN.jpg` (18 class-notes pages). Use `kind: img` with `src` relative to `site/`. Look at the image (Read tool) before using it so the caption and labels you write are true.

## Shell (UI) contract

Routes (hash): `#/` dashboard, `#/unit/u1`, `#/topic/u1-t1`, `#/pyq` (archive, filters year/unit/marks/type/repeat), `#/pyq/25-1e`, `#/numericals`, `#/tests`, `#/test/<id>`, `#/revise` and `#/revise/u1`, `#/resources`, `#/search?q=`, `#/bookmarks`. Persistence in `localStorage` key prefix `me46018:` (progress per topic section, PYQ done/attempt, bookmarks, test history, theme).

Phone-first shell (Nov 2026): under 900 px a bottom tab bar (Home, Units, Past Qs, Tests, Revise) and a slide-in course drawer; the resource viewer is a full-screen sheet. A topic page is one continuous scroll with no per-section buttons: a sticky jump bar (Pictures, Formulas, Examples, Exam answers, Quiz) plus a Quick/Full switch (`localStorage` key `view`, default quick; `?v=full` forces it for one render). Quick = pictures, definitions, formulas, solved examples (open), 2/3/7-mark formats, summary. Full adds intro, beginner, academic, quiz, related PYQs. Section progress is recorded by an IntersectionObserver when the reader scrolls past a section end; when every rendered section is seen the topic is complete (`prog[topic].done`). Pictures come first: figures (img, then svg) then `gallery` concepts; the lightbox pages through all of them (buttons, arrow keys, swipe). Image sizes come from `img/dims.js`: run `python site/dev/mkdims.py` after adding any image under `site/img/`. All URLs are relative, so the site runs from any subfolder; `manifest.webmanifest`, `robots.txt` (Disallow: /) and `noindex` are in place. `#/selftest` also runs every route inside a hidden 360 px iframe and fails on horizontal overflow, on a gallery item without author/licence/url, and on images without width/height. Tests are generated by the shell from `recall.short/mcq/numerical` and PYQs; marks must add up exactly.

## Gallery (web images with credits), per topic

Optional topic field `gallery`: concept-by-concept photo/diagram sets, the "simple image search" view. Free-licensed images only (Wikimedia Commons: CC0, public domain, CC BY, CC BY-SA), downloaded to `site/img/web/uN/` (max ~900 px wide, JPEG/PNG), each viewed before use.
```json
"gallery": [{
  "id": "u1-g1", "concept": "The three frame types: conventional (ladder), semi-integral, integral (monocoque)",
  "search": "ladder frame chassis vs monocoque diagram",
  "items": [{"file": "img/web/u1/ladder-frame.jpg", "alt": "...", "caption": "what to notice, 1-2 lines",
             "credit": {"title": "File:Ladder frame.jpg", "author": "name", "license": "CC BY-SA 4.0", "url": "https://commons.wikimedia.org/wiki/File:Ladder_frame.jpg"}}]
}]
```
`search` is also used for a "More images" link to Google Images (the site links out; it never hosts Google results). A concept with no good free image keeps `items: []` and a `"gap"` note. Never use an image whose licence is not in the list above; never use textbook scans.
