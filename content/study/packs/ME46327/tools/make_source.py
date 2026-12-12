"""Write packs/ME46327/pyq-source.json: every DS/ML question, word for word from the scans in raw/png.

Transcribed by hand (Opus) on 1 Dec 2026 from:
  e22_p1/e22_p2 (Nov-Dec 2022, code 134), e23_p1/e23_p2 (Nov-Dec 2023, codes 465/460),
  e24_left/e24_right/e24_top/e24_bottom (Nov-Dec 2024, one photo of a two-page spread),
  e25_p1/e25_p2 + photos (Nov-Dec 2025, code 637), m25b (MST-2 15-10-2025),
  m26a (MST-1 03-09-2026), m26b (MST-2 15-10-2026).
slotUnit follows the teacher's board list (board_unit1.jpg), not the question number.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)

E = {
    "2022": ("End-sem Nov-Dec 2022 (ME46317 Data Science)", "134"),
    "2023": ("End-sem Nov-Dec 2023", "465"),
    "2024": ("End-sem Nov-Dec 2024", None),
    "2025": ("End-sem Nov-Dec 2025", "637"),
}


def q(id_, year, label, marks, unit, text, note="one of (a) OR (b)", src="verbatim", exam=None, code=None):
    ex, cd = E.get(year, (None, None))
    return {"id": id_, "year": year, "exam": exam or ex, "code": code if code is not None else cd, "label": label,
            "marks": marks, "marksNote": note, "slotUnit": unit, "text": text, "source": src, "or": False}


Q = [
    # ---------------- 2022 ----------------
    q("22-1a", "2022", "Q1(a)", 14, "u1", "Find a least-square solution of the inconsistent system Ax=b where A = [[4, 0], [0, 2], [1, 1]] (3x2) and b = [2, 0, 11]^T."),
    q("22-1b", "2022", "Q1(b)", 14, "u1", "Find the Eigen values and Eigen Vectors for the matrix A given below: A = [[8, 7], [2, 3]]. Discuss its geometric interpretation."),
    q("22-2a", "2022", "Q2(a)", 14, "u2", "A product developer is interested in reducing the drying time of a primer paint. Two formulations of the paint are tested: formulation 1 is the standard chemistry and formulation 2 has a new drying ingredient that should reduce the drying time. From experience, it is known that the standard deviation of drying time is 8 minutes, and this inherent variability should be unaffected by the addition of the new ingredient. Ten specimens are painted with formulation 1, and another 10 specimens are painted with formulation 2; the 20 specimens are painted in random order. The two-sample average drying time are x1 = 121 minutes and x2 = 112 minutes, respectively. What conclusions can the product developer draw about the effectiveness of the new ingredient, using alpha = 0.05? For normal distribution Phi(2.52) = 0.994132."),
    q("22-2b", "2022", "Q2(b)", 14, "u2", "(I) Define the measure of central tendency and spread of sample data Mean, Mode, Median, Variance, and MAD. Discuss the properties of all these quantities. [10]  (II) Discuss the various methods / plots to represent the sample data graphically. [4]"),
    q("22-3a", "2022", "Q3(a)", 14, "u3", "Use the Cauchy's steepest descent method to minimize F(X) = 4x1^2 + 3x2^2 - 5x1x2 - 8x1 starting from the point X1 = (0,0)."),
    q("22-3b", "2022", "Q3(b)", 14, "u3", "Minimize f(X) = 2x1^2 + 4x2^2 subjected to 3x1 + 2x2 = 12.", src="verbatim (the scan ends after the constraint line; nothing more is visible)"),
    q("22-4a", "2022", "Q4(a)", 14, "u4", "Discuss the Multiple Regression Methods in detail."),
    q("22-4b", "2022", "Q4(b)", 14, "u4", "Data for two variables are given below, find the linear relation connecting x and y. x: 50, 70, 100, 120; y: 12, 15, 21, 25. Find the coefficient of determination, adjusted coefficient of determination and comment on the goodness of fit."),
    q("22-5a", "2022", "Q5(a)", 14, "u5", "Discuss the KNN method of classification in detail."),
    q("22-5b", "2022", "Q5(b)", 14, "u5", "What are the different performance measure for a classifiers."),
    # ---------------- 2023 ----------------
    q("23-1a", "2023", "Q1(a)", 14, "u1", "Find a least-square solution of the inconsistent system Ax=b, where A = [[1, -2], [-1, 2], [0, 3], [2, 5]] (4x2) and b = [3, 1, -4, 2]^T. Discuss in brief the principle used in solving above equation."),
    q("23-1b", "2023", "Q1(b)", 14, "u1", "Project the vector X = [1 2 3]^T onto the space spanned by the vectors v1 = [1 -1 -2]^T and v2 = [2 0 1]^T. What is the importance of the concept of projection in data science."),
    q("23-2a", "2023", "Q2(a)", 14, "u2", "Air crew escape systems are powered by a solid propellant. The burning rate of this propellant is an important product characteristic and follows Normal distribution. Specifications require that the mean burning rate must be 50 centimeters per second. We know that the standard deviation of burning rate is sigma = 2 centimeters per second. The experimenter decides to specify a type I error probability or significance level of alpha = 0.05 and selects a random sample of n = 25 and obtains a sample average burning rate of Xm = 51.3 centimeters per second. What conclusions should be drawn? Critical value for alpha = 0.05 is +-1.96."),
    q("23-2b", "2023", "Q2(b)", 14, "u2", "Discuss the various ways to handle missing values in the data with suitable examples."),
    q("23-3a", "2023", "Q3(a)", 14, "u3", "Use the Cauchy's steepest descent method to minimize f(x1, x2) = x1 - x2 + 2x1^2 + 2x1x2 + x2^2 starting from the point X1 = (0,0)."),
    q("23-3b", "2023", "Q3(b)", 14, "u2", "What is feature scaling and why is it important? What are the different methods of scaling?"),
    q("23-4a", "2023", "Q4(a)", 14, "u4", "Discuss the principle of Linear Regression. What are the different types of Regularized Regression and why are they used?"),
    q("23-4b", "2023", "Q4(b)", 14, "u4", "What is Kernel Regression? Data for two variables are given below, fit a second degree polynomial connecting X and Y. X: 1, 1.5, 2, 2.5, 3.0; Y: 1.1, 1.3, 1.6, 2.0, 2.7."),
    q("23-5a", "2023", "Q5(a)", 14, "u5", "Discuss the confusion matrix for binary classification problems and define Accuracy, Precision, Recall, Specificity and F1 score. What is Receiver Operating Characteristics?"),
    q("23-5b", "2023", "Q5(b)", 14, "u5", "What is K-Means Clustering technique? Apply this algorithm on the following data to obtain two clusters. (S.No, X, Y): (1, 1, 1), (2, 1.5, 1.5), (3, 1, 0.5), (4, 0.8, 1.2), (5, 3.3, 3.1), (6, 2.58, 3.68), (7, 3.5, 2.8), (8, 3, 3).", src="verbatim (page 2 of this photo carries paper code 460, page 1 carries 465)"),
    # ---------------- 2024 ----------------
    q("24-1a", "2024", "Q1(a)", 14, "u1", "Construct the Singular Value Decomposition (SVD) of matrix B = [[2, 1], [1, 0], [0, 1]] (3x2). Discuss the applications of SVD in data science."),
    q("24-1b", "2024", "Q1(b)", 14, "u1", "Find a least-square solution of the inconsistent system Ax=b where A = [[1, 3], [3, -1], [2, 2]] (3x2) and b = [-2, 4, 1]^T. Discuss in brief the principle used in solving above equation."),
    q("24-2a", "2024", "Q2(a)", 14, "u2", "An automated filling machine is used to fill bottles with liquid detergent. A random sample of 20 bottles results in a sample variance of fill volume of s^2 = 0.0153 ounces^2. If the variance of the fill volume exceeds 0.01 ounces^2, an unacceptable proportion of bottles will be underfilled or overfilled. Is there evidence in the sample data to suggest that the manufacturer has a problem with underfilled or overfilled bottles? Use alpha = 0.05 and assume that fill volume has normal distribution. Given chi^2(0.05, 19) = 30.14."),
    q("24-2b", "2024", "Q2(b)", 14, "u2", "Discuss the various ways to handle missing values in the data with suitable examples."),
    q("24-3a", "2024", "Q3(a)", 14, "u3", "Use the Cauchy's steepest descent method to minimize f(W) = w1^2 + w2^2 + 4 starting from the point W = (w1, w2) = (3, 1). Take four different values of learning rate alpha = 2, 1, 0.1, 0.5 and solve it. Discuss the effect of learning rate alpha on the convergence of this method.", src="verbatim from a blurred photo: the function and start point are read as w1^2 + w2^2 + 4 and (3, 1)"),
    q("24-3b", "2024", "Q3(b)", 14, "u3", "Discuss the principle of Cauchy's steepest descent method to minimize a function. What are the different variants of gradient descent method?"),
    q("24-4a", "2024", "Q4(a)", 14, "u2", "What is feature scaling and why is it important? What are the different methods of scaling?"),
    q("24-4b", "2024", "Q4(b)", 14, "u4", "Data for independent variable (x) and dependent variable (y) are given below, find the linear relation connecting x and y. x: 2, 4, 6, 8; y: 8, 6, 16, 16. Find the coefficient of determination, adjusted coefficient of determination and comment on the goodness of fit."),
    q("24-5a", "2024", "Q5(a)", 14, "u5", "What is K-NN technique? Discuss its algorithm. Following data were collected from testing of special paper tissue and from public opinion to classify whether a special paper tissue is good or Bad. Test data with two attributes (acid durability and strength) and its classification is given below as four training samples. (X1 = Acid Durability in seconds, X2 = Strength in kg/square meter, Y = Classification): (7, 7, Bad), (7, 4, Bad), (3, 4, Good), (1, 4, Good). Now the factory produces a new paper tissue that pass laboratory test with X1 = 3 and X2 = 7. Use KNN technique to classify this new paper tissue. Use K=3."),
    q("24-5b", "2024", "Q5(b)", 14, "u5", "Discuss the confusion matrix for classification problems and define Accuracy, Precision, Recall, and F1 score. Confusion matrix of a classification model for three classes is given below (rows = Actual, columns = Predicted Class 0, Class 1, Class 2): Class 0: 25, 5, 10; Class 1: 0, 30, 4; Class 2: 4, 10, 20. Calculate Precision, Recall and F1 Score of the model."),
    # ---------------- 2025 ----------------
    q("25-1a", "2025", "Q1(a)", 14, "u1", "Let [A](m x n)[X](n x 1) = [b](m x 1) represent a set of linear equation, where number of equations are more than number of variable (m > n). Find a least square error solution of the problem. Formulate the problem as an optimization problem and discuss its solution. Solve [A][X] = [b] where A = [[1, -2], [-1, 2], [0, 3], [2, 5]] and b = [3, 1, -4, 2]^T."),
    q("25-1b", "2025", "Q1(b)", 14, "u1", "What are the different key applications of Singular Value Decomposition (SVD) in Machine learning? Construct SVD for a given matrix A = [[3, 1], [2, 2], [1, 3]] (3x2).", src="verbatim (the matrix sits under the photocopy watermark; read as 3 1 / 2 2 / 1 3)"),
    q("25-2a", "2025", "Q2(a)", 14, "u2", "Discuss the types of errors in hypothesis testing and also define level of significance of test and power of statistical test. Suppose that scores on the Scholastic Aptitude Test form a normal distribution with mu = 500 and sigma = 100. A high school counselor has developed a special course designed to boost SAT scores. A random sample of 36 students is selected to take the course and then the SAT. The sample had an average score of x = 550. Does the course boost SAT scores? Test at alpha = 0.01. Show all steps. Note: Standard Z is 2.326 and 2.576 for one tailed and two tailed test respectively for level of significance alpha = 0.01."),
    q("25-2b", "2025", "Q2(b)", 14, "u2", "What are the goals of Principal Component Analysis (PCA)? Given the two dimensional data in a table, reduce the dimension from two to one, using PCA. (Feature: Sample 1, Sample 2, Sample 3, Sample 4) X1: 2, 3, 4, 5; X2: 4, 6, 8, 10."),
    q("25-3a", "2025", "Q3(a)", 14, "u3", "Use the Cauchy's steepest descent method to minimize f(x1, x2) = x1 - x2 + 2x1^2 + 2x1x2 + x2^2 starting from the point X1 = (0,0)."),
    q("25-3b", "2025", "Q3(b)", 14, "u2", "Discuss the various ways to handle missing values in the data with suitable examples."),
    q("25-4a", "2025", "Q4(a)", 7, "u4", "What are the different types of Regularized Regression and why are they used?", note="attempt any two of (a), (b), (c)"),
    q("25-4b", "2025", "Q4(b)", 7, "u4", "Explain the Kernel Regression with different types of kernels?", note="attempt any two of (a), (b), (c)"),
    q("25-4c", "2025", "Q4(c)", 7, "u4", "The data on Advertising spending (X) and sales (Y) are given in the table below. X: 1, 2, 3, 4; Y: 3, 4, 7, 8. Find (i) Linear Regression line (ii) coefficient of determination and interpret it.", note="attempt any two of (a), (b), (c)"),
    q("25-5a", "2025", "Q5(a)", 14, "u5", "A classifier Machine learning model classify image of dog and cat and gives the following result while applied on test data (Sample: Actual, Predicted): 1: Dog, Cat; 2: Dog, Dog; 3: Cat, Cat; 4: Dog, Dog; 5: Cat, Dog; 6: Cat, Cat; 7: Cat, Cat; 8: Dog, Dog; 9: Dog, Cat; 10: Cat, Cat. Prepare the confusion matrix, considering Cat as positive class, find Accuracy, Precision, Recall, Specificity, F1 score, True Positive Rate, False Positive Rate. What is Receiver Operating Characteristics?"),
    q("25-5b", "2025", "Q5(b)", 14, "u5", "Implement AND gate classification using Artificial Neuron. What is binary cross entropy cost function and its properties for classification problem."),
    # ---------------- MSTs ----------------
    q("m25b-1", "2025", "MST-2 Q1", 10, "u2", "Discuss various ways to handle missing data with suitable example.", note="MST: attempt any two of three", exam="MST-2 15 Oct 2025", code=""),
    q("m25b-2", "2025", "MST-2 Q2", 10, "u5", "How OR gate is implemented using artificial neuron. Discuss the binary entropy cost function and its properties.", note="MST: attempt any two of three", exam="MST-2 15 Oct 2025", code=""),
    q("m25b-3", "2025", "MST-2 Q3", 10, "u5", "Define and explain True Positive Rate, False Positive Rate. What is ROC curve, how it is drawn and what is the use of this curve.", note="MST: attempt any two of three", exam="MST-2 15 Oct 2025", code=""),
    q("m26-1", "2026", "MST-1 Q1", 10, "u1", "Construct the Eigen value decomposition of the following matrix A = [[2, 3], [2, 1]].", note="MST: attempt any two of three", exam="MST-1 3 Sep 2026", code=""),
    q("m26-2", "2026", "MST-1 Q2", 10, "u2", "We have the following training data for two classes. Sample for class 1: X1 = {(2,3); (3,3); (4,5)}. Sample for class 2: X2 = {(6,8); (7,9); (8,7)}. Compute LDA projection and also classify the test point x = (5,6).", note="MST: attempt any two of three", exam="MST-1 3 Sep 2026", code=""),
    q("m26-3", "2026", "MST-1 Q3", 10, "u1", "Find a least-square solution of the inconsistent system Ax=b where A = [[4, 0], [0, 2], [1, 1]] and b = [2, 0, 11]^T.", note="MST: attempt any two of three", exam="MST-1 3 Sep 2026", code=""),
    q("m26b-1", "2026", "MST-2 Q1", 10, "u2", "Does the evidence support the idea that the average lecture consist of 3000 words if a random sample of the lecture of 16 professor had a mean of 3472 words, given the population standard deviation of 500 words? Use alpha = 0.01. Show all the steps. Critical value of Z for one tailed test is 2.326 and for two tailed test 2.576 for the given alpha = 0.01.", note="MST: attempt any two of three", exam="MST-2 15 Oct 2026", code=""),
    q("m26b-2", "2026", "MST-2 Q2", 10, "u3", "Minimize the function f(x1, x2) = x1^2 + 2x2^2 using gradient descent method. Assume initial starting point as (1,2) and learning rate alpha = 0.1.", note="MST: attempt any two of three", exam="MST-2 15 Oct 2026", code=""),
    q("m26b-3", "2026", "MST-2 Q3", 10, "u4", "Given the following data point for independent variable (x) and dependent variable (y): x: 1, 2, 3, 4, 5; y: 3, 4, 2, 4, 5. Estimate the regression line and calculate the coefficient of determination. Comment on the results.", note="MST: attempt any two of three", exam="MST-2 15 Oct 2026", code=""),
]

ids = [x["id"] for x in Q]
assert len(ids) == len(set(ids)), "duplicate id"
json.dump(Q, open(os.path.join(PACK, "pyq-source.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(Q), "questions;", dict(Counter(x["slotUnit"] for x in Q)))
