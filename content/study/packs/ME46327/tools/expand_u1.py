# -*- coding: utf-8 -*-
"""Expand every u1 PYQ solution for a beginner: type line, basics, missing arithmetic, 14-mark
writing step for theory parts, and a final answer box. Edits only units/u1/pyq-solutions.json.

Run:  python packs/ME46327/tools/expand_u1.py
Answers and checks are compared before and after; the script stops if either changed.
Existing step texts are kept; new steps are inserted around them.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
PATH = os.path.join(PACK, "units", "u1", "pyq-solutions.json")


def S(say, latex=None):
    step = {"say": say}
    if latex is not None:
        step["latex"] = latex
    return step


HOW14 = S("How to write it for 14 marks: definition line, then 8-12 points, one small example, one diagram if any, one closing line.")

# ---------- basics (1-3 per entry) ----------
BX_DOTMAT = S(
    "Basics, transpose, dot product and matrix product. Transpose: A^T turns the columns of A into rows, "
    "so the first column of A becomes the first row of A^T. Dot product: multiply matching entries and add. "
    "Matrix product: entry (row i, column j) of XY is row i of X dotted with column j of Y. "
    "Example: (1,2).(3,4) = 1x3 + 2x4 = 11; the top entry of [[1,2],[3,4]] times [[5],[6]] is 1x5 + 2x6 = 17.",
    r"$$\begin{bmatrix}1&2\\3&4\end{bmatrix}\begin{bmatrix}5\\6\end{bmatrix}=\begin{bmatrix}17\\39\end{bmatrix}$$")

BX_CRAMER = S(
    "Basics, Cramer's rule for 2 equations. For p x + q y = r and s x + t y = u, let D = pt - qs "
    "(the 2x2 determinant ad - bc). Then x = (rt - qu)/D and y = (pu - rs)/D. "
    "Example: x + y = 3 and x - y = 1 give D = (1)(-1) - (1)(1) = -2, x = (3(-1) - 1(1))/(-2) = 2, y = (1(1) - 3(1))/(-2) = 1.",
    r"$$D=pt-qs,\qquad x=\frac{rt-qu}{D},\qquad y=\frac{pu-rs}{D}$$")

BX_PROJ = S(
    "Basics, perpendicular vectors and projection onto one vector. Two vectors are perpendicular (orthogonal) "
    "when their dot product is 0. The projection of X onto v is c v, where c = (X.v)/(v.v). "
    "Example: project X = (3,0) onto v = (1,1): X.v = 3 and v.v = 2, so c = 3/2 and the projection is (3/2, 3/2).",
    r"$$c=\frac{X\cdot v}{v\cdot v},\qquad \text{projection}=c\,v$$")

BX_EIGEN_CHAR = S(
    "Basics, eigenvalues and eigenvectors of a 2x2 matrix. An eigenvector v and eigenvalue lambda satisfy "
    "A v = lambda v: A does not turn v, it only stretches it by lambda. To find lambda, solve det(A - lambda I) = 0. "
    "For [[a,b],[c,d]] this gives lambda^2 - (a+d) lambda + (ad - bc) = 0. "
    "Example: [[2,0],[0,3]] gives (lambda-2)(lambda-3) = 0, so lambda = 2 or 3; for lambda = 2, v = (1,0) gives A v = (2,0) = 2 v.",
    r"$$\det(A-\lambda I)=\lambda^2-(a+d)\lambda+(ad-bc)=0$$")

BX_INV = S(
    "Basics, 2x2 inverse. For [[a,b],[c,d]] the inverse is (1/(ad-bc)) times [[d,-b],[-c,a]]: swap the diagonal, "
    "negate the off-diagonal, then divide by the determinant. Example: [[2,1],[1,1]] has det 1, so its inverse is [[1,-1],[-1,2]]. "
    "Check the top-left entry of the product: 2x1 + 1x(-1) = 1 (row times column).",
    r"$$\begin{bmatrix}2&1\\1&1\end{bmatrix}^{-1}=\begin{bmatrix}1&-1\\-1&2\end{bmatrix}$$")

BX_SVD = S(
    "Basics, singular values and unit vectors. The singular values are sigma_i = square root of the eigenvalues of A^T A. "
    "A unit vector is a vector divided by its length, where length = square root of the sum of squares. "
    "Example: (3,4) has length sqrt(9+16) = 5, so its unit vector is (3/5, 4/5). "
    "Example: eigenvalue 24 gives sigma = sqrt(24) = 2 sqrt6 = 4.899.",
    r"$$\text{unit vector}=\frac{v}{\|v\|},\qquad \sigma_i=\sqrt{\lambda_i}$$")

# ---------- question-type lines ----------
T_LS4 = ("Question type: Least-squares solution of an inconsistent system Ax = b. "
         "How to recognise it: 4 equations and only 2 unknowns (m > n), the words 'inconsistent' and 'least square', "
         "and no x solves it exactly. "
         "Method in one line: form A^T A x = A^T b (a 2x2 system), solve it, then e = b - Ax and ||e||^2.")
T_LS3 = ("Question type: Least-squares solution of an inconsistent system Ax = b. "
         "How to recognise it: 3 equations and only 2 unknowns (m > n), the words 'inconsistent' and 'least square', "
         "and no x solves it exactly. "
         "Method in one line: form A^T A x = A^T b (a 2x2 system), solve it, then e = b - Ax and ||e||^2.")
T_PROJ = ("Question type: Projection of a vector onto the space spanned by two vectors. "
          "How to recognise it: the words 'project' and 'spanned by', two given vectors v1 and v2, and an "
          "'importance of projection' part. "
          "Method in one line: check v1 . v2 = 0, find c_i = (X.v_i)/(v_i.v_i), then p = c1 v1 + c2 v2 and e = X - p.")
T_EIG = ("Question type: Eigenvalues, eigenvectors and eigen decomposition of a 2x2 matrix. "
         "How to recognise it: the words 'eigen values', 'eigen vectors' or 'eigen decomposition', a square 2x2 matrix, "
         "and 'geometric' or 'A = PDP^-1'. "
         "Method in one line: solve det(A - lambda I) = 0 for lambda, then (A - lambda I)v = 0 for each lambda, "
         "put the vectors in P and the lambdas in D, then check A = P D P^-1.")
T_SVD = ("Question type: Singular value decomposition (SVD) of a 3x2 matrix, plus applications. "
         "How to recognise it: the words 'Singular Value Decomposition' or 'construct SVD', a non-square matrix (3 rows, 2 columns), "
         "and an 'applications in data science / machine learning' part. "
         "Method in one line: eigen-decompose A^T A for V and the sigma_i^2, take sigma_i = sqrt(eigenvalue), "
         "get u_i = A v_i / sigma_i, check A = U Sigma V^T, then write the applications.")

# ---------- specs: before[i] = steps inserted just before ORIGINAL step i ----------
SPEC_LS_Q1 = {
    "type": T_LS4,
    "basics": [BX_DOTMAT, BX_CRAMER],
    "before": {
        5: [S("Entries of A^T A, one dot product each: row 1 = (c1.c1, c1.c2) = (6, 6); row 2 = (c2.c1, c2.c2) = (6, 42). "
              "A^T A is symmetric, so c2.c1 = c1.c2 = 6.",
              r"$$A^TA=\begin{bmatrix}c_1\cdot c_1&c_1\cdot c_2\\c_2\cdot c_1&c_2\cdot c_2\end{bmatrix}=\begin{bmatrix}6&6\\6&42\end{bmatrix}$$")],
        10: [S("Solve line by line. x1: numerator = 42 x 6 - 6 x (-6) = 252 + 36 = 288, so x1 = 288/216 = 4/3 (divide top and bottom by 72). "
               "x2: numerator = 6 x (-6) - 6 x 6 = -36 - 36 = -72, so x2 = -72/216 = -1/3 (divide by 72).",
               r"$$x_1=\frac{288}{216}=\frac{4}{3},\qquad x_2=\frac{-72}{216}=-\frac{1}{3}$$")],
        11: [S("Fitted vector, row by row: row 1 = 1 x 4/3 + (-2) x (-1/3) = 4/3 + 2/3 = 2; "
               "row 2 = (-1) x 4/3 + 2 x (-1/3) = -4/3 - 2/3 = -2; row 3 = 0 x 4/3 + 3 x (-1/3) = -1; "
               "row 4 = 2 x 4/3 + 5 x (-1/3) = 8/3 - 5/3 = 1.")],
        12: [S("Entry by entry: 3 - 2 = 1; 1 - (-2) = 3; -4 - (-1) = -3; 2 - 1 = 1.")],
    },
    "final": S("Final answer box: x = (4/3, -1/3); e = (1, 3, -3, 1); ||e||^2 = 20; A^T e = 0, so e is perpendicular to both columns of A.",
               r"$$x=\begin{bmatrix}4/3\\-1/3\end{bmatrix},\qquad e=\begin{bmatrix}1\\3\\-3\\1\end{bmatrix},\qquad \|e\|^2=20$$"),
}
SPEC_25_1A = dict(SPEC_LS_Q1)
SPEC_25_1A["before"] = dict(SPEC_LS_Q1["before"])
SPEC_25_1A["before"][15] = [HOW14]  # 'discuss its solution' is a theory part of a 14-mark question

SPEC_LS_Q2 = {
    "type": T_LS3,
    "basics": [BX_DOTMAT, BX_CRAMER],
    "before": {
        5: [S("Cramer inputs: p = 17, q = 1, r = 19 (row 1); s = 1, t = 5, u = 11 (row 2). D = pt - qs = 17 x 5 - 1 x 1 = 84.")],
        6: [S("Solve line by line. x1: numerator = 5 x 19 - 1 x 11 = 95 - 11 = 84, so x1 = 84/84 = 1. "
              "x2: numerator = 17 x 11 - 1 x 19 = 187 - 19 = 168, so x2 = 168/84 = 2.",
              r"$$x_1=\frac{84}{84}=1,\qquad x_2=\frac{168}{84}=2$$")],
        7: [S("Entry by entry: 2 - 4 = -2; 0 - 4 = -4; 11 - 3 = 8.")],
        8: [S("Squares: (-2)^2 = 4, (-4)^2 = 16, 8^2 = 64. Add them: 4 + 16 + 64 = 84.")],
        9: [S("Check each column against e: c1.e = 4(-2) + 0(-4) + 1(8) = -8 + 0 + 8 = 0; "
              "c2.e = 0(-2) + 2(-4) + 1(8) = 0 - 8 + 8 = 0.")],
    },
    "final": S("Final answer box: x = (1, 2); Ax = (4, 4, 3); e = (-2, -4, 8); ||e||^2 = 84; A^T e = 0, so e is perpendicular to both columns of A.",
               r"$$x=\begin{bmatrix}1\\2\end{bmatrix},\qquad e=\begin{bmatrix}-2\\-4\\8\end{bmatrix},\qquad \|e\|^2=84$$"),
}

SPEC_24_1B = {
    "type": T_LS3,
    "basics": [BX_DOTMAT, BX_CRAMER],
    "before": {
        6: [S("Solve line by line. x1: numerator = 14 x 12 - 4 x (-8) = 168 + 32 = 200, so x1 = 200/180 = 10/9 (divide by 20). "
              "x2: numerator = 14 x (-8) - 4 x 12 = -112 - 48 = -160, so x2 = -160/180 = -8/9 (divide by 20).",
              r"$$x_1=\frac{200}{180}=\frac{10}{9},\qquad x_2=\frac{-160}{180}=-\frac{8}{9}$$"),
            S("Fitted vector, row by row: row 1 = 1 x 10/9 + 3 x (-8/9) = 10/9 - 24/9 = -14/9; "
              "row 2 = 3 x 10/9 + (-1) x (-8/9) = 30/9 + 8/9 = 38/9; row 3 = 2 x 10/9 + 2 x (-8/9) = 20/9 - 16/9 = 4/9.")],
        7: [S("Entry by entry: -2 - (-14/9) = -18/9 + 14/9 = -4/9; 4 - 38/9 = 36/9 - 38/9 = -2/9; 1 - 4/9 = 9/9 - 4/9 = 5/9.")],
        8: [S("Squares: (-4/9)^2 = 16/81, (-2/9)^2 = 4/81, (5/9)^2 = 25/81. Add: 45/81 = 5/9 (divide top and bottom by 9).",
              r"$$\frac{16+4+25}{81}=\frac{45}{81}=\frac{5}{9}$$")],
        10: [HOW14],
    },
    "final": S("Final answer box: x = (10/9, -8/9) = (1.1111, -0.8889); e = (-4/9, -2/9, 5/9); ||e||^2 = 5/9 = 0.5556; A^T e = 0.",
               r"$$x=\begin{bmatrix}10/9\\-8/9\end{bmatrix},\qquad e=\begin{bmatrix}-4/9\\-2/9\\5/9\end{bmatrix},\qquad \|e\|^2=\frac{5}{9}$$"),
}

SPEC_22_1A = {
    "type": T_LS3,
    "basics": [BX_DOTMAT, BX_CRAMER],
    "before": SPEC_LS_Q2["before"],
    "final": S("Final answer box: x = (1, 2); Ax = (4, 4, 3); e = (-2, -4, 8); ||e||^2 = 84; A^T e = 0, so e is perpendicular to both columns of A.",
               r"$$x=\begin{bmatrix}1\\2\end{bmatrix},\qquad e=\begin{bmatrix}-2\\-4\\8\end{bmatrix},\qquad \|e\|^2=84$$"),
}

SPEC_23_1B = {
    "type": T_PROJ,
    "basics": [BX_DOTMAT, BX_PROJ],
    "before": {
        5: [S("Projection p line by line, with c1 = -7/6 and c2 = 1: row 1 = (-7/6)(1) + 1(2) = -7/6 + 12/6 = 5/6; "
              "row 2 = (-7/6)(-1) + 1(0) = 7/6; row 3 = (-7/6)(-2) + 1(1) = 14/6 + 6/6 = 20/6 = 10/3."),
            S("Error line by line: 1 - 5/6 = 1/6; 2 - 7/6 = 12/6 - 7/6 = 5/6; 3 - 10/3 = 9/3 - 10/3 = -1/3.")],
        6: [S("e.v1 line by line: (1/6)(1) + (5/6)(-1) + (-1/3)(-2) = 1/6 - 5/6 + 4/6 = 0. "
              "e.v2 line by line: (1/6)(2) + (5/6)(0) + (-1/3)(1) = 2/6 + 0 - 2/6 = 0.")],
        7: [S("||p||^2 = (5/6)^2 + (7/6)^2 + (10/3)^2 = 25/36 + 49/36 + 400/36 = 474/36. "
              "||e||^2 = (1/6)^2 + (5/6)^2 + (-1/3)^2 = 1/36 + 25/36 + 4/36 = 30/36. Their sum is 504/36 = 14 = ||X||^2.")],
        8: [HOW14],
    },
    "final": S("Final answer box: c1 = -7/6, c2 = 1; p = (5/6, 7/6, 10/3); e = (1/6, 5/6, -1/3); v1 and v2 are perpendicular, so p = c1 v1 + c2 v2.",
               r"$$p=\begin{bmatrix}5/6\\7/6\\10/3\end{bmatrix},\qquad e=\begin{bmatrix}1/6\\5/6\\-1/3\end{bmatrix}$$"),
}

SPEC_22_1B = {
    "type": T_EIG,
    "basics": [BX_EIGEN_CHAR, BX_INV],
    "before": {
        1: [S("Expand (8 - lambda)(3 - lambda) line by line: 8 x 3 = 24; 8 x (-lambda) = -8 lambda; (-lambda) x 3 = -3 lambda; "
              "(-lambda)(-lambda) = lambda^2. Total lambda^2 - 11 lambda + 24. Subtract 14: lambda^2 - 11 lambda + 10.")],
        2: [S("Factorise: two numbers that multiply to 10 and add to 11 are 10 and 1, so (lambda - 10)(lambda - 1) = 0.")],
        4: [S("A - 10I: subtract 10 from the diagonal of A, giving [[8-10, 7],[2, 3-10]] = [[-2, 7],[2, -7]].",
              r"$$A-10I=\begin{bmatrix}-2&7\\2&-7\end{bmatrix}$$")],
        5: [S("Row 1 check with v = (7, 2): -2(7) + 7(2) = -14 + 14 = 0. A v1 line by line: row 1 = 8 x 7 + 7 x 2 = 56 + 14 = 70; "
              "row 2 = 2 x 7 + 3 x 2 = 14 + 6 = 20.",
              r"$$\begin{bmatrix}8\cdot7+7\cdot2\\2\cdot7+3\cdot2\end{bmatrix}=\begin{bmatrix}70\\20\end{bmatrix}$$")],
        6: [S("A - I: subtract 1 from the diagonal, giving [[8-1, 7],[2, 3-1]] = [[7, 7],[2, 2]].",
              r"$$A-I=\begin{bmatrix}7&7\\2&2\end{bmatrix}$$")],
        7: [S("Row 1 check with v = (1, -1): 7(1) + 7(-1) = 0. A v2 line by line: row 1 = 8(1) + 7(-1) = 8 - 7 = 1; "
              "row 2 = 2(1) + 3(-1) = 2 - 3 = -1.")],
        9: [S("det P = 7 x (-1) - 1 x 2 = -7 - 2 = -9, the number used in the inverse.")],
        10: [S("Multiply each entry of the adjustment matrix by 1/(-9): -1/-9 = 1/9; -1/-9 = 1/9; -2/-9 = 2/9; 7/-9 = -7/9."),
             S("P D first: multiply column 1 of P by 10 and column 2 by 1, giving [[7 x 10, 1 x 1],[2 x 10, (-1) x 1]] = [[70, 1],[20, -1]].",
               r"$$PD=\begin{bmatrix}70&1\\20&-1\end{bmatrix}$$")],
        11: [S("Entries of (PD)(P^-1), one by one: row 1 col 1 = 70 x 1/9 + 1 x 2/9 = 72/9 = 8; "
               "row 1 col 2 = 70 x 1/9 + 1 x (-7/9) = 63/9 = 7; row 2 col 1 = 20 x 1/9 + (-1) x 2/9 = 18/9 = 2; "
               "row 2 col 2 = 20 x 1/9 + (-1) x (-7/9) = 27/9 = 3. That is A, so the check passes."),
             HOW14],
    },
    "final": S("Final answer box: lambda1 = 10, v1 = (7, 2); lambda2 = 1, v2 = (1, -1); P = [[7, 1],[2, -1]], D = diag(10, 1); A = P D P^-1 checked.",
               r"$$\lambda_1=10,\ v_1=\begin{bmatrix}7\\2\end{bmatrix};\qquad \lambda_2=1,\ v_2=\begin{bmatrix}1\\-1\end{bmatrix}$$"),
}

SPEC_M26_1 = {
    "type": T_EIG,
    "basics": [BX_EIGEN_CHAR, BX_INV],
    "before": {
        1: [S("Expand (2 - lambda)(1 - lambda) line by line: 2 x 1 = 2; 2 x (-lambda) = -2 lambda; (-lambda) x 1 = -lambda; "
              "(-lambda)(-lambda) = lambda^2. Total lambda^2 - 3 lambda + 2. Subtract 6: lambda^2 - 3 lambda - 4.")],
        2: [S("Factorise: two numbers that multiply to -4 and add to -3 are -4 and +1, so (lambda - 4)(lambda + 1) = 0.")],
        4: [S("A - 4I: subtract 4 from the diagonal, giving [[2-4, 3],[2, 1-4]] = [[-2, 3],[2, -3]].",
              r"$$A-4I=\begin{bmatrix}-2&3\\2&-3\end{bmatrix}$$")],
        5: [S("Row 1 check with v = (3, 2): -2(3) + 3(2) = -6 + 6 = 0. A v1 line by line: row 1 = 2 x 3 + 3 x 2 = 6 + 6 = 12; "
              "row 2 = 2 x 3 + 1 x 2 = 6 + 2 = 8.")],
        6: [S("A + I: add 1 to the diagonal, giving [[2+1, 3],[2, 1+1]] = [[3, 3],[2, 2]].",
              r"$$A+I=\begin{bmatrix}3&3\\2&2\end{bmatrix}$$")],
        7: [S("Row 1 check with v = (1, -1): 3(1) + 3(-1) = 0. A v2 line by line: row 1 = 2(1) + 3(-1) = 2 - 3 = -1; "
              "row 2 = 2(1) + 1(-1) = 2 - 1 = 1, which is -1 times (1, -1).")],
        9: [S("det P = 3 x (-1) - 1 x 2 = -3 - 2 = -5, the number used in the inverse.")],
        10: [S("Divide each entry of the adjugate by -5: -1/-5 = 1/5; -1/-5 = 1/5; -2/-5 = 2/5; 3/-5 = -3/5."),
             S("P D first: column 1 of P times 4 = (12, 8); column 2 of P times -1 = (-1, 1). So PD = [[12, -1],[8, 1]].",
               r"$$PD=\begin{bmatrix}12&-1\\8&1\end{bmatrix}$$")],
    },
    "tail": [S("Entries of (PD)(P^-1), one by one: row 1 col 1 = 12 x 1/5 + (-1) x 2/5 = 2; row 1 col 2 = 12 x 1/5 + (-1) x (-3/5) = 3; "
               "row 2 col 1 = 8 x 1/5 + 1 x 2/5 = 2; row 2 col 2 = 8 x 1/5 + 1 x (-3/5) = 1. That is A, so the check passes.")],
    "final": S("Final answer box: lambda1 = 4, v1 = (3, 2); lambda2 = -1, v2 = (1, -1); P = [[3, 1],[2, -1]], D = diag(4, -1); A = P D P^-1 checked.",
               r"$$\lambda_1=4,\ v_1=\begin{bmatrix}3\\2\end{bmatrix};\qquad \lambda_2=-1,\ v_2=\begin{bmatrix}1\\-1\end{bmatrix}$$"),
}

SPEC_25_1B = {
    "type": T_SVD,
    "basics": [BX_DOTMAT, BX_EIGEN_CHAR, BX_SVD],
    "before": {
        3: [S("Set up A^T A - lambda I = [[14 - lambda, 10],[10, 14 - lambda]]. Its determinant is (14 - lambda)(14 - lambda) - 10 x 10 = (14 - lambda)^2 - 100.",
              r"$$\det\begin{bmatrix}14-\lambda&10\\10&14-\lambda\end{bmatrix}=(14-\lambda)^2-100$$")],
        4: [S("Take square roots: 14 - lambda = 10 or 14 - lambda = -10. So lambda = 14 - 10 = 4, or lambda = 14 + 10 = 24.")],
        6: [S("Normalise: the length of (1, 1) is sqrt(1 + 1) = sqrt2, so v1 = (1, 1)/sqrt2 = (0.7071, 0.7071). "
              "The length of (1, -1) is also sqrt2, so v2 = (1, -1)/sqrt2 = (0.7071, -0.7071).")],
        7: [S("A (1, 1) row by row: row 1 = 3(1) + 1(1) = 4; row 2 = 2(1) + 2(1) = 4; row 3 = 1(1) + 3(1) = 4, so A (1, 1) = (4, 4, 4).")],
        8: [S("Simplify u1: sqrt24 x sqrt2 = sqrt48 = 4 sqrt3, so 4/(4 sqrt3) = 1/sqrt3 and u1 = (1/sqrt3)(1, 1, 1)."),
            S("A (1, -1) row by row: row 1 = 3(1) + 1(-1) = 2; row 2 = 2(1) + 2(-1) = 0; row 3 = 1(1) + 3(-1) = -2, so A (1, -1) = (2, 0, -2).")],
        9: [S("Simplify u2: (1/2) x (1/sqrt2) x (2, 0, -2): the 2 cancels with the 1/2, so u2 = (1/sqrt2)(1, 0, -1)."),
            S("Length check: u1 = (1, 1, 1)/sqrt3 has length sqrt3/sqrt3 = 1, and u2 = (1, 0, -1)/sqrt2 has length sqrt2/sqrt2 = 1.")],
        11: [S("Term 1: sigma1 u1 = sqrt24 (1, 1, 1)/sqrt3 = sqrt8 (1, 1, 1). Times v1^T = (1, 1)/sqrt2: sqrt8/sqrt2 = 2 in every entry, "
               "so term 1 = [[2, 2],[2, 2],[2, 2]]. Term 2: sigma2 u2 = 2 (1, 0, -1)/sqrt2 = sqrt2 (1, 0, -1). "
               "Times v2^T = (1, -1)/sqrt2: sqrt2/sqrt2 = 1, so term 2 = [[1, -1],[0, 0],[-1, 1]].")],
        13: [HOW14],
    },
    "final": S("Final answer box: sigma1 = sqrt24 = 4.899, sigma2 = 2; V = (1/sqrt2)[[1, 1],[1, -1]]; U = columns (1/sqrt3)(1, 1, 1) and (1/sqrt2)(1, 0, -1); A = U Sigma V^T checked.",
               r"$$\sigma_1=\sqrt{24}\approx4.899,\qquad \sigma_2=2$$"),
}

SPEC_24_1A = {
    "type": T_SVD,
    "basics": [BX_DOTMAT, BX_EIGEN_CHAR, BX_SVD],
    "before": {
        2: [S("c1.c2 line by line: 2(1) + 1(0) + 0(1) = 2 + 0 + 0 = 2. c2.c2 = 1(1) + 0(0) + 1(1) = 1 + 0 + 1 = 2.")],
        3: [S("Set up B^T B - lambda I = [[5 - lambda, 2],[2, 2 - lambda]].",
              r"$$B^TB-\lambda I=\begin{bmatrix}5-\lambda&2\\2&2-\lambda\end{bmatrix}$$"),
            S("Determinant line by line: (5 - lambda)(2 - lambda) = 10 - 5 lambda - 2 lambda + lambda^2 = lambda^2 - 7 lambda + 10. "
              "Subtract 2 x 2 = 4: lambda^2 - 7 lambda + 6.")],
        4: [S("Factorise: two numbers that multiply to 6 and add to 7 are 6 and 1, so (lambda - 6)(lambda - 1) = 0.")],
        6: [S("Check row 2 of (B^T B - 6I) = (2, -4) with v = (2, 1): 2(2) + (-4)(1) = 0. "
              "Length of (2, 1) = sqrt(4 + 1) = sqrt5, so v1 = (2, 1)/sqrt5 = (0.8944, 0.4472).")],
        7: [S("Check row 1 of (B^T B - I) = (4, 2) with v = (1, -2): 4(1) + 2(-2) = 0. "
              "Length of (1, -2) = sqrt(1 + 4) = sqrt5, so v2 = (1, -2)/sqrt5 = (0.4472, -0.8944).")],
        8: [S("B (2, 1) row by row: row 1 = 2(2) + 1(1) = 5; row 2 = 1(2) + 0(1) = 2; row 3 = 0(2) + 1(1) = 1, so B (2, 1) = (5, 2, 1).")],
        9: [S("Simplify u1: sqrt6 x sqrt5 = sqrt30, so u1 = (5, 2, 1)/sqrt30 = (0.9129, 0.3651, 0.1826)."),
            S("B (1, -2) row by row: row 1 = 2(1) + 1(-2) = 0; row 2 = 1(1) + 0(-2) = 1; row 3 = 0(1) + 1(-2) = -2, so B (1, -2) = (0, 1, -2).")],
        12: [S("Term 1: sigma1 u1 = sqrt6 (5, 2, 1)/sqrt30 = (5, 2, 1)/sqrt5. Times v1^T = (2, 1)/sqrt5, each entry is (u entry x v entry)/5: "
               "5x2/5 = 2, 5x1/5 = 1; 2x2/5 = 0.8, 2x1/5 = 0.4; 1x2/5 = 0.4, 1x1/5 = 0.2. "
               "Term 2: sigma2 u2 = (0, 1, -2)/sqrt5; times v2^T = (1, -2)/sqrt5, each entry divided by 5: "
               "row 1 = 0, 0; row 2 = 1x1/5 = 0.2, 1x(-2)/5 = -0.4; row 3 = (-2)x1/5 = -0.4, (-2)x(-2)/5 = 0.8.")],
        13: [S("Add entry by entry: 2 + 0 = 2; 1 + 0 = 1; 0.8 + 0.2 = 1; 0.4 + (-0.4) = 0; 0.4 + (-0.4) = 0; 0.2 + 0.8 = 1. That gives B back.")],
        14: [HOW14],
    },
    "final": S("Final answer box: sigma1 = sqrt6 = 2.4495, sigma2 = 1; V = (1/sqrt5)[[2, 1],[1, -2]] (columns v1, v2); U = columns (5, 2, 1)/sqrt30 and (0, 1, -2)/sqrt5; B = U Sigma V^T checked.",
               r"$$\sigma_1=\sqrt6\approx2.4495,\qquad \sigma_2=1$$"),
}

SPECS = {
    "25-1a": SPEC_25_1A,
    "23-1a": SPEC_25_1A,   # exact repeat of 25-1a (same matrix and b)
    "22-1a": SPEC_22_1A,
    "m26-3": SPEC_22_1A,   # same matrix and b as 22-1a
    "24-1b": SPEC_24_1B,
    "23-1b": SPEC_23_1B,
    "22-1b": SPEC_22_1B,
    "m26-1": SPEC_M26_1,
    "25-1b": SPEC_25_1B,
    "24-1a": SPEC_24_1A,
}


def expand_entry(entry, spec):
    s = entry["solution"]
    old = s["steps"]
    new = [S(spec["type"])]
    new += spec["basics"]
    for i, st in enumerate(old):
        new += spec.get("before", {}).get(i, [])
        new.append(st)
    new += spec.get("tail", [])
    new.append(spec["final"])
    s["steps"] = new


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)
    before = copy.deepcopy(d)

    missing = [k for k in d if k not in SPECS]
    if missing:
        raise SystemExit(f"no spec for entries: {missing}")

    for qid, entry in d.items():
        expand_entry(entry, SPECS[qid])

    ok = True
    for qid in before:
        if before[qid]["solution"]["answer"] != d[qid]["solution"]["answer"]:
            ok = False
            print("ANSWER CHANGED", qid)
        if before[qid].get("check") != d[qid].get("check"):
            ok = False
            print("CHECK CHANGED", qid)
        if before[qid]["solution"]["steps"] and [s["say"] for s in before[qid]["solution"]["steps"]] != \
                [s["say"] for s in d[qid]["solution"]["steps"] if s["say"] in
                 {x["say"] for x in before[qid]["solution"]["steps"]}]:
            ok = False
            print("ORIGINAL STEP TEXT LOST", qid)
    if not ok:
        raise SystemExit("aborted: answers, checks or original steps changed; file not written")

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    n = len(d)
    b_avg = sum(len(before[q]["solution"]["steps"]) for q in before) / n
    a_avg = sum(len(d[q]["solution"]["steps"]) for q in d) / n
    print(f"entries expanded: {n}")
    print(f"average steps before: {b_avg:.2f}  after: {a_avg:.2f}")
    for q in d:
        print(f"  {q}: {len(before[q]['solution']['steps'])} -> {len(d[q]['solution']['steps'])}")
    print("answers unchanged:", all(before[q]["solution"]["answer"] == d[q]["solution"]["answer"] for q in d))
    print("checks unchanged:", all(before[q].get("check") == d[q].get("check") for q in d))


if __name__ == "__main__":
    main()
