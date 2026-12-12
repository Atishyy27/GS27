# ME46220 Computational Fluid Dynamics pack: spec for the unit writers (8 Dec 2026)

Exam: Wed 9 Dec 2026, 14:00 IST, 3 h, 70 marks. Faculty: Dr. Mangal Singh Lodhi (the lecturer whose slides and solutions are the method).
Paper shape (only past end-sem we have, April 2025, ME46707): 5 questions, one per unit. Each has (a) a theory part, then (b) a numerical
OR (c) a numerical. Every part is 7 marks, so each unit is 14 of 70. 2026 MSTs: 20 marks (MST-1 Q1 4, Q2 6, Q3 OR Q4 10; MST-2 Q1(a) 4, Q1(b) OR Q1(c) 6, Q2(a) OR Q2(b) 10).
Assignments 1 to 3 (2026) are unit-wise question banks: A1 = units 1-2, A2 = unit 3, A3 = units 4-5. Every April numerical has an assignment twin.

The student has studied nothing yet and learns by WRITING. Every solution must be the exact answer he would write in the exam, in sir's layout,
step by step, short lines, every number shown, so that he can copy it out by hand and then redo it blind.

Questions (word for word): `packs/ME46220/pyq-source.json` (36 items: 15 April 2025 parts `25-..`, 9 MST `m26..`, 12 assignment `a1-01..a3-06`).
`slotUnit` = the unit that owns each question. Original scans if a wording is unclear: question paper scans are in
`packs/ME46220/built/site/img/paper/` (apr25_q1..4.png, qp_p1.png = MST-1, qp_p2.png = MST-2, a1_p1.. = assignments).

**Reference numbers: `packs/ME46220/ref-answers.json`, keyed by question id, computed with numpy and checked against the numbers printed in sir's own solutions.
Your numbers MUST match these.** If your hand working disagrees, the reference wins; find your slip. Twins share numbers (e.g. a3-04 = 25-5b).
Solver sources if you need more digits: `tools/ref_lodhi.json` (MST questions), `tools/ref_assign.json` (April 2025 and assignments).

## Sir's method (copy it exactly; marks follow these steps)
Every numerical is written as: Step I governing equation (GDE); Step II boundary and initial conditions; Step III discretise the domain (N nodes, dx) and the
equation (coefficient table CAW, CAE, CAP, Su); Step IV discretise the boundary conditions; Step V solve (matrix, Gauss elimination written as forward
elimination rows then backward substitution), then the final table. In `solution.steps` use `say` = "Step I: ...", "Step II: ..." etc.
Layout rules (both of sir's sources: the 2026 MST solution slides and his handwritten April 2025 solution):
1. Nodes sit ON the boundaries; N control volumes (divisions) give N+1 nodes, dx = L/N; if dx is given, nodes = L/dx + 1. A boundary node of an FVM grid is a half control volume.
2. A flux or insulated end uses the one-sided difference: insulated T_end = T_(end-1); heater flux q into the slab at the right end: T_N - T_(N-1) = q dx / k.
3. Do not round coefficients. Gauss elimination rows: multiply the lower row by the pivot above and add the upper row (multiplier for a -3 entry is 3).
4. SIMPLE (sir's Unit V example and April 2025 Q5(b)/(c)): guess P* = 0 at the unknown nodes; Step II u_i* = u_hat_i + d_i [P*_(I-1) - P*_I] where u_hat is the number the question calls the guessed
   velocity and the outlet node has the given P (so 25-5b has u3* = 5 + 7.5 (0 - 10) = -70); Step III coefficient table CAW = d_w, CAE = d_e, CAP = sum, Su = u*_w - u*_e, d_1 = 0, P'_outlet = 0;
   Step IV P = P* + P', u_i = u_i* + d_i [P'_(I-1) - P'_I]; Step V check b = u_w - u_e = 0. The final answer does not depend on the guess (give this as a shortcut check).
   Tapering duct (a3-06): CAW = A_w d_w, CAE = A_e d_e, Su = A_w u*_w - A_e u*_e; A4 is not used.
5. Known ambiguities to state in `assumptions`: "N node points" (m26-3: sir uses 5 divisions = 6 nodes; also give the literal 5-node result from ref-answers); 25-5c does not print d (sir uses 1.0);
   25-3c: sir's April solution uses the full storage term at the insulated end node (row -T5 + 3 T6 = 2 T6^0) while his 2026 slides use half; 25-1c prints no Mach numbers (sir's solution uses 1/2, 1, 2);
   the assignment prints cos for the fin (a2-02, m26b-1b) where a fin gives cosh; the assignment tables for a3-01/a3-02 list x = 0..2.0 which does not fit L; no dt is printed for a1-03, a2-03, m26b-1c (stability picks it).
6. a3-03 (QUICK) is degenerate (cell Peclet 100). Give the QUICK face formulas, the coefficient table (values in ref-answers) and say clearly that the full result is not physical. It is not in sir's notes or the April paper: mark it `extension`.

Sir's handwritten April 2025 solution (40 pages, one PNG per page): `packs/ME46220/built/site/img/apr25/s01.png` ... `s40.png`. Page map: Q1a p1, Q1b p2, Q1c p3, Q2a p4, Q2b 5-7, Q2c 8-11,
Q3a 12, Q3b 13-15, Q3c 16-20, Q4a 21-22, Q4b 23-26, Q4c 27-30, Q5a 31, Q5b 32-35, Q5c 36-40. LOOK at the pages for the questions you write (Read tool on the PNG): the April solutions must follow his steps and wording.
Sir's MST solution method and numbers are typed in `packs/ME46220/built/answer-key.html`; the assignments and theory answers solved in the same layout are typed in `packs/ME46220/built/exam-pack.html`
(read both: they are your first draft of the content; improve the layout to the pyq-solutions format). Sir's decks, digested: `packs/ME46220/digest/unit-1-2.md`, `unit-3-4.md`, `unit-5.md` (formulas, slide numbers).

## Topic ids (use exactly these in "topic")
u1 Governing equations, boundary conditions and type of PDE
- u1-t1 What CFD is, how a CFD code works (pre-processor, solver, post-processor) and the general transport equation (mass, momentum, energy)
- u1-t2 Boundary conditions: Dirichlet, Neumann, Robin, interface
- u1-t3 Classification of second-order PDEs: elliptic, parabolic, hyperbolic (discriminant B^2-4AC, eigenvalue method, Euler-Tricomi, velocity potential)
u2 Finite difference method
- u2-t1 Finite difference formulas from the Taylor series, and Gauss elimination (direct) with Gauss-Seidel (iterative) for the algebraic system
- u2-t2 Steady 1-D conduction by FDM: general procedure, heat source, fixed, flux and insulated ends
- u2-t3 Unsteady 1-D conduction by FDM: FTCS, theta scheme: explicit, implicit, Crank-Nicolson; Fourier number and stability
- u2-t4 Accuracy of finite difference solutions: consistency, stability, convergence
u3 Finite volume method for diffusion
- u3-t1 FVM procedure and steady 1-D diffusion: control volume, CAW, CAE, CAP, Su, boundary half-CVs, convective faces
- u3-t2 Fins by FVM
- u3-t3 Unsteady 1-D diffusion by FVM: explicit, implicit, Crank-Nicolson
u4 Finite volume method for convection-diffusion
- u4-t1 1-D steady convection-diffusion: F, D, Peclet number, central (CDS) and upwind (UDS) differencing, source, flux inlet
- u4-t2 Properties of discretisation schemes: conservativeness, boundedness, transportiveness; assessment of CDS; QUICK, hybrid and power-law in brief
u5 Flow field by FVM, SIMPLE
- u5-t1 Pressure-velocity coupling: staggered grid, momentum and pressure-correction equations (derivation)
- u5-t2 SIMPLE algorithm (flow chart, steps) and 1-D duct numericals (3 nodes, 4 nodes, tapering duct)

Suggested question to topic map (you may move a question if another topic fits better; every question of your unit needs a topic that exists):
u1: 25-1a, m26-1 -> u1-t1; 25-1b, 25-1c, m26-2, a1-01 -> u1-t3.
u2: 25-2a -> u2-t4; 25-2b, m26-3, a1-02 -> u2-t2; 25-2c, m26-4, a1-03 -> u2-t3.
u3: 25-3a, m26b-1a, 25-3b, a2-01 -> u3-t1; m26b-1b, a2-02 -> u3-t2; 25-3c, m26b-1c, a2-03 -> u3-t3.
u4: 25-4a, a3-03 -> u4-t2; 25-4b, 25-4c, m26b-2a, m26b-2b, a3-01, a3-02 -> u4-t1.
u5: 25-5a, 25-5b, 25-5c, a3-04, a3-05, a3-06 -> u5-t2 (u5-t1 is theory: derivation; give it figures/examples but no PYQ).
Repeat classification: first occurrence in the order April 2025, MST-1, MST-2, assignments is `none`; later twins are `exact` (same data or same words; a3-04 of 25-5b; a3-05 of 25-5c; a2-02 of m26b-1b; a2-03 of m26b-1c) or `concept` (same method, other data; for example m26-3 and a1-02 of 25-2b).

## Output: three kinds of files per unit, in `packs/ME46220/units/uN/`
Copy the structure of the FEA and DS/ML packs exactly (they build and render): look at `packs/ME46020/units/u4/` and `packs/ME46327/units/u2/` first.
- `unit.json` like `packs/ME46020/units/u4/unit.json` (keys: id, no, title, syllabus, blurb, weight, topicOrder, numericalTypes, revision{formulas, definitions, mustDraw, twoMarkers, sevenMarkers, checklist}, map). The syllabus text is in `packs/ME46220/course.json` (units[].short) and `packs/ME46220/digest/`.
- `topic-K.json` (K = 1, 2, ... in topicOrder) like `packs/ME46020/units/u4/topic-3.json`. Required: id, unit, order, title, priority, intro, beginner (>= 2 blocks), figures (a list; [] is fine, an own svg is better where a drawing earns marks:
  control volume with W P E and faces w e, staggered grid, CFD code flow chart, SIMPLE flow chart), definitions{dense, book, simple, real}, exam{two, three, seven, mistakes}, recall{short >= 3, mcq >= 3 (4 options, 4 why lines, answer index 0-3), numerical optional}, summary{takeaways: exactly 5, ...}, pyqRefs.
  Marks in exam{} use 7 (the April 2025 part size) as the long answer. 'mcq' answers must be unambiguous.
- `pyq-solutions.json`: an object keyed by question id, one entry for EVERY question whose slotUnit is your unit (see `build.py`: it fails otherwise). Entry format below.

### pyq-solutions.json entry (copy the style of `packs/ME46020/units/u4/pyq-solutions.json` and `packs/ME46327/units/u2/pyq-solutions.json`)
```
"25-2b": { "topic": "u2-t2", "kind": "numerical" | "theory" | "mixed",
  "repeat": {"type": "none"|"exact"|"concept"|"extension", "of": "<head id or null>", "note": "..."},
  "solution": {
    "asks": "plain words: what the question wants and the method",
    "terms": [{"t": "...", "d": "..."}],
    "given": ["$...$"], "find": ["..."],            (numericals)
    "formulas": [{"name": "...", "latex": "$$...$$", "where": "every symbol"}],
    "why": "one paragraph: the idea behind the method",
    "steps": [{"say": "Step I: ...", "latex": "$$...$$"}],  (the exam answer, in the order to write it; matrices and tables are steps)
    "answer": "final result(s) with units",
    "checklist": ["what the examiner gives marks for", ...],
    "assumptions": ["..."],
    "explain": ["3-4 plain-English lines for understanding"],
    "examTip": "what to write first, common slip" },
  "check": [{"name": "...", "py": "python expression", "expect": number, "tol": number}]   (REQUIRED for numerical/mixed) }
```
- Theory answers (25-1a, m26-1, 25-2a, 25-3a, m26b-1a, 25-4a, 25-5a): `steps` are the answer's points in sir's wording and writing order (6-10 points for 7 marks), each a full sentence; put the diagram to draw in `figureHint`
  (CFD code flow chart: three boxes pre-processor, solver, post-processor with sir's bullets; SIMPLE flow chart: Step I guess P*, u*; Step II momentum; Step III pressure correction; Step IV update; Step V converged? loop back). Use `packs/ME46220/built/exam-pack.html` Theory 1 to 6 as the starting text.
- `check[].py` may use only: sqrt sin cos tan atan asin acos radians degrees pi log log10 exp atan2 fabs abs min max round pow and plain arithmetic. No numpy, no lists. Write closed-form numbers, for example the Gauss back-substitution
  `(850+2*775)/3` expect 800 tol 0.001, `(1000*0.005**2)/0.5` expect 0.05. Check the final answer AND 2-3 key intermediates (coefficients, Su, the eliminated row, one node). For solutions whose answer comes from a linear solve,
  check by substituting your printed answer into one equation (for example `-575+2*800-775` expect 250) as well as by the back-substitution arithmetic.

## Accuracy rules (P0)
1. Every number comes from `ref-answers.json` or from a Python scratch run that matches it. Never type a number you did not compute. State the temperatures to 2 decimals (3 for the SIMPLE pressures) and the units.
2. Use the paper's own data. Do not invent data. If something is missing, write it in `assumptions`.
3. LaTeX inside JSON: every backslash doubled. No raw tabs or newlines in strings (a single backslash before t, f, r, n, b, a corrupts text: `\theta`, `\frac`, `\rho`, `\nu` must be written `\\theta`, `\\frac`, `\\rho`, `\\nu`).
   Write the JSON with a Python script (`packs/ME46220/tools/gen_uN.py`) that builds a dict and does `json.dump(d, f, ensure_ascii=False, indent=1)`; write that script with the file-writing tool (the Write tool), never a bash heredoc.
4. Do not write the question wording (`text`): it is injected from pyq-source.json. Do not edit any file outside `packs/ME46220/units/uN/`, `packs/ME46220/tools/gen_uN.py` and scratch files in the scratchpad.
5. No Co-Authored-By trailers, no AI disclosure lines, no commits, no pushes, no installs, no network.
6. Style: plain English first, short sentences, no em dashes. He reads Hinglish but this site is English. Explain WHY a step is done in `why`/`explain`.

## Build and check (run from `C:/Users/Atishay Jain/Desktop/codes masti/masti/cnc/college/auto`)
`python -I tools/build.py --pack ME46220 uN` must exit 0 for your unit (errors name the file and the field). Keep working until it does. A build that failed to start does not count.
Report: files written, build result (exit code + the last 10 lines), the list of checks per question, and every place where you deviated from sir's page or from ref-answers.

## Rule added 9 Dec 2026 (his ask, high weight; copy into every future course SPEC)
Every step of every solution carries a one-line WHY (where the equation comes from, why the derivative is replaced, what each term means physically, why the boundary row looks that way) and the solution ends with a CHECK line he can write in the exam (profile shape, symmetry, mass balance). New terms are named in full the first time (FTCS = Forward Time Central Space). Reason: he learns the steps by rote, and one unfamiliar word in the paper breaks his confidence; the why lines are also the extra marks.
