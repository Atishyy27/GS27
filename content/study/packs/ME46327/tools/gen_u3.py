"""Writes the Unit 3 (Optimisation) solution files for ME46327.

Outputs (in packs/ME46327/units/u3/):
  pyq-solutions.json   7 entries: 25-3a (head), 23-3a, 22-3a, 24-3a, 24-3b, 22-3b, m26b-2
  unit.json
  topic-1.json         u3-t1 classical optimisation and Lagrange multipliers
  topic-2.json         u3-t2 steepest descent and gradient descent

Run:  python packs/ME46327/tools/gen_u3.py
Every number here was checked against ref-answers.json with exact fractions.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
OUT = os.path.join(PACK, "units", "u3")
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- 25-3a head (steepest descent, 2 variables)
STEEP_25 = {
    "topic": "u3-t2",
    "kind": "numerical",
    "repeat": {
        "type": "none",
        "of": None,
        "note": "first/newest appearance; repeats point here (23-3a is the same data, 22-3a and m26b-2 use the same method)",
    },
    "solution": {
        "asks": r"Minimise $f(x_1,x_2)=x_1-x_2+2x_1^2+2x_1x_2+x_2^2$ from $X_1=(0,0)$ by Cauchy's steepest descent with exact line search. Do the iterations, then solve $\nabla f=0$ for the minimum.",
        "terms": [
            {"t": "Steepest descent", "d": r"Move along $S=-g$, the direction of fastest decrease of $f$."},
            {"t": "Exact step $\lambda^*$", "d": r"The step that makes $f(X+\lambda S)$ smallest, found from $\frac{df}{d\lambda}=0$."},
            {"t": "Optimality test", "d": r"Stop when the gradient $g=\nabla f=0$."},
        ],
        "given": [
            r"$f=x_1-x_2+2x_1^2+2x_1x_2+x_2^2$",
            r"$X_1=(0,0)$",
        ],
        "find": [
            r"$X^*$ and $f(X^*)$ (the minimum)",
        ],
        "formulas": [
            {
                "name": "Gradient",
                "latex": r"$$\nabla f=\left(\frac{\partial f}{\partial x_1},\frac{\partial f}{\partial x_2}\right)=(1+4x_1+2x_2,\ -1+2x_1+2x_2)$$",
                "where": r"$g=\nabla f$ at the current point; $\partial f/\partial x_i$ = partial derivative",
            },
            {
                "name": "Exact step for a quadratic",
                "latex": r"$$\lambda^*=\frac{g^Tg}{g^TQg}$$",
                "where": r"$Q=\begin{pmatrix}4&2\\2&2\end{pmatrix}$ = Hessian (constant); $g$ = gradient at $X_i$",
            },
            {
                "name": "Update",
                "latex": r"$$X_{i+1}=X_i+\lambda_i^*S_i,\qquad S_i=-g_i$$",
                "where": r"$X_i$ current point; $S_i$ search direction",
            },
        ],
        "why": r"Going downhill along $-g$ gives the biggest drop per unit distance. Along that line $f$ is a one-variable function of $\lambda$, so $df/d\lambda=0$ gives the best step. Because $f$ is quadratic, the exact step simplifies to $g^Tg/g^TQg$.",
        "steps": [
            {"say": "Gradient of $f$.", "latex": r"$$\nabla f=(1+4x_1+2x_2,\ -1+2x_1+2x_2)$$"},
            {"say": "Iteration 1: $X_1=(0,0)$. Gradient and direction.", "latex": r"$$g_1=(1,\,-1),\qquad S_1=-g_1=(-1,\,1)$$"},
            {"say": "Along the line $X_1+\\lambda S_1=(-\\lambda,\\lambda)$, put into $f$.", "latex": r"$$f(\lambda)=-\lambda-\lambda+2\lambda^2+2(-\lambda)(\lambda)+\lambda^2=\lambda^2-2\lambda$$"},
            {"say": "Set $df/d\\lambda=0$.", "latex": r"$$\frac{df}{d\lambda}=2\lambda-2=0\ \Rightarrow\ \lambda_1^*=1$$"},
            {"say": "Next point and its value.", "latex": r"$$X_2=(0,0)+1\cdot(-1,1)=(-1,\,1),\qquad f(X_2)=-1-1+2+(-2)+1=-1$$"},
            {"say": "Test: $g_2=(1-4+2,\ -1-2+2)=(-1,-1)\\neq 0$, so continue.", "latex": ""},
            {"say": "Iteration 2: $S_2=(1,1)$, $g_2^Tg_2=2$, $Qg_2=(-6,-4)$, $g_2^TQg_2=6+4=10$.", "latex": r"$$\lambda_2^*=\frac{2}{10}=0.2$$"},
            {"say": "Next point and its value.", "latex": r"$$X_3=(-1,1)+0.2(1,1)=(-0.8,\,1.2),\qquad f(X_3)=-1.2$$"},
            {"say": "Iteration 3: $g_3=(0.2,-0.2)$, $S_3=(-0.2,0.2)$, $g_3^Tg_3=0.08$, $Qg_3=(0.4,0)$, $g_3^TQg_3=0.08$.", "latex": r"$$\lambda_3^*=\frac{0.08}{0.08}=1$$"},
            {"say": "Next point and its value.", "latex": r"$$X_4=(-0.8,1.2)+1(-0.2,0.2)=(-1,\,1.4),\qquad f(X_4)=-1.24$$"},
            {"say": "Iteration 4: $g_4=(-0.2,-0.2)$, $S_4=(0.2,0.2)$, $g_4^Tg_4=0.08$, $Qg_4=(-1.2,-0.8)$, $g_4^TQg_4=0.4$.", "latex": r"$$\lambda_4^*=\frac{0.08}{0.4}=0.2$$"},
            {"say": "Next point and its value.", "latex": r"$$X_5=(-1,1.4)+0.2(0.2,0.2)=(-0.96,\,1.44),\qquad f(X_5)=-1.248$$"},
            {"say": "Table of the iterations (values rounded).", "latex": r"$$\begin{array}{c|c|c|c|c|c|c} i & X_i & g_i & S_i & \lambda^* & X_{i+1} & f(X_{i+1}) \\ \hline 1 & (0,0) & (1,-1) & (-1,1) & 1 & (-1,1) & -1 \\ 2 & (-1,1) & (-1,-1) & (1,1) & 0.2 & (-0.8,1.2) & -1.2 \\ 3 & (-0.8,1.2) & (0.2,-0.2) & (-0.2,0.2) & 1 & (-1,1.4) & -1.24 \\ 4 & (-1,1.4) & (-0.2,-0.2) & (0.2,0.2) & 0.2 & (-0.96,1.44) & -1.248 \\ 5 & (-0.96,1.44) & (0.04,-0.04) & (-0.04,0.04) & 1 & (-1,1.48) & -1.2496 \end{array}$$"},
            {"say": "Where it converges: solve $\\nabla f=0$. Eq 1: $1+4x_1+2x_2=0$. Eq 2: $-1+2x_1+2x_2=0$.", "latex": r"$$\text{Eq 1}-\text{Eq 2}:\ 2+2x_1=0\ \Rightarrow\ x_1=-1$$"},
            {"say": "Put $x_1=-1$ into Eq 2.", "latex": r"$$-1-2+2x_2=0\ \Rightarrow\ x_2=\tfrac32$$"},
            {"say": "Minimum value.", "latex": r"$$f(-1,\tfrac32)=-1-\tfrac32+2+2(-1)(\tfrac32)+\tfrac94=-\tfrac54=-1.25$$"},
            {"say": "Check it is a minimum: Hessian $Q=\\begin{pmatrix}4&2\\\\2&2\\end{pmatrix}$, $\\det Q=8-4=4>0$ and $4>0$, so $Q$ is positive definite.", "latex": ""},
        ],
        "answer": r"Converges to $X^*=(-1,\ 1.5)$ with $f(X^*)=-1.25$. The iterates are $f=-1,-1.2,-1.24,-1.248,-1.2496$, approaching $-1.25$.",
        "checklist": [
            "gradient vector written",
            "direction S = -g each iteration",
            "lambda* shown from df/dlambda = 0 (or g^Tg/g^TQg)",
            "X next and f value each iteration, at least 3 iterations, as a table",
            "grad f = 0 solved: x1 = -1, x2 = 3/2",
            "f* = -1.25 stated",
        ],
        "assumptions": [
            "Exact line search (lambda* from df/dlambda = 0), not a fixed learning rate.",
            "Minimum asked (f is convex, Hessian positive definite).",
        ],
        "explain": [
            "Steepest descent: at each point, go downhill in the steepest direction.",
            "How far? Slide along that line until f stops falling: that is df/dlambda = 0.",
            "Repeat until the gradient is zero. Here the iterates zig-zag but reach (-1, 1.5).",
        ],
        "examTip": r"Write the gradient first, then S = -g, then one line for lambda. Use the table for 3 to 5 iterations. Finish with grad f = 0 and the value f = -1.25.",
        "figureHint": "Sketch the zig-zag path from (0,0) to (-1,1.5) on the contour plot of f, with each step perpendicular to the last.",
    },
    "check": [
        {"name": "lambda1 = 1 (df/dlambda = 2 lambda - 2)", "py": "(0-0)+1", "expect": 1, "tol": 1e-6},
        {"name": "lambda2 = g.g / gQg", "py": "2/10", "expect": 0.2, "tol": 1e-6},
        {"name": "f(X2) = -1", "py": "(-1)-1+2*(-1)**2+2*(-1)*1+1**2", "expect": -1, "tol": 1e-6},
        {"name": "f(X3) = -1.2", "py": "(-0.8)-1.2+2*(-0.8)**2+2*(-0.8)*1.2+1.2**2", "expect": -1.2, "tol": 1e-6},
        {"name": "f(X4) = -1.24", "py": "(-1)-1.4+2*(-1)**2+2*(-1)*1.4+1.4**2", "expect": -1.24, "tol": 1e-6},
        {"name": "x2 from Eq 1 with x1 = -1", "py": "(-1-4*(-1))/2", "expect": 1.5, "tol": 1e-6},
        {"name": "f at minimum = -1.25", "py": "(-1)-1.5+2*(-1)**2+2*(-1)*1.5+1.5**2", "expect": -1.25, "tol": 1e-6},
    ],
}

# 23-3a: same question and same data as 25-3a, so the same complete answer
STEEP_23 = copy.deepcopy(STEEP_25)
STEEP_23["repeat"] = {
    "type": "exact",
    "of": "25-3a",
    "note": "Same question and same data as Q3(a) 2025 (identical answer)",
}


# ---------------------------------------------------------------- 22-3a (concept of 25-3a, different function)
STEEP_22 = {
    "topic": "u3-t2",
    "kind": "numerical",
    "repeat": {
        "type": "concept",
        "of": "25-3a",
        "note": "Same method (exact line search, same steps) as Q3(a) 2025; different function and start point",
    },
    "solution": {
        "asks": r"Minimise $F(X)=4x_1^2+3x_2^2-5x_1x_2-8x_1$ from $X_1=(0,0)$ by Cauchy's steepest descent. Show the iterations, then find where it converges.",
        "terms": [
            {"t": "Steepest descent", "d": r"Move along $S=-g$, the direction of fastest decrease."},
            {"t": "Exact step", "d": r"$\lambda^*$ makes $F(X+\lambda S)$ smallest; from $dF/d\lambda=0$."},
            {"t": "Convergence", "d": r"Stop when $g=\nabla F=0$."},
        ],
        "given": [
            r"$F=4x_1^2+3x_2^2-5x_1x_2-8x_1$",
            r"$X_1=(0,0)$",
        ],
        "find": [
            r"The iterations, and the point where the method converges",
        ],
        "formulas": [
            {
                "name": "Gradient",
                "latex": r"$$\nabla F=(8x_1-5x_2-8,\ 6x_2-5x_1)$$",
                "where": r"$\partial F/\partial x_1$ and $\partial F/\partial x_2$",
            },
            {
                "name": "Exact step (derived below)",
                "latex": r"$$\lambda^*=\frac{g^Tg}{g^TQg},\qquad Q=\begin{pmatrix}8&-5\\-5&6\end{pmatrix}$$",
                "where": r"$Q$ = Hessian of $F$ (constant); $g$ = gradient at $X_i$",
            },
        ],
        "why": r"With $S=-g$, $F(X+\lambda S)=F(X)-\lambda g^Tg+\tfrac12\lambda^2 g^TQg$ is a parabola in $\lambda$. Its minimum is where the derivative is zero, which gives the exact step.",
        "steps": [
            {"say": "Gradient of $F$ and the Hessian $Q$.", "latex": r"$$\nabla F=(8x_1-5x_2-8,\ 6x_2-5x_1),\qquad Q=\begin{pmatrix}8&-5\\-5&6\end{pmatrix}$$"},
            {"say": "Exact step: put $X+\\lambda S$ into $F$ with $S=-g$, then set $dF/d\\lambda=0$.", "latex": r"$$F(X+\lambda S)=F(X)-\lambda g^Tg+\tfrac12\lambda^2g^TQg\ \Rightarrow\ \frac{dF}{d\lambda}=-g^Tg+\lambda g^TQg=0\ \Rightarrow\ \lambda^*=\frac{g^Tg}{g^TQg}$$"},
            {"say": "Iteration 1: $X_1=(0,0)$. $g_1=(-8,0)$, $S_1=(8,0)$.", "latex": r"$$g_1^Tg_1=64,\quad g_1^TQg_1=512,\quad \lambda_1^*=\frac{64}{512}=0.125$$"},
            {"say": "Next point and its value.", "latex": r"$$X_2=(0,0)+0.125(8,0)=(1,\,0),\qquad F(X_2)=4-8=-4$$"},
            {"say": "Iteration 2: $g_2=(0,-5)$, $S_2=(0,5)$. $g_2^Tg_2=25$, $Qg_2=(25,-30)$, $g_2^TQg_2=150$.", "latex": r"$$\lambda_2^*=\frac{25}{150}=\frac16=0.1667$$"},
            {"say": "Next point and its value.", "latex": r"$$X_3=(1,0)+\tfrac16(0,5)=\left(1,\tfrac56\right),\qquad F(X_3)=4+\tfrac{25}{12}-\tfrac{25}{6}-8=-\tfrac{73}{12}=-6.0833$$"},
            {"say": "Iteration 3: $g_3=(-\\tfrac{25}{6},0)$, $S_3=(\\tfrac{25}{6},0)$. $g_3^Tg_3=\\tfrac{625}{36}$, $g_3^TQg_3=\\tfrac{1250}{9}$.", "latex": r"$$\lambda_3^*=\frac{625/36}{1250/9}=\frac18=0.125$$"},
            {"say": "Next point and its value.", "latex": r"$$X_4=\left(1,\tfrac56\right)+\tfrac18\left(\tfrac{25}{6},0\right)=\left(\tfrac{73}{48},\tfrac56\right)=(1.5208,\,0.8333),\qquad F(X_4)=-7.1684$$"},
            {"say": "Iteration 4: $g_4=(0,-\\tfrac{125}{48})=(0,-2.6042)$, $S_4=(0,2.6042)$. For $g=(0,-c)$ always $\\lambda^*=\\tfrac16$.", "latex": r"$$\lambda_4^*=\frac16=0.1667$$"},
            {"say": "Next point and its value.", "latex": r"$$X_5=\left(\tfrac{73}{48},\tfrac56\right)+\tfrac16(0,\tfrac{125}{48})=\left(\tfrac{73}{48},\tfrac{365}{288}\right)=(1.5208,\,1.2674),\qquad F(X_5)=-7.7335$$"},
            {"say": "Table of the iterations.", "latex": r"$$\begin{array}{c|c|c|c|c|c|c} i & X_i & g_i & S_i & \lambda^* & X_{i+1} & F(X_{i+1}) \\ \hline 1 & (0,0) & (-8,0) & (8,0) & 0.125 & (1,0) & -4 \\ 2 & (1,0) & (0,-5) & (0,5) & 0.1667 & (1,0.8333) & -6.0833 \\ 3 & (1,0.8333) & (-4.1667,0) & (4.1667,0) & 0.125 & (1.5208,0.8333) & -7.1684 \\ 4 & (1.5208,0.8333) & (0,-2.6042) & (0,2.6042) & 0.1667 & (1.5208,1.2674) & -7.7335 \end{array}$$"},
            {"say": "Where it converges: solve $\\nabla F=0$. $8x_1-5x_2=8$ and $-5x_1+6x_2=0$, so $x_1=\\tfrac65x_2$.", "latex": r"$$\tfrac{48}{5}x_2-5x_2=8\ \Rightarrow\ \tfrac{23}{5}x_2=8\ \Rightarrow\ x_2=\tfrac{40}{23},\qquad x_1=\tfrac{48}{23}$$"},
            {"say": "Check: $8(\\tfrac{48}{23})-5(\\tfrac{40}{23})=8$ and $-5(\\tfrac{48}{23})+6(\\tfrac{40}{23})=0$.", "latex": ""},
            {"say": "Minimum value.", "latex": r"$$F^*=-\frac{192}{23}=-8.3478$$"},
        ],
        "answer": r"Converges to $X^*=\left(\tfrac{48}{23},\tfrac{40}{23}\right)=(2.0870,\ 1.7391)$ with $F^*=-\tfrac{192}{23}=-8.3478$. After the 4 iterations shown, $F=-7.7335$ and the method is still moving toward $X^*$.",
        "checklist": [
            "gradient written",
            "lambda* from dF/dlambda = 0 (or g^Tg/g^TQg)",
            "X next and F value per iteration, 3 or more, as a table",
            "grad F = 0 solved: x1 = 48/23, x2 = 40/23",
            "F* = -192/23 = -8.3478",
        ],
        "assumptions": [
            "Exact line search, not a fixed learning rate.",
            "The point it converges to is the solution of grad F = 0 (the iterates are still moving after 4 steps).",
        ],
        "explain": [
            "Each step goes straight down the current slope, and the step length is the best one on that line.",
            "The step sizes alternate 1/8 and 1/6 because the Hessian is the same everywhere.",
            "The limit point is where the slope is zero in both directions.",
        ],
        "examTip": r"Write the gradient and Q first, then one line for lambda*. The table is the answer; the limit is found by solving grad = 0 in two lines.",
        "figureHint": "Sketch the contours of F and the 4-step zig-zag from (0,0) toward (2.09,1.74).",
    },
    "check": [
        {"name": "lambda1 = 64/512", "py": "64/512", "expect": 0.125, "tol": 1e-6},
        {"name": "F(X2) = -4", "py": "4*1**2+3*0**2-5*1*0-8*1", "expect": -4, "tol": 1e-6},
        {"name": "lambda2 = 25/150", "py": "25/150", "expect": 0.1667, "tol": 1e-3},
        {"name": "lambda3 = (625/36)/(1250/9)", "py": "(625/36)/(1250/9)", "expect": 0.125, "tol": 1e-6},
        {"name": "F(X3) = -6.0833", "py": "4*1**2+3*(5/6)**2-5*1*(5/6)-8*1", "expect": -6.0833, "tol": 1e-3},
        {"name": "F(X4) = -7.1684", "py": "4*(73/48)**2+3*(5/6)**2-5*(73/48)*(5/6)-8*(73/48)", "expect": -7.1684, "tol": 1e-3},
        {"name": "F(X5) = -7.7335", "py": "4*(73/48)**2+3*(365/288)**2-5*(73/48)*(365/288)-8*(73/48)", "expect": -7.7335, "tol": 1e-3},
        {"name": "grad F first component zero at X*", "py": "8*(48/23)-5*(40/23)-8", "expect": 0, "tol": 1e-9},
        {"name": "x1*", "py": "48/23", "expect": 2.0870, "tol": 1e-3},
        {"name": "x2*", "py": "40/23", "expect": 1.7391, "tol": 1e-3},
        {"name": "F* = -192/23", "py": "-192/23", "expect": -8.3478, "tol": 1e-3},
    ],
}


# ---------------------------------------------------------------- 24-3a (concept of 25-3a, fixed learning rate)
LEARN_24 = {
    "topic": "u3-t2",
    "kind": "numerical",
    "repeat": {
        "type": "concept",
        "of": "25-3a",
        "note": "Same steepest descent family as Q3(a) 2025, but a fixed learning rate alpha, not exact line search",
    },
    "solution": {
        "asks": r"Minimise $f(W)=w_1^2+w_2^2+4$ from $W_1=(3,1)$ by gradient descent with a fixed learning rate. Try $\alpha=2,\ 1,\ 0.1,\ 0.5$ for 3 iterations each, then discuss the effect of $\alpha$.",
        "terms": [
            {"t": "Learning rate $\\alpha$", "d": r"The fixed step size multiplying the gradient."},
            {"t": "Update", "d": r"$W_{new}=W-\alpha\nabla f$."},
            {"t": "Factor", "d": r"For this $f$ each update multiplies $W$ by $(1-2\alpha)$."},
        ],
        "given": [
            r"$f(W)=w_1^2+w_2^2+4$, $W_1=(3,1)$, $f(W_1)=14$",
            r"$\alpha=2,\ 1,\ 0.1,\ 0.5$",
        ],
        "find": [
            r"$W$ after 3 iterations for each $\alpha$, $f$ values, and the effect of $\alpha$",
        ],
        "formulas": [
            {
                "name": "Gradient descent update",
                "latex": r"$$W_{new}=W-\alpha\nabla f$$",
                "where": r"$\alpha$ = learning rate; $\nabla f$ = gradient at $W$",
            },
            {
                "name": "Gradient of this f",
                "latex": r"$$\nabla f=(2w_1,\ 2w_2)\ \Rightarrow\ W_{new}=(1-2\alpha)W$$",
                "where": r"each coordinate is multiplied by the factor $1-2\alpha$",
            },
        ],
        "why": r"The gradient is $2W$, so each update scales $W$ by $1-2\alpha$. The size of this factor decides everything: if $|1-2\alpha|<1$ the point moves toward $(0,0)$, and if not it does not.",
        "steps": [
            {"say": "Gradient of $f$.", "latex": r"$$\nabla f=(2w_1,\ 2w_2)$$"},
            {"say": "Update rule with $\\alpha$.", "latex": r"$$W_{new}=W-\alpha(2W)=(1-2\alpha)\,W$$"},
            {"say": "Start: $W_1=(3,1)$, $f=9+1+4=14$.", "latex": r"$$f(W_1)=14$$"},
            {"say": "$\\alpha=2$: factor $1-4=-3$.", "latex": r"$$W_2=-3(3,1)=(-9,-3),\ f=94;\quad W_3=(27,9),\ f=814;\quad W_4=(-81,-27),\ f=7294$$"},
            {"say": "$\\alpha=1$: factor $1-2=-1$.", "latex": r"$$W_2=(-3,-1),\ f=14;\quad W_3=(3,1),\ f=14;\quad W_4=(-3,-1),\ f=14$$"},
            {"say": "$\\alpha=0.1$: factor $1-0.2=0.8$.", "latex": r"$$W_2=(2.4,0.8),\ f=10.4;\quad W_3=(1.92,0.64),\ f=8.096;\quad W_4=(1.536,0.512),\ f=6.6214$$"},
            {"say": "$\\alpha=0.5$: factor $1-1=0$.", "latex": r"$$W_2=(0,0),\ f=4;\quad W_3=(0,0),\ f=4;\quad W_4=(0,0),\ f=4$$"},
            {"say": "Table: factor, W after 1, 2, 3 updates, and f.", "latex": r"$$\begin{array}{c|c|c|c|c} \alpha & 1-2\alpha & W_2 & W_3 & W_4 \\ \hline 2 & -3 & (-9,-3)\ f{=}94 & (27,9)\ f{=}814 & (-81,-27)\ f{=}7294 \\ 1 & -1 & (-3,-1)\ f{=}14 & (3,1)\ f{=}14 & (-3,-1)\ f{=}14 \\ 0.1 & 0.8 & (2.4,0.8)\ f{=}10.4 & (1.92,0.64)\ f{=}8.096 & (1.536,0.512)\ f{=}6.6214 \\ 0.5 & 0 & (0,0)\ f{=}4 & (0,0)\ f{=}4 & (0,0)\ f{=}4 \end{array}$$"},
            {"say": "Verdict for $\\alpha=2$: $|{-3}|>1$, so the step overshoots and the size triples each time: diverges.", "latex": ""},
            {"say": "Verdict for $\\alpha=1$: factor $-1$, so $W$ flips between $(3,1)$ and $(-3,-1)$ forever: oscillates, $f$ stays 14.", "latex": ""},
            {"say": "Verdict for $\\alpha=0.1$: factor $0.8$, so $W$ shrinks slowly: converges slowly. After 20 steps $W$ is still $0.8^{20}=0.0115$ of the start.", "latex": r"$$0.8^{20}=0.0115$$"},
            {"say": "Verdict for $\\alpha=0.5$: factor $0$, so $W=(0,0)$ in one step: minimum $f=4$ reached at once.", "latex": ""},
            {"say": "Why 0.5 is special: the Hessian of $f$ is $2I$, so the exact line search also gives $\\lambda^*=\\frac{g^Tg}{g^TQg}=\\frac{40}{80}=0.5$.", "latex": r"$$\lambda^*=\frac{g^Tg}{g^TQg}=\frac{40}{80}=\frac12$$"},
            {"say": "General rule: converges only if $|1-2\\alpha|<1$, i.e. $0<\\alpha<1$.", "latex": r"$$|1-2\alpha|<1\ \Leftrightarrow\ 0<\alpha<1$$"},
        ],
        "answer": r"$\alpha=2$ diverges (factor $-3$); $\alpha=1$ oscillates (factor $-1$); $\alpha=0.1$ converges slowly (factor $0.8$); $\alpha=0.5$ reaches the minimum $W=(0,0)$, $f=4$, in one step (factor $0$). Convergence needs $0<\alpha<1$.",
        "checklist": [
            "gradient 2W and the update (1 - 2 alpha) W",
            "3 iterations for each of the four alpha values",
            "f values shown (14, 94, ...; 4 at the minimum)",
            "verdict for each alpha: diverges, oscillates, slow, one step",
            "effect of alpha: too big overshoots, too small is slow",
        ],
        "assumptions": [
            "Fixed learning rate alpha (not exact line search), as the question asks for four values.",
            "Minimum is W=(0,0), f=4.",
        ],
        "explain": [
            "The learning rate is how far you step down the slope.",
            "Too big: you jump past the bottom and land higher on the other side, or further away each time.",
            "Too small: you creep down slowly and need many steps.",
        ],
        "examTip": r"Write the update as (1 - 2 alpha) W first. Then one line per alpha with its factor and the verdict. The factor decides the answer.",
        "figureHint": "Sketch 1-D f = w^2 + 4 with arrows for alpha = 0.1 (small steps), 1 (bouncing), 2 (jumping out).",
    },
    "check": [
        {"name": "factor for alpha = 2", "py": "1-2*2", "expect": -3, "tol": 1e-9},
        {"name": "f(W2) for alpha = 2", "py": "(-9)**2+(-3)**2+4", "expect": 94, "tol": 1e-9},
        {"name": "f(W4) for alpha = 2", "py": "(-81)**2+(-27)**2+4", "expect": 7294, "tol": 1e-9},
        {"name": "f(W4) for alpha = 0.1", "py": "1.536**2+0.512**2+4", "expect": 6.6214, "tol": 1e-3},
        {"name": "0.8^20 (slow convergence)", "py": "0.8**20", "expect": 0.0115, "tol": 1e-4},
        {"name": "exact lambda* at W1 = 40/80", "py": "40/80", "expect": 0.5, "tol": 1e-9},
    ],
}


# ---------------------------------------------------------------- m26b-2 (concept of 25-3a, gradient descent)
GD_M26 = {
    "topic": "u3-t2",
    "kind": "numerical",
    "repeat": {
        "type": "concept",
        "of": "25-3a",
        "note": "Same descent method as Q3(a) 2025, with a fixed learning rate and a different function",
    },
    "solution": {
        "asks": r"Minimise $f(x_1,x_2)=x_1^2+2x_2^2$ by gradient descent from $(1,2)$ with learning rate $\alpha=0.1$. Do 4 iterations, then find the limit.",
        "terms": [
            {"t": "Gradient descent", "d": r"$X_{k+1}=X_k-\alpha\nabla f(X_k)$ with a fixed $\alpha$."},
            {"t": "Limit", "d": r"The point the iterates approach when $\nabla f=0$."},
        ],
        "given": [
            r"$f=x_1^2+2x_2^2$",
            r"$X_1=(1,2)$, $\alpha=0.1$",
        ],
        "find": [
            r"4 iterations, $f$ values, and the limit point",
        ],
        "formulas": [
            {
                "name": "Gradient descent update",
                "latex": r"$$X_{k+1}=X_k-\alpha\nabla f(X_k)$$",
                "where": r"$\alpha=0.1$; $\nabla f=(2x_1,\ 4x_2)$",
            },
        ],
        "why": r"With $\alpha=0.1$ the update is $x_1\leftarrow(1-0.2)x_1=0.8x_1$ and $x_2\leftarrow(1-0.4)x_2=0.6x_2$. Each coordinate shrinks toward 0, which is the minimum.",
        "steps": [
            {"say": "Gradient of $f$.", "latex": r"$$\nabla f=(2x_1,\ 4x_2)$$"},
            {"say": "Update with $\\alpha=0.1$.", "latex": r"$$X_{k+1}=\left(x_1-0.1(2x_1),\ x_2-0.1(4x_2)\right)=(0.8x_1,\ 0.6x_2)$$"},
            {"say": "Iteration 1: $X_1=(1,2)$, $f=1+8=9$. $\\nabla f=(2,8)$.", "latex": r"$$X_2=(1-0.2,\ 2-0.8)=(0.8,\,1.2),\qquad f(X_2)=0.64+2(1.44)=3.52$$"},
            {"say": "Iteration 2: $\\nabla f=(1.6,4.8)$.", "latex": r"$$X_3=(0.8-0.16,\ 1.2-0.48)=(0.64,\,0.72),\qquad f(X_3)=0.4096+2(0.5184)=1.4464$$"},
            {"say": "Iteration 3: $\\nabla f=(1.28,2.88)$.", "latex": r"$$X_4=(0.64-0.128,\ 0.72-0.288)=(0.512,\,0.432),\qquad f(X_4)=0.2621+0.3732=0.6354$$"},
            {"say": "Iteration 4: $\\nabla f=(1.024,1.728)$.", "latex": r"$$X_5=(0.512-0.1024,\ 0.432-0.1728)=(0.4096,\,0.2592),\qquad f(X_5)=0.1678+0.1344=0.3021$$"},
            {"say": "Table of the 4 iterations.", "latex": r"$$\begin{array}{c|c|c|c|c} k & X_k & \nabla f(X_k) & X_{k+1} & f(X_{k+1}) \\ \hline 1 & (1,2) & (2,8) & (0.8,1.2) & 3.52 \\ 2 & (0.8,1.2) & (1.6,4.8) & (0.64,0.72) & 1.4464 \\ 3 & (0.64,0.72) & (1.28,2.88) & (0.512,0.432) & 0.6354 \\ 4 & (0.512,0.432) & (1.024,1.728) & (0.4096,0.2592) & 0.3021 \end{array}$$"},
            {"say": "Pattern: after $k-1$ steps $x_1=0.8^{k-1}$ and $x_2=2(0.6)^{k-1}$, so both go to 0.", "latex": r"$$X_k\to(0,0)\ \text{as}\ k\to\infty$$"},
            {"say": "Limit: $\\nabla f=(2x_1,4x_2)=(0,0)$ at $(0,0)$; the Hessian $\\mathrm{diag}(2,4)$ is positive definite, so it is a minimum.", "latex": r"$$X^*=(0,0),\qquad f^*=0$$"},
        ],
        "answer": r"After 4 iterations $X=(0.4096,\,0.2592)$, $f=0.3021$. The iterates go to $(0,0)$ with $f\to0$, which is the minimum.",
        "checklist": [
            "gradient (2x1, 4x2)",
            "update X - 0.1 grad, i.e. (0.8 x1, 0.6 x2)",
            "4 iterations with f values (3.52, 1.4464, 0.6354, 0.3021)",
            "limit (0,0), f = 0, with a reason",
        ],
        "assumptions": [
            "Fixed learning rate alpha = 0.1 as given (no line search).",
        ],
        "explain": [
            "Each step moves against the slope by 10 percent of the gradient.",
            "x2 has the steeper slope (factor 4), so it shrinks faster: 0.6 against 0.8.",
            "Keep the same update for every step; only the numbers change.",
        ],
        "examTip": r"Write the update as (0.8 x1, 0.6 x2) once. Then each iteration is two lines: the gradient and the new point. Do not skip the f values.",
        "figureHint": "Sketch the ellipse contours of f with the 4 points from (1,2) toward (0,0).",
    },
    "check": [
        {"name": "f(X1) = 9", "py": "1**2+2*2**2", "expect": 9, "tol": 1e-9},
        {"name": "f(X2) = 3.52", "py": "0.8**2+2*1.2**2", "expect": 3.52, "tol": 1e-6},
        {"name": "f(X3) = 1.4464", "py": "0.64**2+2*0.72**2", "expect": 1.4464, "tol": 1e-6},
        {"name": "f(X4) = 0.6354", "py": "0.512**2+2*0.432**2", "expect": 0.6354, "tol": 1e-4},
        {"name": "f(X5) = 0.3021", "py": "0.4096**2+2*0.2592**2", "expect": 0.3021, "tol": 1e-4},
        {"name": "x1 after 4 steps = 0.8^4", "py": "0.8**4", "expect": 0.4096, "tol": 1e-9},
        {"name": "x2 after 4 steps = 2*0.6^4", "py": "2*0.6**4", "expect": 0.2592, "tol": 1e-9},
    ],
}


# ---------------------------------------------------------------- 22-3b (Lagrange multipliers, head of its own)
LAGRANGE_22 = {
    "topic": "u3-t1",
    "kind": "numerical",
    "repeat": {
        "type": "none",
        "of": None,
        "note": "first/newest appearance; repeats point here",
    },
    "solution": {
        "asks": r"Minimise $f=2x_1^2+4x_2^2$ subject to $3x_1+2x_2=12$ using Lagrange multipliers. Find $x_1,x_2,\lambda$, $f$, and check it is a minimum.",
        "terms": [
            {"t": "Lagrangian $L$", "d": r"$f$ minus $\lambda$ times the constraint written as $g=0$."},
            {"t": "Stationary point", "d": r"All partial derivatives of $L$ equal zero."},
            {"t": "Multiplier $\\lambda$", "d": r"Rate of change of the minimum $f$ with the constraint constant."},
        ],
        "given": [
            r"$f=2x_1^2+4x_2^2$",
            r"Constraint $3x_1+2x_2=12$, so $g=3x_1+2x_2-12=0$",
        ],
        "find": [
            r"$x_1,\ x_2,\ \lambda$, $f_{min}$, and the nature of the point",
        ],
        "formulas": [
            {
                "name": "Lagrangian",
                "latex": r"$$L=f-\lambda\,(3x_1+2x_2-12)$$",
                "where": r"$\lambda$ = Lagrange multiplier",
            },
            {
                "name": "Stationary conditions",
                "latex": r"$$\frac{\partial L}{\partial x_1}=0,\quad \frac{\partial L}{\partial x_2}=0,\quad \frac{\partial L}{\partial \lambda}=0$$",
                "where": r"the last one gives back the constraint",
            },
        ],
        "why": r"At a constrained minimum, the gradient of $f$ is parallel to the gradient of the constraint. Writing $L=f-\lambda g$ and setting all partials to zero turns this into equations we can solve.",
        "steps": [
            {"say": "Lagrangian.", "latex": r"$$L=2x_1^2+4x_2^2-\lambda(3x_1+2x_2-12)$$"},
            {"say": "$\\partial L/\\partial x_1=0$.", "latex": r"$$4x_1-3\lambda=0\ \Rightarrow\ x_1=\tfrac34\lambda$$"},
            {"say": "$\\partial L/\\partial x_2=0$.", "latex": r"$$8x_2-2\lambda=0\ \Rightarrow\ x_2=\tfrac14\lambda$$"},
            {"say": "$\\partial L/\\partial\\lambda=0$ is the constraint. Put $x_1,x_2$ in.", "latex": r"$$3\left(\tfrac34\lambda\right)+2\left(\tfrac14\lambda\right)=12\ \Rightarrow\ \tfrac{11}{4}\lambda=12\ \Rightarrow\ \lambda=\frac{48}{11}=4.3636$$"},
            {"say": "Values of $x_1$ and $x_2$.", "latex": r"$$x_1=\tfrac34\cdot\tfrac{48}{11}=\frac{36}{11}=3.2727,\qquad x_2=\tfrac14\cdot\tfrac{48}{11}=\frac{12}{11}=1.0909$$"},
            {"say": "Check the constraint.", "latex": r"$$3\cdot\tfrac{36}{11}+2\cdot\tfrac{12}{11}=\tfrac{108+24}{11}=12\ \checkmark$$"},
            {"say": "Value of $f$.", "latex": r"$$f=2\left(\tfrac{36}{11}\right)^2+4\left(\tfrac{12}{11}\right)^2=\frac{2592+576}{121}=\frac{3168}{121}=\frac{288}{11}=26.18$$"},
            {"say": "Nature: substitute the constraint, $x_2=(12-3x_1)/2$, into $f$.", "latex": r"$$f(x_1)=2x_1^2+(12-3x_1)^2=11x_1^2-72x_1+144$$"},
            {"say": "Second derivative is positive, so the stationary point is a minimum.", "latex": r"$$\frac{d^2f}{dx_1^2}=22>0\ \Rightarrow\ \text{minimum at}\ x_1=\tfrac{72}{22}=\tfrac{36}{11}$$"},
            {"say": "Second check (bordered Hessian): $\\det\\begin{pmatrix}0&3&2\\\\3&4&0\\\\2&0&8\\end{pmatrix}=-88<0$, so minimum.", "latex": ""},
        ],
        "answer": r"$x_1=\frac{36}{11}=3.2727$, $x_2=\frac{12}{11}=1.0909$, $\lambda=\frac{48}{11}=4.3636$, $f_{min}=\frac{3168}{121}=\frac{288}{11}=26.18$. It is a minimum.",
        "checklist": [
            "Lagrangian L = f - lambda (constraint)",
            "dL/dx1 = 0, dL/dx2 = 0, dL/dlambda = 0 written",
            "x1 = 36/11, x2 = 12/11, lambda = 48/11",
            "constraint checked",
            "f = 3168/121 (= 288/11)",
            "minimum shown (second derivative or bordered Hessian)",
        ],
        "assumptions": [
            "Minimum asked; the constraint is an equality.",
            "Bordered Hessian sign rule for two variables and one constraint: determinant < 0 gives a minimum (convention stated).",
        ],
        "explain": [
            "Lagrange turns a constrained problem into an unconstrained one with an extra unknown lambda.",
            "The constraint equation is the third partial derivative, so it is never forgotten.",
            "lambda = 4c/11 for right side c: raising c by 1 raises the minimum by about 4.36.",
        ],
        "examTip": r"Write L first, then three partials as three lines, then solve for lambda and substitute. End with the constraint check and the f value.",
        "figureHint": "Sketch the line 3x1 + 2x2 = 12 and the ellipse f = 26.18 touching it at (3.27, 1.09).",
    },
    "check": [
        {"name": "x1 = 36/11", "py": "36/11", "expect": 3.2727, "tol": 1e-3},
        {"name": "x2 = 12/11", "py": "12/11", "expect": 1.0909, "tol": 1e-3},
        {"name": "lambda = 48/11", "py": "48/11", "expect": 4.3636, "tol": 1e-3},
        {"name": "constraint holds", "py": "3*(36/11)+2*(12/11)", "expect": 12, "tol": 1e-9},
        {"name": "f_min = 3168/121", "py": "3168/121", "expect": 26.1818, "tol": 1e-3},
        {"name": "substituted f(x1) = 11x1^2 - 72x1 + 144 at x1 = 36/11", "py": "11*(36/11)**2-72*(36/11)+144", "expect": 26.1818, "tol": 1e-3},
    ],
}


# ---------------------------------------------------------------- 24-3b (theory, steepest descent and variants)
THEORY_24 = {
    "topic": "u3-t2",
    "kind": "theory",
    "repeat": {
        "type": "none",
        "of": None,
        "note": "first/newest appearance; repeats point here",
    },
    "solution": {
        "asks": "Explain the principle of Cauchy's steepest descent for minimising a function, then list and explain the variants of gradient descent.",
        "terms": [
            {"t": "Gradient", "d": r"$\nabla f$: the direction of fastest increase of $f$."},
            {"t": "Steepest descent", "d": r"Move along $-\nabla f$, the direction of fastest decrease."},
            {"t": "Line search", "d": r"Choose the step $\lambda$ that minimises $f$ along the search direction."},
        ],
        "why": "Downhill is the direction opposite to the gradient, and the exact step on that line gives the largest drop along it. Gradient descent is the same idea with a fixed step, and the variants change how the gradient is estimated or how the step is scaled.",
        "steps": [
            {"say": "Principle: at a point $X$ the gradient $\\nabla f$ points uphill, so $S=-\\nabla f$ is the direction of steepest (fastest) decrease of $f$.", "latex": r"$$S_i=-\nabla f(X_i)$$"},
            {"say": "Exact step (Cauchy): choose $\\lambda$ that minimises $f(X_i+\\lambda S_i)$, i.e. $df/d\\lambda=0$, then move: $X_{i+1}=X_i+\\lambda^*S_i$. For a quadratic $\\lambda^*=g^Tg/g^TQg$.", "latex": r"$$X_{i+1}=X_i+\lambda^*S_i,\qquad \lambda^*=\frac{g^Tg}{g^TQg}$$"},
            {"say": "Algorithm: (1) choose the start $X_1$ and a tolerance $\\varepsilon$; (2) compute $g_i=\\nabla f(X_i)$; (3) if $\\|g_i\\|<\\varepsilon$ stop; (4) set $S_i=-g_i$; (5) find $\\lambda^*$; (6) $X_{i+1}=X_i+\\lambda^*S_i$; (7) go to step 2.", "latex": ""},
            {"say": "Stopping rule: stop when the gradient is (nearly) zero, or when $X$ or $f$ changes by less than a tolerance, or after a maximum number of iterations.", "latex": r"$$\|\nabla f(X_i)\|<\varepsilon$$"},
            {"say": "Zig-zag: with exact line search the next gradient is perpendicular to the last direction, since $\\frac{df}{d\\lambda}=0$ gives $\\nabla f(X_{i+1})^T S_i=0$. On long narrow valleys (ill-conditioned Hessian) the path zig-zags and is slow.", "latex": r"$$\nabla f(X_{i+1})^T S_i=0\ \Rightarrow\ S_{i+1}^TS_i=0$$"},
            {"say": "Batch gradient descent: fixed learning rate, gradient over all $n$ samples. Pros: stable, exact gradient. Cons: slow and heavy on large data.", "latex": r"$$\theta\leftarrow\theta-\alpha\,\frac1n\sum_{i=1}^{n}\nabla J_i(\theta)$$"},
            {"say": "Stochastic gradient descent (SGD): one sample per update. Pros: cheap and fast updates, can escape flat spots. Cons: noisy path, needs a decaying $\\alpha$.", "latex": r"$$\theta\leftarrow\theta-\alpha\,\nabla J_i(\theta)\quad(\text{one random sample } i)$$"},
            {"say": "Mini-batch gradient descent: average over a small batch $B$ of $b$ samples. Pros: the usual compromise, vectorises well. Cons: needs a batch size and $\\alpha$ to tune.", "latex": r"$$\theta\leftarrow\theta-\alpha\,\frac1b\sum_{i\in B}\nabla J_i(\theta)$$"},
            {"say": "Momentum: keep a running velocity. Pros: speeds up consistent directions and damps the zig-zag. Cons: overshoots if $\\beta$ is too large.", "latex": r"$$v_t=\beta v_{t-1}+\alpha\nabla J(\theta_{t-1}),\qquad \theta_t=\theta_{t-1}-v_t,\quad \beta\approx0.9$$"},
            {"say": "Nesterov accelerated gradient: take the gradient at the look-ahead point. Pros: sees the slope ahead, less overshoot than momentum. Cons: slightly more code.", "latex": r"$$v_t=\beta v_{t-1}+\alpha\nabla J(\theta_{t-1}-\beta v_{t-1}),\qquad \theta_t=\theta_{t-1}-v_t$$"},
            {"say": "AdaGrad: each parameter gets its own rate by dividing by the sum of past squared gradients. Pros: good for sparse features. Cons: the rate keeps shrinking, so learning can stop early.", "latex": r"$$G_t=G_{t-1}+g_t\odot g_t,\qquad \theta_t=\theta_{t-1}-\frac{\alpha}{\sqrt{G_t}+\varepsilon}\odot g_t$$"},
            {"say": "RMSProp: as AdaGrad, but with a moving average of the squared gradients. Pros: fixes AdaGrad's vanishing rate. Cons: still needs $\\alpha$ and $\\rho$ chosen.", "latex": r"$$E_t=\rho E_{t-1}+(1-\rho)g_t^2,\qquad \theta_t=\theta_{t-1}-\frac{\alpha}{\sqrt{E_t}+\varepsilon}\,g_t,\quad \rho\approx0.9$$"},
            {"say": "Adam: momentum (first moment) plus RMSProp (second moment), with bias correction. Pros: a good default, works with little tuning. Cons: can generalise worse on some tasks; defaults $\\alpha=0.001$, $\\beta_1=0.9$, $\\beta_2=0.999$.", "latex": r"$$m_t=\beta_1m_{t-1}+(1-\beta_1)g_t,\ \ v_t=\beta_2v_{t-1}+(1-\beta_2)g_t^2,\ \ \theta_t=\theta_{t-1}-\alpha\frac{\hat m_t}{\sqrt{\hat v_t}+\varepsilon}$$"},
            {"say": "Summary of the family: exact steepest descent picks $\\lambda$ by line search; gradient descent fixes $\\alpha$; the variants change the gradient estimate (batch, SGD, mini-batch) or the step scaling (momentum, Nesterov, AdaGrad, RMSProp, Adam).", "latex": ""},
        ],
        "answer": "Steepest descent moves along the negative gradient with the exact step (df/dlambda = 0); it stops when the gradient is zero and zig-zags on narrow valleys. The variants are batch, stochastic, mini-batch GD (how many samples form the gradient) and momentum, Nesterov, AdaGrad, RMSProp, Adam (how the step is scaled and smoothed).",
        "checklist": [
            "negative gradient is the steepest descent direction, with a reason",
            "exact line search: df/dlambda = 0, lambda* = g^Tg/g^TQg",
            "algorithm steps in order",
            "stopping rule",
            "zig-zag explained (perpendicular steps)",
            "all 8 variants with an update formula and pros/cons",
        ],
        "assumptions": [
            "Standard textbook forms; momentum beta about 0.9; Adam defaults as stated.",
        ],
        "explain": [
            "Downhill is the opposite of the slope, and the best step on that line is the one where the slope along it is zero.",
            "Gradient descent is the same walk with a fixed step size chosen by you.",
            "The variants are tricks to make the walk faster or less noisy on big data.",
        ],
        "examTip": "Write the principle in 2 lines (direction and step), then the algorithm as numbered steps, then the variants as one formula and one pros/cons line each. Mention zig-zag.",
        "figureHint": "Sketch elliptical contours of f with a zig-zag path from X1 to the centre; mark the negative gradient at X1.",
    },
}


# ---------------------------------------------------------------- write pyq-solutions.json
pyq = {
    "25-3a": STEEP_25,
    "23-3a": STEEP_23,
    "22-3a": STEEP_22,
    "24-3a": LEARN_24,
    "24-3b": THEORY_24,
    "22-3b": LAGRANGE_22,
    "m26b-2": GD_M26,
}
with open(os.path.join(OUT, "pyq-solutions.json"), "w", encoding="utf-8") as f:
    json.dump(pyq, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- unit.json
unit = {
    "id": "u3",
    "no": 3,
    "title": "Optimisation",
    "syllabus": "Board line from the sir (course.json facultyHints): Unit III optimisation: single and two variable classical problems, gradient descent.",
    "blurb": "Classical optimisation (stationary points, Hessian test, Lagrange multipliers) and steepest or gradient descent with the learning rate.",
    "weight": "One of five end-semester questions: 14 of 70 marks, part (a) OR part (b).",
    "topicOrder": ["u3-t1", "u3-t2"],
    "numericalTypes": [
        {
            "id": "N1",
            "name": "Steepest descent, exact line search (2 variables)",
            "formula": r"$$\lambda^*=\frac{g^Tg}{g^TQg},\quad S=-g,\quad X_{i+1}=X_i+\lambda^*S$$",
            "asked": ["25-3a", "23-3a", "22-3a"],
            "how": "Write grad, S = -g, lambda* by df/dlambda = 0, X next and f value; table of 3 to 5 iterations; solve grad = 0.",
        },
        {
            "id": "N2",
            "name": "Gradient descent with fixed learning rate",
            "formula": r"$$X_{new}=X-\alpha\nabla f$$",
            "asked": ["24-3a", "m26b-2"],
            "how": "Find the factor per step (1 - 2 alpha for f = w^2 + ...), table of iterations, verdict on alpha, limit.",
        },
        {
            "id": "N3",
            "name": "Lagrange multiplier, one equality constraint",
            "formula": r"$$L=f-\lambda\,g,\qquad \nabla L=0$$",
            "asked": ["22-3b"],
            "how": "Write L; three partials; solve for lambda; substitute; check constraint; check minimum.",
        },
    ],
    "revision": {
        "formulas": [
            {
                "name": "Gradient descent step",
                "latex": r"$$X_{i+1}=X_i-\alpha\nabla f(X_i)$$",
                "symbols": "alpha learning rate; grad f gradient at X_i",
            },
            {
                "name": "Exact steepest descent step (quadratic)",
                "latex": r"$$\lambda^*=\frac{g^Tg}{g^TQg}$$",
                "symbols": "g gradient; Q Hessian (constant for a quadratic)",
            },
            {
                "name": "Lagrangian",
                "latex": r"$$L=f-\lambda\,g$$",
                "symbols": "g = 0 is the constraint; lambda Lagrange multiplier",
            },
            {
                "name": "Hessian test (2 variables)",
                "latex": r"$$D=f_{xx}f_{yy}-f_{xy}^2$$",
                "symbols": "D > 0 and f_xx > 0 is a minimum; D < 0 is a saddle",
            },
        ],
        "definitions": [
            {"term": "Stationary point", "def": "A point where the gradient (all partial derivatives) is zero."},
            {"term": "Steepest descent", "def": "Move along the negative gradient, the direction of fastest decrease."},
            {"term": "Learning rate", "def": "The fixed step size alpha in gradient descent."},
            {"term": "Lagrange multiplier", "def": "The lambda that turns a constraint into a derivative condition."},
        ],
        "mustDraw": [
            {
                "title": "Zig-zag path on the contours of f",
                "hint": "Ellipse contours; mark X1, each step, and the minimum at the centre.",
            },
            {
                "title": "Learning rate on a 1-D parabola",
                "hint": "Three arrows from one start point: small step (creeps), big step (overshoots), too big (leaves).",
            },
        ],
        "twoMarkers": [
            {"q": "What is the steepest descent direction?", "a": "S = -grad f."},
            {"q": "What does a too large learning rate do?", "a": "It overshoots the minimum and can diverge or oscillate."},
        ],
        "sevenMarkers": [
            {
                "title": "Steepest descent with exact step (2 variables)",
                "steps": [
                    "write grad f",
                    "S = -g, and X + lambda S",
                    "substitute into f, set df/dlambda = 0, get lambda*",
                    "X next and f value; repeat 3 to 5 times in a table",
                    "solve grad f = 0 for the limit point and f*",
                ],
                "keywords": ["steepest descent", "exact line search", "df/dlambda = 0", "grad f = 0"],
            },
            {
                "title": "Lagrange multipliers (one constraint)",
                "steps": [
                    "write L = f - lambda g",
                    "partial derivatives = 0 (x1, x2, lambda)",
                    "solve, substitute the constraint",
                    "values of x1, x2, lambda, f",
                    "check minimum",
                ],
                "keywords": ["Lagrangian", "stationary", "constraint", "minimum"],
            },
        ],
        "checklist": [
            "Write the gradient before any iteration",
            "State S = -g and the exact or fixed step",
            "Use a table for the iterations and show f values",
            "Check grad = 0 at the limit",
            "For Lagrange, check the constraint and the minimum",
        ],
    },
    "map": [
        {
            "h": "★★ Steepest descent, 2 variables: 25-3a head, 23-3a exact repeat, 22-3a concept",
            "sub": [
                "25-3a (2025) = 23-3a (2023), same data: converges to (-1, 1.5), f = -1.25",
                "22-3a (2022): different F, converges to (48/23, 40/23), F = -192/23",
            ],
        },
        {
            "h": "★★ Fixed learning rate: 24-3a (2024) and m26b-2 (mid-sem)",
            "sub": [
                "24-3a: factor 1 - 2 alpha for alpha = 2, 1, 0.1, 0.5 (diverge, oscillate, slow, one step)",
                "m26b-2: 4 iterations from (1,2), alpha = 0.1, limit (0,0)",
            ],
        },
        {
            "h": "★ Lagrange multiplier: 22-3b (2022)",
            "sub": ["x1 = 36/11, x2 = 12/11, lambda = 48/11, f = 3168/121 (= 288/11), minimum"],
        },
        {
            "h": "★ Theory: steepest descent principle and the variants: 24-3b (2024)",
            "sub": ["exact line search, zig-zag, stopping rule, batch / SGD / mini-batch / momentum / Nesterov / AdaGrad / RMSProp / Adam"],
        },
    ],
}
with open(os.path.join(OUT, "unit.json"), "w", encoding="utf-8") as f:
    json.dump(unit, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- topic files
TOPIC_1 = {
    "id": "u3-t1",
    "unit": "u3",
    "order": 1,
    "title": "Classical optimisation and Lagrange multipliers",
    "priority": "high",
    "intro": {
        "what": "Find the minimum or maximum of a function by setting its derivatives to zero, then check which one it is.",
        "why": "Lagrange multipliers handle a constraint, such as 22-3b: minimise 2x1^2 + 4x2^2 with 3x1 + 2x2 = 12.",
        "learn": [
            "find stationary points by setting the gradient to zero",
            "classify with the Hessian test",
            "solve an equality-constrained problem with L = f - lambda g",
        ],
    },
    "beginner": [
        {
            "h": "Stationary point and the Hessian test",
            "body": [
                "A stationary point is where all partial derivatives are zero. Then use the second derivatives: for two variables, D = fxx fyy - fxy^2. If D > 0 and fxx > 0 it is a minimum; D < 0 is a saddle.",
            ],
        },
        {
            "h": "Lagrange with one constraint",
            "body": [
                "Write L = f - lambda (constraint written as g = 0). Set dL/dx1 = 0, dL/dx2 = 0 and dL/dlambda = 0. The third one returns the constraint. Solve the three equations.",
            ],
        },
    ],
    "figures": [],
    "definitions": {
        "dense": "A stationary point is a point where every partial derivative of f is zero. The Hessian test uses second derivatives to say whether it is a minimum, a maximum or a saddle. Lagrange multipliers turn a constrained minimum into the stationary point of L = f - lambda g.",
        "book": "Stationary point: grad f = 0. Hessian test: D = fxx fyy - fxy^2. Lagrangian: L = f - lambda g, with all partials of L set to zero.",
        "simple": "Find where the slope is flat, then check if it is a bottom. For a rule you must follow, add the rule with a price lambda.",
        "real": "Finding the cheapest mix of two ingredients that still meets a fixed total weight.",
    },
    "exam": {
        "two": "Write the stationary condition (gradient = 0) and the value of the stationary point.",
        "three": "Write L, the partial derivative equations, and solve for one variable.",
        "seven": [
            "write f and the constraint",
            "write L = f - lambda g",
            "three partial derivatives, each as one line",
            "solve for lambda and then x1, x2",
            "check the constraint",
            "f value",
            "minimum test (second derivative or bordered Hessian)",
        ],
        "mistakes": [
            "forgetting dL/dlambda = 0, which is the constraint",
            "sign error in L (it is f minus lambda times g)",
            "not checking the constraint at the end",
        ],
    },
    "recall": {
        "short": [
            {
                "id": "u3-t1-s1",
                "marks": 2,
                "q": "State the Hessian test for a minimum of f(x, y) at a stationary point.",
                "a": "D = fxx fyy - fxy^2 > 0 and fxx > 0.",
            },
            {
                "id": "u3-t1-s2",
                "marks": 3,
                "q": "Write the Lagrangian for minimising f subject to g = 0, and the conditions.",
                "a": "L = f - lambda g; set dL/dx1 = dL/dx2 = dL/dlambda = 0.",
            },
            {
                "id": "u3-t1-s3",
                "marks": 2,
                "q": "What does the multiplier lambda mean at the optimum?",
                "a": "The rate of change of the optimal f with the constraint constant (df*/dc = lambda).",
            },
        ],
        "mcq": [
            {
                "id": "u3-t1-m1",
                "marks": 1,
                "q": "If D > 0 and fxx > 0 at a stationary point, the point is a",
                "options": ["maximum", "minimum", "saddle point", "no stationary point"],
                "answer": 1,
                "why": [
                    "A maximum needs fxx < 0.",
                    "Correct: D > 0 and fxx > 0 give a minimum.",
                    "A saddle has D < 0.",
                    "The point is stationary, so it exists.",
                ],
            },
            {
                "id": "u3-t1-m2",
                "marks": 1,
                "q": "For L = f - lambda g, the first step is to",
                "options": [
                    "set dL/dlambda = 0 only",
                    "set all partial derivatives of L to zero",
                    "set f = 0",
                    "compute the Hessian only",
                ],
                "answer": 1,
                "why": [
                    "The other partials are needed too.",
                    "Correct: all partials of L are set to zero.",
                    "f = 0 is not a condition here.",
                    "The Hessian is used later, for the test.",
                ],
            },
            {
                "id": "u3-t1-m3",
                "marks": 1,
                "q": "At a saddle point the Hessian determinant D is",
                "options": ["> 0", "= 0 always", "< 0", "undefined"],
                "answer": 2,
                "why": [
                    "D > 0 with fxx > 0 is a minimum.",
                    "D = 0 means the test is inconclusive, not a saddle.",
                    "Correct: D < 0 is a saddle.",
                    "D is always defined for a quadratic form.",
                ],
            },
        ],
    },
    "summary": {
        "takeaways": [
            "Stationary point: all partial derivatives equal zero.",
            "Hessian test for two variables: D = fxx fyy - fxy^2.",
            "D > 0 and fxx > 0 gives a minimum; D < 0 gives a saddle.",
            "Lagrange: L = f - lambda g, with all partials of L equal to zero.",
            "lambda is the rate at which the optimum changes with the constraint constant.",
        ],
        "oneMinute": "Set every partial derivative to zero, test with the Hessian, and for a constraint use L = f - lambda g and solve three equations. The third equation is the constraint itself.",
    },
}

TOPIC_2 = {
    "id": "u3-t2",
    "unit": "u3",
    "order": 2,
    "title": "Steepest descent and gradient descent",
    "priority": "high",
    "intro": {
        "what": "Walk downhill on f by moving along the negative gradient, with either the exact best step (steepest descent) or a fixed learning rate (gradient descent).",
        "why": "This is how the cost function of a machine learning model is minimised. Questions 25-3a, 23-3a, 22-3a, 24-3a, m26b-2 and 24-3b all use it.",
        "learn": [
            "write S = -grad f and the update",
            "find the exact step lambda* from df/dlambda = 0",
            "choose and judge a learning rate alpha",
            "name the variants: batch, SGD, mini-batch, momentum, Nesterov, AdaGrad, RMSProp, Adam",
        ],
    },
    "beginner": [
        {
            "h": "Direction and exact step",
            "body": [
                "The gradient points uphill, so the search direction is S = -g. For a quadratic, the exact step is lambda* = g^T g / g^T Q g, from setting df/dlambda = 0 along the line.",
            ],
        },
        {
            "h": "Fixed learning rate",
            "body": [
                "Gradient descent uses X_new = X - alpha grad f with a fixed alpha. Too big: overshoots or diverges. Too small: correct but slow. For f = w^2 + ..., the factor per step is 1 - 2 alpha, so you need 0 < alpha < 1.",
            ],
        },
    ],
    "figures": [],
    "definitions": {
        "dense": "Steepest descent moves along S = -grad f and picks the step lambda that minimises f along S. Gradient descent replaces the line search with a fixed learning rate alpha. Variants change how the gradient is computed or how the step is scaled.",
        "book": "S = -g. Exact step: lambda* = g^T g / g^T Q g. Fixed rate: X_new = X - alpha g. Converges for 0 < alpha < 1 on f = w^2 + ...",
        "simple": "Walk downhill. Either measure the best step on the slope, or take a fixed stride.",
        "real": "Walking down a hill in fog: you feel the slope, then decide how far to step.",
    },
    "exam": {
        "two": "Write S = -g and the update X_new = X + lambda S (or X - alpha g).",
        "three": "Write the gradient, lambda* or the factor per step, and the first iterate with f.",
        "seven": [
            "gradient vector",
            "direction S = -g",
            "exact step from df/dlambda = 0 (or fixed alpha)",
            "table of 3 to 5 iterations with f values",
            "grad = 0 solved for the limit point",
            "minimum value and a check (Hessian positive definite)",
            "comment on the learning rate or the zig-zag",
        ],
        "mistakes": [
            "moving along +g instead of -g",
            "using alpha where the exact step is asked (or the reverse)",
            "stopping after one iteration without the table or the limit",
            "forgetting f values in the table",
        ],
    },
    "recall": {
        "short": [
            {
                "id": "u3-t2-s1",
                "marks": 2,
                "q": "Write the steepest descent search direction.",
                "a": "S = -grad f, the direction of fastest decrease.",
            },
            {
                "id": "u3-t2-s2",
                "marks": 3,
                "q": "Give the exact step for a quadratic f and where it comes from.",
                "a": "lambda* = g^T g / g^T Q g, from df/dlambda = 0 along X + lambda S.",
            },
            {
                "id": "u3-t2-s3",
                "marks": 3,
                "q": "What happens if the fixed learning rate is too big?",
                "a": "It overshoots the minimum; the iterates oscillate or diverge.",
            },
        ],
        "mcq": [
            {
                "id": "u3-t2-m1",
                "marks": 1,
                "q": "The steepest descent direction at a point is",
                "options": ["+grad f", "-grad f", "the Hessian", "zero"],
                "answer": 1,
                "why": [
                    "+grad f points uphill.",
                    "Correct: -grad f points downhill, fastest.",
                    "The Hessian is a matrix, not a direction.",
                    "Zero means no movement.",
                ],
            },
            {
                "id": "u3-t2-m2",
                "marks": 1,
                "q": "With exact line search, consecutive steepest descent directions are",
                "options": ["parallel", "perpendicular", "equal", "opposite"],
                "answer": 1,
                "why": [
                    "Parallel would mean no zig-zag.",
                    "Correct: df/dlambda = 0 makes them perpendicular, hence the zig-zag.",
                    "Equal directions would not zig-zag.",
                    "Opposite directions would reverse the path.",
                ],
            },
            {
                "id": "u3-t2-m3",
                "marks": 1,
                "q": "Adam keeps running averages of",
                "options": [
                    "the gradient and its square",
                    "the Hessian only",
                    "the step size only",
                    "the data only",
                ],
                "answer": 0,
                "why": [
                    "Correct: first moment (gradient) and second moment (squared gradient).",
                    "Adam does not use the Hessian.",
                    "The step size alpha is fixed, not averaged.",
                    "Adam works on gradients, not the raw data.",
                ],
            },
        ],
    },
    "summary": {
        "takeaways": [
            "Steepest descent: S = -grad f, the fastest downhill direction.",
            "Exact step: lambda* = g^T g / g^T Q g from df/dlambda = 0.",
            "Fixed alpha: factor (1 - 2 alpha) on f = w^2 + ..., converges for 0 < alpha < 1.",
            "Exact line search gives perpendicular steps, which zig-zag on narrow valleys.",
            "Variants: batch, SGD, mini-batch (sample size); momentum, Nesterov, AdaGrad, RMSProp, Adam (step scaling).",
        ],
        "oneMinute": "Go against the gradient. Either take the best step on that line (lambda* = g^T g / g^T Q g) or a fixed step alpha. Check the learning rate: too big jumps out, too small is slow. The variants only change the gradient estimate or the step scaling.",
    },
}

with open(os.path.join(OUT, "topic-1.json"), "w", encoding="utf-8") as f:
    json.dump(TOPIC_1, f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, "topic-2.json"), "w", encoding="utf-8") as f:
    json.dump(TOPIC_2, f, ensure_ascii=False, indent=1)

print("wrote", OUT, "pyq", len(pyq), "unit", unit["id"], "topics 2")
