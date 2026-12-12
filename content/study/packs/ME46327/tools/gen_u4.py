"""Write the ME46327 Unit 4 (Regression) pack files.

  python packs/ME46327/tools/gen_u4.py

Writes (UTF-8, ensure_ascii=False, indent=1):
  packs/ME46327/units/u4/pyq-solutions.json   9 entries: 22-4a 22-4b 23-4a 23-4b 24-4b 25-4a 25-4b 25-4c m26b-3
  packs/ME46327/units/u4/unit.json
  packs/ME46327/units/u4/topic-1.json          u4-t1 linear regression, R^2, adjusted R^2, multiple, polynomial
  packs/ME46327/units/u4/topic-2.json          u4-t2 regularisation, kernel regression, KNN regression

LaTeX is written in raw strings with single backslashes; json.dump doubles them in the file.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "units", "u4")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- shared table for the linear-regression numericals

LIN_FORMULAS = [
    {"name": "Slope (sums form)",
     "latex": r"$$b_1=\frac{n\sum xy-\sum x\sum y}{n\sum x^2-(\sum x)^2}$$",
     "where": "n = number of pairs; sums over all pairs"},
    {"name": "Slope (Sxy / Sxx form, same value)",
     "latex": r"$$b_1=\frac{S_{xy}}{S_{xx}},\quad S_{xy}=\sum xy-\frac{\sum x\sum y}{n},\quad S_{xx}=\sum x^2-\frac{(\sum x)^2}{n}$$",
     "where": "S_xy and S_xx are the corrected sums"},
    {"name": "Intercept",
     "latex": r"$$b_0=\bar y-b_1\bar x$$",
     "where": "xbar and ybar are the means; the line passes through (xbar, ybar)"},
    {"name": "Coefficient of determination",
     "latex": r"$$R^2=1-\frac{SSE}{SST}$$",
     "where": "SSE = sum (y - yhat)^2 (unexplained); SST = sum (y - ybar)^2 (total)"},
    {"name": "Adjusted R squared",
     "latex": r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}$$",
     "where": "k = number of predictors; k = 1 for a straight line"},
]

# ---------------------------------------------------------------- PYQ solutions

PYQ = {}

PYQ["25-4c"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first/newest appearance; repeats point here"},
    "solution": {
        "asks": "Fit the least-squares line y-hat = b0 + b1 x to the 4 points, then find R squared and say what it means.",
        "terms": [
            {"t": "Least squares", "d": "choose the line that makes the sum of squared vertical errors as small as possible."},
            {"t": "SSE", "d": "sum of squared errors (y - y-hat)^2: the part the line does not explain."},
            {"t": "SST", "d": "total sum of squares (y - ybar)^2: the total variation in y."},
        ],
        "given": [r"$x$: 1, 2, 3, 4 (advertising)", r"$y$: 3, 4, 7, 8 (sales)", r"$n=4$, $k=1$"],
        "find": [r"(i) the line $\hat y=b_0+b_1x$", r"(ii) $R^2$, $R^2_{adj}$ and the interpretation"],
        "formulas": LIN_FORMULAS,
        "why": r"The least-squares line makes the vertical misfits as small as possible in the squared sense. R squared compares what is left over (SSE) with the total spread (SST): if the line explains everything, SSE = 0 and R squared = 1.",
        "steps": [
            {"say": "Working table: x, y, x^2, xy, then the column sums.",
             "latex": r"$$\begin{array}{c|c|c|c} x & y & x^2 & xy \\ \hline 1 & 3 & 1 & 3 \\ 2 & 4 & 4 & 8 \\ 3 & 7 & 9 & 21 \\ 4 & 8 & 16 & 32 \\ \hline 10 & 22 & 30 & 64 \end{array}$$"},
            {"say": "n = 4. Sum x = 10, sum y = 22, sum x^2 = 30, sum xy = 64. Means: xbar = 10/4 = 2.5, ybar = 22/4 = 5.5."},
            {"say": "Slope by the sums formula (every number shown).",
             "latex": r"$$b_1=\frac{4(64)-10(22)}{4(30)-10^2}=\frac{256-220}{120-100}=\frac{36}{20}=1.8$$"},
            {"say": "Same slope by Sxy / Sxx.",
             "latex": r"$$S_{xy}=64-\frac{10\cdot 22}{4}=9,\qquad S_{xx}=30-\frac{10^2}{4}=5,\qquad b_1=\frac{9}{5}=1.8\ \checkmark$$"},
            {"say": "Intercept.",
             "latex": r"$$b_0=\bar y-b_1\bar x=5.5-1.8(2.5)=5.5-4.5=1.0$$"},
            {"say": "(i) The least-squares line.",
             "latex": r"$$\hat y=1.0+1.8\,x$$"},
            {"say": "Second table: fitted y-hat, squared error, squared deviation from ybar.",
             "latex": r"$$\begin{array}{c|c|c|c|c} x & y & \hat y & (y-\hat y)^2 & (y-\bar y)^2 \\ \hline 1 & 3 & 2.8 & 0.04 & 6.25 \\ 2 & 4 & 4.6 & 0.36 & 2.25 \\ 3 & 7 & 6.4 & 0.36 & 2.25 \\ 4 & 8 & 8.2 & 0.04 & 6.25 \\ \hline & 22 & 22.0 & 0.80 & 17.00 \end{array}$$"},
            {"say": "SSE = sum (y - y-hat)^2 = 0.04 + 0.36 + 0.36 + 0.04 = 0.8.  SST = sum (y - ybar)^2 = 17.  (Check: SSR = SST - SSE = 16.2.)"},
            {"say": "R squared.",
             "latex": r"$$R^2=1-\frac{SSE}{SST}=1-\frac{0.8}{17}=1-0.0471=0.9529$$"},
            {"say": "Adjusted R squared (n = 4, k = 1).",
             "latex": r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}=1-(0.0471)\frac{3}{2}=1-0.0706=0.9294$$"},
            {"say": "Correlation (cross-check): r = sqrt(R^2) = 0.9762 (sign of slope is positive)."},
            {"say": "(ii) Interpretation: R^2 = 0.9529, so 95.3% of the variation in sales is explained by advertising spending. The remaining 4.7% is due to other factors and random error. The fit is very good (adjusted R^2 = 0.9294 is close)."},
        ],
        "answer": "(i) y-hat = 1.0 + 1.8x.  (ii) R^2 = 0.9529 (95.3% of the variation in sales is explained by advertising); adjusted R^2 = 0.9294; very good fit.",
        "checklist": [
            "working table with the column sums 10, 22, 30, 64",
            "slope by the sums formula with numbers shown (1.8)",
            "intercept b0 = ybar - b1 xbar (1.0)",
            "line written as y-hat = 1.0 + 1.8x",
            "SSE = 0.8 and SST = 17 from the second table",
            "R^2 = 1 - SSE/SST = 0.9529",
            "adjusted R^2 with n = 4, k = 1 (0.9294)",
            "interpretation in words: 95.3% explained",
        ],
        "assumptions": [
            "Least squares = minimise the sum of squared vertical errors.",
            "k = 1 predictor (advertising). The slope uses sums (n-1 and n give the same slope and R^2).",
        ],
        "explain": [
            "Slope 1.8: each extra unit of advertising adds 1.8 units of sales on average.",
            "Intercept 1.0: predicted sales at zero advertising. It is outside the data range (x starts at 1), so do not lean on it.",
            "R^2 = 0.95: the line leaves only 4.7% of the variation in sales unexplained.",
        ],
        "examTip": "Write the table with the sums row first; the slope needs all four sums. Slip: x^2 sums to 30, not 10^2. Keep the second table's sum of y-hat = 22 as a check.",
    },
    "check": [
        {"name": "Sxx", "py": "30-10**2/4", "expect": 5, "tol": 1e-6},
        {"name": "Sxy", "py": "64-10*22/4", "expect": 9, "tol": 1e-6},
        {"name": "b1", "py": "(4*64-10*22)/(4*30-10**2)", "expect": 1.8, "tol": 1e-6},
        {"name": "b0", "py": "22/4-1.8*10/4", "expect": 1.0, "tol": 1e-6},
        {"name": "SSE", "py": "(3-2.8)**2+(4-4.6)**2+(7-6.4)**2+(8-8.2)**2", "expect": 0.8, "tol": 1e-6},
        {"name": "SST", "py": "(3-5.5)**2+(4-5.5)**2+(7-5.5)**2+(8-5.5)**2", "expect": 17, "tol": 1e-6},
        {"name": "R2", "py": "1-0.8/17", "expect": 0.9529, "tol": 0.0001},
        {"name": "adjusted R2", "py": "1-(1-(1-0.8/17))*3/2", "expect": 0.9294, "tol": 0.0001},
    ],
}

PYQ["22-4b"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-4c", "note": "same method as 25-4c; this is its own data (x: 50 to 120)"},
    "solution": {
        "asks": "Find the straight line connecting x and y, then R squared and adjusted R squared, and comment on the fit.",
        "terms": [
            {"t": "Least squares line", "d": "the line with the smallest sum of squared vertical errors."},
            {"t": "Coefficient of determination R^2", "d": "fraction of the variation in y explained by x."},
            {"t": "Adjusted R^2", "d": "R^2 corrected for the number of predictors, so it does not reward extra terms."},
        ],
        "given": [r"$x$: 50, 70, 100, 120", r"$y$: 12, 15, 21, 25", r"$n=4$, $k=1$"],
        "find": [r"the line $\hat y=b_0+b_1x$", r"$R^2$, $R^2_{adj}$, comment on the fit"],
        "formulas": LIN_FORMULAS,
        "why": r"Fit the line by least squares, then compare the leftover error SSE with the total spread SST. R squared close to 1 means the straight line describes the data well.",
        "steps": [
            {"say": "Working table: x, y, x^2, xy, then column sums.",
             "latex": r"$$\begin{array}{r|r|r|r} x & y & x^2 & xy \\ \hline 50 & 12 & 2500 & 600 \\ 70 & 15 & 4900 & 1050 \\ 100 & 21 & 10000 & 2100 \\ 120 & 25 & 14400 & 3000 \\ \hline 340 & 73 & 31800 & 6750 \end{array}$$"},
            {"say": "n = 4. xbar = 340/4 = 85, ybar = 73/4 = 18.25."},
            {"say": "Corrected sums (Sxy / Sxx form).",
             "latex": r"$$S_{xx}=31800-\frac{340^2}{4}=31800-28900=2900,\qquad S_{xy}=6750-\frac{340\cdot 73}{4}=6750-6205=545$$"},
            {"say": "Slope, sums form (check).",
             "latex": r"$$b_1=\frac{4(6750)-340(73)}{4(31800)-340^2}=\frac{27000-24820}{127200-115600}=\frac{2180}{11600}=\frac{545}{2900}=0.1879$$"},
            {"say": "Intercept.",
             "latex": r"$$b_0=\bar y-b_1\bar x=18.25-0.1879(85)=18.25-15.9741=2.2759$$"},
            {"say": "The linear relation.",
             "latex": r"$$\hat y=2.2759+0.1879\,x$$"},
            {"say": "Second table: y-hat, squared error, squared deviation from ybar.",
             "latex": r"$$\begin{array}{r|r|r|r|r} x & y & \hat y & (y-\hat y)^2 & (y-\bar y)^2 \\ \hline 50 & 12 & 11.6724 & 0.1073 & 39.0625 \\ 70 & 15 & 15.4310 & 0.1858 & 10.5625 \\ 100 & 21 & 21.0690 & 0.0048 & 7.5625 \\ 120 & 25 & 24.8276 & 0.0297 & 45.5625 \\ \hline & 73 & 73.0000 & 0.3276 & 102.7500 \end{array}$$"},
            {"say": "SSE = 0.3276 (about 0.3276). SST = 102.75. Cross-check: SSR = SST - SSE = 102.4224."},
            {"say": "R squared.",
             "latex": r"$$R^2=1-\frac{SSE}{SST}=1-\frac{0.3276}{102.75}=1-0.0032=0.9968$$"},
            {"say": "Adjusted R squared (n = 4, k = 1).",
             "latex": r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}=1-(0.0032)\frac{3}{2}=1-0.0048=0.9952$$"},
            {"say": "Correlation: r = sqrt(0.9968) = 0.9984 (positive, because the slope is positive)."},
            {"say": "Comment: R^2 = 0.9968 means x explains 99.7% of the variation in y. Adjusted R^2 = 0.9952 is almost the same, so the extra predictor count is not a problem. This is a very good linear fit. Note: only 4 points, so the fit is strong in the data given, but a larger sample is needed to be sure."},
        ],
        "answer": "y-hat = 2.2759 + 0.1879x.  R^2 = 0.9968 (99.7% explained); adjusted R^2 = 0.9952; r = 0.9984. Very good goodness of fit.",
        "checklist": [
            "working table with sums 340, 73, 31800, 6750",
            "xbar = 85, ybar = 18.25",
            "Sxx = 2900 and Sxy = 545, slope 0.1879 (sums form too)",
            "intercept 2.2759 and the line",
            "y-hat, squared error and squared deviation table; SSE = 0.3276, SST = 102.75",
            "R^2 = 0.9968; adjusted R^2 = 0.9952 with n = 4, k = 1",
            "comment: very good fit, 99.7% explained",
        ],
        "assumptions": [
            "Least squares, straight line, k = 1 predictor (x).",
            "Values read as given: x = 50, 70, 100, 120; y = 12, 15, 21, 25.",
        ],
        "explain": [
            "Slope 0.1879: each extra unit of x adds about 0.19 to y.",
            "R^2 is the share of variation explained; the residuals (0.33, -0.43, -0.07, 0.17) are small compared with the spread of y.",
            "Adjusted R^2 drops only a little because the penalty uses n - k - 1 = 2 degrees of freedom.",
        ],
        "examTip": "Write Sxx and Sxy first, then b1, then b0, then the second table. Slip: the sum of y-hat must be 73 (check); squared errors use y - y-hat, not y - ybar.",
    },
    "check": [
        {"name": "Sxx", "py": "31800-340**2/4", "expect": 2900, "tol": 1e-6},
        {"name": "Sxy", "py": "6750-340*73/4", "expect": 545, "tol": 1e-6},
        {"name": "b1", "py": "(4*6750-340*73)/(4*31800-340**2)", "expect": 0.1879, "tol": 0.0001},
        {"name": "b0", "py": "18.25-545/2900*85", "expect": 2.2759, "tol": 0.0001},
        {"name": "SSE", "py": "(-6.25-545/2900*(-35))**2+(-3.25-545/2900*(-15))**2+(2.75-545/2900*15)**2+(6.75-545/2900*35)**2", "expect": 0.3276, "tol": 0.0001},
        {"name": "SST", "py": "(12-18.25)**2+(15-18.25)**2+(21-18.25)**2+(25-18.25)**2", "expect": 102.75, "tol": 1e-6},
        {"name": "R2", "py": "1-0.3276/102.75", "expect": 0.9968, "tol": 0.0001},
        {"name": "adjusted R2", "py": "1-(1-(1-0.3276/102.75))*3/2", "expect": 0.9952, "tol": 0.0001},
    ],
}

PYQ["24-4b"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-4c", "note": "same method as 25-4c; this is its own data (x: 2, 4, 6, 8)"},
    "solution": {
        "asks": "Find the linear relation between x and y, then R squared and adjusted R squared, and comment on the goodness of fit.",
        "terms": [
            {"t": "Least squares line", "d": "the straight line with the smallest sum of squared vertical errors."},
            {"t": "Coefficient of determination R^2", "d": "share of the variation in y explained by x."},
        ],
        "given": [r"$x$: 2, 4, 6, 8", r"$y$: 8, 6, 16, 16", r"$n=4$, $k=1$"],
        "find": [r"the line $\hat y=b_0+b_1x$", r"$R^2$, $R^2_{adj}$, comment"],
        "formulas": LIN_FORMULAS,
        "why": r"The line is the best straight-line summary by least squares. R squared compares the leftover error SSE with the total spread SST; the adjusted value also charges for the number of predictors.",
        "steps": [
            {"say": "Working table: x, y, x^2, xy, then column sums.",
             "latex": r"$$\begin{array}{r|r|r|r} x & y & x^2 & xy \\ \hline 2 & 8 & 4 & 16 \\ 4 & 6 & 16 & 24 \\ 6 & 16 & 36 & 96 \\ 8 & 16 & 64 & 128 \\ \hline 20 & 46 & 120 & 264 \end{array}$$"},
            {"say": "n = 4. xbar = 20/4 = 5, ybar = 46/4 = 11.5."},
            {"say": "Corrected sums.",
             "latex": r"$$S_{xx}=120-\frac{20^2}{4}=120-100=20,\qquad S_{xy}=264-\frac{20\cdot 46}{4}=264-230=34$$"},
            {"say": "Slope (sums form, check).",
             "latex": r"$$b_1=\frac{4(264)-20(46)}{4(120)-20^2}=\frac{1056-920}{480-400}=\frac{136}{80}=\frac{34}{20}=1.7$$"},
            {"say": "Intercept.",
             "latex": r"$$b_0=11.5-1.7(5)=11.5-8.5=3.0$$"},
            {"say": "The linear relation.",
             "latex": r"$$\hat y=3.0+1.7\,x$$"},
            {"say": "Second table: y-hat, squared error, squared deviation from ybar.",
             "latex": r"$$\begin{array}{r|r|r|r|r} x & y & \hat y & (y-\hat y)^2 & (y-\bar y)^2 \\ \hline 2 & 8 & 6.4 & 2.56 & 12.25 \\ 4 & 6 & 9.8 & 14.44 & 30.25 \\ 6 & 16 & 13.2 & 7.84 & 20.25 \\ 8 & 16 & 16.6 & 0.36 & 20.25 \\ \hline & 46 & 46.0 & 25.20 & 83.00 \end{array}$$"},
            {"say": "SSE = 25.2. SST = 83. Cross-check: SSR = SST - SSE = 57.8."},
            {"say": "R squared.",
             "latex": r"$$R^2=1-\frac{25.2}{83}=1-0.3036=0.6964$$"},
            {"say": "Adjusted R squared (n = 4, k = 1).",
             "latex": r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}=1-(0.3036)\frac{3}{2}=1-0.4554=0.5446$$"},
            {"say": "Correlation: r = sqrt(0.6964) = 0.8345."},
            {"say": "Comment: R^2 = 0.6964, so x explains 69.6% of the variation in y. Adjusted R^2 falls to 0.5446 (54.5%) because 4 points with one predictor leave only 2 degrees of freedom. This is a moderate fit: the trend is up, but the residuals are large (for example, -3.8 at x = 4). A straight line is not reliable for prediction here."},
        ],
        "answer": "y-hat = 3.0 + 1.7x.  R^2 = 0.6964 (69.6%); adjusted R^2 = 0.5446; r = 0.8345. Moderate fit.",
        "checklist": [
            "working table with sums 20, 46, 120, 264",
            "Sxx = 20, Sxy = 34, slope 1.7 (sums form too)",
            "intercept 3.0 and the line",
            "y-hat table with SSE = 25.2 and SST = 83",
            "R^2 = 0.6964; adjusted R^2 = 0.5446",
            "comment: moderate fit, not strong",
        ],
        "assumptions": [
            "Least squares straight line; k = 1 predictor (x).",
        ],
        "explain": [
            "Slope 1.7: each step of 1 in x raises y by 1.7 on average.",
            "R^2 0.70 versus adjusted 0.54: the gap shows that a 4-point fit is less certain than R^2 alone suggests.",
            "Big residuals (x = 4 has y = 6, far below the line) mean a straight line misses part of the pattern.",
        ],
        "examTip": "Keep the Sxx and Sxy lines in the answer; they are what the examiner checks first. Slip: adjusted R^2 uses (n-1)/(n-k-1) = 3/2, not 3/4.",
    },
    "check": [
        {"name": "Sxx", "py": "120-20**2/4", "expect": 20, "tol": 1e-6},
        {"name": "Sxy", "py": "264-20*46/4", "expect": 34, "tol": 1e-6},
        {"name": "b1", "py": "(4*264-20*46)/(4*120-20**2)", "expect": 1.7, "tol": 1e-6},
        {"name": "b0", "py": "46/4-1.7*20/4", "expect": 3.0, "tol": 1e-6},
        {"name": "SSE", "py": "(8-6.4)**2+(6-9.8)**2+(16-13.2)**2+(16-16.6)**2", "expect": 25.2, "tol": 1e-6},
        {"name": "SST", "py": "(8-11.5)**2+(6-11.5)**2+(16-11.5)**2+(16-11.5)**2", "expect": 83, "tol": 1e-6},
        {"name": "R2", "py": "1-25.2/83", "expect": 0.6964, "tol": 0.0001},
        {"name": "adjusted R2", "py": "1-(1-(1-25.2/83))*3/2", "expect": 0.5446, "tol": 0.0001},
    ],
}

PYQ["m26b-3"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-4c", "note": "same method as 25-4c; this is its own data (x: 1 to 5)"},
    "solution": {
        "asks": "Estimate the regression line through the 5 points, then find the coefficient of determination and comment.",
        "terms": [
            {"t": "Regression line", "d": "least-squares straight line y-hat = b0 + b1 x."},
            {"t": "Coefficient of determination R^2", "d": "share of the variation in y explained by x."},
        ],
        "given": [r"$x$: 1, 2, 3, 4, 5", r"$y$: 3, 4, 2, 4, 5", r"$n=5$, $k=1$"],
        "find": [r"the line $\hat y=b_0+b_1x$", r"$R^2$ and comment"],
        "formulas": LIN_FORMULAS,
        "why": r"Least squares gives the best straight line. R squared shows how much of the spread in y the line removes; here most of the spread is noise, so R squared is small.",
        "steps": [
            {"say": "Working table: x, y, x^2, xy, then column sums.",
             "latex": r"$$\begin{array}{r|r|r|r} x & y & x^2 & xy \\ \hline 1 & 3 & 1 & 3 \\ 2 & 4 & 4 & 8 \\ 3 & 2 & 9 & 6 \\ 4 & 4 & 16 & 16 \\ 5 & 5 & 25 & 25 \\ \hline 15 & 18 & 55 & 58 \end{array}$$"},
            {"say": "n = 5. xbar = 15/5 = 3, ybar = 18/5 = 3.6."},
            {"say": "Corrected sums.",
             "latex": r"$$S_{xx}=55-\frac{15^2}{5}=55-45=10,\qquad S_{xy}=58-\frac{15\cdot 18}{5}=58-54=4$$"},
            {"say": "Slope (sums form, check).",
             "latex": r"$$b_1=\frac{5(58)-15(18)}{5(55)-15^2}=\frac{290-270}{275-225}=\frac{20}{50}=\frac{4}{10}=0.4$$"},
            {"say": "Intercept.",
             "latex": r"$$b_0=\bar y-b_1\bar x=3.6-0.4(3)=3.6-1.2=2.4$$"},
            {"say": "The regression line.",
             "latex": r"$$\hat y=2.4+0.4\,x$$"},
            {"say": "Second table: y-hat, squared error, squared deviation from ybar.",
             "latex": r"$$\begin{array}{r|r|r|r|r} x & y & \hat y & (y-\hat y)^2 & (y-\bar y)^2 \\ \hline 1 & 3 & 2.8 & 0.04 & 0.36 \\ 2 & 4 & 3.2 & 0.64 & 0.16 \\ 3 & 2 & 3.6 & 2.56 & 2.56 \\ 4 & 4 & 4.0 & 0.00 & 0.16 \\ 5 & 5 & 4.4 & 0.36 & 1.96 \\ \hline & 18 & 18.0 & 3.60 & 5.20 \end{array}$$"},
            {"say": "SSE = 3.6. SST = 5.2. Cross-check: SSR = SST - SSE = 1.6."},
            {"say": "R squared.",
             "latex": r"$$R^2=1-\frac{SSE}{SST}=1-\frac{3.6}{5.2}=1-0.6923=0.3077$$"},
            {"say": "Adjusted R squared (n = 5, k = 1).",
             "latex": r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}=1-(0.6923)\frac{4}{3}=1-0.9231=0.0769$$"},
            {"say": "Correlation: r = sqrt(0.3077) = 0.5547."},
            {"say": "Comment: R^2 = 0.31, so x explains only about 31% of the variation in y and 69% is left unexplained. Adjusted R^2 = 0.077 is close to zero. The fit is weak: the line y-hat = 2.4 + 0.4x is not a reliable predictor for these data."},
        ],
        "answer": "y-hat = 2.4 + 0.4x.  R^2 = 0.3077 (about 0.31); adjusted R^2 = 0.0769; r = 0.5547. Weak fit.",
        "checklist": [
            "working table with sums 15, 18, 55, 58",
            "Sxx = 10, Sxy = 4, slope 0.4 (sums form too)",
            "intercept 2.4 and the line",
            "y-hat table with SSE = 3.6 and SST = 5.2",
            "R^2 = 0.3077; adjusted R^2 = 0.0769 with n = 5, k = 1",
            "comment: weak fit, only about 31% explained",
        ],
        "assumptions": [
            "Least squares straight line; k = 1 predictor (x).",
        ],
        "explain": [
            "Slope 0.4: y rises by 0.4 per unit of x on average, but the points scatter a lot around the line.",
            "Residual at x = 3 is -1.6 (y = 2 against 3.6), the biggest miss; the data have no clear straight-line trend.",
            "Adjusted R^2 near zero says the single predictor adds almost nothing once the number of points is allowed for.",
        ],
        "examTip": "Write the table and the two sums formulas, then the second table; say 'weak fit' with the number. Slip: adjusted R^2 uses (n-1)/(n-k-1) = 4/3 here.",
    },
    "check": [
        {"name": "Sxx", "py": "55-15**2/5", "expect": 10, "tol": 1e-6},
        {"name": "Sxy", "py": "58-15*18/5", "expect": 4, "tol": 1e-6},
        {"name": "b1", "py": "(5*58-15*18)/(5*55-15**2)", "expect": 0.4, "tol": 1e-6},
        {"name": "b0", "py": "18/5-0.4*15/5", "expect": 2.4, "tol": 1e-6},
        {"name": "SSE", "py": "(3-2.8)**2+(4-3.2)**2+(2-3.6)**2+(4-4)**2+(5-4.4)**2", "expect": 3.6, "tol": 1e-6},
        {"name": "SST", "py": "(3-3.6)**2+(4-3.6)**2+(2-3.6)**2+(4-3.6)**2+(5-3.6)**2", "expect": 5.2, "tol": 1e-6},
        {"name": "R2", "py": "1-3.6/5.2", "expect": 0.3077, "tol": 0.0001},
        {"name": "adjusted R2", "py": "1-(1-(1-3.6/5.2))*4/3", "expect": 0.0769, "tol": 0.0001},
    ],
}

PYQ["22-4a"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first/newest appearance; repeats point here"},
    "solution": {
        "asks": "Discuss the multiple regression methods in detail: the model, how it is solved, the ways of choosing predictors, and how models are compared.",
        "terms": [
            {"t": "Predictors", "d": "the x variables x1 to xk that explain y."},
            {"t": "Partial coefficient bj", "d": "change in y per unit of xj with the other predictors held fixed."},
            {"t": "Adjusted R squared", "d": "R squared corrected for the number of predictors k; used to compare models."},
        ],
        "formulas": [
            {"name": "Multiple regression model", "latex": r"$$y=b_0+b_1x_1+b_2x_2+\dots+b_kx_k+e$$", "where": "e = error; k = number of predictors"},
            {"name": "Matrix least squares", "latex": r"$$b=(X^TX)^{-1}X^Ty$$", "where": "X = n by (k+1) matrix with a first column of ones; y = n by 1; b = (k+1) by 1"},
            {"name": "Adjusted R squared", "latex": r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}$$", "where": "n = observations; k = predictors"},
        ],
        "why": r"With several causes of y, a single x is not enough. Least squares works the same way as for one predictor, but the matrix form handles any number of columns; the methods differ only in which predictors are allowed into the model.",
        "steps": [
            {"say": "Model: y is explained by k predictors, y = b0 + b1 x1 + ... + bk xk + e. Each bj is the partial effect of xj with the others held fixed."},
            {"say": "Solution: choose b to minimise the sum of squared errors. In matrix form, b = (X^T X)^(-1) X^T y; X has a column of ones for b0."},
            {"say": "Method 1, all-in (full OLS): put all k predictors in and fit once. Simple and unbiased if the model is right, but it keeps useless predictors and suffers when predictors are correlated (multicollinearity makes coefficients unstable)."},
            {"say": "Method 2, forward selection: start with no predictors. At each step add the predictor that most improves the fit (largest R squared gain or smallest p-value). Stop when no remaining predictor improves the model significantly."},
            {"say": "Method 3, backward elimination: start with all predictors. Remove the least significant one (largest p-value above a set level, e.g. 0.05), refit, and repeat until all remaining predictors are significant."},
            {"say": "Method 4, stepwise regression: a mix of the two. A predictor can enter at one step and leave at a later step, so every step re-checks the whole model."},
            {"say": "Method 5, regularised regression: ridge (L2), lasso (L1) and elastic net add a penalty on the size of the bj. Ridge keeps all predictors with small coefficients; lasso sets some coefficients exactly to zero, which selects predictors."},
            {"say": "Method 6, polynomial regression: y = b0 + b1 x + b2 x^2 + ... is still multiple regression in the features x, x^2, x^3, so the same matrix formula applies."},
            {"say": "Comparing models: R squared never falls when a predictor is added, so it cannot choose the model alone."},
            {"say": "Adjusted R squared = 1 - (1 - R^2)(n-1)/(n-k-1). Adding a useless predictor raises R^2 a little but lowers adjusted R^2, so prefer the model with the higher adjusted R^2."},
            {"say": "Other checks: AIC or BIC, cross-validation error, and p-values of the bj."},
            {"say": "Assumptions behind the methods: linear in the bj, independent errors, constant error variance, normal errors for tests, and no strong multicollinearity (check with VIF)."},
            {"say": "Summary of the methods: all-in OLS; forward selection; backward elimination; stepwise; ridge, lasso or elastic net; polynomial. Use adjusted R^2 and cross-validation to pick the final model."},
        ],
        "answer": "Multiple regression y = b0 + sum bj xj, solved by b = (X^T X)^(-1) X^T y. Methods: all-in OLS, forward selection, backward elimination, stepwise, regularised (ridge, lasso), polynomial. Compare models by adjusted R squared, because R squared always rises with more predictors.",
        "checklist": [
            "model equation with k predictors and the meaning of bj",
            "matrix least-squares formula and what X contains",
            "each method named with its rule (add, remove, both, penalty, powers of x)",
            "why R squared alone fails and the adjusted R squared formula",
            "one assumption or the VIF check for multicollinearity",
        ],
        "assumptions": [
            "Theory answer: no numbers are needed.",
        ],
        "explain": [
            "Multiple regression is the same least-squares idea with more columns in X.",
            "Forward and backward methods differ only in the direction of the search.",
            "Adjusted R squared is the honest scoreboard when models have different numbers of predictors.",
        ],
        "examTip": "Write the model and the matrix formula first (two lines), then the six methods as a numbered list, then adjusted R squared with its formula. Slip: saying R squared decides the model.",
        "figureHint": "Optional: a small table with columns Method, Rule, Pro, Con for the six methods.",
    },
}

PYQ["25-4a"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first/newest appearance; 23-4a repeats the regularisation part"},
    "solution": {
        "asks": "Name the types of regularised regression (ridge, lasso, elastic net) and say why each is used.",
        "terms": [
            {"t": "Regularisation", "d": "adding a penalty on the size of the coefficients to the least-squares cost."},
            {"t": "lambda", "d": "penalty strength, lambda >= 0; chosen by cross-validation."},
            {"t": "Overfitting", "d": "the model fits training noise, so it predicts new data badly."},
        ],
        "formulas": [
            {"name": "Ordinary least squares cost", "latex": r"$$RSS=\sum_{i}(y_i-\hat y_i)^2$$", "where": "the cost OLS minimises"},
            {"name": "Ridge (L2)", "latex": r"$$J=\sum_i(y_i-\hat y_i)^2+\lambda\sum_j b_j^2$$", "where": "closed form b = (X^TX + lambda I)^(-1) X^T y"},
            {"name": "Lasso (L1)", "latex": r"$$J=\sum_i(y_i-\hat y_i)^2+\lambda\sum_j |b_j|$$", "where": "no closed form; solved iteratively"},
            {"name": "Elastic net", "latex": r"$$J=\sum_i(y_i-\hat y_i)^2+\lambda_1\sum_j |b_j|+\lambda_2\sum_j b_j^2$$", "where": "mixes L1 and L2 penalties"},
        ],
        "why": r"Least squares fits the training data as closely as possible, which can give large, unstable coefficients when there are many or correlated features. A penalty trades a small amount of bias for a large drop in variance, so predictions on new data get better.",
        "steps": [
            {"say": "Why regularise (three reasons): (1) overfitting: with many features the model fits noise and predicts new data badly; (2) multicollinearity: correlated features give large opposite-sign coefficients that are unstable; (3) many features, few samples (p close to or larger than n): X^T X is singular and least squares has no unique answer."},
            {"say": "Idea: add a penalty on the size of the coefficients to the cost. J = RSS + lambda x penalty. lambda = 0 gives ordinary least squares; larger lambda shrinks the coefficients more."},
            {"say": "Ridge regression (L2): penalty lambda times the sum of bj squared. Ridge shrinks all coefficients towards zero but never makes one exactly zero, so all features stay in the model. Good when many features are correlated."},
            {"say": "Lasso regression (L1): penalty lambda times the sum of |bj|. Lasso shrinks coefficients and sets some exactly to zero, so it selects features and gives a sparse model. With correlated features it tends to keep one and drop the others."},
            {"say": "Elastic net: penalty = lambda1 times sum |bj| plus lambda2 times sum bj^2. It keeps the selection of lasso and the grouping of correlated features from ridge."},
            {"say": "Role of lambda: too small gives overfitting (close to least squares); too large gives underfitting (all coefficients near zero for ridge, all zero for lasso). Choose lambda by cross-validation."},
            {"say": "Features should be standardised before penalising, because the penalty depends on the units of each feature."},
            {"say": "Comparison table:"},
            {"say": "",
             "latex": r"$$\begin{array}{l|c|c|c} & \text{Ridge (L2)} & \text{Lasso (L1)} & \text{Elastic net} \\ \hline \text{penalty} & \lambda\sum b_j^2 & \lambda\sum|b_j| & \lambda_1\sum|b_j|+\lambda_2\sum b_j^2 \\ \hline \text{shrinks coefficients} & \text{yes} & \text{yes} & \text{yes} \\ \hline \text{exact zeros} & \text{no} & \text{yes} & \text{yes} \\ \hline \text{feature selection} & \text{no} & \text{yes} & \text{yes} \\ \hline \text{correlated features} & \text{shares weight} & \text{keeps one} & \text{keeps the group} \end{array}$$"},
            {"say": "Why they are used: lower variance and better prediction on new data; stable coefficients under multicollinearity; automatic feature selection (lasso, elastic net); works with more features than samples."},
        ],
        "answer": "Ridge (L2) shrinks all coefficients and keeps them; lasso (L1) shrinks and sets some to exactly zero (feature selection); elastic net mixes both. They are used to reduce overfitting, handle multicollinearity and many features, and select features. lambda is chosen by cross-validation.",
        "checklist": [
            "the three reasons for regularising (overfitting, multicollinearity, many features)",
            "ridge: L2 penalty, cost formula, shrinks but keeps all",
            "lasso: L1 penalty, cost formula, zeros some, feature selection",
            "elastic net: both penalties",
            "the role of lambda (0 = OLS, large = strong shrinkage, cross-validation)",
            "comparison table",
        ],
        "assumptions": [
            "Theory answer: no numbers needed.",
            "Standardise features before fitting, so the penalty is fair.",
        ],
        "explain": [
            "Ridge is a leash: it pulls every coefficient towards zero but does not let any go.",
            "Lasso is a fence with a corner at zero: many coefficients get stuck exactly at zero, which is why it selects features.",
            "Elastic net is a combination, useful when features come in correlated groups.",
        ],
        "examTip": "Write the three reasons first, then each penalty with its formula, then the lambda role and the table. Slip: the ridge penalty is squared (b^2), the lasso penalty is absolute (|b|); keep them apart.",
        "figureHint": "Sketch in the (b1, b2) plane: the ridge constraint is a circle, the lasso constraint is a diamond; the cost ellipses touch the diamond on an axis, which gives a zero coefficient.",
    },
}

PYQ["23-4a"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": {"type": "concept", "of": "25-4a", "note": "regularisation part is the same as 25-4a; the linear regression principle is added first"},
    "solution": {
        "asks": "Discuss the principle of linear regression, then the types of regularised regression and why they are used.",
        "terms": [
            {"t": "Least squares", "d": "choose the coefficients that minimise the sum of squared errors."},
            {"t": "Residual", "d": "e_i = y_i - y-hat_i, the vertical error for point i."},
            {"t": "Multicollinearity", "d": "predictors strongly correlated with each other; makes coefficients unstable."},
        ],
        "formulas": [
            {"name": "Model", "latex": r"$$y=b_0+b_1x_1+\dots+b_kx_k+e$$", "where": "simple linear regression: k = 1"},
            {"name": "Least-squares cost", "latex": r"$$J(b)=\sum_{i=1}^{n}(y_i-b_0-b_1x_{1i}-\dots)^2$$", "where": "minimise over b0, b1, ..."},
            {"name": "Normal equations (matrix)", "latex": r"$$X^TX\,b=X^Ty,\qquad b=(X^TX)^{-1}X^Ty$$", "where": "valid when X^T X is invertible"},
            {"name": "Simple line", "latex": r"$$b_1=\frac{S_{xy}}{S_{xx}},\qquad b_0=\bar y-b_1\bar x$$", "where": "S_xy and S_xx are corrected sums"},
            {"name": "Ridge / Lasso cost", "latex": r"$$J=\sum(y-\hat y)^2+\lambda\sum b_j^2\quad\text{or}\quad \lambda\sum|b_j|$$", "where": "lambda >= 0 penalty strength"},
        ],
        "why": r"Linear regression chooses the line whose squared vertical errors add to the least value; that choice has a closed form, which is why it is so widely used. Regularisation is needed when that closed-form answer becomes unstable or overfits.",
        "steps": [
            {"say": "Principle of linear regression. Model: y is a linear function of the predictors plus an error, y = b0 + b1 x1 + ... + bk xk + e."},
            {"say": "Cost: pick b to minimise the sum of squared errors, J = sum (y_i - y-hat_i)^2 with y-hat_i = b0 + b1 x_i."},
            {"say": "Solve: set the partial derivatives of J with respect to b0 and b1 to zero. This gives the normal equations; in matrix form X^T X b = X^T y, so b = (X^T X)^(-1) X^T y."},
            {"say": "For one predictor the result is b1 = Sxy/Sxx and b0 = ybar - b1 xbar. The residuals e_i = y_i - y-hat_i sum to zero."},
            {"say": "Assumption 1, linearity: the true relation is linear in the coefficients."},
            {"say": "Assumption 2, independence: the errors are independent of each other (no autocorrelation)."},
            {"say": "Assumption 3, homoscedasticity: the error variance is constant across x. Check with a residual plot."},
            {"say": "Assumption 4, normal errors: the errors are normal. Needed for tests and intervals, not for the fit itself."},
            {"say": "Assumption 5, no multicollinearity: predictors are not strongly correlated, so X^T X is invertible and the coefficients are stable. Check with VIF."},
            {"say": "Regularised regression: needed because least squares overfits with many features, suffers from multicollinearity, and fails when features outnumber samples."},
            {"say": "Ridge regression (L2): cost = RSS + lambda sum bj^2. Shrinks all coefficients, keeps all features, good for correlated features."},
            {"say": "Lasso regression (L1): cost = RSS + lambda sum |bj|. Shrinks and sets some coefficients exactly to zero, so it selects features."},
            {"say": "Elastic net: penalty lambda1 sum |bj| + lambda2 sum bj^2. Combines selection (L1) with grouping of correlated features (L2)."},
            {"say": "Why they are used: lower variance and better prediction on new data, stable coefficients, and feature selection. lambda is set by cross-validation: lambda = 0 is plain least squares."},
        ],
        "answer": "Linear regression minimises the sum of squared errors; b = (X^T X)^(-1) X^T y; five assumptions: linearity, independence, homoscedasticity, normal errors, no multicollinearity. Regularised types: ridge (L2, shrinks, keeps all), lasso (L1, zeros some, selects features), elastic net (both). Used against overfitting, multicollinearity and too many features.",
        "checklist": [
            "model and least-squares cost written as a formula",
            "normal equations / matrix solution",
            "all five assumptions named (linearity, independence, homoscedasticity, normal errors, no multicollinearity)",
            "why regularise: overfitting, multicollinearity, many features",
            "ridge, lasso, elastic net each with the penalty and its effect",
        ],
        "assumptions": [
            "Theory answer: no numbers needed.",
        ],
        "explain": [
            "Least squares picks the line that is closest in the squared sense; the normal equations are just the calculus of that.",
            "The five assumptions are what make the usual tests and intervals valid.",
            "Regularisation trades a little bias for much less variance.",
        ],
        "examTip": "Write the principle in four lines (model, cost, normal equations, solution), then the five assumptions as a numbered list, then the regularised types. Slip: forgetting that normal errors matter for tests, not for the fitted line.",
        "figureHint": "Sketch: scatter of points with the fitted line and the vertical residual segments e_i drawn between each point and the line.",
    },
}

PYQ["25-4b"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first/newest appearance; 23-4b repeats the kernel idea"},
    "solution": {
        "asks": "Explain kernel regression and the different kernels (Gaussian, Epanechnikov, uniform, triangular).",
        "terms": [
            {"t": "Kernel K(u)", "d": "a symmetric weight function, largest at u = 0 and falling with distance."},
            {"t": "Bandwidth h", "d": "width of the kernel; controls how far the weights reach."},
            {"t": "Local weighted average", "d": "prediction at x0 = weighted mean of the nearby y values."},
        ],
        "formulas": [
            {"name": "Nadaraya-Watson kernel regression", "latex": r"$$\hat y(x_0)=\frac{\sum_{i=1}^{n}K\!\left(\frac{x_0-x_i}{h}\right)y_i}{\sum_{i=1}^{n}K\!\left(\frac{x_0-x_i}{h}\right)}$$", "where": "u_i = (x0 - x_i)/h; the same normalising constant cancels in the ratio"},
            {"name": "Gaussian kernel", "latex": r"$$K(u)=\frac{1}{\sqrt{2\pi}}\,e^{-u^2/2}$$", "where": "never exactly zero: every point gets some weight"},
            {"name": "Epanechnikov kernel", "latex": r"$$K(u)=\frac{3}{4}(1-u^2)\ \text{for } |u|\le 1,\ \text{else } 0$$", "where": "parabolic; zero outside the window"},
            {"name": "Uniform (box) kernel", "latex": r"$$K(u)=\frac{1}{2}\ \text{for } |u|\le 1,\ \text{else } 0$$", "where": "all points in the window get equal weight"},
            {"name": "Triangular kernel", "latex": r"$$K(u)=1-|u|\ \text{for } |u|\le 1,\ \text{else } 0$$", "where": "weight falls linearly with distance"},
        ],
        "why": r"Kernel regression needs no fixed equation: the curve at each point is the average of the y values near it, weighted by closeness. The kernel decides the weights and h decides how local the average is.",
        "steps": [
            {"say": "Idea: kernel regression is a local weighted average. To predict at x0, take the y values of nearby points and average them, giving more weight to points closer to x0."},
            {"say": "Nadaraya-Watson formula: y-hat(x0) = sum K((x0 - x_i)/h) y_i divided by sum K((x0 - x_i)/h)."},
            {"say": "The kernel K(u) is largest at u = 0 and smaller further away. Dividing by the sum of the weights makes the prediction a proper average."},
            {"say": "Gaussian kernel: K(u) = (1/sqrt(2 pi)) e^(-u^2/2). Smooth bell shape; every point has some weight."},
            {"say": "Epanechnikov kernel: K(u) = (3/4)(1 - u^2) for |u| <= 1, zero outside. Parabolic; points beyond h get no weight."},
            {"say": "Uniform (box) kernel: K(u) = 1/2 for |u| <= 1, zero outside. Equal weight for all points inside the window: a moving average."},
            {"say": "Triangular kernel: K(u) = 1 - |u| for |u| <= 1, zero outside. Weight falls in a straight line with distance."},
            {"say": "Bandwidth h: it sets the width of the window. Small h: only very close points count, the curve is wiggly (low bias, high variance, risk of overfitting). Large h: many points count, the curve is smooth (high bias, underfitting)."},
            {"say": "Choose h by cross-validation. The kernel shape matters less than h."},
            {"say": "Compare with KNN regression: KNN averages the k nearest points with equal weight; kernel regression uses all points with distance weights and a fixed width h."},
            {"say": "Sketch: draw the data points, a bump (Gaussian or box) centred at x0 with width h, mark the points inside it, and mark the weighted average as yhat(x0)."},
        ],
        "answer": "Kernel regression: y-hat(x0) = sum K((x0 - x_i)/h) y_i / sum K((x0 - x_i)/h), a local weighted average. Kernels: Gaussian (never zero), Epanechnikov (parabolic, zero outside), uniform (equal weights in the window), triangular (linear fall-off). Bandwidth h sets smoothness.",
        "checklist": [
            "idea: local weighted average, in one sentence",
            "Nadaraya-Watson formula with the normalising sum",
            "four kernels, each with its formula",
            "bandwidth h: small is wiggly, large is smooth, choose by cross-validation",
            "sketch of the kernel around x0",
        ],
        "assumptions": [
            "Theory answer: no numbers needed.",
            "Kernels shown with the usual normalisation (each integrates to 1); the ratio does not need it.",
        ],
        "explain": [
            "Kernel regression asks: who is near this x, and how near? The answer is a weighted vote of the neighbours.",
            "The four kernels differ only in how fast the weight falls with distance.",
            "h is the single knob: it trades bias for variance.",
        ],
        "examTip": "Write the formula first (one line), then the four kernels as a short list, then h. Slip: the box kernel is 1/2 inside the window and 0 outside, not 1.",
        "figureHint": "Sketch: scatter points, a bell (or box) centred at x0 with width h, and a dot marking the weighted average yhat(x0).",
    },
}

PYQ["23-4b"] = {
    "topic": "u4-t2", "kind": "mixed",
    "repeat": {"type": "concept", "of": "25-4b", "note": "kernel regression theory is the same as 25-4b; the polynomial fit is new data"},
    "solution": {
        "asks": "Explain kernel regression (theory first, as the question is ordered), then fit a second-degree polynomial y = a0 + a1 x + a2 x^2 to the 5 points by least squares.",
        "terms": [
            {"t": "Kernel regression", "d": "a local weighted average of y; weights come from a kernel K and bandwidth h."},
            {"t": "Second-degree polynomial", "d": "y = a0 + a1 x + a2 x^2, still linear in the unknown a0, a1, a2."},
            {"t": "Normal equations", "d": "the 3 equations from setting the partial derivatives of the squared-error sum to zero."},
        ],
        "given": [r"$x$: 1, 1.5, 2, 2.5, 3.0", r"$y$: 1.1, 1.3, 1.6, 2.0, 2.7", r"$n=5$"],
        "find": ["what is kernel regression (theory)", r"$y=a_0+a_1x+a_2x^2$ by least squares"],
        "formulas": [
            {"name": "Kernel regression (Nadaraya-Watson)", "latex": r"$$\hat y(x_0)=\frac{\sum_i K\!\left(\frac{x_0-x_i}{h}\right)y_i}{\sum_i K\!\left(\frac{x_0-x_i}{h}\right)}$$", "where": "local weighted average; K = kernel; h = bandwidth"},
            {"name": "Second-degree fit", "latex": r"$$\hat y=a_0+a_1x+a_2x^2$$", "where": "a0, a1, a2 found by least squares"},
            {"name": "Normal equations", "latex": r"$$\begin{aligned} na_0+S_xa_1+S_{x2}a_2&=S_y\\ S_xa_0+S_{x2}a_1+S_{x3}a_2&=S_{xy}\\ S_{x2}a_0+S_{x3}a_1+S_{x4}a_2&=S_{x2y}\end{aligned}$$", "where": "S_x = sum x, S_x2 = sum x^2, and so on"},
        ],
        "why": r"Kernel regression is a local average with no fixed shape; the second-degree polynomial is a global curve with three fixed coefficients. Setting the derivatives of the squared-error sum to zero gives three linear equations for the three unknowns.",
        "steps": [
            {"say": "What is kernel regression: a non-parametric method. To predict at x0, average the y values of nearby points, weighting each by a kernel K((x0 - x_i)/h) that falls with distance."},
            {"say": "Nadaraya-Watson: y-hat(x0) = sum K_i y_i / sum K_i, with K_i = K((x0 - x_i)/h). The bandwidth h sets how far the weights reach; no fixed equation is assumed."},
            {"say": "Now the second-degree polynomial fit. Model: y = a0 + a1 x + a2 x^2. Minimise S = sum (y_i - a0 - a1 x_i - a2 x_i^2)^2."},
            {"say": "Set dS/da0 = dS/da1 = dS/da2 = 0. This gives three normal equations."},
            {"say": "Working table (x, y, x^2, x^3, x^4, xy, x^2 y) and column sums."},
            {"say": "",
             "latex": r"$$\begin{array}{r|r|r|r|r|r|r} x & y & x^2 & x^3 & x^4 & xy & x^2y \\ \hline 1 & 1.1 & 1 & 1 & 1 & 1.1 & 1.1 \\ 1.5 & 1.3 & 2.25 & 3.375 & 5.0625 & 1.95 & 2.925 \\ 2 & 1.6 & 4 & 8 & 16 & 3.2 & 6.4 \\ 2.5 & 2.0 & 6.25 & 15.625 & 39.0625 & 5 & 12.5 \\ 3 & 2.7 & 9 & 27 & 81 & 8.1 & 24.3 \\ \hline 10 & 8.7 & 22.5 & 55 & 142.125 & 19.35 & 47.225 \end{array}$$"},
            {"say": "Sums: S_x = 10, S_y = 8.7, S_x2 = 22.5, S_x3 = 55, S_x4 = 142.125, S_xy = 19.35, S_x2y = 47.225."},
            {"say": "Normal equations with the sums (n = 5).",
             "latex": r"$$\begin{aligned} 5a_0+10a_1+22.5a_2&=8.7\\ 10a_0+22.5a_1+55a_2&=19.35\\ 22.5a_0+55a_1+142.125a_2&=47.225\end{aligned}$$"},
            {"say": "Eliminate a0. Equation 2 minus 2 x Equation 1: 2.5 a1 + 10 a2 = 1.95 (A). Equation 3 minus 4.5 x Equation 1: 10 a1 + 40.875 a2 = 8.075 (B)."},
            {"say": "From (A): a1 = 0.78 - 4 a2. Put into (B): 10(0.78 - 4a2) + 40.875 a2 = 8.075, so 0.875 a2 = 0.275."},
            {"say": "a2 = 0.275 / 0.875 = 0.3143 (= 11/35).",
             "latex": r"$$a_2=\frac{0.275}{0.875}=0.3143$$"},
            {"say": "a1 = 0.78 - 4(0.3143) = 0.78 - 1.2571 = -0.4771."},
            {"say": "a0 from Equation 1: 5a0 = 8.7 - 10(-0.4771) - 22.5(0.3143) = 8.7 + 4.7714 - 7.0714 = 6.4, so a0 = 1.28."},
            {"say": "Fitted curve.",
             "latex": r"$$\hat y=1.28-0.4771\,x+0.3143\,x^2$$"},
            {"say": "Check with Equation 1: 5(1.28) + 10(-0.4771) + 22.5(0.3143) = 6.4 - 4.771 + 7.071 = 8.7. Correct."},
            {"say": "Fitted values and squared errors: x = 1: y-hat = 1.1171, error^2 = 0.0003; x = 1.5: 1.2714, 0.0008; x = 2: 1.5829, 0.0003; x = 2.5: 2.0514, 0.0026; x = 3: 2.6771, 0.0005. Sum of squared errors SSE = 0.00457, about 0.0046: a very close fit."},
        ],
        "answer": "Kernel regression is a local weighted average, y-hat(x0) = sum K_i y_i / sum K_i. Second-degree fit: y-hat = 1.28 - 0.4771 x + 0.3143 x^2 (a0 = 1.28, a1 = -0.4771, a2 = 0.3143); SSE = 0.0046, a very close fit.",
        "checklist": [
            "kernel regression definition with the Nadaraya-Watson formula",
            "model y = a0 + a1 x + a2 x^2 and the cost being minimised",
            "the three normal equations written with the sums",
            "working table with the seven columns and the sums",
            "solved values a0 = 1.28, a1 = -0.4771, a2 = 0.3143 with the check",
            "fitted curve written out",
            "y-hat check at several points and SSE",
        ],
        "assumptions": [
            "The question asks for theory first; the numerical part follows, as written in the paper (this differs from the general 'numerical first' rule because the question is ordered theory first).",
            "Least squares with all five points; no weights.",
        ],
        "explain": [
            "Kernel regression and the polynomial are two ways to draw a curve: kernel averages locally, the polynomial fixes one global shape.",
            "The three normal equations are the three conditions for the squared error to be at its lowest.",
            "The small SSE shows the parabola follows these five points closely.",
        ],
        "examTip": "Write the kernel definition in 3 lines, then the normal equations, then the table, then the solving steps. Slip: S_x2y is the sum of x^2 times y (47.225), not sum of x times y squared.",
        "figureHint": "Optional sketch: the 5 data points with the fitted parabola y-hat = 1.28 - 0.4771x + 0.3143x^2 through them.",
    },
    "check": [
        {"name": "a0", "py": "32/25", "expect": 1.28, "tol": 1e-6},
        {"name": "a1", "py": "-167/350", "expect": -0.4771, "tol": 0.0001},
        {"name": "a2", "py": "11/35", "expect": 0.3143, "tol": 0.0001},
        {"name": "equation 1", "py": "5*32/25+10*(-167/350)+22.5*11/35", "expect": 8.7, "tol": 1e-6},
        {"name": "equation 3", "py": "22.5*32/25+55*(-167/350)+142.125*11/35", "expect": 47.225, "tol": 1e-6},
        {"name": "y-hat at x = 2", "py": "32/25-167/350*2+11/35*4", "expect": 1.5829, "tol": 0.0001},
        {"name": "SSE", "py": "(1.1-(32/25-167/350*1+11/35*1))**2+(1.3-(32/25-167/350*1.5+11/35*2.25))**2+(1.6-(32/25-167/350*2+11/35*4))**2+(2.0-(32/25-167/350*2.5+11/35*6.25))**2+(2.7-(32/25-167/350*3+11/35*9))**2", "expect": 0.00457, "tol": 0.00001},
    ],
}

assert len(PYQ) == 9, sorted(PYQ)

# ---------------------------------------------------------------- unit.json

UNIT = {
    "id": "u4",
    "no": 4,
    "title": "Regression",
    "syllabus": "Unit IV (sir's board line): linear regression, KNN regression, regularisation, kernel regression. Printed syllabus words used here: least-squares line, R squared and adjusted R squared, multiple and polynomial regression, regularised regression (ridge, lasso, elastic net), kernel regression, KNN regression.",
    "blurb": "Least-squares line, R squared and adjusted R squared, multiple and polynomial fits, regularisation, kernel regression.",
    "weight": "Q4: 14 of 70 marks. 2022 to 2024: (a) OR (b), 14 marks. 2025: any two of (a), (b), (c), 7 marks each.",
    "topicOrder": ["u4-t1", "u4-t2"],
    "numericalTypes": [
        {"id": "N1", "name": "Least-squares line from a table",
         "formula": r"$$b_1=\frac{S_{xy}}{S_{xx}},\quad b_0=\bar y-b_1\bar x$$",
         "asked": ["22-4b", "24-4b", "25-4c", "m26b-3"],
         "how": "Working table x, y, x^2, xy with sums; Sxx and Sxy; slope; intercept; line; second table with y-hat, squared error, squared deviation."},
        {"id": "N2", "name": "R squared and adjusted R squared",
         "formula": r"$$R^2=1-\frac{SSE}{SST},\qquad R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}$$",
         "asked": ["22-4b", "24-4b", "25-4c", "m26b-3"],
         "how": "SSE and SST from the second table; R squared; adjusted with k = 1; one-line comment (weak, moderate or very good)."},
        {"id": "N3", "name": "Second-degree polynomial fit",
         "formula": r"$$\hat y=a_0+a_1x+a_2x^2$$",
         "asked": ["23-4b"],
         "how": "Three normal equations with Sx, Sx2, Sx3, Sx4, Sy, Sxy, Sx2y; eliminate; solve; y-hat check."},
    ],
    "revision": {
        "formulas": [
            {"name": "Slope", "latex": r"$$b_1=\frac{n\sum xy-\sum x\sum y}{n\sum x^2-(\sum x)^2}=\frac{S_{xy}}{S_{xx}}$$",
             "symbols": "S_xy = sum xy - sum x sum y / n; S_xx = sum x^2 - (sum x)^2 / n"},
            {"name": "Intercept", "latex": r"$$b_0=\bar y-b_1\bar x$$", "symbols": "xbar, ybar = means; the line passes through (xbar, ybar)"},
            {"name": "R squared", "latex": r"$$R^2=1-\frac{SSE}{SST}$$", "symbols": "SSE = sum (y - y-hat)^2; SST = sum (y - ybar)^2"},
            {"name": "Adjusted R squared", "latex": r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}$$", "symbols": "k = predictors (k = 1 for a line)"},
            {"name": "Matrix least squares", "latex": r"$$b=(X^TX)^{-1}X^Ty$$", "symbols": "X has a column of ones for b0"},
            {"name": "Ridge cost", "latex": r"$$J=\sum(y-\hat y)^2+\lambda\sum b_j^2$$", "symbols": "lambda >= 0; intercept usually not penalised"},
            {"name": "Lasso cost", "latex": r"$$J=\sum(y-\hat y)^2+\lambda\sum|b_j|$$", "symbols": "L1 penalty; some b_j become exactly zero"},
            {"name": "Nadaraya-Watson kernel regression", "latex": r"$$\hat y(x_0)=\frac{\sum_i K\left(\frac{x_0-x_i}{h}\right)y_i}{\sum_i K\left(\frac{x_0-x_i}{h}\right)}$$", "symbols": "K kernel; h bandwidth"},
        ],
        "definitions": [
            {"term": "Residual", "def": "Observed y minus fitted y-hat."},
            {"term": "R squared", "def": "Share of the variation in y that the model explains; 1 minus SSE/SST."},
            {"term": "Regularisation", "def": "A penalty on coefficient size added to the least-squares cost to reduce overfitting."},
            {"term": "Bandwidth h", "def": "Width of the kernel in kernel regression; small h is wiggly, large h is smooth."},
        ],
        "mustDraw": [
            {"title": "Scatter with the fitted line and vertical residuals", "hint": "mark the points, the line, and one residual e_i = y - y-hat"},
            {"title": "Ridge circle vs lasso diamond in the (b1, b2) plane", "hint": "cost contours touch the diamond on an axis, so lasso gives a zero coefficient"},
            {"title": "Kernel weights around x0", "hint": "bell or box centred at x0, points inside weighted, mark yhat(x0)"},
        ],
        "twoMarkers": [
            {"q": "What does R squared = 0.95 mean?", "a": "95% of the variation in y is explained by x."},
            {"q": "Which penalty makes some coefficients exactly zero?", "a": "Lasso (L1)."},
        ],
        "sevenMarkers": [
            {"title": "Least-squares line and R squared (like 25-4c)",
             "steps": [
                 "working table x, y, x^2, xy with column sums",
                 "Sxx, Sxy, slope b1, intercept b0, line",
                 "second table: y-hat, (y - y-hat)^2, (y - ybar)^2; SSE, SST",
                 "R squared = 1 - SSE/SST; adjusted R squared with k = 1",
                 "one-line interpretation with the percentage",
             ],
             "keywords": ["Sxy", "Sxx", "SSE", "SST", "R squared", "adjusted"]},
            {"title": "Regularised regression (like 25-4a)",
             "steps": [
                 "why: overfitting, multicollinearity, many features",
                 "ridge: L2 penalty, shrinks, keeps all",
                 "lasso: L1 penalty, zeros some, selection",
                 "elastic net: both; lambda by cross-validation",
             ],
             "keywords": ["ridge", "lasso", "elastic net", "lambda", "L1", "L2"]},
        ],
        "checklist": [
            "Write the working table with the sums row before any formula",
            "Show Sxx and Sxy, then the slope and intercept with numbers",
            "Write the line as y-hat = b0 + b1 x",
            "Adjusted R squared uses n - 1 over n - k - 1 with k = 1",
            "Comment on the fit in words with the percentage",
            "Regularisation: name the penalty (squared for ridge, absolute for lasso)",
        ],
    },
    "map": [
        {"h": "★★ Least-squares line + R squared table: 4x (22-4b, 24-4b, 25-4c, m26b-3)",
         "sub": ["25-4c is the head (7 marks); 22-4b, 24-4b, m26b-3 repeat the method on new data",
                 "Each child: Sxx, Sxy, b1, b0, y-hat table, SSE, SST, R squared, adjusted R squared, comment"]},
        {"h": "★★ Regularised regression theory: 2x (25-4a head, 23-4a)",
         "sub": ["Three reasons to regularise; ridge, lasso, elastic net; the role of lambda; comparison table",
                 "23-4a adds the linear-regression principle and its five assumptions first"]},
        {"h": "★ Kernel regression: 2x (25-4b head, 23-4b)",
         "sub": ["Nadaraya-Watson formula; four kernels (Gaussian, Epanechnikov, uniform, triangular); bandwidth h",
                 "23-4b adds the second-degree fit with the three normal equations"]},
        {"h": "★ Multiple regression methods: 1x (22-4a)",
         "sub": ["Model y = b0 + b1 x1 + ... + bk xk; matrix form; all-in, forward, backward, stepwise, regularised, polynomial",
                 "Compare models with adjusted R squared"]},
    ],
}

# ---------------------------------------------------------------- topic files

TOPIC1 = {
    "id": "u4-t1",
    "unit": "u4",
    "order": 1,
    "title": "Linear regression by least squares",
    "priority": "high",
    "intro": {
        "what": "Fit the straight line that makes the squared vertical errors smallest, then measure the fit with R squared and adjusted R squared.",
        "why": "Almost every u4 numerical in this paper is this line plus R squared.",
        "learn": [
            "write the working table and column sums",
            "compute slope and intercept by formula",
            "compute SSE, SST, R squared and adjusted R squared",
            "interpret R squared in one sentence",
        ],
    },
    "beginner": [
        {"h": "The line",
         "body": [
             "Predict y from x with y-hat = b0 + b1 x.",
             "b1 is the slope: change in y per unit of x. b0 is the intercept: y-hat when x = 0.",
         ]},
        {"h": "Slope and intercept by formula",
         "body": [
             "b1 = (n sum xy - sum x sum y) / (n sum x^2 - (sum x)^2), which equals Sxy / Sxx.",
             "b0 = ybar - b1 xbar. The line always passes through (xbar, ybar).",
         ]},
        {"h": "R squared and adjusted R squared",
         "body": [
             "R squared = 1 - SSE/SST: the share of the variation in y that the line explains.",
             "Adjusted R squared = 1 - (1 - R^2)(n-1)/(n-k-1) penalises extra predictors; k = 1 for a simple line.",
         ]},
    ],
    "figures": [],
    "definitions": {
        "dense": "Least squares chooses b0 and b1 to minimise the sum of squared residuals. R squared is 1 minus the ratio of the residual sum of squares to the total sum of squares; adjusted R squared corrects it for the number of predictors k.",
        "book": "b1 = Sxy/Sxx; b0 = ybar - b1 xbar; R^2 = 1 - SSE/SST; adj R^2 = 1 - (1-R^2)(n-1)/(n-k-1).",
        "simple": "Draw the best straight line through the points, then score how much of the up-and-down of y it catches.",
        "real": "Predicting sales from the advertising budget with one straight rule of thumb.",
    },
    "exam": {
        "two": "State the least-squares slope formula and say what R squared means in one line.",
        "three": "Write the working table, b1, b0 and the line; state R squared with the formula.",
        "seven": "Full numerical as in 25-4c: table, Sxx, Sxy, b1, b0, line, second table, SSE, SST, R squared, adjusted R squared, comment.",
        "mistakes": [
            "forgetting the x^2 column sum in the slope",
            "mixing n and n-1 in different steps",
            "writing R squared without saying what it means",
            "using k = 2 in the adjusted formula for a simple line (k = 1)",
        ],
    },
    "recall": {
        "short": [
            {"id": "u4-t1-s1", "marks": 2,
             "q": "Write the slope formula in sums form.",
             "a": "b1 = (n sum xy - sum x sum y) / (n sum x^2 - (sum x)^2)."},
            {"id": "u4-t1-s2", "marks": 2,
             "q": "How is the intercept found once the slope is known?",
             "a": "b0 = ybar - b1 xbar."},
            {"id": "u4-t1-s3", "marks": 3,
             "q": "Define R squared and say what R squared = 0.9529 means.",
             "a": "R^2 = 1 - SSE/SST; 95.3% of the variation in y is explained by x."},
        ],
        "mcq": [
            {"id": "u4-t1-m1", "marks": 1,
             "q": "If R squared = 0.2, the model explains",
             "options": ["20% of the variation in y", "20% of the variation in x", "80% of the variation in y", "the slope is 0.2"],
             "answer": 0,
             "why": [
                 "Correct: R squared = 0.2 means 20% of the variation in y is explained.",
                 "R squared is about the variation in y, not x.",
                 "80% is the unexplained part, 1 - R squared.",
                 "R squared is not the slope.",
             ]},
            {"id": "u4-t1-m2", "marks": 1,
             "q": "The least-squares line always passes through",
             "options": ["(0, 0)", "(xbar, ybar)", "(x1, y1)", "(sum x, sum y)"],
             "answer": 1,
             "why": [
                 "Only when xbar = ybar = 0.",
                 "Correct: b0 = ybar - b1 xbar makes the line pass through the means.",
                 "Only the first point, not in general.",
                 "The sums are not the coordinates of the mean.",
             ]},
            {"id": "u4-t1-m3", "marks": 1,
             "q": "Adjusted R squared is lower than R squared because",
             "options": ["it penalises extra predictors", "it uses n-1 in SST", "it is always negative", "it divides by SSE"],
             "answer": 0,
             "why": [
                 "Correct: the factor (n-1)/(n-k-1) grows with k.",
                 "SST is the same in both formulas.",
                 "It is not always negative; it is only low for poor fits.",
                 "It is not defined that way.",
             ]},
        ],
    },
    "summary": {
        "takeaways": [
            "The least-squares line minimises the sum of squared vertical errors.",
            "Slope = Sxy/Sxx; intercept = ybar - b1 xbar.",
            "The line always passes through (xbar, ybar).",
            "R squared = 1 - SSE/SST is the share of the variation in y explained by x.",
            "Adjusted R squared corrects R squared for the number of predictors, so use it to compare models.",
        ],
        "oneMinute": "Working table of x, y, x^2, xy with sums; b1 by formula; b0; the line; second table with y-hat, squared error and squared deviation; SSE, SST; R squared; adjusted R squared; one-line comment on the fit.",
    },
}

TOPIC2 = {
    "id": "u4-t2",
    "unit": "u4",
    "order": 2,
    "title": "Regularised, kernel and KNN regression",
    "priority": "high",
    "intro": {
        "what": "Penalise large coefficients (ridge, lasso, elastic net), and predict with local averages (kernel and KNN regression).",
        "why": "The theory questions 25-4a, 23-4a, 25-4b and 23-4b ask for these directly.",
        "learn": [
            "write the ridge and lasso cost functions",
            "say which penalty sets coefficients to zero",
            "write the Nadaraya-Watson formula and name four kernels",
            "say what lambda and h do",
        ],
    },
    "beginner": [
        {"h": "Why regularise",
         "body": [
             "Least squares overfits when there are many or correlated features: coefficients become large and unstable.",
             "A penalty on coefficient size trades a little bias for much less variance.",
         ]},
        {"h": "What lambda does",
         "body": [
             "lambda = 0 gives ordinary least squares. Larger lambda shrinks the coefficients more.",
             "Choose lambda by cross-validation.",
         ]},
        {"h": "The kernel idea",
         "body": [
             "Kernel regression predicts at x0 as a weighted average of nearby y values.",
             "The bandwidth h sets how far the weights reach.",
         ]},
    ],
    "figures": [],
    "definitions": {
        "dense": "Regularised regression adds a penalty on the coefficients to the residual sum of squares: squared sum for ridge, absolute sum for lasso, both for elastic net. Kernel regression is a local weighted average with weights from a kernel of width h.",
        "book": "Ridge: RSS + lambda sum b^2. Lasso: RSS + lambda sum |b|. Nadaraya-Watson: y-hat(x0) = sum K y_i / sum K.",
        "simple": "Charge the model for big coefficients; or predict by averaging the neighbours.",
        "real": "A tax on big coefficients, so no single feature dominates.",
    },
    "exam": {
        "two": "Name the three penalties and the one that makes coefficients exactly zero.",
        "three": "Write one cost function, say what lambda does, and give one kernel formula.",
        "seven": "Full answer as in 25-4a or 25-4b: principle, types with formulas, comparison table or kernel list with formulas.",
        "mistakes": [
            "saying ridge sets coefficients to zero (only lasso does)",
            "penalising the intercept without saying so",
            "writing a box, Epanechnikov or triangular kernel without the |u| <= 1 limit",
        ],
    },
    "recall": {
        "short": [
            {"id": "u4-t2-s1", "marks": 2,
             "q": "Which penalty sets some coefficients exactly to zero?",
             "a": "Lasso (L1), penalty lambda sum |b_j|; it does feature selection."},
            {"id": "u4-t2-s2", "marks": 2,
             "q": "Write the ridge cost.",
             "a": "J = sum (y - y-hat)^2 + lambda sum b_j^2."},
            {"id": "u4-t2-s3", "marks": 3,
             "q": "What is the bandwidth h in kernel regression?",
             "a": "The width of the kernel. Small h gives a wiggly fit (low bias, high variance); large h gives a smooth fit (high bias)."},
        ],
        "mcq": [
            {"id": "u4-t2-m1", "marks": 1,
             "q": "The ridge penalty is",
             "options": ["lambda sum |b_j|", "lambda sum b_j^2", "lambda max b_j", "lambda sum b_j^3"],
             "answer": 1,
             "why": [
                 "That is the lasso penalty.",
                 "Correct: the squared sum (L2).",
                 "Not a standard penalty.",
                 "Not standard; ridge squares the coefficients.",
             ]},
            {"id": "u4-t2-m2", "marks": 1,
             "q": "Which kernel gives zero weight outside |u| <= 1 and has a parabolic shape?",
             "options": ["Gaussian", "Epanechnikov", "Sigmoid", "Linear"],
             "answer": 1,
             "why": [
                 "The Gaussian is never exactly zero.",
                 "Correct: K = (3/4)(1 - u^2) for |u| <= 1, zero outside.",
                 "A sigmoid is not a kernel of this type.",
                 "A linear function is not a kernel here.",
             ]},
            {"id": "u4-t2-m3", "marks": 1,
             "q": "A larger lambda in ridge regression does what?",
             "options": ["shrinks coefficients towards zero", "removes the intercept", "makes the fit exact", "doubles every coefficient"],
             "answer": 0,
             "why": [
                 "Correct: each coefficient is pulled towards zero.",
                 "The intercept is usually not penalised.",
                 "A larger penalty makes the fit less exact, not more.",
                 "Penalties shrink coefficients; they do not double them.",
             ]},
        ],
    },
    "summary": {
        "takeaways": [
            "Overfitting, multicollinearity and many features are why we regularise.",
            "Ridge (L2) shrinks all coefficients and keeps all of them.",
            "Lasso (L1) shrinks coefficients and sets some exactly to zero.",
            "Elastic net mixes L1 and L2; lambda is chosen by cross-validation.",
            "Kernel regression is a weighted local average; weights come from a kernel with bandwidth h.",
        ],
        "oneMinute": "Why regularise; ridge cost; lasso cost; elastic net; the role of lambda; kernel regression formula; four kernels with their limits; bandwidth h.",
    },
}

# ---------------------------------------------------------------- write

def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print("wrote", path)


dump(os.path.join(OUT, "pyq-solutions.json"), PYQ)
dump(os.path.join(OUT, "unit.json"), UNIT)
dump(os.path.join(OUT, "topic-1.json"), TOPIC1)
dump(os.path.join(OUT, "topic-2.json"), TOPIC2)
