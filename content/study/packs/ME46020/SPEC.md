# ME46020 FEA pack: spec for the solution writers and the site builder (21 Nov 2026)

Exam: 23 Nov 2026, 14:00 IST, 3 h, 70 marks. Paper shape (2023 and 2025 end-sems): 5 questions, one per unit;
each has (a)(b)(c) of 7 marks, attempt ANY TWO -> 14 per question. No 2-mark parts.
Faculty: Gaurav Suryavanshi. Textbooks: Seshu; Chandrupatla & Belegundu.

Questions (word for word): packs/ME46020/pyq-source.json (59 items). Raw scans: packs/ME46020/raw/png/*.png
(April2025*, Feb2023* p1-2 = papers; Feb2023 p3-5 = a textbook worked example of the same spring problem in N/mm;
MSTISolution* = sir's own MST-I solution; TrussProblemSolu* = sir's truss handout; Assignment01* = assignment).

## Topic ids (use exactly these in "topic")
u1 Approximate methods and energy principles
- u1-t1 FEM basics: model/simulation/prototype, steps of FEM, discretization, element/node/DOF, errors, advantages and limits, approaches
- u1-t2 Weighted residual methods: point collocation, subdomain, least squares, Galerkin
- u1-t3 Strong form, weak form, essential and natural boundary conditions
- u1-t4 Minimum potential energy and Rayleigh-Ritz (springs, bars, beams)
u2 1-D elements
- u2-t1 Shape functions: linear (2-node) and quadratic (3-node) bar elements
- u2-t2 Bar element: stiffness matrix, load vector, assembly, stepped bars, self-weight, reactions, stress
- u2-t3 1-D heat conduction and torsion elements
u3 Beams, trusses, frames
- u3-t1 Truss element: local to global, transformation, stiffness in global coordinates, stresses
- u3-t2 Euler-Bernoulli beam element: Hermite shape functions, stiffness, work-equivalent loads
u4 2-D elements
- u4-t1 CST triangle: shape functions, area coordinates, interpolation
- u4-t2 Rectangle, quadrilateral, natural coordinates, isoparametric elements
- u4-t3 Gauss quadrature
u5 Dynamic analysis
- u5-t1 Consistent mass matrix, bar natural frequencies, eigenvalue problem
- u5-t2 Eigenvalues/eigenvectors, modal analysis, Hamilton's principle, damping

## Output format: units/uN/pyq-solutions.json, an object keyed by question id
Copy the style of packs/ME46018/units/u5/pyq-solutions.json (read entry "23-5c" for a numerical, any "derivation"/"theory" one for text).
Each entry:
{ "topic": "u2-t2", "kind": "numerical" | "derivation" | "theory" | "mixed",
  "repeat": {"type": "none"|"exact"|"concept"|"extension", "of": "<other id or null>", "note": "..."},
  "solution": {
    "asks": "plain words: what the question wants and the method",
    "terms": [{"t": "...", "d": "..."}],
    "given": ["$...$"], "find": ["..."]            (numericals only)
    "formulas": [{"name": "...", "latex": "$$...$$", "where": "every symbol with unit"}],
    "why": "one paragraph: the idea behind the method",
    "steps": [{"say": "...", "latex": "$$...$$"}],  (the exam answer, in the order to write it)
    "answer": "final result(s) with units",
    "checklist": ["what the examiner gives marks for", ...],
    "assumptions": ["..."],
    "explain": ["3-4 plain-English lines for understanding"],
    "examTip": "what to write first, common slip",
    "figureHint": "what to sketch (required for derivations that plot shape functions, trusses, beams)" },
  "check": [{"name": "...", "py": "python expression", "expect": number, "tol": number}]   (REQUIRED for numerical/mixed) }
check.py may use only: sqrt sin cos tan atan asin acos radians degrees pi log log10 exp atan2 fabs abs min max round pow
and plain arithmetic. No numpy, no list comprehension over matrices; write the closed-form numbers.

## Accuracy rules (P0)
- Solve with the method the question names (Galerkin means Galerkin, Rayleigh-Ritz means R-R). Follow sir's style where his
  MST-I solution or truss handout shows it (read those PNGs for the relevant questions).
- Before writing any number, compute it in Python yourself (scratch script), then put the same expression in check[].
- Use the paper's own data and units. 23-1c prints N/m: solve in N/m (u2 = 2 m, u3 = 3 m) and add one assumption line that the
  textbook version uses N/mm (2 mm, 3 mm). Never invent data. If data is missing, say "assume" and state it (the 2025 paper allows it).
- 25-4a: node 4 is printed (b,0) but is (0,b); say so in assumptions.
- a1-10 mixes y and u: treat as one unknown, say so.
- m26-2: E is not printed; assume E_steel = 200 GPa, E_al = 70 GPa and state it.
- LaTeX inside JSON: every backslash doubled. No control characters. Write the JSON with a Python script that builds a dict
  and json.dump(..., ensure_ascii=False, indent=1); write that script with the file-writing tool, never a bash heredoc.
- Repeats: mark "exact" when data and ask are the same (23-4b/25-4b, 23-5b/25-5a), "concept" when the same method with different
  data/wording (23-5a/25-5b, 23-2c/25-2a/a1-18, 23-2b/m26-1or/a1-22, 25-2c/m26-2, 23-1c/m26-1/a1-21, 25-1c/a1-20, 23-4a/25-4c/25-4a).
  "of" points to the newest end-sem appearance; the newest one carries the full solution, the older one may say "same as X" in
  steps but must still have its own answer for its own data.
