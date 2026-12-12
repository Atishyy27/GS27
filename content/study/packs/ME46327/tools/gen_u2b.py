"""Writes the Unit 2 part-b files for ME46327 (owner: part-b writer).

  units/u2/pyq-solutions.part-b.json   8 entries: 23-2b 23-3b 24-2b 24-4a 25-2b 25-3b m25b-1 m26-2
  units/u2/topic-3.json                u2-t3 missing values and feature scaling
  units/u2/topic-4.json                u2-t4 PCA and LDA

Run:  python packs/ME46327/tools/gen_u2b.py
Numbers come from ref-answers.json (25-2b PCA, m26-2 LDA) and were re-derived with numpy.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
U2 = os.path.join(os.path.dirname(HERE), "units", "u2")


def chk(name, py, expect, tol):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


HEAD_NOTE = "first/newest appearance; repeats point here"

# =====================================================================
# MISSING VALUES  (head 25-3b; 23-2b, 24-2b, m25b-1 are exact copies)
# =====================================================================
MISSING_SOLUTION = {
    "asks": "Name the three types of missing data with an example each, then the ways to handle missing values, with a suitable example for each.",
    "terms": [
        {"t": "Missing value", "d": "A cell with no recorded value (NaN, blank, or a code such as -999)."},
        {"t": "Imputation", "d": "Filling a missing cell with an estimated value."},
        {"t": "Listwise deletion", "d": "Dropping every row that has at least one missing cell."},
    ],
    "given": [
        "Ages 25, NaN, 30, 35 (one column, one missing cell)",
        "Incomes 10, NaN, 12, 100",
        "Temperatures 20, NaN, 24 (in time order)",
    ],
    "find": ["the three types with an example each", "the fill value for each example", "which method fits which situation"],
    "formulas": [
        {"name": "Mean imputation", "latex": r"$$\hat{x}=\frac{1}{m}\sum_{i=1}^{m}x_i$$", "where": "sum over the m observed (non-NaN) values only"},
        {"name": "Median imputation", "latex": r"$$\hat{x}=\text{middle value of the sorted observed data}$$", "where": "average of the two middle values if m is even"},
        {"name": "Linear interpolation", "latex": r"$$\hat{x}=\frac{x_{\text{before}}+x_{\text{after}}}{2}$$", "where": "equal time gap on both sides of the NaN"},
    ],
    "why": "Most models cannot take NaN, and the right fix depends on WHY the value is missing. Deleting is simplest but loses data and biases results when the missingness is not random. Filling keeps the rows, but a filled value is a guess, so the method must match the pattern in the data.",
    "steps": [
        {"say": "Define: missing values are cells with no value (NaN, blank, or a placeholder such as -999). Most ML models cannot use NaN, so they must be handled first."},
        {"say": "Type 1, MCAR (missing completely at random): the chance a value is missing is unrelated to any data. Example: a sensor loses a few readings because of a random power dip."},
        {"say": "Type 2, MAR (missing at random): missingness depends on OTHER observed columns, not on the missing value itself. Example: older people skip the income question more often, and age is recorded for everyone."},
        {"say": "Type 3, MNAR (missing not at random): missingness depends on the missing value itself. Example: people with high income skip the income question, so the missing incomes are mostly large."},
        {"say": "Detect: df.isnull().sum() gives the NaN count per column; df.isnull().mean() * 100 gives the % missing; df.info() shows non-null counts; sns.heatmap(df.isnull()) or missingno.matrix(df) shows where and how the gaps cluster."},
        {"say": "Deletion (simple, loses data): listwise deletion df.dropna() removes any row with a NaN. Use it when only a small % of rows is missing and the data is MCAR. Pairwise deletion uses, for each calculation, only the rows complete for that pair (pandas df.corr() does this). Drop a column with df.drop(columns=['c']) when most of it is missing (rule of thumb: more than about half) or it is useless."},
        {"say": "Simple imputation: MEAN for numeric data without outliers; MEDIAN for numeric data with outliers or skew; MODE (most frequent value) for categories; CONSTANT (0, or 'unknown') when the fact of missingness means something."},
        {"say": "Table of the example column:", "latex": r"$$\begin{array}{|c|} \hline \text{Age} \\ \hline 25 \\ \text{NaN} \\ 30 \\ 35 \\ \hline \end{array}$$"},
        {"say": "Mean fill: the mean of the observed ages is (25+30+35)/3 = 30, so NaN becomes 30.", "latex": r"$$\hat{x}=\frac{25+30+35}{3}=30$$"},
        {"say": "Why median for skewed data: incomes 10, NaN, 12, 100. Mean of observed = (10+12+100)/3 = 40.67, pulled up by 100. Median of 10, 12, 100 = 12, the safer fill.", "latex": r"$$\text{mean}=\frac{10+12+100}{3}=40.67,\qquad \text{median}=12$$"},
        {"say": "Code: df['age'] = df['age'].fillna(df['age'].mean()); df = df.fillna(df.mean(numeric_only=True)); sklearn: SimpleImputer(strategy='mean' | 'median' | 'most_frequent' | 'constant')."},
        {"say": "Time series (order matters): forward fill df.ffill() copies the last seen value down; backward fill df.bfill() copies the next value up; linear interpolation df.interpolate(method='linear') draws a straight line between the neighbours. Temperatures 20, NaN, 24 give (20+24)/2 = 22.", "latex": r"$$\hat{x}=\frac{20+24}{2}=22$$"},
        {"say": "Model-based imputation: (a) regression imputation: fit the column with gaps on the other columns using complete rows, then predict the missing cells. (b) KNN imputation: find the k nearest rows on the other features (scale them first) and fill with their mean; sklearn KNNImputer(n_neighbors=5). (c) MICE / iterative imputation: model each column with gaps from the others and cycle round the columns until the values settle; sklearn IterativeImputer (needs from sklearn.experimental import enable_iterative_imputer)."},
        {"say": "Missing-indicator flag: before filling, add is_missing = df['age'].isnull().astype(int) (1 = was missing). The model can then learn that missingness itself carries information, which matters for MNAR. sklearn: SimpleImputer(add_indicator=True)."},
        {"say": "Algorithms that handle NaN: XGBoost, LightGBM and sklearn HistGradientBoosting learn a default branch for NaN at each split, so no imputation is needed. Linear and logistic regression, KNN, SVM and neural nets need imputation first."},
        {"say": "Practice rule: fit the imputer on the training split only, then transform the test split. Fitting on all the data leaks test information into training."},
    ],
    "answer": "Types: MCAR (random), MAR (depends on observed columns), MNAR (depends on the missing value itself), each with an example. Detect with isnull().sum() and a heatmap. Handle by deletion (small and MCAR only), simple fill (mean, median, mode, constant), time-series fill (ffill, bfill, interpolation: 22 for 20 and 24), model-based fill (regression, KNN, MICE), a missing-indicator flag, or NaN-native tree models. Worked: mean of 25, 30, 35 = 30.",
    "checklist": [
        "MCAR, MAR and MNAR each defined, each with its own example",
        "detection named: isnull counts and a heatmap",
        "deletion: listwise, pairwise, drop column, each with WHEN to use it",
        "mean, median, mode, constant with the worked 25, NaN, 30, 35 -> 30",
        "ffill, bfill, interpolation with the 22 example",
        "regression, KNN and MICE named as model-based imputation",
        "missing-indicator flag and NaN-native tree algorithms",
    ],
    "assumptions": [
        "Mean and median fills use only the observed values; NaN is not counted.",
        "Dropping a column above about half missing is a rule of thumb, not a fixed law; say so in the exam.",
        "The example ages, incomes and temperatures are illustrative; the question asks for examples.",
    ],
    "explain": [
        "Missing data has a cause. The type (MCAR, MAR, MNAR) tells you whether a simple fill is safe.",
        "Mean is the centre of symmetric data. One outlier such as 100 drags it up, so the median is safer for skewed data.",
        "Time-series data has an order, so use the neighbours (ffill, interpolation), not the column mean.",
        "A missing-indicator flag keeps the fact that a value was missing, which can itself predict the target.",
    ],
    "examTip": "Write the three types as headings with one named example each: the examples earn the marks. Slips: dividing the mean by 4 (the NaN row counted) instead of 3; calling one fill 'the best' without saying when.",
    "figureHint": "Draw the table 25 | NaN | 30 | 35, circle the NaN, arrow to 30, label 'mean of observed = (25+30+35)/3 = 30'.",
}

MISSING_CHECK = [
    chk("mean of observed ages", "(25+30+35)/3", 30, 0.0001),
    chk("mean of incomes 10, 12, 100", "(10+12+100)/3", 40.6667, 0.0001),
    chk("interpolated temperature", "(20+24)/2", 22, 0.0001),
]

MISSING_HEAD = {
    "topic": "u2-t3",
    "kind": "mixed",
    "repeat": {"type": "none", "of": None, "note": HEAD_NOTE},
    "solution": MISSING_SOLUTION,
    "check": MISSING_CHECK,
}


def child_of_missing(note, tip=None):
    e = copy.deepcopy(MISSING_HEAD)
    e["repeat"] = {"type": "exact", "of": "25-3b", "note": note}
    if tip:
        e["solution"]["examTip"] = tip
    return e


# =====================================================================
# FEATURE SCALING  (head 24-4a; 23-3b is an exact copy)
# =====================================================================
SCALING_SOLUTION = {
    "asks": "Say what feature scaling is, why it matters, and the main methods, with a worked number for each method on one column.",
    "terms": [
        {"t": "Feature scaling", "d": "Changing the range or spread of a numeric feature so that features with large units do not dominate."},
        {"t": "s (sample SD)", "d": "Square root of the sum of squared deviations divided by n-1 (pack convention; see assumptions)."},
        {"t": "IQR", "d": "Interquartile range Q3 - Q1: the spread of the middle 50 percent."},
    ],
    "given": ["One column x = 10, 20, 30, 40, 50 (n = 5)"],
    "find": ["min-max, z-score, robust, max-abs, unit-vector and log values of x"],
    "formulas": [
        {"name": "Min-max", "latex": r"$$x'=\frac{x-x_{\min}}{x_{\max}-x_{\min}}$$", "where": "x' lies in [0, 1]"},
        {"name": "Z-score (standardisation)", "latex": r"$$z=\frac{x-\bar{x}}{s}$$", "where": "mean 0 and SD 1 after scaling"},
        {"name": "Robust", "latex": r"$$x'=\frac{x-\text{median}}{Q_3-Q_1}$$", "where": "median and IQR ignore outliers"},
        {"name": "Max-abs", "latex": r"$$x'=\frac{x}{\max|x|}$$", "where": "range [-1, 1]; zeros stay zero"},
        {"name": "Unit vector (L2)", "latex": r"$$x'=\frac{x}{\|x\|},\qquad \|x\|=\sqrt{\textstyle\sum x_i^2}$$", "where": "divide by the length of the vector"},
        {"name": "Log transform", "latex": r"$$x'=\log_{10}x$$", "where": "needs x > 0; squashes long right tails"},
    ],
    "why": "Distance-based models (KNN, K-means, SVM) add up squared differences, so a feature in large units (income in rupees) swamps one in small units (height in cm). Gradient descent zig-zags when the features have very different scales, and ridge or lasso penalise a coefficient on a large-unit feature too lightly. Scaling puts every feature on a fair ruler.",
    "steps": [
        {"say": "What: feature scaling maps each numeric column to a common range or spread. Min-max, standardisation, robust, max-abs and unit-vector scaling are the usual forms; a log transform handles skewed positive values."},
        {"say": "Why (1), distance-based models: KNN, K-means and SVM use Euclidean distance. Height in cm (150 to 190) and income in rupees (20000 to 90000) give the income differences almost all the weight. After scaling, both features count."},
        {"say": "Why (2), gradient descent: with unequal scales the loss contours are long thin ellipses, one learning rate fits one weight but not the other, and the path zig-zags. Scaled features give round contours and faster convergence."},
        {"say": "Why (3), regularisation: ridge and lasso penalise the size of every coefficient equally. A feature with large units needs a small coefficient, so it is penalised less without reason. Scale first so the penalty is fair."},
        {"say": "Worked column x = 10, 20, 30, 40, 50. Min = 10, max = 50, mean = 30, median = 30, Q1 = 20, Q3 = 40, IQR = 20. Sum of squared deviations = 400+100+0+100+400 = 1000, so the sample SD is:", "latex": r"$$s=\sqrt{\frac{1000}{5-1}}=\sqrt{250}=15.81$$"},
        {"say": "Min-max to [0, 1]: x' = (x - min)/(max - min). Example x = 20: (20-10)/(50-10) = 0.25. All values: 0, 0.25, 0.5, 0.75, 1. Use when the bounds are known (pixels 0-255, neural net inputs). Sensitive to outliers.", "latex": r"$$x'=\frac{20-10}{40}=0.25 \;\Rightarrow\; 0,\ 0.25,\ 0.5,\ 0.75,\ 1$$"},
        {"say": "Standardisation (z-score): z = (x - mean)/s. Example x = 10: (10-30)/15.81 = -1.2649. All values: -1.2649, -0.6325, 0, 0.6325, 1.2649 (mean 0, SD 1). The default for linear, logistic, SVM and PCA.", "latex": r"$$z=\frac{10-30}{15.81}=-1.2649$$"},
        {"say": "Robust scaling: x' = (x - median)/IQR. Example x = 10: (10-30)/20 = -1. All values: -1, -0.5, 0, 0.5, 1. Median and IQR ignore outliers, so use it when a column has extreme values.", "latex": r"$$x'=\frac{10-30}{20}=-1$$"},
        {"say": "Max-abs scaling: x' = x / max|x| = x/50. Values 0.2, 0.4, 0.6, 0.8, 1.0. Keeps zeros as zeros, so it suits sparse data."},
        {"say": "Unit-vector (L2) normalisation: x' = x / ||x||. ||x|| = sqrt(10^2+20^2+30^2+40^2+50^2) = sqrt(5500) = 74.16. Values 0.1348, 0.2697, 0.4045, 0.5394, 0.6742. In practice it is applied per sample (per row), e.g. for text and cosine similarity; here the whole column is treated as one vector.", "latex": r"$$x'=\frac{10}{\sqrt{5500}}=\frac{10}{74.16}=0.1348$$"},
        {"say": "Log transform: x' = log10(x). Values 1, 1.3010, 1.4771, 1.6021, 1.6990. Compresses long right tails such as income or counts; x must be positive.", "latex": r"$$x'=\log_{10}20=1.3010$$"},
        {"say": "Which models need scaling: YES for KNN, K-means, SVM, PCA, gradient-descent linear and logistic regression, ridge, lasso and neural nets. NO for decision trees, random forest and gradient boosting: they split one feature at a time, and a monotone scaling does not change the splits."},
        {"say": "Practice: fit the scaler on the training data only, then transform the test data: scaler.fit(X_train); scaler.transform(X_test). sklearn names: MinMaxScaler, StandardScaler, RobustScaler, MaxAbsScaler, Normalizer."},
    ],
    "answer": "Scaling makes numeric features comparable, which matters for distance-based models, gradient descent and regularisation. Methods on x = 10..50: min-max 0, 0.25, 0.5, 0.75, 1; z-score -1.2649 (x=10); robust -1 (x=10); max-abs 0.2 to 1; unit vector 0.1348 (x=10); log10 1 to 1.6990. Trees do not need scaling.",
    "checklist": [
        "what scaling is, in one line",
        "why: distance (KNN, K-means), gradient descent speed, regularisation fairness",
        "min-max formula and a number (0.25 for x = 20)",
        "z-score formula, s, and a number (-1.2649 for x = 10)",
        "robust with median and IQR (-1 for x = 10)",
        "max-abs, unit-vector and log named, at least one with a number",
        "models that need scaling and models that do not (trees)",
    ],
    "assumptions": [
        "Standardisation uses the sample SD with n-1 (pack convention). sklearn StandardScaler divides by the n version: z = -1.4142 for x = 10. Say which one you use.",
        "The example column 10, 20, 30, 40, 50 is illustrative.",
        "Quartiles use the usual median-of-halves method: Q1 = 20, Q3 = 40.",
    ],
    "explain": [
        "Scaling does not change the order of values for min-max, z-score or robust scaling; it changes the units, which is what distance and penalties see.",
        "Min-max uses the extremes, so one outlier squashes the rest near 0. Robust scaling uses the median and IQR, so it survives outliers.",
        "Trees ask 'is x above 25?' for one feature at a time. Rescaling moves the threshold but not the split, so trees ignore scaling.",
    ],
    "examTip": "Start with the 'why' in three named reasons, then the methods table with one formula and one number each. Slips: using the mean of the scaled column; forgetting that z-score and robust need the spread, not just the range.",
    "figureHint": "Sketch loss contours: round (scaled) versus long thin ellipse (unscaled) with a zig-zag gradient path. Label 'scaled: direct path'.",
}

SCALING_CHECK = [
    chk("z of x = 10", "(10-30)/sqrt(250)", -1.2649, 0.0001),
    chk("sample SD", "sqrt(1000/4)", 15.8114, 0.0001),
    chk("min-max of x = 20", "(20-10)/(50-10)", 0.25, 0.0001),
    chk("robust of x = 10", "(10-30)/(40-20)", -1, 0.0001),
    chk("unit vector of x = 10", "10/sqrt(5500)", 0.1348, 0.0001),
    chk("log10 of 20", "log10(20)", 1.3010, 0.0001),
]

SCALING_HEAD = {
    "topic": "u2-t3",
    "kind": "mixed",
    "repeat": {"type": "none", "of": None, "note": HEAD_NOTE},
    "solution": SCALING_SOLUTION,
    "check": SCALING_CHECK,
}


def child_of_scaling(note):
    e = copy.deepcopy(SCALING_HEAD)
    e["repeat"] = {"type": "exact", "of": "24-4a", "note": note}
    return e


# =====================================================================
# PCA  (25-2b, no repeats). Numbers match ref-answers.json 25-2b.
# =====================================================================
PCA_ENTRY = {
    "topic": "u2-t4",
    "kind": "mixed",
    "repeat": {"type": "none", "of": None, "note": HEAD_NOTE},
    "solution": {
        "asks": "Give the goals of PCA, then reduce the 2-D data (4 samples) to 1-D with PCA: means, centred data, covariance, eigenvalues, PC1, projections, variance explained.",
        "terms": [
            {"t": "Principal component (PC)", "d": "A unit eigenvector of the covariance matrix; a new axis that the data is projected on."},
            {"t": "Eigenvalue lambda", "d": "The variance of the data along its PC."},
            {"t": "Variance explained", "d": "lambda_1 divided by the sum of all eigenvalues."},
        ],
        "given": ["X1 = 2, 3, 4, 5", "X2 = 4, 6, 8, 10 (4 samples, 2 features)"],
        "find": ["goals of PCA", "PC1 (unit vector)", "1-D value of each sample", "variance explained by PC1"],
        "formulas": [
            {"name": "Mean", "latex": r"$$\bar{X}=\frac{1}{n}\sum_{i=1}^{n}x_i$$", "where": "n = 4"},
            {"name": "Sample covariance", "latex": r"$$C=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar{x})(x_i-\bar{x})^T$$", "where": "n-1 = 3"},
            {"name": "Eigen equation", "latex": r"$$\det(C-\lambda I)=0,\qquad Cv=\lambda v$$", "where": "v = eigenvector, lambda = eigenvalue"},
            {"name": "Projection", "latex": r"$$z_i=u_1^T(x_i-\bar{x})$$", "where": "u_1 = unit PC1; z_i = 1-D value of sample i"},
            {"name": "Variance explained", "latex": r"$$\frac{\lambda_1}{\lambda_1+\lambda_2}$$", "where": "sum over all eigenvalues"},
        ],
        "why": "PCA rotates the axes to the directions of largest spread. The top eigenvector carries the most variance, so projecting onto it keeps most of the information with fewer features.",
        "steps": [
            {"say": "Goals of PCA: (1) reduce the number of features while keeping most of the variance; (2) find new uncorrelated axes (principal components) ordered by variance; (3) remove redundant or noisy directions; (4) visualise high-dimensional data in 1-D or 2-D and speed up later models."},
            {"say": "Means.", "latex": r"$$\bar{X}_1=\frac{2+3+4+5}{4}=3.5,\qquad \bar{X}_2=\frac{4+6+8+10}{4}=7$$"},
            {"say": "Centred data (value minus mean): sample 1 is (2-3.5, 4-7) = (-1.5, -3); sample 2 is (-0.5, -1); sample 3 is (0.5, 1); sample 4 is (1.5, 3).", "latex": r"$$\begin{array}{c|cc} \text{sample} & x_1-3.5 & x_2-7 \\ \hline 1 & -1.5 & -3 \\ 2 & -0.5 & -1 \\ 3 & 0.5 & 1 \\ 4 & 1.5 & 3 \end{array}$$"},
            {"say": "Covariance matrix, n-1 = 3. Var(X1) = (2.25+0.25+0.25+2.25)/3 = 5/3 = 1.6667. Var(X2) = (9+1+1+9)/3 = 20/3 = 6.6667. Cov(X1,X2) = (4.5+0.5+0.5+4.5)/3 = 10/3 = 3.3333.", "latex": r"$$C=\begin{bmatrix}1.6667 & 3.3333\\ 3.3333 & 6.6667\end{bmatrix}$$"},
            {"say": "Characteristic equation det(C - lambda I) = 0.", "latex": r"$$\left(\tfrac{5}{3}-\lambda\right)\left(\tfrac{20}{3}-\lambda\right)-\left(\tfrac{10}{3}\right)^2=0 \;\Rightarrow\; \lambda^2-\tfrac{25}{3}\lambda=0$$"},
            {"say": "Eigenvalues: lambda (lambda - 8.3333) = 0.", "latex": r"$$\lambda_1=\frac{25}{3}=8.3333,\qquad \lambda_2=0$$"},
            {"say": "Eigenvector for lambda_1 = 8.3333: (C - 8.3333 I) v = 0 gives -6.6667 v_1 + 3.3333 v_2 = 0, so v_2 = 2 v_1. Take v = (1, 2)."},
            {"say": "Unit PC1: length of (1, 2) = sqrt(5) = 2.2361.", "latex": r"$$u_1=\frac{(1,2)}{\sqrt{5}}=(0.4472,\ 0.8944)$$"},
            {"say": "1-D value of sample 1: z = 0.4472 (x1 - 3.5) + 0.8944 (x2 - 7).", "latex": r"$$z_1=0.4472(-1.5)+0.8944(-3)=-0.6708-2.6833=-3.3541$$"},
            {"say": "Sample 2.", "latex": r"$$z_2=0.4472(-0.5)+0.8944(-1)=-0.2236-0.8944=-1.1180$$"},
            {"say": "Sample 3.", "latex": r"$$z_3=0.4472(0.5)+0.8944(1)=0.2236+0.8944=1.1180$$"},
            {"say": "Sample 4. The four values sum to 0, as centred data must.", "latex": r"$$z_4=0.4472(1.5)+0.8944(3)=3.3541$$"},
            {"say": "Check: variance of z = (2 x 3.3541^2 + 2 x 1.1180^2)/3 = (22.5 + 2.5)/3 = 8.3333 = lambda_1.", "latex": r"$$\frac{2(11.25)+2(1.25)}{3}=\frac{25}{3}=8.3333$$"},
            {"say": "Variance explained by PC1.", "latex": r"$$\frac{\lambda_1}{\lambda_1+\lambda_2}=\frac{8.3333}{8.3333+0}=1=100\%$$"},
            {"say": "Note: X2 = 2 X1 exactly, so the four points lie on the line X2 = 2 X1. The second eigenvalue is 0 and PC2 has no spread. Keeping PC1 alone loses no information."},
        ],
        "answer": "Goals as listed. PC1 = (0.4472, 0.8944). 1-D values: -3.3541, -1.1180, 1.1180, 3.3541. PC1 explains 100% of the variance (lambda_2 = 0, because X2 = 2 X1).",
        "checklist": [
            "goals, at least three named, as a numbered list",
            "means 3.5 and 7",
            "centred table with the four rows",
            "covariance with n-1: 1.6667, 3.3333, 6.6667",
            "characteristic equation, eigenvalues 8.3333 and 0",
            "unit eigenvector (0.4472, 0.8944)",
            "four 1-D values with a sum-to-zero check",
            "variance explained 100%, with the X2 = 2 X1 note",
        ],
        "assumptions": [
            "Covariance divides by n-1 = 3 (pack convention). With n = 4 the eigenvalue is 6.25; PC1 and the projections do not change.",
            "The sign of PC1 is arbitrary: (-0.4472, -0.8944) gives the same projections with the sign flipped.",
        ],
        "explain": [
            "PCA finds the direction where the data spreads most and measures each point by its position on that line.",
            "The eigenvalue is the variance along that direction; the eigenvector is the direction itself.",
            "Here every point sits exactly on the line X2 = 2 X1, so one direction holds all the information.",
        ],
        "examTip": "Write the goals as a numbered list first, then the means and the centred table. Slip: dividing the covariance by n (4) instead of n-1 (3) without saying so.",
        "figureHint": "Scatter of the 4 points on the line X2 = 2 X1, a PC1 arrow through them, and dotted lines dropping each point onto the arrow.",
    },
    "check": [
        chk("lambda_1", "25/3", 8.3333, 0.0001),
        chk("Var(X1)", "(2.25+0.25+0.25+2.25)/3", 1.6667, 0.0001),
        chk("Cov(X1,X2)", "(4.5+0.5+0.5+4.5)/3", 3.3333, 0.0001),
        chk("z of sample 1", "0.4472136*(-1.5)+0.8944272*(-3)", -3.3541, 0.0001),
        chk("z of sample 2", "0.4472136*(-0.5)+0.8944272*(-1)", -1.1180, 0.0001),
        chk("variance of z", "(2*3.354102**2+2*1.118034**2)/3", 8.3333, 0.0001),
        chk("variance explained", "(25/3)/(25/3+0)", 1, 0.000001),
    ],
}

# =====================================================================
# LDA  (m26-2, no repeats). Numbers match ref-answers.json m26-2.
# =====================================================================
LDA_ENTRY = {
    "topic": "u2-t4",
    "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": HEAD_NOTE},
    "solution": {
        "asks": "Compute the Fisher LDA direction w for the two classes, project the class means and the test point (5,6), set the threshold, and classify the test point.",
        "terms": [
            {"t": "Class mean m_k", "d": "Average of the points in class k."},
            {"t": "Within-class scatter Sw", "d": "S1 + S2, where S_k is the sum of (x - m_k)(x - m_k)^T over class k."},
            {"t": "LDA direction w", "d": "w = Sw^-1 (m1 - m2); project each point with y = w^T x."},
        ],
        "given": ["Class 1: (2,3), (3,3), (4,5)", "Class 2: (6,8), (7,9), (8,7)", "Test point x = (5,6)"],
        "find": ["w (LDA direction)", "projected class means and test point", "threshold", "class of (5,6)"],
        "formulas": [
            {"name": "Scatter", "latex": r"$$S_k=\sum_{x\in C_k}(x-m_k)(x-m_k)^T,\qquad S_w=S_1+S_2$$", "where": "sums over the 3 points of each class"},
            {"name": "LDA direction", "latex": r"$$w=S_w^{-1}(m_1-m_2)$$", "where": "S_w^-1 = inverse of the 2x2 matrix"},
            {"name": "Projection and threshold", "latex": r"$$y=w^Tx,\qquad T=\frac{y(m_1)+y(m_2)}{2}$$", "where": "T = midpoint of the projected means"},
        ],
        "why": "Fisher LDA wants the projected classes far apart (the difference of means) and each class tight (Sw). Sw^-1 corrects for how spread out and how correlated each class is, so the direction is the best compromise.",
        "steps": [
            {"say": "Class means. Class 1: sums 2+3+4 = 9 and 3+3+5 = 11, divided by 3. Class 2: sums 6+7+8 = 21 and 8+9+7 = 24, divided by 3.", "latex": r"$$m_1=\left(\tfrac{9}{3},\tfrac{11}{3}\right)=(3,\ 3.6667),\qquad m_2=\left(\tfrac{21}{3},\tfrac{24}{3}\right)=(7,\ 8)$$"},
            {"say": "S1: deviations of class 1 from m1 = (3, 3.6667): (2,3) gives (-1, -0.6667); (3,3) gives (0, -0.6667); (4,5) gives (1, 1.3333). Sum of d1^2 = 1+0+1 = 2; sum of d1 d2 = 0.6667+0+1.3333 = 2; sum of d2^2 = 0.4444+0.4444+1.7778 = 2.6667.", "latex": r"$$S_1=\begin{bmatrix}2 & 2\\ 2 & 2.6667\end{bmatrix}$$"},
            {"say": "S2: deviations of class 2 from m2 = (7, 8): (6,8) gives (-1, 0); (7,9) gives (0, 1); (8,7) gives (1, -1). Sum of d1^2 = 2; sum of d1 d2 = 0+0-1 = -1; sum of d2^2 = 0+1+1 = 2.", "latex": r"$$S_2=\begin{bmatrix}2 & -1\\ -1 & 2\end{bmatrix}$$"},
            {"say": "Within-class scatter: add S1 and S2.", "latex": r"$$S_w=S_1+S_2=\begin{bmatrix}4 & 1\\ 1 & 4.6667\end{bmatrix}$$"},
            {"say": "Inverse of Sw. det(Sw) = 4 x 4.6667 - 1 x 1 = 17.6667. Sw^-1 = (1/17.6667) [[4.6667, -1], [-1, 4]].", "latex": r"$$S_w^{-1}=\frac{1}{17.6667}\begin{bmatrix}4.6667 & -1\\ -1 & 4\end{bmatrix}=\begin{bmatrix}0.2642 & -0.0566\\ -0.0566 & 0.2264\end{bmatrix}$$"},
            {"say": "Mean difference.", "latex": r"$$m_1-m_2=(3-7,\ 3.6667-8)=(-4,\ -4.3333)$$"},
            {"say": "w = Sw^-1 (m1 - m2). First entry: 0.2642(-4) + (-0.0566)(-4.3333) = -1.0566 + 0.2453 = -0.8113. Second entry: (-0.0566)(-4) + 0.2264(-4.3333) = 0.2264 - 0.9811 = -0.7547.", "latex": r"$$w=\begin{bmatrix}-0.8113\\ -0.7547\end{bmatrix}\quad\left(\text{exact: } w=\left(-\tfrac{43}{53},\,-\tfrac{40}{53}\right)\right)$$"},
            {"say": "Unit direction. Length of (-43, -40) = sqrt(1849+1600) = sqrt(3449) = 58.7282. Unit w:", "latex": r"$$w_{\text{unit}}=\frac{(-43,\,-40)}{\sqrt{3449}}=(-0.7322,\ -0.6811)$$"},
            {"say": "Project the class means. y(m1) = (-43 x 3 - 40 x 3.6667)/58.7282 = -275.6667/58.7282 = -4.6939.", "latex": r"$$y(m_1)=\frac{-129-146.6667}{58.7282}=-4.6939$$"},
            {"say": "y(m2) = (-43 x 7 - 40 x 8)/58.7282 = -621/58.7282 = -10.5741.", "latex": r"$$y(m_2)=\frac{-301-320}{58.7282}=-10.5741$$"},
            {"say": "Threshold = midpoint of the projected means (equal class sizes, 3 each).", "latex": r"$$T=\frac{-4.6939+(-10.5741)}{2}=-7.6340$$"},
            {"say": "Project the test point x = (5,6): y = (-43 x 5 - 40 x 6)/58.7282 = -455/58.7282.", "latex": r"$$y(x)=\frac{-215-240}{58.7282}=-7.7476$$"},
            {"say": "Compare with the threshold. -7.7476 is less than -7.6340, so the point is on the class 2 side. It is close to the threshold: the margin is 0.1136. Class 2 projects lower (-10.5741) and class 1 higher (-4.6939), so the lower side is class 2."},
            {"say": "Distance to each projected mean. To m1: |-7.7476 - (-4.6939)| = 3.0537. To m2: |-7.7476 - (-10.5741)| = 2.8265. The point is nearer m2."},
            {"say": "Decision: the test point (5,6) belongs to CLASS 2 (nearer projected mean, and below the threshold)."},
        ],
        "answer": "w = (-0.8113, -0.7547), unit w = (-0.7322, -0.6811). Projected means: y(m1) = -4.6939, y(m2) = -10.5741. Threshold = -7.6340. Test point y = -7.7476, which is below the threshold and nearer m2 (2.8265 vs 3.0537). Decision: class 2.",
        "checklist": [
            "class means (3, 3.6667) and (7, 8)",
            "S1 and S2 as 2x2 tables, then Sw = [[4,1],[1,4.6667]]",
            "det = 17.6667 and Sw^-1 = [[0.2642, -0.0566], [-0.0566, 0.2264]]",
            "w = (-0.8113, -0.7547) from Sw^-1 (m1 - m2)",
            "projected means -4.6939 and -10.5741, threshold -7.6340",
            "test point -7.7476 compared with the threshold, and the distances",
            "final decision: class 2",
        ],
        "assumptions": [
            "Equal class sizes (3 each), so the threshold is the midpoint of the two projected means (equal priors).",
            "Scatter matrices use sums (not divided by n-1). Dividing by n-1 only scales w; any positive multiple of w gives the same decision.",
            "The projected values use the unit w, so the threshold and the test point are on the same scale.",
        ],
        "explain": [
            "LDA picks the direction where the two class means are furthest apart, measured against how spread out each class is.",
            "Sw^-1 corrects for the shape of the classes, so a direction along a tight class beats one along a loose class.",
            "The test point projects to -7.7476. It is nearer the class 2 projection (-10.5741) than the class 1 one (-4.6939), so class 2.",
        ],
        "examTip": "Write S1 and S2 as separate tables, then add them. Slips: using Sw instead of Sw^-1; reading the threshold side wrongly (class 1 projects HIGHER here, so lower means class 2). Always finish with the distance check.",
        "figureHint": "Six points in two colours, the line along w through the origin, the two projected means on it, the midpoint threshold marked, and the projected test point just below the threshold.",
    },
    "check": [
        chk("class 1 mean x", "(2+3+4)/3", 3, 0.0001),
        chk("S1 yy", "24/9", 2.6667, 0.0001),
        chk("det Sw", "4*(14/3)-1", 17.6667, 0.0001),
        chk("w1 unnormalised", "-43/53", -0.8113, 0.0001),
        chk("w2 unnormalised", "-40/53", -0.7547, 0.0001),
        chk("y(m1) with unit w", "(-43*3-40*(11/3))/sqrt(3449)", -4.6939, 0.0001),
        chk("y(m2) with unit w", "(-43*7-40*8)/sqrt(3449)", -10.5741, 0.0001),
        chk("threshold", "((-43*3-40*(11/3))/sqrt(3449)+(-43*7-40*8)/sqrt(3449))/2", -7.634, 0.0001),
        chk("y(test) with unit w", "(-43*5-40*6)/sqrt(3449)", -7.7476, 0.0001),
        chk("distance to m1", "179.3333/sqrt(3449)", 3.0537, 0.0002),
        chk("distance to m2", "166/sqrt(3449)", 2.8265, 0.0001),
    ],
}


# =====================================================================
# Repeat copies of the head answers
# =====================================================================
PART_B = {
    "25-3b": MISSING_HEAD,
    "23-2b": child_of_missing("Same question as Q2(b) 2023. Full answer copied from 25-3b; write the same steps."),
    "24-2b": child_of_missing("Same question as Q2(b) 2024. Full answer copied from 25-3b; write the same steps."),
    "m25b-1": child_of_missing(
        "MST-2 Q1 (10 marks). Same content as 25-3b; the full answer is copied.",
        tip="MST, 10 marks: keep the three types with examples, detection, one deletion rule, mean/median/ffill with the numbers, and one model-based method. Skip the long lists if time runs short.",
    ),
    "24-4a": SCALING_HEAD,
    "23-3b": child_of_scaling("Same question as Q3(b) 2023. Full answer copied from 24-4a; write the same steps."),
    "25-2b": PCA_ENTRY,
    "m26-2": LDA_ENTRY,
}


# =====================================================================
# TOPIC FILES
# =====================================================================
TOPIC3 = {
    "id": "u2-t3",
    "unit": "u2",
    "order": 3,
    "title": "Data preprocessing: missing values and feature scaling",
    "priority": "high",
    "intro": {
        "what": "Before a model is fitted, fill or remove the missing cells, then put the numeric features on comparable scales.",
        "why": "Most models refuse NaN, and distance-based or gradient-based models are driven by whichever feature has the largest numbers.",
        "learn": [
            "name MCAR, MAR and MNAR with an example each",
            "fill a column with mean, median, ffill and interpolation, and compute the number",
            "state the min-max and z-score formulas and compute one value each",
            "say which models need scaling and which do not (trees)",
        ],
    },
    "beginner": [
        {
            "h": "Missing values",
            "body": [
                "A missing value is a blank or NaN cell. First ask WHY it is missing: at random, related to other columns, or related to the value itself. That answer decides the fix.",
                "Delete the row or column only when little is missing. Otherwise fill it: mean or median for numbers, mode for categories, ffill or interpolation for a time series.",
            ],
        },
        {
            "h": "Feature scaling",
            "body": [
                "Scaling puts features on a comparable range. Min-max maps to 0 to 1 with (x - min)/(max - min). Z-score maps to mean 0 and SD 1 with (x - mean)/s.",
                "KNN, K-means, SVM, PCA and gradient descent need scaling. Decision trees and random forests do not, because they split one feature at a time.",
            ],
        },
    ],
    "figures": [],
    "definitions": {
        "dense": "Missing-value handling replaces or removes NaN cells by a rule that depends on WHY the data is missing (MCAR, MAR, MNAR). Feature scaling maps each numeric column to a common range or spread so that no feature dominates because of its units.",
        "book": "MCAR: missingness unrelated to any data. MAR: related to observed data only. MNAR: related to the missing value itself. Min-max: (x - min)/(max - min). Z-score: (x - mean)/s.",
        "simple": "Fill the blanks sensibly and put all the numbers on the same ruler.",
        "real": "A survey where some people skip the income question: is it chance, is it related to age, or do the rich skip it?",
    },
    "exam": {
        "two": {
            "format": "Name MCAR, MAR, MNAR with one example each, and one fill method (mean or ffill) with the number.",
            "keywords": ["MCAR", "MAR", "MNAR", "mean fill", "ffill"],
        },
        "three": {
            "format": "Three types with examples, detection (isnull().sum() or a heatmap), and one imputation with the worked number.",
            "keywords": ["isnull", "heatmap", "mean = 30", "interpolation = 22"],
        },
        "seven": {
            "format": "Full 14-mark answer: types with examples, detection, deletion (when), simple fill with 25, NaN, 30, 35 -> 30, ffill/bfill/interpolation, regression/KNN/MICE, indicator flag, NaN-native trees. Scaling: why, min-max and z-score with a number, which models need it.",
            "keywords": ["listwise", "pairwise", "median for outliers", "MICE", "missing indicator", "min-max", "z-score", "fit on train only"],
        },
        "mistakes": [
            "Calling every missing value MCAR without a reason.",
            "Fitting the imputer or scaler on all data before the train/test split (leakage).",
            "Using the mean for a skewed column with outliers; use the median.",
            "Mixing up the n and n-1 standard deviations without saying which one you used.",
        ],
    },
    "recall": {
        "short": [
            {"id": "u2-t3-s1", "marks": 2, "q": "Name the three types of missing data.", "a": "MCAR (random, no pattern), MAR (depends on observed columns), MNAR (depends on the missing value itself)."},
            {"id": "u2-t3-s2", "marks": 2, "q": "Fill the NaN in 25, NaN, 30, 35 with the mean and with the median.", "a": "Mean of observed = (25+30+35)/3 = 30. Median of 25, 30, 35 = 30. Both give 30."},
            {"id": "u2-t3-s3", "marks": 3, "q": "State the min-max and z-score formulas.", "a": "Min-max: (x - min)/(max - min), giving 0 to 1. Z-score: (x - mean)/s, giving mean 0 and SD 1."},
            {"id": "u2-t3-s4", "marks": 3, "q": "Which models need feature scaling and which do not?", "a": "KNN, K-means, SVM, PCA and gradient-descent models need it. Decision trees and random forests do not."},
        ],
        "mcq": [
            {
                "id": "u2-t3-m1", "marks": 1,
                "q": "Missingness that depends on the missing value itself is called",
                "options": ["MCAR", "MAR", "MNAR", "listwise deletion"],
                "answer": 2,
                "why": [
                    "MCAR is random, with no link to any data.",
                    "MAR depends on other observed columns, not on the missing value.",
                    "Correct: MNAR, the value itself drives the missingness.",
                    "Listwise deletion is a method, not a type of missingness.",
                ],
            },
            {
                "id": "u2-t3-m2", "marks": 1,
                "q": "A time series reads 20, NaN, 24. The linear interpolation fill is",
                "options": ["20", "24", "22", "0"],
                "answer": 2,
                "why": [
                    "Forward fill would give 20, which ignores the value after the gap.",
                    "Backward fill would give 24, which ignores the value before the gap.",
                    "Correct: (20 + 24)/2 = 22.",
                    "Zero is a constant fill and ignores the trend.",
                ],
            },
            {
                "id": "u2-t3-m3", "marks": 1,
                "q": "Which model does NOT need feature scaling?",
                "options": ["KNN", "K-means", "Decision tree", "SVM"],
                "answer": 2,
                "why": [
                    "KNN uses distances, so scale matters.",
                    "K-means uses distances, so scale matters.",
                    "Correct: a tree splits one feature at a time, and monotone scaling does not change the splits.",
                    "SVM uses distances and margins, so scale matters.",
                ],
            },
        ],
    },
    "summary": {
        "takeaways": [
            "MCAR, MAR and MNAR describe WHY data is missing; the fix follows the type.",
            "Mean for symmetric numbers, median with outliers, mode for categories, ffill or interpolation for time series.",
            "Min-max gives (x - min)/(max - min); z-score gives (x - mean)/s.",
            "Scale for KNN, K-means, SVM, PCA and gradient descent; trees do not need it.",
            "Fit the imputer and the scaler on the training data only, then transform the test data.",
        ],
        "oneMinute": "Missing values: find the type (MCAR, MAR, MNAR), delete only when small, otherwise fill (mean, median, mode, ffill, interpolation, KNN or MICE) and add an indicator flag. Scaling: min-max or z-score for distance and gradient models, not for trees. Fit on train only.",
    },
    "pyqRefs": ["25-3b", "23-2b", "24-2b", "m25b-1", "24-4a", "23-3b"],
}

TOPIC4 = {
    "id": "u2-t4",
    "unit": "u2",
    "order": 4,
    "title": "Dimensionality reduction: PCA and LDA",
    "priority": "high",
    "intro": {
        "what": "PCA keeps the directions where the data spreads most. LDA finds the direction that best separates two classes.",
        "why": "Fewer features means faster models and less noise, and the exam asks for the arithmetic, which is the same every time.",
        "learn": [
            "list the goals of PCA",
            "compute the covariance matrix with n-1, the eigenvalues, the unit PC1 and the 1-D values",
            "compute w = Sw^-1 (m1 - m2), the projected means and a test point",
            "set the LDA threshold at the midpoint and decide the class",
        ],
    },
    "beginner": [
        {
            "h": "PCA in four lines",
            "body": [
                "Centre the data (subtract the means). Build the covariance matrix with n-1. Find its eigenvalues and eigenvectors.",
                "The eigenvector with the largest eigenvalue is PC1. Project each centred point on PC1 to get its 1-D value; the eigenvalue is the variance kept.",
            ],
        },
        {
            "h": "LDA in four lines",
            "body": [
                "Find the two class means and the within-class scatter Sw = S1 + S2.",
                "w = Sw^-1 (m1 - m2) is the direction. Project the means and the test point; the threshold is the midpoint of the two projected means. The side of the threshold (or the nearer projected mean) gives the class.",
            ],
        },
    ],
    "figures": [],
    "definitions": {
        "dense": "PCA: the principal components are the unit eigenvectors of the sample covariance matrix, ordered by eigenvalue (variance). LDA (Fisher, two classes): w = Sw^-1 (m1 - m2) maximises the separation of the projected class means relative to the within-class scatter.",
        "book": "Covariance uses n-1. Variance explained by PC k = lambda_k / sum of all lambda. Threshold = (y(m1) + y(m2))/2 with equal class sizes.",
        "simple": "Pick the direction where the data spreads the most (PCA). Pick the direction where the two groups are furthest apart compared with their spread (LDA).",
        "real": "The shadow of a 3-D object on a wall: PCA chooses the angle that keeps the most detail; LDA chooses the angle that best separates two kinds of object.",
    },
    "exam": {
        "two": {
            "format": "PCA: name one goal and the covariance formula with n-1. LDA: write w = Sw^-1 (m1 - m2) and what Sw is.",
            "keywords": ["n-1", "eigenvector", "Sw = S1 + S2", "w = Sw^-1 (m1 - m2)"],
        },
        "three": {
            "format": "PCA steps: means, centred data, covariance, eigenvalues, unit PC1, one projection. LDA steps: class means, S1, S2, Sw, w, threshold.",
            "keywords": ["centred data", "characteristic equation", "variance explained", "threshold midpoint"],
        },
        "seven": {
            "format": "Full PCA (7 marks): goals, centred table, covariance with n-1, eigenvalues, unit PC1, 1-D values, variance explained. Full LDA (7 marks): class means, S1, S2, Sw, inverse, w, projected means, threshold, distance check, decision.",
            "keywords": ["goals of PCA", "n-1", "lambda_1 = 8.3333", "unit eigenvector", "Sw^-1", "threshold", "nearer projected mean"],
        },
        "mistakes": [
            "Dividing the covariance by n instead of n-1 without saying so.",
            "Projecting with an eigenvector that is not unit length.",
            "Using Sw instead of Sw^-1 in w.",
            "Reading the threshold side wrongly when the class with the larger projection is not the one you expect.",
        ],
    },
    "recall": {
        "short": [
            {"id": "u2-t4-s1", "marks": 2, "q": "Write the sample covariance matrix formula used for PCA.", "a": "C = (1/(n-1)) sum (x - mean)(x - mean)^T. Diagonal entries are variances; off-diagonal entries are covariances."},
            {"id": "u2-t4-s2", "marks": 2, "q": "Why is the second eigenvalue 0 when X2 = 2 X1?", "a": "All points lie exactly on one line, so there is no spread across it. PC1 explains 100% of the variance."},
            {"id": "u2-t4-s3", "marks": 3, "q": "Write w for two-class Fisher LDA and say what each part is.", "a": "w = Sw^-1 (m1 - m2). Sw = S1 + S2 is the within-class scatter; m1 and m2 are the class means; w is the projection direction."},
            {"id": "u2-t4-s4", "marks": 3, "q": "How is the LDA threshold set, and how is a test point classified?", "a": "Threshold = (y(m1) + y(m2))/2, the midpoint of the projected means. Project the test point; the class whose projected mean is nearer is the answer."},
        ],
        "mcq": [
            {
                "id": "u2-t4-m1", "marks": 1,
                "q": "The principal component with the largest eigenvalue is",
                "options": ["the mean of the data", "the direction of largest variance", "the smallest eigenvector", "the centred data"],
                "answer": 1,
                "why": [
                    "The mean is a point, not a direction.",
                    "Correct: the largest eigenvalue is the largest variance along its unit eigenvector.",
                    "The smallest eigenvalue gives the least variance.",
                    "Centred data is the input, not a direction.",
                ],
            },
            {
                "id": "u2-t4-m2", "marks": 1,
                "q": "The sample covariance matrix divides by",
                "options": ["n", "n-1", "n+1", "2n"],
                "answer": 1,
                "why": [
                    "n is the population form, not the sample form used in the exam.",
                    "Correct: the sample covariance uses n-1.",
                    "n+1 is not used.",
                    "2n is not used.",
                ],
            },
            {
                "id": "u2-t4-m3", "marks": 1,
                "q": "In two-class LDA the decision threshold is",
                "options": ["0", "the mean of all the data", "the midpoint of the projected class means", "the largest projected value"],
                "answer": 2,
                "why": [
                    "0 is only right when the projection is centred there.",
                    "The overall mean matches the midpoint only in special cases such as equal class sizes.",
                    "Correct: (y(m1) + y(m2))/2 with equal class sizes.",
                    "The largest projected value is one sample, not a threshold.",
                ],
            },
        ],
    },
    "summary": {
        "takeaways": [
            "PCA keeps the directions of largest variance: unit eigenvectors of the covariance matrix, ordered by eigenvalue.",
            "Variance explained = lambda_k / sum of all eigenvalues; a zero eigenvalue means a redundant direction.",
            "LDA: w = Sw^-1 (m1 - m2) maximises class separation relative to the within-class scatter.",
            "Threshold = midpoint of the projected means; compare the projected test point with it and with each projected mean.",
            "Any positive multiple of w gives the same LDA decision, so the scale of w does not matter.",
        ],
        "oneMinute": "PCA: centre, covariance (n-1), eigenvalues, unit eigenvector of the largest, project, variance explained = lambda_1 / total. LDA: class means, S1 and S2, Sw, w = Sw^-1 (m1 - m2), project the means and the point, threshold = midpoint, nearer projected mean wins.",
    },
    "pyqRefs": ["25-2b", "m26-2"],
}


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print("wrote", path, "entries" if isinstance(obj, dict) and "topic" not in obj else "")


def main():
    os.makedirs(U2, exist_ok=True)
    write_json(os.path.join(U2, "pyq-solutions.part-b.json"), PART_B)
    write_json(os.path.join(U2, "topic-3.json"), TOPIC3)
    write_json(os.path.join(U2, "topic-4.json"), TOPIC4)
    print("part-b entries:", len(PART_B), sorted(PART_B))


if __name__ == "__main__":
    main()
