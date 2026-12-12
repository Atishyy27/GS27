"""Convert plain-text maths in units/u3/pyq-solutions.json to inline LaTeX ($...$, KaTeX syntax).

  PYTHONIOENCODING=utf-8 python packs/ME46327/tools/latexify_u3.py

Formatting only. Every string is an exact (old -> new) pair below. The script asserts:
  - every old string is found (a miss means the source changed or the script already ran);
  - the numbers in each changed string are identical before and after, in order;
  - no odd number of $ in any changed string;
  - "check", "topic", "kind" and "repeat" are deep-equal before and after;
  - the file is written back with the same layout (indent 1, UTF-8, no trailing newline).
Keys "check", "topic", "kind", "repeat" are never touched.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
PATH = os.path.join(PACK, "units", "u3", "pyq-solutions.json")
SKIP = ("check", "topic", "kind", "repeat")
NUM = re.compile(r"\d+(?:\.\d+)?")

PAIRS = [
    # 25-3a and 23-3a share these strings verbatim
    (r"""Question type: Cauchy steepest descent with exact line search (two variables, quadratic f, starting point given). How to recognise it: the question says Cauchy's steepest descent, gives f in x1 and x2, and gives a starting point X1. Method in one line: g = grad f, S = -g, lambda* from df/dlambda = 0, X next = X + lambda* S, repeat until g = 0.""",
     r"""Question type: Cauchy steepest descent with exact line search (two variables, quadratic $f$, starting point given). How to recognise it: the question says Cauchy's steepest descent, gives $f$ in $x_1$ and $x_2$, and gives a starting point $X_1$. Method in one line: $g = \nabla f$, $S = -g$, $\lambda^*$ from $\frac{df}{d\lambda} = 0$, $X_{\text{next}} = X + \lambda^* S$, repeat until $g = 0$."""),
    (r"""Basics you need (1 of 3): a partial derivative $\partial f/\partial x_1$ means differentiate with respect to x1 only and treat x2 as a fixed number. Rule: the derivative of $c\,x^n$ is $n\,c\,x^{n-1}$, and a term with no x1 gives 0. Example: $2x_1^2$ gives $4x_1$, and $2x_1x_2$ gives $2x_2$ because x2 is a constant here.""",
     r"""Basics you need (1 of 3): a partial derivative $\partial f/\partial x_1$ means differentiate with respect to $x_1$ only and treat $x_2$ as a fixed number. Rule: the derivative of $c\,x^n$ is $n\,c\,x^{n-1}$, and a term with no $x_1$ gives 0. Example: $2x_1^2$ gives $4x_1$, and $2x_1x_2$ gives $2x_2$ because $x_2$ is a constant here."""),
    (r"""Basics you need (3 of 3): lambda is how far you walk along S. Put $X+\lambda S$ into f and expand: you get one function of lambda. Its lowest point is where its slope is zero, $df/d\lambda=0$. Example: $f(\lambda)=\lambda^2-2\lambda$ gives $df/d\lambda=2\lambda-2=0$, so $\lambda=1$.""",
     r"""Basics you need (3 of 3): $\lambda$ is how far you walk along $S$. Put $X+\lambda S$ into $f$ and expand: you get one function of $\lambda$. Its lowest point is where its slope is zero, $df/d\lambda=0$. Example: $f(\lambda)=\lambda^2-2\lambda$ gives $df/d\lambda=2\lambda-2=0$, so $\lambda=1$."""),
    (r"""Check that this lambda is the lowest point: $f(0)=0$, $f(1)=-1$, $f(2)=0$. So $\lambda=1$ gives the smallest value of f along the line.""",
     r"""Check that this $\lambda$ is the lowest point: $f(0)=0$, $f(1)=-1$, $f(2)=0$. So $\lambda=1$ gives the smallest value of $f$ along the line."""),
    (r"""Exact line search (lambda* from df/dlambda = 0), not a fixed learning rate.""",
     r"""Exact line search ($\lambda^*$ from $\frac{df}{d\lambda} = 0$), not a fixed learning rate."""),
    (r"""Write the gradient first, then S = -g, then one line for lambda. Use the table for 3 to 5 iterations. Finish with grad f = 0 and the value f = -1.25.""",
     r"""Write the gradient first, then $S = -g$, then one line for $\lambda$. Use the table for 3 to 5 iterations. Finish with $\nabla f = 0$ and the value $f = -1.25$."""),

    # 22-3a
    (r"""Question type: Cauchy steepest descent with exact line search (two variables, quadratic F with a cross term $-5x_1x_2$, starting point given). How to recognise it: the question says Cauchy's steepest descent, gives F in x1 and x2, and gives a starting point X1. Method in one line: g = grad F, S = -g, lambda* = g^Tg/g^TQg, X next = X + lambda* S, repeat, then solve grad F = 0 for the limit.""",
     r"""Question type: Cauchy steepest descent with exact line search (two variables, quadratic $F$ with a cross term $-5x_1x_2$, starting point given). How to recognise it: the question says Cauchy's steepest descent, gives $F$ in $x_1$ and $x_2$, and gives a starting point $X_1$. Method in one line: $g = \nabla F$, $S = -g$, $\lambda^* = \frac{g^Tg}{g^TQg}$, $X_{\text{next}} = X + \lambda^* S$, repeat, then solve $\nabla F = 0$ for the limit."""),
    (r"""Basics you need (2 of 3): the gradient g is the vector of partials and points uphill, so $S=-g$ points downhill. The step lambda is how far to walk along S. Put $F(X+\lambda S)$ into the expansion and set its slope in lambda to zero. For a quadratic with $S=-g$ this gives the exact step.""",
     r"""Basics you need (2 of 3): the gradient $g$ is the vector of partials and points uphill, so $S=-g$ points downhill. The step $\lambda$ is how far to walk along $S$. Put $F(X+\lambda S)$ into the expansion and set its slope in $\lambda$ to zero. For a quadratic with $S=-g$ this gives the exact step."""),
    (r"""Write the gradient and Q first, then one line for lambda*. The table is the answer; the limit is found by solving grad = 0 in two lines.""",
     r"""Write the gradient and $Q$ first, then one line for $\lambda^*$. The table is the answer; the limit is found by solving $\nabla F = 0$ in two lines."""),

    # 24-3a
    (r"""Question type: gradient descent with a fixed learning rate alpha (called Cauchy steepest descent in the question, but alpha is given, so there is no line search). How to recognise it: the question gives a learning rate or several alpha values, and a function of w1, w2 and a starting point. Method in one line: W next = W - alpha * grad f; for this f every step multiplies W by (1 - 2 alpha).""",
     r"""Question type: gradient descent with a fixed learning rate $\alpha$ (called Cauchy steepest descent in the question, but $\alpha$ is given, so there is no line search). How to recognise it: the question gives a learning rate or several $\alpha$ values, and a function of $w_1$, $w_2$ and a starting point. Method in one line: $W_{\text{next}} = W - \alpha \nabla f$; for this $f$ every step multiplies $W$ by $(1-2\alpha)$."""),
    (r"""Basics you need (2 of 3): gradient descent moves against the gradient, $W_{new}=W-\alpha\nabla f$. The learning rate alpha is how big each step is. Example: $f=x^2$ at $x=3$ has gradient 6; with $\alpha=0.1$ the new point is $3-0.1\cdot6=2.4$.""",
     r"""Basics you need (2 of 3): gradient descent moves against the gradient, $W_{new}=W-\alpha\nabla f$. The learning rate $\alpha$ is how big each step is. Example: $f=x^2$ at $x=3$ has gradient 6; with $\alpha=0.1$ the new point is $3-0.1\cdot6=2.4$."""),
    (r"""Fixed learning rate alpha (not exact line search), as the question asks for four values.""",
     r"""Fixed learning rate $\alpha$ (not exact line search), as the question asks for four values."""),
    (r"""Write the update as (1 - 2 alpha) W first. Then one line per alpha with its factor and the verdict. The factor decides the answer.""",
     r"""Write the update as $(1-2\alpha)W$ first. Then one line per $\alpha$ with its factor and the verdict. The factor decides the answer."""),
    (r"""Sketch 1-D f = w^2 + 4 with arrows for alpha = 0.1 (small steps), 1 (bouncing), 2 (jumping out).""",
     r"""Sketch 1-D $f = w^2 + 4$ with arrows for $\alpha = 0.1$ (small steps), $\alpha = 1$ (bouncing), $\alpha = 2$ (jumping out)."""),

    # 24-3b
    (r"""Question type: theory, 14 marks. How to recognise it: no numbers to compute; the words are discuss, principle, explain, or what are the variants. Method in one line: say the direction (negative gradient), the step (exact line search or fixed alpha), the stopping rule, then the variants with one update formula each.""",
     r"""Question type: theory, 14 marks. How to recognise it: no numbers to compute; the words are discuss, principle, explain, or what are the variants. Method in one line: say the direction (negative gradient), the step (exact line search or fixed $\alpha$), the stopping rule, then the variants with one update formula each."""),
    (r"""Basics you need (2 of 2): downhill is the opposite direction, $S=-\nabla f$. Walking along S by a distance lambda gives $X+\lambda S$. The best lambda is where f along that line stops falling, $df/d\lambda=0$.""",
     r"""Basics you need (2 of 2): downhill is the opposite direction, $S=-\nabla f$. Walking along $S$ by a distance $\lambda$ gives $X+\lambda S$. The best $\lambda$ is where $f$ along that line stops falling, $df/d\lambda=0$."""),
    (r"""Standard textbook forms; momentum beta about 0.9; Adam defaults as stated.""",
     r"""Standard textbook forms; momentum $\beta$ about 0.9; Adam defaults as stated."""),
    (r"""Sketch elliptical contours of f with a zig-zag path from X1 to the centre; mark the negative gradient at X1.""",
     r"""Sketch elliptical contours of $f$ with a zig-zag path from $X_1$ to the centre; mark the negative gradient at $X_1$."""),

    # 22-3b
    (r"""Question type: Lagrange multipliers (minimise f with one equality constraint). How to recognise it: the words subjected to or subject to followed by an equation, and f in x1 and x2. Method in one line: write L = f - lambda(constraint), set all three partials of L to zero, solve, then check the constraint and the nature of the point.""",
     r"""Question type: Lagrange multipliers (minimise $f$ with one equality constraint). How to recognise it: the words subjected to or subject to followed by an equation, and $f$ in $x_1$ and $x_2$. Method in one line: write $L = f - \lambda(\text{constraint})$, set all three partials of $L$ to zero, solve, then check the constraint and the nature of the point."""),
    (r"""Basics you need (2 of 3): write the constraint as $g=0$; here $g=3x_1+2x_2-12$. The Lagrangian is $L=f-\lambda g$. At a constrained minimum the gradient of f is parallel to the gradient of g, and setting all partials of L to zero writes that down. The partial with respect to lambda gives back the constraint.""",
     r"""Basics you need (2 of 3): write the constraint as $g=0$; here $g=3x_1+2x_2-12$. The Lagrangian is $L=f-\lambda g$. At a constrained minimum the gradient of $f$ is parallel to the gradient of $g$, and setting all partials of $L$ to zero writes that down. The partial with respect to $\lambda$ gives back the constraint."""),
    (r"""Lagrange turns a constrained problem into an unconstrained one with an extra unknown lambda.""",
     r"""Lagrange turns a constrained problem into an unconstrained one with an extra unknown $\lambda$."""),
    (r"""lambda = 4c/11 for right side c: raising c by 1 raises the minimum by about 4.36.""",
     r"""$\lambda = \frac{4c}{11}$ for right side $c$: raising $c$ by 1 raises the minimum by about 4.36."""),
    (r"""Write L first, then three partials as three lines, then solve for lambda and substitute. End with the constraint check and the f value.""",
     r"""Write $L$ first, then three partials as three lines, then solve for $\lambda$ and substitute. End with the constraint check and the $f$ value."""),

    # m26b-2
    (r"""Question type: gradient descent with a fixed learning rate alpha = 0.1 (MST numerical). How to recognise it: a learning rate alpha given as a number, a function of x1 and x2, and a starting point. Method in one line: X next = X - alpha * grad f, repeat for the iterations asked, then find the limit where grad f = 0.""",
     r"""Question type: gradient descent with a fixed learning rate $\alpha = 0.1$ (MST numerical). How to recognise it: a learning rate $\alpha$ given as a number, a function of $x_1$ and $x_2$, and a starting point. Method in one line: $X_{\text{next}} = X - \alpha \nabla f$, repeat for the iterations asked, then find the limit where $\nabla f = 0$."""),
    (r"""Fixed learning rate alpha = 0.1 as given (no line search).""",
     r"""Fixed learning rate $\alpha = 0.1$ as given (no line search)."""),
    (r"""x2 has the steeper slope (factor 4), so it shrinks faster: 0.6 against 0.8.""",
     r"""$x_2$ has the steeper slope (factor 4), so it shrinks faster: 0.6 against 0.8."""),
    (r"""Write the update as (0.8 x1, 0.6 x2) once. Then each iteration is two lines: the gradient and the new point. Do not skip the f values.""",
     r"""Write the update as $(0.8x_1, 0.6x_2)$ once. Then each iteration is two lines: the gradient and the new point. Do not skip the $f$ values."""),
]

# Second pass: checklist, figureHint and assumptions strings the first pass did not cover.
PAIRS_LATER = [
    (r"""direction S = -g each iteration""", r"""direction $S = -g$ each iteration"""),
    (r"""lambda* shown from df/dlambda = 0 (or g^Tg/g^TQg)""", r"""$\lambda^*$ shown from $\frac{df}{d\lambda} = 0$ (or $\frac{g^Tg}{g^TQg}$)"""),
    (r"""X next and f value each iteration, at least 3 iterations, as a table""", r"""$X_{\text{next}}$ and $f$ value each iteration, at least 3 iterations, as a table"""),
    (r"""grad f = 0 solved: x1 = -1, x2 = 3/2""", r"""$\nabla f = 0$ solved: $x_1 = -1$, $x_2 = 3/2$"""),
    (r"""lambda* from dF/dlambda = 0 (or g^Tg/g^TQg)""", r"""$\lambda^*$ from $\frac{dF}{d\lambda} = 0$ (or $\frac{g^Tg}{g^TQg}$)"""),
    (r"""X next and F value per iteration, 3 or more, as a table""", r"""$X_{\text{next}}$ and $F$ value per iteration, 3 or more, as a table"""),
    (r"""grad F = 0 solved: x1 = 48/23, x2 = 40/23""", r"""$\nabla F = 0$ solved: $x_1 = 48/23$, $x_2 = 40/23$"""),
    (r"""The point it converges to is the solution of grad F = 0 (the iterates are still moving after 4 steps).""", r"""The point it converges to is the solution of $\nabla F = 0$ (the iterates are still moving after 4 steps)."""),
    (r"""gradient 2W and the update (1 - 2 alpha) W""", r"""gradient $2W$ and the update $(1-2\alpha)W$"""),
    (r"""3 iterations for each of the four alpha values""", r"""3 iterations for each of the four $\alpha$ values"""),
    (r"""verdict for each alpha: diverges, oscillates, slow, one step""", r"""verdict for each $\alpha$: diverges, oscillates, slow, one step"""),
    (r"""effect of alpha: too big overshoots, too small is slow""", r"""effect of $\alpha$: too big overshoots, too small is slow"""),
    (r"""exact line search: df/dlambda = 0, lambda* = g^Tg/g^TQg""", r"""exact line search: $\frac{df}{d\lambda} = 0$, $\lambda^* = \frac{g^Tg}{g^TQg}$"""),
    (r"""Lagrangian L = f - lambda (constraint)""", r"""Lagrangian $L = f - \lambda (\text{constraint})$"""),
    (r"""x1 = 36/11, x2 = 12/11, lambda = 48/11""", r"""$x_1 = 36/11$, $x_2 = 12/11$, $\lambda = 48/11$"""),
    (r"""f = 3168/121 (= 288/11)""", r"""$f = 3168/121$ (= $288/11$)"""),
    (r"""Sketch the line 3x1 + 2x2 = 12 and the ellipse f = 26.18 touching it at (3.27, 1.09).""", r"""Sketch the line $3x_1 + 2x_2 = 12$ and the ellipse $f = 26.18$ touching it at $(3.27, 1.09)$."""),
    (r"""update X - 0.1 grad, i.e. (0.8 x1, 0.6 x2)""", r"""update $X - 0.1\nabla f$, i.e. $(0.8x_1, 0.6x_2)$"""),
    (r"""limit (0,0), f = 0, with a reason""", r"""limit $(0,0)$, $f = 0$, with a reason"""),
]

# Plain-maths shapes that the finder can miss, checked on text outside $...$ after conversion.
LEFTOVER = re.compile(r"\bgrad\b|\blambda\b|\balpha\b|\bbeta\b|\b[xwXWSgfFQ]\d|\bX\d|\bX next\b|\b[fFgS] = ")


def outside_math(s):
    s = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$]*\$", " ", s)
    return re.sub(r"`[^`]*`", " ", s)


def convert(obj, mapping, used, changed):
    if isinstance(obj, str):
        if obj in mapping:
            used.add(obj)
            changed.append((mapping[obj], obj))
            return mapping[obj]
        return obj
    if isinstance(obj, list):
        return [convert(v, mapping, used, changed) for v in obj]
    if isinstance(obj, dict):
        return {k: (v if k in SKIP else convert(v, mapping, used, changed)) for k, v in obj.items()}
    return obj


def collect_strings(obj, path, out):
    if isinstance(obj, str):
        out.append((path, obj))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            collect_strings(v, f"{path}[{i}]", out)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in SKIP:
                continue
            collect_strings(v, f"{path}.{k}", out)


def main():
    raw = open(PATH, encoding="utf-8").read()
    data = json.loads(raw)

    mapping = {}
    for old, new in PAIRS + PAIRS_LATER:
        if old in mapping:
            sys.exit(f"duplicate old string in PAIRS: {old[:60]!r}")
        mapping[old] = new

    pres = []
    collect_strings(data, "", pres)
    present = {s for _, s in pres}

    used, changed = set(), []
    new_data = convert(data, mapping, used, changed)

    # A pair is fine if its old text was converted now, or was converted by an earlier run.
    not_found = [o[:70] for o in mapping if o not in used and mapping[o] not in present]
    if not_found:
        sys.exit("NOT FOUND in source (source changed):\n  " + "\n  ".join(not_found))
    print(f"pairs applied now: {len(used)}; already converted by an earlier run: {len(mapping) - len(used)}")

    # 1. numbers identical, in order, for every changed string
    for new, old in changed:
        if NUM.findall(old) != NUM.findall(new):
            sys.exit(f"number mismatch:\n  old {old[:80]!r}\n  new {new[:80]!r}")
        if new.count("$") % 2:
            sys.exit(f"odd number of $ in {new[:80]!r}")

    # 2. skipped keys and every non-changed string unchanged
    for key in SKIP:
        pass
    def skipped(o):
        out = []
        def rec(x, k=None):
            if isinstance(x, dict):
                for kk, vv in x.items():
                    if kk in SKIP:
                        out.append((kk, json.dumps(vv, sort_keys=True)))
                    else:
                        rec(vv)
            elif isinstance(x, list):
                for v in x:
                    rec(v)
        rec(o)
        return out
    if skipped(data) != skipped(new_data):
        sys.exit("check/topic/kind/repeat changed")

    before, after = [], []
    collect_strings(data, "", before)
    collect_strings(new_data, "", after)
    if len(before) != len(after):
        sys.exit("string count changed")
    n_diff = 0
    for (pb, sb), (pa, sa) in zip(before, after):
        if pb != pa:
            sys.exit("path order changed")
        if sb != sa:
            n_diff += 1
    if n_diff != len(changed):
        sys.exit(f"changed-string count mismatch: {n_diff} vs {len(changed)}")

    out = json.dumps(new_data, indent=1, ensure_ascii=False)
    with open(PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)

    print(f"changed string fields: {n_diff} (unique strings: {len(mapping)})")
    left = []
    for path, s in after:
        if LEFTOVER.search(outside_math(s)):
            left.append((path, s))
    print(f"leftover plain-maths candidates after conversion: {len(left)}")
    for path, s in left:
        print("   ", path, "|", s[:120])


if __name__ == "__main__":
    main()
