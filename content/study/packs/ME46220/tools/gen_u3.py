"""Builds packs/ME46220/units/u3/{unit.json, topic-1..3.json, pyq-solutions.json}.
Run: python -I tools/gen_u3.py   (from packs/ME46220). Numbers come from exact Fraction solves and are asserted against ref-answers.json."""
import json, pathlib, math
from fractions import Fraction as F
from math import gcd, cosh, tanh, sqrt

PACK = pathlib.Path(__file__).resolve().parent.parent
OUT = PACK / "units" / "u3"
OUT.mkdir(parents=True, exist_ok=True)
REF = json.load(open(PACK / "ref-answers.json", encoding="utf-8"))
NASSERT = [0]


def asrt(got, want, tol, what):
    NASSERT[0] += 1
    assert abs(float(got) - float(want)) <= tol, f"MISMATCH {what}: got {float(got)} want {want}"


# ---------------------------------------------------------------- number helpers
def fmt(x, dp=4):
    x = F(x)
    if x.denominator == 1:
        return str(int(x))
    s = f"{float(x):.{dp}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f2(x):
    return f"{float(x):.2f}"


def mat(A, aug=True):
    n = len(A)
    m = len(A[0]) - (1 if aug else 0)
    spec = "c" * m + ("|c" if aug else "")
    rows = [" & ".join(fmt(v) for v in r) for r in A]
    return r"$$\left[\begin{array}{" + spec + "}" + r" \\ ".join(rows) + r"\end{array}\right]$$"


def mat_full(A, b, T, tag=""):
    """[A]{T} = {b} written out."""
    rows = [" & ".join(fmt(v) for v in r) for r in A]
    left = r"\begin{bmatrix}" + r" \\ ".join(rows) + r"\end{bmatrix}"
    vec = r"\begin{bmatrix}" + r" \\ ".join(T) + r"\end{bmatrix}"
    rhs = r"\begin{bmatrix}" + r" \\ ".join(fmt(v) for v in b) + r"\end{bmatrix}"
    return "$$" + left + vec + "=" + rhs + "$$"


def solve(A, b):
    n = len(A)
    M = [[F(v) for v in A[i]] + [F(b[i])] for i in range(n)]
    for k in range(n):
        p = next(i for i in range(k, n) if M[i][k] != 0)
        M[k], M[p] = M[p], M[k]
        for i in range(n):
            if i != k and M[i][k] != 0:
                f = M[i][k] / M[k][k]
                M[i] = [M[i][j] - f * M[k][j] for j in range(n + 1)]
    return [M[i][n] / M[i][i] for i in range(n)]


def coef(c, name):
    c = F(c)
    if c == 1:
        return name
    return fmt(c) + name


def gauss_steps(A, b, reduce=True, start_label="Forward elimination"):
    """Sir's rule: R_(k+1) -> p R_(k+1) + (-l) R_k with p the pivot above, l the entry to remove.
    Returns (steps, upper, ops) where steps are dicts {say, latex}; optional gcd reduction of a row after each op."""
    n = len(A)
    M = [[F(v) for v in A[i]] + [F(b[i])] for i in range(n)]
    steps, ops = [], []
    for k in range(n - 1):
        l = M[k + 1][k]
        if l == 0:
            continue
        p = M[k][k]
        up = -l
        newrow = [p * M[k + 1][j] + up * M[k][j] for j in range(n + 1)]
        op = "R_{%d}\\to %s + %s" % (k + 2, coef(p, "R_{%d}" % (k + 2)), coef(up, "R_{%d}" % (k + 1)))
        note = ""
        if reduce:
            den = 1
            for v in newrow:
                den = den * v.denominator // gcd(den, v.denominator)
            ints = [int(v * den) for v in newrow]
            g = 0
            for v in ints:
                g = gcd(g, abs(v))
            if g > 1 or den > 1:
                newrow = [F(v, g) for v in ints]
                note = r"\ \ (\text{divide the row by } %s)" % (fmt(F(g, den)) if F(g, den) != 1 else "1")
        M[k + 1] = newrow
        ops.append(op)
        steps.append({"say": f"{start_label}: ${op}$ removes the entry below pivot {k + 1}." if True else "",
                      "latex": "$$" + op + note + "$$" + mat([r[:n] + [r[n]] for r in M])})
        start_label = "Forward elimination"
    upper = [r[:n] for r in M]
    rhs = [r[n] for r in M]
    return steps, upper, rhs


def gauss_ratio(A, b):
    """Forward elimination with decimal multipliers m = -l/pivot (used for the fin, whose pivots are not whole numbers)."""
    n = len(A)
    M = [[F(v) for v in A[i]] + [F(b[i])] for i in range(n)]
    steps = []
    for k in range(n - 1):
        l = M[k + 1][k]
        if l == 0:
            continue
        m = -l / M[k][k]
        M[k + 1] = [M[k + 1][j] + m * M[k][j] for j in range(n + 1)]
        op = r"R_{%d}\to R_{%d} + %s\,R_{%d}" % (k + 2, k + 2, fmt(m), k + 1)
        steps.append({"say": "Forward elimination: $%s$ removes the entry below pivot %d (multiplier = entry / pivot, not rounded in the working)." % (op, k + 1),
                      "latex": "$$" + op + "$$" + mat([r for r in M])})
    return steps, [r[:n] for r in M], [r[n] for r in M]


def backsub(U, rhs, names, dp=3):
    """Returns (steps, T) written as sir does: T_n first. Values printed to dp decimals in later lines."""
    n = len(U)
    T = [None] * n
    lines = []
    for i in range(n - 1, -1, -1):
        s = rhs[i]
        parts = []
        for j in range(i + 1, n):
            if U[i][j] != 0:
                parts.append((-U[i][j], j))
        val = rhs[i]
        for j in range(i + 1, n):
            val -= U[i][j] * T[j]
        val = val / U[i][i]
        T[i] = val
        num = fmt(rhs[i])
        for c, j in parts:
            sign = "+" if c > 0 else "-"
            num += f"{sign}{fmt(abs(c))}\\times {fmt(T[j], dp)}"
        piv = fmt(U[i][i])
        if not parts:
            lines.append((i, f"{names[i]}=\\frac{{{fmt(rhs[i])}}}{{{piv}}}={fmt(val, 2)}", num, piv, val))
        else:
            lines.append((i, f"{names[i]}=\\frac{{{num}}}{{{piv}}}={fmt(val, 2)}", num, piv, val))
    return lines, T


def bs_step(lines):
    out = r"$$\begin{aligned}" + r" \\ ".join(l[1] for l in lines) + r"\end{aligned}$$"
    return out


def bs_checks(lines, label, expect_vals, tol=0.01):
    ch = []
    for (i, txt, num, piv, val), ev in zip(lines, expect_vals):
        ch.append({"name": f"{label} back-substitution T{i + 1}", "py": f"({num.replace(chr(92) + 'times ', '*')})/{piv}", "expect": ev, "tol": tol})
    return ch


def tbl(header, rows, colspec=None):
    colspec = colspec or ("c" * len(header))
    s = r"\begin{array}{" + "|".join(colspec) + r"}" + " & ".join(header) + r" \\ \hline " + r" \\ ".join(" & ".join(r) for r in rows) + r"\end{array}"
    return "$$" + s + "$$"


# ================================================================ SOLUTIONS
sol = {}

# ---------------------------------------------------------------- 25-3a  theory
th_steps_7 = [
    "Step I (domain discretisation): divide the computational domain into a number of finite-sized sub-domains, the control volumes. Each control volume has a node P at its centre, neighbours W and E, and faces w and e. The grid spacings are $\\Delta x_w$ (W to P), $\\Delta x_e$ (P to E) and the control-volume width is $\\Delta x$. With N nodes on a uniform grid, $\\Delta x = L/(N-1)$.",
    "Step II (integration): integrate the governing differential equation over each control volume, from face w to face e, and over time from $t$ to $t+\\Delta t$ if the problem is unsteady. For steady diffusion with a source: $\\left(k\\dfrac{d\\phi}{dx}\\right)_e-\\left(k\\dfrac{d\\phi}{dx}\\right)_w+\\bar S\\,\\Delta x=0$, with $\\bar S = S_c + S_p\\phi_P$.",
    "Step II for unsteady diffusion: $\\left[\\rho c\\phi^{t+\\Delta t}-\\rho c\\phi^{t}\\right]\\Delta x=\\int_t^{t+\\Delta t}\\left[k\\dfrac{\\partial\\phi}{\\partial x}\\Big|_e-k\\dfrac{\\partial\\phi}{\\partial x}\\Big|_w\\right]dt+\\int_t^{t+\\Delta t}\\bar S\\,\\Delta x\\,dt$.",
    "Step III (profile assumption): assume a piecewise linear profile of the dependent variable between neighbouring nodes so that the face gradients can be written with node values: $k\\dfrac{d\\phi}{dx}\\Big|_e\\approx k_e\\dfrac{\\phi_E-\\phi_P}{\\Delta x_e}$ and $k\\dfrac{d\\phi}{dx}\\Big|_w\\approx k_w\\dfrac{\\phi_P-\\phi_W}{\\Delta x_w}$.",
    "Step IV (algebraic equation at every node): substituting gives $[C_{AP}]\\phi_P=[C_{AE}]\\phi_E+[C_{AW}]\\phi_W+[C^0_{AP}]\\phi^0_P+S_u$, with $C_{AW}=k_w/\\Delta x_w$, $C_{AE}=k_e/\\Delta x_e$, $C_{AP}=C_{AW}+C_{AE}-S_p\\Delta x\\ (+\\rho c\\Delta x/\\Delta t$ if unsteady), $S_u=S_c\\Delta x$. The $C^0_{AP}\\phi^0_P$ term exists only for unsteady problems.",
    "Step V (boundary conditions): a boundary node carries a half control volume. A fixed temperature gives $T_1=T_0$ directly. A flux or an insulated end is written with the one-sided difference ($T_N=T_{N-1}$ when insulated). A convective face adds $h$ to $C_{AP}$ and $hT_\\infty$ to $S_u$.",
    "Step VI (solve): collect the N equations in matrix form $[A]\\{\\phi\\}=\\{S_u\\}$, solve by Gauss elimination (forward elimination to an upper triangular matrix, then backward substitution), advancing in time step by step for unsteady problems.",
    "Check: the result is conservative because the flux leaving one control volume through a face equals the flux entering its neighbour through the same face.",
]
sol["25-3a"] = {
    "topic": "u3-t1", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first appearance; MST-2 Q1(a) asks the same in 4 marks and points here"},
    "solution": {
        "asks": "Write the general solution procedure of the finite volume method for a diffusion problem (7 marks): discretise the domain, integrate the equation over a control volume, assume a profile, get the algebraic equation, apply the boundary conditions and solve.",
        "terms": [
            {"t": "Control volume (CV)", "d": "A small cell around a node, bounded by faces w and e. The equation is balanced over this cell."},
            {"t": "Face", "d": "The surface between two neighbouring control volumes, written w (west) and e (east)."},
            {"t": "$C_{AW}, C_{AE}, C_{AP}, S_u$", "d": "Coefficients of the algebraic equation $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$."},
        ],
        "formulas": [
            {"name": "Integrated steady diffusion equation", "latex": "$$\\left(k\\frac{d\\phi}{dx}\\right)_e-\\left(k\\frac{d\\phi}{dx}\\right)_w+\\bar S\\,\\Delta x=0$$", "where": "$k$ conductivity or diffusion coefficient; $\\phi$ dependent variable; $\\bar S$ mean source per unit volume; $\\Delta x$ CV width"},
            {"name": "Piecewise linear gradients", "latex": "$$\\left(k\\frac{d\\phi}{dx}\\right)_e\\approx k_e\\frac{\\phi_E-\\phi_P}{\\Delta x_e},\\quad \\left(k\\frac{d\\phi}{dx}\\right)_w\\approx k_w\\frac{\\phi_P-\\phi_W}{\\Delta x_w}$$", "where": "$\\Delta x_e,\\Delta x_w$ distances between node P and its neighbours"},
            {"name": "Algebraic equation", "latex": "$$C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$$", "where": "$C_{AW}=k_w/\\Delta x_w$, $C_{AE}=k_e/\\Delta x_e$, $C_{AP}=C_{AW}+C_{AE}-S_p\\Delta x$, $S_u=S_c\\Delta x$"},
        ],
        "why": "FVM works on the conservation law itself. Integrating over a control volume turns the differential equation into a flux balance: what leaves through face e minus what enters through face w equals what the source adds. Only the face gradients are unknown, and a piecewise linear profile expresses them with node values. That gives one algebraic equation per node, so the whole problem becomes a matrix to solve.",
        "steps": [{"say": s} for s in th_steps_7],
        "figureHint": "Draw the line of nodes W, P, E with the control volume hatched between faces w and e. Mark $\\Delta x_w$ (W to P), $\\Delta x_e$ (P to E), $\\Delta x$ (w to e) and the cell node and cell face labels, as sir does on his page 12. Add the piecewise linear profile $\\phi_W,\\phi_P,\\phi_E$ below it.",
        "answer": "Steps: (I) divide the domain into control volumes, (II) integrate the equation from face w to face e, (III) assume a piecewise linear profile, (IV) get $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W(+C^0_{AP}\\phi^0_P)+S_u$, (V) apply the boundary conditions with half control volumes, (VI) solve $[A]\\{\\phi\\}=\\{S_u\\}$ by Gauss elimination.",
        "checklist": [
            "figure with W, P, E, faces w, e and the widths",
            "integration of the governing equation over the control volume (and over time if unsteady)",
            "profile assumption with both face gradient expressions",
            "final algebraic equation with the C coefficients written",
            "boundary conditions handled with half control volumes",
            "matrix and Gauss elimination named as the solver",
        ],
        "assumptions": ["Sir's handwritten April 2025 page 12 stops at the algebraic equation (steps I to III). Steps IV to VI are added from his 2026 slides 5 to 9 so the answer is complete at 7 marks."],
        "explain": [
            "Cut the rod into cells. For one cell, heat in through one face minus heat out through the other face plus heat made inside must be zero.",
            "A face gradient cannot be read directly, so we say the temperature is a straight line between two nodes. That one assumption is the whole discretisation.",
            "Every node then gives one linear equation. N nodes give N equations that a computer (or Gauss elimination by hand) solves.",
        ],
        "examTip": "Draw the figure first, then write steps in order with the integral, the two gradient lines and the final boxed equation. Do not skip the integration limits w to e.",
    },
}

# ---------------------------------------------------------------- m26b-1a theory (4 marks)
sol["m26b-1a"] = {
    "topic": "u3-t1", "kind": "theory",
    "repeat": {"type": "concept", "of": "25-3a", "note": "same procedure in 4 marks; write the short form of 25-3a"},
    "solution": {
        "asks": "State the general solution procedure of FVM for a diffusion problem (4 marks): short, one line per step.",
        "terms": [{"t": "Control volume", "d": "The cell around a node over which the equation is integrated."}],
        "formulas": [
            {"name": "Algebraic equation", "latex": "$$C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$$", "where": "$C_{AW}=k_w/\\Delta x_w$, $C_{AE}=k_e/\\Delta x_e$, $C_{AP}=C_{AW}+C_{AE}-S_p\\Delta x$, $S_u=S_c\\Delta x$"},
        ],
        "why": "Four marks mean four short points: discretise, integrate, assume a profile, solve. Write the equation once and name the solver.",
        "steps": [
            {"say": "Domain discretisation: divide the domain into finite-size control volumes, each represented by a node; $\\Delta x=L/(N-1)$ for N nodes on a uniform grid."},
            {"say": "Integration: integrate the governing equation over a control volume from face w to face e: $\\left(k\\dfrac{d\\phi}{dx}\\right)_e-\\left(k\\dfrac{d\\phi}{dx}\\right)_w+\\bar S\\,\\Delta x=0$, with $\\bar S=S_c+S_p\\phi_P$."},
            {"say": "Profile approximation: assume a piecewise linear profile between nodes, so $\\left(k\\dfrac{d\\phi}{dx}\\right)_e\\approx k_e\\dfrac{\\phi_E-\\phi_P}{\\Delta x_e}$ and $\\left(k\\dfrac{d\\phi}{dx}\\right)_w\\approx k_w\\dfrac{\\phi_P-\\phi_W}{\\Delta x_w}$."},
            {"say": "Algebraic equations: $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$ at every node, with the coefficient formulas written. Apply the boundary conditions (a boundary node is a half control volume) and solve $[A]\\{\\phi\\}=\\{S_u\\}$ by Gauss elimination."},
        ],
        "figureHint": "Small sketch of W, P, E with faces w and e if time allows (the 4 marks do not need it).",
        "answer": "Discretise the domain, integrate over the control volume (w to e), assume a piecewise linear profile, write $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$ and solve the matrix by Gauss elimination.",
        "checklist": ["domain discretisation with $\\Delta x=L/(N-1)$", "integration over the control volume", "piecewise linear profile", "algebraic equation with coefficients", "Gauss elimination named"],
        "assumptions": ["Based on sir's 2026 slides 5 to 9 (MST-2 answer key); the longer 7-mark version is 25-3a."],
        "explain": ["Same story as the 7-mark answer, compressed: cut, balance, straight-line profile, solve.", "Four marks means about four lines. Do not draw the full figure."],
        "examTip": "Four lines, one per step. Write the final algebraic equation with the four coefficients.",
    },
}

# ---------------------------------------------------------------- 25-3b steady rod fixed ends
k, A_, qg, dx, L_ = F(5), F("0.01"), F(20000), F("0.25"), F(1)
N = int(L_ / dx) + 1
CAE = k / dx
Su = qg * dx
assert N == 5 and CAE == 20 and Su == 5000
Amat = [[1, 0, 0, 0, 0], [-1, 2, -1, 0, 0], [0, -1, 2, -1, 0], [0, 0, -1, 2, -1], [0, 0, 0, 0, 1]]
bvec = [100, 250, 250, 250, 500]
gst, U, rhs = gauss_steps(Amat, bvec, reduce=False)
lines, T = backsub(U, rhs, ["T_5", "T_4", "T_3", "T_2", "T_1"][::-1][::-1], dp=0)
# names list must index by node: rebuild properly
names = [f"T_{i + 1}" for i in range(5)]
lines, T = backsub(U, rhs, names, dp=0)
for t_, r_ in zip(T, REF["25-3b"]["T"]):
    asrt(t_, r_, 1e-9, "25-3b T")
steps = [
    {"say": "Step I: Develop the governing differential equation (GDE): 1-D steady conduction with uniform heat source.",
     "latex": r"$$\frac{d}{dx}\left(kA\frac{dT}{dx}\right)+A\dot q_G=0\ \Rightarrow\ \frac{d}{dx}\left(k\frac{dT}{dx}\right)+\dot q_G=0$$"},
    {"say": "Step II: Identify the boundary conditions (BCs).",
     "latex": r"$$T\big|_{x=0\,\text{m}}=100^\circ\text{C},\qquad T\big|_{x=1\,\text{m}}=500^\circ\text{C}$$"},
    {"say": "Step III: Discretise the domain (FVM). Nodes sit on the boundaries, so with $\\Delta x=L/(N-1)$ the number of nodes is $N=1+L/\\Delta x$.",
     "latex": r"$$N=1+\frac{1.0}{0.25}=5\ \text{nodes},\qquad \Delta x=0.25\ \text{m}$$"},
    {"say": "Discretised equation at an interior node (draw nodes 1 to 5 with node 1 at x = 0 and node 5 at x = 1 m):",
     "latex": r"$$[C_{AP}]T_P=[C_{AE}]T_E+[C_{AW}]T_W+S_u$$"},
    {"say": "Table: calculation of the coefficients. $A$ cancels from both sides of the equation, so it does not enter the numbers.",
     "latex": tbl([r"C_{AE}", r"C_{AW}", r"C_{AP}", r"S_u"],
                  [[r"\dfrac{k}{\Delta x}", r"\dfrac{k}{\Delta x}", r"\dfrac{k}{\Delta x}+\dfrac{k}{\Delta x}", r"\dot q_G\Delta x"],
                   [r"\dfrac{5}{0.25}", r"\dfrac{5}{0.25}", r"\dfrac{5}{0.25}+\dfrac{5}{0.25}", r"20\times10^3\times0.25"],
                   ["20", "20", "40", "5000"]])},
    {"say": "Equation at the interior nodes $i=2,\\dots,N-1$. Divide by 20.",
     "latex": r"$$40\,T_i=20\,T_{i-1}+20\,T_{i+1}+5000\ \Rightarrow\ -T_{i-1}+2T_i-T_{i+1}=250$$"},
    {"say": "Step IV: Discretise the boundary conditions. Both ends are fixed temperatures.",
     "latex": r"$$T_1=100^\circ\text{C},\qquad T_5=500^\circ\text{C}$$"},
    {"say": "Step V: Solve the algebraic equations by Gauss elimination. Equations for i = 1, i = 2 to 4 and i = 5:",
     "latex": r"$$T_1=100,\qquad -T_{i-1}+2T_i-T_{i+1}=250\ (i=2,3,4),\qquad T_5=500$$"},
    {"say": "Matrix form $[A]\\{T\\}=\\{S_u\\}$:", "latex": mat_full(Amat, bvec, [f"T_{i}" for i in range(1, 6)])},
    {"say": "Apply Gauss elimination. Write the augmented matrix $A^*=[A:S_u]$:", "latex": mat([[F(v) for v in r] + [F(b)] for r, b in zip(Amat, bvec)])},
]
steps += gst
steps += [
    {"say": "Apply backward substitution (start from the last row):", "latex": bs_step(lines)},
    {"say": "Temperature distribution in the rod:", "latex": r"$$\begin{bmatrix}T_1\\T_2\\T_3\\T_4\\T_5\end{bmatrix}=\begin{bmatrix}100\\575\\800\\775\\500\end{bmatrix}^\circ\text{C}$$"},
]
ch = [
    {"name": "C_AE = k/dx", "py": "5/0.25", "expect": 20, "tol": 0.001},
    {"name": "C_AP = 2k/dx", "py": "5/0.25+5/0.25", "expect": 40, "tol": 0.001},
    {"name": "Su = q dx", "py": "20000*0.25", "expect": 5000, "tol": 0.001},
    {"name": "number of nodes", "py": "1+1.0/0.25", "expect": 5, "tol": 0.001},
    {"name": "eliminated row R4: 3*(-1)+(-2)... pivot 4", "py": "3*2-2", "expect": 4, "tol": 0.001},
    {"name": "eliminated row R4 rhs", "py": "3*250+850", "expect": 1600, "tol": 0.001},
    {"name": "T4 back-substitution", "py": "(1600+3*500)/4", "expect": 775, "tol": 0.001},
    {"name": "T3 back-substitution", "py": "(850+2*775)/3", "expect": 800, "tol": 0.001},
    {"name": "T2 back-substitution", "py": "(350+800)/2", "expect": 575, "tol": 0.001},
    {"name": "node 3 substitution into -T2+2T3-T4=250", "py": "-575+2*800-775", "expect": 250, "tol": 0.001},
    {"name": "node 4 substitution into -T3+2T4-T5=250", "py": "-800+2*775-500", "expect": 250, "tol": 0.001},
]
sol["25-3b"] = {
    "topic": "u3-t1", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first appearance; A2 Q1 (a2-01) is the same method with convective faces instead of fixed ends"},
    "solution": {
        "asks": "Steady 1-D conduction in a rod with a uniform heat source and fixed end temperatures. Find the temperature at five nodes by FVM, solving by Gauss elimination.",
        "terms": [
            {"t": "$\\dot q_G$", "d": "Heat generated per unit volume, $20\\times10^3$ W/m$^3$."},
            {"t": "Node", "d": "Point where we compute T. Node 1 and node 5 sit on the two ends."},
        ],
        "given": ["$\\dot q_G=20\\times10^3$ W/m$^3$", "$k=5$ W/mK", "$A=0.01$ m$^2$", "$L=1.0$ m", "$\\Delta x=0.25$ m", "$T(0)=100^\\circ$C, $T(1)=500^\\circ$C"],
        "find": ["Temperature distribution $T_1\\dots T_5$"],
        "formulas": [
            {"name": "FVM equation", "latex": "$$C_{AP}T_P=C_{AE}T_E+C_{AW}T_W+S_u$$", "where": "$C_{AE}=k_e/\\Delta x_e$, $C_{AW}=k_w/\\Delta x_w$, $C_{AP}=C_{AE}+C_{AW}$, $S_u=\\dot q_G\\Delta x$"},
        ],
        "why": "Each interior node balances the conduction in through one face, the conduction out through the other and the heat generated in its control volume. The two end nodes are fixed, so they simply return their given temperatures.",
        "steps": steps,
        "answer": "$T_1=100$, $T_2=575$, $T_3=800$, $T_4=775$, $T_5=500\\ ^\\circ$C (nodes at x = 0, 0.25, 0.5, 0.75, 1.0 m).",
        "checklist": [
            "Step I GDE with A cancelled",
            "Step II the two boundary conditions",
            "Step III: $N=1+L/\\Delta x=5$ nodes, coefficient table 20, 20, 40, 5000",
            "interior equation $-T_{i-1}+2T_i-T_{i+1}=250$",
            "Step IV fixed end conditions",
            "Step V matrix, forward elimination rows, backward substitution",
            "final temperatures 100, 575, 800, 775, 500",
        ],
        "assumptions": ["The area A cancels between $kA/\\Delta x$ and $A\\dot q_G\\Delta x$; sir's table also ignores it.", "Elimination follows sir's rule: multiply the lower row by the pivot above and add the upper row."],
        "explain": [
            "Each inside node has two neighbours at distance 0.25 m; conduction per metre of gradient is k/dx = 20.",
            "The source adds 20000 x 0.25 = 5000 per node, which is why the middle of the rod is hotter than a straight line.",
            "Gauss elimination removes the sub-diagonal entries one row at a time; back-substitution then gives T4, T3, T2.",
        ],
        "examTip": "Write the table of coefficients and the interior equation before the matrix. The usual slip is dropping the fixed ends from the matrix (T1 and T5 rows).",
    },
    "check": ch,
}

# ---------------------------------------------------------------- 25-3c transient implicit
k, rc, dx, dt = F(10), F(10 * 10 ** 6), F("0.004"), F(8)
C0 = rc * dx / dt
kdx = k / dx
assert C0 == 5000 and kdx == 2500
n = 6
A3 = [[F(0)] * n for _ in range(n)]
b3 = [F(0)] * n
A3[0][0] = F(1)
b3[0] = F(0)
for i in range(1, 5):
    A3[i][i - 1], A3[i][i], A3[i][i + 1] = F(-1), F(4), F(-1)
    b3[i] = F(400)
A3[5][4], A3[5][5] = F(-1), F(3)
b3[5] = F(400)
gst3, U3, r3 = gauss_steps(A3, b3, reduce=False)
names6 = [f"T_{i + 1}" for i in range(6)]
lines3, T3 = backsub(U3, r3, names6, dp=2)
for t_, r_ in zip(T3, REF["25-3c"]["T_after_step_1"]):
    asrt(t_, r_, 0.001, "25-3c T")
# half-capacity alternative (2026 slides) for information
Ah = [[F(v) for v in r] for r in A3]
Ah[5][4], Ah[5][5] = F(-1), F(2)
bh = list(b3)
bh[5] = F(200)
Th = solve(Ah, bh)
ALT_3C = ", ".join(f2(x) for x in Th)
asrt(U3[5][5], 571, 1e-9, "25-3c last pivot")
asrt(r3[5], 114000, 1e-9, "25-3c last rhs")
steps = [
    {"say": "Step I: Develop the GDE: 1-D transient conduction.",
     "latex": r"$$\frac{\partial}{\partial t}(\rho c T)=\frac{\partial}{\partial x}\left(k\frac{\partial T}{\partial x}\right)$$"},
    {"say": "Step II: Identify the initial condition (IC) and boundary conditions (BCs).",
     "latex": r"$$\text{IC: }T(x,t=0)=T_i=200^\circ\text{C};\qquad \text{BCs: }T\big|_{x=0}=0^\circ\text{C},\ \ \left.\frac{\partial T}{\partial x}\right|_{x=0.02\,\text{m}}=0$$"},
    {"say": "Step III: Discretise the domain (FVM). $\\Delta x=L/(N-1)$ gives the number of nodes.",
     "latex": r"$$N=1+\frac{0.02}{0.004}=6\ \text{nodes},\qquad \Delta x=0.004\ \text{m},\ \Delta t=8\ \text{s}$$"},
    {"say": "Discretised equation with the fully implicit scheme (all T on the right of the flux terms are at the new time level; $T^0$ is the old level):",
     "latex": r"$$[C_{AP}]T_P=[C_{AE}]T_E+[C_{AW}]T_W+[C^0_{AP}]T^0_P+S_u$$"},
    {"say": "Table: calculation of the coefficients.",
     "latex": tbl([r"C_{AE}", r"C_{AW}", r"C^0_{AP}", r"C_{AP}"],
                  [[r"\dfrac{k}{\Delta x}", r"\dfrac{k}{\Delta x}", r"\rho c\dfrac{\Delta x}{\Delta t}", r"\rho c\dfrac{\Delta x}{\Delta t}+\dfrac{2k}{\Delta x}"],
                   [r"\dfrac{10}{0.004}", r"\dfrac{10}{0.004}", r"\dfrac{10\times10^6\times0.004}{8}", r"5000+2\times2500"],
                   ["2500", "2500", "5000", "10000"]])},
    {"say": "Interior nodes $i=2,\\dots,N-1$. Divide by 2500:",
     "latex": r"$$10000\,T_i=2500\,T_{i-1}+2500\,T_{i+1}+5000\,T^0_i\ \Rightarrow\ -T_{i-1}+4T_i-T_{i+1}=2T^0_i$$"},
    {"say": "Step IV: Discretise the IC and BCs. IC: $T_i^0=200$. Node 1 is the fixed end.",
     "latex": r"$$T_i^0=200^\circ\text{C},\qquad T_1=0^\circ\text{C}$$"},
    {"say": "Node 6 (insulated end): integrate over the end control volume from face ee to node 6. The flux at node 6 is zero; the flux at ee uses the one-sided difference, so $k\\,\\partial T/\\partial x|_{ee}\\approx k(T_6-T_5)/\\Delta x$.",
     "latex": r"$$\left[\rho cT_6-\rho cT_6^0\right]\Delta x=\left[0-\frac{k(T_6-T_5)}{\Delta x}\right]\Delta t\ \Rightarrow\ \left[\frac{\rho c\Delta x}{\Delta t}+\frac{k}{\Delta x}\right]T_6=\frac{k}{\Delta x}T_5+\frac{\rho c\Delta x}{\Delta t}T_6^0$$"},
    {"say": "Put in the numbers and divide by 2500:",
     "latex": r"$$7500\,T_6=2500\,T_5+5000\,T_6^0\ \Rightarrow\ -T_5+3T_6=2T_6^0=400$$"},
    {"say": "Step V: Solve the algebraic equations by Gauss elimination at $t=8$ s. Equations: i = 1, i = 2 to 5, i = 6:",
     "latex": r"$$T_1=0,\qquad -T_{i-1}+4T_i-T_{i+1}=400,\qquad -T_5+3T_6=400$$"},
    {"say": "Matrix form:", "latex": mat_full(A3, b3, [f"T_{i}" for i in range(1, 7)])},
    {"say": "Augmented matrix $A^*=[A:S_u]$:", "latex": mat([A3[i] + [b3[i]] for i in range(6)])},
]
steps += gst3
steps += [
    {"say": "Apply backward substitution:", "latex": bs_step(lines3)},
    {"say": "The temperature distribution in the thin plate at $t=8$ s:",
     "latex": r"$$\begin{bmatrix}T_1\\T_2\\T_3\\T_4\\T_5\\T_6\end{bmatrix}=\begin{bmatrix}0\\146.41\\185.64\\196.15\\198.95\\199.65\end{bmatrix}^\circ\text{C}$$"},
]
ch = [
    {"name": "k/dx", "py": "10/0.004", "expect": 2500, "tol": 0.001},
    {"name": "rho c dx/dt = C_AP0", "py": "10*10**6*0.004/8", "expect": 5000, "tol": 0.001},
    {"name": "interior C_AP", "py": "10*10**6*0.004/8+2*10/0.004", "expect": 10000, "tol": 0.001},
    {"name": "end node C_AP", "py": "10*10**6*0.004/8+10/0.004", "expect": 7500, "tol": 0.001},
    {"name": "pivot R3 row", "py": "4*4-1", "expect": 15, "tol": 0.001},
    {"name": "R3 rhs", "py": "4*400+400", "expect": 2000, "tol": 0.001},
    {"name": "pivot 56", "py": "15*4-4", "expect": 56, "tol": 0.001},
    {"name": "pivot 209", "py": "56*4-15", "expect": 209, "tol": 0.001},
    {"name": "last pivot 571", "py": "209*3-56", "expect": 571, "tol": 0.001},
    {"name": "last rhs 114000", "py": "209*400+30400", "expect": 114000, "tol": 0.001},
    {"name": "T6", "py": "114000/571", "expect": REF["25-3c"]["sir_printed"][5], "tol": 0.01},
    {"name": "T5", "py": "(30400+56*199.65)/209", "expect": REF["25-3c"]["sir_printed"][4], "tol": 0.01},
    {"name": "T4", "py": "(8000+15*198.95)/56", "expect": REF["25-3c"]["sir_printed"][3], "tol": 0.01},
    {"name": "T3", "py": "(2000+4*196.15)/15", "expect": REF["25-3c"]["sir_printed"][2], "tol": 0.01},
    {"name": "T2", "py": "(400+185.64)/4", "expect": REF["25-3c"]["sir_printed"][1], "tol": 0.01},
    {"name": "node 6 substitution into -T5+3T6=400", "py": "-198.95+3*199.65", "expect": 400, "tol": 0.02},
    {"name": "node 2 substitution into -T1+4T2-T3=400", "py": "4*146.41-185.64", "expect": 400, "tol": 0.02},
]
sol["25-3c"] = {
    "topic": "u3-t3", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first appearance; MST-2 Q1(c) is the explicit scheme with a convective end"},
    "solution": {
        "asks": "Transient 1-D conduction in a thin plate, fully implicit FVM, one time step of 8 s with $\\Delta x=0.004$ m. Find the temperature at the six nodes by Gauss elimination.",
        "terms": [
            {"t": "Fully implicit scheme", "d": "The flux terms use the new time level. Always stable, but needs a matrix solve every step."},
            {"t": "$\\rho c$", "d": "Volumetric heat capacity of the plate, $10\\times10^6$ J/m$^3$K."},
            {"t": "Insulated end", "d": "$\\partial T/\\partial x=0$: no heat crosses the face."},
        ],
        "given": ["$k=10$ W/mK", "$\\rho c=10\\times10^6$ J/m$^3$K", "$T(x,0)=200^\\circ$C", "$T(0,t)=0^\\circ$C", "$\\partial T/\\partial x=0$ at $x=2$ cm", "$\\Delta x=0.004$ m", "$\\Delta t=8$ s"],
        "find": ["$T_1\\dots T_6$ after the first time step ($t=8$ s)"],
        "formulas": [
            {"name": "Implicit interior equation", "latex": "$$\\left(\\rho c\\tfrac{\\Delta x}{\\Delta t}+\\tfrac{2k}{\\Delta x}\\right)T_i=\\tfrac{k}{\\Delta x}(T_{i-1}+T_{i+1})+\\rho c\\tfrac{\\Delta x}{\\Delta t}T_i^0$$", "where": "$T_i^0$ old time level, $T_i$ new time level"},
        ],
        "why": "The old temperature acts as a source (storage term $\\rho c\\Delta x/\\Delta t\\cdot T^0$) and the new temperatures of the three nodes are solved together. This is why every time step needs a matrix.",
        "steps": steps,
        "answer": "At $t=8$ s: $T_1=0$, $T_2=146.41$, $T_3=185.64$, $T_4=196.15$, $T_5=198.95$, $T_6=199.65\\ ^\\circ$C.",
        "checklist": [
            "Step I GDE and Step II IC and BCs",
            "$N=1+0.02/0.004=6$ nodes",
            "coefficient table 2500, 2500, 5000, 10000",
            "interior $-T_{i-1}+4T_i-T_{i+1}=400$ and end row $-T_5+3T_6=400$",
            "matrix and each elimination row (multipliers 4, 15, 56, 209)",
            "back-substitution and final six temperatures",
        ],
        "assumptions": [
            "End node: sir's April 2025 solution (his pages 16 to 20) uses the FULL storage term $\\rho c\\Delta x/\\Delta t$ at node 6, giving $-T_5+3T_6=2T_6^0$. His 2026 slides use half the storage term at an end node (a half control volume), which gives $-T_5+2T_6=T_6^0$ and, for information, $T_1\\ldots T_6$ = " + ALT_3C + ". Follow the April method for this question.",
            "Only the first time step is asked (the question does not give a final time).",
        ],
        "explain": [
            "The plate starts at 200 C; the left face is dropped to 0 C, so heat flows out through the left end and the plate cools from there.",
            "The old temperature is carried by the storage term, 5000 x T0. That is why the right-hand side is 2 x 200 = 400 after dividing by 2500.",
            "After one step only the nodes near the cold face have changed much; node 6 is still 199.65.",
        ],
        "examTip": "Write the end-node equation as its own step (sir's page 17); the examiner looks for it. Use pivot multipliers 4, 15, 56, 209 so your rows match his.",
    },
    "check": ch,
}

# ---------------------------------------------------------------- m26b-1b / a2-02 fin
k, h, b_, t_, Lf, TB, Tinf = F(45), F(15), F("0.2"), F("0.002"), F("0.02"), F(225), F(25)
Ac = b_ * t_
P = 2 * b_
dxf = Lf / 4
kA = k * Ac / dxf
hPdx = h * P * dxf
CAPi = 2 * kA + hPdx
Sui = hPdx * Tinf
CAPt = kA + hPdx / 2
Sut = hPdx * Tinf / 2
assert (kA, CAPi, Sui, CAPt, Sut) == (F("3.6"), F("7.23"), F("0.75"), F("3.615"), F("0.375"))
Af = [[F(1), 0, 0, 0, 0], [-kA, CAPi, -kA, 0, 0], [0, -kA, CAPi, -kA, 0], [0, 0, -kA, CAPi, -kA], [0, 0, 0, -kA, CAPt]]
Af = [[F(v) for v in r] for r in Af]
bf = [TB, Sui, Sui, Sui, Sut]
Tf = solve(Af, bf)
for t__, r_ in zip(Tf, REF["m26b-1b"]["T"]):
    asrt(t__, r_, 0.001, "fin T")
gstf, Uf, rf = gauss_ratio(Af, bf)
namesf = [f"T_{i + 1}" for i in range(5)]
linesf, Tfb = backsub(Uf, rf, namesf, dp=3)
for t__, r_ in zip(Tfb, REF["m26b-1b"]["T"]):
    asrt(t__, r_, 0.001, "fin T (elimination)")
mfin = sqrt(float(h * P / (k * Ac)))
asrt(mfin, REF["m26b-1b"]["m"], 0.001, "fin m")
Qnum = float(hPdx * ((Tf[0] - Tinf) / 2 + (Tf[1] - Tinf) + (Tf[2] - Tinf) + (Tf[3] - Tinf) + (Tf[4] - Tinf) / 2))
Qbase = float(kA * (Tf[0] - Tf[1]) + hPdx / 2 * (Tf[0] - Tinf))
asrt(Qnum, REF["m26b-1b"]["Q_numerical"], 0.001, "fin Q")
asrt(Qbase, Qnum, 1e-6, "fin Q two ways")
Qan = sqrt(float(h * P * k * Ac)) * float(TB - Tinf) * tanh(mfin * 0.02)
asrt(Qan, REF["m26b-1b"]["Q_analytical"], 0.001, "fin Q analytical")
Tan = [25 + 200 * cosh(mfin * (0.02 - x)) / cosh(mfin * 0.02) for x in (0, 0.005, 0.01, 0.015, 0.02)]
for a_, r_ in zip(Tan, REF["m26b-1b"]["analytical_cosh"]):
    asrt(a_, r_, 0.006, "fin analytical")
Tr = [float(x) for x in Tf]
Tr2 = [f2(x) for x in Tr]
fin_tbl = tbl(["\\text{node}", "x\\ (\\text{mm})", "T_{\\text{FVM}}\\ (^\\circ\\text{C})", "T_{\\text{exact}}\\ (^\\circ\\text{C})"],
              [[str(i + 1), str(5 * i), Tr2[i], f2(Tan[i])] for i in range(5)])
fin_steps = [
    {"say": "Step I: Develop the GDE for the fin: conduction along the fin balanced by convection from its surface. $A_c=bt$ is the cross-section and $P$ the perimeter.",
     "latex": r"$$\frac{d}{dx}\left(kA_c\frac{dT}{dx}\right)-hP\,(T-T_\infty)=0$$"},
    {"say": "Data. As in sir's solution the perimeter is taken as $P=2b$ (the thin edges are ignored).",
     "latex": r"$$A_c=bt=0.2\times0.002=4\times10^{-4}\ \text{m}^2,\qquad P=2b=0.4\ \text{m}$$"},
    {"say": "Step II: Identify the BCs. Base at x = 0 is fixed; the tip at x = L is taken insulated.",
     "latex": r"$$T\big|_{x=0}=225^\circ\text{C},\qquad \left.\frac{dT}{dx}\right|_{x=0.02\,\text{m}}=0$$"},
    {"say": "Step III: Discretise the domain (FVM). 4 equally spaced control volumes give 5 nodes; node 1 is the base, node 5 is the tip.",
     "latex": r"$$\Delta x=\frac{L}{4}=\frac{0.02}{4}=0.005\ \text{m},\qquad N=5$$"},
    {"say": "Integrate over an interior control volume: the convection loss $-hP\\Delta x\\,(T_P-T_\\infty)$ plays the role of a source with $S_p=-hP$ and $S_c=hPT_\\infty$.",
     "latex": r"$$C_{AP}T_P=C_{AE}T_E+C_{AW}T_W+S_u$$"},
    {"say": "Table: calculation of the coefficients. The tip node is a half control volume (width $\\Delta x/2$, insulated, so no east flux).",
     "latex": tbl([r"\text{node}", r"C_{AW}", r"C_{AE}", r"C_{AP}", r"S_u"],
                  [[r"\text{interior}", r"\dfrac{kA_c}{\Delta x}", r"\dfrac{kA_c}{\Delta x}", r"\dfrac{2kA_c}{\Delta x}+hP\Delta x", r"hPT_\infty\Delta x"],
                   [r"\text{tip}", r"\dfrac{kA_c}{\Delta x}", r"0", r"\dfrac{kA_c}{\Delta x}+hP\dfrac{\Delta x}{2}", r"hPT_\infty\dfrac{\Delta x}{2}"]],
                  "ccccc")},
    {"say": "Numbers. $kA_c/\\Delta x=45\\times4\\times10^{-4}/0.005=3.6$ and $hP\\Delta x=15\\times0.4\\times0.005=0.03$.",
     "latex": r"$$\text{interior: }C_{AP}=2(3.6)+0.03=7.23,\ S_u=0.03\times25=0.75;\qquad \text{tip: }C_{AP}=3.6+0.015=3.615,\ S_u=0.375$$"},
    {"say": "Step IV: Discretise the BCs. Base node: $T_1=225$. Tip: $T_5$ equation above (the insulated end uses the half control volume).",
     "latex": r"$$T_1=225^\circ\text{C}$$"},
    {"say": "Step V: Solve by Gauss elimination. Matrix form $[A]\\{T\\}=\\{S_u\\}$:",
     "latex": mat_full(Af, bf, [f"T_{i}" for i in range(1, 6)])},
    {"say": "Augmented matrix $A^*=[A:S_u]$ (numbers shown to 4 decimals):",
     "latex": mat([Af[i] + [bf[i]] for i in range(5)])},
]
fin_steps += gstf
fin_steps += [
    {"say": "Apply backward substitution (values to 3 decimals):", "latex": bs_step(linesf)},
    {"say": "Temperature distribution along the fin (the exact fin solution is added for comparison):", "latex": fin_tbl},
    {"say": "Heat loss from the fin: every watt that leaves the fin surface is convected, so sum $hP\\Delta x\\,(T-T_\\infty)$ over the control volumes (the two end control volumes are half size).",
     "latex": r"$$Q=hP\Delta x\left[\frac{T_1-T_\infty}{2}+(T_2-T_\infty)+(T_3-T_\infty)+(T_4-T_\infty)+\frac{T_5-T_\infty}{2}\right]=0.03\times766.8\ \approx 23.00\ \text{W}$$"},
    {"say": "Cross-check: heat entering at the base by conduction plus the half-CV convection at the base node gives the same value.",
     "latex": r"$$Q=\frac{kA_c}{\Delta x}(T_1-T_2)+hP\frac{\Delta x}{2}(T_1-T_\infty)=3.6(5.557)+0.015(200)=23.00\ \text{W}$$"},
    {"say": "Analytical check: $m=\\sqrt{hP/(kA_c)}=18.257\\ \\text{m}^{-1}$, $T=T_\\infty+(T_B-T_\\infty)\\dfrac{\\cosh m(L-x)}{\\cosh mL}$ and $Q=\\sqrt{hPkA_c}\\,(T_B-T_\\infty)\\tanh mL=22.99$ W. FVM and exact agree to within 0.01 C and 0.02 W.",
     "latex": r"$$m=\sqrt{\frac{15\times0.4}{45\times4\times10^{-4}}}=18.257\ \text{m}^{-1}$$"},
]
sumq = float((Tf[0] - Tinf) / 2 + (Tf[1] - Tinf) + (Tf[2] - Tinf) + (Tf[3] - Tinf) + (Tf[4] - Tinf) / 2)
# the printed 766.8 must be right to the digits shown
asrt(sumq, 766.8, 0.05, "fin sum")
fin_check = [
    {"name": "A_c = b t", "py": "0.2*0.002", "expect": 0.0004, "tol": 1e-9},
    {"name": "kA/dx", "py": "45*0.0004/0.005", "expect": 3.6, "tol": 1e-6},
    {"name": "hP dx", "py": "15*0.4*0.005", "expect": 0.03, "tol": 1e-9},
    {"name": "interior C_AP", "py": "2*3.6+15*0.4*0.005", "expect": 7.23, "tol": 1e-6},
    {"name": "interior S_u", "py": "15*0.4*25*0.005", "expect": 0.75, "tol": 1e-6},
    {"name": "tip C_AP", "py": "3.6+15*0.4*0.005/2", "expect": 3.615, "tol": 1e-6},
    {"name": "tip S_u", "py": "15*0.4*25*0.005/2", "expect": 0.375, "tol": 1e-6},
    {"name": "m", "py": "sqrt(15*0.4/(45*0.0004))", "expect": REF["m26b-1b"]["m"], "tol": 0.001},
    {"name": "T2 from the table", "py": "225-0", "expect": 225, "tol": 1e-9},
    {"name": "node 2 substitution -3.6T1+7.23T2-3.6T3=0.75", "py": "-3.6*225+7.23*219.443-3.6*215.507", "expect": 0.75, "tol": 0.01},
    {"name": "node 5 substitution -3.6T4+3.615T5=0.375", "py": "-3.6*213.158+3.615*212.378", "expect": 0.375, "tol": 0.01},
    {"name": "heat loss, half weights at the ends", "py": "0.03*((225-25)/2+(219.443-25)+(215.507-25)+(213.158-25)+(212.378-25)/2)", "expect": REF["m26b-1b"]["Q_numerical"], "tol": 0.01},
    {"name": "heat loss, base conduction", "py": "3.6*(225-219.443)+0.015*(225-25)", "expect": REF["m26b-1b"]["Q_numerical"], "tol": 0.01},
    {"name": "analytical Q", "py": "sqrt(15*0.4*45*0.0004)*200*(exp(18.257*0.02)-exp(-18.257*0.02))/(exp(18.257*0.02)+exp(-18.257*0.02))", "expect": REF["m26b-1b"]["Q_analytical"], "tol": 0.01},
    {"name": "analytical tip temperature", "py": "25+200/((exp(18.257*0.02)+exp(-18.257*0.02))/2)", "expect": REF["m26b-1b"]["analytical_cosh"][4], "tol": 0.01},
]
fin_check += [
    {"name": f"T{i + 1} from the elimination", "py": e, "expect": REF["m26b-1b"]["T"][i], "tol": 0.01}
    for i, e in [(4, "(" + linesf[0][2].replace("\\times ", "*") + ")/" + linesf[0][3])]
]
fin_assump = [
    "The question does not state the tip condition; sir's fin solution takes the tip as insulated (half control volume, no east flux).",
    "Perimeter $P=2b=0.4$ m as in sir's solution; the thickness edges $2t$ are ignored.",
    "Heat loss is not computed in sir's slides; the convection sum above (equal to the base conduction) is the standard way.",
]
fin_expl = [
    "A fin is a rod that also loses heat to the air along its length, so every control volume has a negative source, $-hP\\Delta x(T-T_\\infty)$.",
    "That loss adds $hP\\Delta x$ to $C_{AP}$ (7.23 = 7.2 + 0.03) and $hP\\Delta xT_\\infty$ to $S_u$ (0.75).",
    "The tip control volume is half size and has no neighbour on the east, so its numbers are 3.615 and 0.375.",
    "Temperature drops only 12.6 C along 2 cm because the fin is short and k = 45 is large; the heat loss is 23 W.",
]
sol["m26b-1b"] = {
    "topic": "u3-t2", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first fin; A2 Q2 (a2-02) is the identical problem with an analytical comparison"},
    "solution": {
        "asks": "A rectangular fin, 2 cm long, 2 mm thick, 20 cm wide, base at 225 C, ambient 25 C, h = 15, k = 45. Find the temperature distribution and heat loss by FVM with 4 equal control volumes.",
        "terms": [
            {"t": "Fin", "d": "Extended surface that loses heat by convection along its length."},
            {"t": "$P$", "d": "Perimeter of the fin cross-section exposed to the air."},
            {"t": "$A_c$", "d": "Cross-sectional area of the fin, $bt$."},
        ],
        "given": ["$L=2$ cm, $t=2$ mm, $b=20$ cm", "$T_B=225^\\circ$C, $T_\\infty=25^\\circ$C", "$h=15$ W/m$^2$C, $k=45$ W/mC", "4 equal control volumes"],
        "find": ["Temperature distribution $T_1\\dots T_5$", "Heat loss $Q$ from the fin"],
        "formulas": [
            {"name": "Fin equation (FVM interior)", "latex": "$$\\left(\\tfrac{2kA_c}{\\Delta x}+hP\\Delta x\\right)T_P=\\tfrac{kA_c}{\\Delta x}(T_E+T_W)+hPT_\\infty\\Delta x$$", "where": "$A_c$ cross-section; $P$ perimeter; $h$ heat transfer coefficient; $T_\\infty$ ambient"},
            {"name": "Heat loss", "latex": "$$Q=\\sum hP\\,\\Delta x\\,(T_i-T_\\infty)$$", "where": "sum over control volumes with half weights at the two end nodes"},
        ],
        "why": "The fin is a conduction problem with a built-in sink. Convection removes $hP(T-T_\\infty)$ per metre, which in the control-volume balance is a source term with $S_p=-hP$.",
        "steps": fin_steps,
        "answer": "$T=225.00,\\ 219.44,\\ 215.51,\\ 213.16,\\ 212.38\\ ^\\circ$C at x = 0, 5, 10, 15, 20 mm; heat loss $Q=23.00$ W (exact fin formula 22.99 W).",
        "checklist": [
            "Step I fin GDE with $A_c$ and $P=2b$",
            "BCs: base fixed, tip insulated",
            "$\\Delta x=0.005$ m, 5 nodes, tip as a half control volume",
            "coefficients 7.23, 3.6, 0.75 and the tip 3.615, 0.375",
            "matrix, elimination and back-substitution",
            "temperatures 225, 219.44, 215.51, 213.16, 212.38",
            "heat loss 23.00 W with its method",
        ],
        "assumptions": fin_assump,
        "explain": fin_expl,
        "examTip": "Write $A_c$ and $P=2b$ first, then the two coefficient rows (interior and tip). The tip row is the one most often forgotten. Do not round $C_{AP}$ before eliminating.",
    },
    "check": fin_check,
}

sol["a2-02"] = {
    "topic": "u3-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "m26b-1b", "note": "same problem word for word, plus the analytical comparison"},
    "solution": {
        "asks": "Same fin as MST-2 Q1(b): FVM with 4 control volumes, temperature distribution and heat loss, then compare with the analytical solution (Table 2).",
        "terms": [{"t": "Analytical fin solution", "d": "Exact solution of the fin equation with an insulated tip, in $\\cosh$ form."}],
        "given": ["Same data as MST-2 Q1(b): $L=2$ cm, $t=2$ mm, $b=20$ cm, $T_B=225^\\circ$C, $T_\\infty=25^\\circ$C, $h=15$, $k=45$"],
        "find": ["Temperature distribution", "Heat loss", "Comparison with the analytical solution"],
        "formulas": [
            {"name": "Analytical fin temperature (insulated tip)", "latex": "$$\\frac{T-T_\\infty}{T_B-T_\\infty}=\\frac{\\cosh m(L-x)}{\\cosh mL}$$", "where": "$m=\\sqrt{hP/(kA_c)}$"},
            {"name": "Analytical heat loss", "latex": "$$Q=\\sqrt{hPkA_c}\\,(T_B-T_\\infty)\\tanh mL$$", "where": "same symbols"},
        ],
        "why": "The numerical and analytical columns agree because the FVM grid of 4 control volumes is already fine for such a short fin; the differences are in the second decimal.",
        "steps": [{"say": "The full FVM working is identical to MST-2 Q1(b) (question m26b-1b). Write Steps I to V exactly as there: GDE, BCs, grid, coefficient table, matrix and elimination. Key lines repeated here:", "latex": ""}] + fin_steps[5:10] + gstf + [
                 {"say": "Back-substitution:", "latex": bs_step(linesf)},
                 {"say": "Table 2: FVM against the analytical solution (cosh form).", "latex": fin_tbl},
                 {"say": "Heat loss. Numerical: sum of convection (equal to the base conduction). Analytical: $\\sqrt{hPkA_c}\\,(T_B-T_\\infty)\\tanh mL$ with $m=18.257$ m$^{-1}$, $mL=0.3651$.",
                  "latex": r"$$Q_{\text{FVM}}=23.00\ \text{W},\qquad Q_{\text{exact}}=\sqrt{15\times0.4\times45\times4\times10^{-4}}\times200\times\tanh(0.3651)=22.99\ \text{W}$$"}],
        "answer": "FVM: $T=225.00,\\ 219.44,\\ 215.51,\\ 213.16,\\ 212.38\\ ^\\circ$C; exact: 225.00, 219.44, 215.50, 213.15, 212.37. $Q_{FVM}=23.00$ W, $Q_{exact}=22.99$ W.",
        "checklist": ["same Steps I to V as MST-2 Q1(b)", "Table 2 with FVM and analytical columns", "heat loss from both methods", "remark on cos versus cosh"],
        "assumptions": fin_assump + ["The assignment prints $\\cos$ in the analytical formula; a fin gives $\\cosh$ (and $\\tanh$ for Q), so cosh is used. With cos the exact column would not match the physics."],
        "explain": ["Same problem as the MST fin, only the comparison column is new.", "Exact tip temperature 212.37 C against FVM 212.38 C: a difference of 0.01 C shows the discretisation error is small."],
        "examTip": "Say once, in a line, that the printed cos is a typo for cosh. Show the exact column with two decimals.",
    },
    "check": fin_check[:],
}

# ---------------------------------------------------------------- m26b-1c / a2-03 unsteady slab
kk, rho, cc, h_, a_, Ti, Tinf = F(2), F(1000), F(20), F(20), F("0.1"), F(120), F(20)
dxs = a_ / 4
alpha = kk / (rho * cc)
dts = F("2.5")
Fo = alpha * dts / dxs ** 2
Bi = h_ * dxs / kk
assert (Fo, Bi) == (F("0.4"), F("0.25")), (Fo, Bi)
assert 2 * Fo * (1 + Bi) == 1
dt_max = F("0.4") * dxs ** 2 / alpha
assert dt_max == F("2.5")


def explicit_step(T):
    n = 5
    out = [None] * 5
    out[0] = 2 * Fo * T[1] + (1 - 2 * Fo) * T[0]
    for i in range(1, 4):
        out[i] = Fo * (T[i - 1] + T[i + 1]) + (1 - 2 * Fo) * T[i]
    out[4] = 2 * Fo * T[3] + (1 - 2 * Fo * (1 + Bi)) * T[4] + 2 * Fo * Bi * Tinf
    return out


C0s = rho * cc * dxs / dts
kdxs = kk / dxs
assert (C0s, kdxs) == (200, 80)
Aim = [[F(0)] * 5 for _ in range(5)]
Aim[0][0], Aim[0][1] = C0s / 2 + kdxs, -kdxs
for i in range(1, 4):
    Aim[i][i - 1], Aim[i][i], Aim[i][i + 1] = -kdxs, C0s + 2 * kdxs, -kdxs
Aim[4][3], Aim[4][4] = -kdxs, C0s / 2 + kdxs + h_


def implicit_rhs(T):
    return [C0s / 2 * T[0], C0s * T[1], C0s * T[2], C0s * T[3], C0s / 2 * T[4] + h_ * Tinf]


Te = [[F(120)] * 5]
for _ in range(4):
    Te.append(explicit_step(Te[-1]))
Ti_ = [[F(120)] * 5]
for _ in range(4):
    Ti_.append(solve(Aim, implicit_rhs(Ti_[-1])))
for s in range(5):
    for j in range(5):
        asrt(Te[s][j], REF["a2-03"]["explicit_hist"][s][j], 0.001, f"explicit {s},{j}")
        asrt(Ti_[s][j], REF["a2-03"]["implicit_hist"][s][j], 0.0006, f"implicit {s},{j}")
        asrt(Te[s][j], REF["m26b-1c"]["explicit_hist"][s][j], 0.001, f"m26b explicit {s},{j}")
AH = REF["a2-03"]["analytical_hist"]


def cmp_table(hist, ana, title):
    rows = []
    for j in range(5):
        rows.append([str(j + 1), fmt(F(j) * dxs, 3)] + [f"{float(hist[s][j]):.2f}\\,/\\,{ana[s][j]:.2f}" for s in range(1, 5)])
    return tbl(["\\text{node}", "x\\,(\\text{m})", "t=2.5\\,\\text{s}", "5.0\\,\\text{s}", "7.5\\,\\text{s}", "10.0\\,\\text{s}"], rows)


def plain_table(hist):
    rows = []
    for s in range(5):
        rows.append([str(s), fmt(s * dts, 1)] + [f2(hist[s][j]) for j in range(5)])
    return tbl(["\\text{step}", "t\\,(\\text{s})", "T_1", "T_2", "T_3", "T_4", "T_5"], rows)


common_head = [
    {"say": "Step I: Develop the GDE: 1-D unsteady conduction in the slab (both faces cooled, so the problem is symmetric about the centre).",
     "latex": r"$$\frac{\partial}{\partial t}(\rho cT)=\frac{\partial}{\partial x}\left(k\frac{\partial T}{\partial x}\right)$$"},
    {"say": "Step II: IC and BCs. Symmetry: the centre is insulated, so only the half slab $0\\le x\\le a$ is solved. At the face x = a the heat conducted to the face is lost by convection.",
     "latex": r"$$\text{IC: }T(x,0)=120^\circ\text{C};\quad \text{BCs: }\left.\frac{\partial T}{\partial x}\right|_{x=0}=0,\quad -k\left.\frac{\partial T}{\partial x}\right|_{x=a}=h\,(T-T_\infty)$$"},
    {"say": "Step III: Discretise the domain. 4 equal control volumes over the half slab give 5 nodes. Node 1 is the centre (half CV, insulated) and node 5 is the surface (half CV, convective).",
     "latex": r"$$\Delta x=\frac{a}{4}=\frac{0.1}{4}=0.025\ \text{m},\qquad N=5,\qquad \alpha=\frac{k}{\rho c}=\frac{2}{1000\times20}=10^{-4}\ \text{m}^2/\text{s}$$"},
    {"say": "Dimensionless numbers: Fourier number $Fo=\\alpha\\Delta t/\\Delta x^2$ and cell Biot number $Bi=h\\Delta x/k$.",
     "latex": r"$$Bi=\frac{20\times0.025}{2}=0.25$$"},
]
stab = [
    {"say": "No $\\Delta t$ is printed, so choose it from stability. Interior nodes need $Fo\\le0.5$. The surface node (coefficient of $T_5^0$ is $1-2Fo(1+Bi)$) needs $2Fo(1+Bi)\\le1$, so $Fo\\le0.4$.",
     "latex": r"$$Fo\le\frac{1}{2(1+0.25)}=0.4\ \Rightarrow\ \Delta t\le\frac{0.4\,\Delta x^2}{\alpha}=\frac{0.4\times0.025^2}{10^{-4}}=2.5\ \text{s}$$"},
    {"say": "Take the largest stable step $\\Delta t=2.5$ s, i.e. $Fo=0.4$.",
     "latex": r"$$Fo=\frac{10^{-4}\times2.5}{0.025^2}=0.4$$"},
]
exp_eq = [
    {"say": "Step IV: Fully explicit scheme ($\\theta=0$). Every flux is at the old level, so $T^{n+1}$ comes directly from $T^n$. Coefficient table (C = $\\rho c\\Delta x/\\Delta t$):",
     "latex": tbl([r"\text{node}", r"C_{AW}^0", r"C_{AE}^0", r"C_{AP}^0", r"C_{AP}"],
                  [[r"\text{interior}", r"\dfrac{k}{\Delta x}", r"\dfrac{k}{\Delta x}", r"C-\dfrac{2k}{\Delta x}", r"C"],
                   [r"\text{interior}", "80", "80", "40", "200"]])},
    {"say": "Dividing by $C=200$ gives $Fo=0.4$ and the update formulas:",
     "latex": r"$$\begin{aligned}\text{interior: }&T_i^{n+1}=0.4(T_{i-1}+T_{i+1})+0.2\,T_i\\ \text{node 1: }&T_1^{n+1}=0.8\,T_2+0.2\,T_1\\ \text{node 5: }&T_5^{n+1}=0.8\,T_4+\big(1-0.8(1.25)\big)T_5+0.8(0.25)(20)=0.8\,T_4+0\cdot T_5+4\end{aligned}$$"},
    {"say": "Node 5 comes from the half control volume at the surface: $\\dfrac{\\rho c\\Delta x}{2\\Delta t}(T_5^{n+1}-T_5)=\\dfrac{k}{\\Delta x}(T_4-T_5)-h(T_5-T_\\infty)$.", "latex": ""},
    {"say": "Step V: Time step 1 ($t=2.5$ s), computed from $T^0=120$ at all nodes:",
     "latex": r"$$\begin{aligned}T_1^1&=0.8(120)+0.2(120)=120\\ T_2^1&=0.4(120+120)+0.2(120)=120\\ T_3^1&=0.4(120+120)+0.2(120)=120\\ T_4^1&=0.4(120+120)+0.2(120)=120\\ T_5^1&=0.8(120)+0+4=100\end{aligned}$$"},
    {"say": "Time step 2, for the one node that changes first (node 4 sees the cooled node 5):",
     "latex": r"$$T_4^2=0.4(T_3^1+T_5^1)+0.2\,T_4^1=0.4(120+100)+0.2(120)=112$$"},
    {"say": "Steps 2 to 4 by the same formulas (a table is enough in the exam). Temperatures in C:", "latex": plain_table(Te)},
]
ch_exp = [
    {"name": "alpha", "py": "2/(1000*20)", "expect": 1e-4, "tol": 1e-9},
    {"name": "Fo at dt = 2.5", "py": "2/(1000*20)*2.5/0.025**2", "expect": 0.4, "tol": 1e-9},
    {"name": "Bi = h dx/k", "py": "20*0.025/2", "expect": 0.25, "tol": 1e-9},
    {"name": "dt max from the surface node", "py": "0.4*0.025**2/(2/(1000*20))", "expect": 2.5, "tol": 1e-9},
    {"name": "surface coefficient of T5", "py": "1-2*0.4*(1+0.25)", "expect": 0.0, "tol": 1e-9},
    {"name": "T5 step 1", "py": "0.8*120+0*120+2*0.4*0.25*20", "expect": REF["m26b-1c"]["explicit_hist"][1][4], "tol": 0.001},
    {"name": "T4 step 2", "py": "0.4*(120+100)+0.2*120", "expect": REF["m26b-1c"]["explicit_hist"][2][3], "tol": 0.001},
    {"name": "T3 step 3", "py": "0.4*(120+112)+0.2*120", "expect": REF["m26b-1c"]["explicit_hist"][3][2] - 0.0 if False else 116.8, "tol": 0.001},
    {"name": "T5 step 3", "py": "0.8*112+4", "expect": REF["m26b-1c"]["explicit_hist"][3][4] - 0.0 if False else 93.6, "tol": 0.001},
    {"name": "T2 step 4", "py": "0.4*(120+116.8)+0.2*120", "expect": REF["m26b-1c"]["explicit_hist"][4][1] - 0.0 if False else 118.72, "tol": 0.001},
    {"name": "T4 step 4", "py": "0.4*(116.8+93.6)+0.2*110.4", "expect": REF["m26b-1c"]["explicit_hist"][4][3] - 0.0 if False else 106.24, "tol": 0.001},
    {"name": "T5 step 4", "py": "0.8*110.4+4", "expect": REF["m26b-1c"]["explicit_hist"][4][4] - 0.0 if False else 92.32, "tol": 0.001},
]
# make the hard-coded expects tie to the reference
asrt(116.8, REF["m26b-1c"]["explicit_hist"][3][2], 1e-9, "t3"); asrt(93.6, REF["m26b-1c"]["explicit_hist"][3][4], 1e-9, "t3b")
asrt(118.72, REF["m26b-1c"]["explicit_hist"][4][1], 1e-9, "t4"); asrt(106.24, REF["m26b-1c"]["explicit_hist"][4][3], 1e-9, "t4b")
asrt(92.32, REF["m26b-1c"]["explicit_hist"][4][4], 1e-9, "t4c")
exp_ans = "Explicit, $\\Delta t=2.5$ s ($Fo=0.4$). Step 1: 120, 120, 120, 120, 100; step 2: 120, 120, 120, 112, 100; step 3: 120, 120, 116.80, 110.40, 93.60; step 4 ($t=10$ s): 120, 118.72, 115.52, 106.24, 92.32 C."
common_assump = [
    "The question prints no time step. Stability fixes the limit $\\Delta t\\le2.5$ s (surface node, $Fo\\le0.4$); $\\Delta t=2.5$ s is taken. A larger step makes the surface coefficient negative and the scheme blows up.",
    "Half slab $0\\le x\\le a$ by symmetry, 4 control volumes of 0.025 m, 5 nodes (node 1 centre, node 5 surface), as in sir's MST-2 key.",
    "Four time steps are tabulated (assignment Table 3); the MST question only needs the first steps.",
]
sol["m26b-1c"] = {
    "topic": "u3-t3", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-3c", "note": "same unsteady FVM method as April Q3(c), explicit scheme and a convective surface instead of an insulated end; A2 Q3(i) repeats it word for word"},
    "solution": {
        "asks": "Unsteady conduction in a plane slab of width 2a cooled on both sides by convection. Use FVM, fully explicit (FTCS) scheme, 4 equal control volumes, to find the transient temperature distribution.",
        "terms": [
            {"t": "Fully explicit scheme", "d": "New temperature from old values only; no matrix, but stable only for small $\\Delta t$."},
            {"t": "Fourier number $Fo$", "d": "$\\alpha\\Delta t/\\Delta x^2$, the dimensionless time step."},
            {"t": "Cell Biot number $Bi$", "d": "$h\\Delta x/k$, the surface convection against conduction over one cell."},
        ],
        "given": ["$2a$ slab, $a=0.1$ m", "$T_i=120^\\circ$C", "$T_\\infty=20^\\circ$C, $h=20$ W/m$^2$C", "$k=2$ W/mK, $\\rho=1000$ kg/m$^3$, $c=20$ J/kgK", "4 equal control volumes"],
        "find": ["$T_1\\dots T_5$ for the first time steps"],
        "formulas": [
            {"name": "Explicit interior", "latex": "$$T_i^{n+1}=Fo\\,(T_{i-1}+T_{i+1})+(1-2Fo)\\,T_i$$", "where": "$Fo=\\alpha\\Delta t/\\Delta x^2$"},
            {"name": "Stability", "latex": "$$2Fo(1+Bi)\\le1$$", "where": "surface node limit, which is stricter than $Fo\\le0.5$"},
        ],
        "why": "Explicit means every flux uses the old temperatures, so each node is updated by simple arithmetic. The price is a stability limit on $\\Delta t$; the surface node, which also loses heat by convection, sets that limit here.",
        "steps": common_head + stab + exp_eq,
        "answer": exp_ans,
        "checklist": ["Steps I to III with symmetry, 5 nodes, $\\Delta x=0.025$", "stability argument and $\\Delta t=2.5$ s", "update formulas for node 1, interior and node 5", "table of the four time steps", "step 1 worked: 120, 120, 120, 120, 100"],
        "assumptions": common_assump,
        "explain": [
            "The slab was at 120 C everywhere. At time zero the surface is exposed to 20 C air, so only the surface node reacts first (to 100 C).",
            "Each step the cooling signal moves one node inward (node 4 at step 2, node 3 at step 3, node 2 at step 4).",
            "With $\\Delta t=2.5$ s the surface coefficient is exactly zero: the new surface temperature depends only on node 4 and the air.",
        ],
        "examTip": "State the stability limit and why you chose 2.5 s before you start; it is the 1-2 marks examiners look for when no dt is printed. Show step 1 fully, the rest as a table.",
    },
    "check": ch_exp,
}

# a2-03: explicit + implicit
gim, Uim, rim = gauss_steps(
    [[Aim[i][j] for j in range(5)] for i in range(5)],
    implicit_rhs(Ti_[0]), reduce=True)
namesim = [f"T_{i + 1}" for i in range(5)]
linesim, Tim = backsub(Uim, rim, namesim, dp=3)
for a_, r_ in zip(Tim, REF["a2-03"]["implicit_hist"][1]):
    asrt(a_, r_, 0.0006, "implicit step1 back-sub")
imp_head = [
    {"say": "(ii) Fully implicit scheme ($\\theta=1$): all flux terms at the new level, one matrix per time step. $C=\\rho c\\Delta x/\\Delta t=200$ and $k/\\Delta x=80$ (same $\\Delta t=2.5$ s so the same analytical columns serve both tables).",
     "latex": tbl([r"\text{node}", r"C_{AW}", r"C_{AE}", r"C^0_{AP}", r"C_{AP}", r"S_u"],
                  [[r"1\ (\text{centre})", "0", r"\tfrac{k}{\Delta x}", r"\tfrac{C}{2}", r"\tfrac{C}{2}+\tfrac{k}{\Delta x}", "0"],
                   [r"2\text{ to }4", r"\tfrac{k}{\Delta x}", r"\tfrac{k}{\Delta x}", "C", r"C+\tfrac{2k}{\Delta x}", "0"],
                   [r"5\ (\text{surface})", r"\tfrac{k}{\Delta x}", "0", r"\tfrac{C}{2}", r"\tfrac{C}{2}+\tfrac{k}{\Delta x}+h", r"hT_\infty"],
                   [r"\text{numbers}", "80", "80", "100 / 200", "180 / 360 / 200", "400 (node 5)"]],
                  "cccccc")},
    {"say": "Equations (the end nodes are half control volumes, so half the storage):",
     "latex": r"$$\begin{aligned}\text{node 1: }&180\,T_1-80\,T_2=100\,T_1^0\\ \text{interior: }&-80\,T_{i-1}+360\,T_i-80\,T_{i+1}=200\,T_i^0\\ \text{node 5: }&-80\,T_4+200\,T_5=100\,T_5^0+20(20)=100\,T_5^0+400\end{aligned}$$"},
    {"say": "Step V, time step 1: right-hand side from $T^0=120$ at all nodes.",
     "latex": r"$$\{S_u\}=\begin{bmatrix}100(120)\\200(120)\\200(120)\\200(120)\\100(120)+400\end{bmatrix}=\begin{bmatrix}12000\\24000\\24000\\24000\\12400\end{bmatrix}$$"},
    {"say": "Matrix form $[A]\\{T\\}=\\{S_u\\}$ at step 1:",
     "latex": mat_full(Aim, implicit_rhs(Ti_[0]), [f"T_{i}" for i in range(1, 6)])},
    {"say": "Augmented matrix:", "latex": mat([Aim[i] + [implicit_rhs(Ti_[0])[i]] for i in range(5)])},
]
imp_steps = imp_head + gim + [
    {"say": "Backward substitution (to 3 decimals):", "latex": bs_step(linesim)},
    {"say": "Steps 2 to 4 repeat this solve with the new right-hand side (a table is enough). Table 3b: temperatures in C, implicit / analytical.",
     "latex": cmp_table(Ti_, AH, "implicit")},
]
exp_table_cmp = {"say": "Table 3a: fully explicit against the analytical solution (numerical / analytical).", "latex": cmp_table(Te, AH, "explicit")}
imp_checks = []
imp_checks += [
    {"name": "C = rho c dx/dt", "py": "1000*20*0.025/2.5", "expect": 200, "tol": 1e-9},
    {"name": "k/dx", "py": "2/0.025", "expect": 80, "tol": 1e-9},
    {"name": "node 1 C_AP", "py": "200/2+80", "expect": 180, "tol": 1e-9},
    {"name": "interior C_AP", "py": "200+2*80", "expect": 360, "tol": 1e-9},
    {"name": "node 5 C_AP", "py": "200/2+80+20", "expect": 200, "tol": 1e-9},
    {"name": "node 5 S_u step 1", "py": "200/2*120+20*20", "expect": 12400, "tol": 1e-9},
]
# residual checks of the printed implicit step-1 answer in its equations
H1 = REF["a2-03"]["implicit_hist"][1]
imp_checks += [
    {"name": "implicit step 1, node 1 equation", "py": f"180*{H1[0]}-80*{H1[1]}", "expect": 12000, "tol": 0.3},
    {"name": "implicit step 1, node 3 equation", "py": f"-80*{H1[1]}+360*{H1[2]}-80*{H1[3]}", "expect": 24000, "tol": 0.3},
    {"name": "implicit step 1, node 5 equation", "py": f"-80*{H1[3]}+200*{H1[4]}", "expect": 12400, "tol": 0.3},
    {"name": "implicit step 1, T5", "py": "(12400+80*117.413)/200", "expect": H1[4], "tol": 0.001},
]
imp_checks += [{"name": f"implicit back-sub {i[1][:3]}", "py": "(" + i[2].replace("\\times ", "*") + ")/" + i[3], "expect": float(v), "tol": 0.01}
               for i, v in zip(linesim, [Tim[x[0]] for x in linesim])]
sol["a2-03"] = {
    "topic": "u3-t3", "kind": "numerical",
    "repeat": {"type": "concept", "of": "m26b-1c", "note": "part (i) is MST-2 Q1(c) word for word; part (ii) adds the fully implicit scheme and the analytical comparison"},
    "solution": {
        "asks": "Unsteady conduction in a slab cooled on both sides. Use FVM, 4 control volumes, (i) fully explicit ($\\theta=0$) and (ii) fully implicit ($\\theta=1$); tabulate 4 time steps and compare with the analytical series (Tables 3a and 3b).",
        "terms": [
            {"t": "$\\theta$", "d": "Weighting factor between the new and old time level: 0 explicit, 1 implicit, 0.5 Crank-Nicolson."},
            {"t": "Analytical solution", "d": "Series with eigenvalues from $\\lambda_n\\tan\\lambda_n=ha/k$."},
        ],
        "given": ["Same data as MST-2 Q1(c): $a=0.1$ m, $T_i=120^\\circ$C, $T_\\infty=20^\\circ$C, $h=20$, $k=2$, $\\rho=1000$, $c=20$", "4 control volumes", "$\\Delta t=2.5$ s (chosen from stability)"],
        "find": ["Tables 3a (explicit) and 3b (implicit), 4 time steps, 5 nodes"],
        "formulas": [
            {"name": "Explicit update", "latex": "$$T_i^{n+1}=Fo\\,(T_{i-1}+T_{i+1})+(1-2Fo)\\,T_i$$", "where": "$Fo=0.4$"},
            {"name": "Implicit equation", "latex": "$$-\\tfrac{k}{\\Delta x}T_{i-1}+\\left(C+\\tfrac{2k}{\\Delta x}\\right)T_i-\\tfrac{k}{\\Delta x}T_{i+1}=C\\,T_i^0$$", "where": "$C=\\rho c\\Delta x/\\Delta t$; end nodes use $C/2$"},
        ],
        "why": "Both schemes use the same grid and the same $\\Delta t$ here, so the only difference is where the fluxes are evaluated. Explicit is cheap but conditional; implicit costs a matrix solve and is stable for any step.",
        "steps": [{"say": "(i) Fully explicit scheme. The working is identical to MST-2 Q1(c) (question m26b-1c). Steps I to III and the stability argument:", "latex": ""}] + common_head + stab + exp_eq + [exp_table_cmp] + imp_steps,
        "answer": "Explicit (step 4, t = 10 s): 120, 118.72, 115.52, 106.24, 92.32 C. Implicit (step 4): 118.74, 118.00, 115.15, 108.19, 94.03 C. Analytical (step 4): 119.31, 118.46, 115.05, 106.99, 92.36 C.",
        "checklist": ["explicit part as in MST-2 Q1(c) with stability and dt = 2.5 s", "implicit coefficient table 180, 360, 200, 80", "matrix and elimination for step 1", "step 1 implicit: 119.93, 119.85, 119.39, 117.41, 108.97", "Tables 3a and 3b with the analytical comparison"],
        "assumptions": common_assump + [
            "Implicit end nodes use the half storage term $C/2$ (sir's 2026 slides, which reproduce his MST-2 numbers). His April 2025 solution uses the full term at the end node; follow the 2026 slides for assignment and MST questions.",
            "The same $\\Delta t=2.5$ s is used for both schemes. The analytical column is the series with $\\lambda_n\\tan\\lambda_n=ha/k=1$ (80 terms), taken from the reference computation.",
        ],
        "explain": [
            "Explicit and implicit both start from 120 C. Explicit makes the surface drop to 100 C in one step; implicit smears the cooling over the whole slab (108.97 at the surface, 119.93 at the centre).",
            "That is why the exact answer (104.39 at the surface after one step) lies between them: explicit overshoots the change, implicit under-reacts early on.",
            "By step 4 the three columns agree to within about 2 C everywhere.",
        ],
        "examTip": "Do part (i) in full, then part (ii) step 1 in full (matrix, elimination rows, back-substitution) and the later steps as a table. The tables are asked, so fill all four time-step columns.",
    },
    "check": ch_exp + imp_checks,
}

# ---------------------------------------------------------------- a2-01 steady slab with convection both sides
k, h, q, a, dx = F(2), F(20), F(20000), F("0.1"), F("0.05")
Tinf = F(20)
kdx = k / dx
assert kdx == 40
A1 = [[F(0)] * 5 for _ in range(5)]
A1[0][0], A1[0][1] = kdx + h, -kdx
A1[4][3], A1[4][4] = -kdx, kdx + h
for i in range(1, 4):
    A1[i][i - 1], A1[i][i], A1[i][i + 1] = -kdx, 2 * kdx, -kdx
b1 = [h * Tinf + q * dx / 2, q * dx, q * dx, q * dx, h * Tinf + q * dx / 2]
assert b1 == [900, 1000, 1000, 1000, 900]
T1 = solve(A1, b1)
for t__, r_ in zip(T1, REF["a2-01"]["T"]):
    asrt(t__, r_, 1e-9, "a2-01 T")
g1, U1, r1 = gauss_steps(A1, b1, reduce=True)
l1, Tb1 = backsub(U1, r1, [f"T_{i + 1}" for i in range(5)], dp=3)
for t__, r_ in zip(Tb1, REF["a2-01"]["T"]):
    asrt(t__, r_, 1e-9, "a2-01 T elimination")
xc = [-0.1, -0.05, 0.0, 0.05, 0.1]
anal = [170 - 5000 * x ** 2 for x in xc]
for a_, r_ in zip(anal, REF["a2-01"]["analytical"]):
    asrt(a_, r_, 1e-9, "a2-01 analytical")
t1_tbl = tbl([r"\text{node}", r"x_{\text{left}}\,(\text{m})", r"x_{\text{centre}}\,(\text{m})", r"T_{\text{analytical}}", r"T_{\text{FVM}}"],
             [[str(i + 1), f"{0.05 * i:.2f}", f"{xc[i]:.2f}", f2(anal[i]), f2(T1[i])] for i in range(5)])
st = [
    {"say": "Step I: Develop the GDE: 1-D steady conduction with uniform heat generation in the slab.",
     "latex": r"$$\frac{d}{dx}\left(k\frac{dT}{dx}\right)+\dot q_G=0$$"},
    {"say": "Step II: Identify the BCs. Both faces of the slab (width $2a=0.2$ m) lose heat to the ambient by convection, so the problem is symmetric.",
     "latex": r"$$-k\left.\frac{dT}{dx}\right|_{\text{face}}=h\,(T_{\text{face}}-T_\infty),\qquad T_\infty=20^\circ\text{C},\ h=20\ \text{W/m}^2\text{C}$$"},
    {"say": "Step III: Discretise the domain (FVM). 4 equal control volumes over the whole width $2a$ give 5 nodes, with nodes 1 and 5 on the two faces (half control volumes).",
     "latex": r"$$\Delta x=\frac{0.2}{4}=0.05\ \text{m},\qquad N=5,\qquad \frac{k}{\Delta x}=\frac{2}{0.05}=40$$"},
    {"say": "Interior nodes 2 to 4: $C_{AW}=C_{AE}=k/\\Delta x=40$, $C_{AP}=80$, $S_u=\\dot q_G\\Delta x=20000\\times0.05=1000$.",
     "latex": r"$$80\,T_i=40\,T_{i-1}+40\,T_{i+1}+1000\ \Rightarrow\ -40\,T_{i-1}+80\,T_i-40\,T_{i+1}=1000$$"},
    {"say": "Step IV: Discretise the BCs. Boundary node 1 (half CV): heat generated in the half cell plus convection from the face balance the conduction into node 2. Node 5 is the same by symmetry.",
     "latex": r"$$\frac{k}{\Delta x}(T_2-T_1)-h(T_1-T_\infty)+\dot q_G\frac{\Delta x}{2}=0\ \Rightarrow\ \left(\frac{k}{\Delta x}+h\right)T_1-\frac{k}{\Delta x}T_2=hT_\infty+\dot q_G\frac{\Delta x}{2}$$"},
    {"say": "Numbers: $40+20=60$ and $20\\times20+20000\\times0.025=400+500=900$.",
     "latex": r"$$60\,T_1-40\,T_2=900,\qquad -40\,T_4+60\,T_5=900$$"},
    {"say": "Step V: Solve by Gauss elimination. Matrix form:", "latex": mat_full(A1, b1, [f"T_{i}" for i in range(1, 6)])},
    {"say": "Augmented matrix $A^*=[A:S_u]$:", "latex": mat([A1[i] + [b1[i]] for i in range(5)])},
]
st += g1
st += [
    {"say": "Backward substitution:", "latex": bs_step(l1)},
    {"say": "Comparison with the analytical solution $T=170-5000x^2$. The analytical formula measures $x$ from the centre of the slab (at $x=0.2$ from the left face it would give $-30$), so $x_{\\text{centre}}=x_{\\text{left}}-0.1$.", "latex": t1_tbl},
    {"say": "The two columns agree exactly at the nodes: for a uniform source and a quadratic exact solution, the central-difference FVM equations are exact at the nodes (a parabola has constant second derivative, so no truncation error).", "latex": ""},
]
ch = [
    {"name": "k/dx", "py": "2/0.05", "expect": 40, "tol": 1e-9},
    {"name": "S_u interior", "py": "20000*0.05", "expect": 1000, "tol": 1e-9},
    {"name": "boundary C_AP", "py": "2/0.05+20", "expect": 60, "tol": 1e-9},
    {"name": "boundary S_u", "py": "20*20+20000*0.05/2", "expect": 900, "tol": 1e-9},
    {"name": "analytical T at the centre", "py": "170-5000*0**2", "expect": 170, "tol": 1e-9},
    {"name": "analytical T at x=-0.05", "py": "170-5000*0.05**2", "expect": 157.5, "tol": 1e-9},
    {"name": "analytical T at the face", "py": "170-5000*0.1**2", "expect": 120, "tol": 1e-9},
]
ch += bs_checks(l1, "a2-01", [float(v) for v in [T1[i[0]] for i in l1]], tol=0.001)
ch += [
    {"name": "node 1 substitution 60T1-40T2=900", "py": "60*120-40*157.5", "expect": 900, "tol": 1e-9},
    {"name": "node 3 substitution -40T2+80T3-40T4=1000", "py": "-40*157.5+80*170-40*157.5", "expect": 1000, "tol": 1e-9},
]
sol["a2-01"] = {
    "topic": "u3-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-3b", "note": "same method as April Q3(b); fixed ends replaced by convective faces, boundary nodes are half control volumes"},
    "solution": {
        "asks": "Steady 1-D conduction in a slab with internal heat generation and convection on both faces. FVM with 4 equal control volumes; compare with the analytical solution $T=170-5000x^2$.",
        "terms": [
            {"t": "Half control volume", "d": "Boundary node CV of width $\\Delta x/2$; carries half the source and the convective face."},
            {"t": "Symmetry", "d": "Both faces are cooled the same way, so the temperature is symmetric about the centre."},
        ],
        "given": ["$2a=0.2$ m ($a=0.1$ m)", "$\\dot q_G=20000$ W/m$^3$", "$T_\\infty=20^\\circ$C, $h=20$ W/m$^2$C", "$k=2$ W/mC", "4 equal CVs, $\\Delta x=0.05$ m"],
        "find": ["$T_1\\dots T_5$ and comparison with $T=170-5000x^2$"],
        "formulas": [
            {"name": "Interior node", "latex": "$$-\\tfrac{k}{\\Delta x}T_{i-1}+\\tfrac{2k}{\\Delta x}T_i-\\tfrac{k}{\\Delta x}T_{i+1}=\\dot q_G\\Delta x$$", "where": "uniform $k$ and $\\Delta x$"},
            {"name": "Convective boundary node", "latex": "$$\\left(\\tfrac{k}{\\Delta x}+h\\right)T_1-\\tfrac{k}{\\Delta x}T_2=hT_\\infty+\\dot q_G\\tfrac{\\Delta x}{2}$$", "where": "$h$ heat transfer coefficient; $T_\\infty$ ambient"},
        ],
        "why": "At a convective face the heat leaving the half cell is $h(T_1-T_\\infty)$ instead of a conduction flux, so $h$ is added to the diagonal and $hT_\\infty$ to the source. Everything else is the same as the fixed-end rod of April Q3(b).",
        "steps": st,
        "answer": "$T=120,\\ 157.5,\\ 170,\\ 157.5,\\ 120\\ ^\\circ$C at x = 0, 0.05, 0.10, 0.15, 0.20 m; identical to the analytical solution at every node.",
        "checklist": ["Step I GDE", "Step II convective BCs and symmetry", "$\\Delta x=0.05$, 5 nodes, $k/\\Delta x=40$", "interior equation $-40T_{i-1}+80T_i-40T_{i+1}=1000$", "boundary equation $60T_1-40T_2=900$ (and node 5)", "matrix, elimination, back-substitution", "table comparing analytical and FVM"],
        "assumptions": [
            "The assignment table lists $x=0$ to 0.20 m but the analytical formula $T=170-5000x^2$ needs $x$ from the slab centre; the table above shows both.",
            "Full slab solved with 4 CVs as the question says. Using symmetry (only $0\\le x\\le0.1$ with $\\Delta x=0.025$) gives the same temperatures at the same positions.",
            "Heat generation is temperature independent (assignment note).",
        ],
        "explain": [
            "Heat is made inside the slab and leaves through both faces; the centre must be hottest (170 C) and the faces coolest (120 C).",
            "The face temperature is above the air temperature because heat has to cross the convective film: the loss per area is $h(120-20)=2000$ W/m$^2$, which equals the heat made in half the slab, $20000\\times0.1$.",
            "For a parabolic exact solution, FVM with central differences gives the exact nodal values, so the table shows no error.",
        ],
        "examTip": "Do not forget the half control volume at both faces: C_AP = k/dx + h = 60 and S_u = 900. The first exam slip is using 80 and 1000 at the boundary.",
    },
    "check": ch,
}

json.dump(sol, open(OUT / "pyq-solutions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ================================================================ TOPICS
def fig_svg(body, w=640, h=260):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Arial" font-size="13"><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>'


svg1 = fig_svg(
    '<text x="320" y="22" text-anchor="middle" font-size="15" font-weight="bold">Control volume around node P (1-D)</text>'
    '<rect x="200" y="70" width="200" height="110" fill="#dbe8ff" stroke="none"/>'
    '<line x1="40" y1="125" x2="600" y2="125" stroke="#000" stroke-width="1.5"/>'
    '<line x1="200" y1="60" x2="200" y2="190" stroke="#000" stroke-width="1.5" stroke-dasharray="6,3"/>'
    '<line x1="400" y1="60" x2="400" y2="190" stroke="#000" stroke-width="1.5" stroke-dasharray="6,3"/>'
    '<circle cx="100" cy="125" r="6" fill="#000"/><circle cx="300" cy="125" r="6" fill="#000"/><circle cx="500" cy="125" r="6" fill="#000"/>'
    '<text x="100" y="112" text-anchor="middle" font-weight="bold">W</text><text x="300" y="112" text-anchor="middle" font-weight="bold">P</text><text x="500" y="112" text-anchor="middle" font-weight="bold">E</text>'
    '<text x="200" y="52" text-anchor="middle" font-weight="bold">w</text><text x="400" y="52" text-anchor="middle" font-weight="bold">e</text>'
    '<text x="100" y="148" text-anchor="middle">T_W</text><text x="300" y="148" text-anchor="middle">T_P</text><text x="500" y="148" text-anchor="middle">T_E</text>'
    '<line x1="100" y1="205" x2="300" y2="205" stroke="#000"/><text x="200" y="222" text-anchor="middle">dx_w (W to P)</text>'
    '<line x1="300" y1="205" x2="500" y2="205" stroke="#000"/><text x="400" y="222" text-anchor="middle">dx_e (P to E)</text>'
    '<line x1="200" y1="80" x2="400" y2="80" stroke="#000"/><text x="300" y="76" text-anchor="middle">dx (w to e)</text>'
    '<text x="300" y="248" text-anchor="middle">shaded = control volume; flux in at w, flux out at e</text>')
svg2 = fig_svg(
    '<text x="320" y="22" text-anchor="middle" font-size="15" font-weight="bold">Grid with 4 control volumes: 5 nodes, half CVs at the ends</text>'
    '<line x1="60" y1="130" x2="580" y2="130" stroke="#000" stroke-width="1.5"/>'
    + ''.join(f'<circle cx="{60 + 130 * i}" cy="130" r="6" fill="#000"/><text x="{60 + 130 * i}" y="116" text-anchor="middle" font-weight="bold">{i + 1}</text>' for i in range(5))
    + ''.join(f'<line x1="{125 + 130 * i}" y1="95" x2="{125 + 130 * i}" y2="165" stroke="#000" stroke-dasharray="6,3"/>' for i in range(4))
    + '<rect x="60" y="100" width="65" height="60" fill="#ffe0b0" opacity="0.7"/><rect x="515" y="100" width="65" height="60" fill="#ffe0b0" opacity="0.7"/>'
    '<line x1="60" y1="200" x2="190" y2="200" stroke="#000"/><text x="125" y="218" text-anchor="middle">dx = L/4</text>'
    '<text x="92" y="182" text-anchor="middle">half CV</text><text x="548" y="182" text-anchor="middle">half CV</text>'
    '<text x="320" y="248" text-anchor="middle">N control volumes give N+1 nodes; end nodes sit on the boundary</text>')
svg3 = fig_svg(
    '<text x="320" y="22" text-anchor="middle" font-size="15" font-weight="bold">Fin discretised with 4 control volumes (insulated tip)</text>'
    '<rect x="60" y="85" width="500" height="50" fill="#e8e8e8" stroke="#000" stroke-width="1.5"/>'
    '<rect x="20" y="55" width="40" height="110" fill="#bbb" stroke="#000"/><text x="40" y="180" text-anchor="middle">wall</text><text x="40" y="195" text-anchor="middle">T_B=225</text>'
    + ''.join(f'<circle cx="{60 + 125 * i}" cy="110" r="5" fill="#000"/><text x="{60 + 125 * i}" y="76" text-anchor="middle" font-weight="bold">{i + 1}</text>' for i in range(5))
    + ''.join(f'<line x1="{122 + 125 * i}" y1="85" x2="{122 + 125 * i}" y2="135" stroke="#000" stroke-dasharray="5,3"/>' for i in range(4))
    + ''.join(f'<text x="{60 + 125 * i}" y="160" text-anchor="middle" fill="#a00">h, T_inf</text>' for i in range(1, 5))
    + '<text x="560" y="105" font-size="11">tip: half CV, dT/dx=0</text>'
    '<text x="320" y="240" text-anchor="middle">convection from the top and bottom surfaces acts as a sink in every CV</text>')


def mcq(i, q, opts, ans, why):
    return {"id": i, "marks": 1, "q": q, "options": opts, "answer": ans, "why": why}


# ---------------- topic 1
t1 = {
    "id": "u3-t1", "unit": "u3", "order": 1, "title": "FVM procedure and steady 1-D diffusion", "priority": "high",
    "intro": {
        "what": "The finite volume method (FVM) cuts the domain into small cells and writes a heat (or flux) balance for each cell. The balance becomes one algebraic equation per node, and the set of equations is solved as a matrix.",
        "why": "This is the core of Unit III. Every unit III question (theory, rod, slab, fin, transient) is this one idea with a different source, boundary or time term, and 14 of 70 marks sit on it.",
        "learn": [
            "write the five steps of the general FVM procedure with the integral and the profile assumption",
            "derive $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$ and the four coefficient formulas",
            "build the coefficient table for a rod, treat fixed, flux, insulated and convective boundary nodes as half control volumes",
            "solve the matrix by Gauss elimination in sir's layout",
        ],
    },
    "beginner": [
        {"h": "The one idea: a balance on a small cell", "body": [
            "Take a rod. Cut it into small cells. For one cell, the heat coming in on the left face, minus the heat going out on the right face, plus the heat made inside the cell, must be zero in steady state.",
            "Heat conduction law: heat flux = $-k\\,dT/dx$. So a cell balance reads $\\left(k\\dfrac{dT}{dx}\\right)_e-\\left(k\\dfrac{dT}{dx}\\right)_w+S\\Delta x=0$, where e and w are the right (east) and left (west) faces and $S$ is the heat made per unit volume.",
            "That balance is the governing equation integrated from face w to face e. FVM gets its name from this: the unknown lives in a finite volume (the cell)."]},
        {"h": "Nodes, faces and the picture to draw", "body": [
            "Each cell has a node P in the middle, neighbours W (west) and E (east), and two faces w and e. The distance W to P is $\\Delta x_w$, P to E is $\\Delta x_e$, and the cell width (w to e) is $\\Delta x$. On a uniform grid all three are equal.",
            "Sir's rule for the grid: nodes sit on the boundaries. N control volumes give N+1 nodes, and $\\Delta x=L/N$ (equivalently, with N nodes, $\\Delta x=L/(N-1)$). The two end nodes are half control volumes.",
            "Always draw the picture first (see figure). Examiners give marks for it."]},
        {"h": "From balance to equation: the profile assumption", "body": [
            "The faces are not nodes, so the gradients at w and e are not known. We assume the temperature is a straight line between neighbouring nodes. Then $\\left(k\\dfrac{dT}{dx}\\right)_e\\approx k_e\\dfrac{T_E-T_P}{\\Delta x_e}$ and $\\left(k\\dfrac{dT}{dx}\\right)_w\\approx k_w\\dfrac{T_P-T_W}{\\Delta x_w}$.",
            "Substitute and collect terms: $\\left(\\dfrac{k_e}{\\Delta x_e}+\\dfrac{k_w}{\\Delta x_w}\\right)T_P=\\dfrac{k_e}{\\Delta x_e}T_E+\\dfrac{k_w}{\\Delta x_w}T_W+S\\Delta x$. Names: $C_{AE}=k_e/\\Delta x_e$, $C_{AW}=k_w/\\Delta x_w$, $C_{AP}=C_{AE}+C_{AW}$, $S_u=S\\Delta x$.",
            "Check by feel: a node's temperature is the weighted average of its neighbours plus a bit extra if there is a source."]},
        {"h": "Source terms and boundaries", "body": [
            "A source that depends on temperature is written $S=S_c+S_p T_P$ with $S_p<0$ for stability. Then $S_u=S_c\\Delta x$ and $C_{AP}=C_{AE}+C_{AW}-S_p\\Delta x$. A uniform source is just $S_c$ with $S_p=0$.",
            "Fixed temperature end: the equation is simply $T_1=T_0$. Insulated end (no flux): use the one-sided difference, $T_N=T_{N-1}$ in sir's layout, or the half-CV equation with no east flux. Heat flux end $q''$: half CV, $(k/\\Delta x)T_N-(k/\\Delta x)T_{N-1}=q''+\\dot q\\Delta x/2$.",
            "Convective end with ambient $T_\\infty$: half CV, $\\left(\\dfrac{k}{\\Delta x}+h\\right)T_1-\\dfrac{k}{\\Delta x}T_2=hT_\\infty+\\dot q\\dfrac{\\Delta x}{2}$. The convection adds $h$ to the diagonal and $hT_\\infty$ to the source."]},
        {"h": "Solving: Gauss elimination in sir's layout", "body": [
            "Write the augmented matrix $[A:S_u]$. Forward elimination: to remove the entry below a pivot, multiply the lower row by the pivot above and add the upper row (sir's rule; for an entry of -c add c times the upper row): for example $R_3\\to2R_3+R_2$. This turns the matrix upper triangular.",
            "Backward substitution: take the last equation first, find $T_N$, then work upwards.",
            "After solving, put the numbers back in one equation as a check."]},
    ],
    "figures": [
        {"id": "u3-f1", "kind": "svg", "svg": svg1, "alt": "Control volume with nodes W, P, E, faces w and e and the widths",
         "caption": "The control volume of the FVM: node P in the shaded cell between faces w and e, neighbours W and E, widths dx_w, dx and dx_e. Draw this first in every unit III answer.",
         "explain": ["The shaded cell is the control volume. The equation is a balance of what enters at w and leaves at e.", "Nodes W, P, E hold the temperatures we solve for; faces w and e hold the gradients we approximate.", "On a uniform grid all three distances are the same $\\Delta x$."]},
        {"id": "u3-f2", "kind": "svg", "svg": svg2, "alt": "Five nodes, four control volumes and half control volumes at both ends",
         "caption": "A grid of 4 control volumes: 5 nodes, the first and last node on the boundary, so their control volumes are half cells (dx/2).",
         "explain": ["Count: N control volumes give N+1 nodes.", "Boundary nodes have only one neighbour, so their equation has one flux and a half-size cell.", "This is why the end equations have different numbers from the interior ones."]},
    ],
    "definitions": {
        "dense": "The finite volume method integrates the governing equation over each control volume (face w to face e), assumes a piecewise linear profile of the unknown between nodes to express the face gradients, and thereby obtains one algebraic equation per node, $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$, with $C_{AW}=k_w/\\Delta x_w$, $C_{AE}=k_e/\\Delta x_e$, $C_{AP}=C_{AW}+C_{AE}-S_p\\Delta x$, $S_u=S_c\\Delta x$. Boundary nodes are half control volumes. The system is solved by Gauss elimination.",
        "book": "FVM: integrate over the control volume, use piecewise linear profiles, solve the resulting algebraic system.",
        "simple": "Cut the object into cells, balance heat in each cell, solve all balances together.",
        "real": "Like checking the water level in a row of connected tanks: each tank's level depends on its two neighbours and on what is poured in.",
    },
    "formulas": [
        {"id": "u3-t1-F1", "name": "Integrated equation", "latex": "$$\\left(k\\frac{d\\phi}{dx}\\right)_e-\\left(k\\frac{d\\phi}{dx}\\right)_w+\\bar S\\Delta x=0$$", "where": "e, w faces; $\\bar S=S_c+S_p\\phi_P$"},
        {"id": "u3-t1-F2", "name": "Coefficients", "latex": "$$C_{AW}=\\tfrac{k_w}{\\Delta x_w},\\ C_{AE}=\\tfrac{k_e}{\\Delta x_e},\\ C_{AP}=C_{AW}+C_{AE}-S_p\\Delta x,\\ S_u=S_c\\Delta x$$", "where": "$k_e,k_w$ face conductivities; $S_p,S_c$ source split"},
    ],
    "examples": [
        {"id": "u3-t1-e1", "level": "easy", "question": "Rod with $k=5$ W/mK, $\\Delta x=0.25$ m and a uniform source $\\dot q=20000$ W/m$^3$. Find the interior coefficients $C_{AE}$, $C_{AW}$, $C_{AP}$ and $S_u$.",
         "given": [{"sym": "$k$", "val": "5", "unit": "W/mK"}, {"sym": "$\\Delta x$", "val": "0.25", "unit": "m"}, {"sym": "$\\dot q$", "val": "20000", "unit": "W/m^3"}],
         "find": "$C_{AE}, C_{AW}, C_{AP}, S_u$", "why": "A uniform source has $S_p=0$, so $S_u=\\dot q\\Delta x$ and $C_{AP}=C_{AE}+C_{AW}$.",
         "steps": [{"say": "Neighbour coefficients.", "latex": "$$C_{AE}=C_{AW}=\\frac{k}{\\Delta x}=\\frac{5}{0.25}=20$$"},
                   {"say": "Centre and source.", "latex": "$$C_{AP}=20+20=40,\\qquad S_u=20000\\times0.25=5000$$"}],
         "answer": {"text": "$C_{AE}=C_{AW}=20$, $C_{AP}=40$, $S_u=5000$"}, "interpret": "The interior equation is $40T_P=20T_E+20T_W+5000$, i.e. $-T_W+2T_P-T_E=250$.",
         "check": [{"name": "C_AE", "py": "5/0.25", "expect": 20, "tol": 1e-9}, {"name": "C_AP", "py": "5/0.25+5/0.25", "expect": 40, "tol": 1e-9}, {"name": "S_u", "py": "20000*0.25", "expect": 5000, "tol": 1e-9}], "source": "April 2025 Q3(b) data"},
        {"id": "u3-t1-e2", "level": "exam", "question": "Slab, $k=1$ W/mK, source $S=1273-T$ W/m$^3$, $\\Delta x=0.1$ m. Find the interior coefficients and the coefficients of an end node with a given heat flux $q''=1000$ W/m$^2$ (half control volume).",
         "given": [{"sym": "$k$", "val": "1", "unit": "W/mK"}, {"sym": "$\\Delta x$", "val": "0.1", "unit": "m"}, {"sym": "$S_c,\\,S_p$", "val": "1273, -1", "unit": ""}, {"sym": "$q''$", "val": "1000", "unit": "W/m^2"}],
         "find": "$C_{AP}$ and $S_u$ at interior and at the flux end node", "why": "$S_p=-1$ increases $C_{AP}$ by $\\Delta x$ (or $\\Delta x/2$ in the half cell) and the constant part of the source goes to $S_u$.",
         "steps": [{"say": "Interior node: $C_{AP}=2k/\\Delta x-S_p\\Delta x$.", "latex": "$$C_{AP}=\\frac{2(1)}{0.1}+1(0.1)=20.1,\\qquad S_u=1273\\times0.1=127.3$$"},
                   {"say": "Flux end node (half CV, no east flux; the flux enters at the end): $C_{AW}=k/\\Delta x$, $C_{AP}=k/\\Delta x-S_p\\Delta x/2$.", "latex": "$$C_{AP}=\\frac{1}{0.1}+\\frac{0.1}{2}=10.05,\\qquad S_u=q''+1273\\frac{0.1}{2}=1000+63.65=1063.65$$"}],
         "answer": {"text": "Interior: $20.1\\,T_i=10(T_{i-1}+T_{i+1})+127.3$. End node: $10.05\\,T_N=10\\,T_{N-1}+1063.65$."}, "interpret": "Same values as sir's slides 18 and 19 (the rows are $-10T_{i-1}+20.10T_i-10T_{i+1}=127.3$ and $-10T_5+10.05T_6=1063.65$).",
         "check": [{"name": "interior C_AP", "py": "2*1/0.1+1*0.1", "expect": 20.1, "tol": 1e-9}, {"name": "interior S_u", "py": "1273*0.1", "expect": 127.3, "tol": 1e-9}, {"name": "end C_AP", "py": "1/0.1+0.1/2", "expect": 10.05, "tol": 1e-9}, {"name": "end S_u", "py": "1000+1273*0.1/2", "expect": 1063.65, "tol": 1e-9}], "source": "sir's slides 16 to 19"},
    ],
    "exam": {
        "two": "State the algebraic FVM equation $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$ and give $C_{AE}=k_e/\\Delta x_e$.",
        "three": "Draw the control volume with W, P, E, w, e, write the integrated equation and the two piecewise linear gradients.",
        "seven": "Theory: Steps I to VI (discretise, integrate, profile, algebraic equation, boundaries, solve) with the figure (about 8 points). Numerical: Steps I to V, coefficient table, interior equation, boundary equations, matrix, elimination rows, back-substitution, final table.",
        "mistakes": [
            "forgetting that boundary nodes are half control volumes (the end equations differ from the interior ones)",
            "counting nodes wrongly: N control volumes give N+1 nodes",
            "dropping the fixed-end rows from the matrix",
            "adding the source with $\\Delta x$ at an end node instead of $\\Delta x/2$",
            "using the wrong multiplier in elimination (multiply the lower row by the pivot above)",
        ],
        "format": "Steps I to V in order, coefficient table, matrix, elimination rows, back-substitution, final answer box.",
        "keywords": ["control volume", "piecewise linear profile", "C_AP", "half control volume", "Gauss elimination", "backward substitution"],
    },
    "recall": {
        "short": [
            {"id": "u3-t1-s1", "marks": 2, "q": "Write the FVM algebraic equation and the formulas of $C_{AW}$ and $C_{AE}$.", "a": "$C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$, with $C_{AW}=k_w/\\Delta x_w$ and $C_{AE}=k_e/\\Delta x_e$."},
            {"id": "u3-t1-s2", "marks": 2, "q": "How many nodes do 4 control volumes give, and why is the boundary node a half control volume?", "a": "Five nodes. The end node sits on the boundary, so only half of its cell lies inside the domain: width $\\Delta x/2$."},
            {"id": "u3-t1-s3", "marks": 3, "q": "What is the profile assumption in FVM and what is it used for?", "a": "The unknown is taken piecewise linear between neighbouring nodes. It gives the face gradients $k_e(\\phi_E-\\phi_P)/\\Delta x_e$ and $k_w(\\phi_P-\\phi_W)/\\Delta x_w$, which close the integrated equation."},
            {"id": "u3-t1-s4", "marks": 3, "q": "Write the end-node equation for a convective face with ambient $T_\\infty$ and generation $\\dot q$.", "a": "$(k/\\Delta x+h)T_1-(k/\\Delta x)T_2=hT_\\infty+\\dot q\\Delta x/2$."},
        ],
        "mcq": [
            mcq("u3-t1-m1", "With $k=5$ W/mK and $\\Delta x=0.25$ m, the interior coefficient $C_{AE}$ is", ["10", "20", "1.25", "40"], 1, ["Not 10: that would be $k/(2\\Delta x)$.", "Correct: $k/\\Delta x=5/0.25=20$.", "1.25 is $k\\Delta x$, not the coefficient.", "40 is $C_{AP}$, the sum of both neighbours."]),
            mcq("u3-t1-m2", "In sir's layout, to eliminate the entry -1 below a pivot 2 you do", ["$R_{lower}\\to R_{lower}+R_{upper}$", "$R_{lower}\\to2R_{lower}+R_{upper}$", "$R_{lower}\\to R_{lower}-2R_{upper}$", "swap the two rows"], 1, ["That only works when the pivot is 1.", "Correct: multiply the lower row by the pivot (2) and add the upper row.", "That multiplies the wrong row and has the wrong sign.", "Swapping does not remove the entry."]),
            mcq("u3-t1-m3", "A boundary node with a given fixed temperature gives the equation", ["$T_1=T_0$", "$C_{AP}T_1=C_{AE}T_2$", "$T_1=T_2$", "$T_1-T_2=h$"], 0, ["Correct: the node simply takes the given value.", "That is an insulated-type equation with a coefficient, not a fixed value.", "$T_1=T_2$ is the insulated condition.", "No such equation."]),
            mcq("u3-t1-m4", "For a uniform source $\\dot q$ and no $S_p$, the source coefficient is", ["$S_u=\\dot q/\\Delta x$", "$S_u=\\dot q\\Delta x$", "$S_u=\\dot q k$", "$S_u=0$"], 1, ["That divides by the width, the wrong way round.", "Correct: source per volume times the cell width.", "k is not in the source term.", "A uniform source is not zero."]),
        ],
    },
    "summary": {
        "takeaways": [
            "FVM integrates the equation over a control volume (face w to face e) and assumes a piecewise linear profile between nodes.",
            "The result at every node is $C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$ with $C_{AW}=k_w/\\Delta x_w$, $C_{AE}=k_e/\\Delta x_e$, $C_{AP}=C_{AW}+C_{AE}-S_p\\Delta x$, $S_u=S_c\\Delta x$.",
            "N control volumes give N+1 nodes, and the two boundary nodes are half control volumes (a convective end adds $h$ to $C_{AP}$ and $hT_\\infty$ to $S_u$).",
            "Fixed ends give $T_1=T_0$; an insulated end uses the one-sided difference $T_N=T_{N-1}$.",
            "Solve $[A]\\{T\\}=\\{S_u\\}$ by Gauss elimination (lower row times pivot above, plus the upper row) and then backward substitution.",
        ],
        "oneMinute": "Draw W, P, E, w, e. Integrate from w to e, assume straight lines between nodes, write $C_{AP}T_P=C_{AE}T_E+C_{AW}T_W+S_u$, fill the table (k/dx, k/dx, sum, source times dx), treat ends as half cells, matrix, eliminate, back-substitute.",
    },
    "pyqRefs": ["25-3a", "m26b-1a", "25-3b", "a2-01"],
}

# ---------------- topic 2 fins
t2 = {
    "id": "u3-t2", "unit": "u3", "order": 2, "title": "Fins by FVM", "priority": "high",
    "intro": {
        "what": "A fin is a rod that also loses heat by convection all along its surface. FVM treats the convective loss as a source term in every control volume.",
        "why": "The 6-mark fin numerical of MST-2 (and A2 Q2) is the repeat that will most likely appear again. It is the fixed-end rod plus one extra term.",
        "learn": ["write the fin equation $\\frac{d}{dx}(kA_c\\frac{dT}{dx})-hP(T-T_\\infty)=0$", "get the interior and tip coefficients", "solve the 4-CV fin and compute the heat loss", "compare with the cosh solution"],
    },
    "beginner": [
        {"h": "What is different from the rod", "body": [
            "In a fin the air takes heat from the whole surface. Per metre of length it removes $hP(T-T_\\infty)$, where $P$ is the perimeter of the cross-section and $h$ the heat transfer coefficient.",
            "In the control volume balance this is a negative source: $S=-hP(T-T_\\infty)$. So $S_p=-hP$ and $S_c=hPT_\\infty$ (multiplied by $A_c$ if the equation is written per area)."]},
        {"h": "Coefficients for the fin", "body": [
            "Interior node: $C_{AW}=C_{AE}=\\dfrac{kA_c}{\\Delta x}$, $C_{AP}=\\dfrac{2kA_c}{\\Delta x}+hP\\Delta x$, $S_u=hPT_\\infty\\Delta x$.",
            "Base node: $T_1=T_B$ (fixed). Tip node (insulated, half CV): $C_{AW}=\\dfrac{kA_c}{\\Delta x}$, $C_{AE}=0$, $C_{AP}=\\dfrac{kA_c}{\\Delta x}+hP\\dfrac{\\Delta x}{2}$, $S_u=hPT_\\infty\\dfrac{\\Delta x}{2}$.",
            "In sir's solution the perimeter is $P=2b$ (width), ignoring the thin edges, and $A_c=bt$."]},
        {"h": "Heat loss and the exact solution", "body": [
            "All heat that enters at the base is lost from the surface, so $Q=\\sum hP\\Delta x(T_i-T_\\infty)$ with half weights at the two end nodes. It also equals the conduction at the base plus the half-CV convection there.",
            "Exact solution for an insulated tip: $\\dfrac{T-T_\\infty}{T_B-T_\\infty}=\\dfrac{\\cosh m(L-x)}{\\cosh mL}$ with $m=\\sqrt{hP/(kA_c)}$ and $Q=\\sqrt{hPkA_c}\\,(T_B-T_\\infty)\\tanh mL$. The assignment prints cos; a fin needs cosh (cos would be a wave)."]},
    ],
    "figures": [
        {"id": "u3-f3", "kind": "svg", "svg": svg3, "alt": "Fin with base at 225 C, 5 nodes and a half control volume at the insulated tip",
         "caption": "The 2 cm fin of MST-2 Q1(b): node 1 at the base, node 5 at the tip, every control volume loses heat to the air.",
         "explain": ["Node 1 is fixed at the base temperature.", "Nodes 2 to 4 are full control volumes with convection from the surfaces.", "Node 5 is a half control volume with an insulated tip."]},
    ],
    "definitions": {
        "dense": "A fin is an extended surface. Its FVM equation is $\\frac{d}{dx}(kA_c\\frac{dT}{dx})-hP(T-T_\\infty)=0$; integrating over a control volume gives $C_{AP}T_P=C_{AE}T_E+C_{AW}T_W+S_u$ with $C_{AW}=C_{AE}=kA_c/\\Delta x$, $C_{AP}=2kA_c/\\Delta x+hP\\Delta x$ and $S_u=hPT_\\infty\\Delta x$; the tip is a half control volume.",
        "book": "Convection from the fin surface is a source term proportional to $T-T_\\infty$ in the conduction equation.",
        "simple": "A rod whose side walls leak heat to the air.",
        "real": "A heat-sink fin on a processor: it cools because its surface throws heat into the air.",
    },
    "formulas": [
        {"id": "u3-t2-F1", "name": "Fin parameter", "latex": "$$m=\\sqrt{\\frac{hP}{kA_c}}$$", "where": "$h$ coefficient; $P$ perimeter; $k$ conductivity; $A_c$ cross-section"},
        {"id": "u3-t2-F2", "name": "Heat loss", "latex": "$$Q=\\sum hP\\Delta x(T_i-T_\\infty)=\\sqrt{hPkA_c}(T_B-T_\\infty)\\tanh mL$$", "where": "sum with half weights at the ends (numerical); tanh form for an insulated tip (exact)"},
    ],
    "examples": [
        {"id": "u3-t2-e1", "level": "easy", "question": "Fin with $h=15$, $P=0.4$ m, $k=45$, $A_c=4\\times10^{-4}$ m$^2$. Find $m$.",
         "given": [{"sym": "$h$", "val": "15", "unit": "W/m^2C"}, {"sym": "$P$", "val": "0.4", "unit": "m"}, {"sym": "$k$", "val": "45", "unit": "W/mC"}, {"sym": "$A_c$", "val": "4e-4", "unit": "m^2"}],
         "find": "$m$", "why": "m measures how fast the temperature falls along the fin.", "steps": [{"say": "Substitute.", "latex": "$$m=\\sqrt{\\frac{15\\times0.4}{45\\times4\\times10^{-4}}}=\\sqrt{333.33}=18.257\\ \\text{m}^{-1}$$"}],
         "answer": {"text": "$m=18.257\\ \\text{m}^{-1}$, so $mL=0.365$ for $L=0.02$ m."}, "interpret": "mL is small, so the fin is nearly isothermal (temperature falls only 12.6 C).",
         "check": [{"name": "m", "py": "sqrt(15*0.4/(45*0.0004))", "expect": 18.257, "tol": 0.001}], "source": "MST-2 Q1(b) data"},
        {"id": "u3-t2-e2", "level": "exam", "question": "Same fin, 4 control volumes ($\\Delta x=0.005$ m). Find the interior and tip coefficients.",
         "given": [{"sym": "$kA_c/\\Delta x$", "val": "45(4e-4)/0.005", "unit": ""}, {"sym": "$hP\\Delta x$", "val": "15(0.4)(0.005)", "unit": ""}, {"sym": "$T_\\infty$", "val": "25", "unit": "C"}],
         "find": "$C_{AP}$, $S_u$ at interior and tip", "why": "The tip is a half cell, so its convection and source are halved and it has no east neighbour.",
         "steps": [{"say": "Building blocks.", "latex": "$$\\frac{kA_c}{\\Delta x}=3.6,\\qquad hP\\Delta x=0.03$$"},
                   {"say": "Interior.", "latex": "$$C_{AP}=2(3.6)+0.03=7.23,\\quad S_u=0.03\\times25=0.75$$"},
                   {"say": "Tip.", "latex": "$$C_{AP}=3.6+0.015=3.615,\\quad S_u=0.375$$"}],
         "answer": {"text": "Interior 7.23 and 0.75; tip 3.615 and 0.375."}, "interpret": "7.23 is only slightly above 2(3.6)=7.2: the convection is weak compared with conduction along this short fin.",
         "check": [{"name": "interior C_AP", "py": "2*45*0.0004/0.005+15*0.4*0.005", "expect": 7.23, "tol": 1e-9}, {"name": "tip S_u", "py": "15*0.4*25*0.005/2", "expect": 0.375, "tol": 1e-9}], "source": "MST-2 Q1(b)"},
    ],
    "exam": {
        "two": "Write the fin GDE and the interior $C_{AP}$ formula.",
        "three": "Write the interior and tip coefficient rows and the temperature rule for $Q$.",
        "seven": "Steps I to V of sir's layout with $A_c$, $P=2b$, 5 nodes, the two coefficient rows, matrix, elimination, temperatures and heat loss.",
        "mistakes": ["forgetting the tip is a half control volume", "using cos instead of cosh in the exact solution", "taking $P$ as $2(b+t)$ when sir uses $P=2b$", "adding $hP\\Delta x$ instead of $hP\\Delta x/2$ at the tip"],
        "format": "Same five steps as the rod; add the loss formula after the table.",
        "keywords": ["fin", "perimeter P", "A_c", "hP dx", "tip", "heat loss", "tanh mL"],
    },
    "recall": {
        "short": [
            {"id": "u3-t2-s1", "marks": 2, "q": "Why does the fin equation have a $-hP(T-T_\\infty)$ term?", "a": "The air removes $hP(T-T_\\infty)$ per metre from the fin surface, a negative source in the control volume balance."},
            {"id": "u3-t2-s2", "marks": 2, "q": "Write $C_{AP}$ and $S_u$ for an interior fin node.", "a": "$C_{AP}=2kA_c/\\Delta x+hP\\Delta x$ and $S_u=hPT_\\infty\\Delta x$."},
            {"id": "u3-t2-s3", "marks": 3, "q": "How is the heat loss from the fin found from the FVM temperatures?", "a": "$Q=\\sum hP\\Delta x(T_i-T_\\infty)$ with half weights at the two end nodes (equal to the conduction at the base plus the half-CV convection)."},
        ],
        "mcq": [
            mcq("u3-t2-m1", "The exact fin solution with an insulated tip uses", ["cos m(L-x)/cos mL", "cosh m(L-x)/cosh mL", "sin m(L-x)/sin mL", "exp(-mx)"], 1, ["cos would make the temperature oscillate, which a fin does not do.", "Correct: the hyperbolic cosine.", "sin is not the fin solution.", "exp(-mx) is for an infinitely long fin, not an insulated tip."]),
            mcq("u3-t2-m2", "At an insulated tip node, $C_{AE}$ is", ["$kA_c/\\Delta x$", "0", "$hP\\Delta x$", "$2kA_c/\\Delta x$"], 1, ["That is the west coefficient.", "Correct: there is no east neighbour.", "That is the convection term in $C_{AP}$.", "That is $C_{AP}$ without the convection."]),
            mcq("u3-t2-m3", "The interior $S_u$ of the fin is", ["$hP\\Delta x\\,T_\\infty$", "$hP\\Delta x\\,T_B$", "$kA_c T_\\infty/\\Delta x$", "0"], 0, ["Correct: the constant part of the convective sink.", "The base temperature is the boundary value, not in $S_u$.", "k belongs to the conduction coefficients.", "It is not zero for a fin in cooler air."]),
        ],
    },
    "summary": {
        "takeaways": [
            "The fin equation is $\\frac{d}{dx}(kA_c\\frac{dT}{dx})-hP(T-T_\\infty)=0$: conduction plus a convective sink.",
            "Interior: $C_{AW}=C_{AE}=kA_c/\\Delta x$, $C_{AP}=2kA_c/\\Delta x+hP\\Delta x$, $S_u=hPT_\\infty\\Delta x$.",
            "Tip (half CV, insulated): $C_{AP}=kA_c/\\Delta x+hP\\Delta x/2$, $S_u=hPT_\\infty\\Delta x/2$, no east coefficient.",
            "For the MST fin: 3.6, 7.23, 0.75 interior; 3.615, 0.375 tip; $T=225, 219.44, 215.51, 213.16, 212.38$ C.",
            "Heat loss $Q=\\sum hP\\Delta x(T_i-T_\\infty)=23.00$ W against the exact $22.99$ W; the exact solution uses cosh and tanh.",
        ],
        "oneMinute": "Rod plus a sink: add $hP\\Delta x$ to $C_{AP}$, add $hPT_\\infty\\Delta x$ to $S_u$, halve both at the insulated tip, fix $T_1=T_B$, solve, then sum the convection for Q.",
    },
    "pyqRefs": ["m26b-1b", "a2-02"],
}

# ---------------- topic 3 unsteady
t3 = {
    "id": "u3-t3", "unit": "u3", "order": 3, "title": "Unsteady 1-D diffusion by FVM", "priority": "high",
    "intro": {
        "what": "Unsteady diffusion adds a storage term: the cell's temperature changes with time. FVM integrates over the control volume and over a time step, and a weighting factor $\\theta$ chooses explicit, implicit or Crank-Nicolson.",
        "why": "Every unit III numerical in the exam is a transient or a steady case; the explicit and implicit cases are the A2 Q3 and April Q3(c) problems.",
        "learn": ["write the general equation with theta and the three special cases", "find the stability limit of the explicit scheme", "write the node 1 and surface node equations", "solve one implicit step with Gauss elimination"],
    },
    "beginner": [
        {"h": "Storage term and time step", "body": [
            "The governing equation is $\\dfrac{\\partial(\\rho cT)}{\\partial t}=\\dfrac{\\partial}{\\partial x}\\left(k\\dfrac{\\partial T}{\\partial x}\\right)$. Integrate over a control volume and over $t$ to $t+\\Delta t$.",
            "The left side becomes $\\rho c(T_P-T_P^0)\\dfrac{\\Delta x}{\\Delta t}$ where $T^0$ is the old level and $T$ the new level. The factor $C=\\rho c\\Delta x/\\Delta t$ is the thermal 'inertia' of the cell."]},
        {"h": "The weighting factor theta", "body": [
            "The right side (fluxes) is evaluated with a weight: $\\theta\\,[\\text{flux at new level}]+(1-\\theta)\\,[\\text{flux at old level}]$ with $0\\le\\theta\\le1$.",
            "$\\theta=0$ is fully explicit, $\\theta=1$ is fully implicit, $\\theta=0.5$ is Crank-Nicolson."]},
        {"h": "Explicit scheme (theta = 0)", "body": [
            "$C\\,T_P=\\dfrac{k}{\\Delta x}T_E^0+\\dfrac{k}{\\Delta x}T_W^0+\\left(C-\\dfrac{2k}{\\Delta x}\\right)T_P^0$. The new value comes straight from the old values, no matrix.",
            "Stability: the coefficient of $T_P^0$ must stay non-negative: $C-2k/\\Delta x\\ge0$, i.e. $Fo=\\alpha\\Delta t/\\Delta x^2\\le\\tfrac12$ ($\\Delta t\\le\\Delta x^2/2\\alpha$). A convective surface node needs $2Fo(1+Bi)\\le1$, where $Bi=h\\Delta x/k$."]},
        {"h": "Implicit scheme (theta = 1)", "body": [
            "$\\left(C+\\dfrac{2k}{\\Delta x}\\right)T_P-\\dfrac{k}{\\Delta x}(T_E+T_W)=C\\,T_P^0$. Every node depends on its new neighbours, so a matrix is solved each step. Unconditionally stable.",
            "End nodes are half control volumes. In sir's 2026 slides, node 1 (insulated): $\\left(\\dfrac{C}{2}+\\dfrac{k}{\\Delta x}\\right)T_1-\\dfrac{k}{\\Delta x}T_2=\\dfrac{C}{2}T_1^0$. In the April 2025 solution he used the full $C$ at the end node (row $-T_5+3T_6=2T_6^0$)."]},
        {"h": "Crank-Nicolson (theta = 0.5)", "body": [
            "Average of explicit and implicit: $C_{AE}=\\dfrac{k}{2\\Delta x}$, $C_{AW}=\\dfrac{k}{2\\Delta x}$, $C_{AP}=C+\\dfrac{k}{\\Delta x}$, $C_{AP}^0=C-\\dfrac{k}{\\Delta x}$; the right side has the old values $C_{AE}T_E^0+C_{AW}T_W^0+C^0_{AP}T_P^0$.",
            "Second order in time. Sir's slide 36 prints both 'unconditionally stable' and the condition $C^0_{AP}\\ge0$, i.e. $\\Delta t\\le\\Delta x^2/\\alpha$; the second is the condition to avoid oscillations, so quote both as printed."]},
    ],
    "figures": [],
    "definitions": {
        "dense": "Unsteady FVM integrates the governing equation over a control volume and a time step, giving $\\rho c\\frac{\\Delta x}{\\Delta t}(T_P-T_P^0)=\\theta[\\ldots]^{new}+(1-\\theta)[\\ldots]^{old}$. $\\theta=0$ is explicit (conditionally stable, $\\Delta t\\le\\Delta x^2/2\\alpha$), $\\theta=1$ is implicit (unconditionally stable) and $\\theta=0.5$ is Crank-Nicolson.",
        "book": "FTCS with a weighting factor $\\theta$ between old and new time levels.",
        "simple": "Same cell balance, plus a term for how fast the cell's temperature changes.",
        "real": "Cooling a hot plate: each time step the plate loses a bit more heat to the cold face.",
    },
    "formulas": [
        {"id": "u3-t3-F1", "name": "Fourier number and stability", "latex": "$$Fo=\\frac{\\alpha\\Delta t}{\\Delta x^2}\\le\\frac12,\\qquad \\alpha=\\frac{k}{\\rho c}$$", "where": "explicit scheme, interior nodes"},
        {"id": "u3-t3-F2", "name": "Implicit interior equation", "latex": "$$\\left(C+\\tfrac{2k}{\\Delta x}\\right)T_P-\\tfrac{k}{\\Delta x}(T_E+T_W)=CT_P^0,\\quad C=\\tfrac{\\rho c\\Delta x}{\\Delta t}$$", "where": "T new level, $T^0$ old level"},
    ],
    "examples": [
        {"id": "u3-t3-e1", "level": "easy", "question": "Slab with $k=2$, $\\rho=1000$, $c=20$, $\\Delta x=0.025$ m. Find the largest stable explicit $\\Delta t$ from the interior limit.",
         "given": [{"sym": "$k$", "val": "2", "unit": "W/mK"}, {"sym": "$\\rho c$", "val": "20000", "unit": "J/m^3K"}, {"sym": "$\\Delta x$", "val": "0.025", "unit": "m"}], "find": "$\\Delta t_{max}$",
         "why": "The explicit scheme is stable only while $Fo\\le0.5$.", "steps": [{"say": "Diffusivity.", "latex": "$$\\alpha=\\frac{2}{20000}=10^{-4}\\ \\text{m}^2/\\text{s}$$"}, {"say": "Limit.", "latex": "$$\\Delta t\\le\\frac{\\Delta x^2}{2\\alpha}=\\frac{0.025^2}{2\\times10^{-4}}=3.125\\ \\text{s}$$"}],
         "answer": {"text": "$\\Delta t\\le3.125$ s for the interior nodes (the convective surface node tightens it to 2.5 s)."}, "interpret": "In the MST problem the convective surface node is the one that sets the final limit of 2.5 s.",
         "check": [{"name": "dt interior", "py": "0.025**2/(2*2/20000)", "expect": 3.125, "tol": 1e-9}, {"name": "dt surface", "py": "0.4*0.025**2/(2/20000)", "expect": 2.5, "tol": 1e-9}], "source": "MST-2 Q1(c) data"},
        {"id": "u3-t3-e2", "level": "exam", "question": "Transient slab of half-thickness 5 mm: $k=0.25$, $\\rho=1300$, $c=2000$, $\\Delta x=1$ mm, $\\Delta t=10.4$ s, implicit. Find the interior equation and the adiabatic node 1 equation.",
         "given": [{"sym": "$k$", "val": "0.25", "unit": "W/mK"}, {"sym": "$\\rho c$", "val": "2.6e6", "unit": "J/m^3K"}, {"sym": "$\\Delta x$", "val": "0.001", "unit": "m"}, {"sym": "$\\Delta t$", "val": "10.4", "unit": "s"}], "find": "interior and node 1 equations",
         "why": "Storage and conduction are of the same size here (250 each), so the interior coefficient is 750.",
         "steps": [{"say": "Building blocks.", "latex": "$$C=\\frac{2.6\\times10^6\\times0.001}{10.4}=250,\\qquad \\frac{k}{\\Delta x}=250$$"}, {"say": "Interior: $C+2k/\\Delta x=750$; divide by 250 (initial T = 30).", "latex": "$$-T_{i-1}+3T_i-T_{i+1}=T_i^0=30$$"}, {"say": "Node 1 (half cell, adiabatic): $C/2+k/\\Delta x=375$.", "latex": "$$1.5\\,T_1-T_2=0.5\\,T_1^0=15$$"}],
         "answer": {"text": "Interior $-T_{i-1}+3T_i-T_{i+1}=30$; node 1 $1.5T_1-T_2=15$."}, "interpret": "These are the equations on sir's slides 53 and 55.",
         "check": [{"name": "C", "py": "1300*2000*0.001/10.4", "expect": 250, "tol": 1e-9}, {"name": "interior diag/250", "py": "(250+2*250)/250", "expect": 3, "tol": 1e-9}, {"name": "node 1 diag/250", "py": "(250/2+250)/250", "expect": 1.5, "tol": 1e-9}, {"name": "node 1 rhs", "py": "250/2*30/250", "expect": 15, "tol": 1e-9}], "source": "sir's slides 50 to 55"},
        {"id": "u3-t3-e3", "level": "exam", "question": "Crank-Nicolson coefficients for $k/\\Delta x=250$ and $C=250$ (the same slab).",
         "given": [{"sym": "$k/\\Delta x$", "val": "250", "unit": ""}, {"sym": "$C$", "val": "250", "unit": ""}], "find": "$C_{AE}, C_{AW}, C_{AP}, C^0_{AP}$",
         "why": "Half of the conduction goes to the new level and half to the old.", "steps": [{"say": "Neighbours.", "latex": "$$C_{AE}=C_{AW}=\\frac{k}{2\\Delta x}=125$$"}, {"say": "Centre.", "latex": "$$C_{AP}=C+\\frac{k}{\\Delta x}=500,\\qquad C^0_{AP}=C-\\frac{k}{\\Delta x}=0$$"}],
         "answer": {"text": "$-125T_W+500T_P-125T_E=125T_W^0+0\\cdot T_P^0+125T_E^0$"}, "interpret": "$C^0_{AP}=0$ means $\\Delta t=\\Delta x^2/\\alpha$ is exactly at the sign change printed on slide 36.",
         "check": [{"name": "C_AE", "py": "250/2", "expect": 125, "tol": 1e-9}, {"name": "C_AP", "py": "250+250", "expect": 500, "tol": 1e-9}, {"name": "C_AP0", "py": "250-250", "expect": 0, "tol": 1e-9}], "source": "sir's slides 35 and 36"},
    ],
    "exam": {
        "two": "Name $\\theta=0,1,0.5$ and the stability limit $\\Delta t\\le\\Delta x^2/2\\alpha$ for explicit.",
        "three": "Write the explicit and implicit interior equations with $C=\\rho c\\Delta x/\\Delta t$ and say which needs a matrix.",
        "seven": "Numerical: Steps I to V; stability if dt is not printed; coefficient table; interior and end-node equations; step 1 in full, later steps as a table.",
        "mistakes": ["forgetting the stability check when no $\\Delta t$ is printed", "using the half storage term at the end node in the April method (he uses the full term)", "not dividing the storage term by $\\Delta t$", "forgetting the $hT_\\infty$ term at the convective surface"],
        "format": "Steps I to V, coefficient table, equations at interior and ends, step-1 matrix, later steps as a table.",
        "keywords": ["theta", "explicit", "implicit", "Crank-Nicolson", "Fourier number", "stability", "C_AP0"],
    },
    "recall": {
        "short": [
            {"id": "u3-t3-s1", "marks": 2, "q": "What do $\\theta=0$, $1$ and $0.5$ give?", "a": "0 is fully explicit, 1 is fully implicit, 0.5 is Crank-Nicolson."},
            {"id": "u3-t3-s2", "marks": 2, "q": "State the stability condition of the explicit scheme.", "a": "$C^0_{AP}\\ge0$, i.e. $Fo=\\alpha\\Delta t/\\Delta x^2\\le1/2$ ($\\Delta t\\le\\Delta x^2/2\\alpha$)."},
            {"id": "u3-t3-s3", "marks": 3, "q": "Why does the implicit scheme need a matrix solve but the explicit does not?", "a": "Implicit writes the fluxes at the new level, so each node depends on the unknown new neighbours. Explicit uses old temperatures only, so each new value is found directly."},
        ],
        "mcq": [
            mcq("u3-t3-m1", "In the explicit scheme the new temperature at a node depends on", ["only old temperatures", "new neighbours", "a matrix inverse", "the boundary only"], 0, ["Correct: every flux is at the old time level.", "New neighbours belong to the implicit scheme.", "No inverse is needed.", "Interior nodes depend on neighbours, not just the boundary."]),
            mcq("u3-t3-m2", "Which scheme is unconditionally stable?", ["fully explicit", "fully implicit", "none", "explicit with $Fo=0.6$"], 1, ["It needs $Fo\\le0.5$.", "Correct: the implicit scheme is stable for any $\\Delta t$.", "The implicit scheme is.", "$Fo=0.6$ is unstable for the explicit scheme."]),
            mcq("u3-t3-m3", "With $\\alpha=10^{-4}$ m$^2$/s and $\\Delta x=0.025$ m, $Fo=0.4$ at $\\Delta t=$", ["1 s", "2.5 s", "4 s", "10 s"], 1, ["That gives $Fo=0.16$.", "Correct: $0.4\\times0.025^2/10^{-4}=2.5$ s.", "That gives $Fo=0.64$.", "That gives $Fo=1.6$."]),
            mcq("u3-t3-m4", "Crank-Nicolson corresponds to", ["$\\theta=0$", "$\\theta=0.5$", "$\\theta=1$", "$\\theta=2$"], 1, ["That is explicit.", "Correct.", "That is implicit.", "$\\theta$ lies between 0 and 1."]),
        ],
    },
    "summary": {
        "takeaways": [
            "The unsteady FVM equation has a storage term $C=\\rho c\\Delta x/\\Delta t$ and a weighting factor $\\theta$: 0 explicit, 1 implicit, 0.5 Crank-Nicolson.",
            "Explicit: $T_P=Fo(T_E^0+T_W^0)+(1-2Fo)T_P^0$, no matrix, stable only for $Fo\\le1/2$ (convective surface: $2Fo(1+Bi)\\le1$).",
            "Implicit: $(C+2k/\\Delta x)T_P-(k/\\Delta x)(T_E+T_W)=CT_P^0$, matrix every step, unconditionally stable.",
            "End nodes are half control volumes: April method uses the full storage term (row $-T_5+3T_6=2T_6^0$), the 2026 slides use half.",
            "If no $\\Delta t$ is printed, pick it from stability and say so (MST: $\\Delta t\\le2.5$ s, $Fo=0.4$).",
        ],
        "oneMinute": "Compute alpha, Fo, Bi and check stability; explicit is a direct update, implicit is a Gauss solve per step with $C=\\rho c\\Delta x/\\Delta t$ in the diagonal and on the right; end nodes are half cells.",
    },
    "pyqRefs": ["25-3c", "m26b-1c", "a2-03"],
}

for i, t in enumerate((t1, t2, t3), start=1):
    json.dump(t, open(OUT / f"topic-{i}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ================================================================ UNIT
unit = {
    "id": "u3", "no": 3, "title": "Finite volume method for diffusion",
    "syllabus": "1D/2D/3D steady diffusion, fins, unsteady: explicit, Crank-Nicolson, implicit",
    "blurb": "The FVM procedure, steady 1-D diffusion with sources, fins, and unsteady diffusion with explicit, implicit and Crank-Nicolson schemes.",
    "weight": "One of five end-semester questions: 14 of 70 marks (Q3: part (a) theory, 7 marks, then part (b) OR part (c), a numerical, 7 marks).",
    "topicOrder": ["u3-t1", "u3-t2", "u3-t3"],
    "numericalTypes": [
        {"id": "N1", "name": "Steady 1-D diffusion with source (fixed or convective ends)", "formula": "$C_{AP}T_P=C_{AE}T_E+C_{AW}T_W+S_u$",
         "asked": ["25-3b", "a2-01"], "how": "Find N from dx, build the coefficient table, interior and boundary equations, matrix, Gauss elimination, back-substitution."},
        {"id": "N2", "name": "Fin by FVM", "formula": "$C_{AP}=\\frac{2kA_c}{\\Delta x}+hP\\Delta x,\\ S_u=hPT_\\infty\\Delta x$",
         "asked": ["m26b-1b", "a2-02"], "how": "A_c = bt, P = 2b, 5 nodes, base fixed, tip half CV, solve, then sum the convection for Q."},
        {"id": "N3", "name": "Transient, fully implicit", "formula": "$(C+\\frac{2k}{\\Delta x})T_P-\\frac{k}{\\Delta x}(T_E+T_W)=CT_P^0$",
         "asked": ["25-3c", "a2-03"], "how": "C = rho c dx/dt, end node equation, matrix per time step, Gauss elimination."},
        {"id": "N4", "name": "Transient, fully explicit", "formula": "$T_i^{n+1}=Fo(T_{i-1}+T_{i+1})+(1-2Fo)T_i$",
         "asked": ["m26b-1c", "a2-03"], "how": "Pick dt from stability, update formulas for node 1, interior and surface node, table of steps."},
    ],
    "revision": {
        "formulas": [
            {"name": "FVM algebraic equation", "latex": "$C_{AP}\\phi_P=C_{AE}\\phi_E+C_{AW}\\phi_W+S_u$", "symbols": "C_AW = k_w/dx_w, C_AE = k_e/dx_e, C_AP = C_AW + C_AE - S_p dx, S_u = S_c dx"},
            {"name": "Convective end node", "latex": "$(\\frac{k}{\\Delta x}+h)T_1-\\frac{k}{\\Delta x}T_2=hT_\\infty+\\dot q\\frac{\\Delta x}{2}$", "symbols": "half control volume; h coefficient; T_inf ambient"},
            {"name": "Fin interior", "latex": "$C_{AP}=\\frac{2kA_c}{\\Delta x}+hP\\Delta x,\\ S_u=hPT_\\infty\\Delta x$", "symbols": "A_c cross-section, P = 2b"},
            {"name": "Explicit update and stability", "latex": "$T_P=Fo(T_E+T_W)+(1-2Fo)T_P,\\ Fo\\le\\frac12$", "symbols": "Fo = alpha dt / dx^2, alpha = k/(rho c)"},
            {"name": "Implicit interior", "latex": "$(C+\\frac{2k}{\\Delta x})T_P-\\frac{k}{\\Delta x}(T_E+T_W)=CT_P^0$", "symbols": "C = rho c dx / dt"},
        ],
        "definitions": [
            {"term": "Control volume", "def": "The cell around a node over which the governing equation is integrated, from face w to face e."},
            {"term": "Half control volume", "def": "The cell of a boundary node, width dx/2, carrying the boundary flux or convection."},
            {"term": "Fourier number", "def": "Fo = alpha dt / dx^2, the dimensionless time step; explicit needs Fo <= 1/2."},
        ],
        "mustDraw": [
            {"title": "Control volume with W, P, E, w, e", "hint": "dx_w, dx, dx_e marked, shaded CV, piecewise linear profile below"},
            {"title": "Grid of N control volumes with half CVs at the ends", "hint": "N+1 nodes, end nodes on the boundary"},
        ],
        "twoMarkers": [
            {"q": "How many nodes do 4 control volumes give?", "a": "Five, with the end nodes on the boundaries."},
            {"q": "Write the explicit stability condition.", "a": "Fo = alpha dt / dx^2 <= 1/2, i.e. dt <= dx^2/(2 alpha)."},
            {"q": "Why does a fin have a source term?", "a": "Convection from the surface removes hP(T - T_inf) per metre."},
        ],
        "sevenMarkers": [
            {"title": "General FVM procedure", "steps": ["discretise the domain into control volumes", "integrate over w to e", "assume piecewise linear profile", "algebraic equation with C coefficients", "boundary conditions as half CVs", "solve by Gauss elimination"], "keywords": ["control volume", "profile", "C_AP", "Gauss elimination"]},
            {"title": "Steady rod, fixed ends", "steps": ["GDE", "BCs", "N = 1 + L/dx", "coefficient table", "interior equation", "matrix and elimination", "back-substitution"], "keywords": ["coefficient table", "forward elimination", "backward substitution"]},
        ],
        "checklist": ["Draw the control volume figure first", "State N = 1 + L/dx and dx", "Write the coefficient table, then the interior equation", "Write each boundary node as a half control volume", "Show every elimination row with the pivot multiplier", "If no dt is printed, justify it by stability"],
    },
    "map": [
        {"h": "★★★ FVM procedure (theory, 7 marks): April Q3(a), MST-2 Q1(a)", "sub": ["Steps I to VI with the CV figure", "4-mark version: one line per step"]},
        {"h": "★★★ Steady rod and slab: April Q3(b), A2 Q1", "sub": ["25-3b answer: 100, 575, 800, 775, 500", "A2 Q1: 120, 157.5, 170, 157.5, 120, equals the analytical solution"]},
        {"h": "★★★ Fin: MST-2 Q1(b) = A2 Q2", "sub": ["coefficients 3.6, 7.23, 0.75; tip 3.615, 0.375", "T: 225, 219.44, 215.51, 213.16, 212.38; Q = 23.00 W"]},
        {"h": "★★★ Transient: April Q3(c), MST-2 Q1(c) = A2 Q3", "sub": ["implicit one step: 0, 146.41, 185.64, 196.15, 198.95, 199.65", "explicit dt <= 2.5 s, Fo = 0.4; implicit with half end storage"]},
    ],
}
json.dump(unit, open(OUT / "unit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"WROTE unit.json topic-1..3.json pyq-solutions.json; numeric asserts passed: {NASSERT[0]}")
