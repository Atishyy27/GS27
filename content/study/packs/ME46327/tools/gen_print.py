"""Printable DS/ML pack: analysis + syllabus + every PYQ by unit (to solve on paper) + answer key.
Writes print-questions.html and print-answers.html into the assembled site folder; PDFs are made with
chrome-headless-shell --print-to-pdf (never Edge)."""
import glob, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
OUT = r"C:/tmp/me46327-dsml4k-new"
SRC = {q["id"]: q for q in json.load(open(os.path.join(PACK, "pyq-source.json"), encoding="utf-8"))}
SOL = {}
for f in glob.glob(os.path.join(PACK, "units", "u*", "pyq-solutions.json")):
    SOL.update(json.load(open(f, encoding="utf-8")))
course = json.load(open(os.path.join(PACK, "course.json"), encoding="utf-8"))
HEADS = [q for _, ts in course["oneshot"]["plan"] for _, _, q, _ in ts]
UNITS = [(u["id"], u["title"]) for u in course["units"]]
e = lambda s: html.escape(str(s or ""), quote=False)


def name(k):
    q = SRC[k]
    return f"{q['exam']} {q['label'].split()[-1]}" if k.startswith("m") else f"{q['year']} {q['label']}"


def unit_of(k):
    return SOL[k]["topic"].split("-")[0]


kids = {}
for k in SRC:
    of = (SOL[k].get("repeat") or {}).get("of")
    if of:
        kids.setdefault(of, []).append(k)
exact = {k for k in SRC if (SOL[k].get("repeat") or {}).get("type") == "exact"}


def rank(k):
    return (0 if k in HEADS else 1, -len(kids.get(k, [])), SRC[k]["year"])


ANALYSIS = """
<h2 class="first">1. Paper pattern</h2>
<p>5 questions, one per unit. Each: (a) OR (b), 14 marks. 2025 Q4 was "any two of (a)(b)(c)" at 7 each. Total 70, pass 22.
Every question offers one numerical; the other option is usually theory.</p>
<h2>2. Year by year (option a / option b)</h2>
<table class="grid"><tr><th>Q</th><th>2022</th><th>2023</th><th>2024</th><th>2025</th></tr>
<tr><td>Q1</td><td>Least squares / Eigen</td><td>Least squares / Projection</td><td>SVD / Least squares</td><td>Least squares / SVD</td></tr>
<tr><td>Q2</td><td>z test two-sample / Mean, median, mode, MAD + plots</td><td>z test two-tailed / Missing values</td><td>Chi-square on variance / Missing values</td><td>Errors + z test one-tailed / PCA numerical</td></tr>
<tr><td>Q3</td><td>Steepest descent / Lagrange</td><td>Steepest descent / Feature scaling</td><td>GD with 4 learning rates / GD variants</td><td>Steepest descent / Missing values</td></tr>
<tr><td>Q4</td><td>Multiple regression / Line + R&sup2;</td><td>Regularised / Kernel + 2nd-degree fit</td><td>Feature scaling / Line + R&sup2;</td><td>Any 2: Regularised, Kernel, Line + R&sup2;</td></tr>
<tr><td>Q5</td><td>KNN theory / Performance measures</td><td>Confusion matrix / K-means</td><td>KNN numerical / 3-class confusion</td><td>Confusion (cat/dog) / AND neuron + BCE</td></tr></table>
<p class="note">MST-2 2025: missing values; OR neuron + BCE; TPR, FPR, ROC. MST-1 2026: eigen decomposition; LDA; least squares (= 2022 data). MST-2 2026: z test; gradient descent; regression + R&sup2;.</p>
<h2>3. Priority</h2>
<table class="grid"><tr><th>Tier</th><th>Topic</th><th>Came in</th></tr>
<tr><td><b>Every paper</b></td><td>Least squares (normal equations)</td><td>4 of 4 end-sems + MST</td></tr>
<tr><td><b>Every paper</b></td><td>Steepest / gradient descent numerical</td><td>4 of 4 + MST</td></tr>
<tr><td><b>Every paper</b></td><td>Hypothesis test (z or chi-square)</td><td>4 of 4 + MST</td></tr>
<tr><td><b>Every paper</b></td><td>Confusion matrix and metrics</td><td>4 of 4 + MST</td></tr>
<tr><td><b>Every paper</b></td><td>Regression numerical (line + R&sup2; or 2nd-degree fit)</td><td>4 of 4 + MST</td></tr>
<tr><td>Strong</td><td>Missing values (theory)</td><td>3 end-sems + MST, word for word</td></tr>
<tr><td>Strong</td><td>Regularised regression; Kernel regression</td><td>2023, 2025</td></tr>
<tr><td>Strong</td><td>SVD</td><td>2024, 2025</td></tr>
<tr><td>Strong</td><td>Feature scaling</td><td>2023, 2024, word for word</td></tr>
<tr><td>Medium</td><td>KNN; Neuron AND/OR + BCE; PCA; LDA</td><td>2 each (PCA + LDA on sir's board list)</td></tr>
<tr><td>Low</td><td>Eigen, projection, K-means, Lagrange, descriptive stats, multiple regression</td><td>once each</td></tr></table>
<p class="note"><b>Word-for-word repeats:</b> 2023 Q1(a) = 2025 Q1(a); 2022 Q1(a) = MST-I 2026 Q3; 2023 Q3(a) = 2025 Q3(a); missing values 2023, 2024, 2025, MST-2 2025; feature scaling 2023 Q3(b) = 2024 Q4(a).</p>
<h2>4. Syllabus (printed, ME46327, Syllabus 2025-26 pp 83-84; 70 theory + 30 class work)</h2>
<ol class="syl">
<li><b>Intro to data science:</b> concept, traits of big data, web scraping, analysis vs reporting.</li>
<li><b>Python tools:</b> Matplotlib, NumPy, scikit-learn, NLTK; bar, line, scatter charts; reading files, scraping, APIs; cleaning and munging, rescaling, dimensionality reduction.</li>
<li><b>Maths:</b> vectors, matrices; describing data, correlation, Simpson's paradox, correlation vs causation; dependence, conditional probability, Bayes, random variables, normal distribution, CLT; hypothesis testing, confidence intervals, p-hacking, Bayesian inference.</li>
<li><b>Machine learning:</b> overfitting, train/test split, supervised / unsupervised / reinforcement; linear regression assumptions; ridge, lasso, elastic net; Naive Bayes, KNN, logistic regression, SVM, decision trees, random forest; classification errors; time series; neural networks; deep learning overview.</li>
<li><b>Case studies:</b> weather forecasting, stock market prediction, object recognition, real-time sentiment analysis.</li></ol>
<p><b>Sir's board list (what the paper follows):</b> Unit I matrix rank, null space, Ax = b, eigenvalue decomposition, SVD. Unit II probability distributions, hypothesis testing, types of errors, different tests, EDA. Unit III optimisation: one- and two-variable problems, gradient descent. Unit IV linear regression, KNN regression, regularisation, kernel regression. Unit V logistic regression, confusion matrix, performance measures, KNN. Plus PCA, LDA, some theory.</p>
<p class="note"><b>Printed but never asked in 4 papers:</b> web scraping, big data, Python toolkits, Simpson's paradox, CLT, Naive Bayes, SVM, decision tree, random forest, time series, deep learning, case studies.
<b>On the board but not asked yet (most likely new):</b> rank and null space, KNN regression, logistic regression on its own.</p>
<p class="note"><b>How to use this print:</b> solve every starred question on paper first (one per topic, the newest version), then the rest. Check with the answer key. Full working: me46327-dsml4k.vercel.app (One-shot).</p>
"""

qs_html, key_html, counts = [ANALYSIS], [], []
for uid, title in UNITS:
    items = sorted([k for k in SRC if unit_of(k) == uid and k not in exact], key=rank)
    counts.append((uid, len(items)))
    qs_html.append(f'<section class="unit"><h2>{e(title)} <span>({len(items)} questions; starred first)</span></h2><ol>')
    key_html.append(f'<section class="ku"><h2>{e(title)}</h2><ol>')
    for k in items:
        same = [x for x in kids.get(k, []) if x in exact]
        star = "&#9733; " if k in HEADS else ""
        extra = f'<div class="also">Same question also asked as: {e(", ".join(name(x) for x in same))}</div>' if same else ""
        qs_html.append(f'<li><b>{star}{e(name(k))}</b> [{SRC[k]["marks"]} marks]<div class="q">{e(SRC[k]["text"])}</div>{extra}</li>')
        key_html.append(f'<li><b>{e(name(k))}</b>: {e(SOL[k]["solution"].get("answer"))}</li>')
    qs_html.append("</ol></section>")
    key_html.append("</ol></section>")

CSS = """body{font:12px/1.45 Georgia,serif;margin:0;color:#111}h1{font-size:17px;margin:0 0 4px}
h2{font-size:14px;border-bottom:2px solid #1f3a5f;margin:12px 0 5px;padding-bottom:2px;page-break-after:avoid}h2 span{font-size:11px;color:#555;font-weight:normal}
.unit{page-break-before:always}li{margin:0 0 8px;page-break-inside:avoid}.ku li{margin:0 0 5px}
.q{margin:2px 0}.also{font-size:11px;color:#7a4b00}.note{font-size:11px;color:#333}
table.grid{border-collapse:collapse;width:100%;font-size:11px;page-break-inside:avoid}table.grid td,table.grid th{border:1px solid #999;padding:2px 4px;vertical-align:top}
table.grid th{background:#e8edf3}ol.syl li{margin:0 0 3px}.katex{font-size:1em}
@page{size:A4;margin:12mm 12mm}"""


def page(title, sub, body):
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{e(title)}</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css"><style>{CSS}</style></head><body>
<h1>{e(title)}</h1><p class="note">{e(sub)}</p>{''.join(body)}
<script src="vendor/katex/katex.min.js"></script><script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});</script>
</body></html>"""


open(os.path.join(OUT, "print-questions.html"), "w", encoding="utf-8").write(
    page("DS/ML ME46327: PYQ analysis, syllabus, and every past question to solve on paper",
         "End-sems Nov-Dec 2022, 2023, 2024, 2025 and MST-2 2025, MST-1 2026, MST-2 2026. Word-for-word repeats are merged. Exam Thu 3 Dec 2026, 2-5 PM.",
         qs_html))
open(os.path.join(OUT, "print-answers.html"), "w", encoding="utf-8").write(
    page("DS/ML ME46327: answer key (final answers only)", "Check after solving. Full working on the site: Past Qs or One-shot.", key_html))
print(counts, "total", sum(c for _, c in counts), "merged exact repeats", len(exact))
