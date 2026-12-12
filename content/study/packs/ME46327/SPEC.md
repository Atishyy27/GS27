# ME46327 Data Science and ML pack: spec for the solution writers (1 Dec 2026)

Exam: Thu 3 Dec 2026, 14:00 IST, 3 h, 70 marks. Paper shape (2022-2025 end-sems): 5 questions, one per unit.
Q1, Q2, Q3, Q5: (a) OR (b), 14 marks. Q4: (a) OR (b) 14 marks, except 2025: any two of (a)(b)(c) at 7 each.
MSTs: 3 questions of 10 marks, attempt any two.

The student failed his last paper (FEA) because he had read solutions but never written them. So every solution here
must be the exact answer he would WRITE in the exam, in order, step by step, short lines, every number shown.

Questions (word for word): `packs/ME46327/pyq-source.json` (50 items; `slotUnit` = the unit that owns it).
Scans: `packs/ME46327/raw/png/*.jpg` (only if a question text is unclear).
**Reference numbers: `packs/ME46327/ref-answers.json`, keyed by question id, computed with numpy. Your numbers MUST match
these.** If your hand working disagrees, the reference wins; find your slip.

## Topic ids (use exactly these in "topic")
u1 Linear algebra for data science
- u1-t1 Least-squares solution of Ax = b (normal equations A^T A x = A^T b), error vector, projection onto a subspace
- u1-t2 Eigenvalues and eigenvectors, eigen decomposition A = P D P^-1, rank and null space, geometric meaning
- u1-t3 Singular value decomposition (SVD): construction and applications
u2 Statistics, hypothesis tests and data handling
- u2-t1 Descriptive statistics and EDA: mean, median, mode, variance, MAD, plots
- u2-t2 Hypothesis testing: H0/H1, type I/II errors, significance, power, one- and two-sample z test, chi-square test for variance
- u2-t3 Data preprocessing: missing values, feature scaling (min-max, standardisation, robust, unit vector)
- u2-t4 Dimensionality reduction: PCA (covariance, eigenvectors, projection) and LDA (Fisher: Sw, w = Sw^-1 (m1 - m2))
u3 Optimisation
- u3-t1 Classical optimisation: one and two variable, stationary points, Hessian test, Lagrange multipliers
- u3-t2 Cauchy steepest descent (exact line search) and gradient descent with fixed learning rate, variants (batch, stochastic, mini-batch, momentum, Adam)
u4 Regression
- u4-t1 Linear regression by least squares: slope, intercept, R^2, adjusted R^2, multiple and polynomial regression
- u4-t2 Regularised regression (ridge, lasso, elastic net), kernel regression and KNN regression
u5 Classification and clustering
- u5-t1 KNN classification
- u5-t2 Confusion matrix and performance measures: accuracy, precision, recall/TPR, specificity, FPR, F1, ROC, multi-class
- u5-t3 Artificial neuron / perceptron (AND, OR gates), logistic regression, binary cross-entropy
- u5-t4 K-means clustering

## Output: three kinds of files per unit, in `packs/ME46327/units/uN/`
Copy the structure of the FEA pack exactly (it builds and renders):
- `unit.json` like `packs/ME46020/units/u4/unit.json` (keys: id, no, title, syllabus, blurb, weight, topicOrder, numericalTypes, revision{formulas, definitions, mustDraw, twoMarkers, sevenMarkers, checklist}, map). `syllabus` = the sir's board line for your unit (course.json facultyHints) plus the printed syllabus words. `map` = a short list of the repeated question patterns with counts, like FEA u4.
- `topic-K.json` like `packs/ME46020/units/u4/topic-3.json` (required: id, unit, order, title, priority, intro, beginner (>= 2 blocks), figures (a list, [] is fine), definitions{dense, book, simple, real}, exam{two, three, seven, mistakes}, recall{short >= 3, mcq >= 3 with 4 options, answer index 0-3, 4 'why' lines}, summary{takeaways exactly 5, oneMinute}).
- `pyq-solutions.json`: an object keyed by question id, one entry for EVERY question whose slotUnit is your unit. Format below.

### pyq-solutions.json entry (copy the style of `packs/ME46020/units/u4/pyq-solutions.json`)
```
"25-4c": { "topic": "u4-t1", "kind": "numerical" | "theory" | "mixed",
  "repeat": {"type": "none"|"exact"|"concept", "of": "<head id or null>", "note": "..."},
  "solution": {
    "asks": "plain words: what the question wants and the method",
    "terms": [{"t": "...", "d": "..."}],
    "given": ["$...$"], "find": ["..."],            (numericals)
    "formulas": [{"name": "...", "latex": "$$...$$", "where": "every symbol"}],
    "why": "one paragraph: the idea behind the method",
    "steps": [{"say": "...", "latex": "$$...$$"}],  (the exam answer, in the order to write it; a table of sums is a step)
    "answer": "final result(s)",
    "checklist": ["what the examiner gives marks for", ...],
    "assumptions": ["..."],
    "explain": ["3-4 plain-English lines for understanding"],
    "examTip": "what to write first, common slip" },
  "check": [{"name": "...", "py": "python expression", "expect": number, "tol": number}]   (REQUIRED for numerical/mixed) }
```
- Theory answers (missing values, regularisation, kernel regression, KNN theory, ROC, SVD applications...): `steps` are the
  answer's points in writing order, 8-14 points for a 14-mark answer, each a full sentence, with a small example or formula
  where it earns marks. Include the diagram to draw in `figureHint` (e.g. "sketch the ROC curve: FPR on x, TPR on y, diagonal = random").
- Mixed questions (theory + numerical, e.g. 24-1a "construct SVD and discuss applications"): do both, numerical first.
- `check[].py` may use only: sqrt sin cos tan atan asin acos radians degrees pi log log10 exp atan2 fabs abs min max round pow
  and plain arithmetic. No numpy, no lists. Write closed-form numbers, e.g. `(121-112)/(8*sqrt(0.2))` expect 2.5156 tol 0.001.
  Check the final answer AND 2-3 key intermediates (sums, A^T A entries, z, R^2...).

## Accuracy rules (P0)
1. Every number comes from `ref-answers.json` or from a Python scratch run that matches it. Never type a number you did not compute.
2. Use the paper's own data. Do not invent data. If something is missing, write it in `assumptions` (e.g. K-means initial centroids
   = observations 1 and 5; z test direction).
3. Conventions (state them in assumptions where used): sample variance/covariance with n-1; adjusted R^2 = 1 - (1-R^2)(n-1)/(n-k-1)
   with k = 1 predictor; steepest descent uses the exact step lambda* = (g^T g)/(g^T Q g) for a quadratic (show how lambda* comes
   from d f(X - lambda g)/d lambda = 0); gradient descent with a given alpha uses X_new = X - alpha * grad f.
4. Hypothesis tests: write H0, H1, the test statistic formula, the value, the critical value from the paper, the decision, and a one-line
   conclusion in plain words. 22-2a is a two-sample z test (H1: mu1 > mu2, one-tailed). 24-2a is chi-square on variance (upper tail).
5. LaTeX inside JSON: every backslash doubled. No raw tabs/newlines in strings. Write the JSON with a Python script
   (`packs/ME46327/tools/gen_uN.py`) that builds a dict and does `json.dump(d, f, ensure_ascii=False, indent=1)`; write that script
   with the file-writing tool, never a bash heredoc.
6. Do not author the question text; the build injects it.

## Repeats (the "of" side is the head; the head carries the fullest answer; EVERY child still gets its own complete answer for its own data)
- u1: 23-1a exact of 25-1a; 22-1a concept of 25-1a; 24-1b concept of 25-1a; m26-3 concept of 25-1a (note: same data as 22-1a);
  24-1a concept of 25-1b (SVD); m26-1 concept of 22-1b (eigen); 23-1b none (projection).
- u2: 23-2a, 22-2a, m26b-1 concept of 25-2a (z tests); 24-2a none (chi-square); 23-2b, 24-2b, m25b-1 exact of 25-3b (missing values);
  23-3b exact of 24-4a (feature scaling); 22-2b none; 25-2b none (PCA); m26-2 none (LDA).
- u3: 23-3a exact of 25-3a; 22-3a, 24-3a, m26b-2 concept of 25-3a; 24-3b none; 22-3b none.
- u4: 22-4b, 24-4b, m26b-3 concept of 25-4c; 23-4a concept of 25-4a; 23-4b concept of 25-4b; 22-4a none.
- u5: 22-5a concept of 24-5a (KNN); 23-5a, 24-5b, 22-5b, m25b-3 concept of 25-5a (confusion/ROC); m25b-2 concept of 25-5b (neuron); 23-5b none (K-means).
Heads have repeat.type "none" and note "first/newest appearance; repeats point here".
