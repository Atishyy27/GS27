"""One-shot: convert plain-text maths in units/u5/pyq-solutions.json to inline KaTeX ($...$).

Only the string fields listed in EDITS change. Each (old, new) pair must match exactly once
(or already be applied). Asserts afterwards: same numbers in every string, even $ count,
check/repeat/topic/kind untouched.

  PYTHONIOENCODING=utf-8 python packs/ME46327/tools/latexify_u5.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
PATH = os.path.join(PACK, "units", "u5", "pyq-solutions.json")
SKIP = ("check", "repeat", "topic", "kind")
NUM = re.compile(r"\d+(?:\.\d+)?")

EDITS = {
    # ---- 22-5a (KNN theory) ----
    "22-5a.solution.formulas[0].where": [
        (r"x, y = two points; n = number of features", r"$x, y$ = two points; $n$ = number of features"),
    ],
    "22-5a.solution.formulas[2].where": [
        (r"y_j = class of the j-th nearest neighbour", r"$y_j$ = class of the $j$-th nearest neighbour"),
    ],
    "22-5a.solution.steps[2].say": [
        (r"Example: A = (1, 2) and B = (4, 6).", r"Example: $A = (1, 2)$ and $B = (4, 6)$."),
        (r"The differences are 4 - 1 = 3 and 6 - 2 = 4.", r"The differences are $4 - 1 = 3$ and $6 - 2 = 4$."),
        (r"Euclidean distance = sqrt(3^2 + 4^2) = sqrt(9 + 16) = sqrt(25) = 5.",
         r"Euclidean distance = $\sqrt{3^2 + 4^2} = \sqrt{9 + 16} = \sqrt{25} = 5$."),
    ],
    "22-5a.solution.steps[3].say": [
        (r"Example: K = 5 with", r"Example: $K = 5$ with"),
    ],
    "22-5a.solution.steps[8].say": [
        (r"new point (3, 7), training point (7, 7).", r"new point $(3, 7)$, training point $(7, 7)$."),
        (r"differences 3 - 7 = -4 and 7 - 7 = 0;", r"differences $3 - 7 = -4$ and $7 - 7 = 0$;"),
        (r"sum of squares 16 + 0 = 16;", r"sum of squares $16 + 0 = 16$;"),
        (r"Manhattan: |3 - 7| + |7 - 7| = 4 + 0 = 4.", r"Manhattan: $|3 - 7| + |7 - 7| = 4 + 0 = 4$."),
    ],
    "22-5a.solution.steps[10].say": [
        (r"With K = 2,", r"With $K = 2$,"),
    ],
    "22-5a.solution.steps[12].say": [
        (r"Count Good = 2 and Bad = 1.", r"Count $\text{Good} = 2$ and $\text{Bad} = 1$."),
    ],
    "22-5a.solution.steps[13].say": [
        (r"A common start is K near sqrt(n), where n = number of training points.",
         r"A common start is $K \approx \sqrt{n}$, where $n$ = number of training points."),
    ],
    "22-5a.solution.steps[14].say": [
        (r"with K = 4 and two", r"with $K = 4$ and two"),
        (r"With K = 3, one class", r"With $K = 3$, one class"),
    ],
    "22-5a.solution.steps[16].say": [
        (r"(K = 1)", r"($K = 1$)"),
    ],
    "22-5a.solution.steps[18].say": [
        (r"Example: K = 3 with", r"Example: $K = 3$ with"),
    ],
    "22-5a.solution.steps[21].say": [
        (r"by 1 / distance.", r"by $\frac{1}{\text{distance}}$."),
    ],
    "22-5a.solution.steps[22].say": [
        (r"choice of K (odd, near sqrt(n), cross-validation)", r"choice of $K$ (odd, near $\sqrt{n}$, cross-validation)"),
        (r"One small example: K = 3 with", r"One small example: $K = 3$ with"),
    ],
    "22-5a.solution.checklist[3]": [
        (r"near sqrt(n), cross-validation", r"near $\sqrt{n}$, cross-validation"),
    ],
    "22-5a.solution.explain[2]": [
        (r"K = 1 is jagged", r"$K = 1$ is jagged"),
    ],
    "22-5a.solution.figureHint": [
        (r"K = 3 nearest points", r"$K = 3$ nearest points"),
    ],
    # ---- 24-5a (KNN numbers) ----
    "24-5a.solution.asks": [
        (r"(X1 = 3, X2 = 7) with KNN, K = 3,", r"($X_1 = 3$, $X_2 = 7$) with KNN, $K = 3$,"),
    ],
    "24-5a.solution.terms[0].d": [
        (r"(K = 3 here)", r"($K = 3$ here)"),
    ],
    "24-5a.solution.given[0]": [
        (r"(7, 7) Bad; (7, 4) Bad; (3, 4) Good; (1, 4) Good",
         r"$(7, 7)$ Bad; $(7, 4)$ Bad; $(3, 4)$ Good; $(1, 4)$ Good"),
    ],
    "24-5a.solution.given[1]": [
        (r"x = (3, 7), K = 3", r"$x = (3, 7)$, $K = 3$"),
    ],
    "24-5a.solution.find[0]": [
        (r"from x to", r"from $x$ to"),
    ],
    "24-5a.solution.formulas[0].where": [
        (r"(x1, x2) = test point; (a, b) = training point; d = distance",
         r"$(x_1, x_2)$ = test point; $(a, b)$ = training point; $d$ = distance"),
    ],
    "24-5a.solution.steps[0].say": [
        (r"(test point (3, 7), K = 3)", r"(test point $(3, 7)$, $K = 3$)"),
        (r"'Use K = 3'", r"'Use $K = 3$'"),
    ],
    "24-5a.solution.steps[1].say": [
        (r"each training point is (x1, x2, label).", r"each training point is $(x_1, x_2, \text{label})$."),
        (r"The new point (3, 7) has", r"The new point $(3, 7)$ has"),
    ],
    "24-5a.solution.steps[2].say": [
        (r"distance between (0, 0) and (3, 4) = sqrt(3^2 + 4^2) = sqrt(9 + 16) = sqrt(25) = 5.",
         r"distance between $(0, 0)$ and $(3, 4)$ = $\sqrt{3^2 + 4^2} = \sqrt{9 + 16} = \sqrt{25} = 5$."),
    ],
    "24-5a.solution.steps[3].say": [
        (r"vote with K = 3.", r"vote with $K = 3$."),
    ],
    "24-5a.solution.steps[4].say": [
        (r"Test point x = (3, 7); K = 3;", r"Test point $x = (3, 7)$; $K = 3$;"),
    ],
    "24-5a.solution.steps[5].say": [
        (r"training point (a, b): take the differences 3 - a and 7 - b, square each, add the squares to get d^2, then take the square root to get d.",
         r"training point $(a, b)$: take the differences $3 - a$ and $7 - b$, square each, add the squares to get $d^2$, then take the square root to get $d$."),
    ],
    "24-5a.solution.steps[6].say": [
        (r"Point (7, 7), class Bad.", r"Point $(7, 7)$, class Bad."),
    ],
    "24-5a.solution.steps[7].say": [
        (r"Point (7, 7): differences 3 - 7 = -4 and 7 - 7 = 0.", r"Point $(7, 7)$: differences $3 - 7 = -4$ and $7 - 7 = 0$."),
        (r"Sum 16, so d = 4.", r"Sum 16, so $d = 4$."),
    ],
    "24-5a.solution.steps[8].say": [
        (r"Point (7, 4), class Bad.", r"Point $(7, 4)$, class Bad."),
    ],
    "24-5a.solution.steps[9].say": [
        (r"Point (7, 4): differences 3 - 7 = -4 and 7 - 4 = 3.", r"Point $(7, 4)$: differences $3 - 7 = -4$ and $7 - 4 = 3$."),
        (r"Sum 25, so d = 5.", r"Sum 25, so $d = 5$."),
    ],
    "24-5a.solution.steps[10].say": [
        (r"Point (3, 4), class Good.", r"Point $(3, 4)$, class Good."),
    ],
    "24-5a.solution.steps[11].say": [
        (r"Point (3, 4): differences 3 - 3 = 0 and 7 - 4 = 3.", r"Point $(3, 4)$: differences $3 - 3 = 0$ and $7 - 4 = 3$."),
        (r"Sum 9, so d = 3.", r"Sum 9, so $d = 3$."),
    ],
    "24-5a.solution.steps[12].say": [
        (r"Point (1, 4), class Good.", r"Point $(1, 4)$, class Good."),
    ],
    "24-5a.solution.steps[13].say": [
        (r"Point (1, 4): differences 3 - 1 = 2 and 7 - 4 = 3.", r"Point $(1, 4)$: differences $3 - 1 = 2$ and $7 - 4 = 3$."),
        (r"Sum 13, so d = sqrt(13). Check: 3.6^2 = 12.96 is a bit low and 3.61^2 = 13.03 is a bit high, so d = 3.6056.",
         r"Sum 13, so $d = \sqrt{13}$. Check: $3.6^2 = 12.96$ is a bit low and $3.61^2 = 13.03$ is a bit high, so $d = 3.6056$."),
    ],
    "24-5a.solution.steps[14].say": [
        (r"since K = 3).", r"since $K = 3$)."),
    ],
    "24-5a.solution.steps[16].say": [
        (r"(3, 4) Good, (1, 4) Good and (7, 7) Bad.", r"$(3, 4)$ Good, $(1, 4)$ Good and $(7, 7)$ Bad."),
    ],
    "24-5a.solution.steps[17].say": [
        (r"(3, 4) Good gives Good 1; (1, 4) Good gives Good 2; (7, 7) Bad gives Bad 1.",
         r"$(3, 4)$ Good gives Good 1; $(1, 4)$ Good gives Good 2; $(7, 7)$ Bad gives Bad 1."),
    ],
    "24-5a.solution.steps[18].say": [
        (r"Good = 2, Bad = 1.", r"$\text{Good} = 2$, $\text{Bad} = 1$."),
    ],
    "24-5a.solution.steps[21].say": [
        (r"(X1 = 3, X2 = 7)", r"($X_1 = 3$, $X_2 = 7$)"),
        (r"out of K = 3)", r"out of $K = 3$)"),
    ],
    "24-5a.solution.steps[24].say": [
        (r"Euclidean d = sqrt(sum (xi - yi)^2); Manhattan d = sum |xi - yi|.",
         r"Euclidean $d = \sqrt{\sum (x_i - y_i)^2}$; Manhattan $d = \sum |x_i - y_i|$."),
    ],
    "24-5a.solution.steps[25].say": [
        (r"a start near sqrt(n) (here n = 4, sqrt(4) = 2, so K = 3 is the odd choice used)",
         r"a start near $\sqrt{n}$ (here $n = 4$, $\sqrt{4} = 2$, so $K = 3$ is the odd choice used)"),
    ],
    "24-5a.solution.steps[27].say": [
        (r"start near sqrt(n);", r"start near $\sqrt{n}$;"),
        (r"where K = 3 gives", r"where $K = 3$ gives"),
    ],
    "24-5a.solution.answer": [
        (r"Distances: (3,4) = 3, (1,4) = 3.6056, (7,7) = 4, (7,4) = 5.",
         r"Distances: $(3,4) = 3$, $(1,4) = 3.6056$, $(7,7) = 4$, $(7,4) = 5$."),
    ],
    "24-5a.solution.assumptions[1]": [
        (r"with K = 3.", r"with $K = 3$."),
    ],
    "24-5a.solution.figureHint": [
        (r"the test point (3,7).", r"the test point $(3,7)$."),
    ],
    # ---- 23-5a (confusion matrix, ROC) ----
    "23-5a.solution.steps[2].say": [
        (r"TP = positive predicted positive", r"$TP$ = positive predicted positive"),
        (r"TN = negative predicted negative", r"$TN$ = negative predicted negative"),
        (r"FP = negative predicted positive", r"$FP$ = negative predicted positive"),
        (r"FN = positive predicted negative", r"$FN$ = positive predicted negative"),
    ],
    "23-5a.solution.steps[7].say": [
        (r"Total N = TP + TN + FP + FN;", r"Total $N = TP + TN + FP + FN$;"),
    ],
    "23-5a.solution.steps[8].say": [
        (r"Accuracy = (TP + TN) / N:", r"$\text{Accuracy} = \frac{TP + TN}{N}$:"),
    ],
    "23-5a.solution.steps[10].say": [
        (r"Precision = TP / (TP + FP):", r"$\text{Precision} = \frac{TP}{TP + FP}$:"),
    ],
    "23-5a.solution.steps[11].say": [
        (r"Recall (sensitivity, TPR) = TP / (TP + FN):", r"Recall (sensitivity, $TPR$) = $\frac{TP}{TP + FN}$:"),
    ],
    "23-5a.solution.steps[12].say": [
        (r"Specificity (TNR) = TN / (TN + FP):", r"Specificity ($TNR$) = $\frac{TN}{TN + FP}$:"),
    ],
    "23-5a.solution.steps[16].say": [
        (r"Example with TP = 4, FN = 1, FP = 2, TN = 3: TPR = 4 / (4 + 1) = 0.8; FPR = 2 / (2 + 3) = 0.4.",
         r"Example with $TP = 4$, $FN = 1$, $FP = 2$, $TN = 3$: $TPR = \frac{4}{4 + 1} = 0.8$; $FPR = \frac{2}{2 + 3} = 0.4$."),
    ],
    "23-5a.solution.steps[17].say": [
        (r"It starts at (0, 0) and ends at (1, 1).", r"It starts at $(0, 0)$ and ends at $(1, 1)$."),
    ],
    "23-5a.solution.steps[18].say": [
        (r"from (0,0) to (1,1)", r"from $(0,0)$ to $(1,1)$"),
        (r"corner (0, 1) is perfect", r"corner $(0, 1)$ is perfect"),
    ],
    "23-5a.solution.steps[20].say": [
        (r"TP = 4, FN = 1, FP = 2, TN = 3. Accuracy = 7/10 = 0.7; precision = 4/6 = 0.6667; recall = 4/5 = 0.8.",
         r"$TP = 4$, $FN = 1$, $FP = 2$, $TN = 3$. Accuracy = $\frac{7}{10} = 0.7$; precision = $\frac{4}{6} = 0.6667$; recall = $\frac{4}{5} = 0.8$."),
    ],
    "23-5a.solution.steps[21].say": [
        (r"TP = 4, FN = 1, FP = 2, TN = 3, N = 10.", r"$TP = 4$, $FN = 1$, $FP = 2$, $TN = 3$, $N = 10$."),
    ],
    "23-5a.solution.steps[22].say": [
        (r"Accuracy = (TP + TN) / N = (4 + 3) / 10 = 7 / 10 = 0.7.",
         r"$\text{Accuracy} = \frac{TP + TN}{N} = \frac{4 + 3}{10} = \frac{7}{10} = 0.7$."),
    ],
    "23-5a.solution.steps[23].say": [
        (r"Precision = TP / (TP + FP) = 4 / (4 + 2) = 4 / 6 = 2 / 3 = 0.6667.",
         r"$\text{Precision} = \frac{TP}{TP + FP} = \frac{4}{4 + 2} = \frac{4}{6} = \frac{2}{3} = 0.6667$."),
    ],
    "23-5a.solution.steps[24].say": [
        (r"Recall = TP / (TP + FN) = 4 / (4 + 1) = 4 / 5 = 0.8.",
         r"$\text{Recall} = \frac{TP}{TP + FN} = \frac{4}{4 + 1} = \frac{4}{5} = 0.8$."),
    ],
    "23-5a.solution.steps[25].say": [
        (r"Specificity = TN / (TN + FP) = 3 / (3 + 2) = 3 / 5 = 0.6.",
         r"$\text{Specificity} = \frac{TN}{TN + FP} = \frac{3}{3 + 2} = \frac{3}{5} = 0.6$."),
    ],
    "23-5a.solution.steps[26].say": [
        (r"F1 = 2TP / (2TP + FP + FN) = 8 / (8 + 2 + 1) = 8 / 11 = 0.7273.",
         r"$F_1 = \frac{2TP}{2TP + FP + FN} = \frac{8}{8 + 2 + 1} = \frac{8}{11} = 0.7273$."),
    ],
    "23-5a.solution.answer": [
        (r"Confusion matrix [TP FN; FP TN]. Accuracy = (TP+TN)/N, Precision = TP/(TP+FP), Recall = TP/(TP+FN), Specificity = TN/(TN+FP), F1 = 2PR/(P+R).",
         r"Confusion matrix $\begin{bmatrix} TP & FN \\ FP & TN \end{bmatrix}$. Accuracy $= \frac{TP+TN}{N}$, Precision $= \frac{TP}{TP+FP}$, Recall $= \frac{TP}{TP+FN}$, Specificity $= \frac{TN}{TN+FP}$, F1 $= \frac{2PR}{P+R}$."),
    ],
    # ---- 25-5a (Cat/Dog matrix) ----
    "25-5a.solution.formulas[0].where": [
        (r"TP, TN, FP, FN = counts", r"$TP, TN, FP, FN$ = counts"),
    ],
    "25-5a.solution.steps[1].say": [
        (r"TP = actual Cat, predicted Cat.", r"$TP$ = actual Cat, predicted Cat."),
        (r"TN = actual Dog, predicted Dog.", r"$TN$ = actual Dog, predicted Dog."),
        (r"FP = actual Dog, predicted Cat (false alarm).", r"$FP$ = actual Dog, predicted Cat (false alarm)."),
        (r"FN = actual Cat, predicted Dog (missed cat).", r"$FN$ = actual Cat, predicted Dog (missed cat)."),
    ],
    "25-5a.solution.steps[3].say": [
        (r"7 correct out of 10 = 7/10 = 0.7.", r"7 correct out of 10 = $\frac{7}{10} = 0.7$."),
    ],
    "25-5a.solution.steps[5].say": [
        (r"(Cat, Cat) = TP; (Dog, Dog) = TN; (Dog, Cat) = FP; (Cat, Dog) = FN.",
         r"$(\text{Cat}, \text{Cat}) = TP$; $(\text{Dog}, \text{Dog}) = TN$; $(\text{Dog}, \text{Cat}) = FP$; $(\text{Cat}, \text{Dog}) = FN$."),
    ],
    "25-5a.solution.steps[6].say": [
        (r"1 Dog/Cat = FP; 2 Dog/Dog = TN; 3 Cat/Cat = TP; 4 Dog/Dog = TN; 5 Cat/Dog = FN; 6 Cat/Cat = TP; 7 Cat/Cat = TP; 8 Dog/Dog = TN; 9 Dog/Cat = FP; 10 Cat/Cat = TP.",
         r"1 $\text{Dog/Cat} = FP$; 2 $\text{Dog/Dog} = TN$; 3 $\text{Cat/Cat} = TP$; 4 $\text{Dog/Dog} = TN$; 5 $\text{Cat/Dog} = FN$; 6 $\text{Cat/Cat} = TP$; 7 $\text{Cat/Cat} = TP$; 8 $\text{Dog/Dog} = TN$; 9 $\text{Dog/Cat} = FP$; 10 $\text{Cat/Cat} = TP$."),
    ],
    "25-5a.solution.steps[7].say": [
        (r"1 (Dog, Cat) = FP; 2 (Dog, Dog) = TN; 3 (Cat, Cat) = TP; 4 (Dog, Dog) = TN; 5 (Cat, Dog) = FN.",
         r"1 $(\text{Dog}, \text{Cat}) = FP$; 2 $(\text{Dog}, \text{Dog}) = TN$; 3 $(\text{Cat}, \text{Cat}) = TP$; 4 $(\text{Dog}, \text{Dog}) = TN$; 5 $(\text{Cat}, \text{Dog}) = FN$."),
    ],
    "25-5a.solution.steps[8].say": [
        (r"6 (Cat, Cat) = TP; 7 (Cat, Cat) = TP; 8 (Dog, Dog) = TN; 9 (Dog, Cat) = FP; 10 (Cat, Cat) = TP.",
         r"6 $(\text{Cat}, \text{Cat}) = TP$; 7 $(\text{Cat}, \text{Cat}) = TP$; 8 $(\text{Dog}, \text{Dog}) = TN$; 9 $(\text{Dog}, \text{Cat}) = FP$; 10 $(\text{Cat}, \text{Cat}) = TP$."),
    ],
    "25-5a.solution.steps[9].say": [
        (r"Count: TP = 4 (samples 3, 6, 7, 10); FN = 1 (sample 5); FP = 2 (samples 1, 9); TN = 3 (samples 2, 4, 8). Total 4 + 1 + 2 + 3 = 10.",
         r"Count: $TP = 4$ (samples 3, 6, 7, 10); $FN = 1$ (sample 5); $FP = 2$ (samples 1, 9); $TN = 3$ (samples 2, 4, 8). Total $4 + 1 + 2 + 3 = 10$."),
    ],
    "25-5a.solution.steps[10].say": [
        (r"Tally: TP = 4 (samples 3, 6, 7, 10); FN = 1 (sample 5); FP = 2 (samples 1, 9); TN = 3 (samples 2, 4, 8). Check: 4 + 1 + 2 + 3 = 10 samples.",
         r"Tally: $TP = 4$ (samples 3, 6, 7, 10); $FN = 1$ (sample 5); $FP = 2$ (samples 1, 9); $TN = 3$ (samples 2, 4, 8). Check: $4 + 1 + 2 + 3 = 10$ samples."),
    ],
    "25-5a.solution.steps[12].say": [
        (r"Check: actual Cat row 4 + 1 = 5; actual Dog row 2 + 3 = 5; 5 + 5 = 10.",
         r"Check: actual Cat row $4 + 1 = 5$; actual Dog row $2 + 3 = 5$; $5 + 5 = 10$."),
    ],
    "25-5a.solution.steps[13].say": [
        (r"Accuracy = (TP + TN) / N = (4 + 3) / 10 = 0.7.",
         r"$\text{Accuracy} = \frac{TP + TN}{N} = \frac{4 + 3}{10} = 0.7$."),
    ],
    "25-5a.solution.steps[14].say": [
        (r"Correct answers = TP + TN = 4 + 3 = 7 out of 10, so accuracy = 7 / 10 = 0.7.",
         r"Correct answers = $TP + TN = 4 + 3 = 7$ out of 10, so accuracy = $\frac{7}{10} = 0.7$."),
    ],
    "25-5a.solution.steps[15].say": [
        (r"Precision = TP / (TP + FP) = 4 / (4 + 2) = 4 / 6 = 0.6667.",
         r"$\text{Precision} = \frac{TP}{TP + FP} = \frac{4}{4 + 2} = \frac{4}{6} = 0.6667$."),
    ],
    "25-5a.solution.steps[16].say": [
        (r"Predicted Cat total = TP + FP = 4 + 2 = 6. Precision = 4 / 6 = 2 / 3 = 0.6667.",
         r"Predicted Cat total = $TP + FP = 4 + 2 = 6$. Precision = $\frac{4}{6} = \frac{2}{3} = 0.6667$."),
    ],
    "25-5a.solution.steps[17].say": [
        (r"Recall = TPR = TP / (TP + FN) = 4 / (4 + 1) = 4 / 5 = 0.8.",
         r"$\text{Recall} = TPR = \frac{TP}{TP + FN} = \frac{4}{4 + 1} = \frac{4}{5} = 0.8$."),
    ],
    "25-5a.solution.steps[18].say": [
        (r"Actual Cat total = TP + FN = 4 + 1 = 5. Recall = 4 / 5 = 0.8.",
         r"Actual Cat total = $TP + FN = 4 + 1 = 5$. Recall = $\frac{4}{5} = 0.8$."),
    ],
    "25-5a.solution.steps[19].say": [
        (r"Specificity = TN / (TN + FP) = 3 / (3 + 2) = 3 / 5 = 0.6.",
         r"$\text{Specificity} = \frac{TN}{TN + FP} = \frac{3}{3 + 2} = \frac{3}{5} = 0.6$."),
    ],
    "25-5a.solution.steps[20].say": [
        (r"Actual Dog total = TN + FP = 3 + 2 = 5. Specificity = 3 / 5 = 0.6.",
         r"Actual Dog total = $TN + FP = 3 + 2 = 5$. Specificity = $\frac{3}{5} = 0.6$."),
    ],
    "25-5a.solution.steps[21].say": [
        (r"F1 = 2TP / (2TP + FP + FN) = 8 / (8 + 2 + 1) = 8 / 11 = 0.7273. Same as 2PR/(P+R) = 2(0.6667)(0.8)/(0.6667+0.8) = 0.7273.",
         r"$F_1 = \frac{2TP}{2TP + FP + FN} = \frac{8}{8 + 2 + 1} = \frac{8}{11} = 0.7273$. Same as $\frac{2PR}{P+R} = \frac{2(0.6667)(0.8)}{0.6667+0.8} = 0.7273$."),
    ],
    "25-5a.solution.steps[22].say": [
        (r"2 x 0.6667 x 0.8 = 1.0667; 0.6667 + 0.8 = 1.4667; 1.0667 / 1.4667 = 0.7273. Same answer as 8 / 11.",
         r"$2 \times 0.6667 \times 0.8 = 1.0667$; $0.6667 + 0.8 = 1.4667$; $\frac{1.0667}{1.4667} = 0.7273$. Same answer as $\frac{8}{11}$."),
    ],
    "25-5a.solution.steps[23].say": [
        (r"FPR = FP / (FP + TN) = 2 / (2 + 3) = 2 / 5 = 0.4.",
         r"$\text{FPR} = \frac{FP}{FP + TN} = \frac{2}{2 + 3} = \frac{2}{5} = 0.4$."),
    ],
    "25-5a.solution.steps[24].say": [
        (r"Actual Dog total = FP + TN = 2 + 3 = 5. FPR = 2 / 5 = 0.4. Check: 1 - specificity = 1 - 0.6 = 0.4.",
         r"Actual Dog total = $FP + TN = 2 + 3 = 5$. FPR = $\frac{2}{5} = 0.4$. Check: $1 - \text{specificity} = 1 - 0.6 = 0.4$."),
    ],
    "25-5a.solution.steps[28].say": [
        (r"perfect corner (0, 1).", r"perfect corner $(0, 1)$."),
    ],
    "25-5a.solution.steps[30].say": [
        (r"gives the single point (0.4, 0.8).", r"gives the single point $(0.4, 0.8)$."),
    ],
    "25-5a.solution.answer": [
        (r"Matrix [4 1; 2 3] (rows actual Cat, Dog; columns predicted Cat, Dog).",
         r"Matrix $\begin{bmatrix} 4 & 1 \\ 2 & 3 \end{bmatrix}$ (rows actual Cat, Dog; columns predicted Cat, Dog)."),
    ],
    "25-5a.solution.figureHint": [
        (r"the point (0.4, 0.8).", r"the point $(0.4, 0.8)$."),
    ],
    # ---- 22-5b (performance measures) ----
    "22-5b.solution.formulas[0].where": [
        (r"N = TP + TN + FP + FN", r"$N = TP + TN + FP + FN$"),
    ],
    "22-5b.solution.formulas[1].where": [
        (r"R = TPR (sensitivity)", r"$R = TPR$ (sensitivity)"),
    ],
    "22-5b.solution.formulas[3].where": [
        (r"y = actual 0/1; p = predicted probability of class 1", r"$y$ = actual 0/1; $p$ = predicted probability of class 1"),
    ],
    "22-5b.solution.formulas[4].where": [
        (r"p_o = accuracy; p_e = chance agreement", r"$p_o$ = accuracy; $p_e$ = chance agreement"),
    ],
    "22-5b.solution.steps[1].say": [
        (r"N = TP + TN + FP + FN is the total number", r"$N = TP + TN + FP + FN$ is the total number"),
    ],
    "22-5b.solution.steps[2].say": [
        (r"gives 7/10 = 0.7,", r"gives $\frac{7}{10} = 0.7$,"),
    ],
    "22-5b.solution.steps[4].say": [
        (r"and N = TP + TN + FP + FN.", r"and $N = TP + TN + FP + FN$."),
    ],
    "22-5b.solution.steps[5].say": [
        (r"Accuracy = (TP + TN) / N:", r"$\text{Accuracy} = \frac{TP + TN}{N}$:"),
    ],
    "22-5b.solution.steps[6].say": [
        (r"TP = 4, TN = 3, FP = 2, FN = 1, N = 10. Accuracy = (4 + 3) / 10 = 7 / 10 = 0.7.",
         r"$TP = 4$, $TN = 3$, $FP = 2$, $FN = 1$, $N = 10$. Accuracy = $\frac{4 + 3}{10} = \frac{7}{10} = 0.7$."),
    ],
    "22-5b.solution.steps[7].say": [
        (r"Error rate = (FP + FN) / N = 1 - accuracy.", r"Error rate = $\frac{FP + FN}{N} = 1 - \text{accuracy}$."),
    ],
    "22-5b.solution.steps[8].say": [
        (r"Error rate = (FP + FN) / N = (2 + 1) / 10 = 3 / 10 = 0.3, which is 1 - 0.7.",
         r"Error rate = $\frac{FP + FN}{N} = \frac{2 + 1}{10} = \frac{3}{10} = 0.3$, which is $1 - 0.7$."),
    ],
    "22-5b.solution.steps[9].say": [
        (r"Precision = TP / (TP + FP):", r"$\text{Precision} = \frac{TP}{TP + FP}$:"),
    ],
    "22-5b.solution.steps[10].say": [
        (r"Precision = 4 / (4 + 2) = 4 / 6 = 2 / 3 = 0.6667.",
         r"$\text{Precision} = \frac{4}{4 + 2} = \frac{4}{6} = \frac{2}{3} = 0.6667$."),
    ],
    "22-5b.solution.steps[11].say": [
        (r"Recall (sensitivity, TPR) = TP / (TP + FN):", r"Recall (sensitivity, $TPR$) = $\frac{TP}{TP + FN}$:"),
    ],
    "22-5b.solution.steps[12].say": [
        (r"Recall = 4 / (4 + 1) = 4 / 5 = 0.8.", r"$\text{Recall} = \frac{4}{4 + 1} = \frac{4}{5} = 0.8$."),
    ],
    "22-5b.solution.steps[13].say": [
        (r"Specificity (TNR) = TN / (TN + FP):", r"Specificity ($TNR$) = $\frac{TN}{TN + FP}$:"),
        (r"FPR = FP / (FP + TN) = 1 - specificity.", r"$\text{FPR} = \frac{FP}{FP + TN} = 1 - \text{specificity}$."),
    ],
    "22-5b.solution.steps[14].say": [
        (r"Specificity = 3 / (3 + 2) = 0.6. FPR = 2 / (2 + 3) = 0.4. Check: 1 - 0.6 = 0.4.",
         r"$\text{Specificity} = \frac{3}{3 + 2} = 0.6$. $\text{FPR} = \frac{2}{2 + 3} = 0.4$. Check: $1 - 0.6 = 0.4$."),
    ],
    "22-5b.solution.steps[15].say": [
        (r"F1 score = 2PR / (P + R):", r"$F_1$ score = $\frac{2PR}{P + R}$:"),
    ],
    "22-5b.solution.steps[16].say": [
        (r"F1 = 2 x 0.6667 x 0.8 / (0.6667 + 0.8) = 1.0667 / 1.4667 = 0.7273. Same as 8 / 11 = 0.7273.",
         r"$F_1 = \frac{2 \times 0.6667 \times 0.8}{0.6667 + 0.8} = \frac{1.0667}{1.4667} = 0.7273$. Same as $\frac{8}{11} = 0.7273$."),
    ],
    "22-5b.solution.steps[20].say": [
        (r"p_o = accuracy; p_e = chance agreement from", r"$p_o$ = accuracy; $p_e$ = chance agreement from"),
        (r"kappa = 0 is chance", r"$\kappa = 0$ is chance"),
    ],
    "22-5b.solution.steps[21].say": [
        (r"actual positives = TP + FN = 4 + 1 = 5;", r"actual positives = $TP + FN = 4 + 1 = 5$;"),
        (r"actual negatives = TN + FP = 3 + 2 = 5;", r"actual negatives = $TN + FP = 3 + 2 = 5$;"),
        (r"predicted positives = TP + FP = 4 + 2 = 6;", r"predicted positives = $TP + FP = 4 + 2 = 6$;"),
        (r"predicted negatives = TN + FN = 3 + 1 = 4.", r"predicted negatives = $TN + FN = 3 + 1 = 4$."),
    ],
    "22-5b.solution.steps[22].say": [
        (r"(TP 4, FN 1, FP 2, TN 3, N = 10): p_o = 0.7; p_e = [(6)(5) + (4)(5)] / 100 = 0.5; kappa = (0.7 - 0.5)/(1 - 0.5) = 0.4.",
         r"(TP 4, FN 1, FP 2, TN 3, $N = 10$): $p_o = 0.7$; $p_e = \frac{(6)(5) + (4)(5)}{100} = 0.5$; $\kappa = \frac{0.7 - 0.5}{1 - 0.5} = 0.4$."),
    ],
    "22-5b.solution.steps[23].say": [
        (r"p_o = 0.7; p_e = (6 x 5 + 4 x 5) / 100 = 50 / 100 = 0.5; kappa = (0.7 - 0.5) / (1 - 0.5) = 0.2 / 0.5 = 0.4.",
         r"$p_o = 0.7$; $p_e = \frac{6 \times 5 + 4 \times 5}{100} = \frac{50}{100} = 0.5$; $\kappa = \frac{0.7 - 0.5}{1 - 0.5} = \frac{0.2}{0.5} = 0.4$."),
    ],
    "22-5b.solution.steps[25].say": [
        (r"MCC numerator: TP x TN - FP x FN = 4 x 3 - 2 x 1 = 12 - 2 = 10.",
         r"MCC numerator: $TP \times TN - FP \times FN = 4 \times 3 - 2 \times 1 = 12 - 2 = 10$."),
        (r"Denominator: the four totals (TP + FP) = 6, (TP + FN) = 5, (TN + FP) = 5, (TN + FN) = 4; their product 6 x 5 x 5 x 4 = 600; square root = 24.4949.",
         r"Denominator: the four totals $(TP + FP) = 6$, $(TP + FN) = 5$, $(TN + FP) = 5$, $(TN + FN) = 4$; their product $6 \times 5 \times 5 \times 4 = 600$; square root $= 24.4949$."),
    ],
    "22-5b.solution.steps[26].say": [
        (r"MCC = (4 x 3 - 2 x 1) / sqrt(6 x 5 x 5 x 4) = 10 / 24.4949 = 0.4082.",
         r"$\text{MCC} = \frac{4 \times 3 - 2 \times 1}{\sqrt{6 \times 5 \times 5 \times 4}} = \frac{10}{24.4949} = 0.4082$."),
    ],
    "22-5b.solution.steps[27].say": [
        (r"kappa = 0.4 and MCC = 10 / 24.4949 = 0.4082 for",
         r"$\kappa = 0.4$ and $\text{MCC} = \frac{10}{24.4949} = 0.4082$ for"),
    ],
    # ---- 24-5b (multi-class) ----
    "24-5b.solution.formulas[0].where": [
        (r"TP_c = diagonal entry of class c", r"$TP_c$ = diagonal entry of class $c$"),
    ],
    "24-5b.solution.steps[0].say": [
        (r"precision = TP / column total; recall = TP / row total; F1 = 2TP / (row total + column total);",
         r"precision = $\frac{TP}{\text{column total}}$; recall = $\frac{TP}{\text{row total}}$; $F_1 = \frac{2TP}{\text{row total} + \text{column total}}$;"),
    ],
    "24-5b.solution.steps[2].say": [
        (r"precision 2/3;", r"precision $\frac{2}{3}$;"),
        (r"recall 2/4 = 0.5.", r"recall $\frac{2}{4} = 0.5$."),
    ],
    "24-5b.solution.steps[3].say": [
        (r"(0.5 + 0.7 + 0.9) / 3 = 2.1 / 3 = 0.7.", r"$\frac{0.5 + 0.7 + 0.9}{3} = \frac{2.1}{3} = 0.7$."),
    ],
    "24-5b.solution.steps[5].say": [
        (r"25 + 5 + 10 = 40; 0 + 30 + 4 = 34; 4 + 10 + 20 = 34; total 108.",
         r"$25 + 5 + 10 = 40$; $0 + 30 + 4 = 34$; $4 + 10 + 20 = 34$; total $108$."),
    ],
    "24-5b.solution.steps[6].say": [
        (r"25 + 0 + 4 = 29; 5 + 30 + 10 = 45; 10 + 4 + 20 = 34; total 108 (check).",
         r"$25 + 0 + 4 = 29$; $5 + 30 + 10 = 45$; $10 + 4 + 20 = 34$; total $108$ (check)."),
    ],
    "24-5b.solution.steps[7].say": [
        (r"TP for each class = diagonal: C0 = 25, C1 = 30, C2 = 20.",
         r"$TP$ for each class = diagonal: $\text{C0} = 25$, $\text{C1} = 30$, $\text{C2} = 20$."),
    ],
    "24-5b.solution.steps[8].say": [
        (r"class 0: TP = 25,", r"class 0: $TP = 25$,"),
        (r"Class 1: TP = 30,", r"Class 1: $TP = 30$,"),
        (r"Class 2: TP = 20,", r"Class 2: $TP = 20$,"),
    ],
    "24-5b.solution.steps[9].say": [
        (r"Precision = TP / column sum. C0: 25/29 = 0.8621. C1: 30/45 = 0.6667. C2: 20/34 = 0.5882.",
         r"$\text{Precision} = \frac{TP}{\text{column sum}}$. C0: $\frac{25}{29} = 0.8621$. C1: $\frac{30}{45} = 0.6667$. C2: $\frac{20}{34} = 0.5882$."),
    ],
    "24-5b.solution.steps[10].say": [
        (r"Rounding: 25/29 = 0.862069..., shown as 0.8621; 30/45 = 0.666667..., shown as 0.6667; 20/34 = 0.588235..., shown as 0.5882.",
         r"Rounding: $\frac{25}{29} = 0.862069\ldots$, shown as 0.8621; $\frac{30}{45} = 0.666667\ldots$, shown as 0.6667; $\frac{20}{34} = 0.588235\ldots$, shown as 0.5882."),
    ],
    "24-5b.solution.steps[11].say": [
        (r"Recall = TP / row sum. C0: 25/40 = 0.625. C1: 30/34 = 0.8824. C2: 20/34 = 0.5882.",
         r"$\text{Recall} = \frac{TP}{\text{row sum}}$. C0: $\frac{25}{40} = 0.625$. C1: $\frac{30}{34} = 0.8824$. C2: $\frac{20}{34} = 0.5882$."),
    ],
    "24-5b.solution.steps[12].say": [
        (r"Rounding: 25/40 = 0.625 exactly; 30/34 = 0.882353..., shown as 0.8824; 20/34 = 0.588235..., shown as 0.5882.",
         r"Rounding: $\frac{25}{40} = 0.625$ exactly; $\frac{30}{34} = 0.882353\ldots$, shown as 0.8824; $\frac{20}{34} = 0.588235\ldots$, shown as 0.5882."),
    ],
    "24-5b.solution.steps[13].say": [
        (r"F1 = 2 TP / (row sum + column sum). C0: 50/69 = 0.7246. C1: 60/79 = 0.7595. C2: 40/68 = 0.5882.",
         r"$F_1 = \frac{2TP}{\text{row sum} + \text{column sum}}$. C0: $\frac{50}{69} = 0.7246$. C1: $\frac{60}{79} = 0.7595$. C2: $\frac{40}{68} = 0.5882$."),
    ],
    "24-5b.solution.steps[14].say": [
        (r"class 0: 2 x 25 = 50; 40 + 29 = 69; 50 / 69 = 0.7246.",
         r"class 0: $2 \times 25 = 50$; $40 + 29 = 69$; $\frac{50}{69} = 0.7246$."),
        (r"Class 1: 2 x 30 = 60; 34 + 45 = 79; 60 / 79 = 0.7595.",
         r"Class 1: $2 \times 30 = 60$; $34 + 45 = 79$; $\frac{60}{79} = 0.7595$."),
        (r"Class 2: 2 x 20 = 40; 34 + 34 = 68; 40 / 68 = 0.5882.",
         r"Class 2: $2 \times 20 = 40$; $34 + 34 = 68$; $\frac{40}{68} = 0.5882$."),
    ],
    "24-5b.solution.steps[15].say": [
        (r"Macro precision = (0.8621 + 0.6667 + 0.5882) / 3 = 0.7057.",
         r"Macro precision = $\frac{0.8621 + 0.6667 + 0.5882}{3} = 0.7057$."),
    ],
    "24-5b.solution.steps[16].say": [
        (r"0.8621 + 0.6667 + 0.5882 = 2.1170; divided by 3 = 0.7057.",
         r"$0.8621 + 0.6667 + 0.5882 = 2.1170$; divided by $3 = 0.7057$."),
    ],
    "24-5b.solution.steps[17].say": [
        (r"Macro recall = (0.625 + 0.8824 + 0.5882) / 3 = 0.6985.",
         r"Macro recall = $\frac{0.625 + 0.8824 + 0.5882}{3} = 0.6985$."),
    ],
    "24-5b.solution.steps[18].say": [
        (r"0.625 + 0.8824 + 0.5882 = 2.0956; divided by 3 = 0.6985.",
         r"$0.625 + 0.8824 + 0.5882 = 2.0956$; divided by $3 = 0.6985$."),
    ],
    "24-5b.solution.steps[19].say": [
        (r"Macro F1 = (0.7246 + 0.7595 + 0.5882) / 3 = 0.6908.",
         r"Macro $F_1$ = $\frac{0.7246 + 0.7595 + 0.5882}{3} = 0.6908$."),
    ],
    "24-5b.solution.steps[20].say": [
        (r"0.7246 + 0.7595 + 0.5882 = 2.0723; divided by 3 = 0.6908.",
         r"$0.7246 + 0.7595 + 0.5882 = 2.0723$; divided by $3 = 0.6908$."),
    ],
    "24-5b.solution.steps[21].say": [
        (r"Accuracy = correct / total = (25 + 30 + 20) / 108 = 75 / 108 = 0.6944.",
         r"Accuracy = correct / total = $\frac{25 + 30 + 20}{108} = \frac{75}{108} = 0.6944$."),
    ],
    "24-5b.solution.steps[22].say": [
        (r"diagonal sum = 25 + 30 + 20 = 75 correct; total = 40 + 34 + 34 = 108; accuracy = 75 / 108 = 0.6944.",
         r"diagonal sum = $25 + 30 + 20 = 75$ correct; total = $40 + 34 + 34 = 108$; accuracy = $\frac{75}{108} = 0.6944$."),
    ],
    "24-5b.solution.steps[23].say": [
        (r"(40 x 0.7246 + 34 x 0.7595 + 34 x 0.5882) / 108 = 0.6927.",
         r"$\frac{40 \times 0.7246 + 34 \times 0.7595 + 34 \times 0.5882}{108} = 0.6927$."),
    ],
    "24-5b.solution.steps[24].say": [
        (r"40 x 0.724638 = 28.9855; 34 x 0.759494 = 25.8228; 34 x 0.588235 = 20.0000; sum = 74.8083; divided by 108 = 0.6927.",
         r"$40 \times 0.724638 = 28.9855$; $34 \times 0.759494 = 25.8228$; $34 \times 0.588235 = 20.0000$; sum $= 74.8083$; divided by $108 = 0.6927$."),
    ],
    "24-5b.solution.steps[25].say": [
        (r"precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = harmonic mean of the two,",
         r"precision = $\frac{TP}{TP+FP}$, recall = $\frac{TP}{TP+FN}$, $F_1$ = harmonic mean of the two,"),
    ],
    "24-5b.solution.steps[26].say": [
        (r"both 20/34, so its F1 is also 20/34 = 0.5882.",
         r"both $\frac{20}{34}$, so its $F_1$ is also $\frac{20}{34} = 0.5882$."),
    ],
    "24-5b.solution.steps[29].say": [
        (r"class 0 precision = 25 / 29 = 0.8621.", r"class 0 precision = $\frac{25}{29} = 0.8621$."),
    ],
    "24-5b.solution.checklist[5]": [
        (r"accuracy = 75/108", r"accuracy = $\frac{75}{108}$"),
    ],
    # ---- m25b-3 (TPR, FPR, ROC) ----
    "m25b-3.solution.formulas[0].where": [
        (r"TP = true positives; FN = false negatives", r"$TP$ = true positives; $FN$ = false negatives"),
    ],
    "m25b-3.solution.formulas[1].where": [
        (r"FP = false positives; TN = true negatives", r"$FP$ = false positives; $TN$ = true negatives"),
    ],
    "m25b-3.solution.steps[2].say": [
        (r"1 out of 4 is 1/4 = 0.25.", r"1 out of 4 is $\frac{1}{4} = 0.25$."),
    ],
    "m25b-3.solution.steps[3].say": [
        (r"x = FPR, y = TPR.", r"$x = FPR$, $y = TPR$."),
        (r"x = 0.4, y = 0.8 means", r"$x = 0.4$, $y = 0.8$ means"),
    ],
    "m25b-3.solution.steps[4].say": [
        (r"TPR = TP / (TP + FN):", r"$\text{TPR} = \frac{TP}{TP + FN}$:"),
    ],
    "m25b-3.solution.steps[5].say": [
        (r"so TPR = 4 / 5 = 0.8.", r"so $\text{TPR} = \frac{4}{5} = 0.8$."),
    ],
    "m25b-3.solution.steps[6].say": [
        (r"FPR = FP / (FP + TN):", r"$\text{FPR} = \frac{FP}{FP + TN}$:"),
        (r"FPR = 1 - specificity.", r"$\text{FPR} = 1 - \text{specificity}$."),
    ],
    "m25b-3.solution.steps[7].say": [
        (r"so FPR = 2 / 5 = 0.4.", r"so $\text{FPR} = \frac{2}{5} = 0.4$."),
    ],
    "m25b-3.solution.steps[9].say": [
        (r"(FPR, TPR) pair.", r"$(FPR, TPR)$ pair."),
    ],
    "m25b-3.solution.steps[11].say": [
        (r"(TPR = 0, FPR = 0).", r"($TPR = 0$, $FPR = 0$)."),
    ],
    "m25b-3.solution.steps[12].say": [
        (r"(point (0, 0))", r"(point $(0, 0)$)"),
        (r"TPR = 0 and FPR = 0 (point", r"$TPR = 0$ and $FPR = 0$ (point"),
        (r"TPR = 1 and FPR = 1 (point (1, 1)).", r"$TPR = 1$ and $FPR = 1$ (point $(1, 1)$)."),
    ],
    "m25b-3.solution.steps[13].say": [
        (r"Endpoints: (0, 0) at the highest threshold and (1, 1) at the lowest. Draw the diagonal from (0, 0) to (1, 1)",
         r"Endpoints: $(0, 0)$ at the highest threshold and $(1, 1)$ at the lowest. Draw the diagonal from $(0, 0)$ to $(1, 1)$"),
    ],
    "m25b-3.solution.steps[14].say": [
        (r"(0, 1), the top-left corner.", r"$(0, 1)$, the top-left corner."),
    ],
    "m25b-3.solution.steps[17].say": [
        (r"TPR = 4/5 = 0.8 and FPR = 2/5 = 0.4. One point at (0.4, 0.8) on",
         r"$\text{TPR} = \frac{4}{5} = 0.8$ and $\text{FPR} = \frac{2}{5} = 0.4$. One point at $(0.4, 0.8)$ on"),
    ],
    "m25b-3.solution.steps[18].say": [
        (r"Numbers: TPR = 4 / (4 + 1) = 4 / 5 = 0.8; FPR = 2 / (2 + 3) = 2 / 5 = 0.4.",
         r"Numbers: $\text{TPR} = \frac{4}{4 + 1} = \frac{4}{5} = 0.8$; $\text{FPR} = \frac{2}{2 + 3} = \frac{2}{5} = 0.4$."),
    ],
    "m25b-3.solution.steps[19].say": [
        (r"TPR = 0.8 and FPR = 0.4, so the point (FPR, TPR) = (0.4, 0.8) on",
         r"$\text{TPR} = 0.8$ and $\text{FPR} = 0.4$, so the point $(FPR, TPR) = (0.4, 0.8)$ on"),
    ],
    "m25b-3.solution.steps[21].say": [
        (r"give the point (0.4, 0.8).", r"give the point $(0.4, 0.8)$."),
        (r"through (0.4, 0.8).", r"through $(0.4, 0.8)$."),
        (r"endpoints (0, 0) and (1, 1),", r"endpoints $(0, 0)$ and $(1, 1)$,"),
    ],
    "m25b-3.solution.answer": [
        (r"TPR = TP/(TP+FN), FPR = FP/(FP+TN).", r"$\text{TPR} = \frac{TP}{TP+FN}$, $\text{FPR} = \frac{FP}{FP+TN}$."),
        (r"from (0,0) to (1,1),", r"from $(0,0)$ to $(1,1)$,"),
    ],
    "m25b-3.solution.figureHint": [
        (r"x = FPR from 0 to 1, y = TPR from 0 to 1", r"$x = FPR$ from 0 to 1, $y = TPR$ from 0 to 1"),
        (r"corner (0,1) marked", r"corner $(0,1)$ marked"),
    ],
    # ---- 25-5b (AND neuron, BCE) ----
    "25-5b.solution.terms[0].d": [
        (r"z = w1 x1 + w2 x2 + b", r"$z = w_1x_1 + w_2x_2 + b$"),
    ],
    "25-5b.solution.terms[1].d": [
        (r"if z >= 0,", r"if $z \ge 0$,"),
    ],
    "25-5b.solution.terms[2].d": [
        (r"the -1.5 that", r"the $-1.5$ that"),
    ],
    "25-5b.solution.given[0]": [
        (r"(0,0)->0, (0,1)->0, (1,0)->0, (1,1)->1", r"$(0,0) \to 0$, $(0,1) \to 0$, $(1,0) \to 0$, $(1,1) \to 1$"),
    ],
    "25-5b.solution.given[1]": [
        (r"w1 = 1, w2 = 1, b = -1.5", r"$w_1 = 1$, $w_2 = 1$, $b = -1.5$"),
    ],
    "25-5b.solution.formulas[0].where": [
        (r"x = inputs; w = weights; b = bias", r"$x$ = inputs; $w$ = weights; $b$ = bias"),
    ],
    "25-5b.solution.formulas[1].where": [
        (r"t = target; y = output; eta = learning rate", r"$t$ = target; $y$ = output; $\eta$ = learning rate"),
    ],
    "25-5b.solution.why": [
        (r"only (1,1) gives z >= 0.", r"only $(1,1)$ gives $z \ge 0$."),
    ],
    "25-5b.solution.steps[0].say": [
        (r"z = w1 x1 + w2 x2 + b, choose w and b", r"$z = w_1x_1 + w_2x_2 + b$, choose $w$ and $b$"),
    ],
    "25-5b.solution.steps[1].say": [
        (r"computes z = w1 x1 + w2 x2 + b.", r"computes $z = w_1x_1 + w_2x_2 + b$."),
        (r"Example: w1 = w2 = 1, b = -1.5, input (1, 1): z = 1 + 1 - 1.5 = 0.5.",
         r"Example: $w_1 = w_2 = 1$, $b = -1.5$, input $(1, 1)$: $z = 1 + 1 - 1.5 = 0.5$."),
    ],
    "25-5b.solution.steps[2].say": [
        (r"gives output 1 if z >= 0, otherwise 0. Example: z = 0.5 gives 1; z = -0.5 gives 0.",
         r"gives output 1 if $z \ge 0$, otherwise 0. Example: $z = 0.5$ gives 1; $z = -0.5$ gives 0."),
    ],
    "25-5b.solution.steps[3].say": [
        (r"ln(0.9) = -0.105 and ln(0.1) = -2.303;", r"$\ln(0.9) = -0.105$ and $\ln(0.1) = -2.303$;"),
        (r"So -ln(0.9) = 0.105 is small and -ln(0.1) = 2.303 is large.",
         r"So $-\ln(0.9) = 0.105$ is small and $-\ln(0.1) = 2.303$ is large."),
    ],
    "25-5b.solution.steps[4].say": [
        (r"Neuron model: z = w1 x1 + w2 x2 + b; output y = step(z) = 1 if z >= 0, else 0. Use w1 = w2 = 1 and b = -1.5.",
         r"Neuron model: $z = w_1x_1 + w_2x_2 + b$; output $y = \text{step}(z) = 1$ if $z \ge 0$, else 0. Use $w_1 = w_2 = 1$ and $b = -1.5$."),
    ],
    "25-5b.solution.steps[5].say": [
        (r"Input (0,0): z = 0 + 0 - 1.5 = -1.5, so y = 0.", r"Input $(0,0)$: $z = 0 + 0 - 1.5 = -1.5$, so $y = 0$."),
    ],
    "25-5b.solution.steps[6].say": [
        (r"Term by term for (0, 0): w1 x1 = 1 x 0 = 0; w2 x2 = 1 x 0 = 0; sum 0; add the bias: 0 + (-1.5) = -1.5.",
         r"Term by term for $(0, 0)$: $w_1x_1 = 1 \times 0 = 0$; $w_2x_2 = 1 \times 0 = 0$; sum $0$; add the bias: $0 + (-1.5) = -1.5$."),
    ],
    "25-5b.solution.steps[7].say": [
        (r"Input (0,1): z = 0 + 1 - 1.5 = -0.5, so y = 0.", r"Input $(0,1)$: $z = 0 + 1 - 1.5 = -0.5$, so $y = 0$."),
    ],
    "25-5b.solution.steps[8].say": [
        (r"Term by term for (0, 1): 1 x 0 = 0; 1 x 1 = 1; sum 1; add the bias: 1 + (-1.5) = -0.5.",
         r"Term by term for $(0, 1)$: $1 \times 0 = 0$; $1 \times 1 = 1$; sum $1$; add the bias: $1 + (-1.5) = -0.5$."),
    ],
    "25-5b.solution.steps[9].say": [
        (r"Input (1,0): z = 1 + 0 - 1.5 = -0.5, so y = 0.", r"Input $(1,0)$: $z = 1 + 0 - 1.5 = -0.5$, so $y = 0$."),
    ],
    "25-5b.solution.steps[10].say": [
        (r"Term by term for (1, 0): 1 x 1 = 1; 1 x 0 = 0; sum 1; add the bias: 1 + (-1.5) = -0.5.",
         r"Term by term for $(1, 0)$: $1 \times 1 = 1$; $1 \times 0 = 0$; sum $1$; add the bias: $1 + (-1.5) = -0.5$."),
    ],
    "25-5b.solution.steps[11].say": [
        (r"Input (1,1): z = 1 + 1 - 1.5 = 0.5, so y = 1.", r"Input $(1,1)$: $z = 1 + 1 - 1.5 = 0.5$, so $y = 1$."),
    ],
    "25-5b.solution.steps[12].say": [
        (r"Term by term for (1, 1): 1 x 1 = 1; 1 x 1 = 1; sum 2; add the bias: 2 + (-1.5) = 0.5.",
         r"Term by term for $(1, 1)$: $1 \times 1 = 1$; $1 \times 1 = 1$; sum $2$; add the bias: $2 + (-1.5) = 0.5$."),
    ],
    "25-5b.solution.steps[13].say": [
        (r"Truth table: x1 x2 | z | y:", r"Truth table: $x_1$ $x_2$ | $z$ | $y$:"),
    ],
    "25-5b.solution.steps[14].say": [
        (r"with w1 = w2 = 1 and b = -1.5", r"with $w_1 = w_2 = 1$ and $b = -1.5$"),
        (r"for (0,0), (0,1), (1,0), (1,1).", r"for $(0,0)$, $(0,1)$, $(1,0)$, $(1,1)$."),
    ],
    "25-5b.solution.steps[15].say": [
        (r"perceptron rule w <- w + eta (t - y) x; b <- b + eta (t - y).",
         r"perceptron rule $w \leftarrow w + \eta\,(t - y)\,x$; $b \leftarrow b + \eta\,(t - y)$."),
    ],
    "25-5b.solution.steps[17].say": [
        (r"L = -[y log p + (1 - y) log(1 - p)],", r"$L = -[y \log p + (1 - y) \log(1 - p)]$,"),
        (r"where y is the actual label", r"where $y$ is the actual label"),
        (r"p = predicted probability of class 1.", r"$p$ = predicted probability of class 1."),
    ],
    "25-5b.solution.steps[18].say": [
        (r"if y = 1 the second term is 0, so L = -log p; if y = 0 the first term is 0, so L = -log(1 - p).",
         r"if $y = 1$ the second term is 0, so $L = -\log p$; if $y = 0$ the first term is 0, so $L = -\log(1 - p)$."),
    ],
    "25-5b.solution.steps[19].say": [
        (r"p = 1 / (1 + e^(-z)).", r"$p = \frac{1}{1 + e^{-z}}$."),
        (r"J = (1/n) sum L_i.", r"$J = \frac{1}{n}\sum L_i$."),
    ],
    "25-5b.solution.steps[20].say": [
        (r"Example, y = 1 (true class is 1): if p = 0.9, L = -ln(0.9) = 0.105; if p = 0.1, L = -ln(0.1) = 2.303.",
         r"Example, $y = 1$ (true class is 1): if $p = 0.9$, $L = -\ln(0.9) = 0.105$; if $p = 0.1$, $L = -\ln(0.1) = 2.303$."),
    ],
    "25-5b.solution.steps[21].say": [
        (r"Term values: -ln(0.9) = -(-0.1054) = 0.1054, about 0.105. -ln(0.1) = -(-2.3026) = 2.3026, about 2.303.",
         r"Term values: $-\ln(0.9) = -(-0.1054) = 0.1054$, about $0.105$. $-\ln(0.1) = -(-2.3026) = 2.3026$, about $2.303$."),
    ],
    "25-5b.solution.steps[22].say": [
        (r"Property 1: L is always 0 or more,", r"Property 1: $L$ is always $0$ or more,"),
    ],
    "25-5b.solution.steps[23].say": [
        (r"L = 0 only for a perfect", r"$L = 0$ only for a perfect"),
        (r"(p = 1 when y = 1, or p = 0 when y = 0)", r"($p = 1$ when $y = 1$, or $p = 0$ when $y = 0$)"),
    ],
    "25-5b.solution.steps[24].say": [
        (r"As p goes to 0 for a true y = 1, L goes to infinity; at p = 0.1 it is 2.303, at p = 0.9 it is only 0.105.",
         r"As $p \to 0$ for a true $y = 1$, $L \to \infty$; at $p = 0.1$ it is 2.303, at $p = 0.9$ it is only 0.105."),
    ],
    "25-5b.solution.steps[26].say": [
        (r"dL/dw_j = (p - y) x_j,", r"$\frac{dL}{dw_j} = (p - y)\,x_j$,"),
    ],
    "25-5b.solution.steps[27].say": [
        (r"the cases y = 1 and y = 0;", r"the cases $y = 1$ and $y = 0$;"),
        (r"the sigmoid p = 1 / (1 + e^(-z)); the averaged cost J; L >= 0; L = 0 only",
         r"the sigmoid $p = \frac{1}{1 + e^{-z}}$; the averaged cost $J$; $L \ge 0$; $L = 0$ only"),
        (r"gradient (p - y) x. (3) One small example: y = 1 with p = 0.9 gives 0.105; p = 0.1 gives 2.303.",
         r"gradient $(p - y)\,x$. (3) One small example: $y = 1$ with $p = 0.9$ gives 0.105; $p = 0.1$ gives 2.303."),
    ],
    "25-5b.solution.answer": [
        (r"AND: y = step(x1 + x2 - 1.5).", r"AND: $y = \text{step}(x_1 + x_2 - 1.5)$."),
        (r"Outputs (0,0)->0, (0,1)->0, (1,0)->0, (1,1)->1.", r"Outputs $(0,0) \to 0$, $(0,1) \to 0$, $(1,0) \to 0$, $(1,1) \to 1$."),
        (r"Binary cross-entropy L = -[y ln p + (1-y) ln(1-p)]", r"Binary cross-entropy $L = -[y \ln p + (1-y) \ln(1-p)]$"),
        (r"always >= 0,", r"always $\ge 0$,"),
        (r"gradient (p - y) x. Example: y=1, p=0.9 gives 0.105; p=0.1 gives 2.303.",
         r"gradient $(p - y)\,x$. Example: $y=1$, $p=0.9$ gives 0.105; $p=0.1$ gives 2.303."),
    ],
    "25-5b.solution.checklist[1]": [
        (r"w1 = w2 = 1, b = -1.5 stated", r"$w_1 = w_2 = 1$, $b = -1.5$ stated"),
    ],
    "25-5b.solution.figureHint": [
        (r"inputs x1, x2 with weights w1, w2", r"inputs $x_1$, $x_2$ with weights $w_1$, $w_2$"),
    ],
    # ---- m25b-2 (OR neuron, BCE) ----
    "m25b-2.solution.terms[1].d": [
        (r"it is -0.5,", r"it is $-0.5$,"),
    ],
    "m25b-2.solution.given[0]": [
        (r"(0,0)->0, (0,1)->1, (1,0)->1, (1,1)->1", r"$(0,0) \to 0$, $(0,1) \to 1$, $(1,0) \to 1$, $(1,1) \to 1$"),
    ],
    "m25b-2.solution.given[1]": [
        (r"w1 = 1, w2 = 1, b = -0.5", r"$w_1 = 1$, $w_2 = 1$, $b = -0.5$"),
    ],
    "m25b-2.solution.formulas[0].where": [
        (r"step = 1 if z >= 0, else 0", r"$\text{step} = 1$ if $z \ge 0$, else $0$"),
    ],
    "m25b-2.solution.why": [
        (r"bias -0.5, one input gives z = 0.5 (fires) and none gives z = -0.5 (does not fire).",
         r"bias $-0.5$, one input gives $z = 0.5$ (fires) and none gives $z = -0.5$ (does not fire)."),
    ],
    "m25b-2.solution.steps[0].say": [
        (r"z = w1 x1 + w2 x2 + b, choose w and b", r"$z = w_1x_1 + w_2x_2 + b$, choose $w$ and $b$"),
    ],
    "m25b-2.solution.steps[1].say": [
        (r"computes z = w1 x1 + w2 x2 + b. Example: w1 = w2 = 1, b = -0.5, input (0, 1): z = 0 + 1 - 0.5 = 0.5.",
         r"computes $z = w_1x_1 + w_2x_2 + b$. Example: $w_1 = w_2 = 1$, $b = -0.5$, input $(0, 1)$: $z = 0 + 1 - 0.5 = 0.5$."),
    ],
    "m25b-2.solution.steps[2].say": [
        (r"gives output 1 if z >= 0, otherwise 0. Example: z = 0.5 gives 1; z = -0.5 gives 0.",
         r"gives output 1 if $z \ge 0$, otherwise 0. Example: $z = 0.5$ gives 1; $z = -0.5$ gives 0."),
    ],
    "m25b-2.solution.steps[3].say": [
        (r"ln(0.9) = -0.105 and ln(0.1) = -2.303;", r"$\ln(0.9) = -0.105$ and $\ln(0.1) = -2.303$;"),
        (r"So -ln(0.9) = 0.105 is small and -ln(0.1) = 2.303 is large.",
         r"So $-\ln(0.9) = 0.105$ is small and $-\ln(0.1) = 2.303$ is large."),
    ],
    "m25b-2.solution.steps[4].say": [
        (r"Neuron model: z = w1 x1 + w2 x2 + b; y = step(z). Use w1 = w2 = 1 and b = -0.5.",
         r"Neuron model: $z = w_1x_1 + w_2x_2 + b$; $y = \text{step}(z)$. Use $w_1 = w_2 = 1$ and $b = -0.5$."),
    ],
    "m25b-2.solution.steps[5].say": [
        (r"Input (0,0): z = 0 + 0 - 0.5 = -0.5, so y = 0.", r"Input $(0,0)$: $z = 0 + 0 - 0.5 = -0.5$, so $y = 0$."),
    ],
    "m25b-2.solution.steps[6].say": [
        (r"Term by term for (0, 0): 1 x 0 = 0; 1 x 0 = 0; sum 0; add the bias: 0 + (-0.5) = -0.5.",
         r"Term by term for $(0, 0)$: $1 \times 0 = 0$; $1 \times 0 = 0$; sum $0$; add the bias: $0 + (-0.5) = -0.5$."),
    ],
    "m25b-2.solution.steps[7].say": [
        (r"Input (0,1): z = 0 + 1 - 0.5 = 0.5, so y = 1.", r"Input $(0,1)$: $z = 0 + 1 - 0.5 = 0.5$, so $y = 1$."),
    ],
    "m25b-2.solution.steps[8].say": [
        (r"Term by term for (0, 1): 1 x 0 = 0; 1 x 1 = 1; sum 1; add the bias: 1 + (-0.5) = 0.5.",
         r"Term by term for $(0, 1)$: $1 \times 0 = 0$; $1 \times 1 = 1$; sum $1$; add the bias: $1 + (-0.5) = 0.5$."),
    ],
    "m25b-2.solution.steps[9].say": [
        (r"Input (1,0): z = 1 + 0 - 0.5 = 0.5, so y = 1.", r"Input $(1,0)$: $z = 1 + 0 - 0.5 = 0.5$, so $y = 1$."),
    ],
    "m25b-2.solution.steps[10].say": [
        (r"Term by term for (1, 0): 1 x 1 = 1; 1 x 0 = 0; sum 1; add the bias: 1 + (-0.5) = 0.5.",
         r"Term by term for $(1, 0)$: $1 \times 1 = 1$; $1 \times 0 = 0$; sum $1$; add the bias: $1 + (-0.5) = 0.5$."),
    ],
    "m25b-2.solution.steps[11].say": [
        (r"Input (1,1): z = 1 + 1 - 0.5 = 1.5, so y = 1.", r"Input $(1,1)$: $z = 1 + 1 - 0.5 = 1.5$, so $y = 1$."),
    ],
    "m25b-2.solution.steps[12].say": [
        (r"Term by term for (1, 1): 1 x 1 = 1; 1 x 1 = 1; sum 2; add the bias: 2 + (-0.5) = 1.5.",
         r"Term by term for $(1, 1)$: $1 \times 1 = 1$; $1 \times 1 = 1$; sum $2$; add the bias: $2 + (-0.5) = 1.5$."),
    ],
    "m25b-2.solution.steps[13].say": [
        (r"Truth table: x1 x2 | z | y:", r"Truth table: $x_1$ $x_2$ | $z$ | $y$:"),
    ],
    "m25b-2.solution.steps[14].say": [
        (r"with w1 = w2 = 1 and b = -0.5", r"with $w_1 = w_2 = 1$ and $b = -0.5$"),
        (r"for (0,0), (0,1), (1,0), (1,1).", r"for $(0,0)$, $(0,1)$, $(1,0)$, $(1,1)$."),
    ],
    "m25b-2.solution.steps[15].say": [
        (r"Perceptron rule (note): w <- w + eta (t - y) x; b <- b + eta (t - y).",
         r"Perceptron rule (note): $w \leftarrow w + \eta\,(t - y)\,x$; $b \leftarrow b + \eta\,(t - y)$."),
    ],
    "m25b-2.solution.steps[17].say": [
        (r"L = -[y log p + (1 - y) log(1 - p)], where y is the actual label",
         r"$L = -[y \log p + (1 - y) \log(1 - p)]$, where $y$ is the actual label"),
        (r"p = predicted probability of class 1.", r"$p$ = predicted probability of class 1."),
    ],
    "m25b-2.solution.steps[18].say": [
        (r"if y = 1 the second term is 0, so L = -log p; if y = 0 the first term is 0, so L = -log(1 - p).",
         r"if $y = 1$ the second term is 0, so $L = -\log p$; if $y = 0$ the first term is 0, so $L = -\log(1 - p)$."),
    ],
    "m25b-2.solution.steps[19].say": [
        (r"p = 1 / (1 + e^(-z)).", r"$p = \frac{1}{1 + e^{-z}}$."),
        (r"J = (1/n) sum L_i.", r"$J = \frac{1}{n}\sum L_i$."),
    ],
    "m25b-2.solution.steps[20].say": [
        (r"Example, y = 1 (true class is 1): if p = 0.9, L = -ln(0.9) = 0.105; if p = 0.1, L = -ln(0.1) = 2.303.",
         r"Example, $y = 1$ (true class is 1): if $p = 0.9$, $L = -\ln(0.9) = 0.105$; if $p = 0.1$, $L = -\ln(0.1) = 2.303$."),
    ],
    "m25b-2.solution.steps[21].say": [
        (r"Term values: -ln(0.9) = -(-0.1054) = 0.1054, about 0.105. -ln(0.1) = -(-2.3026) = 2.3026, about 2.303.",
         r"Term values: $-\ln(0.9) = -(-0.1054) = 0.1054$, about $0.105$. $-\ln(0.1) = -(-2.3026) = 2.3026$, about $2.303$."),
    ],
    "m25b-2.solution.steps[22].say": [
        (r"Property 1: L is always 0 or more,", r"Property 1: $L$ is always $0$ or more,"),
    ],
    "m25b-2.solution.steps[23].say": [
        (r"L = 0 only for a perfect", r"$L = 0$ only for a perfect"),
        (r"(p = 1 when y = 1, or p = 0 when y = 0)", r"($p = 1$ when $y = 1$, or $p = 0$ when $y = 0$)"),
    ],
    "m25b-2.solution.steps[24].say": [
        (r"As p goes to 0 for a true y = 1, L goes to infinity; at p = 0.1 it is 2.303, at p = 0.9 it is only 0.105.",
         r"As $p \to 0$ for a true $y = 1$, $L \to \infty$; at $p = 0.1$ it is 2.303, at $p = 0.9$ it is only 0.105."),
    ],
    "m25b-2.solution.steps[26].say": [
        (r"dL/dw_j = (p - y) x_j,", r"$\frac{dL}{dw_j} = (p - y)\,x_j$,"),
    ],
    "m25b-2.solution.steps[27].say": [
        (r"the cases y = 1 and y = 0; the sigmoid; L >= 0; L = 0 only",
         r"the cases $y = 1$ and $y = 0$; the sigmoid; $L \ge 0$; $L = 0$ only"),
        (r"(3) One small example: y = 1 with p = 0.9 gives 0.105; p = 0.1 gives 2.303.",
         r"(3) One small example: $y = 1$ with $p = 0.9$ gives 0.105; $p = 0.1$ gives 2.303."),
    ],
    "m25b-2.solution.answer": [
        (r"OR: y = step(x1 + x2 - 0.5). Outputs (0,0)->0, (0,1)->1, (1,0)->1, (1,1)->1.",
         r"OR: $y = \text{step}(x_1 + x_2 - 0.5)$. Outputs $(0,0) \to 0$, $(0,1) \to 1$, $(1,0) \to 1$, $(1,1) \to 1$."),
        (r"Binary cross-entropy L = -[y ln p + (1-y) ln(1-p)], always >= 0,",
         r"Binary cross-entropy $L = -[y \ln p + (1-y) \ln(1-p)]$, always $\ge 0$,"),
        (r"gradient (p - y) x. Example: y=1, p=0.9 gives 0.105; p=0.1 gives 2.303.",
         r"gradient $(p - y)\,x$. Example: $y=1$, $p=0.9$ gives 0.105; $p=0.1$ gives 2.303."),
    ],
    "m25b-2.solution.checklist[1]": [
        (r"w1 = w2 = 1, b = -0.5 stated", r"$w_1 = w_2 = 1$, $b = -0.5$ stated"),
    ],
    "m25b-2.solution.explain[1]": [
        (r"(-1.5 to -0.5)", r"($-1.5$ to $-0.5$)"),
    ],
    "m25b-2.solution.examTip": [
        (r"AND bias -1.5", r"AND bias $-1.5$"),
    ],
    "m25b-2.solution.figureHint": [
        (r"bias -0.5,", r"bias $-0.5$,"),
    ],
    # ---- 23-5b (K-means) ----
    "23-5b.solution.asks": [
        (r"(1, 1) and observation 5 (3.3, 3.1).", r"$(1, 1)$ and observation 5 $(3.3, 3.1)$."),
    ],
    "23-5b.solution.terms[1].d": [
        (r"the mean (x, y)", r"the mean $(x, y)$"),
    ],
    "23-5b.solution.given[0]": [
        (r"Points (x, y): 1 (1, 1); 2 (1.5, 1.5); 3 (1, 0.5); 4 (0.8, 1.2); 5 (3.3, 3.1); 6 (2.58, 3.68); 7 (3.5, 2.8); 8 (3, 3)",
         r"Points $(x, y)$: 1 $(1, 1)$; 2 $(1.5, 1.5)$; 3 $(1, 0.5)$; 4 $(0.8, 1.2)$; 5 $(3.3, 3.1)$; 6 $(2.58, 3.68)$; 7 $(3.5, 2.8)$; 8 $(3, 3)$"),
    ],
    "23-5b.solution.given[1]": [
        (r"K = 2; initial centroids C1 = (1, 1) and C2 = (3.3, 3.1)",
         r"$K = 2$; initial centroids $C_1 = (1, 1)$ and $C_2 = (3.3, 3.1)$"),
    ],
    "23-5b.solution.formulas[0].where": [
        (r"(x, y) = point; (mu_x, mu_y) = centroid", r"$(x, y)$ = point; $(\mu_x, \mu_y)$ = centroid"),
    ],
    "23-5b.solution.steps[1].say": [
        (r"points (1, 1) and (3, 5) have centroid ((1 + 3) / 2, (1 + 5) / 2) = (2, 3).",
         r"points $(1, 1)$ and $(3, 5)$ have centroid $\left(\frac{1 + 3}{2}, \frac{1 + 5}{2}\right) = (2, 3)$."),
    ],
    "23-5b.solution.steps[2].say": [
        (r"squared distance from (1, 1) to (2, 3) = (1 - 2)^2 + (1 - 3)^2 = 1 + 4 = 5.",
         r"squared distance from $(1, 1)$ to $(2, 3)$ = $(1 - 2)^2 + (1 - 3)^2 = 1 + 4 = 5$."),
    ],
    "23-5b.solution.steps[6].say": [
        (r"Assumption: K = 2, Euclidean distance, initial centroids C1 = observation 1 (1, 1) and C2 = observation 5 (3.3, 3.1).",
         r"Assumption: $K = 2$, Euclidean distance, initial centroids $C_1$ = observation 1 $(1, 1)$ and $C_2$ = observation 5 $(3.3, 3.1)$."),
    ],
    "23-5b.solution.steps[8].say": [
        (r"Point 1 (1, 1): to C1 (1, 1): 0 + 0 = 0. To C2 (3.3, 3.1): (1 - 3.3)^2 + (1 - 3.1)^2 = 5.29 + 4.41 = 9.7. Nearer: C1.",
         r"Point 1 $(1, 1)$: to $C_1$ $(1, 1)$: $0 + 0 = 0$. To $C_2$ $(3.3, 3.1)$: $(1 - 3.3)^2 + (1 - 3.1)^2 = 5.29 + 4.41 = 9.7$. Nearer: $C_1$."),
    ],
    "23-5b.solution.steps[9].say": [
        (r"Point 2 (1.5, 1.5): to C1: 0.25 + 0.25 = 0.5. To C2: (1.5 - 3.3)^2 + (1.5 - 3.1)^2 = 3.24 + 2.56 = 5.8. Nearer: C1.",
         r"Point 2 $(1.5, 1.5)$: to $C_1$: $0.25 + 0.25 = 0.5$. To $C_2$: $(1.5 - 3.3)^2 + (1.5 - 3.1)^2 = 3.24 + 2.56 = 5.8$. Nearer: $C_1$."),
    ],
    "23-5b.solution.steps[10].say": [
        (r"Point 3 (1, 0.5): to C1: 0 + 0.25 = 0.25. To C2: (1 - 3.3)^2 + (0.5 - 3.1)^2 = 5.29 + 6.76 = 12.05. Nearer: C1.",
         r"Point 3 $(1, 0.5)$: to $C_1$: $0 + 0.25 = 0.25$. To $C_2$: $(1 - 3.3)^2 + (0.5 - 3.1)^2 = 5.29 + 6.76 = 12.05$. Nearer: $C_1$."),
    ],
    "23-5b.solution.steps[11].say": [
        (r"Point 4 (0.8, 1.2): to C1: (0.8 - 1)^2 + (1.2 - 1)^2 = 0.04 + 0.04 = 0.08. To C2: (0.8 - 3.3)^2 + (1.2 - 3.1)^2 = 6.25 + 3.61 = 9.86. Nearer: C1.",
         r"Point 4 $(0.8, 1.2)$: to $C_1$: $(0.8 - 1)^2 + (1.2 - 1)^2 = 0.04 + 0.04 = 0.08$. To $C_2$: $(0.8 - 3.3)^2 + (1.2 - 3.1)^2 = 6.25 + 3.61 = 9.86$. Nearer: $C_1$."),
    ],
    "23-5b.solution.steps[12].say": [
        (r"Point 5 (3.3, 3.1): to C1: (3.3 - 1)^2 + (3.1 - 1)^2 = 5.29 + 4.41 = 9.7. To C2 (its own point): 0. Nearer: C2.",
         r"Point 5 $(3.3, 3.1)$: to $C_1$: $(3.3 - 1)^2 + (3.1 - 1)^2 = 5.29 + 4.41 = 9.7$. To $C_2$ (its own point): $0$. Nearer: $C_2$."),
    ],
    "23-5b.solution.steps[13].say": [
        (r"Worked example for point 6 (2.58, 3.68): to C1, d^2 = (2.58 - 1)^2 + (3.68 - 1)^2 = 2.4964 + 7.1824 = 9.6788; to C2, d^2 = (2.58 - 3.3)^2 + (3.68 - 3.1)^2 = 0.5184 + 0.3364 = 0.8548. Nearer: C2.",
         r"Worked example for point 6 $(2.58, 3.68)$: to $C_1$, $d^2 = (2.58 - 1)^2 + (3.68 - 1)^2 = 2.4964 + 7.1824 = 9.6788$; to $C_2$, $d^2 = (2.58 - 3.3)^2 + (3.68 - 3.1)^2 = 0.5184 + 0.3364 = 0.8548$. Nearer: $C_2$."),
    ],
    "23-5b.solution.steps[14].say": [
        (r"Point 7 (3.5, 2.8): to C1: (3.5 - 1)^2 + (2.8 - 1)^2 = 6.25 + 3.24 = 9.49. To C2: (0.2)^2 + (-0.3)^2 = 0.04 + 0.09 = 0.13. Nearer: C2.",
         r"Point 7 $(3.5, 2.8)$: to $C_1$: $(3.5 - 1)^2 + (2.8 - 1)^2 = 6.25 + 3.24 = 9.49$. To $C_2$: $(0.2)^2 + (-0.3)^2 = 0.04 + 0.09 = 0.13$. Nearer: $C_2$."),
    ],
    "23-5b.solution.steps[15].say": [
        (r"Point 8 (3, 3): to C1: 2^2 + 2^2 = 8. To C2: (-0.3)^2 + (-0.1)^2 = 0.09 + 0.01 = 0.1. Nearer: C2.",
         r"Point 8 $(3, 3)$: to $C_1$: $2^2 + 2^2 = 8$. To $C_2$: $(-0.3)^2 + (-0.1)^2 = 0.09 + 0.01 = 0.1$. Nearer: $C_2$."),
    ],
    "23-5b.solution.steps[16].say": [
        (r"(d^2 and d):", r"($d^2$ and $d$):"),
    ],
    "23-5b.solution.steps[17].say": [
        (r"sqrt(9.7) = 3.1145 and sqrt(0.5) = 0.7071.", r"$\sqrt{9.7} = 3.1145$ and $\sqrt{0.5} = 0.7071$."),
        (r"compare d or d^2.", r"compare $d$ or $d^2$."),
    ],
    "23-5b.solution.steps[18].say": [
        (r"cluster C1 = {1, 2, 3, 4}; cluster C2 = {5, 6, 7, 8}.", r"cluster $C_1 = \{1, 2, 3, 4\}$; cluster $C_2 = \{5, 6, 7, 8\}$."),
    ],
    "23-5b.solution.steps[19].say": [
        (r"C1 = {1, 2, 3, 4} and C2 = {5, 6, 7, 8}.", r"$C_1 = \{1, 2, 3, 4\}$ and $C_2 = \{5, 6, 7, 8\}$."),
    ],
    "23-5b.solution.steps[20].say": [
        (r"x = 1 + 1.5 + 1 + 0.8 = 4.3; y = 1 + 1.5 + 0.5 + 1.2 = 4.2.",
         r"$x = 1 + 1.5 + 1 + 0.8 = 4.3$; $y = 1 + 1.5 + 0.5 + 1.2 = 4.2$."),
    ],
    "23-5b.solution.steps[21].say": [
        (r"New centroid C1 = mean of points 1 to 4: x = (1 + 1.5 + 1 + 0.8) / 4 = 4.3 / 4 = 1.075; y = (1 + 1.5 + 0.5 + 1.2) / 4 = 4.2 / 4 = 1.05. So C1 = (1.075, 1.05).",
         r"New centroid $C_1$ = mean of points 1 to 4: $x = \frac{1 + 1.5 + 1 + 0.8}{4} = \frac{4.3}{4} = 1.075$; $y = \frac{1 + 1.5 + 0.5 + 1.2}{4} = \frac{4.2}{4} = 1.05$. So $C_1 = (1.075, 1.05)$."),
    ],
    "23-5b.solution.steps[22].say": [
        (r"x = 3.3 + 2.58 + 3.5 + 3 = 12.38; y = 3.1 + 3.68 + 2.8 + 3 = 12.58.",
         r"$x = 3.3 + 2.58 + 3.5 + 3 = 12.38$; $y = 3.1 + 3.68 + 2.8 + 3 = 12.58$."),
    ],
    "23-5b.solution.steps[23].say": [
        (r"New centroid C2 = mean of points 5 to 8: x = (3.3 + 2.58 + 3.5 + 3) / 4 = 12.38 / 4 = 3.095; y = (3.1 + 3.68 + 2.8 + 3) / 4 = 12.58 / 4 = 3.145. So C2 = (3.095, 3.145).",
         r"New centroid $C_2$ = mean of points 5 to 8: $x = \frac{3.3 + 2.58 + 3.5 + 3}{4} = \frac{12.38}{4} = 3.095$; $y = \frac{3.1 + 3.68 + 2.8 + 3}{4} = \frac{12.58}{4} = 3.145$. So $C_2 = (3.095, 3.145)$."),
    ],
    "23-5b.solution.steps[24].say": [
        (r"C1 = (1.075, 1.05) and C2 = (3.095, 3.145)", r"$C_1 = (1.075, 1.05)$ and $C_2 = (3.095, 3.145)$"),
    ],
    "23-5b.solution.steps[25].say": [
        (r"Point 4 to C1: (0.8 - 1.075)^2 + (1.2 - 1.05)^2 = 0.0981 against 9.0501 to C2, so C1.",
         r"Point 4 to $C_1$: $(0.8 - 1.075)^2 + (1.2 - 1.05)^2 = 0.0981$ against $9.0501$ to $C_2$, so $C_1$."),
        (r"Point 5 to C2: (3.3 - 3.095)^2 + (3.1 - 3.145)^2 = 0.0441 against 9.1531 to C1, so C2.",
         r"Point 5 to $C_2$: $(3.3 - 3.095)^2 + (3.1 - 3.145)^2 = 0.0441$ against $9.1531$ to $C_1$, so $C_2$."),
    ],
    "23-5b.solution.steps[26].say": [
        (r"assignments: {1, 2, 3, 4} and {5, 6, 7, 8}.", r"assignments: $\{1, 2, 3, 4\}$ and $\{5, 6, 7, 8\}$."),
    ],
    "23-5b.solution.steps[27].say": [
        (r"C1 = {1, 2, 3, 4} with centroid (1.075, 1.05); C2 = {5, 6, 7, 8} with centroid (3.095, 3.145).",
         r"$C_1 = \{1, 2, 3, 4\}$ with centroid $(1.075, 1.05)$; $C_2 = \{5, 6, 7, 8\}$ with centroid $(3.095, 3.145)$."),
    ],
    "23-5b.solution.steps[28].say": [
        (r"C1 = {1, 2, 3, 4} with centroid (1.075, 1.05); C2 = {5, 6, 7, 8} with centroid (3.095, 3.145).",
         r"$C_1 = \{1, 2, 3, 4\}$ with centroid $(1.075, 1.05)$; $C_2 = \{5, 6, 7, 8\}$ with centroid $(3.095, 3.145)$."),
    ],
    "23-5b.solution.steps[29].say": [
        (r"giving C1 = (1.075, 1.05).", r"giving $C_1 = (1.075, 1.05)$."),
        (r"to C1 = {1, 2, 3, 4} and C2 = {5, 6, 7, 8}.", r"to $C_1 = \{1, 2, 3, 4\}$ and $C_2 = \{5, 6, 7, 8\}$."),
    ],
    "23-5b.solution.answer": [
        (r"{1, 2, 3, 4} with centroid (1.075, 1.05) and {5, 6, 7, 8} with centroid (3.095, 3.145).",
         r"$\{1, 2, 3, 4\}$ with centroid $(1.075, 1.05)$ and $\{5, 6, 7, 8\}$ with centroid $(3.095, 3.145)$."),
    ],
    "23-5b.solution.assumptions[0]": [
        (r"observation 1 (1, 1) and observation 5 (3.3, 3.1)", r"observation 1 $(1, 1)$ and observation 5 $(3.3, 3.1)$"),
    ],
    "23-5b.solution.figureHint": [
        (r"marked (1,1) and (3.3,3.1), then the final centroids (1.075,1.05) and (3.095,3.145) marked",
         r"marked $(1,1)$ and $(3.3,3.1)$, then the final centroids $(1.075,1.05)$ and $(3.095,3.145)$ marked"),
    ],
}


def transform(obj, path, used, changed):
    if isinstance(obj, str):
        if path not in EDITS:
            return obj
        s = obj
        for old, new in EDITS[path]:
            n = s.count(old)
            if n == 1:
                s = s.replace(old, new)
            elif n == 0 and new in s:
                pass  # already applied on an earlier run
            else:
                sys.exit(f"{path}: pattern found {n} times: {old[:70]!r}")
        used.add(path)
        if s != obj:
            changed.append(path)
        return s
    if isinstance(obj, list):
        return [transform(v, f"{path}[{i}]", used, changed) for i, v in enumerate(obj)]
    if isinstance(obj, dict):
        return {k: (v if k in SKIP else transform(v, f"{path}.{k}", used, changed)) for k, v in obj.items()}
    return obj


def strings(obj, path, out):
    if isinstance(obj, str):
        out.append((path, obj))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            strings(v, f"{path}[{i}]", out)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in SKIP:
                strings(v, f"{path}.{k}", out)


def main():
    raw = open(PATH, encoding="utf-8").read()
    data = json.loads(raw)
    # Detect the serialisation that round-trips the original byte-for-byte.
    style = None
    for indent in (2, 1, 4):
        for ascii_ in (False, True):
            for nl in ("", "\n"):
                if json.dumps(data, indent=indent, ensure_ascii=ascii_) + nl == raw:
                    style = (indent, ascii_, nl)
                    break
            if style:
                break
        if style:
            break
    if style is None:
        sys.exit("cannot reproduce original JSON formatting; refusing to write")

    before = []
    for k, v in data.items():
        strings(v, k, before)

    used, changed = set(), []
    new = {k: transform(v, k, used, changed) for k, v in data.items()}

    missing = set(EDITS) - used
    if missing:
        sys.exit(f"EDITS keys not found in file (typo?): {sorted(missing)}")

    after = []
    for k, v in new.items():
        strings(v, k, after)
    assert [p for p, _ in before] == [p for p, _ in after]
    for (p, b), (_, a) in zip(before, after):
        if NUM.findall(b) != NUM.findall(a):
            sys.exit(f"number changed at {p}: {NUM.findall(b)} -> {NUM.findall(a)}")
        if a.count("$") % 2:
            sys.exit(f"odd $ count at {p}: {a[:80]!r}")
    if json.dumps(_skip(data), sort_keys=True) != json.dumps(_skip(new), sort_keys=True):
        sys.exit("check/repeat/topic/kind changed")

    indent, ascii_, nl = style
    out = json.dumps(new, indent=indent, ensure_ascii=ascii_) + nl
    with open(PATH, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print(f"strings changed: {len(changed)}")
    for p in changed:
        print("  ", p)
    print("OK")


def _skip(obj):
    """Only the SKIP-key subtrees, to prove they are untouched."""
    out = []

    def walk(o, p):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in SKIP:
                    out.append((p + "." + k, v))
                else:
                    walk(v, p + "." + k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]")
    walk(obj, "")
    return out


if __name__ == "__main__":
    main()
