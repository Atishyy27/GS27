"""Writes units/u1 for ME46327: pyq-solutions.json (10 ids), unit.json, topic-1..3.json.

Run from the college/auto folder:  python packs/ME46327/tools/gen_u1.py
Every number here was computed by hand and checked with numpy (ref-answers.json).
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "units", "u1")
os.makedirs(OUT, exist_ok=True)


def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def rep(kind, of=None, note="", tier=None):
    d = {"type": kind, "of": of, "note": note}
    if tier:
        d["tier"] = tier
    return d


def st(say, latex):
    return {"say": say, "latex": latex}


def chk(name, py, expect, tol=1e-6):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


# ---------------------------------------------------------------- least squares, data of 25-1a / 23-1a
LS_25_STEPS = [
    st("Error: Ax is never exactly b here, so write the error e = b - Ax and make ||e||^2 as small as possible.",
       r"$$e=b-Ax,\qquad \min_x\|e\|^2=\min_x\|Ax-b\|^2$$"),
    st("Formulate as an optimisation: the objective f(x) = (Ax-b)^T(Ax-b).",
       r"$$f(x)=(Ax-b)^T(Ax-b)=x^TA^TAx-2x^TA^Tb+b^Tb$$"),
    st("Set the gradient to zero (x is the only unknown).",
       r"$$\nabla f=2A^TAx-2A^Tb=0\;\Rightarrow\;A^TAx=A^Tb$$"),
    st("Columns of A: c1 = (1,-1,0,2), c2 = (-2,2,3,5). A^T A holds their dot products: c1.c1.",
       r"$$c_1\cdot c_1=1+1+0+4=6$$"),
    st("c1.c2 and c2.c2.",
       r"$$c_1\cdot c_2=-2-2+0+10=6,\qquad c_2\cdot c_2=4+4+9+25=42$$"),
    st("So A^T A is the 2 x 2 matrix.",
       r"$$A^TA=\begin{bmatrix}6&6\\6&42\end{bmatrix}$$"),
    st("A^T b: dot each column with b = (3,1,-4,2).",
       r"$$c_1\cdot b=3-1+0+4=6,\qquad c_2\cdot b=-6+2-12+10=-6$$"),
    st("So A^T b is the vector below.",
       r"$$A^Tb=\begin{bmatrix}6\\-6\end{bmatrix}$$"),
    st("Normal equations (2 equations, 2 unknowns).",
       r"$$6x_1+6x_2=6,\qquad 6x_1+42x_2=-6$$"),
    st("Solve by Cramer. det = 6(42) - 6(6) = 252 - 36 = 216.",
       r"$$x_1=\frac{42(6)-6(-6)}{216}=\frac{288}{216}=\frac{4}{3},\qquad x_2=\frac{6(-6)-6(6)}{216}=\frac{-72}{216}=-\frac{1}{3}$$"),
    st("Check in the equations: 6(4/3)+6(-1/3)=8-2=6 ok; 6(4/3)+42(-1/3)=8-14=-6 ok.",
       r"$$x=\begin{bmatrix}4/3\\-1/3\end{bmatrix}\approx\begin{bmatrix}1.3333\\-0.3333\end{bmatrix}$$"),
    st("Fitted vector Ax, row by row.",
       r"$$Ax=\begin{bmatrix}1(\tfrac43)-2(-\tfrac13)\\-1(\tfrac43)+2(-\tfrac13)\\0+3(-\tfrac13)\\2(\tfrac43)+5(-\tfrac13)\end{bmatrix}=\begin{bmatrix}2\\-2\\-1\\1\end{bmatrix}$$"),
    st("Error e = b - Ax.",
       r"$$e=\begin{bmatrix}3\\1\\-4\\2\end{bmatrix}-\begin{bmatrix}2\\-2\\-1\\1\end{bmatrix}=\begin{bmatrix}1\\3\\-3\\1\end{bmatrix}$$"),
    st("Size of the error.",
       r"$$\|e\|^2=1^2+3^2+(-3)^2+1^2=1+9+9+1=20$$"),
    st("Principle check: e is perpendicular to both columns, A^T e = 0.",
       r"$$c_1\cdot e=1-3+0+2=0,\qquad c_2\cdot e=-2+6-9+5=0$$"),
    st("Principle in two lines: Ax is the projection of b onto the column space of A (the closest point of that space to b). The error e is perpendicular to that space, which is exactly the normal equation A^T e = 0.",
       ""),
]

LS_25_SOLUTION = {
    "asks": "Least-squares solution of the inconsistent system Ax = b: formulate as a minimisation, solve the normal equations, give x and the error, and state the principle (projection onto the column space).",
    "terms": [
        {"t": "Inconsistent system", "d": "4 equations, 2 unknowns; no x makes Ax exactly equal to b."},
        {"t": "Error e", "d": "e = b - Ax; least squares makes ||e||^2 as small as possible."},
        {"t": "Normal equations", "d": "A^T A x = A^T b, a 2 x 2 system."},
    ],
    "given": [
        r"$A=\begin{bmatrix}1&-2\\-1&2\\0&3\\2&5\end{bmatrix}$, $b=\begin{bmatrix}3\\1\\-4\\2\end{bmatrix}$ (m = 4, n = 2)",
    ],
    "find": [
        "the least-squares solution x",
        r"the error vector $e$ and $\|e\|^2$",
        "the optimisation formulation and the principle",
    ],
    "formulas": [
        {"name": "Objective", "latex": r"$$\min_x\|Ax-b\|^2$$",
         "where": r"$x$ unknown $n\times1$ vector; $A$ is $m\times n$; $b$ is $m\times1$"},
        {"name": "Normal equations", "latex": r"$$A^TAx=A^Tb$$",
         "where": r"$A^T$ transpose of $A$; $x=(A^TA)^{-1}A^Tb$ when $A^TA$ is invertible"},
        {"name": "Error", "latex": r"$$e=b-Ax,\qquad \|e\|^2=e^Te$$",
         "where": r"$e$ residual vector; $\|e\|^2$ sum of squares of its entries"},
    ],
    "why": "Ax = b has no exact answer because b is not in the column space of A (the set of all vectors Ax can reach). Least squares picks the x so that Ax is the point of that space closest to b, i.e. the projection of b. The error e then meets the columns at right angles, A^T e = 0, and that condition is the normal equations.",
    "steps": LS_25_STEPS,
    "answer": r"$x=\begin{bmatrix}4/3\\-1/3\end{bmatrix}\approx(1.3333,\ -0.3333)$; $e=(1,\ 3,\ -3,\ 1)$; $\|e\|^2=20$. Principle: $e\perp$ columns of A, $A^Te=0$.",
    "checklist": [
        "objective $\\|Ax-b\\|^2$ written (optimisation formulation)",
        r"gradient $2A^T(Ax-b)=0$ gives the normal equations",
        "$A^TA$ and $A^Tb$ both correct",
        "x from the 2 x 2 solve",
        r"e = b - Ax and $\|e\|^2$ = 20",
        r"principle: $A^Te=0$, e perpendicular to the columns",
    ],
    "assumptions": [
        "A has independent columns, so A^T A is invertible (det = 216) and x is unique.",
        "Exact fractions used; decimals rounded to 4 places.",
    ],
    "explain": [
        "Ax can only reach the plane spanned by the two columns of A; b sits off that plane.",
        "Least squares drops the perpendicular: Ax is the shadow of b on the column space.",
        r"The error e is that perpendicular drop, so each column sees it as zero: $A^Te=0$.",
    ],
    "examTip": "Write the objective and the normal equations first; they earn marks even if the arithmetic slips. Slip: c2 . b = -6, not +6 (take the signs of b with you).",
    "figureHint": "Sketch the column space as a plane through 0, b above it, Ax the foot of the perpendicular, e the vertical drop from b to Ax.",
}

LS_25_CHECK = [
    chk("A^T A: c1.c1", "1*1+(-1)*(-1)+0*0+2*2", 6, 1e-9),
    chk("A^T A: c1.c2", "1*(-2)+(-1)*2+0*3+2*5", 6, 1e-9),
    chk("A^T A: c2.c2", "(-2)*(-2)+2*2+3*3+5*5", 42, 1e-9),
    chk("A^T b: c1.b", "1*3+(-1)*1+0*(-4)+2*2", 6, 1e-9),
    chk("A^T b: c2.b", "(-2)*3+2*1+3*(-4)+5*2", -6, 1e-9),
    chk("det A^T A", "6*42-6*6", 216, 1e-9),
    chk("x1", "(42*6-6*(-6))/216", 1.3333333, 1e-6),
    chk("x2", "(6*(-6)-6*6)/216", -0.3333333, 1e-6),
    chk("||e||^2", "(3-2)*(3-2)+(1+2)*(1+2)+(-4+1)*(-4+1)+(2-1)*(2-1)", 20, 1e-9),
    chk("A^T e, column 1", "1*1+(-1)*3+0*(-3)+2*1", 0, 1e-9),
]

LS_22_STEPS = [
    st("Error e = b - Ax; minimise ||Ax - b||^2. Gradient 2A^T(Ax - b) = 0 gives the normal equations A^T A x = A^T b.",
       r"$$A^TAx=A^Tb$$"),
    st("Columns of A: c1 = (4,0,1), c2 = (0,2,1). Dot products for A^T A.",
       r"$$c_1\cdot c_1=16+0+1=17,\qquad c_1\cdot c_2=0+0+1=1,\qquad c_2\cdot c_2=0+4+1=5$$"),
    st("So A^T A is the 2 x 2 matrix.",
       r"$$A^TA=\begin{bmatrix}17&1\\1&5\end{bmatrix}$$"),
    st("A^T b: dot each column with b = (2,0,11).",
       r"$$c_1\cdot b=8+0+11=19,\qquad c_2\cdot b=0+0+11=11$$"),
    st("Normal equations.",
       r"$$17x_1+x_2=19,\qquad x_1+5x_2=11$$"),
    st("det = 17(5) - 1(1) = 84. Cramer's rule.",
       r"$$x_1=\frac{5(19)-1(11)}{84}=\frac{84}{84}=1,\qquad x_2=\frac{17(11)-1(19)}{84}=\frac{168}{84}=2$$"),
    st("Fitted vector Ax.",
       r"$$Ax=\begin{bmatrix}4(1)+0(2)\\0(1)+2(2)\\1(1)+1(2)\end{bmatrix}=\begin{bmatrix}4\\4\\3\end{bmatrix}$$"),
    st("Error e = b - Ax.",
       r"$$e=\begin{bmatrix}2\\0\\11\end{bmatrix}-\begin{bmatrix}4\\4\\3\end{bmatrix}=\begin{bmatrix}-2\\-4\\8\end{bmatrix}$$"),
    st("Size of the error.",
       r"$$\|e\|^2=4+16+64=84$$"),
    st("Check e is perpendicular to both columns: A^T e = 0.",
       r"$$c_1\cdot e=4(-2)+0(-4)+1(8)=0,\qquad c_2\cdot e=0(-2)+2(-4)+1(8)=0$$"),
    st("Principle: Ax = (4,4,3) is the projection of b = (2,0,11) onto the column space of A; e is the perpendicular drop.",
       ""),
]

LS_22_SOLUTION = {
    "asks": "Least-squares solution of the inconsistent system Ax = b: normal equations, x, the error vector and its size.",
    "terms": [
        {"t": "Inconsistent system", "d": "3 equations, 2 unknowns; no exact solution."},
        {"t": "Normal equations", "d": "A^T A x = A^T b."},
    ],
    "given": [r"$A=\begin{bmatrix}4&0\\0&2\\1&1\end{bmatrix}$, $b=\begin{bmatrix}2\\0\\11\end{bmatrix}$"],
    "find": ["x", r"$e$ and $\|e\|^2$", "principle (one line)"],
    "formulas": [
        {"name": "Normal equations", "latex": r"$$A^TAx=A^Tb$$", "where": "from minimising $\\|Ax-b\\|^2$"},
        {"name": "Error", "latex": r"$$e=b-Ax,\qquad \|e\|^2=e^Te$$", "where": "$e$ residual"},
    ],
    "why": "Least squares minimises ||Ax - b||^2. Setting the gradient to zero gives A^T A x = A^T b. The resulting Ax is the projection of b onto the column space of A, and e = b - Ax is perpendicular to every column.",
    "steps": LS_22_STEPS,
    "answer": r"$x=(1,\ 2)$; $Ax=(4,4,3)$; $e=(-2,-4,8)$; $\|e\|^2=84$. $A^Te=0$ checks.",
    "checklist": [
        "normal equations written",
        r"$A^TA=\begin{bmatrix}17&1\\1&5\end{bmatrix}$ and $A^Tb=(19,11)$",
        "x = (1, 2)",
        r"e = (-2, -4, 8), $\|e\|^2=84$",
        r"$A^Te=0$ shown",
    ],
    "assumptions": ["Columns of A are independent (det A^T A = 84 is non-zero), so x is unique."],
    "explain": [
        "The fit Ax is the point of the column space closest to b.",
        "The error e is perpendicular to both columns, so A^T e = 0.",
    ],
    "examTip": "Write the normal equations line first. Slip: forgetting the 0 entry of A (row 2 column 1).",
    "figureHint": "Column space plane through 0; b above it; Ax on the plane; e drops vertically.",
}

LS_22_CHECK = [
    chk("A^T A: c1.c1", "4*4+0*0+1*1", 17, 1e-9),
    chk("A^T A: c1.c2", "4*0+0*2+1*1", 1, 1e-9),
    chk("A^T b: c1.b", "4*2+0*0+1*11", 19, 1e-9),
    chk("A^T b: c2.b", "0*2+2*0+1*11", 11, 1e-9),
    chk("det A^T A", "17*5-1*1", 84, 1e-9),
    chk("x1", "(5*19-1*11)/84", 1, 1e-9),
    chk("x2", "(17*11-1*19)/84", 2, 1e-9),
    chk("||e||^2", "(2-4)*(2-4)+(0-4)*(0-4)+(11-3)*(11-3)", 84, 1e-9),
]

# ---------------------------------------------------------------- least squares, data of 24-1b
LS_24_STEPS = [
    st("Minimise ||Ax - b||^2 by the normal equations A^T A x = A^T b (gradient 2A^T(Ax - b) = 0).",
       r"$$A^TAx=A^Tb$$"),
    st("Columns: c1 = (1,3,2), c2 = (3,-1,2). Dot products.",
       r"$$c_1\cdot c_1=1+9+4=14,\qquad c_1\cdot c_2=3-3+4=4,\qquad c_2\cdot c_2=9+1+4=14$$"),
    st("So A^T A is the matrix below.",
       r"$$A^TA=\begin{bmatrix}14&4\\4&14\end{bmatrix}$$"),
    st("A^T b with b = (-2,4,1).",
       r"$$c_1\cdot b=-2+12+2=12,\qquad c_2\cdot b=-6-4+2=-8$$"),
    st("Normal equations.",
       r"$$14x_1+4x_2=12,\qquad 4x_1+14x_2=-8$$"),
    st("det = 14(14) - 4(4) = 196 - 16 = 180. Cramer's rule.",
       r"$$x_1=\frac{14(12)-4(-8)}{180}=\frac{200}{180}=\frac{10}{9}\approx1.1111,\qquad x_2=\frac{14(-8)-4(12)}{180}=\frac{-160}{180}=-\frac{8}{9}\approx-0.8889$$"),
    st("Fitted vector Ax (exact, then decimal).",
       r"$$Ax=\begin{bmatrix}\tfrac{10}{9}-\tfrac{24}{9}\\\tfrac{30}{9}+\tfrac{8}{9}\\\tfrac{20}{9}-\tfrac{16}{9}\end{bmatrix}=\begin{bmatrix}-\tfrac{14}{9}\\\tfrac{38}{9}\\\tfrac{4}{9}\end{bmatrix}\approx\begin{bmatrix}-1.5556\\4.2222\\0.4444\end{bmatrix}$$"),
    st("Error e = b - Ax.",
       r"$$e=\begin{bmatrix}-2\\4\\1\end{bmatrix}-Ax=\begin{bmatrix}-\tfrac49\\-\tfrac29\\\tfrac59\end{bmatrix}\approx\begin{bmatrix}-0.4444\\-0.2222\\0.5556\end{bmatrix}$$"),
    st("Size of the error.",
       r"$$\|e\|^2=\frac{16+4+25}{81}=\frac{45}{81}=\frac59\approx0.5556$$"),
    st("Check A^T e = 0.",
       r"$$c_1\cdot e=\frac{-4-6+10}{9}=0,\qquad c_2\cdot e=\frac{-12+2+10}{9}=0$$"),
    st("Principle: Ax is the projection of b onto the column space of A (closest point); e is perpendicular to that space, which is the normal equation.",
       ""),
]

LS_24_SOLUTION = {
    "asks": "Least-squares solution of the inconsistent system Ax = b: normal equations, x, the error and its size, and the principle (projection).",
    "terms": [
        {"t": "Inconsistent system", "d": "3 equations, 2 unknowns."},
        {"t": "Normal equations", "d": "A^T A x = A^T b."},
    ],
    "given": [r"$A=\begin{bmatrix}1&3\\3&-1\\2&2\end{bmatrix}$, $b=\begin{bmatrix}-2\\4\\1\end{bmatrix}$"],
    "find": ["x", r"$e$ and $\|e\|^2$", "principle"],
    "formulas": [
        {"name": "Normal equations", "latex": r"$$A^TAx=A^Tb$$", "where": "from minimising $\\|Ax-b\\|^2$"},
        {"name": "Error", "latex": r"$$e=b-Ax,\qquad \|e\|^2=e^Te$$", "where": "$e$ residual"},
    ],
    "why": "The least-squares x makes Ax the projection of b onto the column space of A. The error e is perpendicular to the columns, which gives A^T e = 0 and hence the normal equations.",
    "steps": LS_24_STEPS,
    "answer": r"$x=(10/9,\ -8/9)\approx(1.1111,\ -0.8889)$; $e=(-4/9,\ -2/9,\ 5/9)$; $\|e\|^2=5/9\approx0.5556$.",
    "checklist": [
        "normal equations",
        r"$A^TA$ = [[14,4],[4,14]] and $A^Tb=(12,-8)$",
        "x = (10/9, -8/9)",
        r"e and $\|e\|^2=5/9$",
        r"$A^Te=0$ shown; principle stated",
    ],
    "assumptions": ["Exact fractions used; decimals to 4 places."],
    "explain": [
        "A has no exact answer, so we find the closest point Ax.",
        r"The error is perpendicular to both columns: $A^Te=0$.",
    ],
    "examTip": "Keep the fractions (ninths) until the end; they make the check exact. Slip: c2 . b = -8 (3 x -2 + -1 x 4 + 2 x 1).",
    "figureHint": "Column space as a plane through 0; b off the plane; Ax the foot of the perpendicular.",
}

LS_24_CHECK = [
    chk("A^T A: c1.c1", "1*1+3*3+2*2", 14, 1e-9),
    chk("A^T A: c1.c2", "1*3+3*(-1)+2*2", 4, 1e-9),
    chk("A^T A: c2.c2", "3*3+(-1)*(-1)+2*2", 14, 1e-9),
    chk("A^T b: c1.b", "1*(-2)+3*4+2*1", 12, 1e-9),
    chk("A^T b: c2.b", "3*(-2)+(-1)*4+2*1", -8, 1e-9),
    chk("x1", "(14*12-4*(-8))/180", 1.1111111, 1e-5),
    chk("x2", "(14*(-8)-4*12)/180", -0.8888889, 1e-5),
    chk("||e||^2", "(-4/9)**2+(-2/9)**2+(5/9)**2", 0.5555556, 1e-6),
    chk("A^T e, column 1", "1*(-4)+3*(-2)+2*5", 0, 1e-9),
]

# ---------------------------------------------------------------- projection, 23-1b
PROJ_STEPS = [
    st("Step 1: are v1 and v2 orthogonal? If yes, the projection is two separate one-vector projections (no matrix inverse needed).",
       r"$$v_1\cdot v_2=1(2)+(-1)(0)+(-2)(1)=2+0-2=0$$"),
    st("Dot products needed for the coefficients.",
       r"$$v_1\cdot v_1=1+1+4=6,\qquad v_2\cdot v_2=4+0+1=5$$"),
    st("X . v1 and X . v2 with X = (1,2,3).",
       r"$$X\cdot v_1=1(1)+2(-1)+3(-2)=-7,\qquad X\cdot v_2=1(2)+2(0)+3(1)=5$$"),
    st("Coefficients c_i = (X . v_i)/(v_i . v_i).",
       r"$$c_1=\frac{-7}{6}\approx-1.1667,\qquad c_2=\frac{5}{5}=1$$"),
    st("Projection p = c1 v1 + c2 v2.",
       r"$$p=\tfrac{-7}{6}\begin{bmatrix}1\\-1\\-2\end{bmatrix}+\begin{bmatrix}2\\0\\1\end{bmatrix}=\begin{bmatrix}\tfrac56\\\tfrac76\\\tfrac{10}{3}\end{bmatrix}\approx\begin{bmatrix}0.8333\\1.1667\\3.3333\end{bmatrix}$$"),
    st("Error vector e = X - p.",
       r"$$e=\begin{bmatrix}1\\2\\3\end{bmatrix}-p=\begin{bmatrix}\tfrac16\\\tfrac56\\-\tfrac13\end{bmatrix}\approx\begin{bmatrix}0.1667\\0.8333\\-0.3333\end{bmatrix}$$"),
    st("Check e is perpendicular to both vectors.",
       r"$$e\cdot v_1=\tfrac16-\tfrac56+\tfrac23=0,\qquad e\cdot v_2=\tfrac13-\tfrac13=0$$"),
    st("Pythagoras check: ||X||^2 = ||p||^2 + ||e||^2, i.e. 14 = 474/36 + 30/36 = 504/36 = 14.",
       r"$$\|X\|^2=1+4+9=14=\underbrace{\tfrac{474}{36}}_{\|p\|^2}+\underbrace{\tfrac{30}{36}}_{\|e\|^2}$$"),
    st("Why projection matters in data science (write as points):",
       ""),
    st("1. Least squares is a projection: Ax_hat is the projection of b onto the column space of A, and the residual is perpendicular to it.",
       ""),
    st("2. Linear regression: y_hat = X beta_hat is the projection of the target y onto the span of the feature columns; residuals are orthogonal to the features.",
       ""),
    st("3. Principal component analysis: projecting data onto the top principal directions keeps most of the variance and cuts the number of features.",
       ""),
    st("4. Denoising: projecting onto the signal subspace removes the perpendicular part, which is mostly noise.",
       ""),
    st("5. The projection matrix P = A(A^T A)^-1 A^T satisfies P^2 = P; it keeps what the model can explain and drops the rest.",
       r"$$P=A(A^TA)^{-1}A^T,\qquad P^2=P$$"),
    st("6. A set of orthogonal vectors (as here, v1 . v2 = 0) makes projection a set of dot products divided by squared lengths.",
       ""),
    st("7. Recommender systems and latent semantic analysis: projecting users or documents onto a few latent factors compresses sparse data to short vectors.",
       ""),
]

PROJ_SOLUTION = {
    "asks": "Project X = (1,2,3) onto the span of v1 and v2: check orthogonality, coefficients, projection, error; then why projection matters in data science.",
    "terms": [
        {"t": "Projection", "d": "The point of the span closest to X; the difference X - p is perpendicular to the span."},
        {"t": "Orthogonal vectors", "d": "v1 . v2 = 0, so the two one-vector projections simply add."},
    ],
    "given": [r"$X=\begin{bmatrix}1\\2\\3\end{bmatrix}$, $v_1=\begin{bmatrix}1\\-1\\-2\end{bmatrix}$, $v_2=\begin{bmatrix}2\\0\\1\end{bmatrix}$"],
    "find": ["the projection p of X onto span(v1, v2)", "the error vector e", "importance of projection in data science"],
    "formulas": [
        {"name": "Coefficient", "latex": r"$$c_i=\frac{X\cdot v_i}{v_i\cdot v_i}$$", "where": "valid when the $v_i$ are orthogonal"},
        {"name": "Projection", "latex": r"$$p=c_1v_1+c_2v_2$$", "where": "$p$ is the projection of $X$"},
        {"name": "Error", "latex": r"$$e=X-p,\qquad e\cdot v_i=0$$", "where": "$e$ perpendicular to the span"},
    ],
    "why": "The projection is the point of the span closest to X. Because v1 and v2 are orthogonal, each coefficient is a dot product divided by a squared length, and the error is perpendicular to both vectors.",
    "steps": PROJ_STEPS,
    "answer": r"$p=(5/6,\ 7/6,\ 10/3)\approx(0.8333,\ 1.1667,\ 3.3333)$; $c_1=-7/6$, $c_2=1$; $e=(1/6,\ 5/6,\ -1/3)\approx(0.1667,\ 0.8333,\ -0.3333)$. Projection matters because least squares, regression and PCA are all projections.",
    "checklist": [
        "$v_1\\cdot v_2=0$ shown first",
        r"$c_1=-7/6$ and $c_2=1$",
        "p = (5/6, 7/6, 10/3)",
        "e = X - p and $e\\cdot v_i=0$",
        "two or more uses of projection in data science",
    ],
    "assumptions": ["Projection onto the span (a plane through the origin), not onto a single vector."],
    "explain": [
        "The span is the flat plane that v1 and v2 make; p is the shadow of X on that plane.",
        "e is the perpendicular drop from X to the plane; it is the part the plane cannot explain.",
        "In data science the same idea gives least squares, regression and PCA.",
    ],
    "examTip": "Write v1 . v2 = 0 first, the question's marks depend on it. Slip: X . v1 = 1 - 2 - 6 = -7 (not +7).",
    "figureHint": "Plane spanned by v1 and v2 through 0; X above it; p the foot; e the perpendicular from X to p.",
}

PROJ_CHECK = [
    chk("v1.v2", "1*2+(-1)*0+(-2)*1", 0, 1e-9),
    chk("X.v1", "1*1+2*(-1)+3*(-2)", -7, 1e-9),
    chk("c1", "(1*1+2*(-1)+3*(-2))/(1+1+4)", -1.1666667, 1e-5),
    chk("p1", "(-7/6)*1+1*2", 0.8333333, 1e-5),
    chk("p2", "(-7/6)*(-1)+0", 1.1666667, 1e-5),
    chk("p3", "(-7/6)*(-2)+1*1", 3.3333333, 1e-5),
    chk("e . v1", "(1/6)*1+(5/6)*(-1)+(-1/3)*(-2)", 0, 1e-9),
    chk("Pythagoras", "(5/6)**2+(7/6)**2+(10/3)**2+(1/6)**2+(5/6)**2+(1/3)**2", 14, 1e-9),
]

# ---------------------------------------------------------------- eigen, 22-1b and m26-1
EIG_22_STEPS = [
    st("Characteristic equation: det(A - lambda I) = 0.",
       r"$$\det\begin{bmatrix}8-\lambda&7\\2&3-\lambda\end{bmatrix}=(8-\lambda)(3-\lambda)-14=0$$"),
    st("Expand the product.",
       r"$$\lambda^2-11\lambda+24-14=0\;\Rightarrow\;\lambda^2-11\lambda+10=0$$"),
    st("Factorise: two eigenvalues.",
       r"$$(\lambda-10)(\lambda-1)=0\;\Rightarrow\;\lambda_1=10,\qquad \lambda_2=1$$"),
    st("Check: sum = 11 = trace(A) = 8+3; product = 10 = det(A) = 24-14.",
       r"$$10+1=11,\qquad 10\cdot1=10$$"),
    st("Eigenvector for lambda1 = 10: solve (A - 10I)v = 0, i.e. -2x + 7y = 0. Take v1 = (7,2); same line as (1, 2/7) = (1, 0.2857).",
       r"$$\begin{bmatrix}-2&7\\2&-7\end{bmatrix}\begin{bmatrix}x\\y\end{bmatrix}=0\;\Rightarrow\;v_1=\begin{bmatrix}7\\2\end{bmatrix}$$"),
    st("Check: A v1 = 10 v1.",
       r"$$\begin{bmatrix}8&7\\2&3\end{bmatrix}\begin{bmatrix}7\\2\end{bmatrix}=\begin{bmatrix}70\\20\end{bmatrix}=10\begin{bmatrix}7\\2\end{bmatrix}$$"),
    st("Eigenvector for lambda2 = 1: solve (A - I)v = 0, i.e. 7x + 7y = 0. Take v2 = (1,-1).",
       r"$$\begin{bmatrix}7&7\\2&2\end{bmatrix}\begin{bmatrix}x\\y\end{bmatrix}=0\;\Rightarrow\;v_2=\begin{bmatrix}1\\-1\end{bmatrix}$$"),
    st("Check: A v2 = v2.",
       r"$$\begin{bmatrix}8&7\\2&3\end{bmatrix}\begin{bmatrix}1\\-1\end{bmatrix}=\begin{bmatrix}1\\-1\end{bmatrix}=1\cdot\begin{bmatrix}1\\-1\end{bmatrix}$$"),
    st("Build P (eigenvectors as columns) and D (eigenvalues on the diagonal).",
       r"$$P=\begin{bmatrix}7&1\\2&-1\end{bmatrix},\qquad D=\begin{bmatrix}10&0\\0&1\end{bmatrix}$$"),
    st("Inverse of P: det P = -7 - 2 = -9; P^-1 = (1/det P) [[-1,-1],[-2,7]].",
       r"$$P^{-1}=\frac{1}{-9}\begin{bmatrix}-1&-1\\-2&7\end{bmatrix}=\begin{bmatrix}1/9&1/9\\2/9&-7/9\end{bmatrix}$$"),
    st("Check A = P D P^-1: first P D, then multiply by P^-1.",
       r"$$PDP^{-1}=\begin{bmatrix}70&1\\20&-1\end{bmatrix}\begin{bmatrix}1/9&1/9\\2/9&-7/9\end{bmatrix}=\begin{bmatrix}8&7\\2&3\end{bmatrix}=A\ \checkmark$$"),
    st("Geometric meaning, point 1: A v = lambda v means A does not turn v1 or v2; it only stretches them.",
       ""),
    st("Geometric meaning, point 2: along (7,2) A stretches by 10; along (1,-1) A keeps the length (factor 1). Any other vector is a mix of the two stretches.",
       ""),
    st("Geometric meaning, point 3: det = 10 is the area scale (the unit square becomes area 10); trace = 11 is the sum of the stretches.",
       ""),
]

EIG_22_SOLUTION = {
    "asks": "Eigenvalues and eigenvectors of A = [[8,7],[2,3]], then the decomposition and its geometric meaning.",
    "terms": [
        {"t": "Eigenvector", "d": "A v = lambda v: a direction that A only stretches or shrinks."},
        {"t": "Eigenvalue lambda", "d": "The stretch factor along v."},
        {"t": "Eigen decomposition", "d": "A = P D P^-1, P has eigenvectors as columns, D has eigenvalues on the diagonal."},
    ],
    "given": [r"$A=\begin{bmatrix}8&7\\2&3\end{bmatrix}$"],
    "find": ["eigenvalues and eigenvectors", "P, D, P^-1 and check A = P D P^-1", "geometric meaning"],
    "formulas": [
        {"name": "Characteristic equation", "latex": r"$$\det(A-\lambda I)=0$$", "where": "$\\lambda$ eigenvalue; $I$ identity"},
        {"name": "Eigen decomposition", "latex": r"$$A=PDP^{-1}$$", "where": "$P$ eigenvectors as columns; $D$ diagonal eigenvalues"},
    ],
    "why": "An eigenvector keeps its direction under A, so the matrix acts on it as a plain stretch by lambda. Finding the lambdas from det(A - lambda I) = 0 and the vectors from (A - lambda I)v = 0 gives the decomposition.",
    "steps": EIG_22_STEPS,
    "answer": r"$\lambda_1=10$, $v_1=(7,2)$; $\lambda_2=1$, $v_2=(1,-1)$; $P=\begin{bmatrix}7&1\\2&-1\end{bmatrix}$, $D=\operatorname{diag}(10,1)$, $P^{-1}=\begin{bmatrix}1/9&1/9\\2/9&-7/9\end{bmatrix}$; $A=PDP^{-1}$ checked. A stretches (7,2) by 10 and (1,-1) by 1.",
    "checklist": [
        r"characteristic equation $\lambda^2-11\lambda+10=0$",
        "both eigenvalues 10 and 1",
        "both eigenvectors, each checked with A v = lambda v",
        "P, D, P^-1 written",
        "A = P D P^-1 shown",
        "geometric meaning in words",
    ],
    "assumptions": ["Eigenvectors scaled to whole numbers; any multiple is also correct."],
    "explain": [
        "An eigenvector is a direction A does not turn.",
        "The eigenvalue is how much A stretches that direction.",
        "With P and D, A is just a stretch along two axes, seen from a tilted basis.",
    ],
    "examTip": "Check trace = sum and det = product of the eigenvalues before moving on. Slip: sign in (8-lambda)(3-lambda) - 14.",
    "figureHint": "Draw the two eigen-lines through 0 (through (7,2) and (1,-1)); mark the stretch 10 along one and 1 along the other.",
}

EIG_22_CHECK = [
    chk("char. eq. at lambda = 10", "(8-10)*(3-10)-7*2", 0, 1e-9),
    chk("char. eq. at lambda = 1", "(8-1)*(3-1)-7*2", 0, 1e-9),
    chk("trace = sum of eigenvalues", "8+3", 10 + 1, 1e-9),
    chk("det = product of eigenvalues", "8*3-7*2", 10 * 1, 1e-9),
    chk("A v1, first entry", "8*7+7*2", 70, 1e-9),
    chk("A v1, second entry", "2*7+3*2", 20, 1e-9),
    chk("det P", "7*(-1)-1*2", -9, 1e-9),
    chk("check PDP^-1, entry (1,2)", "70*(1/9)+1*(-7/9)", 7, 1e-9),
]

EIG_M26_STEPS = [
    st("Characteristic equation.",
       r"$$\det\begin{bmatrix}2-\lambda&3\\2&1-\lambda\end{bmatrix}=(2-\lambda)(1-\lambda)-6=0$$"),
    st("Expand.",
       r"$$\lambda^2-3\lambda+2-6=\lambda^2-3\lambda-4=0$$"),
    st("Factorise: (lambda - 4)(lambda + 1) = 0.",
       r"$$\lambda_1=4,\qquad \lambda_2=-1$$"),
    st("Check: sum = 3 = trace(A) = 2+1; product = -4 = det(A) = 2-6.",
       r"$$4+(-1)=3,\qquad 4\cdot(-1)=-4$$"),
    st("Eigenvector for lambda1 = 4: (A - 4I)v = 0 gives -2x + 3y = 0. Take v1 = (3,2); same line as (1, 2/3) = (1, 0.6667).",
       r"$$\begin{bmatrix}-2&3\\2&-3\end{bmatrix}\begin{bmatrix}x\\y\end{bmatrix}=0\;\Rightarrow\;v_1=\begin{bmatrix}3\\2\end{bmatrix}$$"),
    st("Check: A v1 = 4 v1.",
       r"$$\begin{bmatrix}2&3\\2&1\end{bmatrix}\begin{bmatrix}3\\2\end{bmatrix}=\begin{bmatrix}12\\8\end{bmatrix}=4\begin{bmatrix}3\\2\end{bmatrix}$$"),
    st("Eigenvector for lambda2 = -1: (A + I)v = 0 gives 3x + 3y = 0. Take v2 = (1,-1).",
       r"$$\begin{bmatrix}3&3\\2&2\end{bmatrix}\begin{bmatrix}x\\y\end{bmatrix}=0\;\Rightarrow\;v_2=\begin{bmatrix}1\\-1\end{bmatrix}$$"),
    st("Check: A v2 = -1 v2.",
       r"$$\begin{bmatrix}2&3\\2&1\end{bmatrix}\begin{bmatrix}1\\-1\end{bmatrix}=\begin{bmatrix}-1\\1\end{bmatrix}=-1\begin{bmatrix}1\\-1\end{bmatrix}$$"),
    st("P and D.",
       r"$$P=\begin{bmatrix}3&1\\2&-1\end{bmatrix},\qquad D=\begin{bmatrix}4&0\\0&-1\end{bmatrix}$$"),
    st("P^-1: det P = -3 - 2 = -5; P^-1 = (1/det P)[[-1,-1],[-2,3]].",
       r"$$P^{-1}=\frac{1}{-5}\begin{bmatrix}-1&-1\\-2&3\end{bmatrix}=\begin{bmatrix}1/5&1/5\\2/5&-3/5\end{bmatrix}$$"),
    st("Check A = P D P^-1.",
       r"$$PDP^{-1}=\begin{bmatrix}12&-1\\8&1\end{bmatrix}\begin{bmatrix}1/5&1/5\\2/5&-3/5\end{bmatrix}=\begin{bmatrix}2&3\\2&1\end{bmatrix}=A\ \checkmark$$"),
]

EIG_M26_SOLUTION = {
    "asks": "Eigen (eigenvalue) decomposition of A = [[2,3],[2,1]]: eigenvalues, eigenvectors, P, D, P^-1, and the check A = P D P^-1.",
    "terms": [
        {"t": "Eigen decomposition", "d": "A = P D P^-1 with eigenvectors in P and eigenvalues in D."},
    ],
    "given": [r"$A=\begin{bmatrix}2&3\\2&1\end{bmatrix}$"],
    "find": ["eigen decomposition A = P D P^-1"],
    "formulas": [
        {"name": "Characteristic equation", "latex": r"$$\det(A-\lambda I)=0$$", "where": "$\\lambda$ eigenvalue"},
        {"name": "Eigen decomposition", "latex": r"$$A=PDP^{-1}$$", "where": "$P$ eigenvector columns; $D$ eigenvalues on the diagonal"},
    ],
    "why": "Eigenvalues come from the characteristic equation; each eigenvector solves (A - lambda I)v = 0. Putting them into P and D gives A = P D P^-1.",
    "steps": EIG_M26_STEPS,
    "answer": r"$\lambda=4,\ -1$; $v_1=(3,2)$, $v_2=(1,-1)$; $P=\begin{bmatrix}3&1\\2&-1\end{bmatrix}$, $D=\operatorname{diag}(4,-1)$, $P^{-1}=\begin{bmatrix}1/5&1/5\\2/5&-3/5\end{bmatrix}$; $A=PDP^{-1}$ checked.",
    "checklist": [
        r"characteristic equation $\lambda^2-3\lambda-4=0$",
        "eigenvalues 4 and -1",
        "eigenvectors (3,2) and (1,-1), each checked",
        "P, D, P^-1",
        "A = P D P^-1 shown",
    ],
    "assumptions": ["Eigenvectors scaled to whole numbers; any multiple is also correct."],
    "explain": [
        "A negative eigenvalue means A flips the direction (-1) and does not turn it.",
        "The check P D P^-1 = A is what proves the decomposition is right.",
    ],
    "examTip": "Write the characteristic equation with the minus sign on lambda in both diagonal entries. Slip: P^-1 uses the adjugate, so swap the diagonal and negate the off-diagonal.",
    "figureHint": "Two eigen-lines through 0 along (3,2) and (1,-1); stretch 4 along the first and a flip with factor 1 along the second.",
}

EIG_M26_CHECK = [
    chk("char. eq. at lambda = 4", "(2-4)*(1-4)-6", 0, 1e-9),
    chk("char. eq. at lambda = -1", "(2+1)*(1+1)-6", 0, 1e-9),
    chk("A v1, first entry", "2*3+3*2", 12, 1e-9),
    chk("A v1, second entry", "2*3+1*2", 8, 1e-9),
    chk("det P", "3*(-1)-1*2", -5, 1e-9),
    chk("P^-1 entry (1,1)", "(-1)/(-5)", 0.2, 1e-9),
    chk("check PDP^-1, entry (1,1)", "12*(1/5)+(-1)*(2/5)", 2, 1e-9),
    chk("check PDP^-1, entry (2,2)", "8*(1/5)+1*(-3/5)", 1, 1e-9),
]

# ---------------------------------------------------------------- SVD
SVD_APPLICATIONS = [
    st("1. SVD factorises any m x n matrix as A = U Sigma V^T; sigma_1 >= sigma_2 >= ... >= 0 are the singular values, the strength of each direction.",
       r"$$A=U\Sigma V^T,\qquad \sigma_1\ge\sigma_2\ge\dots\ge0$$"),
    st("2. PCA: centre the data; the right singular vectors (columns of V) are the principal directions, and the variance along v_i is sigma_i^2/(n-1); keep the top k.",
       r"$$\text{variance ratio}_i=\frac{\sigma_i^2}{\sum_j\sigma_j^2}$$"),
    st("3. Low-rank approximation and image compression: the best rank-k approximation keeps the k largest terms (Eckart-Young). A grey image of m x n pixels needs m n numbers; the rank-k form needs k(m+n+1).",
       r"$$A_k=\sum_{i=1}^{k}\sigma_iu_iv_i^T$$"),
    st("4. Noise reduction: noise spreads over many small singular values; drop the small sigma_i and rebuild the matrix to remove most of the noise while keeping the structure.",
       ""),
    st("5. Pseudo-inverse and least squares: A^+ = V Sigma^+ U^T inverts the non-zero sigma_i; x = A^+ b is the least-squares solution even when A^T A is singular.",
       r"$$x=A^+b=V\Sigma^+U^Tb$$"),
    st("6. Recommender systems: a user-item rating matrix R is approximated by a low-rank product of latent factors (truncated SVD); the product fills in the missing ratings.",
       r"$$R\approx U_k\Sigma_kV_k^T$$"),
    st("7. Latent semantic analysis: a term-document matrix is factorised by truncated SVD; each document becomes a short vector of latent topics, so similar meaning gives similar vectors even with different words.",
       ""),
    st("8. Rank and stability: rank(A) = number of non-zero sigma_i; the condition number kappa = sigma_max / sigma_min warns when a solution is unstable.",
       r"$$\operatorname{rank}(A)=\#\{\sigma_i>0\},\qquad \kappa=\frac{\sigma_{\max}}{\sigma_{\min}}$$"),
    st("9. Feature extraction for ML: the scores U Sigma are fewer, uncorrelated features, which cut overfitting and training time.",
       ""),
    st("10. Why SVD and not eigen decomposition for data: eigen decomposition needs a square matrix; SVD works for any m x n matrix, and sigma_i^2 are the eigenvalues of A^T A.",
       r"$$\sigma_i^2=\lambda_i(A^TA)$$"),
]

SVD_25_STEPS = [
    st("Plan: A = U Sigma V^T. V and the sigma_i come from A^T A; u_i = A v_i / sigma_i.",
       r"$$A=U\Sigma V^T,\qquad u_i=\frac{Av_i}{\sigma_i}$$"),
    st("Columns of A: c1 = (3,2,1), c2 = (1,2,3). Dot products give A^T A.",
       r"$$c_1\cdot c_1=9+4+1=14,\quad c_1\cdot c_2=3+4+3=10,\quad c_2\cdot c_2=1+4+9=14$$"),
    st("So A^T A is the matrix below.",
       r"$$A^TA=\begin{bmatrix}14&10\\10&14\end{bmatrix}$$"),
    st("Eigenvalues of A^T A: det(A^TA - lambda I) = (14 - lambda)^2 - 100 = 0.",
       r"$$(14-\lambda)^2=100\;\Rightarrow\;\lambda_1=24,\qquad \lambda_2=4$$"),
    st("Check: sum 24+4 = 28 = trace; product 96 = det = 196-100.",
       r"$$24+4=28,\qquad 24\cdot4=96$$"),
    st("Eigenvectors: for 24, (14-24)x+10y=0 gives x = y; for 4, 10x+10y=0 gives x = -y. Normalise.",
       r"$$v_1=\frac{1}{\sqrt2}\begin{bmatrix}1\\1\end{bmatrix}\approx\begin{bmatrix}0.7071\\0.7071\end{bmatrix},\qquad v_2=\frac{1}{\sqrt2}\begin{bmatrix}1\\-1\end{bmatrix}\approx\begin{bmatrix}0.7071\\-0.7071\end{bmatrix}$$"),
    st("Singular values: sigma_i = square root of the eigenvalues of A^T A.",
       r"$$\sigma_1=\sqrt{24}=2\sqrt6\approx4.899,\qquad \sigma_2=\sqrt4=2$$"),
    st("u1 = A v1 / sigma1. A(1,1) = (4,4,4).",
       r"$$u_1=\frac{1}{\sqrt{24}}\cdot\frac{1}{\sqrt2}\begin{bmatrix}4\\4\\4\end{bmatrix}=\frac{1}{\sqrt3}\begin{bmatrix}1\\1\\1\end{bmatrix}\approx\begin{bmatrix}0.5774\\0.5774\\0.5774\end{bmatrix}$$"),
    st("u2 = A v2 / sigma2. A(1,-1) = (2,0,-2).",
       r"$$u_2=\frac{1}{2}\cdot\frac{1}{\sqrt2}\begin{bmatrix}2\\0\\-2\end{bmatrix}=\frac{1}{\sqrt2}\begin{bmatrix}1\\0\\-1\end{bmatrix}\approx\begin{bmatrix}0.7071\\0\\-0.7071\end{bmatrix}$$"),
    st("Check u1 and u2 are unit and perpendicular: u1 . u2 = (1 + 0 - 1)/... = 0.",
       r"$$u_1\cdot u_2=\tfrac{1}{\sqrt3}\cdot\tfrac{1}{\sqrt2}(1+0-1)=0$$"),
    st("Assemble the thin SVD (A is 3 x 2, so Sigma is 2 x 2).",
       r"$$A=\begin{bmatrix}0.5774&0.7071\\0.5774&0\\0.5774&-0.7071\end{bmatrix}\begin{bmatrix}4.899&0\\0&2\end{bmatrix}\begin{bmatrix}0.7071&0.7071\\0.7071&-0.7071\end{bmatrix}$$"),
    st("Rebuild as a check: sigma1 u1 v1^T + sigma2 u2 v2^T gives A.",
       r"$$\sigma_1u_1v_1^T+\sigma_2u_2v_2^T=\begin{bmatrix}2&2\\2&2\\2&2\end{bmatrix}+\begin{bmatrix}1&-1\\0&0\\-1&1\end{bmatrix}=\begin{bmatrix}3&1\\2&2\\1&3\end{bmatrix}=A\ \checkmark$$"),
    st("Full U (3 x 3) would add u3 = (1,-2,1)/sqrt6, perpendicular to u1 and u2; not needed for the thin SVD.",
       ""),
    st("Applications of SVD in machine learning (14-mark part):", ""),
] + SVD_APPLICATIONS

SVD_25_SOLUTION = {
    "asks": "Key applications of SVD in machine learning (theory), and the SVD of A = [[3,1],[2,2],[1,3]] (numerical, first).",
    "terms": [
        {"t": "Singular value", "d": "sigma_i = sqrt(eigenvalue of A^T A), always >= 0."},
        {"t": "Thin SVD", "d": "A = U Sigma V^T with U (m x n), Sigma (n x n), V (n x n) for m > n."},
    ],
    "given": [r"$A=\begin{bmatrix}3&1\\2&2\\1&3\end{bmatrix}$ (3 x 2)"],
    "find": ["the SVD A = U Sigma V^T", "the key applications of SVD in ML"],
    "formulas": [
        {"name": "SVD", "latex": r"$$A=U\Sigma V^T$$", "where": "$U$ and $V$ orthonormal columns; $\\Sigma$ singular values on the diagonal"},
        {"name": "Left singular vector", "latex": r"$$u_i=\frac{Av_i}{\sigma_i}$$", "where": "$v_i$ eigenvector of $A^TA$"},
    ],
    "why": "SVD writes any matrix as a rotation, a stretch by the singular values, and another rotation. The stretches show how much information each direction carries, which is why SVD drives PCA, compression, noise reduction and recommendation.",
    "steps": SVD_25_STEPS,
    "answer": r"$\sigma_1=\sqrt{24}\approx4.899$, $\sigma_2=2$; $V=\frac{1}{\sqrt2}\begin{bmatrix}1&1\\1&-1\end{bmatrix}$; $U\approx\begin{bmatrix}0.5774&0.7071\\0.5774&0\\0.5774&-0.7071\end{bmatrix}$; $A=U\Sigma V^T$ checked. Applications: PCA, low-rank compression, noise reduction, pseudo-inverse / least squares, recommenders, LSA.",
    "checklist": [
        r"$A^TA=\begin{bmatrix}14&10\\10&14\end{bmatrix}$",
        r"eigenvalues 24 and 4; singular values $\sqrt{24}$ and 2",
        "V with unit, perpendicular eigenvectors",
        "u1 and u2 from u_i = A v_i / sigma_i",
        "A = U Sigma V^T shown",
        "application list: at least 6 named uses, each with one line of why",
    ],
    "assumptions": [
        "Thin SVD used; signs of a (u_i, v_i) pair may both flip (equally valid).",
        "u1 and u2 chosen with the signs shown; the full U adds u3 = (1,-2,1)/sqrt6.",
    ],
    "explain": [
        "Singular values are the stretch of A along each direction.",
        "Keeping only the large sigma_i keeps the main signal and drops noise.",
        "A^T A is always symmetric, so its eigenvectors are perpendicular and the square roots of its eigenvalues are the sigmas.",
    ],
    "examTip": "Write A^T A, then the eigen-pairs, then sigma, then V, then u_i, then A = U Sigma V^T. Slip: forget the square root (sigma = sqrt 24, not 24).",
    "figureHint": "Draw A as the product of three blocks: U (3 x 2), Sigma (2 x 2), V^T (2 x 2); or a unit circle mapped by A into an ellipse with semi-axes sqrt24 and 2.",
}

SVD_25_CHECK = [
    chk("A^T A: c1.c1", "3*3+2*2+1*1", 14, 1e-9),
    chk("A^T A: c1.c2", "3*1+2*2+1*3", 10, 1e-9),
    chk("sigma1", "sqrt(24)", 4.8989795, 1e-5),
    chk("sigma2", "sqrt(4)", 2, 1e-9),
    chk("v1 entry", "1/sqrt(2)", 0.7071068, 1e-5),
    chk("u1 entry", "1/sqrt(3)", 0.5773503, 1e-5),
    chk("u2 entry", "1/sqrt(2)", 0.7071068, 1e-5),
    chk("rebuild A(1,1)", "sqrt(24)*(1/sqrt(3))*(1/sqrt(2))+2*(1/sqrt(2))*(1/sqrt(2))", 3, 1e-9),
    chk("rebuild A(1,2)", "sqrt(24)*(1/sqrt(3))*(1/sqrt(2))-2*(1/sqrt(2))*(1/sqrt(2))", 1, 1e-9),
]

SVD_B_STEPS = [
    st("Plan: A = U Sigma V^T. Use B^T B for V and sigma; u_i = B v_i / sigma_i.",
       r"$$B=U\Sigma V^T,\qquad u_i=\frac{Bv_i}{\sigma_i}$$"),
    st("Columns of B: c1 = (2,1,0), c2 = (1,0,1). Dot products give B^T B.",
       r"$$c_1\cdot c_1=4+1=5,\quad c_1\cdot c_2=2,\quad c_2\cdot c_2=1+1=2$$"),
    st("So B^T B is the matrix below.",
       r"$$B^TB=\begin{bmatrix}5&2\\2&2\end{bmatrix}$$"),
    st("Eigenvalues: det(B^TB - lambda I) = (5-lambda)(2-lambda) - 4 = 0.",
       r"$$\lambda^2-7\lambda+6=0\;\Rightarrow\;(\lambda-6)(\lambda-1)=0\;\Rightarrow\;\lambda_1=6,\ \lambda_2=1$$"),
    st("Singular values.",
       r"$$\sigma_1=\sqrt6\approx2.4495,\qquad \sigma_2=\sqrt1=1$$"),
    st("v1 for lambda = 6: (5-6)x + 2y = 0, so y = x/2. Take (2,1) and normalise.",
       r"$$v_1=\frac{1}{\sqrt5}\begin{bmatrix}2\\1\end{bmatrix}\approx\begin{bmatrix}0.8944\\0.4472\end{bmatrix}$$"),
    st("v2 for lambda = 1: 4x + 2y = 0, so y = -2x. Take (1,-2) and normalise.",
       r"$$v_2=\frac{1}{\sqrt5}\begin{bmatrix}1\\-2\end{bmatrix}\approx\begin{bmatrix}0.4472\\-0.8944\end{bmatrix}$$"),
    st("Check v1 . v2 = (2 - 2)/5 = 0.",
       r"$$v_1\cdot v_2=\tfrac{1}{5}(2-2)=0$$"),
    st("u1 = B v1 / sigma1. B(2,1) = (5,2,1).",
       r"$$u_1=\frac{1}{\sqrt{6}}\cdot\frac{1}{\sqrt5}\begin{bmatrix}5\\2\\1\end{bmatrix}=\frac{1}{\sqrt{30}}\begin{bmatrix}5\\2\\1\end{bmatrix}\approx\begin{bmatrix}0.9129\\0.3651\\0.1826\end{bmatrix}$$"),
    st("u2 = B v2 / sigma2. B(1,-2) = (0,1,-2).",
       r"$$u_2=\frac{1}{\sqrt5}\begin{bmatrix}0\\1\\-2\end{bmatrix}\approx\begin{bmatrix}0\\0.4472\\-0.8944\end{bmatrix}$$"),
    st("Check u1 . u2 = (0 + 2 - 2)/... = 0.",
       r"$$u_1\cdot u_2=\tfrac{1}{\sqrt{30}\sqrt5}(0+2-2)=0$$"),
    st("Assemble the thin SVD (B is 3 x 2, Sigma is 2 x 2).",
       r"$$B=\begin{bmatrix}0.9129&0\\0.3651&0.4472\\0.1826&-0.8944\end{bmatrix}\begin{bmatrix}2.4495&0\\0&1\end{bmatrix}\begin{bmatrix}0.8944&0.4472\\0.4472&-0.8944\end{bmatrix}$$"),
    st("Rebuild as a check: sigma1 u1 v1^T + sigma2 u2 v2^T gives B.",
       r"$$\begin{bmatrix}2&1\\0.8&0.4\\0.4&0.2\end{bmatrix}+\begin{bmatrix}0&0\\0.2&-0.4\\-0.4&0.8\end{bmatrix}=\begin{bmatrix}2&1\\1&0\\0&1\end{bmatrix}=B\ \checkmark$$"),
    st("Full U (3 x 3) adds u3 = (-1,2,1)/sqrt6, perpendicular to u1 and u2; not needed for the thin SVD.",
       ""),
    st("Applications of SVD in data science (14-mark part):", ""),
] + SVD_APPLICATIONS

SVD_B_SOLUTION = {
    "asks": "Construct the SVD of B = [[2,1],[1,0],[0,1]] (numerical, first), then discuss the applications of SVD in data science.",
    "terms": [
        {"t": "Singular value", "d": "sigma_i = sqrt(eigenvalue of B^T B)."},
        {"t": "Thin SVD", "d": "B = U Sigma V^T with U (3 x 2), Sigma (2 x 2), V (2 x 2)."},
    ],
    "given": [r"$B=\begin{bmatrix}2&1\\1&0\\0&1\end{bmatrix}$ (3 x 2)"],
    "find": ["the SVD B = U Sigma V^T", "applications of SVD in data science"],
    "formulas": [
        {"name": "SVD", "latex": r"$$B=U\Sigma V^T$$", "where": "$U$, $V$ orthonormal; $\\Sigma$ singular values"},
        {"name": "Left singular vector", "latex": r"$$u_i=\frac{Bv_i}{\sigma_i}$$", "where": "$v_i$ eigenvector of $B^TB$"},
    ],
    "why": "B^T B is symmetric, so its eigenvectors are perpendicular and give V. Each u_i = B v_i / sigma_i is then forced to be unit length and perpendicular to the others, which gives U.",
    "steps": SVD_B_STEPS,
    "answer": r"$\sigma_1=\sqrt6\approx2.4495$, $\sigma_2=1$; $V=\frac{1}{\sqrt5}\begin{bmatrix}2&1\\1&-2\end{bmatrix}$ (columns $v_1$, $v_2$); $U\approx\begin{bmatrix}0.9129&0\\0.3651&0.4472\\0.1826&-0.8944\end{bmatrix}$; $B=U\Sigma V^T$ checked. Applications: PCA, low-rank compression, noise reduction, pseudo-inverse, recommenders, LSA.",
    "checklist": [
        r"$B^TB=\begin{bmatrix}5&2\\2&2\end{bmatrix}$",
        r"eigenvalues 6 and 1; $\sigma=\sqrt6$ and 1",
        "V unit and perpendicular",
        "u1, u2 from B v_i / sigma_i",
        "B = U Sigma V^T shown",
        "applications list: at least 6 named uses with a reason each",
    ],
    "assumptions": [
        "Thin SVD; the sign of a (u_i, v_i) pair may flip together (equally valid).",
        "Opposite-sign choice, also correct: v1 = (-0.8944, -0.4472), u1 = (-0.9129, -0.3651, -0.1826).",
    ],
    "explain": [
        "Singular values measure how strongly B stretches each direction.",
        "Small singular values are where noise lives; dropping them compresses or cleans the data.",
    ],
    "examTip": "Do the 2 x 2 eigen step with B^T B, never B B^T (B B^T is 3 x 3). Slip: sigma = sqrt6, not 6.",
    "figureHint": "Draw B = (3 x 2 U) (2 x 2 Sigma) (2 x 2 V^T) as three blocks; or a circle mapped to an ellipse with semi-axes sqrt6 and 1.",
}

SVD_B_CHECK = [
    chk("B^T B: c1.c1", "2*2+1*1+0*0", 5, 1e-9),
    chk("B^T B: c1.c2", "2*1+1*0+0*1", 2, 1e-9),
    chk("B^T B: c2.c2", "1*1+0*0+1*1", 2, 1e-9),
    chk("sigma1", "sqrt(6)", 2.4494897, 1e-5),
    chk("v1 entry", "2/sqrt(5)", 0.8944272, 1e-5),
    chk("u1 entry", "5/sqrt(30)", 0.9128709, 1e-5),
    chk("u1 third entry", "1/sqrt(30)", 0.1825742, 1e-5),
    chk("u1 . u2", "(5*0+2*1+1*(-2))/(sqrt(30)*sqrt(5))", 0, 1e-9),
    chk("rebuild B(1,1)", "sqrt(6)*(5/sqrt(30))*(2/sqrt(5))+1*(0/sqrt(5))*(1/sqrt(5))", 2, 1e-9),
]

# ---------------------------------------------------------------- assemble pyq-solutions
def e_numerical(topic, repeat, solution, check, kind="numerical"):
    return {"topic": topic, "kind": kind, "repeat": repeat, "solution": solution, "check": check}


ls25 = copy.deepcopy(LS_25_SOLUTION)
ls23 = copy.deepcopy(LS_25_SOLUTION)
ls23["asks"] = "Same question and data as Q1(a) 2025: least-squares solution of Ax = b, with the principle of projection discussed in brief."
ls23["examTip"] = "Same answer as 2025 Q1(a). Keep the last step (the principle in two lines): the question asks to discuss it."

ls22 = copy.deepcopy(LS_22_SOLUTION)
ls_m26_3 = copy.deepcopy(LS_22_SOLUTION)
ls_m26_3["asks"] = "MST Q3: least-squares solution of Ax = b with the data of 22-1a; same working as 22-1a."
ls_m26_3["examTip"] = "The data is the same as 22-1a. Write the normal equations first, then the 2 x 2 solve, then e."

PYQ = {
    "25-1a": e_numerical("u1-t1",
                         rep("none", None, "first/newest appearance; repeats point here"),
                         ls25, LS_25_CHECK, kind="mixed"),
    "23-1a": e_numerical("u1-t1",
                         rep("exact", "25-1a", "Same matrix and b as Q1(a) 2025; same answer", tier="identical"),
                         ls23, LS_25_CHECK, kind="mixed"),
    "22-1a": e_numerical("u1-t1",
                         rep("concept", "25-1a", "Same method as Q1(a) 2025, different A and b", tier="different"),
                         ls22, LS_22_CHECK),
    "m26-3": e_numerical("u1-t1",
                         rep("concept", "25-1a", "Same data as 22-1a; same answer as 22-1a", tier="different"),
                         ls_m26_3, LS_22_CHECK),
    "24-1b": e_numerical("u1-t1",
                         rep("concept", "25-1a", "Same method as Q1(a) 2025, different A and b", tier="different"),
                         LS_24_SOLUTION, LS_24_CHECK, kind="mixed"),
    "23-1b": e_numerical("u1-t1",
                         rep("none", None, "first/newest appearance; repeats point here"),
                         PROJ_SOLUTION, PROJ_CHECK, kind="mixed"),
    "22-1b": e_numerical("u1-t2",
                         rep("none", None, "first/newest appearance; repeats point here"),
                         EIG_22_SOLUTION, EIG_22_CHECK, kind="mixed"),
    "m26-1": e_numerical("u1-t2",
                         rep("concept", "22-1b", "Same method as 22-1b, different matrix", tier="different"),
                         EIG_M26_SOLUTION, EIG_M26_CHECK),
    "25-1b": e_numerical("u1-t3",
                         rep("none", None, "first/newest appearance; repeats point here"),
                         SVD_25_SOLUTION, SVD_25_CHECK, kind="mixed"),
    "24-1a": e_numerical("u1-t3",
                         rep("concept", "25-1b", "Same SVD method and same application list as 25-1b, different matrix", tier="different"),
                         SVD_B_SOLUTION, SVD_B_CHECK, kind="mixed"),
}

dump("pyq-solutions.json", PYQ)

# ---------------------------------------------------------------- unit.json
UNIT = {
    "id": "u1",
    "no": 1,
    "title": "Linear algebra for data science",
    "syllabus": "Sir's board line: Unit I matrix rank, null space, Ax = b, eigenvalue decomposition, SVD. Printed topics (from the pack's topic list): least-squares solution of Ax = b, projection onto a subspace, eigen decomposition, rank and null space, singular value decomposition.",
    "blurb": "Least squares when Ax = b has no exact solution, eigen decomposition of square matrices, and the SVD that works for any matrix.",
    "weight": "One of five end-semester questions: 14 of 70 marks, part (a) OR part (b). MST: 10 marks, attempt any two of three.",
    "topicOrder": ["u1-t1", "u1-t2", "u1-t3"],
    "numericalTypes": [
        {"id": "N1", "name": "Least squares Ax = b", "formula": r"$A^TAx=A^Tb$",
         "asked": ["25-1a", "23-1a", "22-1a", "m26-3", "24-1b"],
         "how": "Dot products for A^T A and A^T b, solve the 2 x 2 system, e = b - Ax, ||e||^2, check A^T e = 0."},
        {"id": "N2", "name": "Projection onto a span", "formula": r"$c_i=\frac{X\cdot v_i}{v_i\cdot v_i}$",
         "asked": ["23-1b"],
         "how": "Check v1 . v2 = 0 first, then coefficients, p = sum c_i v_i, e = X - p, check e . v_i = 0."},
        {"id": "N3", "name": "Eigen decomposition 2 x 2", "formula": r"$\det(A-\lambda I)=0$, $A=PDP^{-1}$",
         "asked": ["22-1b", "m26-1"],
         "how": "Characteristic equation, two eigenvalues, two eigenvectors (check A v = lambda v), P, D, P^-1, check PDP^-1 = A."},
        {"id": "N4", "name": "SVD of a 3 x 2 matrix", "formula": r"$A=U\Sigma V^T$, $u_i=Av_i/\sigma_i$",
         "asked": ["25-1b", "24-1a"],
         "how": "A^T A, its eigen-pairs, sigma = sqrt(eigenvalues), V, u_i = A v_i / sigma_i, rebuild A, then the applications list."},
    ],
    "revision": {
        "formulas": [
            {"name": "Normal equations", "latex": r"$$A^TAx=A^Tb$$",
             "symbols": "A^T transpose; x least-squares solution; e = b - Ax residual"},
            {"name": "Projection coefficient", "latex": r"$$c_i=\frac{X\cdot v_i}{v_i\cdot v_i}$$",
             "symbols": "valid for orthogonal v_i; p = sum c_i v_i"},
            {"name": "Eigen equation", "latex": r"$$\det(A-\lambda I)=0,\qquad A=PDP^{-1}$$",
             "symbols": "lambda eigenvalue; P eigenvectors as columns; D diagonal eigenvalues"},
            {"name": "SVD", "latex": r"$$A=U\Sigma V^T,\qquad u_i=\frac{Av_i}{\sigma_i},\qquad \sigma_i=\sqrt{\lambda_i(A^TA)}$$",
             "symbols": "U, V orthonormal; Sigma singular values; v_i eigenvectors of A^T A"},
        ],
        "definitions": [
            {"term": "Least-squares solution", "def": "The x that minimises ||Ax - b||^2; it makes Ax the projection of b onto the column space of A."},
            {"term": "Eigenvector", "def": "A nonzero v with A v = lambda v; A only stretches or shrinks it by lambda."},
            {"term": "Singular value", "def": "sigma_i = sqrt of an eigenvalue of A^T A; the stretch of A along the i-th direction."},
        ],
        "mustDraw": [
            {"title": "Least squares as a projection", "hint": "plane = column space through 0; b off the plane; Ax the foot; e the perpendicular drop"},
            {"title": "Eigen-lines", "hint": "two lines through 0 along the eigenvectors; mark the stretch factor on each"},
        ],
        "twoMarkers": [
            {"q": "Write the normal equations.", "a": "A^T A x = A^T b."},
            {"q": "Why is e perpendicular to the columns of A?", "a": "The least-squares choice makes A^T e = 0, so e dot each column is zero."},
            {"q": "What is sigma_i?", "a": "The square root of the i-th eigenvalue of A^T A."},
        ],
        "sevenMarkers": [
            {"title": "Least squares (7 marks)",
             "steps": ["objective ||Ax - b||^2, gradient = 0", "normal equations A^T A x = A^T b", "A^T A and A^T b by dot products", "solve the 2 x 2 system (Cramer)", "e = b - Ax and ||e||^2", "check A^T e = 0; state the principle"],
             "keywords": ["normal equations", "projection", "residual", "perpendicular"]},
            {"title": "SVD (7 marks)",
             "steps": ["A^T A", "eigenvalues, then sigma = sqrt", "eigenvectors v_i (V)", "u_i = A v_i / sigma_i", "A = U Sigma V^T", "rebuild check", "applications list"],
             "keywords": ["singular value", "V", "thin SVD", "PCA", "low rank"]},
        ],
        "checklist": [
            "Write the normal equations before any numbers",
            "Show the dot products that build A^T A and A^T b",
            "Check every eigenvector with A v = lambda v",
            "Check A = P D P^-1 or A = U Sigma V^T by rebuilding",
            "Keep fractions until the end; give decimals to 4 places",
        ],
    },
    "map": [
        {"h": "★★ Least squares Ax = b (inconsistent system): 5 questions, 3 data sets",
         "sub": ["25-1a = 23-1a (identical), 22-1a = m26-3 (same data), 24-1b (own data)",
                 "normal equations, x, e, ||e||^2, A^T e = 0, principle"]},
        {"h": "★★ Eigen decomposition of a 2 x 2 matrix: 2 questions",
         "sub": ["22-1b (A = [[8,7],[2,3]]) and m26-1 (A = [[2,3],[2,1]])",
                 "characteristic equation, two eigenvectors, P, D, P^-1, check, geometry"]},
        {"h": "★★ SVD: 2 questions, applications list at 14 marks",
         "sub": ["25-1b (A 3 x 2) and 24-1a (B 3 x 2, same method)",
                 "A^T A, eigen-pairs, sigma, V, u_i = A v_i / sigma_i, rebuild, applications"]},
        {"h": "Projection onto the span of two orthogonal vectors: 1 question",
         "sub": ["23-1b: v1 . v2 = 0 first, coefficients, projection, error, why it matters in data science"]},
    ],
}
dump("unit.json", UNIT)

# ---------------------------------------------------------------- topic files
TOPIC_LS = {
    "id": "u1-t1",
    "unit": "u1",
    "order": 1,
    "title": "Least squares and projection",
    "priority": "high",
    "intro": {
        "what": "When Ax = b has no exact solution, least squares finds the x that makes Ax as close to b as possible.",
        "why": "Most data problems have more equations than unknowns, so an exact fit does not exist.",
        "learn": [
            "write the normal equations A^T A x = A^T b",
            "solve a 2 x 2 system by Cramer's rule",
            "check that the error e is perpendicular to the columns of A",
        ],
    },
    "beginner": [
        {"h": "Why there is no exact answer",
         "body": ["Three equations in two unknowns usually have no common solution. Least squares picks the x that makes the error e = b - Ax as small as possible."]},
        {"h": "The normal equations",
         "body": ["Minimise ||Ax - b||^2. Set the gradient 2A^T(Ax - b) to zero. You get A^T A x = A^T b, a small square system."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "The least-squares solution x minimises ||Ax - b||^2. The normal equations A^T A x = A^T b give x. Ax is the projection of b onto the column space of A, and e = b - Ax is perpendicular to every column.",
        "book": "Normal equations A^T A x = A^T b; error e = b - Ax; A^T e = 0.",
        "simple": "Get the closest possible answer when no exact answer exists.",
        "real": "Fitting the best straight line through scattered measurements.",
    },
    "exam": {
        "two": "State A^T A x = A^T b and that e = b - Ax is perpendicular to the columns (A^T e = 0).",
        "three": "Formula, A^T A and A^T b from dot products, then the 2 x 2 system.",
        "seven": "Full procedure: objective, gradient, normal equations, A^T A and A^T b, Cramer solve, Ax, e, ||e||^2, A^T e = 0, principle in two lines.",
        "mistakes": [
            "wrong sign in A^T b (take the signs of b with each column)",
            "using A A^T instead of A^T A",
            "stopping before e and ||e||^2",
            "forgetting to say the principle when the question asks to discuss it",
        ],
    },
    "recall": {
        "short": [
            {"id": "u1-t1-s1", "marks": 2,
             "q": "Why solve Ax = b by least squares when it is inconsistent?",
             "a": "No x makes Ax exactly equal to b, so we minimise ||Ax - b||^2 instead."},
            {"id": "u1-t1-s2", "marks": 2,
             "q": "Write the normal equations.",
             "a": "A^T A x = A^T b."},
            {"id": "u1-t1-s3", "marks": 3,
             "q": "What is the error vector, and why is it perpendicular to the columns of A?",
             "a": "e = b - Ax. The least-squares choice makes A^T e = 0, so e is perpendicular to each column; Ax is the projection of b onto the column space."},
        ],
        "mcq": [
            {"id": "u1-t1-m1", "marks": 1,
             "q": "The condition A^T e = 0 means e is",
             "options": ["parallel to b", "perpendicular to the columns of A", "zero always", "equal to Ax"],
             "answer": 1,
             "why": [
                 "Parallel to b is not implied.",
                 "Correct: A^T e = 0 says e is perpendicular to every column.",
                 "e is zero only for an exact solution.",
                 "Ax is the projection, not the error.",
             ]},
            {"id": "u1-t1-m2", "marks": 1,
             "q": "The normal equations for a 3 x 2 matrix A form a system of size",
             "options": ["3 x 3", "2 x 2", "3 x 2", "2 x 3"],
             "answer": 1,
             "why": [
                 "3 x 3 would be A A^T, not A^T A.",
                 "Correct: A^T A is (2 x 3)(3 x 2) = 2 x 2.",
                 "3 x 2 is the shape of A.",
                 "2 x 3 is the shape of A^T.",
             ]},
            {"id": "u1-t1-m3", "marks": 1,
             "q": "The least-squares solution is unique when",
             "options": ["A has more rows than columns", "the columns of A are independent, so A^T A is invertible", "b = 0", "A is square"],
             "answer": 1,
             "why": [
                 "More rows alone does not make the columns independent.",
                 "Correct: independent columns give an invertible A^T A.",
                 "b = 0 does not affect uniqueness.",
                 "A square A can still have dependent columns.",
             ]},
        ],
    },
    "summary": {
        "takeaways": [
            "Least squares minimises ||Ax - b||^2.",
            "The normal equations are A^T A x = A^T b.",
            "Ax is the projection of b onto the column space of A.",
            "The error e = b - Ax is perpendicular to every column: A^T e = 0.",
            "Show A^T A, A^T b, the 2 x 2 solve, e and ||e||^2 in that order.",
        ],
        "oneMinute": "Least squares answers an inconsistent system by picking the closest possible Ax. Form A^T A and A^T b, solve the small system, and check that the error is perpendicular to the columns.",
    },
}
dump("topic-1.json", TOPIC_LS)

TOPIC_EIG = {
    "id": "u1-t2",
    "unit": "u1",
    "order": 2,
    "title": "Eigenvalues, eigenvectors and eigen decomposition",
    "priority": "high",
    "intro": {
        "what": "An eigenvector is a direction that a square matrix only stretches; the eigenvalue is the stretch factor.",
        "why": "Eigen decomposition A = P D P^-1 shows what a matrix does in its own directions, and it is the base of PCA and the SVD.",
        "learn": [
            "solve det(A - lambda I) = 0",
            "find each eigenvector from (A - lambda I) v = 0",
            "build P, D, P^-1 and check A = P D P^-1",
        ],
    },
    "beginner": [
        {"h": "Characteristic equation",
         "body": ["For a 2 x 2 matrix, det(A - lambda I) = 0 is a quadratic in lambda. Its roots are the eigenvalues. Check: their sum is the trace and their product is the determinant."]},
        {"h": "Eigenvectors and P D P^-1",
         "body": ["Solve (A - lambda I) v = 0 for each lambda. Put the eigenvectors as columns of P and the eigenvalues on the diagonal of D. Then A = P D P^-1."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "For a square matrix A, an eigenvector v and eigenvalue lambda satisfy A v = lambda v with v nonzero. If A has independent eigenvectors, A = P D P^-1 with P the eigenvectors as columns and D diagonal.",
        "book": "Characteristic equation det(A - lambda I) = 0; A = P D P^-1; trace = sum of eigenvalues, det = product.",
        "simple": "The directions a matrix only stretches, and by how much.",
        "real": "The main axes of a stretched rubber sheet.",
    },
    "exam": {
        "two": "State det(A - lambda I) = 0 and A v = lambda v, and give one geometric sentence.",
        "three": "Characteristic equation, both eigenvalues, one eigenvector with its check.",
        "seven": "Characteristic equation, both eigenvalues, both eigenvectors with checks, P, D, P^-1, check A = P D P^-1, geometry.",
        "mistakes": [
            "sign slip in (a - lambda)(d - lambda) - bc",
            "not checking the eigenvector with A v = lambda v",
            "P^-1 without the 1/det factor, or swapped entries",
            "skipping the trace and determinant check",
        ],
    },
    "recall": {
        "short": [
            {"id": "u1-t2-s1", "marks": 2,
             "q": "Define an eigenvector and eigenvalue.",
             "a": "A v = lambda v with v nonzero; v is an eigenvector and lambda its eigenvalue."},
            {"id": "u1-t2-s2", "marks": 2,
             "q": "What do the eigenvalues of a 2 x 2 matrix sum to and multiply to?",
             "a": "Sum = trace, product = determinant."},
            {"id": "u1-t2-s3", "marks": 3,
             "q": "Why does A = P D P^-1 need independent eigenvectors?",
             "a": "P must be invertible to form P^-1, so its columns (the eigenvectors) must be independent."},
        ],
        "mcq": [
            {"id": "u1-t2-m1", "marks": 1,
             "q": "For A = [[2,0],[0,5]] the eigenvalues are",
             "options": ["2 and 5", "2 and 0", "7 and 0", "1 and 10"],
             "answer": 0,
             "why": [
                 "Correct: a diagonal matrix has its diagonal entries as eigenvalues.",
                 "0 is not an eigenvalue here.",
                 "Sum is not an eigenvalue.",
                 "Not the diagonal entries.",
             ]},
            {"id": "u1-t2-m2", "marks": 1,
             "q": "The eigenvalues of a matrix with trace 3 and determinant -4 are",
             "options": ["3 and -4", "4 and -1", "1 and -4", "2 and -2"],
             "answer": 1,
             "why": [
                 "The trace is the sum, not the entry.",
                 "Correct: 4 + (-1) = 3 and 4 x (-1) = -4.",
                 "1 + (-4) = -3, not 3.",
                 "2 + (-2) = 0, not 3.",
             ]},
            {"id": "u1-t2-m3", "marks": 1,
             "q": "A v = lambda v with lambda = 10 means A",
             "options": ["rotates v", "stretches v by 10", "sends v to zero", "shifts v by 10"],
             "answer": 1,
             "why": [
                 "Rotation would change the direction.",
                 "Correct: the direction stays and the length is multiplied by 10.",
                 "Only a zero eigenvalue sends v to zero.",
                 "Eigenvalues scale, they do not shift.",
             ]},
        ],
    },
    "summary": {
        "takeaways": [
            "An eigenvector keeps its direction under A; the eigenvalue is the stretch.",
            "Solve det(A - lambda I) = 0 for the eigenvalues.",
            "Sum of eigenvalues = trace; product = determinant (a check).",
            "A = P D P^-1 with eigenvectors in P and eigenvalues in D.",
            "Always check A = P D P^-1 by multiplying back.",
        ],
        "oneMinute": "Eigen decomposition finds the directions a square matrix only stretches. Solve the characteristic equation, find each eigenvector, build P and D, and multiply back to check.",
    },
}
dump("topic-2.json", TOPIC_EIG)

TOPIC_SVD = {
    "id": "u1-t3",
    "unit": "u1",
    "order": 3,
    "title": "Singular value decomposition (SVD)",
    "priority": "high",
    "intro": {
        "what": "SVD writes any m x n matrix as A = U Sigma V^T: a rotation, a stretch by the singular values, and another rotation.",
        "why": "Eigen decomposition needs a square matrix; SVD works for any matrix and drives PCA, compression, recommenders and least squares.",
        "learn": [
            "build V and sigma from A^T A",
            "get u_i = A v_i / sigma_i and assemble A = U Sigma V^T",
            "name at least six applications with one reason each",
        ],
    },
    "beginner": [
        {"h": "Where the numbers come from",
         "body": ["Eigenvalues of A^T A are sigma_i^2. Its eigenvectors are the columns of V. Then u_i = A v_i / sigma_i."]},
        {"h": "What the singular values mean",
         "body": ["sigma_1 >= sigma_2 >= ... are the strengths of the directions. Keep the big ones and drop the small ones to compress or to remove noise."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "SVD: A = U Sigma V^T with U and V orthonormal and Sigma diagonal with non-negative singular values sigma_i = sqrt(eigenvalues of A^T A), sorted from largest to smallest.",
        "book": "A = U Sigma V^T; u_i = A v_i / sigma_i; A_k = sum of the first k terms gives the best rank-k approximation.",
        "simple": "Any matrix is a turn, a stretch and another turn.",
        "real": "Keeping the strongest notes of a song and dropping the faint ones.",
    },
    "exam": {
        "two": "State A = U Sigma V^T and sigma_i = sqrt(eigenvalue of A^T A).",
        "three": "A^T A, its eigenvalues, sigma, V, and one check.",
        "seven": "A^T A, eigen-pairs, sigma, V, u_i = A v_i / sigma_i, A = U Sigma V^T, rebuild check, then applications.",
        "mistakes": [
            "forgetting the square root (sigma = sqrt of eigenvalue)",
            "using B B^T instead of B^T B for V",
            "wrong thin shape (for 3 x 2, Sigma is 2 x 2)",
            "listing applications with no reason",
        ],
    },
    "recall": {
        "short": [
            {"id": "u1-t3-s1", "marks": 2,
             "q": "What are singular values?",
             "a": "sigma_i = sqrt of the eigenvalues of A^T A; they are non-negative and sorted largest first."},
            {"id": "u1-t3-s2", "marks": 2,
             "q": "Give the shape of Sigma in the thin SVD of a 3 x 2 matrix.",
             "a": "2 x 2 diagonal."},
            {"id": "u1-t3-s3", "marks": 3,
             "q": "Name three applications of SVD in data science.",
             "a": "PCA (directions of variance), low-rank compression and noise reduction, recommender systems (latent factors); also pseudo-inverse and LSA."},
        ],
        "mcq": [
            {"id": "u1-t3-m1", "marks": 1,
             "q": "The singular values of A are the square roots of the eigenvalues of",
             "options": ["A", "A^T A", "A + A^T", "the identity"],
             "answer": 1,
             "why": [
                 "A is not symmetric in general, so its eigenvalues are not the sigmas.",
                 "Correct: sigma_i^2 are the eigenvalues of A^T A.",
                 "A + A^T is a different matrix.",
                 "The identity has eigenvalue 1 only.",
             ]},
            {"id": "u1-t3-m2", "marks": 1,
             "q": "For a 3 x 2 matrix, the thin SVD has U of size",
             "options": ["3 x 3", "3 x 2", "2 x 2", "2 x 3"],
             "answer": 1,
             "why": [
                 "3 x 3 is the full U, not the thin one.",
                 "Correct: thin U is m x n = 3 x 2.",
                 "2 x 2 is Sigma and V.",
                 "2 x 3 is not a valid U shape here.",
             ]},
            {"id": "u1-t3-m3", "marks": 1,
             "q": "Which application uses the best rank-k approximation of a matrix?",
             "options": ["image compression", "computing a determinant", "finding a limit", "sorting data"],
             "answer": 0,
             "why": [
                 "Correct: keep the k largest singular terms and store less.",
                 "A determinant is not a rank-k approximation.",
                 "Limits are not an SVD application.",
                 "Sorting is not done by SVD.",
             ]},
        ],
    },
    "summary": {
        "takeaways": [
            "SVD: A = U Sigma V^T for any matrix, not only square ones.",
            "sigma_i = sqrt(eigenvalues of A^T A); V from the eigenvectors of A^T A.",
            "u_i = A v_i / sigma_i; check A = U Sigma V^T by rebuilding.",
            "Keeping the largest sigma_i gives the best low-rank approximation.",
            "Applications: PCA, compression, noise reduction, recommenders, pseudo-inverse, LSA.",
        ],
        "oneMinute": "SVD factors any matrix into rotation, stretch and rotation. Build it from A^T A: eigenvalues give sigma, eigenvectors give V, and u_i = A v_i / sigma_i. Keep the big sigmas for compression, PCA and noise reduction.",
    },
}
dump("topic-3.json", TOPIC_SVD)
