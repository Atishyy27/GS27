"""Convert plain-text maths in units/u4/pyq-solutions.json to inline KaTeX ($...$).

  python packs/ME46327/tools/latexify_u4.py            -> rewrites the file in place

Formatting only: every string listed in NEW is replaced whole. Asserted before writing:
  - the path was flagged by find_plain_math (no stray entries);
  - each new string has an even number of single $ and no $$ pairs;
  - the digit sequence (numbers, in order) is identical to the old string;
  - every "check" value and every "answer" string is numerically unchanged;
  - the file keeps its original layout (indent=1, CRLF line endings, UTF-8).

Notation used: y-hat -> \\hat y, ybar/xbar -> \\bar y / \\bar x, b0 -> b_0, sum -> \\sum,
times between operands -> \\times, sqrt(x) -> \\sqrt{x}, lambda -> \\lambda, S_xy -> S_{xy}.
English words stay as words ("sum of squared errors" is kept as English).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
SRC = os.path.join(PACK, "units", "u4", "pyq-solutions.json")

# Same detector as find_plain_math.py (copied, that module runs code on import).
PAT = re.compile(r"\^|_|\bsqrt\b|\b[a-zA-Z]-hat\b|\bhat\b|\bbar\b|\b(?:sum|Sum)\s+(?:of\s+)?[a-z(]|\b[bwxyzv][0-9]\b|\b[xXyYwW][a-z]?[0-9]\^?|\blambda\b|\balpha\b|\bsigma\b|\bmu\b|\bbeta\b|\bchi\b|\|\||<=|>=|!=|\bA\s*T\s*A\b|\btheta\b|\bpi\b")
DIGITS = re.compile(r"\d+(?:\.\d+)?")
SKIP_KEYS = ("check", "topic", "kind", "repeat")

# ---- shared texts (identical in several units) -------------------------------------------
B1 = r"Basics 1: what the line means. $\hat y = b_0 + b_1 x$. $b_0$ (intercept) is the predicted $y$ when $x = 0$, where the line crosses the y-axis. $b_1$ (slope) is how much $y$ goes up when $x$ goes up by 1. Tiny example: $b_0 = 1$ and $b_1 = 2$, so $x = 3$ gives $\hat y = 1 + 2 \times 3 = 7$."
B2 = r"Basics 2: what the $\Sigma$ sign means, and how to fill a sums table. $\Sigma$ means add them all up over the points. Fill the table column by column: copy $x$ and $y$, then square each $x$ ($x^2 = x \times x$, e.g. $3^2 = 9$), then multiply $x$ by $y$ (e.g. $3 \times 7 = 21$). Add each column down. Tiny example: $x = 1$ and $2$ give $\sum x = 3$ and $\sum x^2 = 1 + 4 = 5$."
B3 = r"Basics 3: mean, prediction, error, and the $R^2$ idea. Mean = $\frac{\text{sum}}{n}$. A residual is actual minus predicted, $y - \hat y$. $\text{SSE}$ = sum of squared residuals = the part the line does NOT explain. $\text{SST}$ = sum of $(y - \bar y)^2$ = the total variation in $y$. $R^2 = 1 - \text{SSE}/\text{SST}$ is the share of the variation the line explains (between 0 and 1). Adjusted $R^2$ takes a penalty for each extra predictor, so adding a useless $x$ lowers it."
WHERE_SS = r"$S_{xy}$ and $S_{xx}$ are the corrected sums"
WHERE_SSE = r"$\text{SSE} = \sum (y-\hat y)^2$ (unexplained); $\text{SST} = \sum (y-\bar y)^2$ (total)"
T_R2 = r"Coefficient of determination $R^2$"
SAYS0_SLR = r"Question type: simple linear regression with $R^2$ (one $x$, one $y$, 4 points, 7 marks). How to recognise it: a table of $x$ and $y$, 'find the linear regression line', 'coefficient of determination', 'interpret it'. Method in one line: sums table, then $b_1$ and $b_0$, then $\hat y$ for each $x$, then $\text{SSE}$, $\text{SST}$ and $R^2$."

NEW = {}

# ---- 25-4c -------------------------------------------------------------------------------
NEW.update({
    "25-4c.solution.asks": r"Fit the least-squares line $\hat y = b_0 + b_1 x$ to the 4 points, then find $R^2$ and say what it means.",
    "25-4c.solution.terms[1].d": r"sum of squared errors $(y-\hat y)^2$: the part the line does not explain.",
    "25-4c.solution.terms[2].d": r"total sum of squares $(y-\bar y)^2$: the total variation in $y$.",
    "25-4c.solution.formulas[1].where": WHERE_SS,
    "25-4c.solution.formulas[3].where": WHERE_SSE,
    "25-4c.solution.steps[0].say": SAYS0_SLR,
    "25-4c.solution.steps[1].say": B1,
    "25-4c.solution.steps[2].say": B2,
    "25-4c.solution.steps[3].say": B3,
    "25-4c.solution.steps[4].say": r"Working table: $x$, $y$, $x^2$, $xy$, then the column sums.",
    "25-4c.solution.steps[5].say": r"Column sums, one by one (each term is one row of the table): $\sum x = 1 + 2 + 3 + 4 = 10$; $\sum y = 3 + 4 + 7 + 8 = 22$; $\sum x^2 = 1 + 4 + 9 + 16 = 30$; $\sum xy = 3 + 8 + 21 + 32 = 64$.",
    "25-4c.solution.steps[6].say": r"$n = 4$. $\sum x = 10$, $\sum y = 22$, $\sum x^2 = 30$, $\sum xy = 64$. Means: $\bar x = 10/4 = 2.5$, $\bar y = 22/4 = 5.5$.",
    "25-4c.solution.steps[7].say": r"Top of the slope: $n \times \sum xy = 4 \times 64 = 256$; $\sum x \times \sum y = 10 \times 22 = 220$; top = $256 - 220 = 36$. Bottom: $n \times \sum x^2 = 4 \times 30 = 120$; $(\sum x)^2 = 10^2 = 100$; bottom = $120 - 100 = 20$. So $b_1 = 36/20 = 1.8$.",
    "25-4c.solution.steps[10].say": r"Intercept idea: the least-squares line always passes through the point $(\bar x, \bar y)$. So once $b_1$ is known, $b_0 = \bar y - b_1 \times \bar x = 5.5 - 1.8 \times 2.5$.",
    "25-4c.solution.steps[13].say": r"Point $x = 1$: $\hat y = 1.0 + 1.8 \times 1 = 1.0 + 1.8 = 2.8$, so $\hat y = 2.8$. Residual = $y - \hat y = 3 - 2.8 = 0.2$; squared = $(0.2)^2 = 0.04$. Deviation: $y - \bar y = 3 - 5.5 = -2.5$; squared = $6.25$.",
    "25-4c.solution.steps[14].say": r"Point $x = 2$: $\hat y = 1.0 + 1.8 \times 2 = 1.0 + 3.6 = 4.6$, so $\hat y = 4.6$. Residual = $y - \hat y = 4 - 4.6 = -0.6$; squared = $(-0.6)^2 = 0.36$. Deviation: $y - \bar y = 4 - 5.5 = -1.5$; squared = $2.25$.",
    "25-4c.solution.steps[15].say": r"Point $x = 3$: $\hat y = 1.0 + 1.8 \times 3 = 1.0 + 5.4 = 6.4$, so $\hat y = 6.4$. Residual = $y - \hat y = 7 - 6.4 = 0.6$; squared = $(0.6)^2 = 0.36$. Deviation: $y - \bar y = 7 - 5.5 = 1.5$; squared = $2.25$.",
    "25-4c.solution.steps[16].say": r"Point $x = 4$: $\hat y = 1.0 + 1.8 \times 4 = 1.0 + 7.2 = 8.2$, so $\hat y = 8.2$. Residual = $y - \hat y = 8 - 8.2 = -0.2$; squared = $(-0.2)^2 = 0.04$. Deviation: $y - \bar y = 8 - 5.5 = 2.5$; squared = $6.25$.",
    "25-4c.solution.steps[17].say": r"Second table: fitted $\hat y$, squared error, squared deviation from $\bar y$.",
    "25-4c.solution.steps[18].say": r"Totals over all points. $\sum y = 22$. $\sum \hat y = 2.8 + 4.6 + 6.4 + 8.2 = 22.0$ (this equals $\sum y$, a check). $\text{SSE} = 0.04 + 0.36 + 0.36 + 0.04 = 0.8$. $\text{SST} = 6.25 + 2.25 + 2.25 + 6.25 = 17.0$.",
    "25-4c.solution.steps[19].say": r"$\text{SSE} = \sum (y - \hat y)^2 = 0.04 + 0.36 + 0.36 + 0.04 = 0.8$.  $\text{SST} = \sum (y - \bar y)^2 = 17$.  (Check: $\text{SSR} = \text{SST} - \text{SSE} = 16.2$.)",
    "25-4c.solution.steps[20].say": r"Read it: $\text{SSE} / \text{SST} = 0.8 / 17.0 = 0.047059$, which is the share of the variation the line does NOT explain (rounded: 0.0471). So $R^2 = 1 - 0.0471 = 0.9529$, i.e. the line explains 95.3% of the variation in $y$.",
    "25-4c.solution.steps[22].say": r"Adjusted $R^2$ terms: $n - 1 = 3$, $n - k - 1 = 4 - 1 - 1 = 2$, so $(n-1)/(n-k-1) = 3/2 = 1.5$. $1 - R^2 = \text{SSE}/\text{SST} = 0.047059$. Then $0.047059 \times 1.5 = 0.070589$, and $1 - 0.070589 = 0.9294$.",
    "25-4c.solution.steps[24].say": r"Correlation (cross-check): $r = \sqrt{R^2} = 0.9762$ (sign of slope is positive).",
    "25-4c.solution.steps[25].say": r"(ii) Interpretation: $R^2 = 0.9529$, so 95.3% of the variation in sales is explained by advertising spending. The remaining 4.7% is due to other factors and random error. The fit is very good (adjusted $R^2 = 0.9294$ is close).",
    "25-4c.solution.steps[26].say": r"Final answer box: $\hat y = 1.0 + 1.8x$. $R^2 = 0.9529$, so advertising explains 95.3% of the variation in sales (4.7% is left to other factors and error). Adjusted $R^2 = 0.9294$. Very good fit.",
    "25-4c.solution.answer": r"(i) $\hat y = 1.0 + 1.8x$.  (ii) $R^2 = 0.9529$ (95.3% of the variation in sales is explained by advertising); adjusted $R^2 = 0.9294$; very good fit.",
    "25-4c.solution.assumptions[1]": r"$k = 1$ predictor (advertising). The slope uses sums ($n-1$ and $n$ give the same slope and $R^2$).",
    "25-4c.solution.explain[2]": r"$R^2 = 0.95$: the line leaves only 4.7% of the variation in sales unexplained.",
    "25-4c.solution.examTip": r"Write the table with the sums row first; the slope needs all four sums. Slip: $x^2$ sums to 30, not $10^2$. Keep the second table's $\sum \hat y = 22$ as a check.",
})

# ---- 22-4b -------------------------------------------------------------------------------
NEW.update({
    "22-4b.solution.terms[1].t": T_R2,
    "22-4b.solution.terms[2].t": r"Adjusted $R^2$",
    "22-4b.solution.terms[2].d": r"$R^2$ corrected for the number of predictors, so it does not reward extra terms.",
    "22-4b.solution.formulas[1].where": WHERE_SS,
    "22-4b.solution.formulas[3].where": WHERE_SSE,
    "22-4b.solution.steps[0].say": r"Question type: simple linear regression with $R^2$ and adjusted $R^2$ (one $x$, one $y$, 4 points, 14 marks). How to recognise it: 'find the linear relation connecting $x$ and $y$', 'coefficient of determination', 'adjusted coefficient of determination', 'comment on the goodness of fit'. Method in one line: sums table, then $b_1$ and $b_0$, then $\hat y$ for each $x$, then $\text{SSE}$, $\text{SST}$, $R^2$ and adjusted $R^2$.",
    "22-4b.solution.steps[1].say": B1,
    "22-4b.solution.steps[2].say": B2,
    "22-4b.solution.steps[3].say": B3,
    "22-4b.solution.steps[4].say": r"Working table: $x$, $y$, $x^2$, $xy$, then column sums.",
    "22-4b.solution.steps[5].say": r"Column sums, one by one (each term is one row of the table): $\sum x = 50 + 70 + 100 + 120 = 340$; $\sum y = 12 + 15 + 21 + 25 = 73$; $\sum x^2 = 2500 + 4900 + 10000 + 14400 = 31800$; $\sum xy = 600 + 1050 + 2100 + 3000 = 6750$.",
    "22-4b.solution.steps[7].say": r"Top of the slope: $n \times \sum xy = 4 \times 6750 = 27000$; $\sum x \times \sum y = 340 \times 73 = 24820$; top = $27000 - 24820 = 2180$. Bottom: $n \times \sum x^2 = 4 \times 31800 = 127200$; $(\sum x)^2 = 340^2 = 115600$; bottom = $127200 - 115600 = 11600$. So $b_1 = 2180/11600 = 0.187931$.",
    "22-4b.solution.steps[10].say": r"Intercept idea: the least-squares line always passes through the point $(\bar x, \bar y)$. So once $b_1$ is known, $b_0 = \bar y - b_1 \times \bar x = 18.25 - 0.187931 \times 85$.",
    "22-4b.solution.steps[13].say": r"Point $x = 50$: $\hat y = 2.275862 + 0.187931 \times 50 = 2.275862 + 9.39655 = 11.672412$, so $\hat y = 11.6724$. Residual = $y - \hat y = 12 - 11.6724 = 0.3276$; squared = $(0.3276)^2 = 0.1073$. Deviation: $y - \bar y = 12 - 18.25 = -6.25$; squared = $39.0625$.",
    "22-4b.solution.steps[14].say": r"Point $x = 70$: $\hat y = 2.275862 + 0.187931 \times 70 = 2.275862 + 13.15517 = 15.431032$, so $\hat y = 15.431$. Residual = $y - \hat y = 15 - 15.431 = -0.431$; squared = $(-0.431)^2 = 0.1858$. Deviation: $y - \bar y = 15 - 18.25 = -3.25$; squared = $10.5625$.",
    "22-4b.solution.steps[15].say": r"Point $x = 100$: $\hat y = 2.275862 + 0.187931 \times 100 = 2.275862 + 18.7931 = 21.068962$, so $\hat y = 21.069$. Residual = $y - \hat y = 21 - 21.069 = -0.069$; squared = $(-0.069)^2 = 0.0048$. Deviation: $y - \bar y = 21 - 18.25 = 2.75$; squared = $7.5625$.",
    "22-4b.solution.steps[16].say": r"Point $x = 120$: $\hat y = 2.275862 + 0.187931 \times 120 = 2.275862 + 22.55172 = 24.827582$, so $\hat y = 24.8276$. Residual = $y - \hat y = 25 - 24.8276 = 0.1724$; squared = $(0.1724)^2 = 0.0297$. Deviation: $y - \bar y = 25 - 18.25 = 6.75$; squared = $45.5625$.",
    "22-4b.solution.steps[17].say": r"Second table: $\hat y$, squared error, squared deviation from $\bar y$.",
    "22-4b.solution.steps[18].say": r"Totals over all points. $\sum y = 73$. $\sum \hat y = 11.6724 + 15.431 + 21.069 + 24.8276 = 73.0$ (this equals $\sum y$, a check). $\text{SSE} = 0.1073 + 0.1858 + 0.0048 + 0.0297 = 0.3276$. $\text{SST} = 39.0625 + 10.5625 + 7.5625 + 45.5625 = 102.75$.",
    "22-4b.solution.steps[20].say": r"Read it: $\text{SSE} / \text{SST} = 0.3276 / 102.75 = 0.003188$, which is the share of the variation the line does NOT explain (rounded: 0.0032). So $R^2 = 1 - 0.0032 = 0.9968$, i.e. the line explains 99.7% of the variation in $y$.",
    "22-4b.solution.steps[22].say": r"Adjusted $R^2$ terms: $n - 1 = 3$, $n - k - 1 = 4 - 1 - 1 = 2$, so $(n-1)/(n-k-1) = 3/2 = 1.5$. $1 - R^2 = \text{SSE}/\text{SST} = 0.003188$. Then $0.003188 \times 1.5 = 0.004782$, and $1 - 0.004782 = 0.9952$.",
    "22-4b.solution.steps[24].say": r"Correlation: $r = \sqrt{0.9968} = 0.9984$ (positive, because the slope is positive).",
    "22-4b.solution.steps[25].say": r"Comment: $R^2 = 0.9968$ means $x$ explains 99.7% of the variation in $y$. Adjusted $R^2 = 0.9952$ is almost the same, so the extra predictor count is not a problem. This is a very good linear fit. Note: only 4 points, so the fit is strong in the data given, but a larger sample is needed to be sure.",
    "22-4b.solution.steps[26].say": r"Final answer box: $\hat y = 2.2759 + 0.1879x$ ($b_1 = 545/2900$, $b_0 = 66/29$). $R^2 = 0.9968$: $x$ explains 99.7% of the variation in $y$. Adjusted $R^2 = 0.9952$. Very good linear fit.",
    "22-4b.solution.answer": r"$\hat y = 2.2759 + 0.1879x$.  $R^2 = 0.9968$ (99.7% explained); adjusted $R^2 = 0.9952$; $r = 0.9984$. Very good goodness of fit.",
    "22-4b.solution.explain[1]": r"$R^2$ is the share of variation explained; the residuals (0.33, -0.43, -0.07, 0.17) are small compared with the spread of $y$.",
    "22-4b.solution.explain[2]": r"Adjusted $R^2$ drops only a little because the penalty uses $n - k - 1 = 2$ degrees of freedom.",
    "22-4b.solution.examTip": r"Write $S_{xx}$ and $S_{xy}$ first, then $b_1$, then $b_0$, then the second table. Slip: the $\sum \hat y$ must be 73 (check); squared errors use $y - \hat y$, not $y - \bar y$.",
})

# ---- 24-4b -------------------------------------------------------------------------------
NEW.update({
    "24-4b.solution.terms[1].t": T_R2,
    "24-4b.solution.formulas[1].where": WHERE_SS,
    "24-4b.solution.formulas[3].where": WHERE_SSE,
    "24-4b.solution.steps[0].say": r"Question type: simple linear regression with $R^2$ and adjusted $R^2$ (one $x$, one $y$, 4 points, 14 marks). How to recognise it: 'find the linear relation connecting $x$ and $y$', 'coefficient of determination', 'adjusted coefficient of determination', 'comment on the goodness of fit'. Method in one line: sums table, then $b_1$ and $b_0$, then $\hat y$ for each $x$, then $\text{SSE}$, $\text{SST}$, $R^2$ and adjusted $R^2$.",
    "24-4b.solution.steps[1].say": B1,
    "24-4b.solution.steps[2].say": B2,
    "24-4b.solution.steps[3].say": B3,
    "24-4b.solution.steps[4].say": r"Working table: $x$, $y$, $x^2$, $xy$, then column sums.",
    "24-4b.solution.steps[5].say": r"Column sums, one by one (each term is one row of the table): $\sum x = 2 + 4 + 6 + 8 = 20$; $\sum y = 8 + 6 + 16 + 16 = 46$; $\sum x^2 = 4 + 16 + 36 + 64 = 120$; $\sum xy = 16 + 24 + 96 + 128 = 264$.",
    "24-4b.solution.steps[7].say": r"Top of the slope: $n \times \sum xy = 4 \times 264 = 1056$; $\sum x \times \sum y = 20 \times 46 = 920$; top = $1056 - 920 = 136$. Bottom: $n \times \sum x^2 = 4 \times 120 = 480$; $(\sum x)^2 = 20^2 = 400$; bottom = $480 - 400 = 80$. So $b_1 = 136/80 = 1.7$.",
    "24-4b.solution.steps[10].say": r"Intercept idea: the least-squares line always passes through the point $(\bar x, \bar y)$. So once $b_1$ is known, $b_0 = \bar y - b_1 \times \bar x = 11.5 - 1.7 \times 5$.",
    "24-4b.solution.steps[13].say": r"Point $x = 2$: $\hat y = 3.0 + 1.7 \times 2 = 3.0 + 3.4 = 6.4$, so $\hat y = 6.4$. Residual = $y - \hat y = 8 - 6.4 = 1.6$; squared = $(1.6)^2 = 2.56$. Deviation: $y - \bar y = 8 - 11.5 = -3.5$; squared = $12.25$.",
    "24-4b.solution.steps[14].say": r"Point $x = 4$: $\hat y = 3.0 + 1.7 \times 4 = 3.0 + 6.8 = 9.8$, so $\hat y = 9.8$. Residual = $y - \hat y = 6 - 9.8 = -3.8$; squared = $(-3.8)^2 = 14.44$. Deviation: $y - \bar y = 6 - 11.5 = -5.5$; squared = $30.25$.",
    "24-4b.solution.steps[15].say": r"Point $x = 6$: $\hat y = 3.0 + 1.7 \times 6 = 3.0 + 10.2 = 13.2$, so $\hat y = 13.2$. Residual = $y - \hat y = 16 - 13.2 = 2.8$; squared = $(2.8)^2 = 7.84$. Deviation: $y - \bar y = 16 - 11.5 = 4.5$; squared = $20.25$.",
    "24-4b.solution.steps[16].say": r"Point $x = 8$: $\hat y = 3.0 + 1.7 \times 8 = 3.0 + 13.6 = 16.6$, so $\hat y = 16.6$. Residual = $y - \hat y = 16 - 16.6 = -0.6$; squared = $(-0.6)^2 = 0.36$. Deviation: $y - \bar y = 16 - 11.5 = 4.5$; squared = $20.25$.",
    "24-4b.solution.steps[17].say": r"Second table: $\hat y$, squared error, squared deviation from $\bar y$.",
    "24-4b.solution.steps[18].say": r"Totals over all points. $\sum y = 46$. $\sum \hat y = 6.4 + 9.8 + 13.2 + 16.6 = 46.0$ (this equals $\sum y$, a check). $\text{SSE} = 2.56 + 14.44 + 7.84 + 0.36 = 25.2$. $\text{SST} = 12.25 + 30.25 + 20.25 + 20.25 = 83.0$.",
    "24-4b.solution.steps[20].say": r"Read it: $\text{SSE} / \text{SST} = 25.2 / 83.0 = 0.303614$, which is the share of the variation the line does NOT explain (rounded: 0.3036). So $R^2 = 1 - 0.3036 = 0.6964$, i.e. the line explains 69.6% of the variation in $y$.",
    "24-4b.solution.steps[22].say": r"Adjusted $R^2$ terms: $n - 1 = 3$, $n - k - 1 = 4 - 1 - 1 = 2$, so $(n-1)/(n-k-1) = 3/2 = 1.5$. $1 - R^2 = \text{SSE}/\text{SST} = 0.303614$. Then $0.303614 \times 1.5 = 0.455421$, and $1 - 0.455421 = 0.5446$.",
    "24-4b.solution.steps[24].say": r"Correlation: $r = \sqrt{0.6964} = 0.8345$.",
    "24-4b.solution.steps[25].say": r"Comment: $R^2 = 0.6964$, so $x$ explains 69.6% of the variation in $y$. Adjusted $R^2$ falls to 0.5446 (54.5%) because 4 points with one predictor leave only 2 degrees of freedom. This is a moderate fit: the trend is up, but the residuals are large (for example, $-3.8$ at $x = 4$). A straight line is not reliable for prediction here.",
    "24-4b.solution.steps[26].say": r"Final answer box: $\hat y = 3.0 + 1.7x$. $R^2 = 0.6964$: $x$ explains 69.6% of the variation in $y$. Adjusted $R^2 = 0.5446$. Moderate fit: the trend is up but the line is not reliable for prediction.",
    "24-4b.solution.answer": r"$\hat y = 3.0 + 1.7x$.  $R^2 = 0.6964$ (69.6%); adjusted $R^2 = 0.5446$; $r = 0.8345$. Moderate fit.",
    "24-4b.solution.explain[1]": r"$R^2$ 0.70 versus adjusted 0.54: the gap shows that a 4-point fit is less certain than $R^2$ alone suggests.",
    "24-4b.solution.examTip": r"Keep the $S_{xx}$ and $S_{xy}$ lines in the answer; they are what the examiner checks first. Slip: adjusted $R^2$ uses $(n-1)/(n-k-1) = 3/2$, not $3/4$.",
})

# ---- m26b-3 ------------------------------------------------------------------------------
NEW.update({
    "m26b-3.solution.terms[0].d": r"least-squares straight line $\hat y = b_0 + b_1 x$.",
    "m26b-3.solution.terms[1].t": T_R2,
    "m26b-3.solution.formulas[1].where": WHERE_SS,
    "m26b-3.solution.formulas[3].where": WHERE_SSE,
    "m26b-3.solution.steps[0].say": r"Question type: simple linear regression with $R^2$ (one $x$, one $y$, 5 points, 10 marks). How to recognise it: 'estimate the regression line', 'calculate the coefficient of determination', 'comment on the results'. Method in one line: sums table, then $b_1$ and $b_0$, then $\hat y$ for each $x$, then $\text{SSE}$, $\text{SST}$, $R^2$ and adjusted $R^2$, then a comment on the fit.",
    "m26b-3.solution.steps[1].say": B1,
    "m26b-3.solution.steps[2].say": B2,
    "m26b-3.solution.steps[3].say": B3,
    "m26b-3.solution.steps[4].say": r"Working table: $x$, $y$, $x^2$, $xy$, then column sums.",
    "m26b-3.solution.steps[5].say": r"Column sums, one by one (each term is one row of the table): $\sum x = 1 + 2 + 3 + 4 + 5 = 15$; $\sum y = 3 + 4 + 2 + 4 + 5 = 18$; $\sum x^2 = 1 + 4 + 9 + 16 + 25 = 55$; $\sum xy = 3 + 8 + 6 + 16 + 25 = 58$.",
    "m26b-3.solution.steps[7].say": r"Top of the slope: $n \times \sum xy = 5 \times 58 = 290$; $\sum x \times \sum y = 15 \times 18 = 270$; top = $290 - 270 = 20$. Bottom: $n \times \sum x^2 = 5 \times 55 = 275$; $(\sum x)^2 = 15^2 = 225$; bottom = $275 - 225 = 50$. So $b_1 = 20/50 = 0.4$.",
    "m26b-3.solution.steps[10].say": r"Intercept idea: the least-squares line always passes through the point $(\bar x, \bar y)$. So once $b_1$ is known, $b_0 = \bar y - b_1 \times \bar x = 3.6 - 0.4 \times 3$.",
    "m26b-3.solution.steps[13].say": r"Point $x = 1$: $\hat y = 2.4 + 0.4 \times 1 = 2.4 + 0.4 = 2.8$, so $\hat y = 2.8$. Residual = $y - \hat y = 3 - 2.8 = 0.2$; squared = $(0.2)^2 = 0.04$. Deviation: $y - \bar y = 3 - 3.6 = -0.6$; squared = $0.36$.",
    "m26b-3.solution.steps[14].say": r"Point $x = 2$: $\hat y = 2.4 + 0.4 \times 2 = 2.4 + 0.8 = 3.2$, so $\hat y = 3.2$. Residual = $y - \hat y = 4 - 3.2 = 0.8$; squared = $(0.8)^2 = 0.64$. Deviation: $y - \bar y = 4 - 3.6 = 0.4$; squared = $0.16$.",
    "m26b-3.solution.steps[15].say": r"Point $x = 3$: $\hat y = 2.4 + 0.4 \times 3 = 2.4 + 1.2 = 3.6$, so $\hat y = 3.6$. Residual = $y - \hat y = 2 - 3.6 = -1.6$; squared = $(-1.6)^2 = 2.56$. Deviation: $y - \bar y = 2 - 3.6 = -1.6$; squared = $2.56$.",
    "m26b-3.solution.steps[16].say": r"Point $x = 4$: $\hat y = 2.4 + 0.4 \times 4 = 2.4 + 1.6 = 4$, so $\hat y = 4.0$. Residual = $y - \hat y = 4 - 4.0 = 0.0$; squared = $(0.0)^2 = 0.0$. Deviation: $y - \bar y = 4 - 3.6 = 0.4$; squared = $0.16$.",
    "m26b-3.solution.steps[17].say": r"Point $x = 5$: $\hat y = 2.4 + 0.4 \times 5 = 2.4 + 2 = 4.4$, so $\hat y = 4.4$. Residual = $y - \hat y = 5 - 4.4 = 0.6$; squared = $(0.6)^2 = 0.36$. Deviation: $y - \bar y = 5 - 3.6 = 1.4$; squared = $1.96$.",
    "m26b-3.solution.steps[18].say": r"Second table: $\hat y$, squared error, squared deviation from $\bar y$.",
    "m26b-3.solution.steps[19].say": r"Totals over all points. $\sum y = 18$. $\sum \hat y = 2.8 + 3.2 + 3.6 + 4.0 + 4.4 = 18.0$ (this equals $\sum y$, a check). $\text{SSE} = 0.04 + 0.64 + 2.56 + 0.0 + 0.36 = 3.6$. $\text{SST} = 0.36 + 0.16 + 2.56 + 0.16 + 1.96 = 5.2$.",
    "m26b-3.solution.steps[21].say": r"Read it: $\text{SSE} / \text{SST} = 3.6 / 5.2 = 0.692308$, which is the share of the variation the line does NOT explain (rounded: 0.6923). So $R^2 = 1 - 0.6923 = 0.3077$, i.e. the line explains 30.8% of the variation in $y$.",
    "m26b-3.solution.steps[23].say": r"Adjusted $R^2$ terms: $n - 1 = 4$, $n - k - 1 = 5 - 1 - 1 = 3$, so $(n-1)/(n-k-1) = 4/3 = 1.3333$. $1 - R^2 = \text{SSE}/\text{SST} = 0.692308$. Then $0.692308 \times 1.3333 = 0.923077$, and $1 - 0.923077 = 0.0769$.",
    "m26b-3.solution.steps[25].say": r"Correlation: $r = \sqrt{0.3077} = 0.5547$.",
    "m26b-3.solution.steps[26].say": r"Comment: $R^2 = 0.31$, so $x$ explains only about 31% of the variation in $y$ and 69% is left unexplained. Adjusted $R^2 = 0.077$ is close to zero. The fit is weak: the line $\hat y = 2.4 + 0.4x$ is not a reliable predictor for these data.",
    "m26b-3.solution.steps[27].say": r"Final answer box: $\hat y = 2.4 + 0.4x$. $R^2 = 0.3077$: $x$ explains only about 31% of the variation in $y$, 69% is left unexplained. Adjusted $R^2 = 0.0769$, close to zero. Weak fit.",
    "m26b-3.solution.answer": r"$\hat y = 2.4 + 0.4x$.  $R^2 = 0.3077$ (about 0.31); adjusted $R^2 = 0.0769$; $r = 0.5547$. Weak fit.",
    "m26b-3.solution.explain[2]": r"Adjusted $R^2$ near zero says the single predictor adds almost nothing once the number of points is allowed for.",
    "m26b-3.solution.examTip": r"Write the table and the two sums formulas, then the second table; say 'weak fit' with the number. Slip: adjusted $R^2$ uses $(n-1)/(n-k-1) = 4/3$ here.",
})

# ---- 22-4a -------------------------------------------------------------------------------
NEW.update({
    "22-4a.solution.terms[0].d": r"the $x$ variables $x_1$ to $x_k$ that explain $y$.",
    "22-4a.solution.steps[0].say": r"Question type: theory, multiple regression methods (more than one predictor, 14 marks). How to recognise it: 'Discuss the multiple regression methods in detail', a model with several $x$'s, a choice of which $x$'s to keep. Method in one line: give the model, then each method (all-in, forward, backward, stepwise, regularised, polynomial) with what it does, then how to choose (adjusted $R^2$, AIC or BIC, cross-validation).",
    "22-4a.solution.steps[1].say": r"Basics 1: many predictors. $\hat y = b_0 + b_1 x_1 + \cdots + b_k x_k$. $b_0$ is the value when every $x$ is 0. Each $b_j$ is the partial effect: $y$ changes by $b_j$ when $x_j$ goes up by 1 and the other $x$'s stay fixed. Tiny example: $\hat y = 2 + 3 x_1 + 1 x_2$ with $x_1 = 2$ and $x_2 = 1$ gives $2 + 6 + 1 = 9$.",
    "22-4a.solution.steps[2].say": r"Basics 2: why $R^2$ cannot choose the model alone. $R^2 = 1 - \text{SSE}/\text{SST}$. Adding any predictor never lowers $R^2$, even a useless one, because $\text{SSE}$ can only stay the same or fall. So we use adjusted $R^2 = 1 - (1 - R^2)(n-1)/(n-k-1)$, which charges a penalty for each extra predictor $k$.",
    "22-4a.solution.steps[3].say": r"Basics 3: the penalty worked out (toy example, not from the paper). $n = 10$ and $R^2 = 0.80$. With $k = 1$: $1 - 0.20 \times 9/8 = 0.775$. With $k = 2$ and the same $R^2 = 0.80$: $1 - 0.20 \times 9/7 = 0.7429$. The extra predictor cost about 0.03 of adjusted $R^2$ and added nothing to $R^2$.",
    "22-4a.solution.steps[4].say": r"Model: $y$ is explained by $k$ predictors, $y = b_0 + b_1 x_1 + \cdots + b_k x_k + e$. Each $b_j$ is the partial effect of $x_j$ with the others held fixed.",
    "22-4a.solution.steps[5].say": r"Solution: choose $b$ to minimise the sum of squared errors. In matrix form, $b = (X^T X)^{-1} X^T y$; $X$ has a column of ones for $b_0$.",
    "22-4a.solution.steps[11].say": r"Method 6, polynomial regression: $y = b_0 + b_1 x + b_2 x^2 + \cdots$ is still multiple regression in the features $x$, $x^2$, $x^3$, so the same matrix formula applies.",
    "22-4a.solution.steps[13].say": r"Adjusted $R^2 = 1 - (1 - R^2)(n-1)/(n-k-1)$. Adding a useless predictor raises $R^2$ a little but lowers adjusted $R^2$, so prefer the model with the higher adjusted $R^2$.",
    "22-4a.solution.steps[16].say": r"Summary of the methods: all-in OLS; forward selection; backward elimination; stepwise; ridge, lasso or elastic net; polynomial. Use adjusted $R^2$ and cross-validation to pick the final model.",
    "22-4a.solution.steps[17].say": r"How to write it for 14 marks: definition line: multiple regression models one $y$ as a linear function of $k$ predictors, $y = b_0 + b_1 x_1 + \cdots + b_k x_k + e$, fitted by least squares. Then 8-12 points: the model and what each $b_j$ means; the least-squares cost; each method (all-in, forward selection, backward elimination, stepwise, ridge, lasso, elastic net, polynomial) with one line on when to use it; the criteria (adjusted $R^2$ formula, AIC or BIC, p-values, cross-validation error). One small example: $\hat y = 2 + 3 x_1 + x_2$ gives 9 at $x_1 = 2$, $x_2 = 1$. One sketch: a flow chart with 'add a predictor' and 'remove a predictor' arrows. One closing line: choose the model with the highest adjusted $R^2$ (or lowest AIC or BIC) that keeps only significant predictors.",
    "22-4a.solution.answer": r"Multiple regression $y = b_0 + \sum_j b_j x_j$, solved by $b = (X^T X)^{-1} X^T y$. Methods: all-in OLS, forward selection, backward elimination, stepwise, regularised (ridge, lasso), polynomial. Compare models by adjusted $R^2$, because $R^2$ always rises with more predictors.",
})

# ---- 25-4a -------------------------------------------------------------------------------
NEW.update({
    "25-4a.solution.terms[1].t": r"$\lambda$",
    "25-4a.solution.terms[1].d": r"penalty strength, $\lambda \ge 0$; chosen by cross-validation.",
    "25-4a.solution.formulas[1].where": r"closed form $b = (X^TX + \lambda I)^{-1} X^T y$",
    "25-4a.solution.steps[0].say": r"Question type: theory, regularised regression (ridge, lasso, elastic net, 7 marks). How to recognise it: 'What are the different types of regularized regression and why are they used?' Method in one line: say why (overfitting, many features), give the penalty of each type, then the role of $\lambda$.",
    "25-4a.solution.steps[2].say": r"Basics 2: the penalty and $\lambda$. Regularised cost: $J = \text{RSS} + \lambda \times \text{penalty}$. $\lambda = 0$ gives ordinary least squares; a bigger $\lambda$ pushes the coefficients towards zero. Toy example (simple orthonormal case, not from the paper): one coefficient with least squares $b = 10$; ridge with $\lambda = 1$ gives $b = 10/(1+1) = 5$.",
    "25-4a.solution.steps[3].say": r"Basics 3: the two penalties worked out. L2 (ridge) penalty = $\sum b_j^2$. L1 (lasso) penalty = $\sum |b_j|$. Example: $b_1 = 3$ and $b_2 = -4$ give L2 = $9 + 16 = 25$ and L1 = $3 + 4 = 7$.",
    "25-4a.solution.steps[4].say": r"Why regularise (three reasons): (1) overfitting: with many features the model fits noise and predicts new data badly; (2) multicollinearity: correlated features give large opposite-sign coefficients that are unstable; (3) many features, few samples ($p$ close to or larger than $n$): $X^T X$ is singular and least squares has no unique answer.",
    "25-4a.solution.steps[5].say": r"Idea: add a penalty on the size of the coefficients to the cost. $J = \text{RSS} + \lambda \times \text{penalty}$. $\lambda = 0$ gives ordinary least squares; larger $\lambda$ shrinks the coefficients more.",
    "25-4a.solution.steps[6].say": r"Ridge regression (L2): penalty $\lambda \sum b_j^2$. Ridge shrinks all coefficients towards zero but never makes one exactly zero, so all features stay in the model. Good when many features are correlated.",
    "25-4a.solution.steps[7].say": r"Lasso regression (L1): penalty $\lambda \sum |b_j|$. Lasso shrinks coefficients and sets some exactly to zero, so it selects features and gives a sparse model. With correlated features it tends to keep one and drop the others.",
    "25-4a.solution.steps[8].say": r"Elastic net: penalty = $\lambda_1 \sum |b_j| + \lambda_2 \sum b_j^2$. It keeps the selection of lasso and the grouping of correlated features from ridge.",
    "25-4a.solution.steps[9].say": r"Role of $\lambda$: too small gives overfitting (close to least squares); too large gives underfitting (all coefficients near zero for ridge, all zero for lasso). Choose $\lambda$ by cross-validation.",
    "25-4a.solution.steps[14].say": r"How to write it for 7 marks: definition line: regularised regression adds a penalty on the size of the coefficients to the least-squares cost. Then 5-6 points: why (overfitting, multicollinearity); cost $J = \text{RSS} + \lambda \times \text{penalty}$; ridge (L2, $\sum b_j^2$, keeps all features); lasso (L1, $\sum |b_j|$, sets some coefficients exactly to zero); elastic net (both penalties); role of $\lambda$ ($\lambda = 0$ gives least squares, a large $\lambda$ shrinks too much). One small example: ridge with $\lambda = 1$ on $b = 10$ gives 5. One sketch: coefficient size against $\lambda$, lasso coefficients reach exactly zero, ridge ones only get close. One closing line: standardise the features, then choose $\lambda$ by cross-validation.",
    "25-4a.solution.answer": r"Ridge (L2) shrinks all coefficients and keeps them; lasso (L1) shrinks and sets some to exactly zero (feature selection); elastic net mixes both. They are used to reduce overfitting, handle multicollinearity and many features, and select features. $\lambda$ is chosen by cross-validation.",
    "25-4a.solution.examTip": r"Write the three reasons first, then each penalty with its formula, then the $\lambda$ role and the table. Slip: the ridge penalty is squared ($b^2$), the lasso penalty is absolute ($|b|$); keep them apart.",
    "25-4a.solution.figureHint": r"Sketch in the $(b_1, b_2)$ plane: the ridge constraint is a circle, the lasso constraint is a diamond; the cost ellipses touch the diamond on an axis, which gives a zero coefficient.",
})

# ---- 23-4a -------------------------------------------------------------------------------
NEW.update({
    "23-4a.solution.terms[1].d": r"$e_i = y_i - \hat y_i$, the vertical error for point $i$.",
    "23-4a.solution.formulas[1].where": r"minimise over $b_0, b_1, \ldots$",
    "23-4a.solution.formulas[2].where": r"valid when $X^T X$ is invertible",
    "23-4a.solution.formulas[3].where": r"$S_{xy}$ and $S_{xx}$ are corrected sums",
    "23-4a.solution.formulas[4].where": r"$\lambda \ge 0$ penalty strength",
    "23-4a.solution.steps[1].say": r"Basics 1: the model and the residual. $y = b_0 + b_1 x_1 + \cdots + b_k x_k + e$, where $e$ is the error. The fitted value is $\hat y$, and the residual is $y - \hat y$. Example: $y = 8$ and $\hat y = 6.4$ give a residual of 1.6 (the line under-predicted by 1.6).",
    "23-4a.solution.steps[2].say": r"Basics 2: least squares means minimise the sum of squared residuals, $J = \sum (y - \hat y)^2$. Squaring stops positive and negative errors cancelling and punishes big misses. Example: residuals $+2$ and $-2$ add to 0, but their squares add to $4 + 4 = 8$.",
    "23-4a.solution.steps[4].say": r"Principle of linear regression. Model: $y$ is a linear function of the predictors plus an error, $y = b_0 + b_1 x_1 + \cdots + b_k x_k + e$.",
    "23-4a.solution.steps[5].say": r"Cost: pick $b$ to minimise the sum of squared errors, $J = \sum (y_i - \hat y_i)^2$ with $\hat y_i = b_0 + b_1 x_i$.",
    "23-4a.solution.steps[6].say": r"Solve: set the partial derivatives of $J$ with respect to $b_0$ and $b_1$ to zero. This gives the normal equations; in matrix form $X^T X b = X^T y$, so $b = (X^T X)^{-1} X^T y$.",
    "23-4a.solution.steps[7].say": r"For one predictor the result is $b_1 = S_{xy}/S_{xx}$ and $b_0 = \bar y - b_1 \bar x$. The residuals $e_i = y_i - \hat y_i$ sum to zero.",
    "23-4a.solution.steps[12].say": r"Assumption 5, no multicollinearity: predictors are not strongly correlated, so $X^T X$ is invertible and the coefficients are stable. Check with VIF.",
    "23-4a.solution.steps[14].say": r"Ridge regression (L2): cost = $\text{RSS} + \lambda \sum b_j^2$. Shrinks all coefficients, keeps all features, good for correlated features.",
    "23-4a.solution.steps[15].say": r"Lasso regression (L1): cost = $\text{RSS} + \lambda \sum |b_j|$. Shrinks and sets some coefficients exactly to zero, so it selects features.",
    "23-4a.solution.steps[16].say": r"Elastic net: penalty $\lambda_1 \sum |b_j| + \lambda_2 \sum b_j^2$. Combines selection (L1) with grouping of correlated features (L2).",
    "23-4a.solution.steps[17].say": r"Why they are used: lower variance and better prediction on new data, stable coefficients, and feature selection. $\lambda$ is set by cross-validation: $\lambda = 0$ is plain least squares.",
    "23-4a.solution.steps[18].say": r"How to write it for 14 marks: definition line: linear regression models $y$ as a linear function of the predictors plus an error, and picks the coefficients that minimise the sum of squared residuals. Then 8-12 points: the model; cost $J = \sum (y - \hat y)^2$; normal equations and $b = (X^T X)^{-1} X^T y$; one-predictor formulas $b_1 = S_{xy}/S_{xx}$ and $b_0 = \bar y - b_1 \bar x$; the five assumptions (linearity, independent errors, constant variance, normal errors, no multicollinearity); why regularise (overfitting, multicollinearity, more features than samples); ridge with penalty $\lambda \sum b_j^2$; lasso with penalty $\lambda \sum |b_j|$; elastic net mixing both; $\lambda$ chosen by cross-validation. One small example: $\hat y = 1 + 2x$ gives 7 at $x = 3$. One sketch: scatter of points, the fitted line, and vertical residual lines. One closing line: regularisation accepts a little bias in return for much lower variance and stable predictions.",
    "23-4a.solution.answer": r"Linear regression minimises the sum of squared errors; $b = (X^T X)^{-1} X^T y$; five assumptions: linearity, independence, homoscedasticity, normal errors, no multicollinearity. Regularised types: ridge (L2, shrinks, keeps all), lasso (L1, zeros some, selects features), elastic net (both). Used against overfitting, multicollinearity and too many features.",
    "23-4a.solution.figureHint": r"Sketch: scatter of points with the fitted line and the vertical residual segments $e_i$ drawn between each point and the line.",
})

# ---- 25-4b -------------------------------------------------------------------------------
NEW.update({
    "25-4b.solution.terms[2].d": r"prediction at $x_0$ = weighted mean of the nearby $y$ values.",
    "25-4b.solution.formulas[0].where": r"$u_i = (x_0 - x_i)/h$; the same normalising constant cancels in the ratio",
    "25-4b.solution.steps[1].say": r"Basics 1: a kernel weight. A kernel $K(u)$ turns distance into weight: $K$ is largest when $u = 0$ (the point is at $x_0$) and smaller further away. The weight of point $i$ is $K_i = K((x_0 - x_i)/h)$. Tiny example with the box kernel ($K(u) = 1/2$ if $|u| \le 1$, else 0): $u = 0.5$ gives weight $1/2$; $u = 2$ gives weight 0, so that point is ignored.",
    "25-4b.solution.steps[2].say": r"Basics 2: a weighted average. Multiply each $y$ by its weight, add, then divide by the sum of the weights: average $= \frac{\sum w_i y_i}{\sum w_i}$. Tiny example: $y = 10$ with weight 1 and $y = 20$ with weight 3 give $(1 \times 10 + 3 \times 20)/(1 + 3) = 70/4 = 17.5$.",
    "25-4b.solution.steps[3].say": r"Basics 3: the bandwidth $h$. $h$ sets the width of the window through $u = (x_0 - x_i)/h$. A small $h$ means only very near points get weight (wiggly curve). A large $h$ means many points get weight (smooth curve). Tiny example: $x_0 = 2$ and $x_i = 3$ give $u = 1/h$, so $h = 2$ gives $u = 0.5$ (inside the window) and $h = 0.5$ gives $u = 2$ (outside).",
    "25-4b.solution.steps[4].say": r"Idea: kernel regression is a local weighted average. To predict at $x_0$, take the $y$ values of nearby points and average them, giving more weight to points closer to $x_0$.",
    "25-4b.solution.steps[5].say": r"Nadaraya-Watson formula: $\hat y(x_0) = \frac{\sum K\big((x_0 - x_i)/h\big)\, y_i}{\sum K\big((x_0 - x_i)/h\big)}$.",
    "25-4b.solution.steps[6].say": r"The kernel $K(u)$ is largest at $u = 0$ and smaller further away. Dividing by the sum of the weights makes the prediction a proper average.",
    "25-4b.solution.steps[7].say": r"Gaussian kernel: $K(u) = \frac{1}{\sqrt{2\pi}} e^{-u^2/2}$. Smooth bell shape; every point has some weight.",
    "25-4b.solution.steps[8].say": r"Epanechnikov kernel: $K(u) = \frac{3}{4}(1 - u^2)$ for $|u| \le 1$, zero outside. Parabolic; points beyond $h$ get no weight.",
    "25-4b.solution.steps[9].say": r"Uniform (box) kernel: $K(u) = 1/2$ for $|u| \le 1$, zero outside. Equal weight for all points inside the window: a moving average.",
    "25-4b.solution.steps[10].say": r"Triangular kernel: $K(u) = 1 - |u|$ for $|u| \le 1$, zero outside. Weight falls in a straight line with distance.",
    "25-4b.solution.steps[14].say": r"Sketch: draw the data points, a bump (Gaussian or box) centred at $x_0$ with width $h$, mark the points inside it, and mark the weighted average as $\hat y(x_0)$.",
    "25-4b.solution.steps[15].say": r"How to write it for 7 marks: definition line: kernel regression predicts $y$ at $x_0$ as a local weighted average of nearby $y$ values (non-parametric, no fixed equation). Then 5-6 points: the Nadaraya-Watson formula $\hat y(x_0) = \sum K_i y_i / \sum K_i$ with $K_i = K((x_0 - x_i)/h)$; Gaussian $K(u) = e^{-u^2/2}/\sqrt{2\pi}$; Epanechnikov $\frac{3}{4}(1 - u^2)$ for $|u| \le 1$; uniform $1/2$ for $|u| \le 1$; triangular $1 - |u|$ for $|u| \le 1$; the bandwidth $h$ sets the width and is chosen by cross-validation. One small example (toy, not from the paper): uniform kernel, $x_0 = 2$, $h = 0.5$, points $x = 1, 2, 3$ with $y = 10, 20, 30$. Only $x = 2$ has weight ($u = 2$ and $-2$ are outside), so $\hat y = 20$. One sketch: data points, a bump of width $h$ centred at $x_0$, the points inside it. One closing line: kernel regression uses all points with smooth weights, while KNN uses a fixed number of neighbours with equal weight.",
    "25-4b.solution.answer": r"Kernel regression: $\hat y(x_0) = \sum K\big((x_0 - x_i)/h\big)\, y_i / \sum K\big((x_0 - x_i)/h\big)$, a local weighted average. Kernels: Gaussian (never zero), Epanechnikov (parabolic, zero outside), uniform (equal weights in the window), triangular (linear fall-off). Bandwidth $h$ sets smoothness.",
    "25-4b.solution.figureHint": r"Sketch: scatter points, a bell (or box) centred at $x_0$ with width $h$, and a dot marking the weighted average $\hat y(x_0)$.",
})

# ---- 23-4b -------------------------------------------------------------------------------
NEW.update({
    "23-4b.solution.asks": r"Explain kernel regression (theory first, as the question is ordered), then fit a second-degree polynomial $y = a_0 + a_1 x + a_2 x^2$ to the 5 points by least squares.",
    "23-4b.solution.terms[1].d": r"$y = a_0 + a_1 x + a_2 x^2$, still linear in the unknown $a_0$, $a_1$, $a_2$.",
    "23-4b.solution.formulas[2].where": r"$S_x = \sum x$, $S_{x^2} = \sum x^2$, and so on",
    "23-4b.solution.steps[0].say": r"Question type: mixed, (a) kernel regression (theory) then (b) a second-degree polynomial fitted by least squares (numerical, 14 marks in all). How to recognise it: 'What is kernel regression?' and 'fit a second degree polynomial'. 'Second degree' means a parabola $y = a_0 + a_1 x + a_2 x^2$, so 3 unknowns and 3 equations. Method in one line: explain the kernel average, then write the 3 normal equations from a sums table, solve by elimination, check one equation.",
    "23-4b.solution.steps[1].say": r"Basics 1: a kernel weight. A kernel $K(u)$ turns distance into weight: $K$ is largest when $u = 0$ (the point is at $x_0$) and smaller further away. The weight of point $i$ is $K_i = K((x_0 - x_i)/h)$. Tiny example with the box kernel ($K(u) = 1/2$ if $|u| \le 1$, else 0): $u = 0.5$ gives weight $1/2$; $u = 2$ gives weight 0.",
    "23-4b.solution.steps[2].say": r"Basics 2: $\Sigma$ and a sums table. $\Sigma$ means add over all points. Fill the table column by column: $x$, $y$, then $x^2 = x \times x$ ($3^2 = 9$), $x^3 = x \times x \times x$ ($3^3 = 27$), $x^4 = x^2 \times x^2$ ($3^4 = 81$), $xy = x \times y$, $x^2 y = x^2 \times y$. Add each column down. Tiny example: $x = 1$ and $2$ give $\sum x = 3$ and $\sum x^2 = 1 + 4 = 5$.",
    "23-4b.solution.steps[4].say": r"What is kernel regression: a non-parametric method. To predict at $x_0$, average the $y$ values of nearby points, weighting each by a kernel $K((x_0 - x_i)/h)$ that falls with distance.",
    "23-4b.solution.steps[5].say": r"Nadaraya-Watson: $\hat y(x_0) = \frac{\sum K_i y_i}{\sum K_i}$, with $K_i = K((x_0 - x_i)/h)$. The bandwidth $h$ sets how far the weights reach; no fixed equation is assumed.",
    "23-4b.solution.steps[6].say": r"How to write the kernel part for 14 marks (this is the first half of the question): definition line: kernel regression is a local weighted average, non-parametric. Then 8-12 points: the Nadaraya-Watson formula $\hat y(x_0) = \sum K_i y_i / \sum K_i$; $K_i = K((x_0 - x_i)/h)$; the bandwidth $h$; the Gaussian, Epanechnikov, uniform and triangular kernels with formulas; the effect of a small or large $h$; choosing $h$ by cross-validation; the comparison with KNN regression. One small example: uniform kernel, $x_0 = 2$, $h = 0.5$, points $x = 1, 2, 3$ with $y = 10, 20, 30$ gives $\hat y = 20$. One sketch: the points with a bump of width $h$ at $x_0$. One closing line: a kernel regression is a local average, so it needs no fixed equation (the full kernel answer is in 25-4b).",
    "23-4b.solution.steps[7].say": r"Now the second-degree polynomial fit. Model: $y = a_0 + a_1 x + a_2 x^2$. Minimise $S = \sum (y_i - a_0 - a_1 x_i - a_2 x_i^2)^2$.",
    "23-4b.solution.steps[9].say": r"Working table ($x$, $y$, $x^2$, $x^3$, $x^4$, $xy$, $x^2 y$) and column sums.",
    "23-4b.solution.steps[10].say": r"Row by row ($x$, $y$, $x^2$, $x^3$, $x^4$, $xy$, $x^2 y$). $x = 1$, $y = 1.1$: $x^2 = 1$; $x^3 = 1$; $x^4 = 1$; $xy = 1 \times 1.1 = 1.1$; $x^2 y = 1 \times 1.1 = 1.1$.",
    "23-4b.solution.steps[11].say": r"$x = 1.5$, $y = 1.3$: $x^2 = 2.25$; $x^3 = 3.375$; $x^4 = 5.0625$; $xy = 1.5 \times 1.3 = 1.95$; $x^2 y = 2.25 \times 1.3 = 2.925$.",
    "23-4b.solution.steps[12].say": r"$x = 2$, $y = 1.6$: $x^2 = 4$; $x^3 = 8$; $x^4 = 16$; $xy = 2 \times 1.6 = 3.2$; $x^2 y = 4 \times 1.6 = 6.4$.",
    "23-4b.solution.steps[13].say": r"$x = 2.5$, $y = 2$: $x^2 = 6.25$; $x^3 = 15.625$; $x^4 = 39.0625$; $xy = 2.5 \times 2 = 5$; $x^2 y = 6.25 \times 2 = 12.5$.",
    "23-4b.solution.steps[14].say": r"$x = 3$, $y = 2.7$: $x^2 = 9$; $x^3 = 27$; $x^4 = 81$; $xy = 3 \times 2.7 = 8.1$; $x^2 y = 9 \times 2.7 = 24.3$.",
    "23-4b.solution.steps[16].say": r"Add each column down. $S_x = 1 + 1.5 + 2 + 2.5 + 3 = 10$; $S_y = 1.1 + 1.3 + 1.6 + 2 + 2.7 = 8.7$; $S_{x^2} = 1 + 2.25 + 4 + 6.25 + 9 = 22.5$; $S_{x^3} = 1 + 3.375 + 8 + 15.625 + 27 = 55$; $S_{x^4} = 1 + 5.0625 + 16 + 39.0625 + 81 = 142.125$; $S_{xy} = 1.1 + 1.95 + 3.2 + 5 + 8.1 = 19.35$; $S_{x^2 y} = 1.1 + 2.925 + 6.4 + 12.5 + 24.3 = 47.225$.",
    "23-4b.solution.steps[17].say": r"Sums: $S_x = 10$, $S_y = 8.7$, $S_{x^2} = 22.5$, $S_{x^3} = 55$, $S_{x^4} = 142.125$, $S_{xy} = 19.35$, $S_{x^2 y} = 47.225$.",
    "23-4b.solution.steps[18].say": r"Where the three equations come from. $\frac{\partial S}{\partial a_0} = 0$ gives $5 a_0 + S_x a_1 + S_{x^2} a_2 = S_y$, i.e. $5a_0 + 10a_1 + 22.5a_2 = 8.7$. $\frac{\partial S}{\partial a_1} = 0$ (every term multiplied by $x$) gives $S_x a_0 + S_{x^2} a_1 + S_{x^3} a_2 = S_{xy}$, i.e. $10a_0 + 22.5a_1 + 55a_2 = 19.35$. $\frac{\partial S}{\partial a_2} = 0$ (every term multiplied by $x^2$) gives $S_{x^2} a_0 + S_{x^3} a_1 + S_{x^4} a_2 = S_{x^2 y}$, i.e. $22.5a_0 + 55a_1 + 142.125a_2 = 47.225$.",
    "23-4b.solution.steps[29].say": r"Point $x = 1$: $\hat y = 1.28 + (-0.477143) \times 1 + (0.314286) \times 1^2 = 1.117143$, so $\hat y = 1.1171$. Residual = $1.1 - 1.1171 = -0.0171$; squared = $(-0.0171)^2 = 0.000292$.",
    "23-4b.solution.steps[30].say": r"Point $x = 1.5$: $\hat y = 1.28 + (-0.477143) \times 1.5 + (0.314286) \times 1.5^2 = 1.271429$, so $\hat y = 1.2714$. Residual = $1.3 - 1.2714 = 0.0286$; squared = $(0.0286)^2 = 0.000818$.",
    "23-4b.solution.steps[31].say": r"Point $x = 2$: $\hat y = 1.28 + (-0.477143) \times 2 + (0.314286) \times 2^2 = 1.582858$, so $\hat y = 1.5829$. Residual = $1.6 - 1.5829 = 0.0171$; squared = $(0.0171)^2 = 0.000292$.",
    "23-4b.solution.steps[32].say": r"Point $x = 2.5$: $\hat y = 1.28 + (-0.477143) \times 2.5 + (0.314286) \times 2.5^2 = 2.05143$, so $\hat y = 2.0514$. Residual = $2 - 2.0514 = -0.0514$; squared = $(-0.0514)^2 = 0.002642$.",
    "23-4b.solution.steps[33].say": r"Point $x = 3$: $\hat y = 1.28 + (-0.477143) \times 3 + (0.314286) \times 3^2 = 2.677145$, so $\hat y = 2.6771$. Residual = $2.7 - 2.6771 = 0.0229$; squared = $(0.0229)^2 = 0.000524$.",
    "23-4b.solution.steps[34].say": r"Fitted values and squared errors: $x = 1$: $\hat y = 1.1171$, $\text{error}^2 = 0.0003$; $x = 1.5$: $1.2714$, $0.0008$; $x = 2$: $1.5829$, $0.0003$; $x = 2.5$: $2.0514$, $0.0026$; $x = 3$: $2.6771$, $0.0005$. Sum of squared errors $\text{SSE} = 0.00457$, about $0.0046$: a very close fit.",
    "23-4b.solution.steps[35].say": r"Final answer box: kernel regression: $\hat y(x_0) = \frac{\sum K_i y_i}{\sum K_i}$. Second-degree fit: $\hat y = 1.28 - 0.4771x + 0.3143x^2$ ($a_0 = 1.28$, $a_1 = -0.4771$, $a_2 = 0.3143$). $\text{SSE} = 0.0046$, a very close fit. $R^2$ is not asked in this question.",
    "23-4b.solution.answer": r"Kernel regression is a local weighted average, $\hat y(x_0) = \frac{\sum K_i y_i}{\sum K_i}$. Second-degree fit: $\hat y = 1.28 - 0.4771 x + 0.3143 x^2$ ($a_0 = 1.28$, $a_1 = -0.4771$, $a_2 = 0.3143$); $\text{SSE} = 0.0046$, a very close fit.",
    "23-4b.solution.examTip": r"Write the kernel definition in 3 lines, then the normal equations, then the table, then the solving steps. Slip: $S_{x^2 y}$ is the sum of $x^2 y$ (47.225), not $\sum x y^2$.",
    "23-4b.solution.figureHint": r"Optional sketch: the 5 data points with the fitted parabola $\hat y = 1.28 - 0.4771x + 0.3143x^2$ through them.",
})

# ---- second pass: formulas[].name/where, why, steps, asks, checklist, terms[].t/d -----------
NEW.update({
    "25-4c.solution.formulas[1].name": r"Slope ($S_{xy}$ / $S_{xx}$ form, same value)",
    "25-4c.solution.formulas[2].where": r"$\bar x$ and $\bar y$ are the means; the line passes through $(\bar x, \bar y)$",
    "25-4c.solution.formulas[4].name": r"Adjusted $R^2$",
    "25-4c.solution.why": r"The least-squares line makes the vertical misfits as small as possible in the squared sense. $R^2$ compares what is left over ($\text{SSE}$) with the total spread ($\text{SST}$): if the line explains everything, $\text{SSE} = 0$ and $R^2 = 1$.",
    "25-4c.solution.steps[9].say": r"Same slope by $S_{xy}/S_{xx}$.",
    "25-4c.solution.steps[21].say": r"$R^2$.",
    "25-4c.solution.steps[23].say": r"Adjusted $R^2$ ($n = 4$, $k = 1$).",
    "25-4c.solution.checklist[2]": r"intercept $b_0 = \bar y - b_1 \bar x$ (1.0)",
    "25-4c.solution.checklist[3]": r"line written as $\hat y = 1.0 + 1.8x$",
    "25-4c.solution.checklist[4]": r"$\text{SSE} = 0.8$ and $\text{SST} = 17$ from the second table",
    "25-4c.solution.checklist[5]": r"$R^2 = 1 - \text{SSE}/\text{SST} = 0.9529$",
    "25-4c.solution.checklist[6]": r"adjusted $R^2$ with $n = 4$, $k = 1$ (0.9294)",
    "22-4b.solution.asks": r"Find the straight line connecting $x$ and $y$, then $R^2$ and adjusted $R^2$, and comment on the fit.",
    "22-4b.solution.formulas[1].name": r"Slope ($S_{xy}$ / $S_{xx}$ form, same value)",
    "22-4b.solution.formulas[2].where": r"$\bar x$ and $\bar y$ are the means; the line passes through $(\bar x, \bar y)$",
    "22-4b.solution.formulas[4].name": r"Adjusted $R^2$",
    "22-4b.solution.why": r"Fit the line by least squares, then compare the leftover error $\text{SSE}$ with the total spread $\text{SST}$. $R^2$ close to 1 means the straight line describes the data well.",
    "22-4b.solution.steps[6].say": r"$n = 4$. $\bar x = 340/4 = 85$, $\bar y = 73/4 = 18.25$.",
    "22-4b.solution.steps[8].say": r"Corrected sums ($S_{xy}$ / $S_{xx}$ form).",
    "22-4b.solution.steps[21].say": r"$R^2$.",
    "22-4b.solution.steps[23].say": r"Adjusted $R^2$ ($n = 4$, $k = 1$).",
    "22-4b.solution.checklist[1]": r"$\bar x = 85$, $\bar y = 18.25$",
    "22-4b.solution.checklist[2]": r"$S_{xx} = 2900$ and $S_{xy} = 545$, slope 0.1879 (sums form too)",
    "22-4b.solution.checklist[4]": r"$\hat y$, squared error and squared deviation table; $\text{SSE} = 0.3276$, $\text{SST} = 102.75$",
    "22-4b.solution.checklist[5]": r"$R^2 = 0.9968$; adjusted $R^2 = 0.9952$ with $n = 4$, $k = 1$",
    "24-4b.solution.asks": r"Find the linear relation between $x$ and $y$, then $R^2$ and adjusted $R^2$, and comment on the goodness of fit.",
    "24-4b.solution.formulas[1].name": r"Slope ($S_{xy}$ / $S_{xx}$ form, same value)",
    "24-4b.solution.formulas[2].where": r"$\bar x$ and $\bar y$ are the means; the line passes through $(\bar x, \bar y)$",
    "24-4b.solution.formulas[4].name": r"Adjusted $R^2$",
    "24-4b.solution.why": r"The line is the best straight-line summary by least squares. $R^2$ compares the leftover error $\text{SSE}$ with the total spread $\text{SST}$; the adjusted value also charges for the number of predictors.",
    "24-4b.solution.steps[6].say": r"$n = 4$. $\bar x = 20/4 = 5$, $\bar y = 46/4 = 11.5$.",
    "24-4b.solution.steps[21].say": r"$R^2$.",
    "24-4b.solution.steps[23].say": r"Adjusted $R^2$ ($n = 4$, $k = 1$).",
    "24-4b.solution.checklist[1]": r"$S_{xx} = 20$, $S_{xy} = 34$, slope 1.7 (sums form too)",
    "24-4b.solution.checklist[3]": r"$\hat y$ table with $\text{SSE} = 25.2$ and $\text{SST} = 83$",
    "24-4b.solution.checklist[4]": r"$R^2 = 0.6964$; adjusted $R^2 = 0.5446$",
    "m26b-3.solution.formulas[1].name": r"Slope ($S_{xy}$ / $S_{xx}$ form, same value)",
    "m26b-3.solution.formulas[2].where": r"$\bar x$ and $\bar y$ are the means; the line passes through $(\bar x, \bar y)$",
    "m26b-3.solution.formulas[4].name": r"Adjusted $R^2$",
    "m26b-3.solution.why": r"Least squares gives the best straight line. $R^2$ shows how much of the spread in $y$ the line removes; here most of the spread is noise, so $R^2$ is small.",
    "m26b-3.solution.steps[6].say": r"$n = 5$. $\bar x = 15/5 = 3$, $\bar y = 18/5 = 3.6$.",
    "m26b-3.solution.steps[22].say": r"$R^2$.",
    "m26b-3.solution.steps[24].say": r"Adjusted $R^2$ ($n = 5$, $k = 1$).",
    "m26b-3.solution.checklist[1]": r"$S_{xx} = 10$, $S_{xy} = 4$, slope 0.4 (sums form too)",
    "m26b-3.solution.checklist[3]": r"$\hat y$ table with $\text{SSE} = 3.6$ and $\text{SST} = 5.2$",
    "m26b-3.solution.checklist[4]": r"$R^2 = 0.3077$; adjusted $R^2 = 0.0769$ with $n = 5$, $k = 1$",
    "22-4a.solution.terms[1].t": r"Partial coefficient $b_j$",
    "22-4a.solution.terms[1].d": r"change in $y$ per unit of $x_j$ with the other predictors held fixed.",
    "22-4a.solution.terms[2].t": r"Adjusted $R^2$",
    "22-4a.solution.terms[2].d": r"$R^2$ corrected for the number of predictors $k$; used to compare models.",
    "22-4a.solution.formulas[2].name": r"Adjusted $R^2$",
    "22-4a.solution.steps[7].say": r"Method 2, forward selection: start with no predictors. At each step add the predictor that most improves the fit (largest $R^2$ gain or smallest p-value). Stop when no remaining predictor improves the model significantly.",
    "22-4a.solution.steps[10].say": r"Method 5, regularised regression: ridge (L2), lasso (L1) and elastic net add a penalty on the size of the $b_j$. Ridge keeps all predictors with small coefficients; lasso sets some coefficients exactly to zero, which selects predictors.",
    "22-4a.solution.steps[12].say": r"Comparing models: $R^2$ never falls when a predictor is added, so it cannot choose the model alone.",
    "22-4a.solution.steps[14].say": r"Other checks: AIC or BIC, cross-validation error, and p-values of the $b_j$.",
    "22-4a.solution.steps[15].say": r"Assumptions behind the methods: linear in the $b_j$, independent errors, constant error variance, normal errors for tests, and no strong multicollinearity (check with VIF).",
    "22-4a.solution.explain[2]": r"Adjusted $R^2$ is the honest scoreboard when models have different numbers of predictors.",
    "22-4a.solution.examTip": r"Write the model and the matrix formula first (two lines), then the six methods as a numbered list, then adjusted $R^2$ with its formula. Slip: saying $R^2$ decides the model.",
    "22-4a.solution.checklist[0]": r"model equation with $k$ predictors and the meaning of $b_j$",
    "22-4a.solution.checklist[1]": r"matrix least-squares formula and what $X$ contains",
    "22-4a.solution.checklist[2]": r"each method named with its rule (add, remove, both, penalty, powers of $x$)",
    "22-4a.solution.checklist[3]": r"why $R^2$ alone fails and the adjusted $R^2$ formula",
    "25-4a.solution.checklist[4]": r"the role of $\lambda$ ($0$ = OLS, large = strong shrinkage, cross-validation)",
    "25-4b.solution.terms[0].t": r"Kernel $K(u)$",
    "25-4b.solution.checklist[3]": r"bandwidth $h$: small is wiggly, large is smooth, choose by cross-validation",
    "25-4b.solution.checklist[4]": r"sketch of the kernel around $x_0$",
    "23-4b.solution.checklist[1]": r"model $y = a_0 + a_1 x + a_2 x^2$ and the cost being minimised",
    "23-4b.solution.checklist[4]": r"solved values $a_0 = 1.28$, $a_1 = -0.4771$, $a_2 = 0.3143$ with the check",
    "23-4b.solution.checklist[6]": r"$\hat y$ check at several points and $\text{SSE}$",
})


def walk_hits(o, path, out):
    if isinstance(o, str):
        if path.endswith(".py") or ".check" in path:
            return
        outside = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$]*\$", " ", o)
        outside = re.sub(r"`[^`]*`", " ", outside)
        if PAT.search(outside):
            out.append(path)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk_hits(v, f"{path}[{i}]", out)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP_KEYS:
                continue
            walk_hits(v, f"{path}.{k}", out)


TOKEN = re.compile(r"([A-Za-z0-9_-]+)|\[(\d+)\]")


def parts(path):
    return [int(m.group(2)) if m.group(2) is not None else m.group(1) for m in TOKEN.finditer(path)]


def get_path(root, path):
    cur = root
    for p in parts(path):
        cur = cur[p]
    return cur


def set_path(root, path, value):
    ps = parts(path)
    cur = root
    for p in ps[:-1]:
        cur = cur[p]
    cur[ps[-1]] = value


def main():
    raw = open(SRC, encoding="utf-8", newline="").read()
    data = json.loads(raw)
    before = json.loads(raw)

    hits = []
    for k, v in data.items():
        walk_hits(v, k, hits)
    print(f"flagged before: {len(hits)}")

    # every path must exist and be a string (pass 1 and pass 2 both)
    unknown = [p for p in NEW if not isinstance(get_path(data, p), str)]
    assert not unknown, f"paths not flagged by the checker: {unknown}"

    for p, new in NEW.items():
        old = get_path(data, p)
        assert isinstance(old, str), p
        assert new.count("$") % 2 == 0 and "$$" not in new, f"$ parity: {p}"
        # "squared" in the old text becomes an exponent ^2 in LaTeX: that 2 is notation, not a number.
        # For those strings compare every digit except 2; the 2s are reviewed by hand.
        if "squared" in old:
            ok = [d for d in DIGITS.findall(old) if d != "2"] == [d for d in DIGITS.findall(new) if d != "2"]
        else:
            ok = DIGITS.findall(old) == DIGITS.findall(new)
        assert ok, f"numbers changed: {p}"
        set_path(data, p, new)

    # answer and check values must be numerically unchanged (and check untouched)
    def collect(o, path, bucket):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "check":
                    bucket.append((f"{path}.check", v))
                collect(v, f"{path}.{k}", bucket)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                collect(v, f"{path}[{i}]", bucket)
    cb, ca = [], []
    collect(before, "", cb)
    collect(data, "", ca)
    assert cb == ca, "check fields changed"
    for p in NEW:
        if p.endswith(".answer"):
            old_v, new_v = get_path(before, p), get_path(data, p)
            if "squared" in old_v:
                assert [d for d in DIGITS.findall(old_v) if d != "2"] == [d for d in DIGITS.findall(new_v) if d != "2"], p
            else:
                assert DIGITS.findall(old_v) == DIGITS.findall(new_v), p

    left = []
    for k, v in data.items():
        walk_hits(v, k, left)
    print(f"strings rewritten: {len(NEW)}")
    print(f"flagged after: {len(left)}")
    for p in left:
        print("  still flagged:", p)

    out = json.dumps(data, indent=1, ensure_ascii=False).replace("\n", "\r\n")
    with open(SRC, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print("BUILT", SRC)


if __name__ == "__main__":
    sys.exit(main())
