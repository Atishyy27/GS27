"""Expand the 10 unit-5 PYQ solutions for a beginner (one guarded run).

Edits only units/u5/pyq-solutions.json, step lists only:
  - a 'Question type / How to recognise it / Method in one line' step at the very start
  - 1-3 'Basics' steps (from zero, one tiny example each)
  - extra arithmetic steps inserted between the original steps (original steps are kept, in order)
  - 'Final answer box:' step after each numerical part
  - a 'How to write it for N marks' guide for theory parts

answer, check, topic, kind, repeat and every other key are not touched.
Run once:  python packs/ME46327/tools/expand_u5.py   (it refuses to run twice)
Do not run gen_u5.py (that rebuilds the file from scratch and would drop this work).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
PATH = os.path.join(PACK, "units", "u5", "pyq-solutions.json")


def S(say, latex=None):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


PLANS = {}

# ---------------------------------------------------------------- 22-5a  KNN theory (14 marks)
PLANS["22-5a"] = {
    "head": S("Question type: KNN classification, theory answer (14 marks). How to recognise it: the question says 'Discuss the KNN method' and gives no data table, so the answer is words, steps and formulas. Method in one line: say what KNN is, list the steps (choose K, distances, sort, keep K, vote), give the distance formulas, then choice of K and pros and cons."),
    "basics": [
        S("Basics 1: supervised means every training point already has a label (Good or Bad). KNN copies the labels of the nearest labelled points to label a new point."),
        S("Basics 2: distance is how far apart two points are. Example: A = (1, 2) and B = (4, 6). The differences are 4 - 1 = 3 and 6 - 2 = 4. Euclidean distance = sqrt(3^2 + 4^2) = sqrt(9 + 16) = sqrt(25) = 5.",
          r"$$d=\sqrt{(4-1)^2+(6-2)^2}=\sqrt{9+16}=\sqrt{25}=5$$"),
        S("Basics 3: majority vote means count the labels and take the most common one. Example: K = 5 with neighbours Good, Bad, Good, Good, Bad gives Good 3 and Bad 2, so the class is Good."),
    ],
    "ins": {
        4: [S("Worked pair: new point (3, 7), training point (7, 7). Euclidean: differences 3 - 7 = -4 and 7 - 7 = 0; sum of squares 16 + 0 = 16; root 4. Manhattan: |3 - 7| + |7 - 7| = 4 + 0 = 4.",
              r"$$d_{\text{Euc}}=\sqrt{(3-7)^2+(7-7)^2}=\sqrt{16}=4,\qquad d_{\text{Man}}=|3-7|+|7-7|=4$$")],
        5: [S("Sorting example: distances 4, 2 and 5 sorted from smallest to largest are 2, 4, 5. With K = 2, keep the points at distance 2 and 4 and drop the one at 5.")],
        6: [S("Vote example: the 3 kept points are Good, Good, Bad. Count Good = 2 and Bad = 1. The majority is Good, so the new point is Good.")],
        7: [S("Why odd K: with K = 4 and two classes, 2 Good and 2 Bad is a tie and the vote cannot decide. With K = 3, one class always has at least 2 of the 3 votes.")],
    },
    "tail": [
        S("How to write it for 14 marks: (1) Definition line: KNN classifies a new point by the majority class of its K nearest labelled training points. (2) 8-12 points with formulas: supervised and lazy; the 4 steps; Euclidean and Manhattan formulas; choice of K (odd, near sqrt(n), cross-validation); scaling; ties; pros and cons. (3) One small example: K = 3 with Good, Good, Bad gives Good. (4) Diagram: a scatter of Good and Bad points, the new point in the middle, and a circle through its 3 nearest points. (5) Closing line: KNN is simple and needs no training, but it is slow on big data and needs scaled features."),
    ],
}

# ---------------------------------------------------------------- 24-5a  KNN numbers + theory (14 marks)
PLANS["24-5a"] = {
    "head": S("Question type: KNN classification with numbers (test point (3, 7), K = 3), then KNN theory (14 marks). How to recognise it: a table of training points with labels Good or Bad, a new point to classify, and the words 'Use K = 3'. Method in one line: find the distance from the new point to every training point, rank them, take the 3 nearest, and vote."),
    "basics": [
        S("Basics 1: each training point is (x1, x2, label). The new point (3, 7) has no label yet; KNN gives it a label from its nearest neighbours."),
        S("Basics 2: distance between (0, 0) and (3, 4) = sqrt(3^2 + 4^2) = sqrt(9 + 16) = sqrt(25) = 5. The same idea is used for every training point below.",
          r"$$d=\sqrt{(3-0)^2+(4-0)^2}=\sqrt{25}=5$$"),
        S("Basics 3: vote with K = 3. Neighbours Good, Good, Bad give Good 2 and Bad 1, so Good wins."),
    ],
    "ins": {
        1: [S("Rule for each training point (a, b): take the differences 3 - a and 7 - b, square each, add the squares to get d^2, then take the square root to get d.",
              r"$$d^2=(3-a)^2+(7-b)^2,\qquad d=\sqrt{d^2}$$")],
        2: [S("Point (7, 7): differences 3 - 7 = -4 and 7 - 7 = 0. Squares 16 and 0. Sum 16, so d = 4. Class Bad.")],
        3: [S("Point (7, 4): differences 3 - 7 = -4 and 7 - 4 = 3. Squares 16 and 9. Sum 25, so d = 5. Class Bad.")],
        4: [S("Point (3, 4): differences 3 - 3 = 0 and 7 - 4 = 3. Squares 0 and 9. Sum 9, so d = 3. Class Good.")],
        5: [S("Point (1, 4): differences 3 - 1 = 2 and 7 - 4 = 3. Squares 4 and 9. Sum 13, so d = sqrt(13). Check: 3.6^2 = 12.96 is a bit low and 3.61^2 = 13.03 is a bit high, so d = 3.6056. Class Good.")],
        6: [S("Sort the four distances from smallest to largest: 3 (rank 1), 3.6056 (rank 2), 4 (rank 3), 5 (rank 4). The 3 nearest are ranks 1 to 3.")],
        7: [S("Count the classes of the 3 nearest: (3, 4) Good gives Good 1; (1, 4) Good gives Good 2; (7, 7) Bad gives Bad 1.")],
        8: [S("Majority: Good has 2 votes out of 3 and Bad has 1. Good wins.")],
        9: [S("Final answer box: the new paper tissue (X1 = 3, X2 = 7) is Good (2 Good votes out of K = 3).")],
    },
    "tail": [
        S("How to write the KNN theory for 14 marks: (1) Definition line: KNN is a supervised, lazy classifier that takes a majority vote among the K nearest labelled points. (2) 8-12 points with formulas: algorithm steps 1 to 5; Euclidean and Manhattan formulas; odd K; start near sqrt(n); cross-validation; pros and cons. (3) One small example: the numbers above, where K = 3 gives Good (2 votes to 1). (4) Diagram: a scatter with the new point and a circle through its 3 nearest points. (5) Closing line: the new tissue (3, 7) is Good; KNN needs scaled features and is slow on large data."),
    ],
}

# ---------------------------------------------------------------- 23-5a  confusion matrix + ROC (14 marks)
PLANS["23-5a"] = {
    "head": S("Question type: confusion matrix for a binary classifier (accuracy, precision, recall, specificity, F1), and ROC curve theory (14 marks). How to recognise it: the words 'confusion matrix for binary classification' and 'define Accuracy, Precision, Recall, Specificity and F1', plus 'Receiver Operating Characteristics'. Method in one line: draw the 2x2 table, name the four cells, write each formula with its denominator, then explain ROC as TPR against FPR."),
    "basics": [
        S("Basics 1: the positive class is the one you are looking for. Example: Cat is positive when the question is 'is it a cat?'. Dog is then negative."),
        S("Basics 2: TP = positive predicted positive (cat called cat, correct). TN = negative predicted negative (dog called dog, correct). FP = negative predicted positive (dog called cat, false alarm). FN = positive predicted negative (cat called dog, missed cat)."),
        S("Basics 3: in a confusion matrix the rows are the actual class and the columns the predicted class. The top-left cell is TP when the positive class is listed first."),
    ],
    "ins": {
        5: [S("Each measure has a denominator that tells you what to divide by: accuracy by N (all samples), precision by the predicted positives (column total), recall and specificity by the actual class (row total).")],
        11: [S("Example with TP = 4, FN = 1, FP = 2, TN = 3: TPR = 4 / (4 + 1) = 0.8; FPR = 2 / (2 + 3) = 0.4.",
               r"$$\text{TPR}=\frac{4}{4+1}=0.8,\qquad \text{FPR}=\frac{2}{2+3}=0.4$$")],
    },
    "tail": [
        S("Worked example, one metric per step: TP = 4, FN = 1, FP = 2, TN = 3, N = 10."),
        S("Accuracy = (TP + TN) / N = (4 + 3) / 10 = 7 / 10 = 0.7.", r"$$\text{Acc}=\frac{4+3}{10}=0.7$$"),
        S("Precision = TP / (TP + FP) = 4 / (4 + 2) = 4 / 6 = 2 / 3 = 0.6667.", r"$$P=\frac{4}{4+2}=\frac{2}{3}=0.6667$$"),
        S("Recall = TP / (TP + FN) = 4 / (4 + 1) = 4 / 5 = 0.8.", r"$$R=\frac{4}{4+1}=0.8$$"),
        S("Specificity = TN / (TN + FP) = 3 / (3 + 2) = 3 / 5 = 0.6.", r"$$\text{Spec}=\frac{3}{3+2}=0.6$$"),
        S("F1 = 2TP / (2TP + FP + FN) = 8 / (8 + 2 + 1) = 8 / 11 = 0.7273.", r"$$F_1=\frac{8}{8+2+1}=0.7273$$"),
        S("Final answer box: accuracy 0.7, precision 0.6667, recall 0.8, specificity 0.6, F1 0.7273 (FPR 0.4)."),
        S("How to write it for 14 marks: (1) Definition line: a confusion matrix is a 2x2 table of actual against predicted classes; ROC is a plot of TPR against FPR over all thresholds. (2) 8-12 points with formulas: TP, TN, FP, FN in one line each; accuracy, precision, recall, specificity and F1 with formulas; the precision-recall trade-off; ROC axes, drawing steps, diagonal, AUC. (3) One small example: TP 4, FN 1, FP 2, TN 3 gives accuracy 0.7, precision 0.6667, recall 0.8. (4) Diagram: the labelled 2x2 table, and the ROC square with the diagonal. (5) Closing line: the matrix gives every measure, and the ROC curve shows the trade-off at every threshold."),
    ],
}

# ---------------------------------------------------------------- 22-5b  performance measures (14 marks)
PLANS["22-5b"] = {
    "head": S("Question type: performance measures for a classifier (theory, 14 marks, with a worked matrix). How to recognise it: 'What are the different performance measure for a classifier', with no data table, so you name and define measures. Method in one line: start from TP, TN, FP, FN and N, define each measure with its formula and a one-line meaning, then show the worked numbers for accuracy, F1, kappa and MCC."),
    "basics": [
        S("Basics 1: TP, TN, FP, FN are counts from the confusion matrix. N = TP + TN + FP + FN is the total number of samples."),
        S("Basics 2: a fraction is a part over a whole. Example: 7 correct out of 10 gives 7/10 = 0.7, which is 70 percent."),
        S("Basics 3: accuracy can mislead when classes are unequal. Example: 95 normal and 5 fraud samples. A model that always says normal is right 95 times out of 100 (accuracy 0.95) yet finds 0 frauds."),
    ],
    "ins": {
        2: [S("Same matrix as 2025 Q5(a): TP = 4, TN = 3, FP = 2, FN = 1, N = 10. Accuracy = (4 + 3) / 10 = 7 / 10 = 0.7.")],
        3: [S("Error rate = (FP + FN) / N = (2 + 1) / 10 = 3 / 10 = 0.3, which is 1 - 0.7.")],
        4: [S("Precision = 4 / (4 + 2) = 4 / 6 = 2 / 3 = 0.6667.")],
        5: [S("Recall = 4 / (4 + 1) = 4 / 5 = 0.8.")],
        6: [S("Specificity = 3 / (3 + 2) = 0.6. FPR = 2 / (2 + 3) = 0.4. Check: 1 - 0.6 = 0.4.")],
        7: [S("F1 = 2 x 0.6667 x 0.8 / (0.6667 + 0.8) = 1.0667 / 1.4667 = 0.7273. Same as 8 / 11 = 0.7273.")],
        11: [S("Kappa counts: actual positives = TP + FN = 4 + 1 = 5; actual negatives = TN + FP = 3 + 2 = 5; predicted positives = TP + FP = 4 + 2 = 6; predicted negatives = TN + FN = 3 + 1 = 4.")],
        12: [S("Step by step: p_o = 0.7; p_e = (6 x 5 + 4 x 5) / 100 = 50 / 100 = 0.5; kappa = (0.7 - 0.5) / (1 - 0.5) = 0.2 / 0.5 = 0.4.")],
        13: [S("MCC numerator: TP x TN - FP x FN = 4 x 3 - 2 x 1 = 12 - 2 = 10. Denominator: the four totals (TP + FP) = 6, (TP + FN) = 5, (TN + FP) = 5, (TN + FN) = 4; their product 6 x 5 x 5 x 4 = 600; square root = 24.4949.")],
        14: [S("Final answer box: kappa = 0.4 and MCC = 10 / 24.4949 = 0.4082 for the 2025 Q5(a) matrix (accuracy 0.7, F1 0.7273).")],
    },
    "tail": [
        S("How to write it for 14 marks: (1) Definition line: performance measures are numbers computed from the confusion matrix that show how well a classifier separates the classes. (2) 8-12 points with formulas: accuracy, error rate, precision, recall, specificity, FPR, F1, ROC-AUC, PR curve, log loss, kappa, MCC, each with its formula and a one-line meaning. (3) One small example: TP 4, FN 1, FP 2, TN 3 gives accuracy 0.7 and F1 0.7273. (4) Diagram: the labelled 2x2 matrix with row and column totals. (5) Closing line: accuracy for balanced classes, precision when false alarms cost most, recall when misses cost most, PR curve or MCC for rare classes."),
    ],
}

# ---------------------------------------------------------------- m25b-3  TPR, FPR, ROC (10 marks)
PLANS["m25b-3"] = {
    "head": S("Question type: TPR, FPR and the ROC curve (theory, 10 marks). How to recognise it: 'Define and explain True Positive Rate, False Positive Rate' and 'how ROC curve is drawn'. Method in one line: write TPR and FPR with their denominators, explain the score and the threshold, then draw the curve from (0, 0) to (1, 1) and state its use."),
    "basics": [
        S("Basics 1: a model gives each sample a score. A threshold turns the score into a class. Example: threshold 0.5 with scores 0.9, 0.6, 0.3 gives positive, positive, negative."),
        S("Basics 2: a rate is a fraction of one group, written as part over whole. Example: 1 out of 4 is 1/4 = 0.25."),
        S("Basics 3: ROC axes: x = FPR, y = TPR. A point at x = 0.4, y = 0.8 means 40 percent of the negatives were flagged and 80 percent of the positives were caught."),
    ],
    "ins": {
        1: [S("Example for TPR: 5 actual positives and the model catches 4, so TPR = 4 / 5 = 0.8.")],
        2: [S("Example for FPR: 5 actual negatives and the model wrongly flags 2, so FPR = 2 / 5 = 0.4.")],
        6: [S("Example of the sweep: a threshold above every score flags nothing, so TPR = 0 and FPR = 0 (point (0, 0)). A threshold below every score flags everything, so TPR = 1 and FPR = 1 (point (1, 1)). Each threshold in between gives one more point.")],
        11: [S("Numbers: TPR = 4 / (4 + 1) = 4 / 5 = 0.8; FPR = 2 / (2 + 3) = 2 / 5 = 0.4.",
               r"$$\text{TPR}=\frac{4}{5}=0.8,\qquad \text{FPR}=\frac{2}{5}=0.4$$"),
             S("Final answer box: TPR = 0.8 and FPR = 0.4, so the point (FPR, TPR) = (0.4, 0.8) on the ROC plot.")],
    },
    "tail": [
        S("How to write it for 10 marks: (1) Definition line: TPR is the share of actual positives caught; FPR is the share of actual negatives wrongly flagged. (2) 6-8 points with formulas: TPR, FPR, the threshold, the drawing steps, the endpoints (0, 0) and (1, 1), the diagonal, the AUC and its use. (3) One small example: TPR 0.8 and FPR 0.4 give the point (0.4, 0.8). (4) Diagram: the ROC square with the diagonal and one curve through (0.4, 0.8). (5) Closing line: the ROC curve shows the trade-off at every threshold, and AUC sums it up in one number."),
    ],
}

# ---------------------------------------------------------------- 25-5a  confusion matrix + ROC (14 marks)
PLANS["25-5a"] = {
    "head": S("Question type: binary confusion matrix and metrics (accuracy, precision, recall, specificity, F1, FPR), then ROC (14 marks). How to recognise it: a list of (Actual, Predicted) pairs for 10 samples, 'considering Cat as positive class', and the words Specificity and FPR. Method in one line: label each sample TP, TN, FP or FN, count them into a 2x2 matrix, then apply each formula with its denominator."),
    "basics": [
        S("Basics 1: Cat is the positive class here, Dog is negative. TP = actual Cat, predicted Cat. TN = actual Dog, predicted Dog. FP = actual Dog, predicted Cat (false alarm). FN = actual Cat, predicted Dog (missed cat)."),
        S("Basics 2: rows are the actual class and columns the predicted class. The cell in row Actual Cat, column Pred Cat counts the cats that were called cat (TP)."),
        S("Basics 3: a fraction over a total. Example: 7 correct out of 10 = 7/10 = 0.7."),
    ],
    "ins": {
        1: [S("Rule for one sample, written (Actual, Predicted): (Cat, Cat) = TP; (Dog, Dog) = TN; (Dog, Cat) = FP; (Cat, Dog) = FN.")],
        2: [S("Samples 1 to 5, one by one: 1 (Dog, Cat) = FP; 2 (Dog, Dog) = TN; 3 (Cat, Cat) = TP; 4 (Dog, Dog) = TN; 5 (Cat, Dog) = FN."),
            S("Samples 6 to 10, one by one: 6 (Cat, Cat) = TP; 7 (Cat, Cat) = TP; 8 (Dog, Dog) = TN; 9 (Dog, Cat) = FP; 10 (Cat, Cat) = TP.")],
        3: [S("Tally: TP = 4 (samples 3, 6, 7, 10); FN = 1 (sample 5); FP = 2 (samples 1, 9); TN = 3 (samples 2, 4, 8). Check: 4 + 1 + 2 + 3 = 10 samples.")],
        6: [S("Correct answers = TP + TN = 4 + 3 = 7 out of 10, so accuracy = 7 / 10 = 0.7.")],
        7: [S("Predicted Cat total = TP + FP = 4 + 2 = 6. Precision = 4 / 6 = 2 / 3 = 0.6667.")],
        8: [S("Actual Cat total = TP + FN = 4 + 1 = 5. Recall = 4 / 5 = 0.8.")],
        9: [S("Actual Dog total = TN + FP = 3 + 2 = 5. Specificity = 3 / 5 = 0.6.")],
        10: [S("Check F1 the other way: 2 x 0.6667 x 0.8 = 1.0667; 0.6667 + 0.8 = 1.4667; 1.0667 / 1.4667 = 0.7273. Same answer as 8 / 11.")],
        11: [S("Actual Dog total = FP + TN = 2 + 3 = 5. FPR = 2 / 5 = 0.4. Check: 1 - specificity = 1 - 0.6 = 0.4.")],
        12: [S("Final answer box: accuracy 0.7; precision 0.6667; recall (TPR) 0.8; specificity 0.6; F1 0.7273; FPR 0.4.")],
    },
    "tail": [
        S("How to write the ROC part for 14 marks: (1) Definition line: ROC plots TPR against FPR for every threshold. (2) 8-12 points with formulas: TPR, FPR, the threshold, drawing steps, endpoints (0, 0) and (1, 1), the diagonal as a random guess, the perfect corner (0, 1), AUC, and its use. (3) One small example: this model gives the single point (0.4, 0.8). (4) Diagram: the ROC square with the diagonal and the point (0.4, 0.8). (5) Closing line: the nearer the curve is to (0, 1), the better the classifier."),
    ],
}

# ---------------------------------------------------------------- 24-5b  multi-class confusion matrix (14 marks)
PLANS["24-5b"] = {
    "head": S("Question type: multi-class confusion matrix (3 classes): precision, recall and F1 per class, macro averages and accuracy (14 marks). How to recognise it: a 3x3 table with rows = Actual and columns = Predicted, and 'Calculate Precision, Recall and F1 score'. Method in one line: TP is the diagonal; precision = TP / column total; recall = TP / row total; F1 = 2TP / (row total + column total); then average."),
    "basics": [
        S("Basics 1: rows are the actual class and columns the predicted class. Row total = all samples truly in that class. Column total = all samples predicted as that class. The diagonal is the correct ones."),
        S("Basics 2: precision = correct out of the ones you predicted as the class (column). Recall = correct out of the ones truly in the class (row). Example: 2 of 3 flagged mails are really spam gives precision 2/3; 2 of 4 real spam mails caught gives recall 2/4 = 0.5."),
        S("Basics 3: a macro average is the plain average of the per-class values. Example: (0.5 + 0.7 + 0.9) / 3 = 2.1 / 3 = 0.7."),
    ],
    "ins": {
        4: [S("Inputs for each class: class 0: TP = 25, column total 29, row total 40. Class 1: TP = 30, column total 45, row total 34. Class 2: TP = 20, column total 34, row total 34.")],
        5: [S("Rounding: 25/29 = 0.862069..., shown as 0.8621; 30/45 = 0.666667..., shown as 0.6667; 20/34 = 0.588235..., shown as 0.5882.")],
        6: [S("Rounding: 25/40 = 0.625 exactly; 30/34 = 0.882353..., shown as 0.8824; 20/34 = 0.588235..., shown as 0.5882.")],
        7: [S("F1 arithmetic: class 0: 2 x 25 = 50; 40 + 29 = 69; 50 / 69 = 0.7246. Class 1: 2 x 30 = 60; 34 + 45 = 79; 60 / 79 = 0.7595. Class 2: 2 x 20 = 40; 34 + 34 = 68; 40 / 68 = 0.5882.")],
        8: [S("Macro precision: 0.8621 + 0.6667 + 0.5882 = 2.1170; divided by 3 = 0.7057.")],
        9: [S("Macro recall: 0.625 + 0.8824 + 0.5882 = 2.0956; divided by 3 = 0.6985.")],
        10: [S("Macro F1: 0.7246 + 0.7595 + 0.5882 = 2.0723; divided by 3 = 0.6908.")],
        11: [S("Accuracy: diagonal sum = 25 + 30 + 20 = 75 correct; total = 40 + 34 + 34 = 108; accuracy = 75 / 108 = 0.6944.")],
        12: [S("Weighted F1 uses the unrounded F1 values 0.724638, 0.759494, 0.588235: 40 x 0.724638 = 28.9855; 34 x 0.759494 = 25.8228; 34 x 0.588235 = 20.0000; sum = 74.8083; divided by 108 = 0.6927. Keep 6 decimals in the working: rounding each F1 to 4 decimals first gives 0.6926.")],
        15: [S("Final answer box: precision 0.8621, 0.6667, 0.5882; recall 0.625, 0.8824, 0.5882; F1 0.7246, 0.7595, 0.5882; macro precision 0.7057, macro recall 0.6985, macro F1 0.6908; accuracy 0.6944.")],
    },
    "tail": [
        S("How to write it for 14 marks: (1) Definition line: the confusion matrix is a table of actual against predicted counts; accuracy, precision, recall and F1 are read from it. (2) 8-12 points with formulas: rows and columns; TP on the diagonal; precision = TP / column total; recall = TP / row total; F1 = 2TP / (row + column); accuracy = diagonal / total; macro average; weighted average. (3) One small example: class 0 precision = 25 / 29 = 0.8621. (4) Diagram: the 3x3 matrix with row and column totals. (5) Closing line: macro average when every class matters equally, weighted average when class sizes differ."),
    ],
}

# ---------------------------------------------------------------- 25-5b  AND neuron + BCE (14 marks)
BCE_BASICS_LOG = S("Basics 3: ln is the natural log. ln(0.9) = -0.105 and ln(0.1) = -2.303; both are negative because the number is below 1. So -ln(0.9) = 0.105 is small and -ln(0.1) = 2.303 is large.")
BCE_INS = {
    9: [S("Two cases of the formula: if y = 1 the second term is 0, so L = -log p; if y = 0 the first term is 0, so L = -log(1 - p).",
          r"$$y=1:\ L=-\log p \qquad y=0:\ L=-\log(1-p)$$")],
    11: [S("Term values: -ln(0.9) = -(-0.1054) = 0.1054, about 0.105. -ln(0.1) = -(-2.3026) = 2.3026, about 2.303.")],
}
PLANS["25-5b"] = {
    "head": S("Question type: AND gate with an artificial neuron, then binary cross-entropy (14 marks). How to recognise it: an AND truth table with four input rows and outputs, 'implement AND gate using artificial neuron', and the words 'binary cross entropy cost'. Method in one line: write z = w1 x1 + w2 x2 + b, choose w and b, apply the step to all four inputs and check the truth table; then explain BCE and its properties."),
    "basics": [
        S("Basics 1: the neuron computes z = w1 x1 + w2 x2 + b. Example: w1 = w2 = 1, b = -1.5, input (1, 1): z = 1 + 1 - 1.5 = 0.5."),
        S("Basics 2: the step function gives output 1 if z >= 0, otherwise 0. Example: z = 0.5 gives 1; z = -0.5 gives 0."),
        BCE_BASICS_LOG,
    ],
    "ins": {
        2: [S("Term by term for (0, 0): w1 x1 = 1 x 0 = 0; w2 x2 = 1 x 0 = 0; sum 0; add the bias: 0 + (-1.5) = -1.5. Negative, so output 0.")],
        3: [S("Term by term for (0, 1): 1 x 0 = 0; 1 x 1 = 1; sum 1; add the bias: 1 + (-1.5) = -0.5. Negative, so output 0.")],
        4: [S("Term by term for (1, 0): 1 x 1 = 1; 1 x 0 = 0; sum 1; add the bias: 1 + (-1.5) = -0.5. Negative, so output 0.")],
        5: [S("Term by term for (1, 1): 1 x 1 = 1; 1 x 1 = 1; sum 2; add the bias: 2 + (-1.5) = 0.5. Not negative, so output 1.")],
        6: [S("Final answer box: with w1 = w2 = 1 and b = -1.5 the neuron gives 0, 0, 0, 1 for (0,0), (0,1), (1,0), (1,1). This is AND.")],
        **{k: v for k, v in BCE_INS.items()},
    },
    "tail": [
        S("How to write the BCE part for 14 marks: (1) Definition line: binary cross-entropy (log loss) measures how far the predicted probability p is from the true 0 or 1 label. (2) 8-12 points with formulas: the formula for one sample; the cases y = 1 and y = 0; the sigmoid p = 1 / (1 + e^(-z)); the averaged cost J; L >= 0; L = 0 only for a certain correct answer; confident wrong answers cost a lot; convex for logistic regression; gradient (p - y) x. (3) One small example: y = 1 with p = 0.9 gives 0.105; p = 0.1 gives 2.303. (4) Diagram: the neuron (inputs, weights, sum, step) and the curve of -log p. (5) Closing line: BCE suits 0/1 labels because it punishes confident mistakes and is convex for logistic regression."),
    ],
}

# ---------------------------------------------------------------- m25b-2  OR neuron + BCE (10 marks)
PLANS["m25b-2"] = {
    "head": S("Question type: OR gate with an artificial neuron, then binary cross-entropy (10 marks, MST). How to recognise it: an OR truth table, 'How OR gate is implemented using artificial neuron', and a binary entropy cost question. Method in one line: write z = w1 x1 + w2 x2 + b, choose w and b, apply the step to all four inputs and check the truth table; then explain binary cross-entropy and its properties."),
    "basics": [
        S("Basics 1: the neuron computes z = w1 x1 + w2 x2 + b. Example: w1 = w2 = 1, b = -0.5, input (0, 1): z = 0 + 1 - 0.5 = 0.5."),
        S("Basics 2: the step function gives output 1 if z >= 0, otherwise 0. Example: z = 0.5 gives 1; z = -0.5 gives 0."),
        BCE_BASICS_LOG,
    ],
    "ins": {
        2: [S("Term by term for (0, 0): 1 x 0 = 0; 1 x 0 = 0; sum 0; add the bias: 0 + (-0.5) = -0.5. Negative, so output 0.")],
        3: [S("Term by term for (0, 1): 1 x 0 = 0; 1 x 1 = 1; sum 1; add the bias: 1 + (-0.5) = 0.5. Not negative, so output 1.")],
        4: [S("Term by term for (1, 0): 1 x 1 = 1; 1 x 0 = 0; sum 1; add the bias: 1 + (-0.5) = 0.5. Output 1.")],
        5: [S("Term by term for (1, 1): 1 x 1 = 1; 1 x 1 = 1; sum 2; add the bias: 2 + (-0.5) = 1.5. Output 1.")],
        6: [S("Final answer box: with w1 = w2 = 1 and b = -0.5 the neuron gives 0, 1, 1, 1 for (0,0), (0,1), (1,0), (1,1). This is OR.")],
        **{k: v for k, v in BCE_INS.items()},
    },
    "tail": [
        S("How to write the BCE part for 10 marks: (1) Definition line: binary cross-entropy (log loss) measures how far the predicted probability p is from the true 0 or 1 label. (2) 6-8 points with formulas: the formula for one sample; the cases y = 1 and y = 0; the sigmoid; L >= 0; L = 0 only for a certain correct answer; confident wrong answers cost a lot; convex for logistic regression. (3) One small example: y = 1 with p = 0.9 gives 0.105; p = 0.1 gives 2.303. (4) Diagram: the OR neuron (inputs, weights, sum, step). (5) Closing line: BCE suits 0/1 labels because it punishes confident mistakes."),
    ],
}

# ---------------------------------------------------------------- 23-5b  K-means (14 marks)
PLANS["23-5b"] = {
    "head": S("Question type: K-means clustering with 2 clusters on unlabelled points (14 marks). How to recognise it: points with no labels (only x and y), the words 'obtain two clusters', and starting centroids given. Method in one line: assign each point to its nearest centroid by distance, move each centroid to the mean of its points, repeat until no point changes cluster."),
    "basics": [
        S("Basics 1: the centroid of a group is the mean of its points. Example: points (1, 1) and (3, 5) have centroid ((1 + 3) / 2, (1 + 5) / 2) = (2, 3)."),
        S("Basics 2: squared distance from (1, 1) to (2, 3) = (1 - 2)^2 + (1 - 3)^2 = 1 + 4 = 5. To pick the nearer centroid, compare squared distances; the smaller one is nearer, so the square root is not needed to decide."),
        S("Basics 3: stop rule: when no point changes cluster between two rounds, the clusters are final."),
    ],
    "ins": {
        4: [S("Point 1 (1, 1): to C1 (1, 1): 0 + 0 = 0. To C2 (3.3, 3.1): (1 - 3.3)^2 + (1 - 3.1)^2 = 5.29 + 4.41 = 9.7. Nearer: C1."),
            S("Point 2 (1.5, 1.5): to C1: 0.25 + 0.25 = 0.5. To C2: (1.5 - 3.3)^2 + (1.5 - 3.1)^2 = 3.24 + 2.56 = 5.8. Nearer: C1."),
            S("Point 3 (1, 0.5): to C1: 0 + 0.25 = 0.25. To C2: (1 - 3.3)^2 + (0.5 - 3.1)^2 = 5.29 + 6.76 = 12.05. Nearer: C1."),
            S("Point 4 (0.8, 1.2): to C1: (0.8 - 1)^2 + (1.2 - 1)^2 = 0.04 + 0.04 = 0.08. To C2: (0.8 - 3.3)^2 + (1.2 - 3.1)^2 = 6.25 + 3.61 = 9.86. Nearer: C1."),
            S("Point 5 (3.3, 3.1): to C1: (3.3 - 1)^2 + (3.1 - 1)^2 = 5.29 + 4.41 = 9.7. To C2 (its own point): 0. Nearer: C2.")],
        5: [S("Point 7 (3.5, 2.8): to C1: (3.5 - 1)^2 + (2.8 - 1)^2 = 6.25 + 3.24 = 9.49. To C2: (0.2)^2 + (-0.3)^2 = 0.04 + 0.09 = 0.13. Nearer: C2."),
            S("Point 8 (3, 3): to C1: 2^2 + 2^2 = 8. To C2: (-0.3)^2 + (-0.1)^2 = 0.09 + 0.01 = 0.1. Nearer: C2.")],
        6: [S("Square roots of the table: sqrt(9.7) = 3.1145 and sqrt(0.5) = 0.7071. The table lists d, so the nearer centroid is the same whether you compare d or d^2.")],
        7: [S("Check: 4 points in each cluster. C1 = {1, 2, 3, 4} and C2 = {5, 6, 7, 8}."),
            S("C1 sums: x = 1 + 1.5 + 1 + 0.8 = 4.3; y = 1 + 1.5 + 0.5 + 1.2 = 4.2. Four points, so divide each by 4.")],
        8: [S("C2 sums: x = 3.3 + 2.58 + 3.5 + 3 = 12.38; y = 3.1 + 3.68 + 2.8 + 3 = 12.58. Divide each by 4.")],
        9: [S("Iteration 2 with the new centroids C1 = (1.075, 1.05) and C2 = (3.095, 3.145): squared distances for all eight points.",
              r"$$\begin{array}{c|c|c|c} \text{Pt} & d_1^2 \text{ (to C1)} & d_2^2 \text{ (to C2)} & \text{Cluster}\\ \hline 1 & 0.008125 & 8.99005 & C1\\ 2 & 0.383125 & 5.25005 & C1\\ 3 & 0.308125 & 11.38505 & C1\\ 4 & 0.098125 & 9.05005 & C1\\ 5 & 9.153125 & 0.04405 & C2\\ 6 & 9.181925 & 0.55145 & C2\\ 7 & 8.943125 & 0.28305 & C2\\ 8 & 7.508125 & 0.03005 & C2 \end{array}$$")],
        12: [S("Final answer box: C1 = {1, 2, 3, 4} with centroid (1.075, 1.05); C2 = {5, 6, 7, 8} with centroid (3.095, 3.145). Converged after 2 iterations.")],
    },
    "tail": [
        S("How to write it for 14 marks: (1) Definition line: K-means splits unlabelled points into K clusters by repeatedly assigning each point to the nearest centroid and moving each centroid to the mean of its points. (2) 8-12 points with formulas: choose K and starting centroids; squared Euclidean distance; assign to nearest; new centroid = mean of its points; repeat; stop when no point changes; the result depends on the starting centroids. (3) One small example: iteration 1 above, giving C1 = (1.075, 1.05). (4) Diagram: a scatter of the 8 points with the 2 starting centroids and the 2 final centroids, circling the two clusters. (5) Closing line: K-means converged after 2 iterations to C1 = {1, 2, 3, 4} and C2 = {5, 6, 7, 8}."),
    ],
}


# ---------------------------------------------------------------- engine
def expand(steps_orig, plan):
    out = [plan["head"]] + list(plan["basics"])
    ins = plan.get("ins", {})
    for i, s in enumerate(steps_orig):
        out.extend(ins.get(i, []))
        out.append(s)
    out.extend(ins.get(len(steps_orig), []))
    out.extend(plan.get("tail", []))
    return out


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)
    if set(d) != set(PLANS):
        print("ERROR entry ids differ:", sorted(set(d) ^ set(PLANS)))
        return 1
    if any(e["solution"]["steps"][0]["say"].startswith("Question type:") for e in d.values()):
        print("ERROR already expanded (first step is 'Question type:'); nothing written")
        return 1

    snap = {k: (json.dumps(e["solution"]["answer"], ensure_ascii=False), json.dumps(e.get("check"), ensure_ascii=False)) for k, e in d.items()}
    rows = []
    for qid in PLANS:
        e = d[qid]
        old = e["solution"]["steps"]
        head = PLANS[qid]["head"]["say"]
        assert "How to recognise it:" in head and "Method in one line:" in head, qid
        new = expand(old, PLANS[qid])
        n_basic = 1 + len(PLANS[qid]["basics"])
        assert 1 <= len(PLANS[qid]["basics"]) <= 3, qid
        # every original step must survive, in order
        j = 0
        for s in new:
            if j < len(old) and s == old[j]:
                j += 1
        assert j == len(old), f"{qid}: original step lost or reordered"
        e["solution"]["steps"] = new
        rows.append((qid, len(old), len(new), n_basic))

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    with open(PATH, encoding="utf-8") as f:
        d2 = json.load(f)
    same = all(
        (json.dumps(d2[k]["solution"]["answer"], ensure_ascii=False), json.dumps(d2[k].get("check"), ensure_ascii=False)) == snap[k]
        for k in snap
    )
    for qid, b, a, _ in rows:
        print(f"{qid:8s} steps {b:2d} -> {a:2d}")
    avg_b = sum(r[1] for r in rows) / len(rows)
    avg_a = sum(r[2] for r in rows) / len(rows)
    print(f"entries {len(rows)}; average steps {avg_b:.1f} -> {avg_a:.1f}")
    print("answers unchanged:", same)
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
