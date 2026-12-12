"""Expand the u4 (regression) pyq-solutions for a beginner who must write them in the exam.

Reads the ORIGINAL file from a backup (so a re-run never double-inserts), then for each of the 9 entries:
  - puts a 'Question type' step first (kind, how to recognise it, one-line method),
  - adds 1-3 'Basics you need' steps from zero with a tiny example,
  - inserts the full arithmetic where an original step jumps (column sums, slope, y-hat per point,
    totals, R^2 and adjusted R^2 read-outs, row-by-row powers, elimination of simultaneous equations),
  - adds a 'How to write it for N marks' step to theory parts,
  - ends each numerical with a 'Final answer box' step.
Original steps are kept verbatim and in the same order. 'answer' and 'check' are never touched.
Per-point and total numbers are computed here with exact decimals and asserted against ref-answers.json.

  PYTHONIOENCODING=utf-8 python packs/ME46327/tools/expand_u4.py
"""
import copy
import json
import os
import sys
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
TARGET = os.path.join(PACK, "units", "u4", "pyq-solutions.json")
REF = os.path.join(PACK, "ref-answers.json")
BACKUP = os.path.join(
    "C:/Users/ATISHA~1/AppData/Local/Temp/claude/306a57c5b88eb3b1/470d0fac-c66a-4dc7-af0b-cc2c17a06e8c/scratchpad",
    "pyq-solutions.orig.json",
)


# ---------- number helpers (exact decimals, half-up rounding like a human) ----------
def show(v, p=4):
    """Round to p places, strip useless trailing zeros but keep one decimal digit."""
    q = D(v).quantize(D(1).scaleb(-p), rounding=ROUND_HALF_UP)
    s = format(q, "f")
    if "." in s:
        s = s.rstrip("0")
        if s.endswith("."):
            s += "0"
    if s in ("-0.0", "-0"):
        s = "0.0"
    return s


def plain(v):
    s = format(D(v).normalize(), "f")
    return s


def step(say, latex=None):
    d = {"say": say}
    if latex is not None:
        d["latex"] = latex
    return d


# ---------- shared 'basics' and 'question type' wording ----------
B_LINE = step(
    "Basics 1: what the line means. y-hat = b0 + b1 x. b0 (intercept) is the predicted y when x = 0, "
    "where the line crosses the y-axis. b1 (slope) is how much y goes up when x goes up by 1. "
    "Tiny example: b0 = 1 and b1 = 2, so x = 3 gives y-hat = 1 + 2 x 3 = 7.",
    r"$$\hat y=b_0+b_1x$$",
)
B_SIGMA = step(
    "Basics 2: what the Sigma sign means, and how to fill a sums table. Sigma means add them all up over the "
    "points. Fill the table column by column: copy x and y, then square each x (x^2 = x times x, e.g. 3^2 = 9), "
    "then multiply x by y (e.g. 3 x 7 = 21). Add each column down. Tiny example: x = 1 and 2 give "
    "sum x = 3 and sum x^2 = 1 + 4 = 5.",
    r"$$\sum x=x_1+x_2+\dots+x_n,\qquad \bar x=\frac{\sum x}{n}$$",
)
B_MEAN = step(
    "Basics 3: mean, prediction, error, and the R^2 idea. Mean = sum / n. A residual is actual minus predicted, "
    "y - y-hat. SSE = sum of squared residuals = the part the line does NOT explain. SST = sum of (y - ybar)^2 = "
    "the total variation in y. R^2 = 1 - SSE/SST is the share of the variation the line explains (between 0 and 1). "
    "Adjusted R^2 takes a penalty for each extra predictor, so adding a useless x lowers it.",
    r"$$R^2=1-\frac{SSE}{SST}$$",
)
ELIM_EX = step(
    "Basics 3: solving simultaneous equations by elimination. Example: 2a + b = 5 and a + b = 3. Subtract the second "
    "equation from the first: (2a - a) + (b - b) = 5 - 3, so a = 2. Put a = 2 into a + b = 3: b = 1. Rule: subtract a "
    "multiple of one equation from another so one unknown disappears, solve, then substitute back.",
)

QT = {
    "25-4c": "Question type: simple linear regression with R^2 (one x, one y, 4 points, 7 marks). "
             "How to recognise it: a table of x and y, 'find the linear regression line', "
             "'coefficient of determination', 'interpret it'. Method in one line: sums table, then b1 and b0, "
             "then y-hat for each x, then SSE, SST and R^2.",
    "22-4b": "Question type: simple linear regression with R^2 and adjusted R^2 (one x, one y, 4 points, 14 marks). "
             "How to recognise it: 'find the linear relation connecting x and y', 'coefficient of determination', "
             "'adjusted coefficient of determination', 'comment on the goodness of fit'. Method in one line: sums "
             "table, then b1 and b0, then y-hat for each x, then SSE, SST, R^2 and adjusted R^2.",
    "24-4b": "Question type: simple linear regression with R^2 and adjusted R^2 (one x, one y, 4 points, 14 marks). "
             "How to recognise it: 'find the linear relation connecting x and y', 'coefficient of determination', "
             "'adjusted coefficient of determination', 'comment on the goodness of fit'. Method in one line: sums "
             "table, then b1 and b0, then y-hat for each x, then SSE, SST, R^2 and adjusted R^2.",
    "m26b-3": "Question type: simple linear regression with R^2 (one x, one y, 5 points, 10 marks). "
              "How to recognise it: 'estimate the regression line', 'calculate the coefficient of determination', "
              "'comment on the results'. Method in one line: sums table, then b1 and b0, then y-hat for each x, "
              "then SSE, SST, R^2 and adjusted R^2, then a comment on the fit.",
    "23-4b": "Question type: mixed, (a) kernel regression (theory) then (b) a second-degree polynomial fitted by least "
             "squares (numerical, 14 marks in all). How to recognise it: 'What is kernel regression?' and 'fit a second "
             "degree polynomial'. 'Second degree' means a parabola y = a0 + a1 x + a2 x^2, so 3 unknowns and 3 equations. "
             "Method in one line: explain the kernel average, then write the 3 normal equations from a sums table, "
             "solve by elimination, check one equation.",
    "22-4a": "Question type: theory, multiple regression methods (more than one predictor, 14 marks). How to recognise it: "
             "'Discuss the multiple regression methods in detail', a model with several x's, a choice of which x's to keep. "
             "Method in one line: give the model, then each method (all-in, forward, backward, stepwise, regularised, "
             "polynomial) with what it does, then how to choose (adjusted R^2, AIC or BIC, cross-validation).",
    "25-4a": "Question type: theory, regularised regression (ridge, lasso, elastic net, 7 marks). How to recognise it: "
             "'What are the different types of regularized regression and why are they used?' Method in one line: say "
             "why (overfitting, many features), give the penalty of each type, then the role of lambda.",
    "23-4a": "Question type: theory, principle of linear regression plus regularised regression (14 marks). How to recognise "
             "it: 'Discuss the principle of linear regression' and 'types of regularized regression and why'. Method in one "
             "line: model and least-squares cost first, then assumptions, then the three regularised types with their "
             "penalties and why.",
    "25-4b": "Question type: theory, kernel regression and its kernels (7 marks). How to recognise it: 'Explain the kernel "
             "regression with different types of kernels'. Method in one line: the weighted-average formula, then the kernel "
             "shapes, then bandwidth h, then a sketch.",
}

# ---------- linear numericals ----------
LINEAR = {
    "25-4c": dict(xs=[1, 2, 3, 4], ys=[3, 4, 7, 8], b0="1.0", b1="1.8", ybar="5.5", xbar="2.5", n=4,
                  r2_pct="95.3", adj="0.9294", r2="0.9529",
                  final="Final answer box: y-hat = 1.0 + 1.8x. R^2 = 0.9529, so advertising explains 95.3% of the "
                        "variation in sales (4.7% is left to other factors and error). Adjusted R^2 = 0.9294. "
                        "Very good fit."),
    "22-4b": dict(xs=[50, 70, 100, 120], ys=[12, 15, 21, 25], b0="2.275862", b1="0.187931", ybar="18.25",
                  xbar="85", n=4, r2_pct="99.7", adj="0.9952", r2="0.9968",
                  final="Final answer box: y-hat = 2.2759 + 0.1879x (b1 = 545/2900, b0 = 66/29). R^2 = 0.9968: x explains "
                        "99.7% of the variation in y. Adjusted R^2 = 0.9952. Very good linear fit."),
    "24-4b": dict(xs=[2, 4, 6, 8], ys=[8, 6, 16, 16], b0="3.0", b1="1.7", ybar="11.5", xbar="5", n=4,
                  r2_pct="69.6", adj="0.5446", r2="0.6964",
                  final="Final answer box: y-hat = 3.0 + 1.7x. R^2 = 0.6964: x explains 69.6% of the variation in y. "
                        "Adjusted R^2 = 0.5446. Moderate fit: the trend is up but the line is not reliable for prediction."),
    "m26b-3": dict(xs=[1, 2, 3, 4, 5], ys=[3, 4, 2, 4, 5], b0="2.4", b1="0.4", ybar="3.6", xbar="3", n=5,
                   r2_pct="30.8", adj="0.0769", r2="0.3077",
                   final="Final answer box: y-hat = 2.4 + 0.4x. R^2 = 0.3077: x explains only about 31% of the variation "
                         "in y, 69% is left unexplained. Adjusted R^2 = 0.0769, close to zero. Weak fit."),
}


def point_lines(xs, ys, b0s, b1s, ybars):
    """One step per data point: y-hat, residual, squared residual, deviation from ybar and its square."""
    b0, b1, yb = D(b0s), D(b1s), D(ybars)
    texts, rows = [], []
    for x, y in zip(xs, ys):
        X, Y = D(x), D(y)
        prod = b1 * X
        yh_ex = b0 + prod
        yh = D(show(yh_ex, 4))
        res = Y - yh
        sq = D(show(res * res, 4))
        dev = Y - yb
        dsq = D(show(dev * dev, 4))
        rows.append((X, Y, yh, sq, dsq))
        texts.append(
            f"Point x = {plain(X)}: y-hat = {b0s} + {b1s} x {plain(X)} = {b0s} + {plain(prod)} = {plain(yh_ex)}, "
            f"so y-hat = {show(yh)}. Residual = y - y-hat = {plain(Y)} - {show(yh)} = {show(res)}; squared = "
            f"({show(res)})^2 = {show(sq)}. Deviation: y - ybar = {plain(Y)} - {plain(yb)} = {show(dev)}; "
            f"squared = {show(dsq)}."
        )
    return texts, rows


def totals_text(rows):
    sy = sum(r[1] for r in rows)
    syh = sum(r[2] for r in rows)
    sse = sum(r[3] for r in rows)
    sst = sum(r[4] for r in rows)
    assert abs(syh - sy) < D("0.0005"), ("y-hat does not total to sum y", syh, sy)
    return (
        f"Totals over all points. Sum of y = {plain(sy)}. Sum of y-hat = "
        + " + ".join(show(r[2]) for r in rows)
        + f" = {show(syh)} (this equals sum y, a check). SSE = "
        + " + ".join(show(r[3]) for r in rows)
        + f" = {show(sse)}. SST = "
        + " + ".join(show(r[4]) for r in rows)
        + f" = {show(sst)}.",
        sse, sst,
    )


def sums_text(xs, ys):
    X = [D(x) for x in xs]
    Y = [D(y) for y in ys]
    x2 = [x * x for x in X]
    xy = [x * y for x, y in zip(X, Y)]

    def line(label, vals):
        return f"{label} = " + " + ".join(plain(v) for v in vals) + f" = {plain(sum(vals))}"

    return ("Column sums, one by one (each term is one row of the table): "
            + line("sum x", X) + "; " + line("sum y", Y) + "; "
            + line("sum x^2", x2) + "; " + line("sum xy", xy) + ".")


def slope_text(xs, ys, b1s):
    X = [D(x) for x in xs]
    Y = [D(y) for y in ys]
    n = len(X)
    sx, sy = sum(X), sum(Y)
    sxy = sum(x * y for x, y in zip(X, Y))
    sx2 = sum(x * x for x in X)
    top1, top2 = n * sxy, sx * sy
    top = top1 - top2
    bot1, bot2 = n * sx2, sx * sx
    bot = bot1 - bot2
    b1 = D(show(D(top) / D(bot), 6))
    assert abs(b1 - D(b1s)) < D("0.000002"), ("slope mismatch", b1, b1s)
    return (
        f"Top of the slope: n x sum xy = {n} x {plain(sxy)} = {plain(top1)}; sum x x sum y = {plain(sx)} x "
        f"{plain(sy)} = {plain(top2)}; top = {plain(top1)} - {plain(top2)} = {plain(top)}. Bottom: n x sum x^2 = "
        f"{n} x {plain(sx2)} = {plain(bot1)}; (sum x)^2 = {plain(sx)}^2 = {plain(bot2)}; bottom = {plain(bot1)} - "
        f"{plain(bot2)} = {plain(bot)}. So b1 = {plain(top)}/{plain(bot)} = {show(D(top) / D(bot), 6)}."
    )


def r2_text(sse_s, sst_s, r2_pct, r2):
    ratio = D(show(D(sse_s) / D(sst_s), 4))
    return (
        f"Read it: SSE / SST = {sse_s} / {sst_s} = {show(D(sse_s) / D(sst_s), 6)}, which is the share of the variation "
        f"the line does NOT explain (rounded: {show(ratio)}). So R^2 = 1 - {show(ratio)} = {r2}, i.e. the line "
        f"explains {r2_pct}% of the variation in y."
    )


def adj_text(n, sse_s, sst_s, adj):
    q = D(sse_s) / D(sst_s)
    ratio = Fr(n - 1, n - 2)
    prod = D(show(q, 6)) * D(ratio.numerator) / D(ratio.denominator)
    final = 1 - prod
    assert show(final, 4) == adj, ("adjusted R^2 text would not match the answer", show(final, 4), adj)
    return (
        f"Adjusted R^2 terms: n - 1 = {n - 1}, n - k - 1 = {n} - 1 - 1 = {n - 2}, so (n-1)/(n-k-1) = {n - 1}/{n - 2} = "
        f"{show(D(ratio.numerator) / D(ratio.denominator), 4)}. 1 - R^2 = SSE/SST = {show(q, 6)}. Then "
        f"{show(q, 6)} x {show(D(ratio.numerator) / D(ratio.denominator), 4)} = {show(prod, 6)}, and "
        f"1 - {show(prod, 6)} = {show(final, 4)}."
    )


def build_linear(orig, key):
    cfg = LINEAR[key]
    xs, ys, n = cfg["xs"], cfg["ys"], cfg["n"]
    per_pt, rows = point_lines(xs, ys, cfg["b0"], cfg["b1"], cfg["ybar"])
    totals, sse, sst = totals_text(rows)
    # SSE / SST totals must match the reference (to 4 dp) and the answer's stated values
    ref = REF_ANS[key]
    assert show(sse, 4) == show(D(str(ref["SSE"])), 4), (key, "SSE", sse, ref["SSE"])
    assert show(sst, 4) == show(D(str(ref["SST"])), 4), (key, "SST", sst, ref["SST"])
    r2 = cfg["r2"]
    assert show(1 - D(show(sse, 4)) / D(show(sst, 4)), 4) == r2, (key, "R2")
    S = [
        step(QT[key]),
        copy.deepcopy(B_LINE), copy.deepcopy(B_SIGMA), copy.deepcopy(B_MEAN),
        orig[0],
        step(sums_text(xs, ys)),
        orig[1],
        step(slope_text(xs, ys, cfg["b1"])),
        orig[2], orig[3],
        step("Intercept idea: the least-squares line always passes through the point (xbar, ybar). So once b1 is known, "
             f"b0 = ybar - b1 x xbar = {cfg['ybar']} - {cfg['b1']} x {cfg['xbar']}."),
        orig[4], orig[5],
    ]
    S += [step(t) for t in per_pt]
    S += [orig[6], step(totals), orig[7]]
    S.append(step(r2_text(show(sse, 4), show(sst, 4), cfg["r2_pct"], r2)))
    S.append(orig[8])
    S.append(step(adj_text(n, show(sse, 4), show(sst, 4), cfg["adj"])))
    S += [orig[9], orig[10], orig[11]]
    S.append(step(cfg["final"]))
    return S


# ---------- theory parts ----------
THEORY = {
    "22-4a": dict(
        basics=[
            step("Basics 1: many predictors. y-hat = b0 + b1 x1 + ... + bk xk. b0 is the value when every x is 0. Each bj "
                 "is the partial effect: y changes by bj when xj goes up by 1 and the other x's stay fixed. Tiny example: "
                 "y-hat = 2 + 3 x1 + 1 x2 with x1 = 2 and x2 = 1 gives 2 + 6 + 1 = 9.",
                 r"$$\hat y=b_0+b_1x_1+\dots+b_kx_k$$"),
            step("Basics 2: why R^2 cannot choose the model alone. R^2 = 1 - SSE/SST. Adding any predictor never lowers "
                 "R^2, even a useless one, because SSE can only stay the same or fall. So we use adjusted R^2 = "
                 "1 - (1 - R^2)(n-1)/(n-k-1), which charges a penalty for each extra predictor k.",
                 r"$$R^2_{adj}=1-(1-R^2)\frac{n-1}{n-k-1}$$"),
            step("Basics 3: the penalty worked out (toy example, not from the paper). n = 10 and R^2 = 0.80. With k = 1: "
                 "1 - 0.20 x 9/8 = 0.775. With k = 2 and the same R^2 = 0.80: 1 - 0.20 x 9/7 = 0.7429. The extra predictor "
                 "cost about 0.03 of adjusted R^2 and added nothing to R^2."),
        ],
        method=("How to write it for 14 marks: definition line: multiple regression models one y as a linear function of k "
                "predictors, y = b0 + b1 x1 + ... + bk xk + e, fitted by least squares. Then 8-12 points: the model and what "
                "each bj means; the least-squares cost; each method (all-in, forward selection, backward elimination, "
                "stepwise, ridge, lasso, elastic net, polynomial) with one line on when to use it; the criteria (adjusted R^2 "
                "formula, AIC or BIC, p-values, cross-validation error). One small example: y-hat = 2 + 3 x1 + x2 gives 9 at "
                "x1 = 2, x2 = 1. One sketch: a flow chart with 'add a predictor' and 'remove a predictor' arrows. One closing "
                "line: choose the model with the highest adjusted R^2 (or lowest AIC or BIC) that keeps only significant "
                "predictors."),
    ),
    "25-4a": dict(
        basics=[
            step("Basics 1: overfitting. A model with many coefficients can bend to fit the noise in the training data. "
                 "Extreme case: with as many coefficients as points, the fit passes through every point (SSE = 0), but it "
                 "predicts new points badly."),
            step("Basics 2: the penalty and lambda. Regularised cost: J = RSS + lambda x penalty. lambda = 0 gives ordinary "
                 "least squares; a bigger lambda pushes the coefficients towards zero. Toy example (simple orthonormal case, "
                 "not from the paper): one coefficient with least squares b = 10; ridge with lambda = 1 gives "
                 "b = 10/(1+1) = 5.",
                 r"$$J=\text{RSS}+\lambda\,\text{penalty}$$"),
            step("Basics 3: the two penalties worked out. L2 (ridge) penalty = sum of bj^2. L1 (lasso) penalty = sum of "
                 "|bj|. Example: b1 = 3 and b2 = -4 give L2 = 9 + 16 = 25 and L1 = 3 + 4 = 7."),
        ],
        method=("How to write it for 7 marks: definition line: regularised regression adds a penalty on the size of the "
                "coefficients to the least-squares cost. Then 5-6 points: why (overfitting, multicollinearity); cost "
                "J = RSS + lambda x penalty; ridge (L2, sum of bj^2, keeps all features); lasso (L1, sum of |bj|, sets some "
                "coefficients exactly to zero); elastic net (both penalties); role of lambda (0 gives least squares, a large "
                "lambda shrinks too much). One small example: ridge with lambda = 1 on b = 10 gives 5. One sketch: coefficient "
                "size against lambda, lasso coefficients reach exactly zero, ridge ones only get close. One closing line: "
                "standardise the features, then choose lambda by cross-validation."),
    ),
    "23-4a": dict(
        basics=[
            step("Basics 1: the model and the residual. y = b0 + b1 x1 + ... + bk xk + e, where e is the error. The fitted "
                 "value is y-hat, and the residual is y - y-hat. Example: y = 8 and y-hat = 6.4 give a residual of 1.6 (the "
                 "line under-predicted by 1.6).",
                 r"$$e_i=y_i-\hat y_i$$"),
            step("Basics 2: least squares means minimise the sum of squared residuals, J = sum of (y - y-hat)^2. Squaring "
                 "stops positive and negative errors cancelling and punishes big misses. Example: residuals +2 and -2 add to 0, "
                 "but their squares add to 4 + 4 = 8."),
            ELIM_EX,
        ],
        method=("How to write it for 14 marks: definition line: linear regression models y as a linear function of the "
                "predictors plus an error, and picks the coefficients that minimise the sum of squared residuals. Then 8-12 "
                "points: the model; cost J = sum (y - y-hat)^2; normal equations and b = (X^T X)^-1 X^T y; one-predictor "
                "formulas b1 = Sxy/Sxx and b0 = ybar - b1 xbar; the five assumptions (linearity, independent errors, constant "
                "variance, normal errors, no multicollinearity); why regularise (overfitting, multicollinearity, more features "
                "than samples); ridge with penalty lambda sum of bj^2; lasso with penalty lambda sum of |bj|; elastic net "
                "mixing both; lambda chosen by cross-validation. One small example: y-hat = 1 + 2x gives 7 at x = 3. One sketch: "
                "scatter of points, the fitted line, and vertical residual lines. One closing line: regularisation accepts a "
                "little bias in return for much lower variance and stable predictions."),
    ),
    "25-4b": dict(
        basics=[
            step("Basics 1: a kernel weight. A kernel K(u) turns distance into weight: K is largest when u = 0 (the point is "
                 "at x0) and smaller further away. The weight of point i is K_i = K((x0 - x_i)/h). Tiny example with the box "
                 "kernel (K(u) = 1/2 if |u| <= 1, else 0): u = 0.5 gives weight 1/2; u = 2 gives weight 0, so that point is "
                 "ignored.",
                 r"$$K_i=K\!\left(\frac{x_0-x_i}{h}\right)$$"),
            step("Basics 2: a weighted average. Multiply each y by its weight, add, then divide by the sum of the weights: "
                 "average = sum(w_i y_i) / sum(w_i). Tiny example: y = 10 with weight 1 and y = 20 with weight 3 give "
                 "(1 x 10 + 3 x 20)/(1 + 3) = 70/4 = 17.5.",
                 r"$$\hat y(x_0)=\frac{\sum_i K_i\,y_i}{\sum_i K_i}$$"),
            step("Basics 3: the bandwidth h. h sets the width of the window through u = (x0 - x_i)/h. A small h means only very "
                 "near points get weight (wiggly curve). A large h means many points get weight (smooth curve). Tiny example: "
                 "x0 = 2 and x_i = 3 give u = 1/h, so h = 2 gives u = 0.5 (inside the window) and h = 0.5 gives u = 2 (outside)."),
        ],
        method=("How to write it for 7 marks: definition line: kernel regression predicts y at x0 as a local weighted average "
                "of nearby y values (non-parametric, no fixed equation). Then 5-6 points: the Nadaraya-Watson formula "
                "y-hat(x0) = sum K_i y_i / sum K_i with K_i = K((x0 - x_i)/h); Gaussian K(u) = e^(-u^2/2)/sqrt(2 pi); "
                "Epanechnikov (3/4)(1 - u^2) for |u| <= 1; uniform 1/2 for |u| <= 1; triangular 1 - |u| for |u| <= 1; the "
                "bandwidth h sets the width and is chosen by cross-validation. One small example (toy, not from the paper): "
                "uniform kernel, x0 = 2, h = 0.5, points x = 1, 2, 3 with y = 10, 20, 30. Only x = 2 has weight (u = 2 and -2 "
                "are outside), so y-hat = 20. One sketch: data points, a bump of width h centred at x0, the points inside it. "
                "One closing line: kernel regression uses all points with smooth weights, while KNN uses a fixed number of "
                "neighbours with equal weight."),
    ),
}


def build_theory(orig, key):
    t = THEORY[key]
    S = [step(QT[key])] + [copy.deepcopy(b) for b in t["basics"]] + list(orig) + [step(t["method"])]
    return S


# ---------- 23-4b: kernel (theory) + second-degree polynomial (numerical) ----------
X23 = [D("1"), D("1.5"), D("2"), D("2.5"), D("3")]
Y23 = [D("1.1"), D("1.3"), D("1.6"), D("2.0"), D("2.7")]
A0, A1, A2 = D("1.28"), D("-0.477143"), D("0.314286")  # display coefficients (exact: 32/25, -167/350, 11/35)


def poly_rows():
    out = []
    for i, (x, y) in enumerate(zip(X23, Y23)):
        pre = "Row by row (x, y, x^2, x^3, x^4, xy, x^2 y). " if i == 0 else ""
        out.append(
            step(pre + f"x = {plain(x)}, y = {plain(y)}: x^2 = {plain(x * x)}; x^3 = {plain(x ** 3)}; "
                       f"x^4 = {plain(x ** 4)}; xy = {plain(x)} x {plain(y)} = {plain(x * y)}; "
                       f"x^2 y = {plain(x * x)} x {plain(y)} = {plain(x * x * y)}.")
        )
    return out


def poly_points():
    out = []
    for x, y in zip(X23, Y23):
        ex = A0 + A1 * x + A2 * x * x
        yh = D(show(ex, 4))
        res = y - yh
        sq = res * res
        out.append(
            step(f"Point x = {plain(x)}: y-hat = {A0} + ({A1}) x {plain(x)} + ({A2}) x {plain(x)}^2 = {plain(ex)}, "
                 f"so y-hat = {show(yh)}. Residual = {plain(y)} - {show(yh)} = {show(res)}; squared = "
                 f"({show(res)})^2 = {show(sq, 6)}.")
        )
    return out, sq


def build_mixed(orig):
    sx = sum(X23)
    sy = sum(Y23)
    sx2 = sum(x * x for x in X23)
    sx3 = sum(x ** 3 for x in X23)
    sx4 = sum(x ** 4 for x in X23)
    sxy = sum(x * y for x, y in zip(X23, Y23))
    sx2y = sum(x * x * y for x, y in zip(X23, Y23))
    # the original text states these sums: check them
    assert (plain(sx), plain(sy), plain(sx2), plain(sx3), plain(sx4), plain(sxy), plain(sx2y)) == (
        "10", "8.7", "22.5", "55", "142.125", "19.35", "47.225"), "23-4b sums drifted"
    # exact fit check: the displayed fit must give SSE to 5 dp near 0.00457
    pts, _ = poly_points()
    ex_sse = sum((y - (A0 + A1 * x + A2 * x * x)) ** 2 for x, y in zip(X23, Y23))
    assert show(ex_sse, 5) == "0.00457", ("SSE", ex_sse)
    sums_line = (
        "Add each column down. Sx = " + " + ".join(plain(x) for x in X23) + f" = {plain(sx)}; Sy = "
        + " + ".join(plain(y) for y in Y23) + f" = {plain(sy)}; Sx^2 = " + " + ".join(plain(x * x) for x in X23)
        + f" = {plain(sx2)}; Sx^3 = " + " + ".join(plain(x ** 3) for x in X23) + f" = {plain(sx3)}; Sx^4 = "
        + " + ".join(plain(x ** 4) for x in X23) + f" = {plain(sx4)}; Sxy = "
        + " + ".join(plain(x * y) for x, y in zip(X23, Y23)) + f" = {plain(sxy)}; Sx^2 y = "
        + " + ".join(plain(x * x * y) for x, y in zip(X23, Y23)) + f" = {plain(sx2y)}."
    )
    origin = step(
        "Where the three equations come from. dS/da0 = 0 gives 5 a0 + Sx a1 + Sx2 a2 = Sy, i.e. 5a0 + 10a1 + 22.5a2 = 8.7. "
        "dS/da1 = 0 (every term multiplied by x) gives Sx a0 + Sx2 a1 + Sx3 a2 = Sxy, i.e. 10a0 + 22.5a1 + 55a2 = 19.35. "
        "dS/da2 = 0 (every term multiplied by x^2) gives Sx2 a0 + Sx3 a1 + Sx4 a2 = Sx2y, i.e. "
        "22.5a0 + 55a1 + 142.125a2 = 47.225."
    )
    elim = step(
        "Eliminate a0. Equation 2 minus 2 x Equation 1: (10 - 10) a0 + (22.5 - 20) a1 + (55 - 45) a2 = 19.35 - 17.4, so "
        "2.5 a1 + 10 a2 = 1.95 (A). Equation 3 minus 4.5 x Equation 1: (22.5 - 22.5) a0 + (55 - 45) a1 + (142.125 - 101.25) "
        "a2 = 47.225 - 39.15, so 10 a1 + 40.875 a2 = 8.075 (B)."
    )
    div = step("Divide (A) by 2.5 to get a1 on its own: a1 = 1.95/2.5 - (10/2.5) a2 = 0.78 - 4 a2.")
    kernel_method = step(
        "How to write the kernel part for 14 marks (this is the first half of the question): definition line: kernel "
        "regression is a local weighted average, non-parametric. Then 8-12 points: the Nadaraya-Watson formula "
        "y-hat(x0) = sum K_i y_i / sum K_i; K_i = K((x0 - x_i)/h); the bandwidth h; the Gaussian, Epanechnikov, uniform and "
        "triangular kernels with formulas; the effect of a small or large h; choosing h by cross-validation; the comparison "
        "with KNN regression. One small example: uniform kernel, x0 = 2, h = 0.5, points x = 1, 2, 3 with y = 10, 20, 30 gives "
        "y-hat = 20. One sketch: the points with a bump of width h at x0. One closing line: a kernel regression is a local "
        "average, so it needs no fixed equation (the full kernel answer is in 25-4b)."
    )
    final = step(
        "Final answer box: kernel regression: y-hat(x0) = sum K_i y_i / sum K_i. Second-degree fit: y-hat = 1.28 - 0.4771x "
        "+ 0.3143x^2 (a0 = 1.28, a1 = -0.4771, a2 = 0.3143). SSE = 0.0046, a very close fit. R^2 is not asked in this question."
    )
    S = [step(QT["23-4b"]), step(
        "Basics 1: a kernel weight. A kernel K(u) turns distance into weight: K is largest when u = 0 (the point is at x0) "
        "and smaller further away. The weight of point i is K_i = K((x0 - x_i)/h). Tiny example with the box kernel "
        "(K(u) = 1/2 if |u| <= 1, else 0): u = 0.5 gives weight 1/2; u = 2 gives weight 0.",
        r"$$\hat y(x_0)=\frac{\sum_i K_i\,y_i}{\sum_i K_i}$$"),
        step(
            "Basics 2: sigma and a sums table. Sigma means add over all points. Fill the table column by column: x, y, then "
            "x^2 = x times x (3^2 = 9), x^3 = x times x times x (3^3 = 27), x^4 = x^2 times x^2 (3^4 = 81), xy = x times y, "
            "x^2 y = x^2 times y. Add each column down. Tiny example: x = 1 and 2 give sum x = 3 and sum x^2 = 1 + 4 = 5.",
            r"$$\sum x^2 = \sum x\cdot x$$"),
        step(ELIM_EX["say"]),
        orig[0], orig[1], kernel_method,
        orig[2], orig[3], orig[4],
    ]
    S += poly_rows()
    S += [orig[5], step(sums_line), orig[6], origin, orig[7], elim, orig[8], div, orig[9], orig[10], orig[11],
          orig[12], orig[13], orig[14]]
    S += pts
    S += [orig[15], final]
    return S


# ---------- reference numbers ----------
def load_ref_answers():
    ref = json.load(open(REF, encoding="utf-8"))
    return ref


REF_ANS = {}


def main():
    global REF_ANS
    if not os.path.exists(BACKUP):
        print("ERROR backup missing:", BACKUP)
        sys.exit(1)
    orig_doc = json.load(open(BACKUP, encoding="utf-8"))
    REF_ANS = load_ref_answers()
    doc = copy.deepcopy(orig_doc)
    before, after = [], []
    for key, entry in doc.items():
        o = orig_doc[key]["solution"]["steps"]
        before.append(len(o))
        if key in LINEAR:
            new = build_linear(o, key)
        elif key == "23-4b":
            new = build_mixed(o)
        elif key in THEORY:
            new = build_theory(o, key)
        else:
            raise SystemExit(f"no builder for {key}")
        # original steps must survive verbatim and in order
        j = 0
        for st in new:
            if j < len(o) and st == o[j]:
                j += 1
        assert j == len(o), f"{key}: an original step was lost or changed"
        entry["solution"]["steps"] = new
        after.append(len(new))

    # answers and checks must be untouched
    same = all(doc[k]["solution"]["answer"] == orig_doc[k]["solution"]["answer"] and
               doc[k].get("check") == orig_doc[k].get("check") for k in doc)
    print("answers unchanged:", same)
    assert same
    with open(TARGET, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"entries: {len(doc)}")
    for k, b, a in zip(doc, before, after):
        print(f"  {k}: steps {b} -> {a}")
    print(f"average steps before {sum(before)/len(before):.2f}, after {sum(after)/len(after):.2f}")


if __name__ == "__main__":
    main()
