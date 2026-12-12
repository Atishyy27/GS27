"""Expand the 7 unit-3 (optimisation) solutions for a beginner.

Edits only solution["steps"] of each entry in ../units/u3/pyq-solutions.json.
Original steps are kept verbatim and in order; new steps are inserted:
  prefix  : "Question type" line + 1-3 "Basics you need" steps (before everything)
  before  : extra arithmetic placed before original step i
  after   : extra arithmetic placed after original step i
  tail    : "Final answer box" for numericals
answer, check, and every other key are not touched. The script prints a
before/after step count and checks that answer and check are unchanged.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "units", "u3", "pyq-solutions.json")


def S(say, latex=None):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


def assemble(orig, prefix, before, after, tail):
    for k in list(before) + list(after):
        assert 0 <= k < len(orig), k
    out = list(prefix)
    for i, st in enumerate(orig):
        out.extend(before.get(i, []))
        out.append(st)
        out.extend(after.get(i, []))
    out.extend(tail)
    return out


def final_box(answer):
    return [S("Final answer box: " + answer)]


# ---------------------------------------------------------------- 25-3a and 23-3a
# Same function, same start point, same original steps (checked in main()).
def steps_cauchy_25_3a(orig, answer):
    prefix = [
        S(r"Question type: Cauchy steepest descent with exact line search (two variables, quadratic f, starting point given). How to recognise it: the question says Cauchy's steepest descent, gives f in x1 and x2, and gives a starting point X1. Method in one line: g = grad f, S = -g, lambda* from df/dlambda = 0, X next = X + lambda* S, repeat until g = 0."),
        S(r"Basics you need (1 of 3): a partial derivative $\partial f/\partial x_1$ means differentiate with respect to x1 only and treat x2 as a fixed number. Rule: the derivative of $c\,x^n$ is $n\,c\,x^{n-1}$, and a term with no x1 gives 0. Example: $2x_1^2$ gives $4x_1$, and $2x_1x_2$ gives $2x_2$ because x2 is a constant here.",
          r"$$\frac{\partial}{\partial x_1}\left(2x_1^2+2x_1x_2\right)=4x_1+2x_2$$"),
        S(r"Basics you need (2 of 3): the gradient $g=\nabla f$ is the vector of the two partials. It points uphill, so the downhill direction is $S=-g$. Example: $f=x^2$ at $x=2$ has slope 4, so the step $-4$ goes left, towards 0.",
          r"$$g=\nabla f=\left(\frac{\partial f}{\partial x_1},\frac{\partial f}{\partial x_2}\right),\qquad S=-g$$"),
        S(r"Basics you need (3 of 3): lambda is how far you walk along S. Put $X+\lambda S$ into f and expand: you get one function of lambda. Its lowest point is where its slope is zero, $df/d\lambda=0$. Example: $f(\lambda)=\lambda^2-2\lambda$ gives $df/d\lambda=2\lambda-2=0$, so $\lambda=1$.",
          r"$$\frac{df}{d\lambda}=0$$"),
    ]
    before = {
        1: [S(r"Plug $X_1=(0,0)$ into the two partials. First: $1+4(0)+2(0)=1$. Second: $-1+2(0)+2(0)=-1$. So $g_1=(1,-1)$.")],
        2: [S(r"The line through $X_1$ in direction $S_1$ is $X_1+\lambda S_1=(0,0)+\lambda(-1,1)=(-\lambda,\lambda)$. So $x_1=-\lambda$ and $x_2=\lambda$ go into f.")],
        4: [S(r"New point: $X_2=X_1+\lambda_1^*S_1=(0,0)+1\cdot(-1,1)=(-1,1)$.")],
        5: [S(r"Gradient at $X_2=(-1,1)$. First partial: $1+4(-1)+2(1)=1-4+2=-1$. Second partial: $-1+2(-1)+2(1)=-1-2+2=-1$. So $g_2=(-1,-1)$.")],
        6: [
            S(r"Why $\lambda^*=g^Tg/g^TQg$ for a quadratic f: exactly, $f(X+d)=f(X)+g^Td+\tfrac12 d^TQd$. With $d=\lambda S=-\lambda g$ this is $f(X)-\lambda g^Tg+\tfrac12\lambda^2 g^TQg$. Setting the derivative to zero gives $-g^Tg+\lambda g^TQg=0$.",
              r"$$\frac{df}{d\lambda}=-g^Tg+\lambda\,g^TQg=0\ \Rightarrow\ \lambda^*=\frac{g^Tg}{g^TQg}$$"),
            S(r"Iteration 2 numbers: $S_2=-g_2=(1,1)$. $g_2^Tg_2=(-1)^2+(-1)^2=2$. $Qg_2=\begin{pmatrix}4&2\\2&2\end{pmatrix}\begin{pmatrix}-1\\-1\end{pmatrix}=\begin{pmatrix}-6\\-4\end{pmatrix}$. $g_2^TQg_2=(-1)(-6)+(-1)(-4)=10$.")],
        7: [S(r"Put $\lambda_2^*=0.2$ into the update: $X_3=X_2+0.2\,S_2=(-1,1)+0.2(1,1)=(-0.8,\ 1.2)$.")],
        8: [S(r"Gradient at $X_3=(-0.8,1.2)$. First partial: $1+4(-0.8)+2(1.2)=1-3.2+2.4=0.2$. Second partial: $-1+2(-0.8)+2(1.2)=-1-1.6+2.4=-0.2$. So $g_3=(0.2,-0.2)$ and $S_3=(-0.2,0.2)$.")],
        9: [S(r"New point: $X_4=X_3+1\cdot S_3=(-0.8-0.2,\ 1.2+0.2)=(-1,\ 1.4)$.")],
        10: [S(r"Gradient at $X_4=(-1,1.4)$. First partial: $1+4(-1)+2(1.4)=1-4+2.8=-0.2$. Second partial: $-1+2(-1)+2(1.4)=-1-2+2.8=-0.2$. So $g_4=(-0.2,-0.2)$ and $S_4=(0.2,0.2)$. Then $g_4^Tg_4=0.04+0.04=0.08$, $Qg_4=(4(-0.2)+2(-0.2),\ 2(-0.2)+2(-0.2))=(-1.2,-0.8)$, and $g_4^TQg_4=0.24+0.16=0.4$.")],
        11: [S(r"New point: $X_5=X_4+0.2\,S_4=(-1+0.04,\ 1.4+0.04)=(-0.96,\ 1.44)$.")],
        13: [S(r"The iterates approach the point where the gradient is zero. Solve the two partials exactly.")],
    }
    after = {
        0: [
            S(r"Term by term for $\partial f/\partial x_1$: the term $x_1$ gives 1; $-x_2$ gives 0; $2x_1^2$ gives $4x_1$; $2x_1x_2$ gives $2x_2$; $x_2^2$ gives 0. Add them: $1+4x_1+2x_2$.",
              r"$$\frac{\partial f}{\partial x_1}=1+4x_1+2x_2$$"),
            S(r"Term by term for $\partial f/\partial x_2$: $-x_2$ gives $-1$; $2x_1x_2$ gives $2x_1$; $x_2^2$ gives $2x_2$; the others give 0. Add them: $-1+2x_1+2x_2$.",
              r"$$\frac{\partial f}{\partial x_2}=-1+2x_1+2x_2$$"),
        ],
        2: [S(r"Expand term by term with $x_1=-\lambda$, $x_2=\lambda$: $x_1\to-\lambda$; $-x_2\to-\lambda$; $2x_1^2\to2\lambda^2$; $2x_1x_2\to2(-\lambda)(\lambda)=-2\lambda^2$; $x_2^2\to\lambda^2$. Add: $-\lambda-\lambda+2\lambda^2-2\lambda^2+\lambda^2=\lambda^2-2\lambda$.")],
        3: [S(r"Check that this lambda is the lowest point: $f(0)=0$, $f(1)=-1$, $f(2)=0$. So $\lambda=1$ gives the smallest value of f along the line.")],
        4: [S(r"Check $f(X_2)$ term by term with $x_1=-1$, $x_2=1$: $x_1=-1$; $-x_2=-1$; $2x_1^2=2$; $2x_1x_2=-2$; $x_2^2=1$. Sum: $-1-1+2-2+1=-1$.")],
        6: [S(r"$Qg_2$ and $g_2^TQg_2$ use the Hessian $Q=\begin{pmatrix}4&2\\2&2\end{pmatrix}$, which is the same at every point because f is quadratic.")],
        7: [S(r"Check $f(X_3)$ term by term with $x_1=-0.8$, $x_2=1.2$: $x_1=-0.8$; $-x_2=-1.2$; $2x_1^2=1.28$; $2x_1x_2=-1.92$; $x_2^2=1.44$. Sum: $-0.8-1.2+1.28-1.92+1.44=-1.2$.")],
        9: [S(r"Check $f(X_4)$ term by term with $x_1=-1$, $x_2=1.4$: $x_1=-1$; $-x_2=-1.4$; $2x_1^2=2$; $2x_1x_2=-2.8$; $x_2^2=1.96$. Sum: $-1-1.4+2-2.8+1.96=-1.24$.")],
        11: [S(r"Check $f(X_5)$ term by term with $x_1=-0.96$, $x_2=1.44$: $x_1=-0.96$; $-x_2=-1.44$; $2x_1^2=1.8432$; $2x_1x_2=-2.7648$; $x_2^2=2.0736$. Sum: $-2.4+1.8432-2.7648+2.0736=-1.248$.")],
        13: [S(r"Why subtract: the $2x_2$ terms are the same in both equations, so they cancel. Eq 1 minus Eq 2: $(1+4x_1+2x_2)-(-1+2x_1+2x_2)=2+2x_1$.")],
        14: [S(r"Check in Eq 1: $1+4(-1)+2(1.5)=1-4+3=0$. So $X^*=(-1,\ 1.5)$ satisfies both equations.")],
        16: [S(r"Hessian: the matrix of second partials. $\partial^2 f/\partial x_1^2=4$ (from $2x_1^2$); $\partial^2 f/\partial x_1\partial x_2=2$ (from $2x_1x_2$); $\partial^2 f/\partial x_2^2=2$ (from $x_2^2$). So $Q=\begin{pmatrix}4&2\\2&2\end{pmatrix}$.")],
    }
    # Step 15 value term by term goes just before the original value step.
    before[15] = [S(r"Put $(-1,\ 1.5)$ into f term by term: $x_1=-1$; $-x_2=-1.5$; $2x_1^2=2$; $2x_1x_2=-3$; $x_2^2=2.25$. Sum: $-1-1.5+2-3+2.25=-1.25$.")]
    before[16] = [S(r"Positive definite test for two variables: the first entry of Q is $>0$ and $\det Q>0$. Here $4>0$ and $\det Q=4\cdot2-2\cdot2=4>0$, so the stationary point is a minimum.")]
    before[13] = [S(r"Iterates approach the point where the gradient is zero. Solve the two partials exactly.")]
    # merge: before[13] already set above; keep one entry
    before.pop(13, None)
    before[13] = [S(r"The iterates approach the point where the gradient is zero. Solve the two partials exactly.")]
    return assemble(orig, prefix, before, after, final_box(answer))


# ---------------------------------------------------------------- 22-3a
def steps_22_3a(orig, answer):
    prefix = [
        S(r"Question type: Cauchy steepest descent with exact line search (two variables, quadratic F with a cross term $-5x_1x_2$, starting point given). How to recognise it: the question says Cauchy's steepest descent, gives F in x1 and x2, and gives a starting point X1. Method in one line: g = grad F, S = -g, lambda* = g^Tg/g^TQg, X next = X + lambda* S, repeat, then solve grad F = 0 for the limit."),
        S(r"Basics you need (1 of 3): a partial derivative treats the other variable as a fixed number. Example: $\partial(4x_1^2)/\partial x_1=8x_1$; $\partial(-5x_1x_2)/\partial x_1=-5x_2$; $\partial(-8x_1)/\partial x_1=-8$; and $3x_2^2$ has no $x_1$, so it gives 0.",
          r"$$\frac{\partial}{\partial x_1}\left(4x_1^2-5x_1x_2-8x_1\right)=8x_1-5x_2-8$$"),
        S(r"Basics you need (2 of 3): the gradient g is the vector of partials and points uphill, so $S=-g$ points downhill. The step lambda is how far to walk along S. Put $F(X+\lambda S)$ into the expansion and set its slope in lambda to zero. For a quadratic with $S=-g$ this gives the exact step.",
          r"$$\frac{dF}{d\lambda}=-g^Tg+\lambda\,g^TQg=0\ \Rightarrow\ \lambda^*=\frac{g^Tg}{g^TQg}$$"),
        S(r"Basics you need (3 of 3): the Hessian Q is the matrix of second partials. For F: $\partial^2F/\partial x_1^2=8$, $\partial^2F/\partial x_1\partial x_2=-5$, $\partial^2F/\partial x_2^2=6$. So Q is the same matrix at every point, because F is quadratic.",
          r"$$Q=\begin{pmatrix}8&-5\\-5&6\end{pmatrix}$$"),
    ]
    before = {
        1: [S(r"Put $S=-g$ and $X+\lambda S=X-\lambda g$ into the expansion of F. With $d=-\lambda g$: $F(X+d)=F(X)+g^Td+\tfrac12 d^TQd$ becomes $F(X)-\lambda g^Tg+\tfrac12\lambda^2 g^TQg$.")],
        2: [S(r"Plug $X_1=(0,0)$ into the partials: $8(0)-5(0)-8=-8$ and $6(0)-5(0)=0$. So $g_1=(-8,0)$ and $S_1=(8,0)$.",
              r"$$g_1=(-8,\ 0)$$")],
        3: [S(r"New point: $X_2=X_1+0.125\,S_1=(0,0)+0.125(8,0)=(1,0)$.")],
        4: [S(r"Gradient at $X_2=(1,0)$. First: $8(1)-5(0)-8=0$. Second: $6(0)-5(1)=-5$. So $g_2=(0,-5)$, $S_2=(0,5)$ and $g_2^Tg_2=25$.")],
        5: [S(r"New point: $X_3=X_2+\tfrac16 S_2=(1,0)+\tfrac16(0,5)=(1,\ \tfrac56)$.")],
        6: [
            S(r"Gradient at $X_3=(1,\tfrac56)$. First: $8(1)-5(\tfrac56)-8=-\tfrac{25}{6}$. Second: $6(\tfrac56)-5(1)=0$. So $g_3=(-\tfrac{25}{6},\,0)$ and $S_3=(\tfrac{25}{6},\,0)$. Then $g_3^Tg_3=\tfrac{625}{36}$."),
            S(r"$Qg_3=\begin{pmatrix}8&-5\\-5&6\end{pmatrix}\begin{pmatrix}-\frac{25}{6}\\0\end{pmatrix}=\begin{pmatrix}-\frac{100}{3}\\\frac{125}{6}\end{pmatrix}$, so $g_3^TQg_3=\tfrac{25}{6}\cdot\tfrac{100}{3}=\tfrac{1250}{9}$."),
        ],
        7: [S(r"New point: $X_4=X_3+\tfrac18 S_3=(1,\tfrac56)+\tfrac18(\tfrac{25}{6},0)=(\tfrac{73}{48},\tfrac56)$. First coordinate: $1+\tfrac{25}{48}=\tfrac{73}{48}$.")],
        8: [S(r"Gradient at $X_4=(\tfrac{73}{48},\tfrac56)$. First: $8\cdot\tfrac{73}{48}-5\cdot\tfrac56-8=\tfrac{73}{6}-\tfrac{25}{6}-8=8-8=0$. Second: $6\cdot\tfrac56-5\cdot\tfrac{73}{48}=5-\tfrac{365}{48}=-\tfrac{125}{48}$. So $g_4=(0,-\tfrac{125}{48})$.")],
        9: [S(r"New point: second coordinate $\tfrac56+\tfrac16\cdot\tfrac{125}{48}=\tfrac{240}{288}+\tfrac{125}{288}=\tfrac{365}{288}$. First coordinate stays $\tfrac{73}{48}$ because $S_4$ has no $x_1$ part. So $X_5=(\tfrac{73}{48},\tfrac{365}{288})$.")],
        12: [S(r"Is the limit a minimum? Q has first entry $8>0$ and $\det Q=8\cdot6-(-5)(-5)=48-25=23>0$. So Q is positive definite and the stationary point is a minimum.")],
        13: [
            S(r"Value at the limit, term by term, with $x_1=\tfrac{48}{23}$, $x_2=\tfrac{40}{23}$: $4(\tfrac{48}{23})^2=\tfrac{9216}{529}$; $3(\tfrac{40}{23})^2=\tfrac{4800}{529}$; $-5(\tfrac{48}{23})(\tfrac{40}{23})=-\tfrac{9600}{529}$; $-8(\tfrac{48}{23})=-\tfrac{8832}{529}$.",
              r"$$F^*=\frac{9216+4800-9600-8832}{529}$$"),
            S(r"Add the numerators: $9216+4800-9600-8832=-4416$. And $-4416/529=-192/23$, since $4416=192\cdot23$ and $529=23^2$."),
        ],
    }
    after = {
        0: [
            S(r"Term by term for $\partial F/\partial x_1$: $4x_1^2\to8x_1$; $-5x_1x_2\to-5x_2$; $-8x_1\to-8$; $3x_2^2\to0$. Sum: $8x_1-5x_2-8$.",
              r"$$\frac{\partial F}{\partial x_1}=8x_1-5x_2-8$$"),
            S(r"Term by term for $\partial F/\partial x_2$: $3x_2^2\to6x_2$; $-5x_1x_2\to-5x_1$; the others give 0. Sum: $6x_2-5x_1$.",
              r"$$\frac{\partial F}{\partial x_2}=6x_2-5x_1$$"),
        ],
        3: [S(r"Check $F(X_2)$ term by term with $x_1=1$, $x_2=0$: $4(1)^2=4$; $3(0)^2=0$; $-5(1)(0)=0$; $-8(1)=-8$. Sum: $4-8=-4$.")],
        4: [S(r"$Qg_2=\begin{pmatrix}8&-5\\-5&6\end{pmatrix}\begin{pmatrix}0\\-5\end{pmatrix}=\begin{pmatrix}25\\-30\end{pmatrix}$, so $g_2^TQg_2=0\cdot25+(-5)(-30)=150$.")],
        5: [S(r"Check $F(X_3)$ term by term with $x_1=1$, $x_2=\tfrac56$: $4(1)=4$; $3(\tfrac56)^2=\tfrac{25}{12}$; $-5(1)(\tfrac56)=-\tfrac{25}{6}$; $-8(1)=-8$. Sum: $4+\tfrac{25}{12}-\tfrac{50}{12}-8=-\tfrac{73}{12}$.")],
        7: [S(r"Check $F(X_4)$ term by term with $x_1=\tfrac{73}{48}\approx1.5208$, $x_2=\tfrac56\approx0.8333$: $4x_1^2=9.25174$; $3x_2^2=2.08333$; $-5x_1x_2=-6.33681$; $-8x_1=-12.16667$. Sum: $-7.16841$, which rounds to $-7.1684$.")],
        9: [S(r"Check $F(X_5)$ term by term with $x_1\approx1.5208$, $x_2=\tfrac{365}{288}\approx1.2674$: $4x_1^2=9.25174$; $3x_2^2=4.81861$; $-5x_1x_2=-9.63723$; $-8x_1=-12.16667$. Sum: $-7.73354$, which rounds to $-7.7335$.")],
        11: [S(r"Get $x_1$ from Eq B: $x_1=\tfrac65x_2=\tfrac65\cdot\tfrac{40}{23}=\tfrac{48}{23}$. Check Eq A: $8\cdot\tfrac{48}{23}-5\cdot\tfrac{40}{23}=\tfrac{384-200}{23}=\tfrac{184}{23}=8$.")],
    }
    return assemble(orig, prefix, before, after, final_box(answer))


# ---------------------------------------------------------------- 24-3a
def steps_24_3a(orig, answer):
    prefix = [
        S(r"Question type: gradient descent with a fixed learning rate alpha (called Cauchy steepest descent in the question, but alpha is given, so there is no line search). How to recognise it: the question gives a learning rate or several alpha values, and a function of w1, w2 and a starting point. Method in one line: W next = W - alpha * grad f; for this f every step multiplies W by (1 - 2 alpha)."),
        S(r"Basics you need (1 of 3): partial derivatives of $f=w_1^2+w_2^2+4$. Differentiate in $w_1$ and treat $w_2$ as a constant: $w_1^2\to2w_1$; $w_2^2\to0$; $4\to0$. So $\partial f/\partial w_1=2w_1$, and in the same way $\partial f/\partial w_2=2w_2$.",
          r"$$\nabla f=\left(\frac{\partial f}{\partial w_1},\frac{\partial f}{\partial w_2}\right)=(2w_1,\,2w_2)$$"),
        S(r"Basics you need (2 of 3): gradient descent moves against the gradient, $W_{new}=W-\alpha\nabla f$. The learning rate alpha is how big each step is. Example: $f=x^2$ at $x=3$ has gradient 6; with $\alpha=0.1$ the new point is $3-0.1\cdot6=2.4$.",
          r"$$W_{new}=W-\alpha\,\nabla f(W)$$"),
        S(r"Basics you need (3 of 3): for this f the update is $W-\alpha(2W)=(1-2\alpha)W$. Every step multiplies W by the same factor $1-2\alpha$. If that factor has size below 1, W shrinks towards $(0,0)$; if its size is 1 or more, it does not.",
          r"$$W_{new}=(1-2\alpha)\,W$$"),
    ]
    before = {
        3: [S(r"Case $\alpha=2$. Factor $1-2(2)=1-4=-3$. $W_2=-3\cdot(3,1)=(-9,-3)$. Value: $f(W_2)=(-9)^2+(-3)^2+4=81+9+4=94$.")],
        4: [S(r"Case $\alpha=1$. Factor $1-2=-1$. $W_2=-1\cdot(3,1)=(-3,-1)$, and $f(W_2)=9+1+4=14$.")],
        5: [S(r"Case $\alpha=0.1$. Factor $1-2(0.1)=0.8$. $W_2=0.8\cdot(3,1)=(2.4,\ 0.8)$. Value: $f(W_2)=2.4^2+0.8^2+4=5.76+0.64+4=10.4$.")],
        6: [S(r"Case $\alpha=0.5$. Factor $1-2(0.5)=0$. $W_2=0\cdot(3,1)=(0,0)$, and $f(W_2)=0+0+4=4$. Then $W_3=W_4=(0,0)$ with $f=4$.")],
        10: [S(r"How slowly $0.8^k$ shrinks: $0.8^2=0.64$; $0.8^{10}\approx0.107$; $0.8^{20}\approx0.0115$. So after 20 steps W is still about 1.15 percent of its start.")],
        12: [S(r"Exact line search would pick $\lambda^*=g^Tg/g^TQg$ here. At $W_1=(3,1)$: $\nabla f=(6,2)$, so $g^Tg=36+4=40$. Hessian $Q=\begin{pmatrix}2&0\\0&2\end{pmatrix}$, so $Qg=(12,4)$ and $g^TQg=6\cdot12+2\cdot4=80$.")],
        13: [S(r"Solve the two inequalities: $1-2\alpha<1$ gives $\alpha>0$, and $1-2\alpha>-1$ gives $\alpha<1$.")],
    }
    after = {
        0: [S(r"Term by term: in $w_1^2+w_2^2+4$ the $w_1^2$ gives $2w_1$, and the other two terms give 0. So $\partial f/\partial w_1=2w_1$; likewise $\partial f/\partial w_2=2w_2$.")],
        1: [S(r"Each coordinate separately: $w_1\to w_1-\alpha(2w_1)=(1-2\alpha)w_1$ and $w_2\to(1-2\alpha)w_2$. Both use the same factor, so after $k$ updates $W_{k+1}=(1-2\alpha)^k\,W_1$.")],
        2: [S(r"Check: $f(W_1)=3^2+1^2+4=9+1+4=14$.")],
        3: [S(r"Next two for $\alpha=2$: $W_3=-3(-9,-3)=(27,9)$, $f=27^2+9^2+4=729+81+4=814$. $W_4=-3(27,9)=(-81,-27)$, $f=81^2+27^2+4=6561+729+4=7294$.")],
        4: [S(r"For $\alpha=1$: $W_3=-1\cdot(-3,-1)=(3,1)$ and $W_4=(-3,-1)$ again. The point flips sign each step and f stays 14.")],
        5: [S(r"Next two for $\alpha=0.1$: $W_3=0.8(2.4,0.8)=(1.92,0.64)$, $f=3.6864+0.4096+4=8.096$. $W_4=0.8(1.92,0.64)=(1.536,0.512)$, $f=2.359296+0.262144+4=6.62144$, which rounds to 6.6214.")],
    }
    return assemble(orig, prefix, before, after, final_box(answer))


# ---------------------------------------------------------------- 24-3b (theory)
def steps_24_3b(orig):
    prefix = [
        S(r"Question type: theory, 14 marks. How to recognise it: no numbers to compute; the words are discuss, principle, explain, or what are the variants. Method in one line: say the direction (negative gradient), the step (exact line search or fixed alpha), the stopping rule, then the variants with one update formula each."),
        S(r"How to write it for 14 marks: definition line, then 8-12 points, update formula per variant, one diagram (contour zig-zag), one closing line."),
        S(r"Definition line to write first: Steepest descent is an iterative method that moves along the negative gradient, taking the best step on that line, until the gradient is zero."),
        S(r"Basics you need (1 of 2): the gradient $\nabla f$ is the vector of partial derivatives and points uphill, the direction in which f grows fastest. Example: $f=x_1^2+2x_2^2$ has $\nabla f=(2x_1,4x_2)$, so at $(1,1)$ it is $(2,4)$.",
          r"$$\nabla f=\left(\frac{\partial f}{\partial x_1},\frac{\partial f}{\partial x_2}\right)$$"),
        S(r"Basics you need (2 of 2): downhill is the opposite direction, $S=-\nabla f$. Walking along S by a distance lambda gives $X+\lambda S$. The best lambda is where f along that line stops falling, $df/d\lambda=0$."),
    ]
    after = {
        4: [S(r"Diagram to draw (one picture, about a minute): draw 3 or 4 closed ovals for the contours of f, shaped like a long narrow valley. Mark the start point on the outer oval. Draw short arrows, each perpendicular to the oval it leaves, zig-zagging across the valley towards the centre. Label the centre $X^*$.")],
        13: [S(r"Closing line to write: Steepest descent takes the exact best step along the negative gradient; gradient descent fixes the step, and the variants change the gradient estimate or the step scaling.")],
    }
    return assemble(orig, prefix, {}, after, [])


# ---------------------------------------------------------------- 22-3b
def steps_22_3b(orig, answer):
    prefix = [
        S(r"Question type: Lagrange multipliers (minimise f with one equality constraint). How to recognise it: the words subjected to or subject to followed by an equation, and f in x1 and x2. Method in one line: write L = f - lambda(constraint), set all three partials of L to zero, solve, then check the constraint and the nature of the point."),
        S(r"Basics you need (1 of 3): a partial derivative treats the other variables as constants. Example: $\partial(2x_1^2)/\partial x_1=4x_1$, and $4x_2^2$ has no $x_1$, so it gives 0. Likewise $\partial(4x_2^2)/\partial x_2=8x_2$.",
          r"$$\frac{\partial}{\partial x_1}(2x_1^2)=4x_1,\qquad \frac{\partial}{\partial x_2}(4x_2^2)=8x_2$$"),
        S(r"Basics you need (2 of 3): write the constraint as $g=0$; here $g=3x_1+2x_2-12$. The Lagrangian is $L=f-\lambda g$. At a constrained minimum the gradient of f is parallel to the gradient of g, and setting all partials of L to zero writes that down. The partial with respect to lambda gives back the constraint.",
          r"$$L=f-\lambda g,\qquad \frac{\partial L}{\partial x_1}=\frac{\partial L}{\partial x_2}=\frac{\partial L}{\partial \lambda}=0$$"),
        S(r"Basics you need (3 of 3): after you put the constraint into f, f has one variable. A positive second derivative means a minimum (bowl shape). Example: $x^2$ has second derivative 2, which is positive.",
          r"$$\frac{d^2}{dx^2}(x^2)=2>0$$"),
    ]
    before = {
        1: [S(r"Term by term for $\partial L/\partial x_1$, with $L=2x_1^2+4x_2^2-\lambda(3x_1+2x_2-12)$: $2x_1^2\to4x_1$; $4x_2^2\to0$; $-3\lambda x_1\to-3\lambda$; $-2\lambda x_2\to0$; $+12\lambda\to0$. Sum: $4x_1-3\lambda$.")],
        2: [S(r"Term by term for $\partial L/\partial x_2$: $4x_2^2\to8x_2$; $-2\lambda x_2\to-2\lambda$; the others give 0. Sum: $8x_2-2\lambda$.",
              r"$$\frac{\partial L}{\partial x_2}=8x_2-2\lambda$$")],
        3: [S(r"$\partial L/\partial\lambda=-(3x_1+2x_2-12)$. Setting it to zero gives $3x_1+2x_2=12$, the original constraint.",
              r"$$\frac{\partial L}{\partial \lambda}=-(3x_1+2x_2-12)=0$$")],
        4: [S(r"Values: $x_1=\tfrac34\cdot\tfrac{48}{11}=\tfrac{144}{44}=\tfrac{36}{11}$; $x_2=\tfrac14\cdot\tfrac{48}{11}=\tfrac{48}{44}=\tfrac{12}{11}$.")],
        6: [S(r"Value of f term by term: $2x_1^2=2\cdot\tfrac{1296}{121}=\tfrac{2592}{121}$; $4x_2^2=4\cdot\tfrac{144}{121}=\tfrac{576}{121}$. Add: $\tfrac{3168}{121}$.",
              r"$$f=\frac{2592}{121}+\frac{576}{121}=\frac{3168}{121}$$")],
        7: [S(r"Eliminate $x_2$ with the constraint: $2x_2=12-3x_1$, so $x_2=\tfrac{12-3x_1}{2}$. Then $4x_2^2=4\cdot\tfrac{(12-3x_1)^2}{4}=(12-3x_1)^2$.")],
        8: [S(r"Slope of the one-variable f: $\frac{df}{dx_1}=22x_1-72$. Set it to zero: $x_1=\tfrac{72}{22}=\tfrac{36}{11}$, the same value as before.")],
        9: [S(r"Bordered Hessian: the constraint gradients (3 and 2) go on the border, and the second partials of f go in the middle: $f_{11}=4$ (from $2x_1^2$), $f_{12}=0$, $f_{22}=8$ (from $4x_2^2$).",
              r"$$\begin{pmatrix}0&3&2\\3&4&0\\2&0&8\end{pmatrix}$$")],
    }
    after = {
        3: [S(r"Multiply out: $3\left(\tfrac34\lambda\right)+2\left(\tfrac14\lambda\right)=\tfrac94\lambda+\tfrac12\lambda=\tfrac{11}{4}\lambda$. Set it equal to 12, then multiply both sides by $\tfrac{4}{11}$: $\lambda=\tfrac{48}{11}$.")],
        5: [S(r"Numerical check: $3(3.2727)+2(1.0909)=9.8182+2.1818=12$.")],
        7: [S(r"Expand $(12-3x_1)^2=144-72x_1+9x_1^2$. So $f=2x_1^2+9x_1^2-72x_1+144=11x_1^2-72x_1+144$.")],
        9: [S(r"Expand the determinant along the first row: $0\cdot32-3\cdot(3\cdot8-0\cdot2)+2\cdot(3\cdot0-4\cdot2)=-72-16=-88$. Rule for two variables with one constraint: a determinant below zero means a minimum.")],
    }
    return assemble(orig, prefix, before, after, final_box(answer))


# ---------------------------------------------------------------- m26b-2
def steps_m26b_2(orig, answer):
    prefix = [
        S(r"Question type: gradient descent with a fixed learning rate alpha = 0.1 (MST numerical). How to recognise it: a learning rate alpha given as a number, a function of x1 and x2, and a starting point. Method in one line: X next = X - alpha * grad f, repeat for the iterations asked, then find the limit where grad f = 0."),
        S(r"Basics you need (1 of 3): partial derivatives. $\partial(x_1^2)/\partial x_1=2x_1$, and $\partial(2x_2^2)/\partial x_2=4x_2$. The other variable's term gives 0 when you differentiate.",
          r"$$\nabla f=\left(\frac{\partial}{\partial x_1}(x_1^2+2x_2^2),\ \frac{\partial}{\partial x_2}(x_1^2+2x_2^2)\right)=(2x_1,\,4x_2)$$"),
        S(r"Basics you need (2 of 3): one gradient descent step is $X_{new}=X-\alpha\nabla f(X)$. Example: $f=x^2$ at $x=3$ has slope 6; with $\alpha=0.1$ the new point is $3-0.6=2.4$.",
          r"$$X_{new}=X-\alpha\,\nabla f(X)$$"),
        S(r"Basics you need (3 of 3): each coordinate gets its own factor. For $x_1$: $x_1-0.1(2x_1)=0.8x_1$. For $x_2$: $x_2-0.1(4x_2)=0.6x_2$. So each step scales $x_1$ by 0.8 and $x_2$ by 0.6, and both shrink to 0.",
          r"$$x_1\to(1-0.2)\,x_1=0.8\,x_1,\qquad x_2\to(1-0.4)\,x_2=0.6\,x_2$$"),
    ]
    before = {
        2: [S(r"Iteration 1 gradient at $X_1=(1,2)$: $\nabla f=(2\cdot1,\ 4\cdot2)=(2,8)$. Update: $X_2=(1-0.1\cdot2,\ 2-0.1\cdot8)=(1-0.2,\ 2-0.8)=(0.8,\ 1.2)$.")],
        3: [S(r"Iteration 2 gradient at $X_2=(0.8,1.2)$: $\nabla f=(2\cdot0.8,\ 4\cdot1.2)=(1.6,\ 4.8)$. Update: $X_3=(0.8-0.16,\ 1.2-0.48)=(0.64,\ 0.72)$.")],
        4: [S(r"Iteration 3 gradient at $X_3=(0.64,0.72)$: $\nabla f=(1.28,\ 2.88)$. Update: $X_4=(0.64-0.128,\ 0.72-0.288)=(0.512,\ 0.432)$.")],
        5: [S(r"Iteration 4 gradient at $X_4=(0.512,0.432)$: $\nabla f=(1.024,\ 1.728)$. Update: $X_5=(0.512-0.1024,\ 0.432-0.1728)=(0.4096,\ 0.2592)$.")],
        7: [S(r"Why the pattern holds: $x_1$ goes $1, 0.8, 0.64, 0.512, 0.4096$, each equal to 0.8 times the one before, so $x_1=0.8^{k-1}$. $x_2$ goes $2, 1.2, 0.72, 0.432, 0.2592$, each equal to 0.6 times the one before, so $x_2=2(0.6)^{k-1}$.")],
        8: [S(r"Minimum test: the gradient $(2x_1,4x_2)$ is zero at $(0,0)$. The Hessian is $Q=\begin{pmatrix}2&0\\0&4\end{pmatrix}$; its first entry $2>0$ and $\det Q=8>0$, so $(0,0)$ is a minimum.")],
    }
    after = {
        0: [S(r"Term by term: $\partial(x_1^2)/\partial x_1=2x_1$ and $\partial(2x_2^2)/\partial x_2=4x_2$. There are no cross terms in this f.")],
        1: [S(r"Each coordinate separately: $x_1-0.1(2x_1)=x_1-0.2x_1=0.8x_1$; $x_2-0.1(4x_2)=x_2-0.4x_2=0.6x_2$.")],
        2: [S(r"Check $f(X_2)$ term by term: $x_1^2=0.8^2=0.64$; $2x_2^2=2(1.2)^2=2(1.44)=2.88$. Sum: $0.64+2.88=3.52$.")],
        3: [S(r"Check $f(X_3)$: $0.64^2=0.4096$; $2(0.72)^2=2(0.5184)=1.0368$. Sum: $1.4464$.")],
        4: [S(r"Check $f(X_4)$: $0.512^2=0.262144$; $2(0.432)^2=2(0.186624)=0.373248$. Sum: $0.635392$, which rounds to $0.6354$.")],
        5: [S(r"Check $f(X_5)$: $0.4096^2=0.16777216$; $2(0.2592)^2=0.13436928$. Sum: $0.30214$, which rounds to $0.3021$.")],
    }
    return assemble(orig, prefix, before, after, final_box(answer))


# ---------------------------------------------------------------- main
def count_numerical_steps(d):
    return {k: len(v["solution"]["steps"]) for k, v in d.items()}


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)
    original = copy.deepcopy(d)
    before_counts = count_numerical_steps(d)

    # 23-3a and 25-3a must be the same question with the same original steps.
    s25 = d["25-3a"]["solution"]["steps"]
    s23 = d["23-3a"]["solution"]["steps"]
    assert [x["say"] for x in s25] == [x["say"] for x in s23]
    assert [x.get("latex") for x in s25] == [x.get("latex") for x in s23]
    assert d["25-3a"]["solution"]["answer"] == d["23-3a"]["solution"]["answer"]

    jobs = {
        "25-3a": lambda s, a: steps_cauchy_25_3a(s, a),
        "23-3a": lambda s, a: steps_cauchy_25_3a(s, a),
        "22-3a": steps_22_3a,
        "24-3a": steps_24_3a,
        "24-3b": lambda s, a: steps_24_3b(s),
        "22-3b": steps_22_3b,
        "m26b-2": steps_m26b_2,
    }
    for key, fn in jobs.items():
        sol = d[key]["solution"]
        orig = sol["steps"]
        ans = sol.get("answer", "")
        sol["steps"] = fn(orig, ans)

    answers_ok = all(
        d[k]["solution"]["answer"] == original[k]["solution"]["answer"]
        and d[k].get("check") == original[k].get("check")
        for k in d
    )
    # Original step text must survive in order (we only inserted).
    for k in d:
        new_texts = [x["say"] for x in d[k]["solution"]["steps"]]
        for old in original[k]["solution"]["steps"]:
            assert old["say"] in new_texts, (k, old["say"][:60])

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    after_counts = count_numerical_steps(d)
    for k in d:
        print(f"{k}: steps {before_counts[k]} -> {after_counts[k]}")
    avg_b = sum(before_counts.values()) / len(before_counts)
    avg_a = sum(after_counts.values()) / len(after_counts)
    print(f"average steps before {avg_b:.2f} after {avg_a:.2f}")
    print("answers unchanged:", answers_ok)


if __name__ == "__main__":
    main()
