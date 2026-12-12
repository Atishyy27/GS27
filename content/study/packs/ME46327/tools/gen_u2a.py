"""Write the Unit 2 (part A) files for ME46327: unit.json, topic-1.json, topic-2.json, pyq-solutions.json.

  python packs/ME46327/tools/gen_u2a.py     (run from anywhere)

Owned files only: units/u2/unit.json, units/u2/topic-1.json, units/u2/topic-2.json, units/u2/pyq-solutions.json
(pyq-solutions.json holds only the six ids 22-2a, 22-2b, 23-2a, 24-2a, 25-2a, m26b-1).
Numbers were checked against ref-answers.json (22-2a z 2.5156, 23-2a z 3.25, 24-2a chi2 29.07,
25-2a z 3.0, m26b-1 z 3.776) and by a scratch run for the worked example in 22-2b.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT_DIR = os.path.normpath(os.path.join(HERE, "..", "units", "u2"))
os.makedirs(UNIT_DIR, exist_ok=True)


def dump(name, data):
    path = os.path.join(UNIT_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("wrote", path)


# ---------------------------------------------------------------- unit.json
unit = {
    "id": "u2",
    "no": 2,
    "title": "Statistics, hypothesis tests and data handling",
    "syllabus": r"Unit II (sir's board line): probability distributions, hypothesis testing, types of errors, different tests, exploratory data analysis; plus PCA, LDA and some theory. Pack scope: descriptive statistics and EDA, hypothesis tests (z test, chi-square test on variance), missing values, feature scaling, PCA, LDA.",
    "blurb": "Summary statistics and plots, z and chi-square tests with H0, H1, errors and power, then cleaning and scaling data, and PCA and LDA.",
    "weight": "One of five end-semester questions: 14 of 70 marks, part (a) OR part (b). MSTs: 10 marks each, attempt any two of three.",
    "topicOrder": ["u2-t1", "u2-t2", "u2-t3", "u2-t4"],
    "numericalTypes": [
        {
            "id": "N1",
            "name": "One-sample z test (sigma known)",
            "formula": r"$z=\dfrac{\bar x-\mu_0}{\sigma/\sqrt{n}}$",
            "asked": ["23-2a", "25-2a", "m26b-1"],
            "how": "Write H0 and H1, pick one- or two-tailed, find sigma/sqrt(n), then z. Compare with the critical value or P-value. Conclude in plain words.",
        },
        {
            "id": "N2",
            "name": "Two-sample z test (sigma known, same for both)",
            "formula": r"$z=\dfrac{\bar x_1-\bar x_2}{\sigma\sqrt{\frac{1}{n_1}+\frac{1}{n_2}}}$",
            "asked": ["22-2a"],
            "how": "H1 is mu1 > mu2 for a reduction claim. Find the standard error first, then z, then the P-value 1 - Phi(z).",
        },
        {
            "id": "N3",
            "name": "Chi-square test on variance (upper tail)",
            "formula": r"$\chi^2=\dfrac{(n-1)s^2}{\sigma_0^2}$ with $n-1$ degrees of freedom",
            "asked": ["24-2a"],
            "how": "H1 is sigma^2 > sigma0^2 (upper tail). Compute chi2 and compare with the table value at alpha and n-1 df.",
        },
        {
            "id": "N4",
            "name": "Mean, median, mode, variance, MAD of a small sample",
            "formula": r"$\bar x=\dfrac{1}{n}\sum x_i,\quad s^2=\dfrac{1}{n-1}\sum(x_i-\bar x)^2,\quad \text{MAD}=\dfrac{1}{n}\sum|x_i-\bar x|$",
            "asked": ["22-2b"],
            "how": "Sum, divide by n. Sort for the median. Count for the mode. Write the deviations in a column, then square them and take absolute values.",
        },
    ],
    "revision": {
        "formulas": [
            {"name": "Sample mean", "latex": r"$\bar x=\dfrac{1}{n}\sum_{i=1}^{n}x_i$", "symbols": "x_i data values; n sample size"},
            {"name": "Sample variance", "latex": r"$s^2=\dfrac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)^2$", "symbols": "n-1 gives the unbiased estimate"},
            {"name": "Mean absolute deviation", "latex": r"$\text{MAD}=\dfrac{1}{n}\sum_{i=1}^{n}|x_i-\bar x|$", "symbols": "same units as the data"},
            {"name": "One-sample z test", "latex": r"$z=\dfrac{\bar x-\mu_0}{\sigma/\sqrt{n}}$", "symbols": "mu0 hypothesised mean; sigma known"},
            {"name": "Two-sample z test", "latex": r"$z=\dfrac{\bar x_1-\bar x_2}{\sigma\sqrt{1/n_1+1/n_2}}$", "symbols": "x1, x2 sample means; n1, n2 sizes; sigma common known sd"},
            {"name": "Chi-square test on variance", "latex": r"$\chi^2=\dfrac{(n-1)s^2}{\sigma_0^2}$", "symbols": "s^2 sample variance; sigma0^2 hypothesised variance; df = n-1"},
            {"name": "Power", "latex": r"$\text{Power}=1-\beta$", "symbols": "beta = P(Type II error) = P(fail to reject H0 | H1 true)"},
            {"name": "Min-max scaling", "latex": r"$x'=\dfrac{x-x_{\min}}{x_{\max}-x_{\min}}$", "symbols": "output in [0, 1]"},
            {"name": "Standardisation", "latex": r"$z=\dfrac{x-\mu}{\sigma}$", "symbols": "mean 0, sd 1 after scaling"},
            {"name": "Robust scaling", "latex": r"$x'=\dfrac{x-\text{median}}{\text{IQR}}$", "symbols": "IQR = Q3 - Q1"},
            {"name": "Unit vector scaling", "latex": r"$x'=\dfrac{x}{\lVert x\rVert}$", "symbols": "length of the row vector becomes 1"},
            {"name": "PCA covariance", "latex": r"$S=\dfrac{1}{n-1}X_c^{T}X_c$", "symbols": "X_c centred data; eigenvectors of S are the principal axes"},
            {"name": "LDA direction", "latex": r"$w=S_W^{-1}(m_1-m_2)$", "symbols": "S_W within-class scatter; m1, m2 class means"},
        ],
        "definitions": [
            {"term": "Type I error", "def": "Rejecting H0 when H0 is true. Probability = alpha."},
            {"term": "Type II error", "def": "Failing to reject H0 when H1 is true. Probability = beta."},
            {"term": "Level of significance", "def": "alpha, the Type I error probability fixed before the test."},
            {"term": "Power", "def": "1 - beta, the probability of correctly rejecting H0 when H1 is true."},
            {"term": "Missing values", "def": "Blank cells in the data; handled by deletion or imputation (mean, median or mode)."},
            {"term": "Feature scaling", "def": "Putting features on comparable ranges so no feature dominates distances or gradients."},
        ],
        "mustDraw": [
            {"title": "2x2 table of decisions", "hint": "rows: fail to reject / reject H0; columns: H0 true / H1 true; cells 1-alpha, beta, alpha, 1-beta"},
            {"title": "Normal curve with one-tailed critical value", "hint": "shade the upper tail beyond z_alpha; mark the test z outside it"},
            {"title": "Box plot", "hint": "min, Q1, median, Q3, max; outliers as dots beyond 1.5 IQR"},
        ],
        "twoMarkers": [
            {"q": "What is a Type I error?", "a": "Rejecting H0 when H0 is true; probability alpha."},
            {"q": "What is power?", "a": "1 - beta: the chance of rejecting H0 when H1 is true."},
            {"q": "Why divide by n-1 in the sample variance?", "a": "It corrects the bias from using the sample mean; the estimate is unbiased."},
            {"q": "Why is the median robust?", "a": "It depends only on the middle value(s), not on how large the extremes are."},
        ],
        "sevenMarkers": [
            {
                "title": "Two-sample z test (22-2a style)",
                "steps": [
                    "H0 mu1 = mu2; H1 mu1 > mu2 (one-tailed)",
                    "alpha and critical value or P-value",
                    "standard error sigma sqrt(1/n1 + 1/n2)",
                    "z = (x1 - x2) / SE, substitute",
                    "compare, decide, conclude in plain words",
                ],
                "keywords": ["H0", "H1", "one-tailed", "known sigma", "P-value", "reject / fail to reject"],
            },
            {
                "title": "Chi-square test on variance (24-2a style)",
                "steps": [
                    "H0 sigma^2 = 0.01; H1 sigma^2 > 0.01 (upper tail)",
                    "df = n - 1",
                    "chi2 = (n-1) s^2 / sigma0^2",
                    "compare with table chi2 at alpha",
                    "decide and conclude",
                ],
                "keywords": ["chi-square", "n-1", "upper tail", "normal population"],
            },
        ],
        "checklist": [
            "Write H0 and H1 and say one- or two-tailed, with the reason",
            "Write the test statistic formula before substituting",
            "Show the standard error or the denominator",
            "Compare with the critical value and say reject or fail to reject",
            "Give a one-line plain-English conclusion",
        ],
    },
    "map": [
        {
            "h": "★★ z tests: 3x in the source (23-2a, 25-2a, m26b-1) plus 22-2a two-sample",
            "sub": [
                "25-2a has the theory (errors, alpha, power) and the one-tailed SAT test; write theory first",
                "23-2a two-tailed mean test; m26b-1 two-tailed with 16 lectures",
                "22-2a two-sample z test with known sigma, one-tailed, P = 1 - 0.994132",
            ],
        },
        {
            "h": "★★ Chi-square test on variance: 1x (24-2a), upper tail, critical 30.14",
            "sub": ["chi2 = 19 x 0.0153 / 0.01 = 29.07 < 30.14, fail to reject"],
        },
        {
            "h": "★ Descriptive statistics + 8 plots: 1x (22-2b, 10 + 4 marks)",
            "sub": ["mean, median, mode, variance, MAD with formulas, one worked example, properties; then one line per plot"],
        },
    ],
}
dump("unit.json", unit)


# ---------------------------------------------------------------- topic-1.json (u2-t1)
topic1 = {
    "id": "u2-t1",
    "unit": "u2",
    "order": 1,
    "title": "Descriptive statistics and EDA",
    "priority": "high",
    "intro": {
        "what": "Descriptive statistics summarise a sample by where it is centred and how spread out it is. EDA plots show the shape.",
        "why": "Every test in this unit starts from a sample mean and a sample variance, so these must be fast and accurate.",
        "learn": [
            "write mean, median, mode, variance and MAD with their formulas",
            "compute them for a small sample with a deviation column",
            "say the main property of each measure",
            "name the plot to use for each data type",
        ],
    },
    "beginner": [
        {
            "h": "Centre: mean, median, mode",
            "body": [
                "Mean = sum / n. Median = middle value after sorting. Mode = most frequent value.",
                "Mean is pulled by outliers; median is not. Mode is the only one usable for categories.",
            ],
        },
        {
            "h": "Spread: variance and MAD",
            "body": [
                "Variance = sum of squared deviations from the mean, divided by n-1 for a sample.",
                "MAD (mean absolute deviation) = average of |x - mean|. Same units as the data, no squaring.",
            ],
        },
    ],
    "figures": [],
    "definitions": {
        "dense": "Sample mean is the sum over n. Sample variance divides the sum of squared deviations from the mean by n-1. MAD divides the sum of absolute deviations from the mean by n. Median is the middle sorted value. Mode is the most frequent value.",
        "book": "x-bar = (1/n) sum x_i; s^2 = (1/(n-1)) sum (x_i - x-bar)^2; MAD = (1/n) sum |x_i - x-bar|.",
        "simple": "Centre is where most values sit. Spread is how far they stray.",
        "real": "Average marks of a class, and how far marks scatter around that average.",
    },
    "exam": {
        "two": "Write the formula, then one property (e.g. median ignores extremes).",
        "three": "Formula, worked example with the deviation column, property for each.",
        "seven": "All five measures with formulas and the example, then the plot list for 4 marks.",
        "mistakes": [
            "dividing the variance by n instead of n-1 for a sample",
            "median of an even-size set: forgetting to average the two middle values",
            "MAD with squares (that is variance) or with signs (sums to 0)",
        ],
    },
    "recall": {
        "short": [
            {"id": "u2-t1-s1", "marks": 2, "q": "Define the mean absolute deviation (MAD).", "a": "MAD = (1/n) sum |x_i - x-bar|, the average absolute distance from the mean."},
            {"id": "u2-t1-s2", "marks": 2, "q": "Why is the median robust to outliers?", "a": "It depends only on the middle value(s) after sorting, not on how large the extremes are."},
            {"id": "u2-t1-s3", "marks": 3, "q": "Which plot shows the five-number summary, and what does it show?", "a": "Box plot: min, Q1, median, Q3, max, and outliers beyond 1.5 IQR."},
        ],
        "mcq": [
            {
                "id": "u2-t1-m1",
                "marks": 1,
                "q": "Which measure is least affected by one very large value?",
                "options": ["Mean", "Median", "Variance", "Range"],
                "answer": 1,
                "why": [
                    "The mean moves toward the large value.",
                    "Correct: the median depends only on the middle value.",
                    "The variance grows with the square of the large value.",
                    "The range is set by the largest value directly.",
                ],
            },
            {
                "id": "u2-t1-m2",
                "marks": 1,
                "q": "The sample variance divides the sum of squared deviations by",
                "options": ["n", "n-1", "n+1", "2n"],
                "answer": 1,
                "why": [
                    "n gives the population variance, not the sample one.",
                    "Correct: n-1 corrects the bias.",
                    "n+1 is not used.",
                    "2n is not used.",
                ],
            },
            {
                "id": "u2-t1-m3",
                "marks": 1,
                "q": "Which plot checks whether data follows a normal distribution?",
                "options": ["Pie chart", "Q-Q plot", "Bar chart", "Line chart"],
                "answer": 1,
                "why": [
                    "A pie chart shows shares of a whole.",
                    "Correct: points on a straight line mean the data matches the distribution.",
                    "A bar chart shows counts per category.",
                    "A line chart shows change over an order or time.",
                ],
            },
        ],
    },
    "summary": {
        "takeaways": [
            "Mean is the sum over n; median is the middle sorted value; mode is the most frequent value.",
            "Sample variance divides by n-1 and is in squared units.",
            "MAD is the average absolute deviation and is in the data's units.",
            "Median and MAD resist outliers; mean and variance do not.",
            "Box plot shows the five-number summary; Q-Q plot checks the distribution shape.",
        ],
        "oneMinute": "Centre: mean, median, mode. Spread: variance (n-1, squared units) and MAD (absolute, data units). Pick the plot by data type: histogram or box for numbers, bar or pie for categories, scatter for two variables, Q-Q for normality.",
    },
}
dump("topic-1.json", topic1)


# ---------------------------------------------------------------- topic-2.json (u2-t2)
topic2 = {
    "id": "u2-t2",
    "unit": "u2",
    "order": 2,
    "title": "Hypothesis testing",
    "priority": "high",
    "intro": {
        "what": "A hypothesis test decides between H0 (no effect, the default) and H1 (the claim) using a sample statistic.",
        "why": "Every question in this unit asks you to reject or fail to reject H0 and state the conclusion.",
        "learn": [
            "write H0 and H1, one- or two-tailed, with a reason",
            "state type I and type II errors and power",
            "compute a z statistic (one- or two-sample, sigma known) and a chi-square variance statistic",
            "write the decision and a plain conclusion",
        ],
    },
    "beginner": [
        {
            "h": "The steps of every test",
            "body": [
                "1. H0 and H1. 2. alpha. 3. Test statistic formula. 4. Substitute. 5. Critical value or P-value. 6. Decision. 7. Conclusion.",
            ],
        },
        {
            "h": "Errors and power",
            "body": [
                "Type I: reject H0 when it is true (probability alpha). Type II: fail to reject when H1 is true (beta). Power = 1 - beta.",
            ],
        },
    ],
    "figures": [],
    "definitions": {
        "dense": "H0 is the hypothesis tested (no change). H1 is the alternative. The significance level alpha is the Type I error probability. A test statistic compares the sample with H0. Reject H0 when the statistic falls in the critical region. Power is 1 - beta.",
        "book": "z = (x-bar - mu0)/(sigma/sqrt n); two-sample z = (x1-x2)/(sigma sqrt(1/n1+1/n2)); chi2 = (n-1)s^2/sigma0^2 with n-1 df.",
        "simple": "Assume no effect, then ask how unlikely your sample is under that assumption.",
        "real": "A court presumes innocence and convicts only on strong evidence.",
    },
    "exam": {
        "two": "H0, H1, statistic formula, value, critical value, decision, one line of conclusion.",
        "three": "Add the standard error and the error or power definition when asked.",
        "seven": "Full seven-step test with the theory points written first when the question asks for them.",
        "mistakes": [
            "writing H1 with the wrong direction (read the claim again)",
            "using a two-tailed critical value for a one-tailed test",
            "saying accept H0 instead of fail to reject H0",
            "forgetting n-1 for the chi-square df",
        ],
    },
    "recall": {
        "short": [
            {"id": "u2-t2-s1", "marks": 2, "q": "Define the level of significance.", "a": "alpha, the probability of a Type I error fixed before the test, e.g. 0.05."},
            {"id": "u2-t2-s2", "marks": 2, "q": "Write the chi-square statistic for a variance test and its degrees of freedom.", "a": "chi2 = (n-1)s^2/sigma0^2 with n-1 df."},
            {"id": "u2-t2-s3", "marks": 3, "q": "When is the two-sample z test used?", "a": "When both population sigmas are known and two independent sample means are compared."},
        ],
        "mcq": [
            {
                "id": "u2-t2-m1",
                "marks": 1,
                "q": "Type I error is",
                "options": [
                    "rejecting H0 when H0 is true",
                    "failing to reject H0 when H1 is true",
                    "rejecting H0 when H1 is true",
                    "accepting H1 always",
                ],
                "answer": 0,
                "why": [
                    "Correct: a false alarm, probability alpha.",
                    "That is Type II error.",
                    "This is a correct decision, not an error.",
                    "A test never accepts H1 always.",
                ],
            },
            {
                "id": "u2-t2-m2",
                "marks": 1,
                "q": "Power of a test equals",
                "options": ["alpha", "beta", "1 - beta", "1 - alpha"],
                "answer": 2,
                "why": [
                    "alpha is the Type I error probability.",
                    "beta is the Type II error probability.",
                    "Correct: the chance of rejecting H0 when H1 is true.",
                    "1 - alpha is the confidence of not making a Type I error.",
                ],
            },
            {
                "id": "u2-t2-m3",
                "marks": 1,
                "q": "For H1: mu != mu0 the test is",
                "options": ["one-tailed upper", "one-tailed lower", "two-tailed", "chi-square"],
                "answer": 2,
                "why": [
                    "Upper tail is for H1: mu > mu0.",
                    "Lower tail is for H1: mu < mu0.",
                    "Correct: deviations in both directions count.",
                    "Chi-square is a different statistic.",
                ],
            },
        ],
    },
    "summary": {
        "takeaways": [
            "H0 is the no-effect default; H1 is the claim; direction sets one- or two-tailed.",
            "Type I error = alpha (reject when true); Type II = beta; power = 1 - beta.",
            "Sigma known: z test. One sample compares to mu0; two samples compare x1 and x2.",
            "Variance test: chi2 = (n-1)s^2/sigma0^2, upper tail for sigma^2 > sigma0^2.",
            "Always end with reject or fail to reject H0, then a plain-English conclusion.",
        ],
        "oneMinute": "Write H0 and H1 first. Pick the statistic (z for means with known sigma, chi-square for variance). Compare with the critical value, decide, and conclude. Never say accept H0.",
    },
}
dump("topic-2.json", topic2)


# ---------------------------------------------------------------- pyq-solutions.json
TABLE_2X2 = r"$$\begin{array}{l|c|c} & H_0\text{ true} & H_1\text{ true} \\ \hline \text{Fail to reject } H_0 & 1-\alpha & \beta\ (\text{Type II}) \\ \text{Reject } H_0 & \alpha\ (\text{Type I}) & 1-\beta\ (\text{power}) \end{array}$$"

pyq = {}

pyq["25-2a"] = {
    "topic": "u2-t2",
    "kind": "mixed",
    "repeat": {"type": "none", "of": None, "note": "first/newest appearance; 23-2a, 22-2a and m26b-1 use the same z-test steps and point here"},
    "solution": {
        "asks": "Part (i): theory of errors, level of significance and power. Part (ii): does the SAT course raise the mean above 500? One-tailed z test, sigma known, alpha = 0.01.",
        "terms": [
            {"t": "Type I error", "d": "Reject H0 when H0 is true. Probability alpha."},
            {"t": "Type II error", "d": "Fail to reject H0 when H1 is true. Probability beta."},
            {"t": "Level of significance", "d": "alpha, fixed before the test."},
            {"t": "Power", "d": "1 - beta: probability of rejecting H0 when H1 is true."},
        ],
        "given": [r"$\mu_0=500$", r"$\sigma=100$", r"$n=36$", r"$\bar x=550$", r"$\alpha=0.01$ (one-tailed critical $z=2.326$)"],
        "find": ["Types of errors and table", "alpha and power definitions", "Test whether the course boosts scores"],
        "formulas": [
            {"name": "Power", "latex": r"$$\text{Power}=1-\beta=P(\text{reject }H_0\mid H_1\text{ true})$$", "where": r"$\beta$ = Type II error probability"},
            {"name": "z test", "latex": r"$$z=\frac{\bar x-\mu_0}{\sigma/\sqrt{n}}$$", "where": r"$\bar x$ sample mean; $\mu_0$ hypothesised mean; $\sigma$ known; $n$ sample size"},
        ],
        "why": "Errors are the two ways a test can be wrong, and alpha and power describe how often. The SAT part then uses the z statistic: the sample mean is compared with the hypothesised mean in units of its standard error.",
        "steps": [
            {"say": "Part (i). Type I error: reject H0 when H0 is true (a false alarm).", "latex": r"$$P(\text{Type I})=P(\text{reject }H_0\mid H_0\text{ true})=\alpha$$"},
            {"say": "Type II error: fail to reject H0 when H1 is true (a missed effect).", "latex": r"$$P(\text{Type II})=P(\text{fail to reject }H_0\mid H_1\text{ true})=\beta$$"},
            {"say": "Table of decisions (draw it).", "latex": TABLE_2X2},
            {"say": "Level of significance alpha is the Type I error probability fixed in advance. Here alpha = 0.01.", "latex": ""},
            {"say": "Power is the probability of correctly rejecting H0 when H1 is true.", "latex": r"$$\text{Power}=1-\beta$$"},
            {"say": "Power grows with larger n, larger alpha, or a bigger true difference from mu0.", "latex": ""},
            {"say": "Part (ii). Hypotheses: no boost against a boost (one-tailed, upper).", "latex": r"$$H_0:\ \mu=500\qquad H_1:\ \mu>500$$"},
            {"say": "Significance alpha = 0.01. One-tailed critical value z = 2.326 (given).", "latex": r"$$\alpha=0.01,\quad z_{\text{crit}}=2.326$$"},
            {"say": "Test statistic (sigma known).", "latex": r"$$z=\frac{\bar x-\mu_0}{\sigma/\sqrt{n}}$$"},
            {"say": "Standard error.", "latex": r"$$\frac{\sigma}{\sqrt n}=\frac{100}{\sqrt{36}}=\frac{100}{6}=16.67$$"},
            {"say": "Numerator.", "latex": r"$$\bar x-\mu_0=550-500=50$$"},
            {"say": "Value of z.", "latex": r"$$z=\frac{50}{16.67}=3.00$$"},
            {"say": "Decision: 3.00 > 2.326, so reject H0.", "latex": ""},
            {"say": "Conclusion: yes, the course boosts SAT scores; the mean of 550 is above 500 at the 1% level.", "latex": ""},
        ],
        "answer": "Theory: Type I = alpha, Type II = beta, power = 1 - beta. Test: z = 3.00 > 2.326, reject H0; the course significantly boosts SAT scores at alpha = 0.01.",
        "checklist": [
            "Type I and Type II errors with definitions",
            "2x2 decision table",
            "Level of significance and power, defined",
            "H0 and H1, one-tailed upper, with a reason",
            "z formula, standard error 100/6 = 16.67, z = 3.00",
            "Compare with 2.326; reject H0; plain conclusion",
        ],
        "assumptions": [
            "Population sigma = 100 known; scores normal (given).",
            "One-tailed because the course is meant to boost scores.",
        ],
        "explain": [
            "Type I is a false alarm: the course looks good when it is not.",
            "Type II is a missed boost: the course works but the test says no.",
            "Power is how often the test catches a real boost.",
            "The z of 3.00 means the sample mean is 3 standard errors above 500.",
        ],
        "figureHint": "Sketch the normal curve with the upper tail beyond z = 2.326 shaded (alpha = 0.01). Mark z = 3.00 to the right of the line, inside the rejection region.",
        "examTip": "Write the theory first (errors, table, alpha, power), then H0 and H1. Keep the standard error on its own line.",
    },
    "check": [
        {"name": "standard error", "py": "100/sqrt(36)", "expect": 16.6667, "tol": 0.001},
        {"name": "z", "py": "(550-500)/(100/sqrt(36))", "expect": 3.0, "tol": 0.001},
    ],
}

pyq["22-2a"] = {
    "topic": "u2-t2",
    "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2a", "note": "Same z-test steps as 25-2a, two-sample form"},
    "solution": {
        "asks": "Two-sample z test with known sigma: does the new drying ingredient reduce drying time? One-tailed, alpha = 0.05.",
        "terms": [
            {"t": "Two-sample z test", "d": "Compares two independent means when both sigmas are known."},
            {"t": "P-value", "d": "Probability of a result at least this extreme if H0 is true."},
        ],
        "given": [r"$\sigma=8$ min (both formulations)", r"$n_1=n_2=10$", r"$\bar x_1=121$ min (standard)", r"$\bar x_2=112$ min (new ingredient)", r"$\alpha=0.05$", r"$\Phi(2.52)=0.994132$"],
        "find": ["z statistic", "decision", "conclusion on the new ingredient"],
        "formulas": [
            {"name": "Two-sample z", "latex": r"$$z=\frac{\bar x_1-\bar x_2}{\sigma\sqrt{\frac{1}{n_1}+\frac{1}{n_2}}}$$", "where": r"$\bar x_1,\bar x_2$ sample means; $n_1,n_2$ sizes; $\sigma$ known common sd"},
        ],
        "why": "Both samples share the same known sigma, so the difference of sample means is normal. Dividing by its standard error gives a z value we can compare with the normal table.",
        "steps": [
            {"say": "Hypotheses. mu1 = standard mean, mu2 = new-ingredient mean.", "latex": r"$$H_0:\ \mu_1=\mu_2\qquad H_1:\ \mu_1>\mu_2$$"},
            {"say": "H1 is one-tailed (upper): the new ingredient should cut time, so the standard mean is larger.", "latex": ""},
            {"say": "Significance level.", "latex": r"$$\alpha=0.05$$"},
            {"say": "Test statistic.", "latex": r"$$z=\frac{\bar x_1-\bar x_2}{\sigma\sqrt{\frac{1}{n_1}+\frac{1}{n_2}}}$$"},
            {"say": "Standard error first.", "latex": r"$$8\sqrt{\tfrac{1}{10}+\tfrac{1}{10}}=8\sqrt{0.2}=8(0.4472)=3.5777$$"},
            {"say": "Numerator.", "latex": r"$$121-112=9$$"},
            {"say": "Value of z.", "latex": r"$$z=\frac{9}{3.5777}=2.5156\approx 2.52$$"},
            {"say": "Critical value. The paper gives no critical value here; the one-tailed z at 0.05 is 1.645. Use the P-value from the given Phi.", "latex": r"$$P=1-\Phi(2.52)=1-0.994132=0.005868$$"},
            {"say": "Decision: z = 2.52 > 1.645 and P = 0.0059 < 0.05, so reject H0.", "latex": ""},
            {"say": "Conclusion: the new ingredient significantly reduces drying time (121 to 112 minutes).", "latex": ""},
        ],
        "answer": "z = 2.52 (2.5156); P = 0.0059 < 0.05; reject H0. The new ingredient reduces drying time.",
        "checklist": [
            "H0 and H1 with mu1 > mu2, one-tailed, with a reason",
            "alpha = 0.05",
            "Two-sample z formula written out",
            "Standard error 8 sqrt(0.2) = 3.58, then z = 2.52",
            "Critical value 1.645 or P = 0.0059, decision reject",
            "Plain conclusion",
        ],
        "assumptions": [
            "Sigma = 8 min is known and the same for both formulations (given).",
            "The paper gives no critical value for this question; z_0.05 = 1.645 (one-tailed, standard table) is used. The P-value from Phi(2.52) agrees.",
            "mu1 is the standard formulation (x1 = 121), mu2 is the new one (x2 = 112).",
        ],
        "explain": [
            "Standard error says how much two averages of 10 can differ by chance: 3.58 minutes.",
            "The observed gap of 9 minutes is 2.52 of those units.",
            "Only 0.6% of the time would chance alone give a gap this big.",
        ],
        "examTip": "Write H1 with the direction of the claim. Write the standard error on its own line before z.",
    },
    "check": [
        {"name": "standard error", "py": "8*sqrt(1/10+1/10)", "expect": 3.5777, "tol": 0.001},
        {"name": "z", "py": "(121-112)/(8*sqrt(1/10+1/10))", "expect": 2.5156, "tol": 0.001},
        {"name": "P-value", "py": "1-0.994132", "expect": 0.005868, "tol": 0.000001},
    ],
}

pyq["23-2a"] = {
    "topic": "u2-t2",
    "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2a", "note": "Same z-test steps as 25-2a; two-tailed here"},
    "solution": {
        "asks": "One-sample z test with known sigma: is the mean burning rate 50 cm/s? Two-tailed, alpha = 0.05.",
        "terms": [
            {"t": "Two-tailed test", "d": "H1 says the mean differs from 50 in either direction."},
            {"t": "Critical value", "d": "Cut-off on the z scale for the rejection region."},
        ],
        "given": [r"$\mu_0=50$ cm/s", r"$\sigma=2$ cm/s", r"$n=25$", r"$\bar x=51.3$ cm/s", r"$\alpha=0.05$, critical $\pm1.96$"],
        "find": ["z statistic", "decision", "conclusion"],
        "formulas": [
            {"name": "One-sample z", "latex": r"$$z=\frac{\bar x-\mu_0}{\sigma/\sqrt{n}}$$", "where": r"$\bar x$ sample mean; $\mu_0$ specified mean; $\sigma$ known sd; $n$ sample size"},
        ],
        "why": "The specification is a target, so a shift either way is a failure. The sample mean is compared with 50 in standard-error units.",
        "steps": [
            {"say": "Hypotheses. The mean must equal 50.", "latex": r"$$H_0:\ \mu=50\qquad H_1:\ \mu\neq 50$$"},
            {"say": "Two-tailed: a burning rate above or below 50 breaks the specification.", "latex": ""},
            {"say": "Significance level.", "latex": r"$$\alpha=0.05$$"},
            {"say": "Test statistic.", "latex": r"$$z=\frac{\bar x-\mu_0}{\sigma/\sqrt{n}}$$"},
            {"say": "Standard error.", "latex": r"$$\frac{\sigma}{\sqrt n}=\frac{2}{\sqrt{25}}=\frac{2}{5}=0.4$$"},
            {"say": "Numerator.", "latex": r"$$\bar x-\mu_0=51.3-50=1.3$$"},
            {"say": "Value of z.", "latex": r"$$z=\frac{1.3}{0.4}=3.25$$"},
            {"say": "Critical values (given): plus or minus 1.96.", "latex": r"$$z_{\text{crit}}=\pm1.96$$"},
            {"say": "Decision: |3.25| > 1.96, so reject H0.", "latex": ""},
            {"say": "Conclusion: the mean burning rate is not 50 cm/s; it is significantly above 50.", "latex": ""},
        ],
        "answer": "z = 3.25 > 1.96 (two-tailed); reject H0. The mean burning rate differs from 50 cm/s (it is higher).",
        "checklist": [
            "H0 mu = 50, H1 mu != 50, two-tailed with a reason",
            "alpha = 0.05",
            "z formula; standard error 0.4",
            "z = 3.25",
            "Compare with +-1.96; reject",
            "Plain conclusion with the direction",
        ],
        "assumptions": [
            "Sigma = 2 cm/s known; burning rate normal (given).",
        ],
        "explain": [
            "The standard error 0.4 is the typical wobble of a mean of 25 samples.",
            "The sample is 1.3 above 50, which is 3.25 of those wobbles.",
            "Too far to blame on chance at the 5% level.",
        ],
        "examTip": "Two-tailed because the spec is a target. Say which side the mean moved to in the conclusion.",
    },
    "check": [
        {"name": "standard error", "py": "2/sqrt(25)", "expect": 0.4, "tol": 0.000001},
        {"name": "z", "py": "(51.3-50)/(2/sqrt(25))", "expect": 3.25, "tol": 0.001},
    ],
}

pyq["24-2a"] = {
    "topic": "u2-t2",
    "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first/newest appearance; chi-square on variance, no other repeat"},
    "solution": {
        "asks": "Chi-square test on variance: does the fill-volume variance exceed 0.01 ounces^2? Upper tail, alpha = 0.05, normal population.",
        "terms": [
            {"t": "Chi-square test on variance", "d": "Compares (n-1)s^2/sigma0^2 with the chi-square table with n-1 df."},
            {"t": "Upper tail", "d": "Rejection region is large chi-square values only."},
        ],
        "given": [r"$n=20$", r"$s^2=0.0153$ ounces$^2$", r"$\sigma_0^2=0.01$ ounces$^2$", r"$\alpha=0.05$", r"$\chi^2_{0.05,19}=30.14$"],
        "find": ["chi-square statistic", "decision", "conclusion"],
        "formulas": [
            {"name": "Chi-square on variance", "latex": r"$$\chi^2=\frac{(n-1)s^2}{\sigma_0^2}\quad\text{with } n-1 \text{ df}$$", "where": r"$s^2$ sample variance; $\sigma_0^2$ hypothesised variance; $n-1$ df"},
        ],
        "why": "For a normal population, (n-1)s^2 divided by the true variance follows a chi-square distribution with n-1 df. Large values mean the sample spread is too big.",
        "steps": [
            {"say": "Hypotheses. The variance is at most the limit against exceeding it.", "latex": r"$$H_0:\ \sigma^2=0.01\qquad H_1:\ \sigma^2>0.01$$"},
            {"say": "Upper-tailed: the worry is a variance above 0.01 only.", "latex": ""},
            {"say": "Significance level.", "latex": r"$$\alpha=0.05,\quad df=n-1=19$$"},
            {"say": "Test statistic.", "latex": r"$$\chi^2=\frac{(n-1)s^2}{\sigma_0^2}$$"},
            {"say": "Numerator.", "latex": r"$$(n-1)s^2=19\times0.0153=0.2907$$"},
            {"say": "Value of chi-square.", "latex": r"$$\chi^2=\frac{0.2907}{0.01}=29.07$$"},
            {"say": "Critical value (given): chi2 at 0.05 with 19 df.", "latex": r"$$\chi^2_{0.05,19}=30.14$$"},
            {"say": "Decision: 29.07 < 30.14, so fail to reject H0.", "latex": ""},
            {"say": "Conclusion: the sample does not give enough evidence at 5% that the variance exceeds 0.01. It is a close call (29.07 vs 30.14).", "latex": ""},
        ],
        "answer": "chi2 = 29.07 < 30.14; fail to reject H0. No significant evidence that the variance exceeds 0.01 at alpha = 0.05.",
        "checklist": [
            "H0 sigma^2 = 0.01, H1 sigma^2 > 0.01 (upper tail) with reason",
            "alpha = 0.05 and df = 19",
            "chi-square formula, numerator 0.2907, value 29.07",
            "Compare with 30.14; fail to reject (not accept)",
            "Plain conclusion",
        ],
        "assumptions": ["Fill volume is normal (given)."],
        "explain": [
            "Chi-square turns the sample spread into a number on a known scale.",
            "29.07 is just under the 5% cut-off of 30.14.",
            "Failing to reject means not enough evidence, not proof the variance is fine.",
        ],
        "examTip": "Write (n-1) = 19 before multiplying. Say fail to reject, never accept H0.",
    },
    "check": [
        {"name": "numerator", "py": "19*0.0153", "expect": 0.2907, "tol": 0.000001},
        {"name": "chi-square", "py": "19*0.0153/0.01", "expect": 29.07, "tol": 0.001},
    ],
}

pyq["m26b-1"] = {
    "topic": "u2-t2",
    "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2a", "note": "Same z-test steps as 25-2a; two-tailed, n = 16"},
    "solution": {
        "asks": "One-sample z test, sigma known: does the average lecture have 3000 words? Two-tailed, alpha = 0.01.",
        "terms": [
            {"t": "Two-tailed test", "d": "Deviations in either direction count against H0."},
        ],
        "given": [r"$\mu_0=3000$ words", r"$\sigma=500$ words", r"$n=16$", r"$\bar x=3472$ words", r"$\alpha=0.01$, two-tailed critical $2.576$"],
        "find": ["z statistic", "decision", "conclusion"],
        "formulas": [
            {"name": "One-sample z", "latex": r"$$z=\frac{\bar x-\mu_0}{\sigma/\sqrt{n}}$$", "where": r"$\bar x$ sample mean; $\mu_0$ claimed mean; $\sigma$ known; $n$ sample size"},
        ],
        "why": "The claim is 3000 words; lectures could run shorter or longer, so both tails count. The standard error scales the difference by the sample size.",
        "steps": [
            {"say": "Hypotheses. The average is 3000 words.", "latex": r"$$H_0:\ \mu=3000\qquad H_1:\ \mu\neq 3000$$"},
            {"say": "Two-tailed: lectures can be shorter or longer than the claim.", "latex": ""},
            {"say": "Significance level.", "latex": r"$$\alpha=0.01$$"},
            {"say": "Test statistic.", "latex": r"$$z=\frac{\bar x-\mu_0}{\sigma/\sqrt{n}}$$"},
            {"say": "Standard error.", "latex": r"$$\frac{\sigma}{\sqrt n}=\frac{500}{\sqrt{16}}=\frac{500}{4}=125$$"},
            {"say": "Numerator.", "latex": r"$$\bar x-\mu_0=3472-3000=472$$"},
            {"say": "Value of z.", "latex": r"$$z=\frac{472}{125}=3.776$$"},
            {"say": "Critical value (given), two-tailed at 0.01: plus or minus 2.576.", "latex": r"$$z_{\text{crit}}=\pm2.576$$"},
            {"say": "Decision: |3.776| > 2.576, so reject H0.", "latex": ""},
            {"say": "Conclusion: the evidence does not support 3000 words; the sample average of 3472 is significantly higher.", "latex": ""},
        ],
        "answer": "z = 3.776 > 2.576 (two-tailed); reject H0. The average lecture is not 3000 words; it is longer.",
        "checklist": [
            "H0 mu = 3000, H1 mu != 3000, two-tailed with reason",
            "alpha = 0.01",
            "z formula; standard error 125",
            "numerator 472; z = 3.776",
            "Compare with +-2.576; reject",
            "Plain conclusion",
        ],
        "assumptions": ["Sigma = 500 words known; lecture length normal (given)."],
        "explain": [
            "The standard error 125 is the wobble of an average of 16 lectures.",
            "The gap of 472 words is about 3.8 of those wobbles.",
            "Too large to be chance at the 1% level.",
        ],
        "examTip": "Two-tailed because the question says 'is it 3000'. Give the critical value as plus or minus 2.576.",
    },
    "check": [
        {"name": "standard error", "py": "500/sqrt(16)", "expect": 125, "tol": 0.000001},
        {"name": "z", "py": "(3472-3000)/(500/sqrt(16))", "expect": 3.776, "tol": 0.001},
    ],
}

pyq["22-2b"] = {
    "topic": "u2-t1",
    "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first/newest appearance; no repeat"},
    "solution": {
        "asks": "Part I (10 marks): define mean, median, mode, sample variance and MAD with formulas, work a small example, state the properties of each. Part II (4 marks): name the plots for sample data and one line on when to use each.",
        "terms": [
            {"t": "Central tendency", "d": "Where the data centre: mean, median, mode."},
            {"t": "Spread", "d": "How far the data scatter: variance, MAD."},
            {"t": "Outlier", "d": "A value far from the rest; it pulls the mean and variance."},
        ],
        "given": ["Example data: 2, 4, 4, 6, 9 (n = 5)"],
        "find": ["mean, median, mode, variance, MAD of the example", "properties", "plots"],
        "formulas": [
            {"name": "Mean", "latex": r"$$\bar x=\frac{1}{n}\sum_{i=1}^{n}x_i$$", "where": r"$x_i$ data values; $n$ number of values"},
            {"name": "Median", "latex": r"$$\tilde x=\begin{cases}x_{\left(\frac{n+1}{2}\right)} & n\text{ odd}\\ \tfrac12\left(x_{\left(\frac n2\right)}+x_{\left(\frac n2+1\right)}\right) & n\text{ even}\end{cases}$$", "where": r"sorted values $x_{(1)}\le\dots\le x_{(n)}$"},
            {"name": "Sample variance", "latex": r"$$s^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)^2$$", "where": r"$n-1$ for the unbiased sample estimate"},
            {"name": "MAD (mean absolute deviation)", "latex": r"$$\text{MAD}=\frac{1}{n}\sum_{i=1}^{n}|x_i-\bar x|$$", "where": "absolute deviations, average over n"},
        ],
        "why": "Mean and median answer 'where is the middle'; variance and MAD answer 'how spread'. Each has a different sensitivity to outliers, which is why the properties matter in the answer.",
        "steps": [
            {"say": "Part I (10 marks). Mean: sum divided by n.", "latex": r"$$\bar x=\frac{1}{n}\sum_{i=1}^{n}x_i$$"},
            {"say": "Median: middle value of the sorted data; average of the two middle values if n is even.", "latex": r"$$\tilde x=x_{\left(\frac{n+1}{2}\right)}\ (n\text{ odd})$$"},
            {"say": "Mode: the most frequent value (can be none or several).", "latex": ""},
            {"say": "Sample variance: average squared deviation with n-1.", "latex": r"$$s^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)^2$$"},
            {"say": "MAD: average absolute deviation from the mean.", "latex": r"$$\text{MAD}=\frac{1}{n}\sum_{i=1}^{n}|x_i-\bar x|$$"},
            {"say": "Example, step 1. Sum and mean.", "latex": r"$$\sum x=25,\qquad \bar x=\frac{25}{5}=5$$"},
            {"say": "Example, step 2. Sorted 2, 4, 4, 6, 9: median is the 3rd value.", "latex": r"$$\tilde x=4$$"},
            {"say": "Example, step 3. Mode: 4 appears twice, others once.", "latex": r"$$\text{mode}=4$$"},
            {"say": "Example, step 4. Deviations x - 5: -3, -1, -1, 1, 4 (they sum to 0).", "latex": r"$$\sum(x_i-\bar x)=0$$"},
            {"say": "Example, step 5. Squares 9, 1, 1, 1, 16 sum to 28.", "latex": r"$$s^2=\frac{28}{5-1}=7$$"},
            {"say": "Example, step 6. Absolute deviations 3, 1, 1, 1, 4 sum to 10.", "latex": r"$$\text{MAD}=\frac{10}{5}=2$$"},
            {"say": "Properties. Mean: uses every value; pulled by outliers; sum of deviations is 0; best for symmetric data.", "latex": ""},
            {"say": "Properties. Median: middle value; robust to outliers; needs sorting.", "latex": ""},
            {"say": "Properties. Mode: the only measure for categories; may be none, one or several.", "latex": ""},
            {"say": "Properties. Variance: never negative; zero only if all values equal; units are squared; outlier-sensitive.", "latex": ""},
            {"say": "Properties. MAD: same units as data; no squaring, so less pulled by outliers than variance.", "latex": ""},
            {"say": "Part II (4 marks). Histogram: distribution of numeric data in bins (shape, skew).", "latex": ""},
            {"say": "Bar chart: counts for each category.", "latex": ""},
            {"say": "Box plot: median, quartiles, IQR and outliers; compare groups.", "latex": ""},
            {"say": "Scatter plot: relationship between two numeric variables.", "latex": ""},
            {"say": "Line chart: change over time or order.", "latex": ""},
            {"say": "Pie chart: share of a whole for a few categories.", "latex": ""},
            {"say": "Stem-and-leaf: shows the values and the shape for a small data set.", "latex": ""},
            {"say": "Q-Q plot: checks whether data follows a distribution (points on the line = match).", "latex": ""},
        ],
        "answer": "Example: mean 5, median 4, mode 4, sample variance 7, MAD 2. Properties and eight plots as listed above.",
        "checklist": [
            "Five measures with formulas",
            "Worked example with the deviation column",
            "n-1 in the sample variance",
            "One property per measure",
            "Eight plots, one line each",
        ],
        "assumptions": [
            "MAD taken as the mean absolute deviation. Some books use the median absolute deviation; for the example it is also 2.",
            "The example data is made up for the answer; the question gives no data.",
        ],
        "explain": [
            "Mean and median answer 'where is the middle' in two different ways.",
            "Variance and MAD answer 'how spread', squared or absolute.",
            "A single big value moves the mean a lot and the median not at all.",
        ],
        "figureHint": "Draw a short box plot (min, Q1, median, Q3, max) beside the histogram if time allows.",
        "examTip": "Write the formula, then the example in six numbered lines, then the properties, then the plots. Keep the deviation column visible.",
    },
    "check": [
        {"name": "mean", "py": "(2+4+4+6+9)/5", "expect": 5, "tol": 0.000001},
        {"name": "sample variance", "py": "((2-5)**2+(4-5)**2+(4-5)**2+(6-5)**2+(9-5)**2)/(5-1)", "expect": 7, "tol": 0.000001},
        {"name": "MAD", "py": "(abs(2-5)+abs(4-5)+abs(4-5)+abs(6-5)+abs(9-5))/5", "expect": 2, "tol": 0.000001},
    ],
}

dump("pyq-solutions.json", pyq)
