"""Expand the 14 u2 PYQ solutions for a beginner, without touching any answer or check.

Run:  python packs/ME46327/tools/expand_u2.py
Edits only packs/ME46327/units/u2/pyq-solutions.json.

Per entry: a 'Question type' step first, 1-3 'Basics you need' steps, a 14-mark writing
guide for theory parts, the missing arithmetic inserted before/after existing steps (the
original steps are kept in order and unchanged), and a 'Final answer box' step at the end.
The script refuses to run twice (it detects the 'Question type:' first step) and it checks
that every answer and check is identical to the pre-edit backup.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), "units", "u2", "pyq-solutions.json")
BACKUP = r"C:\Users\ATISHA~1\AppData\Local\Temp\claude\306a57c5b88eb3b1\470d0fac-c66a-4dc7-af0b-cc2c17a06e8c\scratchpad\u2-pre-expand.json"


def S(say, latex=None):
    step = {"say": say}
    if latex:
        step["latex"] = latex
    return step


# ---- shared basics (1-3 per entry, only what the entry uses) ----
BH0 = ("Basics you need (H0 and H1): H0 is the no-change claim we assume true (example: mean = 500, no boost). "
       "H1 is what we want to show (example: mean > 500). We reject H0 only when the data would be very unlikely if H0 were true.")
BTAIL = ("Basics you need (one or two tails): a direction word (boost, increase, reduce, faster, more than) makes the test "
         "one-tailed, and all of alpha sits in that one tail. Words like differs, is not, or changed make it two-tailed, "
         "and alpha is split into two halves (0.025 each side for alpha 0.05).")
BCRIT = ("Basics you need (alpha, critical value, standard error): alpha is the false-alarm risk you choose first (0.05 or 0.01). "
         "The critical value is the z cut-off that leaves alpha in the tail: one-tailed 1.645 (0.05) or 2.326 (0.01); "
         "two-tailed 1.96 (0.05) or 2.576 (0.01). Standard error SE = sigma / sqrt(n) is how much a sample mean usually wobbles. "
         "Example: sigma 10, n 25: SE = 10 / 5 = 2.")
BSE2 = ("Basics you need (standard error of a difference): for two groups with the same known sigma, "
        "SE = sigma x sqrt(1/n1 + 1/n2). Example: sigma 8, n1 = n2 = 10: SE = 8 x sqrt(0.1 + 0.1) = 8 x 0.4472 = 3.58.")
BVAR = ("Basics you need (H0 and H1 for a variance): H0 says sigma^2 = 0.01 (the limit is not broken). "
        "H1 says sigma^2 > 0.01 (too variable). Example: H0 says variance 4, H1 says variance above 4.")
BCHI = ("Basics you need (chi-square statistic): chi2 = (n-1) x s^2 / sigma0^2, with degrees of freedom df = n - 1. "
        "Example: n = 11, s^2 = 4, sigma0^2 = 2: chi2 = 10 x 4 / 2 = 20.")
BUPCHI = ("Basics you need (upper tail): 'exceeds' means only the right tail matters. Reject H0 if chi2 is bigger than the "
          "table value for the given alpha and df. Example: df 19, alpha 0.05 gives 30.14 (given in the question).")
BSAMPLE = ("Basics you need (sample data): a sample is a list x1, x2, ..., xn. The sum adds all of them; n counts them. "
           "Example: 2, 4, 6 has sum 12 and n = 3, so mean = 4.")
BSORT = ("Basics you need (sorting): the median needs the data sorted. Odd n: take the middle value. Even n: average the two "
         "middle values. Example: 1, 3, 5, 9 has median (3+5)/2 = 4.")
BSPREAD = ("Basics you need (spread): deviation = value minus mean. Variance squares each deviation and divides by n-1. "
           "Example: 2 and 4 have mean 3; deviations -1 and 1; squares 1 and 1; variance = 2 / (2-1) = 2.")
BNAN = ("Basics you need (missing values): a missing value is an empty cell, shown as NaN. Most models cannot use NaN, so we must "
        "fill it, drop it, or use a model that accepts it. Example: the ages are 25, blank, 35.")
BMEAN = ("Basics you need (mean, median, mode): mean = sum / count. Median = middle value after sorting. Mode = most frequent value. "
         "Example: 10, 12, 100 has mean 40.67 and median 12, so the mean is pulled up by 100.")
BNEIGH = ("Basics you need (neighbour average): when a gap sits between two known values, a simple fill is the average of the two "
          "neighbours. Example: temperatures 20, gap, 24: (20+24)/2 = 22.")
BMS = ("Basics you need (mean and SD): mean = sum / n. Sample SD = square root of (sum of squared deviations / (n-1)). "
       "Example: 2 and 4: mean 3, deviations -1 and 1, SD = sqrt(2/1) = 1.41.")
BIQR = ("Basics you need (quartiles and IQR): sort the data. For 5 values, Q1 = median of the lower half including the middle value, "
        "Q3 = median of the upper half including the middle value. IQR = Q3 - Q1. Example: 10, 20, 30, 40, 50 gives Q1 = 20, Q3 = 40, IQR = 20.")
BSTD = ("Basics you need (centring and scaling): subtract the mean to move the centre to 0; divide by the SD to make the spread 1. "
        "Example: value 10 with mean 30 and SD 15.81 gives (10 - 30) / 15.81 = -1.2649.")
BCENTRE = ("Basics you need (mean and centring): mean = sum / n. Centring subtracts the mean from each value. "
           "Example: 2, 3, 4, 5 has mean 3.5, so the centred values are -1.5, -0.5, 0.5, 1.5.")
BCOV = ("Basics you need (variance and covariance): variance = sum of squared centred values / (n-1); covariance = sum of products "
        "of the two centred columns / (n-1). Example: the centred X1 values above give variance = (2.25+0.25+0.25+2.25) / 3 = 1.6667.")
BEIG = ("Basics you need (eigenvalue, eigenvector): for a 2x2 matrix C, an eigenvector v and eigenvalue lambda satisfy C v = lambda v. "
        "Find lambda from det(C - lambda I) = 0. The eigenvector of the largest eigenvalue is PC1, the direction of most variance. "
        "Example: C = [[2,0],[0,1]] has eigenvalues 2 and 1.")
BCM = ("Basics you need (class mean and scatter): the class mean is the average point of one class. The scatter S is the sum of "
       "d d^T over the class, where d = point minus class mean. Example: class points (1,1) and (3,1): mean (2,1); d = (-1,0), (1,0); "
       "S = [[2,0],[0,0]].")
BINV = ("Basics you need (2x2 inverse): for [[a,b],[c,d]] the inverse is (1 / (ad - bc)) times [[d,-b],[-c,a]]. "
        "Example: [[4,1],[1,4]] has det 15 and inverse (1/15) [[4,-1],[-1,4]].")
BPROJ = ("Basics you need (projection): the projection of a point onto a unit direction w is the dot product y = w . x. "
         "The threshold is the midpoint of the projected class means. Example: means project to -4 and -10, so threshold = -7.")

# ---- writing guides for 14-mark theory parts ----
W_25_2a = ("How to write Part (i) for 14 marks: one definition line first (errors are wrong decisions). Then 8-12 short points: "
           "Type I, Type II, alpha, beta, power, the 2x2 decision table, what raises power. Add one small example (a drug trial: "
           "a Type I error says the drug works when it does not). Draw the table. End with one closing line.")
W_22_2b = ("How to write it for 14 marks: definition line first (descriptive statistics summarise the sample). Part I (10 marks): "
           "mean, median, mode, variance, MAD, each with its formula and one property line; then one small example worked line by line. "
           "Part II (4 marks): 4-5 plots, one line each on when to use it. Use one table. End with one closing line on what the example shows.")
W_MISS = ("How to write it for 14 marks: one definition line (a missing value is a cell with no value, and models need it handled). "
          "Then 8-12 points: MCAR, MAR, MNAR with an example each; detection; deletion; mean, median, mode, constant fill; time-series fill; "
          "model-based fill; missing-indicator flag; NaN-native models; the training-only rule. Use one table of the example column. "
          "End with one closing line.")
W_SCALE = ("How to write it for 14 marks: definition line first (scaling maps numeric features to a common range or spread). "
           "Then 8-12 points: three reasons (distance, gradient descent, regularisation); each method with its formula; which models "
           "need scaling; the training-only rule. Use one table of the column with every method's values. End with one closing line.")

# ---- question type steps ----
T_25_2a = ("Question type: one-sample z test (sigma known), with a 14-mark theory part on errors, significance and power. "
           "How to recognise it: sigma (population SD) is given, one sample mean, n = 36, 'test at alpha = 0.01', 'does the course boost'. "
           "Method in one line: z = (sample mean - mu0) / (sigma / sqrt n), then compare with the one-tailed critical value 2.326.")
T_22_2a = ("Question type: two-sample z test (known sigma, one-tailed). How to recognise it: two separate groups (formulation 1 and 2), "
           "same known sigma, 10 specimens each, 'reduce', 'should be faster'. Method in one line: z = (mean1 - mean2) / "
           "(sigma x sqrt(1/n1 + 1/n2)), compare with 1.645 or read the P-value.")
T_23_2a = ("Question type: one-sample z test, two-tailed (known sigma, mean against a specification). How to recognise it: "
           "'mean must be 50', sigma given, n = 25, alpha = 0.05, no direction word. Method in one line: z = (sample mean - 50) / "
           "(sigma / sqrt n); reject H0 if |z| > 1.96.")
T_24_2a = ("Question type: chi-square test on a variance (upper tail, normal population). How to recognise it: 'sample variance s^2', "
           "'variance exceeds 0.01', 'assume normal', a chi-square table value given. Method in one line: chi2 = (n-1) s^2 / sigma0^2 "
           "with df = n-1; reject H0 if chi2 is above the critical value.")
T_m26b_1 = ("Question type: one-sample z test, two-tailed (known sigma, average against a claim). How to recognise it: 'average ... "
            "consist of 3000 words', sigma = 500 given, n = 16, alpha = 0.01, two-tailed value 2.576 given. Method in one line: "
            "z = (sample mean - 3000) / (sigma / sqrt n); reject H0 if |z| > 2.576.")
T_22_2b = ("Question type: theory with a worked example: descriptive statistics (centre and spread) and plots. How to recognise it: "
           "'define mean, mode, median, variance, MAD', 'discuss the properties', 'methods or plots for sample data'. Method in one line: "
           "each formula, one small data set worked line by line, the properties, then the plots.")
T_MISS = ("Question type: theory with examples: missing values (types, detection, handling). How to recognise it: 'handle missing values', "
          "'discuss the ways to handle missing data', 'with suitable examples'. Method in one line: name MCAR, MAR and MNAR, then "
          "deletion and imputation, each with a tiny example.")
T_SCALE = ("Question type: theory with worked numbers: feature scaling (why, and the methods). How to recognise it: 'what is feature "
           "scaling and why', 'different methods of scaling', 'a worked number for each'. Method in one line: three reasons, then the "
           "scalers applied to one column.")
T_25_2b = ("Question type: PCA (principal component analysis) on a small 2-D data set, reduced to 1-D. How to recognise it: 'goals of PCA', "
           "'reduce the dimension from two to one', a table with two features and four samples. Method in one line: centre the data, "
           "covariance matrix, eigenvector of the largest eigenvalue (PC1), then project each sample onto PC1.")
T_m26_2 = ("Question type: LDA (Fisher linear discriminant) for two classes, then classify a test point. How to recognise it: "
           "'training data for two classes', 'compute the LDA projection', 'classify the point'. Method in one line: class means, "
           "within-class scatter Sw, w = Sw^-1 (m1 - m2), project the means and the test point, compare with the midpoint threshold.")

# ---- final answer boxes ----
F_25_2a = ("Final answer box: Part (i) Type I = alpha, Type II = beta, power = 1 - beta. Part (ii) z = 3.00 > 2.326, reject H0: "
           "the course significantly boosts SAT scores at alpha = 0.01.")
F_22_2a = "Final answer box: z = 2.52 (2.5156), P = 0.0059 < 0.05, reject H0. The new ingredient significantly reduces drying time."
F_23_2a = "Final answer box: z = 3.25 > 1.96 (two-tailed, alpha 0.05), reject H0. The mean burning rate is not 50 cm/s; it is higher."
F_24_2a = ("Final answer box: chi2 = 29.07 < 30.14 (df 19, alpha 0.05), fail to reject H0. "
           "No significant evidence that the variance exceeds 0.01.")
F_m26b_1 = "Final answer box: z = 3.776 > 2.576 (two-tailed, alpha 0.01), reject H0. The average lecture is not 3000 words; it is longer."
F_22_2b = ("Final answer box: example (2, 4, 4, 6, 9): mean 5, median 4, mode 4, sample variance 7, MAD 2. The mean moves with outliers, "
           "the median does not; variance is in squared units, MAD in the data's units.")
F_MISS = ("Final answer box: MCAR, MAR, MNAR with examples; detect with isnull().sum(); mean fill 30 for ages 25, 30, 35; median 12 is the "
          "safer fill for 10, 12, 100; interpolation gives 22 for 20, NaN, 24.")
F_SCALE = ("Final answer box: for x = 10 in 10 to 50: min-max 0, z-score -1.2649, robust -1, unit-vector 0.1348, log10 gives 1. "
           "Scaling makes features comparable; tree models do not need it.")
F_25_2b = ("Final answer box: PC1 = (0.4472, 0.8944); 1-D values -3.3541, -1.1180, 1.1180, 3.3541; PC1 keeps 100% of the variance "
           "because X2 = 2 X1.")
F_m26_2 = ("Final answer box: unit w = (-0.7322, -0.6811); projected means -4.6939 and -10.5741; threshold -7.6340; test point (5,6) "
           "projects to -7.7476, below the threshold and nearer class 2: CLASS 2.")


def expand(D, qid, typ, basics, writing=None, before=None, after=None, final=None):
    e = D[qid]
    steps = e["solution"]["steps"]
    if steps and steps[0].get("say", "").startswith("Question type:"):
        raise SystemExit("already expanded, refusing to run twice: " + qid)
    new = [S(typ)] + [S(b) for b in basics]
    if writing:
        new.append(S(writing))
    for i, st in enumerate(steps):
        new += (before or {}).get(i, [])
        new.append(st)
        new += (after or {}).get(i, [])
    if final:
        new.append(S(final))
    e["solution"]["steps"] = new


def build(D):
    # 25-2a: one-sample z (two-tailed/one-tailed), theory part (i) written as a 14-mark answer
    expand(D, "25-2a", T_25_2a, [BH0, BTAIL, BCRIT], writing=W_25_2a,
           before={9: [S("sqrt(36): because 6 x 6 = 36, so sqrt(n) = 6.", r"$$\sqrt{36}=6$$")],
                   11: [S("50 / 16.67: 16.67 x 3 = 50.01, which is about 50, so z is about 3.00.", r"$$\frac{50}{16.67}\approx3.00$$")]},
           after={9: [S("100 / 6 = 16.67: because 6 x 16 = 96, the rest is 4, and 4 / 6 = 0.67.", r"$$\frac{100}{6}=16+\frac{4}{6}=16.67$$")]},
           final=F_25_2a)

    # 22-2a: two-sample z test, one-tailed
    expand(D, "22-2a", T_22_2a, ["Basics you need (H0 and H1 for two groups): H0 says the two means are equal (no effect). "
                                 "H1 says the one we expect is bigger, here mu1 > mu2 (the standard is slower, so the new ingredient cuts time).",
                                 BTAIL, BSE2],
           before={4: [S("1/10 + 1/10 = 0.1 + 0.1 = 0.2.", r"$$\frac{1}{10}+\frac{1}{10}=0.2$$"),
                       S("sqrt(0.2) = 0.4472, because 0.4472 x 0.4472 = 0.2 (rounded).", r"$$\sqrt{0.2}=0.4472$$")],
                   6: [S("9 / 3.5777: 3.5777 x 2.5 = 8.9443, leaving 0.0557; 0.0557 / 3.5777 = 0.0156. So z = 2.5156.",
                         r"$$\frac{9}{3.5777}=2.5+0.0156=2.5156$$")],
                   7: [S("P-value = area beyond z in the upper tail = 1 - Phi(z). From the normal table Phi(2.52) = 0.994132, so P = 0.005868.")]},
           after={4: [S("8 x 0.447214 = 3.5777 (use more digits so the rounding stays right).", r"$$8\times0.447214=3.5777$$")]},
           final=F_22_2a)

    # 23-2a: one-sample z, two-tailed
    expand(D, "23-2a", T_23_2a, [BH0, BTAIL, BCRIT],
           before={4: [S("sqrt(25) = 5, because 5 x 5 = 25.", r"$$\sqrt{25}=5$$")],
                   6: [S("1.3 / 0.4: 0.4 x 3 = 1.2, the rest is 0.1; 0.1 / 0.4 = 0.25, so z = 3.25.",
                         r"$$\frac{1.3}{0.4}=\frac{13}{4}=3.25$$")],
                   8: [S("Two-tailed rule: |z| = 3.25 is bigger than 1.96 (the minus sign is ignored), so it falls in a rejection region.")]},
           after={4: [S("2 / 5 = 0.4, because 5 x 0.4 = 2.", r"$$\frac{2}{5}=0.4$$")]},
           final=F_23_2a)

    # 24-2a: chi-square on a variance
    expand(D, "24-2a", T_24_2a, [BVAR, BCHI, BUPCHI],
           before={4: [S("Multiply: 0.0153 x 20 = 0.306, then take away one 0.0153: 0.306 - 0.0153 = 0.2907 (this is 19 x 0.0153).",
                         r"$$19\times0.0153=0.306-0.0153=0.2907$$")],
                   5: [S("Divide by 0.01: moving the decimal point 2 places to the right gives 0.2907 / 0.01 = 29.07.",
                         r"$$\frac{0.2907}{0.01}=29.07$$")]},
           final=F_24_2a)

    # m26b-1: one-sample z, two-tailed, alpha 0.01
    expand(D, "m26b-1", T_m26b_1, [BH0, BTAIL, BCRIT],
           before={4: [S("sqrt(16) = 4, because 4 x 4 = 16.", r"$$\sqrt{16}=4$$")],
                   6: [S("472 / 125: 125 x 3 = 375, the rest is 97; 97 / 125 = 0.776. So z = 3.776.",
                         r"$$\frac{472}{125}=3+\frac{97}{125}=3.776$$")],
                   8: [S("|3.776| = 3.776 is bigger than 2.576, so reject H0 (two-tailed, alpha 0.01).")]},
           after={5: [S("Check: 3000 + 472 = 3472.")]},
           final=F_m26b_1)

    # 22-2b: descriptive statistics, theory with worked example
    expand(D, "22-2b", T_22_2b, [BSAMPLE, BSORT, BSPREAD], writing=W_22_2b,
           before={5: [S("Add left to right: 2 + 4 = 6, 6 + 4 = 10, 10 + 6 = 16, 16 + 9 = 25. Mean = 25 / 5 = 5.",
                         r"$$2+4+4+6+9=25$$")],
                   6: [S("Sorted list: 2, 4, 4, 6, 9 (n = 5 is odd). The middle position is (5+1)/2 = 3, so the median is the 3rd value, 4.")],
                   8: [S("Deviation = value - mean: 2-5 = -3, 4-5 = -1, 4-5 = -1, 6-5 = 1, 9-5 = 4. Add: -3-1-1+1+4 = 0.")],
                   9: [S("Squares: (-3)^2 = 9, (-1)^2 = 1, 1, 1^2 = 1, 4^2 = 16. Add: 9+1+1+1+16 = 28.",
                         r"$$9+1+1+1+16=28$$")],
                   10: [S("Absolute deviations: |-3| = 3, |-1| = 1, 1, 1, 4. Add: 3+1+1+1+4 = 10.",
                          r"$$3+1+1+1+4=10$$")]},
           final=F_22_2b)

    # missing values (four entries, same theory)
    for qid in ("25-3b", "23-2b", "24-2b", "m25b-1"):
        expand(D, qid, T_MISS, [BNAN, BMEAN, BNEIGH], writing=W_MISS,
               before={8: [S("Add the observed ages: 25 + 30 + 35 = 90. Count = 3, so 90 / 3 = 30.", r"$$\frac{90}{3}=30$$")],
                       9: [S("Add: 10 + 12 + 100 = 122. Divide by 3: 122 / 3 = 40.67 (3 x 40 = 120, the rest is 2, and 2/3 = 0.67).",
                             r"$$\frac{122}{3}=40.67$$"),
                           S("Median: sorted 10, 12, 100 has the middle value 12.")],
                       11: [S("Add: 20 + 24 = 44. Divide by 2: 44 / 2 = 22, the midpoint of the gap.",
                              r"$$\frac{20+24}{2}=\frac{44}{2}=22$$")]},
               final=F_MISS)

    # feature scaling (two entries, same theory)
    for qid in ("23-3b", "24-4a"):
        expand(D, qid, T_SCALE, [BMS, BIQR, BSTD], writing=W_SCALE,
               before={4: [S("Sum = 10 + 20 + 30 + 40 + 50 = 150, mean = 150 / 5 = 30. Deviations: -20, -10, 0, 10, 20. "
                             "Squares: 400, 100, 0, 100, 400. Sum = 1000.",
                             r"$$\sum(x_i-30)^2=400+100+0+100+400=1000$$")],
                       5: [S("10 / 40 = 0.25, because 40 x 0.25 = 10. Subtract the min (10) first, then divide by the range (40).")],
                       6: [S("Subtract the mean first: 10 - 30 = -20. Then divide by 15.81: 15.81 x 1.2649 = 20.00, so z = -1.2649 "
                             "(negative because 10 is below the mean).")],
                       7: [S("Median = 30. Quartiles: Q1 = 20 (median of 10, 20, 30), Q3 = 40 (median of 30, 40, 50). IQR = 40 - 20 = 20. "
                             "Then 10 - 30 = -20, and -20 / 20 = -1.")],
                       8: [S("Max-abs: divide each value by 50: 10/50 = 0.2, 20/50 = 0.4, 30/50 = 0.6, 40/50 = 0.8, 50/50 = 1.0.")],
                       9: [S("sqrt(5500): 10^2 + 20^2 + 30^2 + 40^2 + 50^2 = 100 + 400 + 900 + 1600 + 2500 = 5500. "
                             "sqrt(5500) = 74.16 (74.16 x 74.16 is about 5500).", r"$$\sqrt{5500}\approx74.16$$")],
                       10: [S("log10(20): 10^1.3 = 19.95, so 1.3010 gives about 20.")]},
               after={4: [S("sqrt(250) = 15.81, because 15.81 x 15.81 = 249.96, which is close to 250.",
                            r"$$\sqrt{250}\approx15.81$$")]},
               final=F_SCALE)

    # 25-2b: PCA
    expand(D, "25-2b", T_25_2b, [BCENTRE, BCOV, BEIG],
           before={1: [S("Sums: 2 + 3 + 4 + 5 = 14, and 14 / 4 = 3.5. For X2: 4 + 6 + 8 + 10 = 28, and 28 / 4 = 7.")],
                   3: [S("Squares for X1: (-1.5)^2 = 2.25, (-0.5)^2 = 0.25, 0.5^2 = 0.25, 1.5^2 = 2.25. For X2: 9, 1, 1, 9. "
                         "Products X1 x X2: (-1.5)(-3) = 4.5, (-0.5)(-1) = 0.5, 0.5 x 1 = 0.5, 1.5 x 3 = 4.5."),
                       S("Divide by n-1 = 3: 5/3 = 1.6667 (var X1), 20/3 = 6.6667 (var X2), 10/3 = 3.3333 (cov).")],
                   5: [S("Factor lambda out: lambda (lambda - 25/3) = 0. A product is zero when one factor is zero, "
                         "so lambda = 0 or lambda = 25/3 = 8.3333.", r"$$\lambda(\lambda-\tfrac{25}{3})=0$$")],
                   6: [S("Row 1 of (C - 8.3333 I) v = 0: (1.6667 - 8.3333) v1 + 3.3333 v2 = 0, so -6.6667 v1 + 3.3333 v2 = 0. "
                         "Then 3.3333 v2 = 6.6667 v1, so v2 = 2 v1. Choose v1 = 1, v2 = 2.")],
                   7: [S("Length: sqrt(1^2 + 2^2) = sqrt(5) = 2.2361. Divide each entry: 1 / 2.2361 = 0.4472; 2 / 2.2361 = 0.8944.",
                         r"$$\frac{1}{\sqrt5}=0.4472,\quad\frac{2}{\sqrt5}=0.8944$$")],
                   8: [S("Use more digits: 0.447214 x 1.5 = 0.670820; 0.894427 x 3 = 2.683281. z1 = -0.670820 - 2.683281 = -3.354102, "
                         "which rounds to -3.3541.")],
                   9: [S("Sample 2: 0.4472 x (-0.5) = -0.2236; 0.8944 x (-1) = -0.8944. Sum = -1.1180.")],
                   10: [S("Sample 3: 0.4472 x 0.5 = 0.2236; 0.8944 x 1 = 0.8944. Sum = 1.1180.")],
                   11: [S("Sample 4: 0.4472 x 1.5 = 0.6708; 0.8944 x 3 = 2.6833; sum = 3.3541. "
                          "Check: -3.3541 - 1.1180 + 1.1180 + 3.3541 = 0.")],
                   12: [S("Squares: 3.3541^2 = 11.25; 1.1180^2 = 1.25. Then 2 x 11.25 + 2 x 1.25 = 22.5 + 2.5 = 25.",
                          r"$$2(11.25)+2(1.25)=25$$")]},
           after={4: [S("Multiply out: (5/3)(20/3) = 100/9 and (10/3)^2 = 100/9, so they cancel. The middle term is "
                        "-(5/3 + 20/3) lambda = -(25/3) lambda.", r"$$\lambda^2-\tfrac{25}{3}\lambda=0$$")]},
           final=F_25_2b)

    # m26-2: LDA
    expand(D, "m26-2", T_m26_2, [BCM, BINV, BPROJ],
           before={0: [],
                   1: [S("Class 1 deviations from m1 = (3, 3.6667): (2,3) gives (2-3, 3-3.6667) = (-1, -0.6667); "
                         "(3,3) gives (0, -0.6667); (4,5) gives (1, 1.3333).")],
                   2: [S("Class 2 deviations from m2 = (7, 8): (6,8) gives (-1, 0); (7,9) gives (0, 1); (8,7) gives (1, -1).")],
                   3: [S("Add entry by entry: 2 + 2 = 4 (top left), 2 + (-1) = 1 (off-diagonal), 2.6667 + 2 = 4.6667 (bottom right).")],
                   4: [S("det(Sw) = 4 x 4.6667 - 1 x 1 = 18.6667 - 1 = 17.6667.", r"$$\det S_w=4(4.6667)-1=17.6667$$")],
                   6: [S("Use more digits (0.264151, -0.056604, 0.226415) to avoid rounding drift. First entry: 0.264151 x (-4) = -1.056604; "
                         "(-0.056604) x (-4.333333) = 0.245284; sum = -0.811320, which is -0.8113. Second entry: (-0.056604) x (-4) = 0.226415; "
                         "0.226415 x (-4.333333) = -0.981132; sum = -0.754717, which is -0.7547.")],
                   7: [S("Squares: 43^2 = 1849 and 40^2 = 1600. Sum = 3449, so the length is sqrt(3449) = 58.7282.",
                         r"$$\sqrt{3449}=58.7282$$")],
                   8: [S("-43 x 3 = -129; -40 x 3.6667 = -146.6667; total = -275.6667.")],
                   9: [S("-43 x 7 = -301; -40 x 8 = -320; total = -621.")],
                   10: [S("Add the two projected means: -4.6939 + (-10.5741) = -15.2680. Divide by 2: -15.2680 / 2 = -7.6340.")],
                   11: [S("-43 x 5 = -215; -40 x 6 = -240; total = -455. Divide by 58.7282: -455 / 58.7282 = -7.7476.")],
                   13: [S("Distance rule: distance = |point - projected mean|. The smaller distance is the nearer class.")]},
           after={1: [S("Squares and products: d1^2 = 1 + 0 + 1 = 2; d1 d2 = 0.6667 + 0 + 1.3333 = 2; "
                        "d2^2 = 0.4444 + 0.4444 + 1.7778 = 2.6667.")],
                  2: [S("Squares and products: d1^2 = 1 + 0 + 1 = 2; d1 d2 = 0 + 0 + (1)(-1) = -1; d2^2 = 0 + 1 + 1 = 2.")],
                  4: [S("Inverse rule: swap the diagonal, make the off-diagonal negative, divide by det. 4.6667 / 17.6667 = 0.2642; "
                        "-1 / 17.6667 = -0.0566; 4 / 17.6667 = 0.2264.")],
                  7: [S("Divide each: 43 / 58.7282 = 0.7322; 40 / 58.7282 = 0.6811. Both stay negative.")]},
           final=F_m26_2)


def main():
    orig = json.load(open(BACKUP, encoding="utf-8"))
    D = json.load(open(PATH, encoding="utf-8"))
    before_counts = {k: len(v["solution"]["steps"]) for k, v in D.items()}
    build(D)
    after_counts = {k: len(v["solution"]["steps"]) for k, v in D.items()}

    assert set(D) == set(orig) and len(D) == 14, "entry set changed"
    ok = True
    for k in D:
        if D[k]["solution"].get("answer") != orig[k]["solution"].get("answer"):
            ok = False; print("ANSWER CHANGED", k)
        if D[k].get("check") != orig[k].get("check"):
            ok = False; print("CHECK CHANGED", k)
        for st in D[k]["solution"]["steps"]:
            assert set(st) <= {"say", "latex"}, (k, st)
            assert "\n" not in st["say"] and "\t" not in st["say"], k
        # original steps must still appear, in order
        orig_says = [s["say"] for s in orig[k]["solution"]["steps"]]
        new_says = [s["say"] for s in D[k]["solution"]["steps"] if s["say"] in set(orig_says)]
        assert new_says == orig_says, ("original step order broken", k)
        assert D[k]["solution"]["steps"][0]["say"].startswith("Question type:"), k
        assert D[k]["solution"]["steps"][-1]["say"].startswith("Final answer box:"), k
        nb = sum(1 for s in D[k]["solution"]["steps"] if s["say"].startswith("Basics you need"))
        assert 1 <= nb <= 3, (k, nb)
    print("answers unchanged:", ok)
    if not ok:
        sys.exit(1)

    n = len(D)
    print("entries expanded:", n)
    print("avg steps before: %.1f  after: %.1f" % (sum(before_counts.values()) / n, sum(after_counts.values()) / n))
    for k in D:
        print("  %-8s %3d -> %3d" % (k, before_counts[k], after_counts[k]))

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, indent=1)
    print("written:", PATH)


if __name__ == "__main__":
    main()
