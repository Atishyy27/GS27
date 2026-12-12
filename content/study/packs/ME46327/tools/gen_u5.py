"""Writes the Unit 5 (Classification and clustering) solution files for ME46327.

Run from anywhere: python packs/ME46327/tools/gen_u5.py
Outputs: packs/ME46327/units/u5/pyq-solutions.json (and unit.json, topic-1..4.json once added).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "units", "u5")
os.makedirs(OUT, exist_ok=True)


def st(say, latex=None):
    d = {"say": say}
    if latex is not None:
        d["latex"] = latex
    return d


def chk(name, py, expect, tol=1e-6):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


def rp(kind, of=None, note=""):
    return {"type": kind, "of": of, "note": note}


HEAD = "first/newest appearance; repeats point here"

P = {}

# ---------------------------------------------------------------- 22-5a (KNN theory, concept of 24-5a)
P["22-5a"] = {
    "topic": "u5-t1", "kind": "theory",
    "repeat": rp("concept", "24-5a", "Same KNN method as 2024 Q5(a) (numbers differ; the theory is identical)"),
    "solution": {
        "asks": "Explain the KNN classifier in detail: idea, algorithm, distance formulas, choice of K, pros and cons.",
        "terms": [
            {"t": "KNN", "d": "K-nearest neighbours: classify a new point by the majority class of its K closest training points."},
            {"t": "Lazy learner", "d": "No model is fitted; all work happens when a new point must be classified."},
            {"t": "Instance-based", "d": "The stored training samples are the model."},
        ],
        "formulas": [
            {"name": "Euclidean distance", "latex": r"$$d(x,y)=\sqrt{\sum_{i=1}^{n}(x_i-y_i)^2}$$", "where": "x, y = two points; n = number of features"},
            {"name": "Manhattan distance", "latex": r"$$d(x,y)=\sum_{i=1}^{n}|x_i-y_i|$$", "where": "absolute differences summed over the features"},
            {"name": "Majority vote", "latex": r"$$\hat{y}=\text{most common class among } y_1,\dots,y_K$$", "where": "y_j = class of the j-th nearest neighbour"},
        ],
        "why": "KNN assumes that points close together in feature space have the same class. It needs no training, so the stored data and a distance rule are all it uses.",
        "steps": [
            st("KNN is a supervised classifier. It uses labelled training data to classify a new point."),
            st("It is a lazy, instance-based learner: no model is trained; the training samples are stored and used at prediction time."),
            st("Step 1: choose K (number of neighbours) and the distance measure."),
            st("Step 2: compute the distance from the new point to every training point.",
               r"$$d_{\text{Euc}}=\sqrt{\sum(x_i-y_i)^2},\qquad d_{\text{Man}}=\sum|x_i-y_i|$$"),
            st("Step 3: sort the distances from smallest to largest and keep the K smallest."),
            st("Step 4: majority vote of the K neighbours' classes gives the prediction."),
            st("Choice of K: use an odd K for two classes so the vote cannot tie. A common start is K near sqrt(n), where n = number of training points."),
            st("Choose the final K by cross-validation: test several K values on held-out data and keep the K with the best accuracy."),
            st("Small K (K = 1) gives a jagged boundary that follows noise (overfitting). Large K gives a smooth boundary that misses local detail (underfitting)."),
            st("Scale the features first (min-max or standardisation). Otherwise the feature with the largest units dominates the distance."),
            st("Example: K = 3 with neighbours Good, Good, Bad gives 2 votes Good and 1 vote Bad, so the class is Good."),
            st("Advantages: simple to explain, no training phase, works with many classes, and learns non-linear boundaries."),
            st("Disadvantages: prediction is slow on large data (every distance is computed), all training data must be kept in memory, results depend on scale and on irrelevant features, and it weakens in high dimensions (curse of dimensionality)."),
            st("Ties can occur with an even K. Break them by using an odd K or by weighting each neighbour by 1 / distance."),
        ],
        "answer": "KNN stores the labelled data. For a new point it finds the K nearest training points by distance, takes a majority vote, and assigns that class. Choose odd K by cross-validation and scale the features. It is simple and needs no training, but prediction is slow on big data.",
        "checklist": [
            "KNN as lazy, instance-based, supervised",
            "algorithm steps in order (choose K, distances, sort, vote)",
            "Euclidean and Manhattan formulas",
            "choice of K: odd, near sqrt(n), cross-validation",
            "pros and cons",
            "scaling of features",
        ],
        "assumptions": ["Classification by unweighted majority vote; each of the K neighbours has one vote."],
        "explain": [
            "KNN says: a new point is probably the same class as the points that sit closest to it.",
            "It learns nothing in advance; the stored data is the model.",
            "K controls smoothness: K = 1 is jagged, a large K is smooth but blurs small groups.",
        ],
        "examTip": "Write the five algorithm steps as numbered lines first, then the two distance formulas, then pros and cons. Slip to avoid: choosing K before sorting the distances.",
        "figureHint": "Scatter of two classes (Good and Bad). Put a new point in the middle, draw a circle through its K = 3 nearest points, and label the vote.",
    },
}

# ---------------------------------------------------------------- 24-5a (KNN numerical + theory, head)
P["24-5a"] = {
    "topic": "u5-t1", "kind": "mixed",
    "repeat": rp("none", None, HEAD),
    "solution": {
        "asks": "Classify the new tissue (X1 = 3, X2 = 7) with KNN, K = 3, Euclidean distance. Then explain what KNN is and its algorithm.",
        "terms": [
            {"t": "K", "d": "number of neighbours that vote (K = 3 here)."},
            {"t": "Euclidean distance", "d": "straight-line distance between two points."},
        ],
        "given": [
            "Training: (7, 7) Bad; (7, 4) Bad; (3, 4) Good; (1, 4) Good",
            "Test point x = (3, 7), K = 3",
        ],
        "find": ["Distance from x to each training point", "Rank, 3 nearest, vote, class"],
        "formulas": [
            {"name": "Euclidean distance", "latex": r"$$d=\sqrt{(x_1-a)^2+(x_2-b)^2}$$", "where": "(x1, x2) = test point; (a, b) = training point; d = distance"},
            {"name": "Majority vote", "latex": r"$$\text{class} = \text{most common class among the 3 nearest}$$", "where": "votes counted over the K nearest"},
        ],
        "why": "The distance from the test point to every training point is found, the points are ranked, and the class is decided by the majority among the K nearest. Squared distances avoid the root until the ranking is clear.",
        "steps": [
            st("Numerical part first. Test point x = (3, 7); K = 3; Euclidean distance."),
            st("Point (7, 7), class Bad.", r"$$d^2=(3-7)^2+(7-7)^2=16+0=16,\quad d=\sqrt{16}=4$$"),
            st("Point (7, 4), class Bad.", r"$$d^2=(3-7)^2+(7-4)^2=16+9=25,\quad d=\sqrt{25}=5$$"),
            st("Point (3, 4), class Good.", r"$$d^2=(3-3)^2+(7-4)^2=0+9=9,\quad d=\sqrt{9}=3$$"),
            st("Point (1, 4), class Good.", r"$$d^2=(3-1)^2+(7-4)^2=4+9=13,\quad d=\sqrt{13}=3.6056$$"),
            st("Distance table with rank (rank 4 is not used since K = 3).",
               r"$$\begin{array}{c|c|r|r|c} \text{Point} & \text{Class} & d^2 & d & \text{Rank}\\ \hline (3,4) & \text{Good} & 9 & 3.0000 & 1\\ (1,4) & \text{Good} & 13 & 3.6056 & 2\\ (7,7) & \text{Bad} & 16 & 4.0000 & 3\\ (7,4) & \text{Bad} & 25 & 5.0000 & 4 \end{array}$$"),
            st("The 3 nearest neighbours are (3, 4) Good, (1, 4) Good and (7, 7) Bad."),
            st("Vote among the 3: Good = 2, Bad = 1."),
            st("Answer: the new paper tissue is classified as Good."),
            st("Now the theory. KNN is a supervised, lazy, instance-based classifier: it stores the labelled training data and classifies a new point by the majority vote of its K nearest neighbours."),
            st("Algorithm: (1) choose K; (2) compute the distance from the new point to all training points; (3) sort the distances; (4) take the K nearest; (5) majority vote."),
            st("Distances: Euclidean d = sqrt(sum (xi - yi)^2); Manhattan d = sum |xi - yi|."),
            st("Choice of K: odd K avoids ties; a start near sqrt(n) (here n = 4, sqrt(4) = 2, so K = 3 is the odd choice used); confirm by cross-validation."),
            st("Pros: simple, no training, handles non-linear boundaries. Cons: slow on large data, needs scaled features, sensitive to K and to noise."),
        ],
        "answer": "Distances: (3,4) = 3, (1,4) = 3.6056, (7,7) = 4, (7,4) = 5. The 3 nearest are Good, Good, Bad. Vote: Good 2, Bad 1. The new paper tissue is Good.",
        "checklist": [
            "distance formula written with the test point",
            "all 4 distances shown (squared, then root)",
            "rank and the 3 nearest named",
            "vote counted (Good 2, Bad 1)",
            "final class Good",
            "KNN definition and algorithm steps",
        ],
        "assumptions": [
            "Euclidean distance on the two attributes, no scaling (the numbers are already on the same scale).",
            "Unweighted majority vote with K = 3.",
        ],
        "explain": [
            "Measure how far the new paper is from each tested sample.",
            "Keep the 3 closest, then let them vote.",
            "Two Good neighbours beat one Bad neighbour, so the answer is Good.",
        ],
        "examTip": "Write the squared distance first with the full subtraction, then the root. Slip: subtracting in the wrong order (training minus test) is fine when squared, but keep one order.",
        "figureHint": "Scatter: x-axis acid durability, y-axis strength. Plot the 4 training points labelled Good or Bad and the test point (3,7). Circle the 3 nearest.",
    },
    "check": [
        chk("d^2 (7,7)", "(3-7)**2+(7-7)**2", 16, 1e-9),
        chk("d^2 (7,4)", "(3-7)**2+(7-4)**2", 25, 1e-9),
        chk("d^2 (3,4)", "(3-3)**2+(7-4)**2", 9, 1e-9),
        chk("d^2 (1,4)", "(3-1)**2+(7-4)**2", 13, 1e-9),
        chk("d (1,4)", "sqrt(13)", 3.6056, 1e-4),
        chk("d (7,7)", "sqrt(16)", 4, 1e-9),
        chk("d (7,4)", "sqrt(25)", 5, 1e-9),
        chk("d (3,4)", "sqrt(9)", 3, 1e-9),
    ],
}

# ---------------------------------------------------------------- 23-5a (confusion matrix theory, concept of 25-5a)
P["23-5a"] = {
    "topic": "u5-t2", "kind": "theory",
    "repeat": rp("concept", "25-5a", "Same confusion matrix and metrics as 2025 Q5(a) (theory answer)"),
    "solution": {
        "asks": "Explain the binary confusion matrix, define Accuracy, Precision, Recall, Specificity and F1, then explain the ROC curve.",
        "terms": [
            {"t": "Positive class", "d": "the class we are looking for (for example, spam, disease, Cat)."},
            {"t": "Threshold", "d": "the score cut-off above which a sample is predicted positive."},
        ],
        "formulas": [
            {"name": "Accuracy", "latex": r"$$\text{Acc}=\frac{TP+TN}{TP+TN+FP+FN}$$", "where": "all correct predictions over all samples"},
            {"name": "Precision", "latex": r"$$P=\frac{TP}{TP+FP}$$", "where": "of the predicted positives, how many are right"},
            {"name": "Recall (TPR)", "latex": r"$$R=\frac{TP}{TP+FN}$$", "where": "of the actual positives, how many were found"},
            {"name": "Specificity", "latex": r"$$\text{Spec}=\frac{TN}{TN+FP}$$", "where": "of the actual negatives, how many were correctly rejected"},
            {"name": "F1 score", "latex": r"$$F_1=\frac{2PR}{P+R}=\frac{2\,TP}{2\,TP+FP+FN}$$", "where": "harmonic mean of precision and recall"},
        ],
        "why": "A single accuracy number hides which kind of mistake is made. The confusion matrix separates the four outcomes, and each measure answers a different question about them.",
        "steps": [
            st("Confusion matrix (binary): rows = actual class, columns = predicted class, positive class first.",
               r"$$\begin{array}{c|cc} & \text{Pred } + & \text{Pred } -\\ \hline \text{Actual } + & TP & FN\\ \text{Actual } - & FP & TN \end{array}$$"),
            st("TP: actual positive, predicted positive (correct). TN: actual negative, predicted negative (correct)."),
            st("FP: actual negative, predicted positive (false alarm, type I). FN: actual positive, predicted negative (missed, type II)."),
            st("Total N = TP + TN + FP + FN; the row totals are the actual counts, the column totals the predicted counts."),
            st("Accuracy = (TP + TN) / N: fraction of all predictions correct. It misleads when one class is much bigger than the other.",
               r"$$\text{Acc}=\frac{TP+TN}{N}$$"),
            st("Precision = TP / (TP + FP): of the samples flagged positive, the fraction that is truly positive.",
               r"$$P=\frac{TP}{TP+FP}$$"),
            st("Recall (sensitivity, TPR) = TP / (TP + FN): of the truly positive samples, the fraction found.",
               r"$$R=\frac{TP}{TP+FN}$$"),
            st("Specificity (TNR) = TN / (TN + FP): of the truly negative samples, the fraction correctly rejected.",
               r"$$\text{Spec}=\frac{TN}{TN+FP}$$"),
            st("F1 score = harmonic mean of precision and recall. It is high only when both are high.",
               r"$$F_1=\frac{2PR}{P+R}=\frac{2TP}{2TP+FP+FN}$$"),
            st("Precision and recall trade off: raising the threshold usually raises precision and lowers recall."),
            st("ROC curve: plot of True Positive Rate (TPR, y-axis) against False Positive Rate (FPR, x-axis), one point per threshold.",
               r"$$\text{TPR}=\frac{TP}{TP+FN},\qquad \text{FPR}=\frac{FP}{FP+TN}$$"),
            st("How to draw it: move the threshold from high to low, compute TPR and FPR at each step, plot the points and join them. It starts at (0, 0) and ends at (1, 1)."),
            st("The diagonal from (0,0) to (1,1) is a random guess. The curve should lie above it; the top-left corner (0, 1) is perfect."),
            st("AUC = area under the ROC curve: 1 is perfect, 0.5 is random, and a larger AUC is better. It does not depend on one threshold."),
            st("Worked example (same data as 2025 Q5(a)): TP = 4, FN = 1, FP = 2, TN = 3. Accuracy = 7/10 = 0.7; precision = 4/6 = 0.6667; recall = 4/5 = 0.8."),
        ],
        "answer": "Confusion matrix [TP FN; FP TN]. Accuracy = (TP+TN)/N, Precision = TP/(TP+FP), Recall = TP/(TP+FN), Specificity = TN/(TN+FP), F1 = 2PR/(P+R). ROC plots TPR against FPR over all thresholds; AUC is the area under it.",
        "checklist": [
            "2x2 matrix with TP, FN, FP, TN labelled",
            "each metric with its formula",
            "F1 formula (harmonic mean)",
            "ROC: TPR vs FPR, threshold sweep, diagonal, AUC",
        ],
        "assumptions": ["Binary problem; the positive class is named in the answer."],
        "explain": [
            "Count the four outcomes first; every measure is a ratio of these four counts.",
            "Precision asks: when I say yes, am I right? Recall asks: did I find all the yeses?",
            "ROC shows how the true and false alarm rates move together as the threshold moves.",
        ],
        "examTip": "Draw the 2x2 table with labels first. Slip: putting TP in the wrong corner, or dividing precision by the actual total instead of the predicted total.",
        "figureHint": "Draw the 2x2 confusion matrix. Then a square ROC plot, 0 to 1 on both axes, with the diagonal and one curve above it.",
    },
}

# ---------------------------------------------------------------- 25-5a (confusion matrix numerical + ROC, head)
P["25-5a"] = {
    "topic": "u5-t2", "kind": "mixed",
    "repeat": rp("none", None, HEAD),
    "solution": {
        "asks": "Build the confusion matrix with Cat as the positive class, compute Accuracy, Precision, Recall, Specificity, F1, TPR and FPR, then explain ROC.",
        "terms": [
            {"t": "Positive class", "d": "Cat (as the question asks)."},
            {"t": "TP / FN / FP / TN", "d": "true positive, false negative, false positive, true negative."},
        ],
        "given": ["10 test samples, (Actual, Predicted):", "1 Dog, Cat; 2 Dog, Dog; 3 Cat, Cat; 4 Dog, Dog; 5 Cat, Dog", "6 Cat, Cat; 7 Cat, Cat; 8 Dog, Dog; 9 Dog, Cat; 10 Cat, Cat"],
        "find": ["Confusion matrix", "Accuracy, Precision, Recall, Specificity, F1, TPR, FPR", "What ROC is"],
        "formulas": [
            {"name": "Accuracy", "latex": r"$$\frac{TP+TN}{TP+TN+FP+FN}$$", "where": "TP, TN, FP, FN = counts"},
            {"name": "Precision / Recall / Specificity", "latex": r"$$P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad \text{Spec}=\frac{TN}{TN+FP}$$", "where": "counts from the matrix"},
            {"name": "F1 / FPR", "latex": r"$$F_1=\frac{2TP}{2TP+FP+FN},\quad \text{FPR}=\frac{FP}{FP+TN}$$", "where": "TPR equals recall"},
        ],
        "why": "Each sample is compared with its actual class; the four outcomes are counted, and every metric is a ratio of those counts.",
        "steps": [
            st("Positive class = Cat. Label each of the 10 samples TP, TN, FP or FN."),
            st("Labels: sample 1 Dog/Cat = FP; 2 Dog/Dog = TN; 3 Cat/Cat = TP; 4 Dog/Dog = TN; 5 Cat/Dog = FN; 6 Cat/Cat = TP; 7 Cat/Cat = TP; 8 Dog/Dog = TN; 9 Dog/Cat = FP; 10 Cat/Cat = TP.",
               r"$$\begin{array}{c|c|c|c} \text{Sample} & \text{Actual} & \text{Predicted} & \text{Label}\\ \hline 1 & Dog & Cat & FP\\ 2 & Dog & Dog & TN\\ 3 & Cat & Cat & TP\\ 4 & Dog & Dog & TN\\ 5 & Cat & Dog & FN\\ 6 & Cat & Cat & TP\\ 7 & Cat & Cat & TP\\ 8 & Dog & Dog & TN\\ 9 & Dog & Cat & FP\\ 10 & Cat & Cat & TP \end{array}$$"),
            st("Count: TP = 4 (samples 3, 6, 7, 10); FN = 1 (sample 5); FP = 2 (samples 1, 9); TN = 3 (samples 2, 4, 8). Total 4 + 1 + 2 + 3 = 10."),
            st("Confusion matrix (rows = actual, columns = predicted):",
               r"$$\begin{array}{c|cc} & \text{Pred Cat} & \text{Pred Dog}\\ \hline \text{Actual Cat} & 4 & 1\\ \text{Actual Dog} & 2 & 3 \end{array}$$"),
            st("Check: actual Cat row 4 + 1 = 5; actual Dog row 2 + 3 = 5; 5 + 5 = 10."),
            st("Accuracy = (TP + TN) / N = (4 + 3) / 10 = 0.7.", r"$$\text{Acc}=\frac{4+3}{10}=0.7$$"),
            st("Precision = TP / (TP + FP) = 4 / (4 + 2) = 4 / 6 = 0.6667.", r"$$P=\frac{4}{4+2}=0.6667$$"),
            st("Recall = TPR = TP / (TP + FN) = 4 / (4 + 1) = 4 / 5 = 0.8.", r"$$R=\text{TPR}=\frac{4}{4+1}=0.8$$"),
            st("Specificity = TN / (TN + FP) = 3 / (3 + 2) = 3 / 5 = 0.6.", r"$$\text{Spec}=\frac{3}{3+2}=0.6$$"),
            st("F1 = 2TP / (2TP + FP + FN) = 8 / (8 + 2 + 1) = 8 / 11 = 0.7273. Same as 2PR/(P+R) = 2(0.6667)(0.8)/(0.6667+0.8) = 0.7273.", r"$$F_1=\frac{2\cdot4}{2\cdot4+2+1}=\frac{8}{11}=0.7273$$"),
            st("FPR = FP / (FP + TN) = 2 / (2 + 3) = 2 / 5 = 0.4.", r"$$\text{FPR}=\frac{2}{2+3}=0.4$$"),
            st("Final list: Accuracy 0.7; Precision 0.6667; Recall (TPR) 0.8; Specificity 0.6; F1 0.7273; FPR 0.4."),
            st("ROC curve: a plot of TPR (y) against FPR (x) as the decision threshold is moved from high to low. Each threshold gives one (FPR, TPR) point; joining the points gives the curve."),
            st("This model gives one point (FPR 0.4, TPR 0.8). It lies above the diagonal (random guess) and below the perfect corner (0, 1)."),
            st("Use of ROC: compare classifiers without fixing one threshold; the area under the curve (AUC) summarises it, 1 is perfect and 0.5 is random."),
        ],
        "answer": "Matrix [4 1; 2 3] (rows actual Cat, Dog; columns predicted Cat, Dog). Accuracy 0.7, Precision 0.6667, Recall (TPR) 0.8, Specificity 0.6, F1 0.7273, FPR 0.4. ROC plots TPR against FPR over all thresholds.",
        "checklist": [
            "each of the 10 samples labelled TP, TN, FP, FN",
            "counts TP 4, FN 1, FP 2, TN 3 with total 10",
            "2x2 matrix with rows actual and columns predicted",
            "every metric with formula and value",
            "ROC explained: TPR vs FPR, threshold sweep, AUC",
        ],
        "assumptions": ["Positive class = Cat; rows = actual class, columns = predicted class."],
        "explain": [
            "Cat is the 'yes' class. A Cat predicted as Cat is a TP; a Cat predicted as Dog is a FN.",
            "Accuracy counts all right answers; recall looks only at the actual Cats; precision looks only at the predicted Cats.",
            "ROC plots the two error rates together as the threshold moves.",
        ],
        "examTip": "Write the 10-row labelled table first, then the matrix, then the counts. Slip: confusing FN (missed Cat) with FP (Dog called Cat).",
        "figureHint": "Draw the 2x2 matrix with the four counts. Then a small ROC square with the diagonal and the point (0.4, 0.8).",
    },
    "check": [
        chk("accuracy", "(4+3)/10", 0.7, 1e-9),
        chk("precision", "4/(4+2)", 0.666667, 1e-4),
        chk("recall TPR", "4/(4+1)", 0.8, 1e-9),
        chk("specificity", "3/(3+2)", 0.6, 1e-9),
        chk("F1", "2*4/(2*4+2+1)", 0.727273, 1e-4),
        chk("FPR", "2/(2+3)", 0.4, 1e-9),
    ],
}

# ---------------------------------------------------------------- 22-5b (all performance measures, concept of 25-5a)
P["22-5b"] = {
    "topic": "u5-t2", "kind": "theory",
    "repeat": rp("concept", "25-5a", "Same measures as 2025 Q5(a); this answer lists all the classifier measures"),
    "solution": {
        "asks": "List the different performance measures for a classifier, give each formula, and say when to use it.",
        "terms": [
            {"t": "Confusion matrix", "d": "TP, TN, FP, FN counts; every measure below is built from them."},
            {"t": "Probability output", "d": "some measures (log loss, ROC-AUC) use predicted probabilities, not only the class label."},
        ],
        "formulas": [
            {"name": "Accuracy / error rate", "latex": r"$$\text{Acc}=\frac{TP+TN}{N},\qquad \text{Err}=\frac{FP+FN}{N}=1-\text{Acc}$$", "where": "N = TP + TN + FP + FN"},
            {"name": "Precision / Recall / Specificity", "latex": r"$$P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad \text{Spec}=\frac{TN}{TN+FP}$$", "where": "R = TPR (sensitivity)"},
            {"name": "F1 score", "latex": r"$$F_1=\frac{2PR}{P+R}$$", "where": "harmonic mean of P and R"},
            {"name": "Log loss (binary cross-entropy)", "latex": r"$$L=-\frac{1}{N}\sum_{i}\left[y_i\log p_i+(1-y_i)\log(1-p_i)\right]$$", "where": "y = actual 0/1; p = predicted probability of class 1"},
            {"name": "Cohen's kappa", "latex": r"$$\kappa=\frac{p_o-p_e}{1-p_e}$$", "where": "p_o = accuracy; p_e = chance agreement"},
            {"name": "Matthews correlation (MCC)", "latex": r"$$\text{MCC}=\frac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$$", "where": "ranges from -1 to +1"},
        ],
        "why": "No single number is enough. Accuracy can look high on imbalanced data, so precision, recall, F1, the ROC and the PR curves, and the agreement measures are used together.",
        "steps": [
            st("Start from the confusion matrix: TP, TN, FP, FN and N = TP + TN + FP + FN."),
            st("Accuracy = (TP + TN) / N: share of correct predictions. Misleading when classes are unequal.",
               r"$$\text{Acc}=\frac{TP+TN}{N}$$"),
            st("Error rate = (FP + FN) / N = 1 - accuracy.",
               r"$$\text{Err}=\frac{FP+FN}{N}$$"),
            st("Precision = TP / (TP + FP): how many predicted positives are right.",
               r"$$P=\frac{TP}{TP+FP}$$"),
            st("Recall (sensitivity, TPR) = TP / (TP + FN): how many actual positives are found.",
               r"$$R=\frac{TP}{TP+FN}$$"),
            st("Specificity (TNR) = TN / (TN + FP): how many actual negatives are rejected. FPR = FP / (FP + TN) = 1 - specificity.",
               r"$$\text{Spec}=\frac{TN}{TN+FP},\qquad \text{FPR}=\frac{FP}{FP+TN}$$"),
            st("F1 score = 2PR / (P + R): one number for precision and recall together.",
               r"$$F_1=\frac{2PR}{P+R}$$"),
            st("ROC curve (TPR vs FPR over all thresholds) and AUC (area under it): 1 is perfect, 0.5 is random."),
            st("Precision-recall (PR) curve: precision against recall over thresholds. Preferred when the positive class is rare, because ROC can look good on imbalanced data."),
            st("Log loss (binary cross-entropy): uses predicted probabilities; lower is better; a confident wrong prediction costs a lot.",
               r"$$L=-\frac{1}{N}\sum_i\left[y_i\log p_i+(1-y_i)\log(1-p_i)\right]$$"),
            st("Cohen's kappa: agreement corrected for chance. p_o = accuracy; p_e = chance agreement from the row and column totals; kappa = 0 is chance, 1 is perfect.",
               r"$$\kappa=\frac{p_o-p_e}{1-p_e}$$"),
            st("Worked on the 2025 Q5(a) matrix (TP 4, FN 1, FP 2, TN 3, N = 10): p_o = 0.7; p_e = [(6)(5) + (4)(5)] / 100 = 0.5; kappa = (0.7 - 0.5)/(1 - 0.5) = 0.4."),
            st("Matthews correlation (MCC): one balanced number from -1 to +1; 0 means no better than random. Works well with unequal classes.",
               r"$$\text{MCC}=\frac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$$"),
            st("Same matrix: MCC = (4 x 3 - 2 x 1) / sqrt(6 x 5 x 5 x 4) = 10 / 24.4949 = 0.4082."),
            st("Multi-class: compute precision, recall and F1 for each class (one-vs-rest), then average them (macro or weighted), as in the 2024 Q5(b) answer."),
            st("Choose the measure by the problem: accuracy for balanced classes; precision when false alarms are costly; recall when misses are costly; F1, PR curve or MCC for imbalanced data."),
        ],
        "answer": "Accuracy, error rate, precision, recall (TPR), specificity, FPR, F1, ROC-AUC, PR curve, log loss, Cohen's kappa and MCC. Formulas as above. For the 25-5a matrix: kappa 0.4, MCC 0.4082.",
        "checklist": [
            "accuracy and error rate with formulas",
            "precision, recall, specificity, FPR, F1 with formulas",
            "ROC-AUC and PR curve",
            "log loss (cross-entropy) formula",
            "Cohen's kappa and MCC with formulas",
            "when to use which (imbalance)",
        ],
        "assumptions": ["Binary classification; multi-class handled by averaging per-class values."],
        "explain": [
            "Every measure is a ratio of the four counts, except log loss, which uses probabilities.",
            "Accuracy can be high while the rare class is missed; recall, F1, MCC and the PR curve expose this.",
            "Kappa and MCC correct for luck, so they are fairer than accuracy on unequal classes.",
        ],
        "examTip": "Write the four counts first, then list each measure as: name, formula, one-line meaning. Slip: mixing up precision (divide by predicted positives) and recall (divide by actual positives).",
        "figureHint": "A 2x2 matrix in the centre with the measures written around it, and a small ROC sketch in one corner.",
    },
}

# ---------------------------------------------------------------- 24-5b (3-class confusion matrix numerical, concept of 25-5a)
P["24-5b"] = {
    "topic": "u5-t2", "kind": "mixed",
    "repeat": rp("concept", "25-5a", "Same confusion-matrix measures as 2025 Q5(a), extended to 3 classes"),
    "solution": {
        "asks": "Define the confusion-matrix measures, then compute precision, recall and F1 for each class of a 3-class model, with macro averages and accuracy.",
        "terms": [
            {"t": "One-vs-rest", "d": "for each class, treat it as positive and all other classes as negative."},
            {"t": "Macro average", "d": "plain average of the per-class values (each class counts equally)."},
        ],
        "given": [
            "rows = actual class, columns = predicted class (0, 1, 2)",
            "Class 0: 25, 5, 10",
            "Class 1: 0, 30, 4",
            "Class 2: 4, 10, 20",
        ],
        "find": ["Precision, recall, F1 for each class", "Macro averages and accuracy"],
        "formulas": [
            {"name": "Per-class precision", "latex": r"$$P_c=\frac{TP_c}{\text{column sum}_c}$$", "where": "TP_c = diagonal entry of class c"},
            {"name": "Per-class recall", "latex": r"$$R_c=\frac{TP_c}{\text{row sum}_c}$$", "where": "row sum = actual count of class c"},
            {"name": "Per-class F1", "latex": r"$$F_{1,c}=\frac{2P_cR_c}{P_c+R_c}=\frac{2\,TP_c}{\text{row}_c+\text{column}_c}$$", "where": "harmonic mean"},
        ],
        "why": "In a multi-class matrix the diagonal holds the correct predictions. Each class is checked against its own row (actual) and column (predicted).",
        "steps": [
            st("Matrix (rows = actual, columns = predicted):",
               r"$$\begin{array}{c|ccc|c} & \text{C0} & \text{C1} & \text{C2} & \text{Row sum}\\ \hline \text{Actual C0} & 25 & 5 & 10 & 40\\ \text{Actual C1} & 0 & 30 & 4 & 34\\ \text{Actual C2} & 4 & 10 & 20 & 34 \end{array}$$"),
            st("Row sums (actual totals): 25 + 5 + 10 = 40; 0 + 30 + 4 = 34; 4 + 10 + 20 = 34; total 108."),
            st("Column sums (predicted totals): 25 + 0 + 4 = 29; 5 + 30 + 10 = 45; 10 + 4 + 20 = 34; total 108 (check)."),
            st("TP for each class = diagonal: C0 = 25, C1 = 30, C2 = 20."),
            st("Precision = TP / column sum. C0: 25/29 = 0.8621. C1: 30/45 = 0.6667. C2: 20/34 = 0.5882.",
               r"$$P_0=\frac{25}{29}=0.8621,\quad P_1=\frac{30}{45}=0.6667,\quad P_2=\frac{20}{34}=0.5882$$"),
            st("Recall = TP / row sum. C0: 25/40 = 0.625. C1: 30/34 = 0.8824. C2: 20/34 = 0.5882.",
               r"$$R_0=\frac{25}{40}=0.625,\quad R_1=\frac{30}{34}=0.8824,\quad R_2=\frac{20}{34}=0.5882$$"),
            st("F1 = 2 TP / (row sum + column sum). C0: 50/69 = 0.7246. C1: 60/79 = 0.7595. C2: 40/68 = 0.5882.",
               r"$$F_{1,0}=\frac{50}{69}=0.7246,\quad F_{1,1}=\frac{60}{79}=0.7595,\quad F_{1,2}=\frac{40}{68}=0.5882$$"),
            st("Macro precision = (0.8621 + 0.6667 + 0.5882) / 3 = 0.7057."),
            st("Macro recall = (0.625 + 0.8824 + 0.5882) / 3 = 0.6985."),
            st("Macro F1 = (0.7246 + 0.7595 + 0.5882) / 3 = 0.6908."),
            st("Accuracy = correct / total = (25 + 30 + 20) / 108 = 75 / 108 = 0.6944.", r"$$\text{Acc}=\frac{25+30+20}{108}=0.6944$$"),
            st("Weighted F1 (weight = actual class size): (40 x 0.7246 + 34 x 0.7595 + 34 x 0.5882) / 108 = 0.6927."),
            st("Definitions for the answer: precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = harmonic mean of the two, accuracy = correct / all."),
            st("Note: class 2 has precision and recall both 20/34, so its F1 is also 20/34 = 0.5882."),
            st("Answer: C0 P 0.8621, R 0.625, F1 0.7246; C1 P 0.6667, R 0.8824, F1 0.7595; C2 P 0.5882, R 0.5882, F1 0.5882; macro P 0.7057, R 0.6985, F1 0.6908; accuracy 0.6944."),
        ],
        "answer": "Per class: C0 precision 0.8621, recall 0.625, F1 0.7246; C1 precision 0.6667, recall 0.8824, F1 0.7595; C2 precision 0.5882, recall 0.5882, F1 0.5882. Macro: precision 0.7057, recall 0.6985, F1 0.6908. Accuracy 0.6944.",
        "checklist": [
            "row sums and column sums shown, total 108 checked",
            "TP per class from the diagonal",
            "precision per class with column totals",
            "recall per class with row totals",
            "F1 per class and the macro averages",
            "accuracy = 75/108",
        ],
        "assumptions": ["Macro average = unweighted mean of the 3 classes; weighted F1 shown as an extra line."],
        "explain": [
            "Precision looks down a column: of everything predicted as this class, how much is right?",
            "Recall looks along a row: of everything actually this class, how much did we catch?",
            "Macro averages give each class equal say, so a weak small class pulls the average down.",
        ],
        "examTip": "Write the row sums and column sums before any division; the totals must both be 108. Slip: dividing precision by the row sum.",
        "figureHint": "Draw the 3x3 matrix with the diagonal boxed, and write the row and column sums outside the grid.",
    },
    "check": [
        chk("P class 0", "25/29", 0.862069, 1e-4),
        chk("P class 1", "30/45", 0.666667, 1e-4),
        chk("P class 2", "20/34", 0.588235, 1e-4),
        chk("R class 0", "25/40", 0.625, 1e-9),
        chk("R class 1", "30/34", 0.882353, 1e-4),
        chk("R class 2", "20/34", 0.588235, 1e-4),
        chk("F1 class 0", "2*25/(29+40)", 0.724638, 1e-4),
        chk("F1 class 1", "2*30/(45+34)", 0.759494, 1e-4),
        chk("F1 class 2", "2*20/(34+34)", 0.588235, 1e-4),
        chk("macro F1", "(2*25/(29+40)+2*30/(45+34)+2*20/(34+34))/3", 0.6908, 1e-4),
        chk("accuracy", "75/108", 0.694444, 1e-4),
        chk("weighted F1", "(40*2*25/(29+40)+34*2*30/(45+34)+34*2*20/(34+34))/108", 0.6927, 1e-4),
    ],
}

# ---------------------------------------------------------------- m25b-3 (TPR, FPR, ROC, concept of 25-5a)
P["m25b-3"] = {
    "topic": "u5-t2", "kind": "theory",
    "repeat": rp("concept", "25-5a", "Same TPR, FPR and ROC as 2025 Q5(a); MST version of the theory"),
    "solution": {
        "asks": "Define and explain True Positive Rate and False Positive Rate, then explain what the ROC curve is, how it is drawn and what it is used for.",
        "terms": [
            {"t": "TPR", "d": "True Positive Rate = share of actual positives correctly found (same as recall)."},
            {"t": "FPR", "d": "False Positive Rate = share of actual negatives wrongly flagged as positive."},
        ],
        "formulas": [
            {"name": "True Positive Rate", "latex": r"$$\text{TPR}=\frac{TP}{TP+FN}$$", "where": "TP = true positives; FN = false negatives"},
            {"name": "False Positive Rate", "latex": r"$$\text{FPR}=\frac{FP}{FP+TN}$$", "where": "FP = false positives; TN = true negatives"},
        ],
        "why": "A classifier can be tuned to find more positives at the cost of more false alarms. The ROC curve shows this trade-off for every threshold at once.",
        "steps": [
            st("TPR = TP / (TP + FN): the fraction of actual positives that the model correctly detects. It is the same as recall or sensitivity.",
               r"$$\text{TPR}=\frac{TP}{TP+FN}$$"),
            st("FPR = FP / (FP + TN): the fraction of actual negatives that the model wrongly flags as positive. FPR = 1 - specificity.",
               r"$$\text{FPR}=\frac{FP}{FP+TN}$$"),
            st("Both come from the confusion matrix at one fixed threshold."),
            st("The model gives a score (or probability) for each sample. A threshold turns the score into a class; each threshold gives one (FPR, TPR) pair."),
            st("ROC curve (Receiver Operating Characteristic): plot of TPR on the y-axis against FPR on the x-axis, for all thresholds."),
            st("How to draw it: sort the samples by score from high to low. Start with a threshold above all scores (TPR = 0, FPR = 0). Lower the threshold one step at a time, compute TPR and FPR at each step, plot the point, and join the points."),
            st("Endpoints: (0, 0) at the highest threshold and (1, 1) at the lowest. Draw the diagonal from (0, 0) to (1, 1) as the random-guess line."),
            st("Reading the curve: a perfect classifier goes up to (0, 1), the top-left corner. The closer the curve is to that corner, the better."),
            st("AUC is the area under the ROC curve: 1 is perfect, 0.5 is random, and below 0.5 is worse than random."),
            st("Use: compare classifiers without picking one threshold, pick an operating threshold that balances missed positives against false alarms, and summarise a model by its AUC."),
            st("Example from 2025 Q5(a): at the chosen threshold TPR = 4/5 = 0.8 and FPR = 2/5 = 0.4. One point at (0.4, 0.8) on the ROC plot."),
            st("Limit: on very imbalanced data the ROC can look good while precision is poor, so the precision-recall curve is also checked."),
        ],
        "answer": "TPR = TP/(TP+FN), FPR = FP/(FP+TN). The ROC curve plots TPR against FPR for every threshold, from (0,0) to (1,1), above the diagonal for a useful model. It compares classifiers, and its area (AUC) summarises performance.",
        "checklist": [
            "TPR formula and meaning",
            "FPR formula and meaning",
            "threshold sweep explained",
            "ROC drawn: axes, endpoints, diagonal, perfect corner",
            "AUC meaning",
            "use of the curve",
        ],
        "assumptions": ["Binary classifier that outputs a score or probability."],
        "explain": [
            "TPR asks: of the real positives, how many did I catch?",
            "FPR asks: of the real negatives, how many did I wrongly alarm?",
            "The ROC is a menu of all threshold choices: each point is one choice.",
        ],
        "examTip": "Write both formulas with their denominators (actual positives for TPR, actual negatives for FPR). Then draw the axes, the diagonal and one curve. Slip: putting FPR on the y-axis.",
        "figureHint": "Square plot, x = FPR from 0 to 1, y = TPR from 0 to 1, diagonal dashed, one curve above the diagonal, corner (0,1) marked as perfect.",
    },
}

# ---------------------------------------------------------------- 25-5b (AND gate + BCE, head)
BCE_STEPS = [
    st("Binary cross-entropy (log loss) for one sample: L = -[y log p + (1 - y) log(1 - p)], where y is the actual label (0 or 1) and p = predicted probability of class 1.",
       r"$$L=-\left[y\log p+(1-y)\log(1-p)\right]$$"),
    st("p comes from the sigmoid of the weighted sum z: p = 1 / (1 + e^(-z)). Averaged over n samples the cost is J = (1/n) sum L_i.",
       r"$$p=\frac{1}{1+e^{-z}},\qquad J=\frac{1}{n}\sum_{i=1}^{n}L_i$$"),
    st("Example, y = 1 (true class is 1): if p = 0.9, L = -ln(0.9) = 0.105; if p = 0.1, L = -ln(0.1) = 2.303.",
       r"$$L_{p=0.9}=-\ln 0.9=0.105,\qquad L_{p=0.1}=-\ln 0.1=2.303$$"),
    st("Property 1: L is always 0 or more, because log of a number between 0 and 1 is negative."),
    st("Property 2: L = 0 only for a perfect, certain prediction (p = 1 when y = 1, or p = 0 when y = 0). Any doubt raises L."),
    st("Property 3: it punishes confident wrong answers heavily. As p goes to 0 for a true y = 1, L goes to infinity; at p = 0.1 it is 2.303, at p = 0.9 it is only 0.105."),
    st("Property 4: for logistic regression the cost is convex in the weights, so gradient descent reaches the one global minimum."),
    st("Property 5: the gradient is simple: dL/dw_j = (p - y) x_j, averaged over samples for J. This is why it is used in gradient descent."),
]

P["25-5b"] = {
    "topic": "u5-t3", "kind": "mixed",
    "repeat": rp("none", None, HEAD),
    "solution": {
        "asks": "Implement the AND gate with one artificial neuron (step output), then explain the binary cross-entropy cost and its properties.",
        "terms": [
            {"t": "Artificial neuron", "d": "weighted sum z = w1 x1 + w2 x2 + b passed through an activation (here a step)."},
            {"t": "Step function", "d": "output 1 if z >= 0, otherwise 0."},
            {"t": "Bias b", "d": "shifts the threshold; here it is the -1.5 that makes the neuron need both inputs."},
        ],
        "given": ["AND truth table: (0,0)->0, (0,1)->0, (1,0)->0, (1,1)->1", "Choose w1 = 1, w2 = 1, b = -1.5"],
        "find": ["Output of the neuron for all 4 inputs", "Binary cross-entropy and its properties"],
        "formulas": [
            {"name": "Neuron output", "latex": r"$$z=w_1x_1+w_2x_2+b,\qquad y=\text{step}(z)=\begin{cases}1 & z\ge0\\0 & z<0\end{cases}$$", "where": "x = inputs; w = weights; b = bias"},
            {"name": "Perceptron learning rule", "latex": r"$$w \leftarrow w+\eta\,(t-y)\,x,\qquad b \leftarrow b+\eta\,(t-y)$$", "where": "t = target; y = output; eta = learning rate"},
        ],
        "why": "AND needs both inputs to be 1 before the neuron fires. The weights 1 and 1 add the inputs, and the bias -1.5 sets the firing threshold between 1 and 2, so only (1,1) gives z >= 0.",
        "steps": [
            st("Neuron model: z = w1 x1 + w2 x2 + b; output y = step(z) = 1 if z >= 0, else 0. Use w1 = w2 = 1 and b = -1.5."),
            st("Input (0,0): z = 0 + 0 - 1.5 = -1.5, so y = 0. Target 0. Correct.", r"$$z=1(0)+1(0)-1.5=-1.5\Rightarrow y=0$$"),
            st("Input (0,1): z = 0 + 1 - 1.5 = -0.5, so y = 0. Target 0. Correct.", r"$$z=1(0)+1(1)-1.5=-0.5\Rightarrow y=0$$"),
            st("Input (1,0): z = 1 + 0 - 1.5 = -0.5, so y = 0. Target 0. Correct.", r"$$z=1(1)+1(0)-1.5=-0.5\Rightarrow y=0$$"),
            st("Input (1,1): z = 1 + 1 - 1.5 = 0.5, so y = 1. Target 1. Correct.", r"$$z=1(1)+1(1)-1.5=0.5\Rightarrow y=1$$"),
            st("Truth table: x1 x2 | z | y: 0 0 | -1.5 | 0; 0 1 | -0.5 | 0; 1 0 | -0.5 | 0; 1 1 | 0.5 | 1. Matches AND for all 4 inputs.",
               r"$$\begin{array}{cc|c|c} x_1 & x_2 & z & y\\ \hline 0&0&-1.5&0\\ 0&1&-0.5&0\\ 1&0&-0.5&0\\ 1&1&0.5&1 \end{array}$$"),
            st("Learning the weights (if not given): perceptron rule w <- w + eta (t - y) x; b <- b + eta (t - y). Repeat over the samples until all are correct. Here the weights are chosen by hand, so no update is needed."),
            st("Cost function for classification: binary cross-entropy (log loss)."),
        ] + BCE_STEPS,
        "answer": "AND: y = step(x1 + x2 - 1.5). Outputs (0,0)->0, (0,1)->0, (1,0)->0, (1,1)->1. Binary cross-entropy L = -[y ln p + (1-y) ln(1-p)] (averaged over samples), always >= 0, zero only for perfect certain predictions, heavy penalty for confident wrong answers, convex for logistic regression, gradient (p - y) x. Example: y=1, p=0.9 gives 0.105; p=0.1 gives 2.303.",
        "checklist": [
            "neuron model written as z then step",
            "w1 = w2 = 1, b = -1.5 stated",
            "all 4 weighted sums shown with the result",
            "truth table matches AND",
            "binary cross-entropy formula with sigmoid",
            "at least 4 properties and the 2-value example",
        ],
        "assumptions": [
            "Weights and bias are chosen by hand (the perceptron rule is shown only as a note).",
            "log = natural log (ln), as in the 0.105 and 2.303 values.",
        ],
        "explain": [
            "The neuron adds the two inputs and subtracts 1.5: it fires only when both are 1 (sum 2 gives 0.5).",
            "Cross-entropy is small when the model is confident and right, and huge when it is confident and wrong.",
            "That shape makes it a good cost for yes/no classification.",
        ],
        "examTip": "Write the four z lines in order, then the truth table. For BCE write the formula, then the 2 numeric examples, then the properties. Slip: using log base 10 for the examples.",
        "figureHint": "Draw a neuron: inputs x1, x2 with weights w1, w2 into a sum node with bias b, then a step box giving y. Sketch the step function: 0 below 0, 1 at and above 0.",
    },
    "check": [
        chk("z (0,0)", "1*0+1*0-1.5", -1.5, 1e-9),
        chk("z (0,1)", "1*0+1*1-1.5", -0.5, 1e-9),
        chk("z (1,0)", "1*1+1*0-1.5", -0.5, 1e-9),
        chk("z (1,1)", "1*1+1*1-1.5", 0.5, 1e-9),
        chk("BCE y=1 p=0.9", "-log(0.9)", 0.105361, 1e-5),
        chk("BCE y=1 p=0.1", "-log(0.1)", 2.302585, 1e-5),
        chk("sigmoid at z=0", "1/(1+exp(-0))", 0.5, 1e-9),
    ],
}

# ---------------------------------------------------------------- m25b-2 (OR gate + BCE, concept of 25-5b)
P["m25b-2"] = {
    "topic": "u5-t3", "kind": "mixed",
    "repeat": rp("concept", "25-5b", "Same neuron and cross-entropy as 2025 Q5(b), with the OR gate"),
    "solution": {
        "asks": "Implement the OR gate with an artificial neuron, then discuss the binary cross-entropy cost function and its properties. (The paper says binary entropy; the cost used is binary cross-entropy.)",
        "terms": [
            {"t": "OR gate", "d": "output 1 if at least one input is 1."},
            {"t": "Bias b", "d": "for OR it is -0.5, so one active input (sum 1) is enough to fire."},
        ],
        "given": ["OR truth table: (0,0)->0, (0,1)->1, (1,0)->1, (1,1)->1", "Choose w1 = 1, w2 = 1, b = -0.5"],
        "find": ["Neuron output for all 4 inputs", "Binary cross-entropy and its properties"],
        "formulas": [
            {"name": "Neuron output", "latex": r"$$z=w_1x_1+w_2x_2+b,\qquad y=\text{step}(z)$$", "where": "step = 1 if z >= 0, else 0"},
        ],
        "why": "OR fires when any input is 1. With weights 1 and 1 and bias -0.5, one input gives z = 0.5 (fires) and none gives z = -0.5 (does not fire). The same neuron as AND with a different bias.",
        "steps": [
            st("Neuron model: z = w1 x1 + w2 x2 + b; y = step(z). Use w1 = w2 = 1 and b = -0.5."),
            st("Input (0,0): z = 0 + 0 - 0.5 = -0.5, so y = 0. Target 0. Correct.", r"$$z=1(0)+1(0)-0.5=-0.5\Rightarrow y=0$$"),
            st("Input (0,1): z = 0 + 1 - 0.5 = 0.5, so y = 1. Target 1. Correct.", r"$$z=1(0)+1(1)-0.5=0.5\Rightarrow y=1$$"),
            st("Input (1,0): z = 1 + 0 - 0.5 = 0.5, so y = 1. Target 1. Correct.", r"$$z=1(1)+1(0)-0.5=0.5\Rightarrow y=1$$"),
            st("Input (1,1): z = 1 + 1 - 0.5 = 1.5, so y = 1. Target 1. Correct.", r"$$z=1(1)+1(1)-0.5=1.5\Rightarrow y=1$$"),
            st("Truth table: x1 x2 | z | y: 0 0 | -0.5 | 0; 0 1 | 0.5 | 1; 1 0 | 0.5 | 1; 1 1 | 1.5 | 1. Matches OR for all 4 inputs.",
               r"$$\begin{array}{cc|c|c} x_1 & x_2 & z & y\\ \hline 0&0&-0.5&0\\ 0&1&0.5&1\\ 1&0&0.5&1\\ 1&1&1.5&1 \end{array}$$"),
            st("Perceptron rule (note): w <- w + eta (t - y) x; b <- b + eta (t - y). Not needed here because the weights are set by hand."),
            st("Cost function: the question says binary entropy; the cost used for classification is binary cross-entropy (log loss)."),
        ] + BCE_STEPS,
        "answer": "OR: y = step(x1 + x2 - 0.5). Outputs (0,0)->0, (0,1)->1, (1,0)->1, (1,1)->1. Binary cross-entropy L = -[y ln p + (1-y) ln(1-p)], always >= 0, zero only for perfect certain predictions, heavy penalty for confident wrong answers, convex for logistic regression, gradient (p - y) x. Example: y=1, p=0.9 gives 0.105; p=0.1 gives 2.303.",
        "checklist": [
            "neuron model z then step",
            "w1 = w2 = 1, b = -0.5 stated",
            "all 4 weighted sums and outputs",
            "truth table matches OR",
            "binary cross-entropy formula and sigmoid",
            "at least 4 properties and the 2-value example",
        ],
        "assumptions": [
            "Binary entropy in the question is read as binary cross-entropy (log loss).",
            "log = natural log (ln).",
        ],
        "explain": [
            "OR needs only one input to be 1: a sum of 1 gives 0.5, which is enough.",
            "Only the bias changed from AND (-1.5 to -0.5).",
            "Cross-entropy punishes the model most when it is sure and wrong.",
        ],
        "examTip": "Four z lines, then the table, then the BCE formula and the two numbers, then the properties list. Slip: writing AND bias -1.5 for OR.",
        "figureHint": "Same neuron diagram as AND with bias -0.5, and the step function sketch.",
    },
    "check": [
        chk("z (0,0)", "1*0+1*0-0.5", -0.5, 1e-9),
        chk("z (0,1)", "1*0+1*1-0.5", 0.5, 1e-9),
        chk("z (1,0)", "1*1+1*0-0.5", 0.5, 1e-9),
        chk("z (1,1)", "1*1+1*1-0.5", 1.5, 1e-9),
        chk("BCE y=1 p=0.9", "-log(0.9)", 0.105361, 1e-5),
        chk("BCE y=1 p=0.1", "-log(0.1)", 2.302585, 1e-5),
    ],
}

# ---------------------------------------------------------------- 23-5b (K-means, none)
P["23-5b"] = {
    "topic": "u5-t4", "kind": "mixed",
    "repeat": rp("none", None, HEAD),
    "solution": {
        "asks": "Explain K-means, then run it on the 8 points to get 2 clusters. Initial centroids = observation 1 (1, 1) and observation 5 (3.3, 3.1).",
        "terms": [
            {"t": "K-means", "d": "unsupervised clustering: split the points into K groups around K centroids (means)."},
            {"t": "Centroid", "d": "the mean (x, y) of the points in one cluster."},
        ],
        "given": [
            "Points (x, y): 1 (1, 1); 2 (1.5, 1.5); 3 (1, 0.5); 4 (0.8, 1.2); 5 (3.3, 3.1); 6 (2.58, 3.68); 7 (3.5, 2.8); 8 (3, 3)",
            "K = 2; initial centroids C1 = (1, 1) and C2 = (3.3, 3.1)",
        ],
        "find": ["Clusters after the algorithm converges", "Final centroids"],
        "formulas": [
            {"name": "Distance (Euclidean, squared)", "latex": r"$$d^2=(x-\mu_x)^2+(y-\mu_y)^2$$", "where": "(x, y) = point; (mu_x, mu_y) = centroid"},
            {"name": "New centroid", "latex": r"$$\mu_k=\frac{1}{|C_k|}\sum_{x\in C_k}x$$", "where": "mean of the points in cluster k"},
        ],
        "why": "K-means moves the centroids to the middle of their groups and reassigns points until nothing changes. Each step lowers the total squared distance of points to their centroid.",
        "steps": [
            st("What it is: K-means partitions unlabelled points into K clusters. Each point joins the nearest centroid; each centroid moves to the mean of its points; repeat until the assignments stop changing."),
            st("Algorithm: (1) choose K and initial centroids; (2) assign each point to the nearest centroid; (3) recompute each centroid as the mean of its points; (4) repeat 2 and 3 until no change."),
            st("Assumption: K = 2, Euclidean distance, initial centroids C1 = observation 1 (1, 1) and C2 = observation 5 (3.3, 3.1)."),
            st("Iteration 1: distance from each point to both centroids (squared, then root), and the nearer centroid."),
            st("Worked example for point 6 (2.58, 3.68): to C1, d^2 = (2.58 - 1)^2 + (3.68 - 1)^2 = 2.4964 + 7.1824 = 9.6788; to C2, d^2 = (2.58 - 3.3)^2 + (3.68 - 3.1)^2 = 0.5184 + 0.3364 = 0.8548. Nearer: C2.",
               r"$$d_1^2=(2.58-1)^2+(3.68-1)^2=9.6788,\qquad d_2^2=(2.58-3.3)^2+(3.68-3.1)^2=0.8548$$"),
            st("Distance table, iteration 1 (d^2 and d):",
               r"$$\begin{array}{c|c|c|c|c|c|c} \text{Pt} & (x,y) & d_1^2 & d_1 & d_2^2 & d_2 & \text{Cluster}\\ \hline 1 & (1,1) & 0 & 0 & 9.7 & 3.1145 & C1\\ 2 & (1.5,1.5) & 0.5 & 0.7071 & 5.8 & 2.4083 & C1\\ 3 & (1,0.5) & 0.25 & 0.5 & 12.05 & 3.4713 & C1\\ 4 & (0.8,1.2) & 0.08 & 0.2828 & 9.86 & 3.1401 & C1\\ 5 & (3.3,3.1) & 9.7 & 3.1145 & 0 & 0 & C2\\ 6 & (2.58,3.68) & 9.6788 & 3.1111 & 0.8548 & 0.9246 & C2\\ 7 & (3.5,2.8) & 9.49 & 3.0806 & 0.13 & 0.3606 & C2\\ 8 & (3,3) & 8 & 2.8284 & 0.1 & 0.3162 & C2 \end{array}$$"),
            st("Iteration 1 assignments: cluster C1 = {1, 2, 3, 4}; cluster C2 = {5, 6, 7, 8}."),
            st("New centroid C1 = mean of points 1 to 4: x = (1 + 1.5 + 1 + 0.8) / 4 = 4.3 / 4 = 1.075; y = (1 + 1.5 + 0.5 + 1.2) / 4 = 4.2 / 4 = 1.05. So C1 = (1.075, 1.05).",
               r"$$C_1=\left(\frac{4.3}{4},\frac{4.2}{4}\right)=(1.075,\,1.05)$$"),
            st("New centroid C2 = mean of points 5 to 8: x = (3.3 + 2.58 + 3.5 + 3) / 4 = 12.38 / 4 = 3.095; y = (3.1 + 3.68 + 2.8 + 3) / 4 = 12.58 / 4 = 3.145. So C2 = (3.095, 3.145).",
               r"$$C_2=\left(\frac{12.38}{4},\frac{12.58}{4}\right)=(3.095,\,3.145)$$"),
            st("Iteration 2: use the new centroids. Point 4 to C1: (0.8 - 1.075)^2 + (1.2 - 1.05)^2 = 0.0981 against 9.0501 to C2, so C1. Point 5 to C2: (3.3 - 3.095)^2 + (3.1 - 3.145)^2 = 0.0441 against 9.1531 to C1, so C2."),
            st("Iteration 2 gives the same assignments: {1, 2, 3, 4} and {5, 6, 7, 8}. No point changes cluster, so the centroids do not move and the algorithm stops."),
            st("Final clusters: C1 = {1, 2, 3, 4} with centroid (1.075, 1.05); C2 = {5, 6, 7, 8} with centroid (3.095, 3.145)."),
        ],
        "answer": "Two clusters: {1, 2, 3, 4} with centroid (1.075, 1.05) and {5, 6, 7, 8} with centroid (3.095, 3.145). Converged after 2 iterations (no change in iteration 2).",
        "checklist": [
            "K-means defined as unsupervised, K centroids, mean update",
            "algorithm steps listed",
            "initial centroids stated (obs 1 and obs 5)",
            "distance table for all 8 points to both centroids",
            "assignments, new centroids with the sums shown",
            "iteration 2 shows no change; final clusters named",
        ],
        "assumptions": [
            "Initial centroids = observation 1 (1, 1) and observation 5 (3.3, 3.1), as the problem is solved this way.",
            "Euclidean distance; the S.No column is not a feature.",
        ],
        "explain": [
            "Each point goes to the nearest centre; each centre moves to the middle of its points.",
            "Repeat until no point changes its cluster, then stop.",
            "Points 1 to 4 sit in the lower-left group and points 5 to 8 in the upper-right group.",
        ],
        "examTip": "Write the iteration-1 table with squared distances, then the assignments in one line, then the two centroid sums. Slip: dividing the x-sum by 3 instead of 4.",
        "figureHint": "Scatter of the 8 points with the two initial centroids marked (1,1) and (3.3,3.1), then the final centroids (1.075,1.05) and (3.095,3.145) marked with the two groups circled.",
    },
    "check": [
        chk("d1^2 point 6", "(2.58-1)**2+(3.68-1)**2", 9.6788, 1e-4),
        chk("d2^2 point 6", "(2.58-3.3)**2+(3.68-3.1)**2", 0.8548, 1e-4),
        chk("C1 x", "(1+1.5+1+0.8)/4", 1.075, 1e-9),
        chk("C1 y", "(1+1.5+0.5+1.2)/4", 1.05, 1e-9),
        chk("C2 x", "(3.3+2.58+3.5+3)/4", 3.095, 1e-9),
        chk("C2 y", "(3.1+3.68+2.8+3)/4", 3.145, 1e-9),
        chk("iter2 d^2 pt 4 to C1", "(0.8-1.075)**2+(1.2-1.05)**2", 0.098125, 1e-4),
        chk("iter2 d^2 pt 5 to C2", "(3.3-3.095)**2+(3.1-3.145)**2", 0.04405, 1e-4),
    ],
}

UNIT = {
    "id": "u5",
    "no": 5,
    "title": "Classification and clustering",
    "syllabus": "Board list (sir, Unit V): logistic regression, confusion matrix, classification performance measures, KNN; plus PCA, LDA and some theory. Unit words: classification and clustering; KNN; confusion matrix and ROC; artificial neuron (AND, OR); binary cross-entropy; K-means.",
    "blurb": "KNN by distance and vote; confusion matrix, every performance measure and ROC; the artificial neuron (AND, OR) with binary cross-entropy; and K-means by hand.",
    "weight": "One of five end-semester questions: 14 of 70 marks, (a) or (b). MST: 10 marks, any two of three.",
    "topicOrder": ["u5-t1", "u5-t2", "u5-t3", "u5-t4"],
    "numericalTypes": [
        {"id": "N1", "name": "KNN distance table and vote", "formula": r"$d=\sqrt{\sum(x_i-y_i)^2}$",
         "asked": ["2024 Q5(a)"], "how": "square each difference, sum, root; sort; take K; vote"},
        {"id": "N2", "name": "Confusion matrix measures", "formula": r"$P=\frac{TP}{TP+FP},\ R=\frac{TP}{TP+FN}$",
         "asked": ["2025 Q5(a)", "2024 Q5(b)"], "how": "label samples TP/FN/FP/TN; fill the matrix; divide by column (precision) or row (recall) totals"},
        {"id": "N3", "name": "Neuron truth table (AND, OR)", "formula": r"$y=\text{step}(w_1x_1+w_2x_2+b)$",
         "asked": ["2025 Q5(b)", "MST-2 2025 Q2"], "how": "compute z for the 4 inputs; y = 1 if z >= 0"},
        {"id": "N4", "name": "K-means one iteration", "formula": r"$\mu_k=\frac{1}{|C_k|}\sum_{x\in C_k}x$",
         "asked": ["2023 Q5(b)"], "how": "distance table to both centroids; assign; mean of each cluster; repeat until no change"},
    ],
    "revision": {
        "formulas": [
            {"name": "Euclidean distance (KNN)", "latex": r"$$d=\sqrt{\sum_i(x_i-y_i)^2}$$", "symbols": "x, y points; i feature index"},
            {"name": "Accuracy, precision, recall, specificity, F1", "latex": r"$$\text{Acc}=\frac{TP+TN}{N},\ P=\frac{TP}{TP+FP},\ R=\frac{TP}{TP+FN},\ \text{Spec}=\frac{TN}{TN+FP},\ F_1=\frac{2PR}{P+R}$$", "symbols": "counts from the 2x2 matrix"},
            {"name": "TPR and FPR", "latex": r"$$\text{TPR}=\frac{TP}{TP+FN},\qquad \text{FPR}=\frac{FP}{FP+TN}$$", "symbols": "ROC plots TPR against FPR"},
            {"name": "Neuron and step", "latex": r"$$z=w_1x_1+w_2x_2+b,\qquad y=\begin{cases}1 & z\ge0\\0 & z<0\end{cases}$$", "symbols": "AND: w=1,1, b=-1.5; OR: w=1,1, b=-0.5"},
            {"name": "Binary cross-entropy", "latex": r"$$L=-\left[y\log p+(1-y)\log(1-p)\right]$$", "symbols": "p = sigmoid(z); average over samples"},
            {"name": "K-means centroid", "latex": r"$$\mu_k=\frac{1}{|C_k|}\sum_{x\in C_k}x$$", "symbols": "C_k = points in cluster k"},
        ],
        "definitions": [
            {"term": "KNN", "def": "Lazy, instance-based classifier: majority vote of the K nearest training points."},
            {"term": "Confusion matrix", "def": "2x2 table of actual vs predicted: TP, FN, FP, TN."},
            {"term": "ROC curve", "def": "Plot of TPR against FPR over all thresholds; AUC is the area under it."},
            {"term": "Binary cross-entropy", "def": "Log loss for a 0/1 label and a predicted probability; always >= 0."},
            {"term": "K-means", "def": "Unsupervised clustering: assign to nearest centroid, move centroids to cluster means, repeat."},
        ],
        "mustDraw": [
            {"title": "2x2 confusion matrix with TP, FN, FP, TN", "hint": "rows actual, columns predicted"},
            {"title": "ROC curve", "hint": "x = FPR, y = TPR, diagonal = random, corner (0,1) = perfect"},
            {"title": "Neuron diagram with step function", "hint": "inputs, weights, bias, sum, step output"},
            {"title": "K-means scatter with two centroids", "hint": "8 points, initial centroids, final centroids"},
        ],
        "twoMarkers": [
            {"q": "What is a lazy learner?", "a": "It stores the training data and does all the work at prediction time (KNN)."},
            {"q": "Why use an odd K in KNN?", "a": "An odd K cannot tie in a two-class vote."},
            {"q": "Precision or recall?", "a": "Precision = TP/(TP+FP); recall = TP/(TP+FN)."},
            {"q": "What bias makes AND?", "a": "w1 = w2 = 1, b = -1.5."},
        ],
        "sevenMarkers": [
            {"title": "KNN classification", "steps": ["state K and distance", "distance to each training point (squared, then root)", "rank; take K nearest", "majority vote", "state class"], "keywords": ["lazy", "K nearest", "Euclidean", "majority vote"]},
            {"title": "Confusion matrix metrics", "steps": ["label each sample TP/FN/FP/TN", "fill the matrix; count totals", "accuracy, precision, recall, specificity, F1", "TPR, FPR for ROC"], "keywords": ["TP", "FN", "FP", "TN", "F1"]},
            {"title": "K-means iteration", "steps": ["initial centroids", "distance table to each centroid", "assign nearest", "new centroid = mean", "repeat until no change"], "keywords": ["centroid", "assignment", "convergence"]},
        ],
        "checklist": [
            "Label TP, TN, FP, FN before any metric",
            "Write the formula, then the substitution, then the value",
            "Neuron: show z for every input, then the step",
            "K-means: state the initial centroids and stop rule",
            "Round to 4 decimals and say so",
        ],
    },
    "map": [
        {"h": "KNN: 2024 Q5(a) numerical with K = 3, plus 2022 Q5(a) theory (2 papers)", "sub": ["distance table, rank, vote; theory of K choice, pros and cons"]},
        {"h": "Confusion matrix and metrics: 5 items (2025 Q5(a), 2023 Q5(a), 2022 Q5(b), 2024 Q5(b), MST-2 Q3)", "sub": ["2x2 with counts; 3-class per-class P, R, F1; ROC and TPR/FPR theory"]},
        {"h": "Artificial neuron AND / OR with binary cross-entropy: 2 items (2025 Q5(b), MST-2 Q2)", "sub": ["truth table with z for 4 inputs; BCE formula, 2 numeric values, properties"]},
        {"h": "K-means by hand: 1 item (2023 Q5(b))", "sub": ["iteration table to 2 centroids; new centroids; iteration 2 no change"]},
    ],
}

TOPIC_1 = {
    "id": "u5-t1", "unit": "u5", "order": 1, "title": "KNN classification", "priority": "high",
    "intro": {
        "what": "KNN classifies a new point by the majority class of its K nearest training points, using a distance.",
        "why": "It is the simplest classifier to explain, and the paper asks for it as a full discussion plus a numerical vote.",
        "learn": ["state the 5 algorithm steps", "compute Euclidean and Manhattan distances", "choose K (odd, sqrt(n), cross-validation)", "give the vote and the class"],
    },
    "beginner": [
        {"h": "The idea", "body": ["Find the K training points closest to the new point, then let them vote. The class with most votes wins. KNN stores the data and does no training."]},
        {"h": "The distance and the vote", "body": ["Euclidean: square each difference, add, take the root. Sort the distances, take the K smallest, count the classes. Example: Good, Good, Bad gives Good."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "KNN is a lazy, instance-based supervised classifier. For a new point it computes distances to all training points, takes the K nearest, and returns the majority class.",
        "book": "Euclidean d = sqrt(sum (xi - yi)^2); Manhattan d = sum |xi - yi|; choose odd K, near sqrt(n), by cross-validation.",
        "simple": "Ask the K closest neighbours and go with the majority.",
        "real": "You judge a new restaurant by what the three nearest reviews say.",
    },
    "exam": {
        "two": "Define KNN and state the vote in one line: class = most common class among the K nearest points.",
        "three": "State the lazy nature, the distance formula, and how K is chosen.",
        "seven": "Write the 5 algorithm steps, the Euclidean formula, a small distance table (squared then root), the rank, the vote, the class, and pros and cons.",
        "mistakes": ["Forgetting to sort before taking K", "Using an even K for two classes", "Dividing by the wrong total", "Skipping feature scaling"],
    },
    "recall": {
        "short": [
            {"id": "u5-t1-s1", "marks": 2, "q": "What is a lazy learner?", "a": "It stores the training data and does all the work at prediction time, with no model fitted in advance."},
            {"id": "u5-t1-s2", "marks": 2, "q": "Why is an odd K preferred for two classes?", "a": "An odd K gives no tie in the majority vote."},
            {"id": "u5-t1-s3", "marks": 3, "q": "Give the Euclidean distance between (3,7) and (3,4).", "a": "sqrt((3-3)^2 + (7-4)^2) = sqrt(9) = 3."},
        ],
        "mcq": [
            {"id": "u5-t1-m1", "marks": 1, "q": "KNN prediction is decided by", "options": ["the mean of all points", "majority vote of the K nearest", "the largest feature", "a fitted line"], "answer": 1,
             "why": ["Mean of all points is not KNN.", "Correct: majority vote of the K nearest.", "A feature does not decide the class.", "A fitted line is regression, not KNN."]},
            {"id": "u5-t1-m2", "marks": 1, "q": "Good, Good, Bad are the 3 nearest neighbours. The class is", "options": ["Bad", "Good", "tie", "unknown"], "answer": 1,
             "why": ["Bad has only 1 vote.", "Correct: Good has 2 votes.", "No tie: 2 against 1.", "KNN always gives a class here."]},
            {"id": "u5-t1-m3", "marks": 1, "q": "A common starting K for n = 16 training points is", "options": ["2", "4", "8", "16"], "answer": 1,
             "why": ["2 is even, avoid it for two classes.", "Correct: sqrt(16) = 4.", "8 is n/2, not sqrt(n).", "16 is all points, not sqrt(n)."]},
        ],
    },
    "summary": {
        "takeaways": [
            "KNN is lazy and instance-based: no training step.",
            "Distances: Euclidean sqrt(sum of squared differences), Manhattan sum of absolute differences.",
            "Steps: choose K, compute distances, sort, take K nearest, vote.",
            "Use odd K; start near sqrt(n); confirm by cross-validation.",
            "Scale features first; prediction is slow on big data.",
        ],
        "oneMinute": "KNN finds the K closest training points by distance and returns the majority class. Choose an odd K, scale the features, and check K by cross-validation.",
    },
}

TOPIC_2 = {
    "id": "u5-t2", "unit": "u5", "order": 2, "title": "Confusion matrix and performance measures", "priority": "high",
    "intro": {
        "what": "A confusion matrix counts correct and wrong predictions; every performance measure is a ratio of its counts.",
        "why": "Five of the ten paper items are this topic, including the ROC curve.",
        "learn": ["fill a 2x2 matrix from pairs", "compute accuracy, precision, recall, specificity, F1, FPR", "explain ROC and AUC", "handle a 3-class matrix per class"],
    },
    "beginner": [
        {"h": "The 2x2 matrix", "body": ["Rows are actual, columns are predicted. TP and TN are correct; FP and FN are the two kinds of error."]},
        {"h": "The metrics", "body": ["Accuracy = (TP+TN)/N. Precision = TP/(TP+FP). Recall = TP/(TP+FN). Specificity = TN/(TN+FP). F1 = 2PR/(P+R)."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "For binary classification, TP, TN, FP and FN come from comparing actual and predicted labels. Accuracy, precision, recall (TPR), specificity, FPR and F1 are ratios of these counts. ROC plots TPR against FPR over all thresholds.",
        "book": "Accuracy (TP+TN)/N; precision TP/(TP+FP); recall TP/(TP+FN); specificity TN/(TN+FP); FPR FP/(FP+TN); F1 2TP/(2TP+FP+FN).",
        "simple": "Count the four outcomes, then divide in the right place.",
        "real": "A smoke alarm: a real fire caught is recall; a false alarm is FP.",
    },
    "exam": {
        "two": "Write the 2x2 matrix with the counts, then accuracy in one line.",
        "three": "Matrix, accuracy, precision and recall with formulas and values.",
        "seven": "Label each sample, fill the matrix, check totals, then every metric with formula and value, then ROC: TPR against FPR, threshold sweep, diagonal, AUC.",
        "mistakes": ["Dividing precision by the actual total", "Confusing FN and FP", "Plotting FPR on the y-axis", "Forgetting the row and column totals check"],
    },
    "recall": {
        "short": [
            {"id": "u5-t2-s1", "marks": 2, "q": "Define precision.", "a": "Precision = TP/(TP+FP): of the predicted positives, the fraction truly positive."},
            {"id": "u5-t2-s2", "marks": 2, "q": "What is FPR?", "a": "FPR = FP/(FP+TN): the fraction of actual negatives wrongly flagged positive."},
            {"id": "u5-t2-s3", "marks": 3, "q": "With TP 4, FN 1, FP 2, TN 3, find recall.", "a": "Recall = 4/(4+1) = 0.8."},
        ],
        "mcq": [
            {"id": "u5-t2-m1", "marks": 1, "q": "Recall is the same as", "options": ["specificity", "precision", "TPR", "FPR"], "answer": 2,
             "why": ["Specificity is TN/(TN+FP).", "Precision divides by predicted positives.", "Correct: TPR = TP/(TP+FN) = recall.", "FPR is the false alarm rate."]},
            {"id": "u5-t2-m2", "marks": 1, "q": "The top-left corner of a ROC plot is", "options": ["random", "perfect", "worst", "no threshold"], "answer": 1,
             "why": ["Random is the diagonal.", "Correct: FPR 0 and TPR 1.", "Worst is bottom-right.", "Every point has a threshold."]},
            {"id": "u5-t2-m3", "marks": 1, "q": "F1 is the harmonic mean of", "options": ["accuracy and FPR", "precision and recall", "TP and TN", "AUC and accuracy"], "answer": 1,
             "why": ["Those are not the pair in F1.", "Correct: F1 = 2PR/(P+R).", "TP and TN are counts, not rates.", "AUC is not part of F1."]},
        ],
    },
    "summary": {
        "takeaways": [
            "Matrix rows are actual, columns predicted.",
            "Precision divides by predicted positives; recall by actual positives.",
            "F1 = 2TP/(2TP+FP+FN) is high only when precision and recall are both high.",
            "ROC plots TPR against FPR over all thresholds; AUC summarises it.",
            "For 3 classes, compute precision, recall and F1 per class, then average.",
        ],
        "oneMinute": "Fill the 2x2 matrix, then divide each count by its correct total: precision by the predicted column, recall by the actual row. ROC sweeps the threshold and plots TPR against FPR.",
    },
}

TOPIC_3 = {
    "id": "u5-t3", "unit": "u5", "order": 3, "title": "Artificial neuron, logistic regression and binary cross-entropy", "priority": "high",
    "intro": {
        "what": "An artificial neuron sums weighted inputs and applies an activation; with a step it computes AND or OR. Logistic regression uses a sigmoid and is trained with binary cross-entropy.",
        "why": "Two MST and end-sem items ask for the AND/OR neuron and the cost function.",
        "learn": ["write z = w1 x1 + w2 x2 + b and the step", "AND: w 1,1 b -1.5; OR: w 1,1 b -0.5", "binary cross-entropy formula and 4 properties"],
    },
    "beginner": [
        {"h": "The neuron", "body": ["Compute z = w1 x1 + w2 x2 + b. Output 1 if z is 0 or more, else 0. AND needs b = -1.5 so only (1,1) gives z = 0.5. OR uses b = -0.5."]},
        {"h": "The cost", "body": ["Binary cross-entropy L = -[y log p + (1-y) log(1-p)]. It is near 0 when the probability p is right and confident, and large when confident and wrong."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "A neuron computes z = w.x + b and an activation. A step activation gives AND and OR. Logistic regression uses p = sigmoid(z) and the binary cross-entropy cost, which is convex in the weights.",
        "book": "z = w1x1 + w2x2 + b; step: 1 if z >= 0; L = -[y ln p + (1-y) ln(1-p)]; gradient (p - y) x.",
        "simple": "Add the inputs with weights, subtract the bias, and switch on if the total is positive.",
        "real": "A bouncer who lets you in only if enough of the conditions are met.",
    },
    "exam": {
        "two": "State the neuron output rule and one bias value for AND.",
        "three": "Truth table with z for all 4 inputs, and the result.",
        "seven": "Neuron model, z for each input in order, truth table, then BCE formula, the two numeric values (0.105, 2.303) and the properties.",
        "mistakes": ["Using bias -1.5 for OR", "Using log base 10 in the BCE examples", "Forgetting to average over samples", "Writing binary entropy instead of cross-entropy"],
    },
    "recall": {
        "short": [
            {"id": "u5-t3-s1", "marks": 2, "q": "Write the neuron output rule.", "a": "z = w1 x1 + w2 x2 + b; y = 1 if z >= 0, else 0."},
            {"id": "u5-t3-s2", "marks": 2, "q": "Which bias gives OR?", "a": "b = -0.5 with w1 = w2 = 1."},
            {"id": "u5-t3-s3", "marks": 3, "q": "Compute L for y = 1, p = 0.9.", "a": "L = -ln(0.9) = 0.105."},
        ],
        "mcq": [
            {"id": "u5-t3-m1", "marks": 1, "q": "For AND with w1 = w2 = 1, the bias is", "options": ["-0.5", "-1.5", "0.5", "1.5"], "answer": 1,
             "why": ["-0.5 is OR.", "Correct: z = 1 + 1 - 1.5 = 0.5 only at (1,1).", "A positive bias fires too often.", "Positive bias fires too often."]},
            {"id": "u5-t3-m2", "marks": 1, "q": "Binary cross-entropy for y = 1, p = 0.1 is about", "options": ["0.105", "0.5", "2.303", "0"], "answer": 2,
             "why": ["0.105 is for p = 0.9.", "0.5 is the sigmoid at z = 0.", "Correct: -ln(0.1) = 2.303.", "0 only for perfect confident predictions."]},
            {"id": "u5-t3-m3", "marks": 1, "q": "The binary cross-entropy is", "options": ["always negative", "always 0 or more", "always 1", "a sum of inputs"], "answer": 1,
             "why": ["Log of a number under 1 is negative, so minus log is positive.", "Correct: L is 0 or more.", "L is not fixed at 1.", "It is a loss, not an input sum."]},
        ],
    },
    "summary": {
        "takeaways": [
            "The neuron computes z = w.x + b, then a step.",
            "AND: w 1,1 and b = -1.5; OR: w 1,1 and b = -0.5.",
            "Binary cross-entropy is -[y ln p + (1-y) ln(1-p)], averaged over samples.",
            "It is 0 or more; 0 only for perfect confident predictions.",
            "It punishes confident wrong answers: p = 0.1 for y = 1 gives 2.303.",
        ],
        "oneMinute": "Neuron: z = w1x1 + w2x2 + b, output 1 if z >= 0. AND uses b = -1.5, OR uses b = -0.5. Cross-entropy is -[y ln p + (1-y) ln(1-p)], always 0 or more, and heavy on confident wrong answers.",
    },
}

TOPIC_4 = {
    "id": "u5-t4", "unit": "u5", "order": 4, "title": "K-means clustering", "priority": "medium",
    "intro": {
        "what": "K-means groups unlabelled points into K clusters by repeatedly assigning points to the nearest centroid and moving each centroid to the mean of its points.",
        "why": "The 2023 paper asks for a full run on 8 points with 2 clusters.",
        "learn": ["state the algorithm", "build the iteration table", "compute new centroids as means", "stop when assignments do not change"],
    },
    "beginner": [
        {"h": "The loop", "body": ["Assign each point to the nearest centroid. Move each centroid to the mean of its cluster. Repeat until no point changes cluster."]},
        {"h": "Checking the run", "body": ["Squared distances are enough to assign points. Centroids are sums divided by the count (4 points here, so divide by 4)."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "K-means is an unsupervised partitioning method. With initial centroids, each point is assigned to the nearest one, centroids are recomputed as cluster means, and the process repeats until the assignments are stable.",
        "book": "Assignment: nearest centroid by Euclidean distance. Update: mu_k = mean of points in C_k. Stop: no change in assignments.",
        "simple": "Pick K centres, group points by nearest centre, move the centres to their group middles, repeat.",
        "real": "Dividing a class into two seating groups by moving the group leaders to the middle of their group.",
    },
    "exam": {
        "two": "State what K-means does and the update rule (mean of the cluster).",
        "three": "Write the algorithm steps and say what is done in each iteration.",
        "seven": "Definition, algorithm, initial centroids stated, the iteration-1 table with squared and actual distances, assignments, new centroids with sums, iteration 2 check, final clusters.",
        "mistakes": ["Dividing by 3 instead of 4", "Forgetting to state the initial centroids", "Stopping before checking iteration 2", "Writing the S.No column as a feature"],
    },
    "recall": {
        "short": [
            {"id": "u5-t4-s1", "marks": 2, "q": "What is the centroid of a cluster?", "a": "The mean (x, y) of the points assigned to it."},
            {"id": "u5-t4-s2", "marks": 2, "q": "When does K-means stop?", "a": "When no point changes cluster between two iterations."},
            {"id": "u5-t4-s3", "marks": 3, "q": "New x-centroid of points with x = 1, 1.5, 1, 0.8.", "a": "(1 + 1.5 + 1 + 0.8) / 4 = 4.3 / 4 = 1.075."},
        ],
        "mcq": [
            {"id": "u5-t4-m1", "marks": 1, "q": "K-means is", "options": ["supervised", "unsupervised", "regression", "a neuron"], "answer": 1,
             "why": ["It uses no labels.", "Correct: it groups unlabelled points.", "It predicts no value.", "A neuron is a different model."]},
            {"id": "u5-t4-m2", "marks": 1, "q": "A new centroid is the", "options": ["median of all points", "first point", "mean of its cluster", "maximum point"], "answer": 2,
             "why": ["Median is not used.", "The first point is only the initial centroid.", "Correct: the mean of the cluster's points.", "Maximum is not a centroid."]},
            {"id": "u5-t4-m3", "marks": 1, "q": "The run stops when", "options": ["K steps are done", "assignments do not change", "the centroids equal the points", "the distance is 0"], "answer": 1,
             "why": ["K is the number of clusters, not steps.", "Correct: no assignment changes.", "Not required.", "Distance is rarely 0."]},
        ],
    },
    "summary": {
        "takeaways": [
            "K-means is unsupervised: it groups unlabelled points.",
            "Assign each point to its nearest centroid.",
            "Move each centroid to the mean of its points.",
            "Stop when no point changes cluster.",
            "Here the clusters are {1,2,3,4} and {5,6,7,8}.",
        ],
        "oneMinute": "K-means: assign to nearest centroid, move centroids to cluster means, repeat until stable. From (1,1) and (3.3,3.1) it gives centroids (1.075,1.05) and (3.095,3.145) and two clusters of four points.",
    },
}

if __name__ == "__main__":
    with open(os.path.join(OUT, "pyq-solutions.json"), "w", encoding="utf-8") as f:
        json.dump(P, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "unit.json"), "w", encoding="utf-8") as f:
        json.dump(UNIT, f, ensure_ascii=False, indent=1)
    for name, t in (("topic-1.json", TOPIC_1), ("topic-2.json", TOPIC_2), ("topic-3.json", TOPIC_3), ("topic-4.json", TOPIC_4)):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            json.dump(t, f, ensure_ascii=False, indent=1)
    print("wrote 10 pyq entries, unit.json and 4 topic files to", OUT)
