#!/usr/bin/env python3
"""Builds packs/ME46220/units/u2/*.json (unit.json, topic-1..4.json, pyq-solutions.json).

Every number in the solutions is computed here with exact fractions and asserted
against ref-answers.json, so a typo cannot reach the site.
Run:  python -I tools/gen_u2.py
"""
import json, os, sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
OUT = os.path.join(PACK, "units", "u2")
os.makedirs(OUT, exist_ok=True)
REF = json.load(open(os.path.join(PACK, "ref-answers.json"), encoding="utf-8"))

NCHECKS = 0


def Fr(x):
    return x if isinstance(x, Fraction) else Fraction(str(x))


def fm(x, dp=4):
    v = round(float(x), dp)
    s = "%.*f" % (dp, v)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s


def near(a, b, tol=6e-3):
    return abs(float(a) - float(b)) <= tol


def assert_list(name, got, ref, tol=6e-3):
    assert len(got) == len(ref), (name, len(got), len(ref))
    for g, r in zip(got, ref):
        assert near(g, r, tol), (name, [float(v) for v in got], ref)


# ---------------------------------------------------------------- linear algebra in sir's style
def eliminate(A, b):
    A = [[Fr(v) for v in r] for r in A]
    b = [Fr(v) for v in b]
    n = len(A)
    stages = []
    for k in range(n - 1):
        ops = []
        for i in range(k + 1, n):
            m = A[i][k]
            if m == 0:
                continue
            p = A[k][k]
            A[i] = [p * A[i][j] - m * A[k][j] for j in range(n)]
            b[i] = p * b[i] - m * b[k]
            ops.append((i + 1, k + 1, p, m))
        stages.append((ops, [r[:] for r in A], b[:]))
    return stages, A, b


def oplabel(i, k, p, m):
    lead = "" if p == 1 else fm(p)
    c = -m
    sgn = "+" if c > 0 else "-"
    mag = abs(c)
    mg = "" if mag == 1 else fm(mag)
    return r"R_%d\to %sR_%d%s%sR_%d" % (i, lead, i, sgn, mg, k)


def aug(A, b):
    n = len(A)
    rows = [" & ".join(fm(v) for v in A[i]) + " & " + fm(b[i]) for i in range(n)]
    return r"\left[\begin{array}{" + "c" * n + r"|c}" + r" \\ ".join(rows) + r"\end{array}\right]"


def system(A, b, names):
    n = len(A)
    def bm(rows):
        return r"\begin{bmatrix}" + r" \\ ".join(" & ".join(v if isinstance(v, str) and not v.replace('.', '').isdigit() else fm(v) for v in r) for r in rows) + r"\end{bmatrix}"
    return "$$" + bm(A) + bm([[nm] for nm in names]) + "=" + bm([[v] for v in b]) + "$$"


def backsub(U, c, dp=4, name="T"):
    n = len(U)
    T = [None] * n
    lines = []
    for i in range(n - 1, -1, -1):
        acc = Fr(c[i])
        num = fm(c[i], dp)
        for j in range(i + 1, n):
            if U[i][j] != 0:
                acc -= U[i][j] * T[j]
                u = U[i][j]
                mag = abs(u)
                coef = "" if mag == 1 else fm(mag, dp)
                num += (" + " if u < 0 else " - ") + (coef + "(" + fm(T[j], dp) + ")" if coef else fm(T[j], dp))
        T[i] = acc / U[i][i]
        if U[i][i] == 1:
            if num == fm(c[i], dp):
                lines.append("%s_{%d}&=%s" % (name, i + 1, fm(T[i], dp)))
            else:
                lines.append("%s_{%d}&=%s=%s" % (name, i + 1, num, fm(T[i], dp)))
        else:
            lines.append(r"%s_{%d}&=\frac{%s}{%s}=%s" % (name, i + 1, num, fm(U[i][i], dp), fm(T[i], dp)))
    order = lines  # sir writes T_n first and works up
    return T, "$$\\begin{aligned}" + r" \\ ".join(order) + r"\end{aligned}$$"


def py_expr(U, c, i, memo=None):
    n = len(U)
    parts = repr(float(c[i]))
    for j in range(i + 1, n):
        if U[i][j] != 0:
            parts += " - (%s)*(%s)" % (repr(float(U[i][j])), py_expr(U, c, j))
    return "(%s)/(%s)" % (parts, repr(float(U[i][i])))


def gauss(A, b, names, dp=4, label=""):
    """returns (steps, T, U, c): forward stages and back substitution as step dicts."""
    stages, U, c = eliminate(A, b)
    steps = []
    for idx, (ops, Am, bm_) in enumerate(stages):
        if not ops:
            continue
        say = "Forward elimination, column %d: " % (idx + 1) + ", ".join("$" + oplabel(*o[:4]) + "$" for o in ops)
        steps.append({"say": say, "latex": "$$" + aug(Am, bm_) + "$$"})
    T, bs = backsub(U, c, dp)
    steps.append({"say": "Backward substitution (from the last row up)", "latex": bs})
    return steps, T, U, c


def bs_checks(prefix, U, c, T, tol=1e-6):
    global NCHECKS
    out = []
    for i in range(len(T)):
        out.append({"name": "%s T%d by back-substitution" % (prefix, i + 1), "py": py_expr(U, c, i), "expect": float(T[i]), "tol": tol})
    NCHECKS += len(out)
    return out


def chk(name, py, expect, tol=1e-6):
    global NCHECKS
    NCHECKS += 1
    return {"name": name, "py": py, "expect": float(expect), "tol": tol}


def tab_nodes(xs, T, xl, dp=2):
    body = r" \\ ".join("%d & %s & %s" % (i + 1, xs[i], fm(T[i], dp)) for i in range(len(T)))
    return r"$$\begin{array}{c|c|c}\text{node} & " + xl + r" & T \\ \hline " + body + r"\end{array}$$"


def tab_time(times, hist, dp=3, cols=None, tl=r"t\,(\text{s})"):
    n = len(hist[0])
    head = tl + " & " + " & ".join("T_%d" % (j + 1) for j in range(n))
    body = r" \\ ".join(fm(times[s], 2) + " & " + " & ".join(fm(v, dp) for v in hist[s]) for s in range(len(hist)))
    return r"$$\begin{array}{c|" + "c" * n + "}" + head + r" \\ \hline " + body + r"\end{array}$$"


# ================================================================ SOLVE CASES
# ---- 25-2b
A_b = [[1, 0, 0, 0, 0], [-1, 2, -1, 0, 0], [0, -1, 2, -1, 0], [0, 0, -1, 2, -1], [0, 0, 0, 0, 1]]
b_b = [100, "0.05", "0.05", "0.05", 200]
st_b, T_b, U_b, c_b = gauss(A_b, b_b, None)
assert_list("25-2b", T_b, REF["25-2b"]["T"], 1e-9)

# ---- m26-3 (6 nodes)
d = Fr("2.01")
A_m3 = [[1, 0, 0, 0, 0, 0]] + [[0] * (i - 1) + [-1, d, -1] + [0] * (6 - i - 2) for i in range(1, 5)] + [[0, 0, 0, 0, -1, 1]]
b_m3 = [373, "12.73", "12.73", "12.73", "12.73", 100]
st_m3, T_m3, U_m3, c_m3 = gauss(A_m3, b_m3, None)
assert_list("m26-3", T_m3, REF["m26-3"]["six_nodes_T"], 6e-4)
# literal 5 nodes
d5 = 2 + Fr("0.125") ** 2
A_m35 = [[1, 0, 0, 0, 0]] + [[0] * (i - 1) + [-1, d5, -1] + [0] * (5 - i - 2) for i in range(1, 4)] + [[0, 0, 0, -1, 1]]
b_m35 = [373, 1273 * Fr("0.125") ** 2, 1273 * Fr("0.125") ** 2, 1273 * Fr("0.125") ** 2, 125]
_, T_m35, U_m35, c_m35 = gauss(A_m35, b_m35, None)
assert_list("m26-3 five", T_m35, REF["m26-3"]["five_nodes_T"], 6e-4)

# ---- 25-2c  (Fo = 0.5)
A_c = [[1, 0, 0, 0, 0, 0]] + [[0] * (i - 1) + [-1, 4, -1] + [0] * (6 - i - 2) for i in range(1, 5)] + [[0, 0, 0, 0, -1, 1]]
b_c = [0, 400, 400, 400, 400, 0]
st_c, T_c, U_c, c_c = gauss(A_c, b_c, None)
assert_list("25-2c", T_c, REF["25-2c"]["T_after_step_1"], 6e-4)

# ---- m26-4 (Fo = 1), 6 steps
def m264_step(Told):
    A = [[1, -1, 0, 0, 0], [-1, 3, -1, 0, 0], [0, -1, 3, -1, 0], [0, 0, -1, 3, -1], [0, 0, 0, 0, 1]]
    b = [0, Told[1], Told[2], Told[3], 250]
    return A, b

T0_m4 = [Fr(30)] * 4 + [Fr(250)]
hist_m4 = [T0_m4]
for _ in range(6):
    A, b = m264_step(hist_m4[-1])
    _, Tn, _, _ = gauss(A, b, None)
    hist_m4.append(Tn)
for s in range(7):
    assert_list("m26-4 step %d" % s, hist_m4[s], REF["m26-4"]["hist"][s], 6e-4)
st_m4, T_m4, U_m4, c_m4 = gauss(*m264_step(T0_m4), None)

# ---- a1-02 case 2 and case 1
def a102(diag, rhs):
    A = [[1, 0, 0, 0, 0]] + [[0] * (i - 1) + [-1, diag, -1] + [0] * (5 - i - 2) for i in range(1, 4)] + [[0, 0, 0, -1, 1]]
    b = [300, rhs, rhs, rhs, 50]
    return A, b

A_a2, b_a2 = a102(Fr("2.0125"), "2.5")
st_a2, T_a2, U_a2, c_a2 = gauss(A_a2, b_a2, None)
assert_list("a1-02 case2", T_a2, REF["a1-02"]["case2_1000_minus_5T"]["T"], 6e-3)
A_a1, b_a1 = a102(2, "2.5")
st_a1, T_a1, U_a1, c_a1 = gauss(A_a1, b_a1, None)
assert_list("a1-02 case1", T_a1, REF["a1-02"]["case1_uniform_1000"]["T"], 6e-3)
q0_a2 = -(T_a2[1] - T_a2[0]) / Fr("0.05")
q0_a1 = -(T_a1[1] - T_a1[0]) / Fr("0.05")
assert near(q0_a2, REF["a1-02"]["case2_1000_minus_5T"]["flux_x0_numerical"], 0.01)
assert near(q0_a1, REF["a1-02"]["case1_uniform_1000"]["flux_x0_numerical"], 0.01)

# ---- a1-03: explicit and implicit
def a103_explicit(T):
    return [T[0]] + [(T[i - 1] + T[i + 1]) / 2 for i in range(1, 4)] + [T[4]]

def a103_implicit_system(T):
    A = [[1, 0, 0, 0, 0], [-1, 4, -1, 0, 0], [0, -1, 4, -1, 0], [0, 0, -1, 4, -1], [0, 0, 0, 0, 1]]
    b = [250, 2 * T[1], 2 * T[2], 2 * T[3], 250]
    return A, b

T0_a3 = [Fr(250), Fr(30), Fr(30), Fr(30), Fr(250)]
ex_hist = [T0_a3]
for _ in range(4):
    ex_hist.append(a103_explicit(ex_hist[-1]))
for s in range(5):
    assert_list("a1-03 explicit %d" % s, ex_hist[s], REF["a1-03"]["explicit_hist"][s], 1e-9)
im_hist = [T0_a3]
im_sys = []
for _ in range(4):
    A, b = a103_implicit_system(im_hist[-1])
    steps_, Tn, Un, cn = gauss(A, b, None)
    im_sys.append((A, b, steps_, Tn, Un, cn))
    im_hist.append(Tn)
for s in range(5):
    assert_list("a1-03 implicit %d" % s, im_hist[s], REF["a1-03"]["implicit_hist"][s], 6e-4)

# ================================================================ topic builders
T = r"\\"  # not used in latex strings below; kept for readability of this script


def svg_grid():
    return ("<svg viewBox='0 0 520 170' role='img'><g stroke='currentColor' fill='none' stroke-width='2'>"
            "<line x1='40' y1='70' x2='480' y2='70'/>"
            + "".join("<circle cx='%d' cy='70' r='7' fill='currentColor'/>" % x for x in (40, 150, 260, 370, 480))
            + "<line x1='150' y1='100' x2='260' y2='100'/><line x1='150' y1='94' x2='150' y2='106'/><line x1='260' y1='94' x2='260' y2='106'/>"
            "<line x1='40' y1='28' x2='40' y2='62' stroke-dasharray='4 3'/><line x1='480' y1='28' x2='480' y2='62' stroke-dasharray='4 3'/>"
            "</g><g fill='currentColor' font-size='14' text-anchor='middle'>"
            + "".join("<text x='%d' y='52'>%d</text>" % (x, i + 1) for i, x in enumerate((40, 150, 260, 370, 480)))
            + "<text x='205' y='122'>dx</text><text x='40' y='20'>x = 0 (boundary node)</text><text x='480' y='20'>x = L (boundary node)</text>"
            "<text x='260' y='155'>N = 5 nodes, 4 divisions, dx = L/4</text></g></svg>")


def svg_stencil():
    return ("<svg viewBox='0 0 520 210' role='img'><g stroke='currentColor' fill='none' stroke-width='2'>"
            "<line x1='60' y1='50' x2='460' y2='50'/><line x1='60' y1='150' x2='460' y2='150'/>"
            + "".join("<circle cx='%d' cy='50' r='7' fill='currentColor'/><circle cx='%d' cy='150' r='7' fill='currentColor'/>" % (x, x) for x in (110, 260, 410))
            + "<line x1='110' y1='57' x2='260' y2='143' stroke-dasharray='4 3'/><line x1='260' y1='57' x2='260' y2='143' stroke-dasharray='4 3'/><line x1='410' y1='57' x2='260' y2='143' stroke-dasharray='4 3'/>"
            "</g><g fill='currentColor' font-size='14' text-anchor='middle'>"
            "<text x='110' y='35'>i-1</text><text x='260' y='35'>i</text><text x='410' y='35'>i+1</text>"
            "<text x='30' y='55'>n+1</text><text x='30' y='155'>n</text>"
            "<text x='260' y='185'>implicit: the three new values at n+1 are tied to the one old value at n</text></g></svg>")


def short(i, marks, q, a):
    return {"id": i, "marks": marks, "q": q, "a": a}


def mcq(i, q, opts, ans, why):
    return {"id": i, "marks": 1, "q": q, "options": opts, "answer": ans, "why": why}


# ---------------------------------------------------------------- unit.json
unit = {
    "id": "u2", "no": 2, "title": "Finite difference method",
    "syllabus": "FD derivation, accuracy, elliptic and parabolic problems, explicit and implicit",
    "blurb": "Replace derivatives by differences between grid values, then solve the resulting set of equations by Gauss elimination, for steady and for unsteady 1-D conduction.",
    "weight": "One of five end-semester questions: 14 of 70 marks. In April 2025 it was (a) accuracy of FD solutions, 7 marks theory, then (b) steady FDM OR (c) transient FDM, 7 marks each. MST-1 asked both numericals at 10 marks.",
    "topicOrder": ["u2-t1", "u2-t2", "u2-t3", "u2-t4"],
    "numericalTypes": [
        {"id": "N1", "name": "Steady 1-D conduction with heat source, fixed / flux / insulated ends",
         "formula": r"$-T_{i-1}+(2+\epsilon)T_i-T_{i+1}=S_u,\quad S_u=\dfrac{q_G\,\Delta x^2}{k}$",
         "asked": ["25-2b", "m26-3", "a1-02"],
         "how": "Steps I to V: GDE, BCs, N nodes and dx, one equation per interior node (CDS), boundary rows (T fixed, or T_N - T_(N-1) = q dx/k for a flux end), then Gauss elimination and back-substitution."},
        {"id": "N2", "name": "Transient 1-D conduction, fully implicit, one or more steps",
         "formula": r"$-Fo\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\,T_{i+1}^{n+1}=T_i^n,\quad Fo=\dfrac{\alpha\,\Delta t}{\Delta x^2}$",
         "asked": ["25-2c", "m26-4", "a1-03"],
         "how": "Find alpha and Fo first. Write the coefficient row, the insulated row T_1 - T_2 = 0 or T_6 - T_5 = 0, the fixed rows, then Gauss elimination for each time step. The old values go on the right side."},
        {"id": "N3", "name": "Transient 1-D conduction, fully explicit (FTCS)",
         "formula": r"$T_i^{n+1}=Fo\,T_{i-1}^n+(1-2Fo)T_i^n+Fo\,T_{i+1}^n,\quad Fo\le\tfrac12$",
         "asked": ["a1-03"],
         "how": "Pick dt from Fo = 0.5 when none is given. Then every new value is a direct average of old values, no matrix. Boundary nodes keep their fixed value."},
    ],
    "revision": {
        "formulas": [
            {"name": "Central difference, second derivative", "latex": r"$\dfrac{d^2T}{dx^2}\Big|_i=\dfrac{T_{i+1}-2T_i+T_{i-1}}{\Delta x^2}$", "symbols": "T_i value at node i; dx node spacing"},
            {"name": "Steady interior equation with source", "latex": r"$-T_{i-1}+2T_i-T_{i+1}=S_u,\ \ S_u=\dfrac{q_G\Delta x^2}{k}$", "symbols": "q_G heat generation W/m^3; k conductivity; for q_G = q0 + beta T the diagonal becomes 2 - beta dx^2/k"},
            {"name": "Flux end (one-sided)", "latex": r"$T_N-T_{N-1}=\dfrac{q\,\Delta x}{k}$", "symbols": "q heat flux into the slab at the right end; insulated is q = 0"},
            {"name": "Fourier number", "latex": r"$Fo=\dfrac{\alpha\,\Delta t}{\Delta x^2},\ \ \alpha=\dfrac{k}{\rho c}$", "symbols": "alpha diffusivity m^2/s; dt time step s"},
            {"name": "Theta scheme", "latex": r"$T_i^{n+1}-T_i^n=Fo\{\theta\,\delta^2T^{n+1}+(1-\theta)\,\delta^2T^n\}$", "symbols": "theta 0 explicit, 1 implicit, 0.5 Crank-Nicolson; delta^2 T = T_(i+1) - 2T_i + T_(i-1)"},
            {"name": "Explicit stability", "latex": r"$Fo\le\tfrac12\ \Leftrightarrow\ \Delta t\le\dfrac{\Delta x^2}{2\alpha}$", "symbols": "implicit is unconditionally stable"},
        ],
        "definitions": [
            {"term": "Finite difference method", "def": "Replace each derivative in the governing equation by a difference of nodal values (from the Taylor series), giving one algebraic equation per node."},
            {"term": "Consistency", "def": "The FDE becomes the PDE as dx and dt tend to zero, so the truncation error goes to zero."},
            {"term": "Stability", "def": "A scheme is stable if round-off errors are not amplified as the calculation proceeds."},
            {"term": "Convergence", "def": "The FD solution approaches the PDE solution as dx and dt tend to zero. Consistency + stability gives convergence (Lax)."},
            {"term": "Fourier number", "def": "Dimensionless time step Fo = alpha dt / dx^2."},
        ],
        "mustDraw": [
            {"title": "1-D grid with N nodes and dx", "hint": "boundary nodes on x = 0 and x = L, label node numbers 1..N and one dx"},
            {"title": "Space-time stencil for the theta scheme", "hint": "nodes i-1, i, i+1 at time n and n+1; mark which are known and unknown"},
        ],
        "twoMarkers": [
            {"q": "Write the central difference for the second derivative.", "a": "(T_(i+1) - 2 T_i + T_(i-1)) / dx^2."},
            {"q": "State the stability limit of the fully explicit scheme.", "a": "Fo <= 1/2, that is dt <= dx^2 / (2 alpha)."},
            {"q": "What is the insulated-end row at node 1?", "a": "T_1 - T_2 = 0, from dT/dx = 0 with a one-sided difference."},
            {"q": "State the Lax equivalence theorem.", "a": "For a linear problem, consistency plus stability gives convergence."},
        ],
        "sevenMarkers": [
            {"title": "Steady 1-D FDM (heat source, fixed or flux ends)",
             "steps": ["Step I: GDE k T'' + q_G = 0", "Step II: boundary conditions", "Step III: N nodes, dx; central difference gives -T(i-1) + 2T(i) - T(i+1) = Su", "Step IV: boundary rows", "Step V: matrix, forward elimination, back-substitution, final table"],
             "keywords": ["GDE", "CDS", "Su = q dx^2 / k", "Gauss elimination", "backward substitution"]},
            {"title": "Transient 1-D FDM, fully implicit",
             "steps": ["Step I: dT/dt = alpha d2T/dx2", "Step II: IC and BCs", "Step III: grid, alpha, Fo, implicit equation", "Step IV: discretise IC and BCs", "Step V: Gauss elimination for each time step"],
             "keywords": ["Fo", "(1 + 2Fo)", "unconditionally stable", "insulated T1 = T2", "time marching"]},
            {"title": "Accuracy of FD solutions",
             "steps": ["consistency: FDE to PDE, truncation error to 0", "stability: round-off not amplified", "convergence: FD solution to PDE solution", "Lax: consistency + stability gives convergence"],
             "keywords": ["truncation error", "round-off", "Lax equivalence"]},
        ],
        "checklist": [
            "Write Steps I to V in order with the headings",
            "Nodes on the boundaries: N divisions give N+1 nodes, dx = L/N",
            "Do not round coefficients (2.0125, 2.01)",
            "Flux or insulated end uses the one-sided row, not a ghost node",
            "Write alpha and Fo before the transient matrix",
            "Show forward elimination rows and then back-substitution",
            "Finish with a table of node, x or t, and T with units",
        ],
    },
    "map": [
        {"h": "Steady FDM with source: 3 times (25-2b, m26-3, a1-02)", "sub": ["25-2b: uniform 1000 W/m^3, fixed ends, 5 nodes, Su = 0.05", "m26-3 and a1-02: source depends on T and a heater flux end: T_N - T_(N-1) = q dx/k"]},
        {"h": "Transient FDM, fully implicit: 3 times (25-2c, m26-4, a1-03)", "sub": ["25-2c and m26-4: insulated end, one row T1 = T2 style, Fo = 0.5 and Fo = 1", "a1-03: both ends fixed, explicit AND implicit, 4 steps each"]},
        {"h": "Accuracy theory: consistency, stability, convergence (25-2a, 7 marks)", "sub": ["sir's three definitions plus Lax; written word for word in the exam"]},
    ],
}

# ---------------------------------------------------------------- topic 1
G_ex_A = [[2, -1, 0], [-1, 2, -1], [0, -1, 2]]
G_ex_b = [1, 0, 1]
g_steps, g_T, g_U, g_c = gauss(G_ex_A, G_ex_b, None)
assert [float(v) for v in g_T] == [1.0, 1.0, 1.0]
gs = [[0.0, 0.0, 0.0]]
x = [0.0, 0.0, 0.0]
for it in range(3):
    x = [(1 + x[1]) / 2, (0 + x[0] + x[2]) / 2, (1 + x[1]) / 2]
    # Gauss-Seidel uses the new value at once
    x0 = x[:]
gs_vals = []
xg = [0.0, 0.0, 0.0]
for it in range(3):
    xg[0] = (1 + xg[1]) / 2
    xg[1] = (0 + xg[0] + xg[2]) / 2
    xg[2] = (1 + xg[1]) / 2
    gs_vals.append(xg[:])
assert gs_vals[0] == [0.5, 0.25, 0.625] and gs_vals[1] == [0.625, 0.625, 0.8125]


def t1():
    return {
        "id": "u2-t1", "unit": "u2", "order": 1,
        "title": "Finite difference formulas, Gauss elimination and Gauss-Seidel",
        "priority": "medium",
        "intro": {
            "what": "A finite difference formula replaces a derivative by a combination of values at neighbouring grid points. The Taylor series gives these formulas. Once every node has its equation, you get a set of linear equations that you solve by Gauss elimination (direct) or Gauss-Seidel (iterative).",
            "why": "Every numerical in this unit ends with a matrix solved by Gauss elimination, and the 7-mark theory can ask you to derive the formulas. Sir's slides 39 to 48 are exactly this topic.",
            "learn": ["write the Taylor series for the node on each side and get forward, backward and central formulas",
                      "derive the second-derivative formula (T_(i+1) - 2 T_i + T_(i-1)) / dx^2",
                      "do Gauss elimination in sir's way: forward elimination rows, then backward substitution",
                      "do Gauss-Seidel iterations and say when each method is used"],
        },
        "beginner": [
            {"h": "What 'finite difference' means", "body": [
                "A derivative is the slope of a curve at one point. A computer cannot take a limit, so it uses the slope between two nearby points instead. The nearby points are the nodes of a grid with spacing dx.",
                "Node i sits at x_i, its left neighbour is node i-1 and its right neighbour is node i+1. The value of the unknown at node i is written T_i."]},
            {"h": "Taylor series gives the formulas", "body": [
                "Write the value one step to the right: T_(i+1) = T_i + dx T' + (dx^2/2) T'' + (dx^3/6) T''' + ... and one step to the left: T_(i-1) = T_i - dx T' + (dx^2/2) T'' - (dx^3/6) T''' + ...",
                "Rearrange the first for T' and you get the forward difference (T_(i+1) - T_i)/dx. Rearrange the second and you get the backward difference (T_i - T_(i-1))/dx. Subtract the second from the first: the T'' terms cancel and you get the central difference (T_(i+1) - T_(i-1))/(2 dx).",
                "Add the two series: the T' terms cancel. Rearranging gives T'' = (T_(i+1) - 2 T_i + T_(i-1))/dx^2. This one is the workhorse of the whole unit, because the heat equation has a second derivative.",
                "Sir's slides write the dropped terms as H.O.T. (higher order terms) and never print the order. From the series the first dropped term is of size dx for forward and backward differences and of size dx^2 for the central ones. Say 'forward and backward O(dx), central O(dx^2)' in the exam."]},
            {"h": "From formulas to a set of equations", "body": [
                "Put the central second difference into the governing equation at every interior node. Each node gives one linear equation in the three values T_(i-1), T_i, T_(i+1). The boundary nodes give their own equations from the boundary conditions.",
                "N nodes give N equations in N unknowns. Because each equation only touches neighbours, the matrix has three non-zero diagonals (a tridiagonal matrix)."]},
            {"h": "Gauss elimination (direct method)", "body": [
                "Write the system as an augmented matrix [A : b]. Forward elimination turns every entry below the diagonal into 0 by combining rows, giving an upper triangular matrix. Backward substitution then finds the last unknown first and works up.",
                "Sir's way of eliminating: to remove a -1 below a pivot p, multiply the lower row by p and add the upper row (for an entry of -c, add c times the upper row). For a pivot 2: R3 -> 2 R3 + R2. For a pivot 1 (the first row): R2 -> R2 + R1. Do not divide the rows, so no coefficient is rounded.",
                "The slides' general form is a_ij -> a_ij - (a_ik/a_kk) a_kj, b_i -> b_i - (a_ik/a_kk) b_k, and x_n = b_n/a_nn, then x_(n-1) = (b_(n-1) - a_(n-1,n) x_n)/a_(n-1,n-1) and so on up to x_1."]},
            {"h": "Gauss-Seidel (iterative method)", "body": [
                "Solve each equation for its own unknown. Start from a guess (often all zeros). Sweep through the nodes in order, and use each newly computed value immediately in the next equation. Repeat until the values stop changing.",
                "It works when the diagonal dominates the row (as in our heat equations). Direct elimination gives the exact answer in one pass; Gauss-Seidel needs several sweeps but is simple to code. TDMA is not in sir's slides, so do not write it."]},
        ],
        "figures": [],
        "definitions": {
            "dense": "A finite difference formula approximates a derivative by nodal values, derived from the Taylor series: forward (T_(i+1) - T_i)/dx, backward (T_i - T_(i-1))/dx, central (T_(i+1) - T_(i-1))/(2dx), and second derivative (T_(i+1) - 2T_i + T_(i-1))/dx^2. The resulting linear system is solved directly by Gauss elimination (forward elimination, backward substitution) or iteratively by Gauss-Seidel.",
            "book": "Taylor: phi_(i+1) = phi_i + dx phi' + dx^2/2! phi'' + ... ; phi_(i-1) = phi_i - dx phi' + dx^2/2! phi'' - ... Central second derivative: (phi_(i+1) - 2 phi_i + phi_(i-1))/dx^2 + H.O.T.",
            "simple": "Slope from two neighbours instead of a limit; then solve the equations one node at a time or all together.",
            "real": "Estimating the speed of a car from two photos taken a second apart.",
        },
        "formulas": [
            {"id": "u2-t1-F1", "name": "Forward, backward, central first derivative",
             "latex": r"$$\frac{d\phi}{dx}\Big|_i=\frac{\phi_{i+1}-\phi_i}{\Delta x},\quad \frac{\phi_i-\phi_{i-1}}{\Delta x},\quad \frac{\phi_{i+1}-\phi_{i-1}}{2\Delta x}$$",
             "symbols": [{"sym": "$\\phi_i$", "meaning": "value at node i", "unit": "same as phi"}, {"sym": "$\\Delta x$", "meaning": "node spacing", "unit": "m"}],
             "when": "Slope at node i from its neighbours.", "conditions": "Equal spacing.", "mistakes": ["dividing the central difference by dx instead of 2 dx"]},
            {"id": "u2-t1-F2", "name": "Central second derivative",
             "latex": r"$$\frac{d^2\phi}{dx^2}\Big|_i=\frac{\phi_{i+1}-2\phi_i+\phi_{i-1}}{\Delta x^2}$$",
             "symbols": [{"sym": "$\\phi_i$", "meaning": "value at node i", "unit": "-"}],
             "when": "Any diffusion term.", "conditions": "Equal spacing.", "mistakes": ["forgetting the 2 on the middle term", "dividing by dx instead of dx squared"]},
            {"id": "u2-t1-F3", "name": "Gauss-Seidel update",
             "latex": r"$$x_i^{k+1}=\frac{b_i}{a_{ii}}-\Big[\sum_{j<i}\frac{a_{ij}}{a_{ii}}x_j^{k+1}+\sum_{j>i}\frac{a_{ij}}{a_{ii}}x_j^{k}\Big]$$",
             "symbols": [{"sym": "$k$", "meaning": "iteration number", "unit": "-"}],
             "when": "Iterative solution.", "conditions": "Diagonally dominant matrix converges.", "mistakes": ["using old values for nodes already updated in the same sweep"]},
        ],
        "examples": [
            {"id": "u2-t1-e1", "level": "easy",
             "question": "For f(x) = x^2 at x = 1 with dx = 0.1, find the forward, backward and central first derivatives and the central second derivative. (Practice numbers, not from a paper.)",
             "given": [{"sym": "$f$", "val": "x^2", "unit": ""}, {"sym": "$\\Delta x$", "val": "0.1", "unit": ""}],
             "find": "four difference values; exact f' = 2, f'' = 2",
             "why": "Shows that the central formula is exact for a parabola and the one-sided formulas are not.",
             "steps": [
                 {"say": "Values: f(0.9) = 0.81, f(1) = 1, f(1.1) = 1.21.", "latex": ""},
                 {"say": "Forward.", "latex": "$$\\frac{1.21-1}{0.1}=2.1$$"},
                 {"say": "Backward.", "latex": "$$\\frac{1-0.81}{0.1}=1.9$$"},
                 {"say": "Central, first derivative.", "latex": "$$\\frac{1.21-0.81}{0.2}=2.0$$"},
                 {"say": "Central, second derivative.", "latex": "$$\\frac{1.21-2(1)+0.81}{0.01}=2.0$$"}],
             "answer": {"text": "forward 2.1, backward 1.9, central 2.0, second derivative 2.0"},
             "check": [chk("forward", "(1.21-1)/0.1", 2.1, 1e-6), chk("backward", "(1-0.81)/0.1", 1.9, 1e-6),
                       chk("central", "(1.21-0.81)/0.2", 2.0, 1e-6), chk("second", "(1.21-2*1+0.81)/0.01", 2.0, 1e-6)],
             "source": "practice example"},
            {"id": "u2-t1-e2", "level": "exam",
             "question": "Solve by Gauss elimination (sir's way): 2 T1 - T2 = 1, -T1 + 2 T2 - T3 = 0, -T2 + 2 T3 = 1. (Practice system with the same shape as the heat-conduction matrices.)",
             "given": [{"sym": "$A$", "val": "tridiagonal 2, -1", "unit": ""}, {"sym": "$b$", "val": "(1, 0, 1)", "unit": ""}],
             "find": "T1, T2, T3",
             "why": "Same row operations as every steady FDM question: forward elimination to upper triangular, then backward substitution.",
             "steps": [{"say": "Augmented matrix.", "latex": "$$" + aug(G_ex_A, G_ex_b) + "$$"}] + g_steps +
                      [{"say": "Check in the first equation.", "latex": "$$2(1)-1=1\\ \\checkmark$$"}],
             "answer": {"text": "T1 = T2 = T3 = 1"},
             "check": bs_checks("e2", g_U, g_c, g_T) + [chk("row 1 check", "2*1-1", 1.0)],
             "source": "practice example in sir's style"},
            {"id": "u2-t1-e3", "level": "easy",
             "question": "Do three Gauss-Seidel sweeps on the same system, starting from T = (0, 0, 0).",
             "given": [{"sym": "$T^0$", "val": "(0, 0, 0)", "unit": ""}],
             "find": "T after each sweep",
             "why": "Shows the iteration creeping to the exact answer (1, 1, 1) that elimination gave in one pass.",
             "steps": [
                 {"say": "Rewrite each equation for its own unknown.", "latex": "$$T_1=\\frac{1+T_2}{2},\\quad T_2=\\frac{T_1+T_3}{2},\\quad T_3=\\frac{1+T_2}{2}$$"},
                 {"say": "Sweep 1 (new values used at once).", "latex": "$$T_1=0.5,\\ T_2=\\frac{0.5+0}{2}=0.25,\\ T_3=\\frac{1+0.25}{2}=0.625$$"},
                 {"say": "Sweep 2.", "latex": "$$T_1=\\frac{1+0.25}{2}=0.625,\\ T_2=\\frac{0.625+0.625}{2}=0.625,\\ T_3=\\frac{1+0.625}{2}=0.8125$$"},
                 {"say": "Sweep 3.", "latex": "$$T_1=0.8125,\\ T_2=0.8125,\\ T_3=0.90625$$"}],
             "answer": {"text": "(0.5, 0.25, 0.625), then (0.625, 0.625, 0.8125), then (0.8125, 0.8125, 0.90625), moving towards (1, 1, 1)"},
             "check": [chk("sweep1 T2", "(0.5+0)/2", 0.25), chk("sweep2 T2", "(0.625+0.625)/2", 0.625), chk("sweep2 T3", "(1+0.625)/2", 0.8125),
                       chk("sweep3 T3", "(1+0.8125)/2", 0.90625)],
             "source": "practice example"},
        ],
        "exam": {
            "two": "Write the central second-difference formula, or one line each on Gauss elimination (direct) and Gauss-Seidel (iterative).",
            "three": "Derive the forward and central first-derivative formulas from the Taylor series, with the dropped term named H.O.T.",
            "seven": "Derive all four formulas from the two Taylor series (write both series, then add or subtract), or show a 3x3 Gauss elimination with the row operations and the back-substitution.",
            "mistakes": ["writing T'' = (T_(i+1) - T_(i-1))/(2dx)", "using old values in Gauss-Seidel inside the same sweep", "dividing rows during elimination and rounding", "back-substituting from the first row instead of the last"],
        },
        "recall": {
            "short": [
                short("u2-t1-s1", 2, "Write the central difference formula for the second derivative.", "d2T/dx2 at i = (T_(i+1) - 2 T_i + T_(i-1)) / dx^2, from adding the two Taylor series."),
                short("u2-t1-s2", 2, "Which formulas come from subtracting the two Taylor series?", "The central first derivative (T_(i+1) - T_(i-1)) / (2 dx), because the T'' terms cancel."),
                short("u2-t1-s3", 3, "Compare Gauss elimination and Gauss-Seidel.", "Gauss elimination is direct: forward elimination to an upper triangular matrix, then backward substitution gives the answer in one pass. Gauss-Seidel is iterative: solve each equation for its own unknown, use new values at once, repeat until converged."),
                short("u2-t1-s4", 2, "In sir's elimination how do you remove a -1 below a pivot 3?", "Multiply the lower row by 3 and add the upper row: R_lower -> 3 R_lower + R_upper. No division, so no rounding."),
            ],
            "mcq": [
                mcq("u2-t1-m1", "The central difference (T_(i+1) - T_(i-1))/(2 dx) is obtained by", ["adding the two Taylor series", "subtracting the backward series from the forward series", "multiplying the two series", "using only the forward series"], 1,
                    ["Adding cancels the first-derivative terms, which gives the second derivative.", "Correct: subtracting cancels the T'' terms and leaves 2 dx T'.", "Multiplying the series is not a method here.", "The forward series alone gives the forward difference."]),
                mcq("u2-t1-m2", "Which difference needs only the nodes i-1, i and i+1 and has a dx^2 in the denominator?", ["forward first derivative", "backward first derivative", "central second derivative", "central first derivative"], 2,
                    ["Forward uses nodes i and i+1 and divides by dx.", "Backward uses nodes i-1 and i and divides by dx.", "Correct: (T_(i+1) - 2T_i + T_(i-1))/dx^2.", "Central first derivative divides by 2 dx."]),
                mcq("u2-t1-m3", "Gauss-Seidel differs from Gauss elimination because it", ["needs no guess", "gives the exact answer in one pass", "is iterative and uses each updated value as soon as it is computed", "cannot be used for heat conduction"], 2,
                    ["Gauss-Seidel needs a starting guess.", "That describes the direct method.", "Correct.", "It can be used when the diagonal dominates, as in heat conduction."]),
                mcq("u2-t1-m4", "After forward elimination the matrix is", ["diagonal", "lower triangular", "upper triangular", "unchanged"], 2,
                    ["Diagonal would need back elimination as well.", "The entries below the diagonal are made zero, so it is upper triangular.", "Correct: backward substitution then starts from the last row.", "The rows have changed."]),
            ],
            "numerical": [
                {"id": "u2-t1-n1", "marks": 2, "level": "easy",
                 "question": "For f(x) = x^2 at x = 2 with dx = 0.5, find the central first derivative. (f(1.5) = 2.25, f(2.5) = 6.25.)",
                 "given": [{"sym": "$\\Delta x$", "val": "0.5", "unit": ""}], "find": "$f'(2)$",
                 "steps": [{"say": "Central formula.", "latex": "$$\\frac{6.25-2.25}{2(0.5)}=4$$"}],
                 "answer": {"text": "4 (exact value 4)"},
                 "check": [chk("central", "(6.25-2.25)/(2*0.5)", 4.0)]},
            ],
        },
        "summary": {
            "takeaways": [
                "Forward, backward and central formulas all come from the Taylor series for the two neighbours.",
                "Adding the two series gives the second derivative (T_(i+1) - 2T_i + T_(i-1))/dx^2.",
                "Each node gives one equation, so N nodes give an N by N tridiagonal system.",
                "Gauss elimination: multiply the lower row by the pivot and add the upper row, then substitute backwards.",
                "Gauss-Seidel solves each equation for its own unknown, uses new values at once and repeats until converged.",
            ],
            "oneMinute": "Taylor series for i+1 and i-1. Subtract for the central first derivative, add for the second derivative. Put it in the GDE at every node to get a tridiagonal system. Solve by Gauss elimination (forward rows, backward substitution) or Gauss-Seidel (iterate with updated values).",
        },
        "pyqRefs": ["25-2b", "25-2c"],
    }


# ---------------------------------------------------------------- topic 2
def t2():
    return {
        "id": "u2-t2", "unit": "u2", "order": 2,
        "title": "Steady 1-D conduction by FDM",
        "priority": "high",
        "intro": {
            "what": "Steady 1-D conduction with heat generation is k d2T/dx2 + q_G = 0. The finite difference method turns this into one algebraic equation per node, then boundary rows for fixed, flux and insulated ends, and solves the matrix by Gauss elimination.",
            "why": "This is the 7-mark numerical (b) of the April 2025 end-sem and the 10-mark Q3 of MST-1, and it comes back in Assignment 1. Same steps every time.",
            "learn": ["write Steps I to V in sir's layout", "get the interior equation including a source that depends on T", "write the fixed, flux and insulated end rows", "count nodes correctly: N divisions give N+1 nodes"],
        },
        "beginner": [
            {"h": "Sir's five steps", "body": [
                "Step I: write the governing equation (GDE). Step II: write the boundary conditions. Step III: discretise the domain (N nodes, dx) and the equation (one equation for each interior node). Step IV: discretise the boundary conditions (one row each end). Step V: solve the matrix by Gauss elimination and give the final table.",
                "Nodes sit on the boundaries. If the paper gives dx, then N = L/dx + 1 nodes. If it says 'N divisions', there are N+1 nodes and dx = L/N."]},
            {"h": "The interior equation", "body": [
                "Put the central second difference into k T'' + q_G = 0: k (T_(i+1) - 2T_i + T_(i-1))/dx^2 + q_G = 0. Rearranged: -T_(i-1) + 2 T_i - T_(i+1) = q_G dx^2 / k.",
                "The right side is called S_u. For q_G = 1000 W/m^3, k = 0.5 and dx = 0.005 m, S_u = 1000 (0.005)^2 / 0.5 = 0.05.",
                "If the source depends on temperature, q_G = q_0 + beta T, the beta T term moves to the left and the diagonal changes: -T_(i-1) + (2 - beta dx^2/k) T_i - T_(i+1) = q_0 dx^2 / k. For 1273 - T (beta = -1) and dx = 0.1, k = 1 this is 2.01 T_i and S_u = 12.73. For 1000 - 5T and dx = 0.05, k = 1 the diagonal is 2.0125 and S_u = 2.5."]},
            {"h": "Boundary rows", "body": [
                "Fixed temperature: the row just says T_1 = given value (a 1 on the diagonal, the value on the right side).",
                "Flux q entering the slab at the right end (a heater): use the one-sided difference k (T_N - T_(N-1))/dx = q, so T_N - T_(N-1) = q dx / k, written as -T_(N-1) + T_N = q dx/k. For q = 1000, dx = 0.1, k = 1 the right side is 100.",
                "Insulated end: q = 0, so T_N - T_(N-1) = 0 (or T_1 - T_2 = 0 on the left). Sir uses this first-order one-sided row, so the last node is a little off the exact answer. That is the method, not a slip.",
                "A flux that flows out of the slab would change the sign of the right side. The paper says heater, so heat enters."]},
            {"h": "Solving", "body": [
                "The matrix has 1 in the first row (fixed end), the pattern -1, d, -1 in the middle rows, and the flux row at the end. Do forward elimination (multiply the lower row by the pivot and add the upper row; for an entry of -c add c times the upper row) and back-substitute from the last node up.",
                "Always check one node by putting the answer back into its equation."]},
        ],
        "figures": [{"id": "u2-t2-f1", "kind": "svg", "svg": svg_grid(),
                     "alt": "A line with 5 nodes numbered 1 to 5 and the spacing dx between node 2 and node 3",
                     "caption": "FDM grid: nodes sit on the two boundaries; N = 5 nodes give 4 divisions and dx = L/4.",
                     "explain": ["Node 1 is at x = 0 and node 5 is at x = L: nodes are ON the boundaries.", "dx is the same between every pair of nodes.", "A boundary node carries the boundary condition in its row; interior nodes carry the governing equation."]}],
        "definitions": {
            "dense": "Steady 1-D conduction by FDM: replace d2T/dx2 in k T'' + q_G = 0 by the central difference at each interior node to get -T_(i-1) + 2T_i - T_(i+1) = q_G dx^2 / k, write boundary rows (fixed T, flux T_N - T_(N-1) = q dx / k, insulated T_N = T_(N-1)), and solve the tridiagonal system by Gauss elimination.",
            "book": "Nodes on the boundaries; dx = L/(N-1); central scheme; one-sided first-order flux condition.",
            "simple": "Every node becomes the average of its neighbours plus a source bump; the ends tell the system where to start.",
            "real": "Temperature along a heated rod whose ends are held or heated, found by balancing each small piece with its neighbours.",
        },
        "formulas": [
            {"id": "u2-t2-F1", "name": "Interior node equation", "latex": r"$$-T_{i-1}+\Big(2-\frac{\beta\,\Delta x^2}{k}\Big)T_i-T_{i+1}=\frac{q_0\,\Delta x^2}{k},\quad q_G=q_0+\beta T$$",
             "symbols": [{"sym": "$q_0,\\beta$", "meaning": "constant and T-dependent parts of the source", "unit": "W/m^3, W/m^3 K"}, {"sym": "$k$", "meaning": "conductivity", "unit": "W/mK"}],
             "when": "Every interior node.", "conditions": "Uniform grid, CDS.", "mistakes": ["forgetting dx squared", "wrong sign of beta"]},
            {"id": "u2-t2-F2", "name": "Flux end", "latex": r"$$T_N-T_{N-1}=\frac{q\,\Delta x}{k}$$",
             "symbols": [{"sym": "$q$", "meaning": "heat flux into the slab", "unit": "W/m^2"}],
             "when": "Heater or given-flux boundary.", "conditions": "First-order one-sided difference.", "mistakes": ["sign for heat leaving"]},
        ],
        "examples": [
            {"id": "u2-t2-e1", "level": "easy",
             "question": "Find S_u for k = 0.5 W/mK, q_G = 1000 W/m^3, dx = 0.005 m, and the flux-row right side for q = 1000 W/m^2, k = 1, dx = 0.1 m.",
             "given": [{"sym": "$q_G$", "val": "1000", "unit": "W/m^3"}, {"sym": "$\\Delta x$", "val": "0.005", "unit": "m"}], "find": "$S_u$ and $q\\Delta x/k$",
             "why": "These two numbers decide the right-hand side of every steady FDM answer.",
             "steps": [{"say": "Source term.", "latex": "$$S_u=\\frac{q_G\\Delta x^2}{k}=\\frac{1000(0.005)^2}{0.5}=0.05$$"},
                       {"say": "Flux row.", "latex": "$$\\frac{q\\Delta x}{k}=\\frac{1000(0.1)}{1}=100$$"}],
             "answer": {"text": "S_u = 0.05; flux row right side = 100"},
             "check": [chk("Su", "(1000*0.005**2)/0.5", 0.05), chk("flux row", "1000*0.1/1", 100.0)], "source": "sir's slides S60 and April 2025 Q2(b)"},
            {"id": "u2-t2-e2", "level": "exam",
             "question": "Source 1273 - T, k = 1, dx = 0.1 m: write the interior equation.",
             "given": [{"sym": "$q_G$", "val": "1273 - T", "unit": "W/m^3"}], "find": "diagonal and S_u",
             "why": "The -T in the source adds dx^2/k to the diagonal.",
             "steps": [{"say": "GDE.", "latex": "$$\\frac{d^2T}{dx^2}+\\frac{1273-T}{k}=0$$"},
                       {"say": "Central difference and collect T_i.", "latex": "$$-T_{i-1}+(2+\\Delta x^2)T_i-T_{i+1}=1273\\,\\Delta x^2\\ \\Rightarrow\\ -T_{i-1}+2.01\\,T_i-T_{i+1}=12.73$$"}],
             "answer": {"text": "-T(i-1) + 2.01 T(i) - T(i+1) = 12.73"},
             "check": [chk("diagonal", "2+0.1**2", 2.01), chk("Su", "1273*0.1**2", 12.73)], "source": "sir's slides S58 to S60 (MST-1 Q3)"},
        ],
        "exam": {
            "two": "Write the interior equation -T(i-1) + 2T(i) - T(i+1) = q_G dx^2/k with the meaning of S_u.",
            "three": "Write the three boundary rows: fixed T, flux T_N - T_(N-1) = q dx/k, insulated T_N = T_(N-1).",
            "seven": "Steps I to V with the grid sketch, interior equation, boundary rows, matrix, forward elimination, back-substitution and the final table.",
            "mistakes": ["wrong node count (5 equally spaced node points: sir uses 5 divisions, 6 nodes)", "dx^2 missing in S_u", "heater flux sign", "rounding the coefficient 2.0125 to 2"],
        },
        "recall": {
            "short": [
                short("u2-t2-s1", 2, "Write the interior node equation for steady conduction with uniform generation.", "-T_(i-1) + 2 T_i - T_(i+1) = q_G dx^2 / k."),
                short("u2-t2-s2", 2, "Write the discretised boundary row for a heater flux q at the last node.", "T_N - T_(N-1) = q dx / k, from the one-sided difference k (T_N - T_(N-1))/dx = q."),
                short("u2-t2-s3", 2, "How many nodes for L = 0.5 m and dx = 0.1 m?", "N = L/dx + 1 = 6 nodes, because the nodes sit on both boundaries."),
                short("u2-t2-s4", 3, "Why is the flux-end temperature slightly off in sir's method?", "The one-sided difference is only first order accurate, so the end node carries a larger error than the interior nodes. It is the method, not an arithmetic mistake."),
            ],
            "mcq": [
                mcq("u2-t2-m1", "For q_G = 1000 W/m^3, k = 0.5 W/mK and dx = 0.005 m, S_u equals", ["0.05", "0.5", "5", "0.0025"], 0,
                    ["Correct: 1000 x 0.005^2 / 0.5 = 0.05.", "Not the formula S_u = q dx^2 / k: 0.5 comes from a slip such as dividing by 0.05 instead of k.", "That uses dx instead of dx squared and no k.", "That is dx^2 times 100 without k."]),
                mcq("u2-t2-m2", "An insulated left end at node 1 gives the row", ["T_1 = 0", "T_1 - T_2 = 0", "T_1 + T_2 = 0", "2T_1 - T_2 = 0"], 1,
                    ["That is a fixed temperature of zero.", "Correct: dT/dx = 0 with a one-sided difference.", "That would force T_2 = -T_1.", "No such row comes from dT/dx = 0."]),
                mcq("u2-t2-m3", "A source q_G = 1000 - 5T with k = 1 and dx = 0.05 gives diagonal", ["2", "2.0125", "1.9875", "2.025"], 1,
                    ["That ignores the T-dependent part.", "Correct: 2 + 5 (0.05)^2 = 2.0125.", "The sign is wrong: -5T on the source adds to the diagonal.", "That doubles the 5T coefficient: 2 + 10 (0.05)^2 = 2.025."]),
                mcq("u2-t2-m4", "Five divisions on a slab give", ["5 nodes", "6 nodes", "4 nodes", "10 nodes"], 1,
                    ["Five nodes give 4 divisions.", "Correct: N divisions give N+1 nodes when the nodes sit on the boundaries.", "That would be 3 divisions.", "No such rule."]),
            ],
            "numerical": [
                {"id": "u2-t2-n1", "marks": 3, "level": "easy",
                 "question": "A slab has k = 1, dx = 0.1 and a heater flux of 500 W/m^2 at the last node. Write the flux row. (Practice numbers.)",
                 "given": [{"sym": "$q$", "val": "500", "unit": "W/m^2"}], "find": "right side of the row",
                 "steps": [{"say": "One-sided difference.", "latex": "$$-T_{N-1}+T_N=\\frac{q\\Delta x}{k}=\\frac{500(0.1)}{1}=50$$"}],
                 "answer": {"text": "-T(N-1) + T(N) = 50"},
                 "check": [chk("rhs", "500*0.1/1", 50.0)]},
            ],
        },
        "summary": {
            "takeaways": [
                "Write Steps I to V: GDE, BCs, grid and interior equation, boundary rows, Gauss elimination.",
                "Interior equation: -T(i-1) + 2T(i) - T(i+1) = q_G dx^2 / k; a source in T changes the diagonal.",
                "Nodes sit on the boundaries: N divisions give N+1 nodes and dx = L/N.",
                "Fixed end: T = value. Flux end: T_N - T_(N-1) = q dx/k. Insulated end: T_N = T_(N-1).",
                "Do not round coefficients; forward-eliminate, back-substitute, then check one node in its own equation.",
            ],
            "oneMinute": "k T'' + q_G = 0 becomes -T(i-1) + (2 - beta dx^2/k) T(i) - T(i+1) = q0 dx^2/k at every interior node. Ends: fixed T, flux q dx/k, or insulated zero. Matrix, Gauss elimination, back-substitute, table.",
        },
        "pyqRefs": ["25-2b", "m26-3", "a1-02"],
    }


# ---------------------------------------------------------------- topic 3
def t3():
    return {
        "id": "u2-t3", "unit": "u2", "order": 3,
        "title": "Unsteady 1-D conduction by FDM",
        "priority": "high",
        "intro": {
            "what": "The 1-D heat equation dT/dt = alpha d2T/dx2 is solved by marching in time. The theta scheme blends the old and new time levels: theta = 0 is fully explicit, theta = 1 is fully implicit, theta = 0.5 is Crank-Nicolson. The Fourier number Fo = alpha dt / dx^2 controls stability.",
            "why": "The 7-mark numerical (c) of April 2025 and MST-1 Q4 are both fully implicit with an insulated end, and Assignment 1 Q3 asks explicit and implicit together.",
            "learn": ["compute alpha and Fo first", "write the explicit and implicit equations", "write the insulated and fixed rows", "state the stability result of each scheme", "pick dt from Fo when the paper gives none"],
        },
        "beginner": [
            {"h": "Time marching", "body": [
                "You know the temperatures at time level n (the initial condition at n = 0). The aim is the temperatures at n+1, one time step dt later. Repeat for as many steps as asked.",
                "Alpha = k / (rho c) is the thermal diffusivity. Fo = alpha dt / dx^2 is a dimensionless time step: how far heat diffuses in one step compared with the grid size."]},
            {"h": "The theta scheme", "body": [
                "Write T_i^(n+1) - T_i^n = Fo { theta (T_(i+1)^(n+1) - 2T_i^(n+1) + T_(i-1)^(n+1)) + (1 - theta)(T_(i+1)^n - 2T_i^n + T_(i-1)^n) }.",
                "theta = 0: the right side uses only old values. Fully explicit: T_i^(n+1) = Fo T_(i-1)^n + (1 - 2Fo) T_i^n + Fo T_(i+1)^n. No matrix; each new value is computed directly.",
                "theta = 1: the right side uses only new values. Fully implicit: -Fo T_(i-1)^(n+1) + (1 + 2Fo) T_i^(n+1) - Fo T_(i+1)^(n+1) = T_i^n. A tridiagonal matrix must be solved at every time step (Gauss elimination).",
                "theta = 0.5: Crank-Nicolson. -(Fo/2) T_(i-1)^(n+1) + (1 + Fo) T_i^(n+1) - (Fo/2) T_(i+1)^(n+1) = (Fo/2) T_(i-1)^n + (1 - Fo) T_i^n + (Fo/2) T_(i+1)^n."]},
            {"h": "Stability", "body": [
                "Explicit: the coefficient of T_i^n is (1 - 2Fo). If Fo > 1/2 it turns negative and errors grow with each step. So dt <= dx^2 / (2 alpha): conditionally stable.",
                "Implicit: stable for any Fo (unconditionally stable), but each step costs a matrix solution. Sir picks Fo = 1 so the diagonal is exactly 3.",
                "Crank-Nicolson: sir's slide prints Fo <= 1 (it keeps the old-value coefficient 1 - Fo non-negative, a test against oscillation) and then calls the scheme unconditionally stable. Quote both as printed, but Fo <= 1 is not a stability limit."]},
            {"h": "Boundary rows and dt", "body": [
                "Fixed temperature: T_i^(n+1) = given value. Insulated left end: T_1^(n+1) - T_2^(n+1) = 0. Insulated right end: -T_(N-1)^(n+1) + T_N^(n+1) = 0.",
                "If the paper gives no dt, take it from the Fourier number: dt = Fo dx^2 / alpha, with Fo = 0.5 for the explicit scheme (its limit) and the same dt for the implicit scheme.",
                "Sir's April 2025 solution writes the implicit equation for Fo = 0.5 as -0.5 T_(i-1) + 2 T_i - 0.5 T_(i+1) = T_i^0, and multiplies by 2 to get -T_(i-1) + 4 T_i - T_(i+1) = 2 T_i^0."]},
        ],
        "figures": [{"id": "u2-t3-f1", "kind": "svg", "svg": svg_stencil(),
                     "alt": "Two rows of three nodes, time n below and n+1 above, with dashed lines joining the implicit unknowns to one old value",
                     "caption": "Space-time stencil of the fully implicit scheme: three unknown values at n+1 depend on one known value at n.",
                     "explain": ["Bottom row is the known time level n.", "Top row is the unknown level n+1.", "Explicit scheme: lines go from the three old values to one new value. Implicit: the three new values are linked together, so a matrix must be solved."]}],
        "definitions": {
            "dense": "The theta scheme T_i^(n+1) - T_i^n = Fo {theta delta^2 T^(n+1) + (1 - theta) delta^2 T^n} with Fo = alpha dt / dx^2 gives the fully explicit scheme (theta = 0, stable for Fo <= 1/2), the fully implicit scheme (theta = 1, unconditionally stable, tridiagonal solve each step) and Crank-Nicolson (theta = 0.5).",
            "book": "FTCS: forward difference in time, central difference in space.",
            "simple": "Explicit: new value from old neighbours directly. Implicit: new values are tied together, so solve them all at once.",
            "real": "Cooling of a plate: step the clock forward and update every point from the last picture.",
        },
        "formulas": [
            {"id": "u2-t3-F1", "name": "Fully explicit", "latex": r"$$T_i^{n+1}=Fo\,T_{i-1}^n+(1-2Fo)T_i^n+Fo\,T_{i+1}^n$$",
             "symbols": [{"sym": "$Fo$", "meaning": "alpha dt / dx^2", "unit": "-"}], "when": "theta = 0", "conditions": "Fo <= 1/2", "mistakes": ["using Fo > 0.5"]},
            {"id": "u2-t3-F2", "name": "Fully implicit", "latex": r"$$-Fo\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\,T_{i+1}^{n+1}=T_i^n$$",
             "symbols": [{"sym": "$T_i^n$", "meaning": "old value", "unit": "same as T"}], "when": "theta = 1", "conditions": "stable for all Fo", "mistakes": ["old value on the left side"]},
        ],
        "examples": [
            {"id": "u2-t3-e1", "level": "easy",
             "question": "m26-4 data: k = 0.25, rho = 1300, c = 2000, dx = 1.25 mm, dt = 16.25 s. Find alpha and Fo.",
             "given": [{"sym": "$k$", "val": "0.25", "unit": "W/mK"}, {"sym": "$\\Delta t$", "val": "16.25", "unit": "s"}], "find": "alpha, Fo",
             "why": "Fo decides the coefficients of every row.",
             "steps": [{"say": "Diffusivity.", "latex": "$$\\alpha=\\frac{k}{\\rho c}=\\frac{0.25}{1300(2000)}=9.6154\\times10^{-8}\\ \\mathrm{m^2/s}$$"},
                       {"say": "Fourier number.", "latex": "$$Fo=\\frac{\\alpha\\Delta t}{\\Delta x^2}=\\frac{9.6154\\times10^{-8}(16.25)}{(1.25\\times10^{-3})^2}=1.00$$"}],
             "answer": {"text": "alpha = 9.6154e-8 m^2/s, Fo = 1.00"},
             "check": [chk("alpha", "0.25/(1300*2000)*1e8", 9.615384615, 1e-6), chk("Fo", "0.25/(1300*2000)*16.25/(1.25e-3)**2", 1.0, 1e-9)], "source": "MST-1 Q4 data"},
            {"id": "u2-t3-e2", "level": "exam",
             "question": "a1-03 data: dx = 2.5 mm, alpha = 9.6154e-8 m^2/s. Find the largest stable explicit dt.",
             "given": [{"sym": "$\\Delta x$", "val": "2.5", "unit": "mm"}], "find": "dt for Fo = 0.5",
             "why": "The paper gives no dt, so the stability limit is the usual pick.",
             "steps": [{"say": "From Fo = 1/2.", "latex": "$$\\Delta t=\\frac{Fo\\,\\Delta x^2}{\\alpha}=\\frac{0.5(2.5\\times10^{-3})^2}{9.6154\\times10^{-8}}=32.5\\ \\mathrm{s}$$"}],
             "answer": {"text": "dt = 32.5 s"},
             "check": [chk("dt", "0.5*(2.5e-3)**2/(0.25/(1300*2000))", 32.5, 1e-6)], "source": "Assignment 1 Q3 data"},
            {"id": "u2-t3-e3", "level": "easy",
             "question": "Explicit scheme with Fo = 0.5: a node at 30 has neighbours 250 and 30 at time n. Find T^(n+1).",
             "given": [{"sym": "$Fo$", "val": "0.5", "unit": ""}], "find": "T_i^(n+1)",
             "why": "With Fo = 1/2 the middle coefficient 1 - 2Fo vanishes, so the new value is the average of the two neighbours.",
             "steps": [{"say": "Average.", "latex": "$$T_i^{n+1}=0.5(250)+0(30)+0.5(30)=140$$"}],
             "answer": {"text": "140"}, "check": [chk("new T", "0.5*250+(1-2*0.5)*30+0.5*30", 140.0)], "source": "Assignment 1 Q3 first step"},
        ],
        "exam": {
            "two": "State the explicit stability limit Fo <= 1/2 and what Fo is.",
            "three": "Write the fully explicit and the fully implicit equations and say which is stable for any Fo.",
            "seven": "Steps I to V with alpha, Fo, the implicit row, the insulated row, Gauss elimination for the first step, and the table of the later steps.",
            "mistakes": ["old temperature on the left side of the implicit equation", "forgetting the 2 on the right side when multiplying by 2 for Fo = 0.5", "insulated row written as T1 = 0", "using Fo > 0.5 for the explicit scheme"],
        },
        "recall": {
            "short": [
                short("u2-t3-s1", 2, "Define the Fourier number and write the explicit stability limit.", "Fo = alpha dt/dx^2; explicit scheme is stable for Fo <= 1/2, that is dt <= dx^2/(2 alpha)."),
                short("u2-t3-s2", 2, "Which value of theta gives fully explicit, fully implicit and Crank-Nicolson?", "theta = 0 explicit, theta = 1 fully implicit, theta = 0.5 Crank-Nicolson."),
                short("u2-t3-s3", 3, "Why does the implicit scheme need a matrix but the explicit one does not?", "In the implicit scheme the three unknown new values appear in one equation, so all nodes must be solved together. In the explicit scheme only old (known) values are on the right, so each new value is computed directly."),
                short("u2-t3-s4", 2, "Write the insulated left-end row for the implicit scheme.", "T_1^(n+1) - T_2^(n+1) = 0, from dT/dx = 0 with a one-sided difference."),
            ],
            "mcq": [
                mcq("u2-t3-m1", "The fully explicit scheme is stable when", ["Fo >= 1/2", "Fo <= 1/2", "Fo = 2", "for any Fo"], 1,
                    ["Large Fo makes the coefficient 1 - 2Fo negative.", "Correct.", "Fo = 2 gives 1 - 4 = -3.", "That is the implicit scheme."]),
                mcq("u2-t3-m2", "For the implicit scheme with Fo = 1 the interior row is", ["-T(i-1) + 3 T(i) - T(i+1) = T(i)^n", "-T(i-1) + T(i) - T(i+1) = T(i)^n", "T(i-1) + 3 T(i) + T(i+1) = T(i)^n", "-T(i-1) + 2 T(i) - T(i+1) = T(i)^n"], 0,
                    ["Correct: 1 + 2Fo = 3.", "That would be Fo = 0.", "The off-diagonals must be -Fo.", "That would be Fo = 0.5."]),
                mcq("u2-t3-m3", "theta = 0.5 is called", ["fully explicit", "fully implicit", "Crank-Nicolson", "upwind"], 2,
                    ["theta = 0 is explicit.", "theta = 1 is implicit.", "Correct.", "Upwind is a convection scheme."]),
                mcq("u2-t3-m4", "With Fo = 0.5 the implicit row -0.5 T(i-1) + 2 T(i) - 0.5 T(i+1) = T(i)^n becomes, after multiplying by 2,", ["-T(i-1) + 4T(i) - T(i+1) = 2 T(i)^n", "-T(i-1) + 2T(i) - T(i+1) = T(i)^n", "-T(i-1) + 4T(i) - T(i+1) = T(i)^n", "T(i-1) + 4T(i) + T(i+1) = 2 T(i)^n"], 0,
                    ["Correct: the right side is also multiplied by 2.", "That does not multiply the diagonal.", "The right side must be doubled too.", "The off-diagonals keep the minus sign."]),
            ],
            "numerical": [
                {"id": "u2-t3-n1", "marks": 2, "level": "easy",
                 "question": "Implicit scheme, Fo = 1, interior node with old value 30. Write the row. (Practice.)",
                 "given": [{"sym": "$Fo$", "val": "1", "unit": ""}], "find": "row",
                 "steps": [{"say": "1 + 2Fo = 3.", "latex": "$$-T_{i-1}+3T_i-T_{i+1}=30$$"}],
                 "answer": {"text": "-T(i-1) + 3T(i) - T(i+1) = 30"}, "check": [chk("diagonal", "1+2*1", 3.0)]},
            ],
        },
        "summary": {
            "takeaways": [
                "alpha = k/(rho c) and Fo = alpha dt/dx^2 come first in every transient answer.",
                "theta = 0 explicit, 1 implicit, 0.5 Crank-Nicolson; the theta scheme blends old and new levels.",
                "Explicit: no matrix, but Fo <= 1/2. Implicit: a tridiagonal solve each step, stable for any Fo.",
                "Insulated end row: T_1 - T_2 = 0; fixed end: T = value; old temperatures go on the right side.",
                "If dt is not given, take dt = Fo dx^2/alpha with Fo = 0.5 (explicit limit) or Fo = 1 (implicit).",
            ],
            "oneMinute": "Fo = alpha dt/dx^2. Explicit: T_new = Fo T_(i-1) + (1-2Fo) T_i + Fo T_(i+1), Fo <= 0.5. Implicit: -Fo, (1+2Fo), -Fo on the left, T_old on the right, unconditionally stable. CN: theta = 0.5.",
        },
        "pyqRefs": ["25-2c", "m26-4", "a1-03"],
    }


# ---------------------------------------------------------------- topic 4
def t4():
    return {
        "id": "u2-t4", "unit": "u2", "order": 4,
        "title": "Accuracy of finite difference solutions",
        "priority": "high",
        "intro": {
            "what": "The accuracy of a finite difference solution depends on three properties: consistency (the equations become the PDE), stability (errors do not grow) and convergence (the answer approaches the true solution). The Lax equivalence theorem links them.",
            "why": "This is the 7-mark theory part (a) of Unit 2 in the April 2025 paper, and sir's definitions are short enough to write word for word.",
            "learn": ["write sir's three definitions", "state Lax equivalence", "give one example for each property", "name the two kinds of error"],
        },
        "beginner": [
            {"h": "Two kinds of error", "body": [
                "Truncation error: the part of the Taylor series that we threw away when we replaced the derivative by a difference. It depends on dx and dt.",
                "Round-off error: the computer keeps a finite number of digits, so every operation adds a tiny error."]},
            {"h": "Consistency", "body": [
                "A finite difference equation (FDE) is consistent if it becomes the corresponding partial differential equation (PDE) as the grid size and time step go to zero, that is, the truncation error goes to zero. FDE tends to PDE.",
                "Example: the central second difference has truncation error of order dx^2 and the forward-time difference of order dt, so FTCS is consistent."]},
            {"h": "Stability", "body": [
                "A numerical scheme is stable if there is no amplification of the numerical perturbation due to the propagation of round-off errors.",
                "Example: the explicit scheme with Fo > 1/2 has a negative coefficient (1 - 2Fo), so a small error alternates in sign and grows each step. The implicit scheme does not."]},
            {"h": "Convergence and Lax", "body": [
                "A finite difference scheme is convergent if its solution approaches the solution of the PDE as the grid size and the time step tend to zero.",
                "Lax equivalence theorem (linear problems): consistency + stability gives convergence. So to be sure a scheme works, check consistency (Taylor series) and stability (Fo limit)."]},
        ],
        "figures": [],
        "definitions": {
            "dense": "Consistency: the FDE reduces to the PDE as dx, dt tend to 0 (truncation error tends to 0). Stability: round-off errors are not amplified. Convergence: the FD solution approaches the PDE solution as dx, dt tend to 0. For linear problems consistency + stability gives convergence (Lax).",
            "book": "Consistency + stability is approximately convergence.",
            "simple": "Right equation, no error blow-up, and the answer gets better as the grid gets finer.",
            "real": "A recipe that is right (consistent), that does not go wrong when you do it twice (stable), and gives the true dish when you use finer measurements (convergent).",
        },
        "formulas": [
            {"id": "u2-t4-F1", "name": "Truncation error orders", "latex": r"$$\text{forward, backward: }O(\Delta x),\qquad \text{central: }O(\Delta x^2)$$",
             "symbols": [{"sym": "$O(\\cdot)$", "meaning": "order of the first dropped term", "unit": "-"}],
             "when": "To describe consistency.", "conditions": "Deduced from the Taylor series; the slides only write H.O.T.", "mistakes": ["claiming forward is second order"]},
        ],
        "examples": [
            {"id": "u2-t4-e1", "level": "exam",
             "question": "Show numerically that the forward difference is first order and the central difference is second order for f = x^3 at x = 1 (exact f' = 3). Use dx = 0.2 and 0.1.",
             "given": [{"sym": "$f$", "val": "x^3", "unit": ""}], "find": "errors for both dx",
             "why": "Halving dx halves a first-order error and quarters a second-order error.",
             "steps": [
                 {"say": "Forward, dx = 0.2: values f(1.2) = 1.728.", "latex": "$$\\frac{1.728-1}{0.2}=3.64,\\quad \\text{error }0.64$$"},
                 {"say": "Forward, dx = 0.1: f(1.1) = 1.331.", "latex": "$$\\frac{1.331-1}{0.1}=3.31,\\quad \\text{error }0.31$$"},
                 {"say": "Central, dx = 0.2: f(0.8) = 0.512.", "latex": "$$\\frac{1.728-0.512}{0.4}=3.04,\\quad \\text{error }0.04$$"},
                 {"say": "Central, dx = 0.1: f(0.9) = 0.729.", "latex": "$$\\frac{1.331-0.729}{0.2}=3.01,\\quad \\text{error }0.01$$"},
                 {"say": "Reading.", "latex": "$$0.64\\to0.31\\ (\\approx\\tfrac12),\\qquad 0.04\\to0.01\\ (=\\tfrac14)$$"}],
             "answer": {"text": "forward errors 0.64 then 0.31 (about half: first order); central errors 0.04 then 0.01 (a quarter: second order)"},
             "check": [chk("forward dx 0.2", "(1.2**3-1)/0.2", 3.64, 1e-6), chk("forward dx 0.1", "(1.1**3-1)/0.1", 3.31, 1e-6),
                       chk("central dx 0.2", "(1.2**3-0.8**3)/0.4", 3.04, 1e-6), chk("central dx 0.1", "(1.1**3-0.9**3)/0.2", 3.01, 1e-6)],
             "source": "practice example"},
            {"id": "u2-t4-e2", "level": "easy",
             "question": "Explicit scheme at a node with value 100 and both neighbours 0. Find the next value for Fo = 0.4, 0.5 and 0.6.",
             "given": [{"sym": "$T$", "val": "100", "unit": ""}], "find": "T^(n+1)",
             "why": "Shows the instability threshold at Fo = 0.5.",
             "steps": [{"say": "T_new = (1 - 2Fo) T_i when neighbours are 0.", "latex": "$$Fo=0.4:\\ 20,\\qquad Fo=0.5:\\ 0,\\qquad Fo=0.6:\\ -20$$"},
                       {"say": "A negative temperature from a hot spot is unphysical, so the scheme is unstable above Fo = 0.5.", "latex": ""}],
             "answer": {"text": "20, 0 and -20: negative (unphysical) once Fo > 0.5"},
             "check": [chk("Fo 0.4", "(1-2*0.4)*100", 20.0, 1e-9), chk("Fo 0.5", "(1-2*0.5)*100", 0.0, 1e-9), chk("Fo 0.6", "(1-2*0.6)*100", -20.0, 1e-9)], "source": "practice example"},
        ],
        "exam": {
            "two": "Define any one of consistency, stability or convergence in sir's words.",
            "three": "Define all three in one line each and write 'consistency + stability = convergence'.",
            "seven": "Three definitions with one example each (truncation error to 0; Fo <= 1/2 for explicit; solution approaches PDE as dx, dt to 0) and the Lax theorem, plus the two error types.",
            "mistakes": ["mixing up stability (round-off) with consistency (truncation)", "forgetting to state the Lax theorem", "claiming implicit is stable but not saying 'for any Fo'"],
        },
        "recall": {
            "short": [
                short("u2-t4-s1", 2, "Define consistency.", "A finite difference equation is consistent if it becomes the corresponding PDE as the grid size and time step tend to zero, that is, the truncation errors go to zero."),
                short("u2-t4-s2", 2, "Define stability.", "A numerical scheme is stable if there is no amplification of the numerical perturbation due to the propagation of round-off errors."),
                short("u2-t4-s3", 3, "Define convergence and state the Lax equivalence theorem.", "A finite difference scheme is convergent if its solution approaches the solution of the PDE as the grid size and the time step tend to zero. Lax: for a linear problem, consistency plus stability gives convergence."),
            ],
            "mcq": [
                mcq("u2-t4-m1", "Truncation error going to zero as dx, dt go to zero is called", ["stability", "consistency", "convergence", "conservativeness"], 1,
                    ["Stability concerns round-off amplification.", "Correct.", "Convergence is about the solution, not the equation.", "Conservativeness belongs to FVM."]),
                mcq("u2-t4-m2", "Amplification of round-off errors is controlled by", ["stability", "consistency", "boundary conditions", "the Taylor series"], 0,
                    ["Correct.", "Consistency concerns truncation error.", "Boundary conditions fix the problem, not error growth.", "The Taylor series defines truncation error."]),
                mcq("u2-t4-m3", "Lax equivalence theorem says that for a linear problem", ["stability gives consistency", "consistency alone gives convergence", "consistency and stability give convergence", "convergence gives stability only"], 2,
                    ["It is not that direction.", "Consistency alone is not enough.", "Correct.", "Convergence follows from both properties."]),
            ],
            "numerical": [],
        },
        "summary": {
            "takeaways": [
                "Consistency: the FDE becomes the PDE as dx and dt tend to zero (truncation error tends to zero).",
                "Stability: round-off errors are not amplified (explicit needs Fo <= 1/2, implicit is unconditionally stable).",
                "Convergence: the FD solution approaches the PDE solution as dx and dt tend to zero.",
                "Lax: consistency + stability gives convergence for linear problems.",
                "Forward and backward differences are O(dx), central O(dx^2): halving dx halves or quarters the error.",
            ],
            "oneMinute": "Consistency (FDE to PDE), stability (round-off not amplified), convergence (FD solution to PDE solution). Lax: consistency + stability gives convergence. Truncation error comes from the Taylor series, round-off from the computer.",
        },
        "pyqRefs": ["25-2a"],
    }


# ================================================================ PYQ SOLUTIONS
sol = {}

# ---------- 25-2a (theory)
sol["25-2a"] = {
    "topic": "u2-t4", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "Asked once in the end-sem (April 2025). The Lax theorem is the standard extra line."},
    "solution": {
        "asks": "Explain the three properties that decide whether a finite difference solution is accurate: consistency, stability and convergence. Write sir's definition for each, add one example, and finish with the Lax theorem.",
        "terms": [{"t": "Truncation error", "d": "The part of the Taylor series dropped when a derivative is replaced by a difference."},
                  {"t": "Round-off error", "d": "Error from the finite number of digits a computer keeps."},
                  {"t": "FDE and PDE", "d": "Finite difference equation and partial differential equation."}],
        "why": "A numerical answer can be wrong in three different ways: the equations may not represent the physics (consistency), small errors may grow (stability), or refining the grid may not improve the answer (convergence). Lax shows the third follows from the first two.",
        "steps": [
            {"say": "Accuracy of a finite difference solution depends on three properties: consistency, stability and convergence."},
            {"say": "(i) Consistency: a finite difference equation (FDE) is consistent if it becomes the corresponding partial differential equation (PDE) as the grid size and time step approach zero, that is, the truncation errors are zero. FDE tends to PDE."},
            {"say": "Truncation error = PDE minus FDE. From the Taylor series, the central second difference has error O(dx^2) and the forward time difference O(dt), so the explicit and implicit schemes are consistent."},
            {"say": "(ii) Stability: a numerical scheme (that is, the finite difference scheme or the solution of the FDE) is stable if there is no amplification of the numerical perturbation due to the propagation of round-off errors."},
            {"say": "Example: the explicit scheme is stable only for Fo <= 1/2; if Fo > 1/2 the coefficient (1 - 2Fo) is negative and errors grow. The fully implicit scheme is stable for any Fo."},
            {"say": "(iii) Convergence: a finite difference scheme is convergent if its solution approaches that of the PDE as the grid size and time step tend to zero."},
            {"say": "Relation (Lax equivalence theorem, linear problems): consistency + stability = convergence."},
            {"say": "Total error = truncation (discretisation) error + round-off error; refining the grid reduces the first, and a stable scheme keeps the second under control."},
        ],
        "answer": "Consistency: FDE becomes the PDE as dx, dt tend to 0. Stability: round-off errors are not amplified. Convergence: the FD solution approaches the PDE solution as dx, dt tend to 0. Consistency + stability gives convergence (Lax).",
        "checklist": ["definition of consistency (FDE to PDE, truncation error zero)", "definition of stability (no amplification of round-off error)", "definition of convergence", "Lax: consistency + stability = convergence", "one example (Fo <= 1/2 for explicit)"],
        "assumptions": ["Sir's slides write the truncation error only as H.O.T.; the orders O(dx) for forward and backward and O(dx^2) for central are deduced from the Taylor series (slide 100 gives only the three definitions and the Lax theorem)."],
        "explain": ["Consistency asks: is my equation the right one in the limit?", "Stability asks: if I make a tiny error, does it die or grow?", "Convergence asks: does the answer get better when I refine the grid? You get it for free when the first two hold."],
        "examTip": "Write the three headings (i), (ii), (iii) with sir's sentences, end with the Lax line. Slip: describing stability as truncation error.",
        "figureHint": "No figure needed. Optionally a small box diagram: Consistency + Stability, with an arrow to Convergence.",
    },
}

# ---------- 25-2b (steady, 5 nodes)
sol["25-2b"] = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "Head question of the steady FDM type; m26-3 and a1-02 are concept twins (source depends on T, heater flux end)."},
    "solution": {
        "asks": "Find the temperatures at the nodes of a 2 cm slab with uniform generation and fixed end temperatures, using the central difference and Gauss elimination, with dx = 0.5 cm.",
        "terms": [{"t": "GDE", "d": "Governing differential equation, here k T'' + q_G = 0."},
                  {"t": "S_u", "d": "Source term of the node equation, q_G dx^2 / k."},
                  {"t": "CDS", "d": "Central difference scheme for the second derivative."}],
        "given": [r"$q_G=1000\ \mathrm{W/m^3},\ k=0.5\ \mathrm{W/mK}$", r"$L=0.02\ \mathrm{m},\ \Delta x=0.005\ \mathrm{m}$", r"$T(0)=100^\circ\mathrm{C},\ T(0.02)=200^\circ\mathrm{C}$"],
        "find": ["temperatures at all nodes"],
        "formulas": [{"name": "Interior equation", "latex": r"$$-T_{i-1}+2T_i-T_{i+1}=S_u,\quad S_u=\frac{q_G\Delta x^2}{k}$$", "where": "q_G heat generation (W/m^3); k conductivity (W/mK); dx node spacing (m)"}],
        "why": "Each interior node must balance conduction from its neighbours against the heat generated, so the central second difference is put in the governing equation. The two end nodes are fixed by the boundary conditions. N = 5 unknowns need 5 equations, which Gauss elimination solves.",
        "steps": [
            {"say": "Step I: develop the GDE.", "latex": r"$$k\frac{d^2T}{dx^2}+q_G=0\ \Rightarrow\ \frac{d^2T}{dx^2}+\frac{q_G}{k}=0$$"},
            {"say": "Step II: identify the BCs.", "latex": r"$$T|_{x=0}=100^\circ\mathrm{C},\qquad T|_{x=0.02\,\mathrm{m}}=200^\circ\mathrm{C}$$"},
            {"say": "Step III: discretise the domain. Nodes sit on the boundaries.", "latex": r"$$N=\frac{L}{\Delta x}+1=\frac{0.02}{0.005}+1=5\ \text{nodes},\qquad x=0,\ 0.005,\ 0.010,\ 0.015,\ 0.020\ \mathrm{m}$$"},
            {"say": "Step III: discretise the equation with CDS at the interior nodes i = 2, 3, 4.", "latex": r"$$2T_i=T_{i+1}+T_{i-1}+S_{u}\ \Rightarrow\ -T_{i-1}+2T_i-T_{i+1}=S_u,\qquad S_u=\frac{q_G\Delta x^2}{k}=\frac{1000(0.005)^2}{0.5}=0.05$$"},
            {"say": "Step IV: discretise the BCs.", "latex": r"$$i=1:\ T_1=100,\qquad i=5:\ T_5=200$$"},
            {"say": "Step V: solve the algebraic equations by Gauss elimination. Matrix form.", "latex": system(A_b, b_b, ["T_1", "T_2", "T_3", "T_4", "T_5"])},
            {"say": "Augmented matrix.", "latex": "$$" + aug(A_b, b_b) + "$$"},
        ] + st_b + [
            {"say": "Final temperature distribution.", "latex": tab_nodes(["0", "0.005", "0.010", "0.015", "0.020"], T_b, r"x\,(\mathrm{m})", 3)},
            {"say": "Check node 3 in its own equation.", "latex": r"$$-T_2+2T_3-T_4=-125.075+2(150.1)-175.075=0.05=S_u\ \checkmark$$"},
        ],
        "answer": "T = 100, 125.075, 150.10, 175.075, 200 degC at x = 0, 0.5, 1.0, 1.5, 2.0 cm (a straight line plus a small bump of 0.05 per node from the source; sir prints the same).",
        "checklist": ["GDE written", "BCs written", "N = 5 nodes, dx = 0.005 m", "interior equation with S_u = 0.05", "boundary rows T_1 = 100, T_5 = 200", "matrix with 1, -1 2 -1, 1 pattern", "forward elimination rows", "backward substitution", "final table with units"],
        "assumptions": ["Node 1 at x = 0 and node 5 at x = 2 cm: nodes on the boundaries, dx = 0.5 cm gives 5 nodes.", "Sir's printed answer is exactly 100, 125.075, 150.1, 175.075, 200."],
        "explain": ["Each node is roughly the average of its two neighbours, plus a small amount because heat is generated.", "The ends are fixed at 100 and 200, so the middle rises between them.", "The 0.05 on the right side is the same for every interior node because q_G and dx are uniform."],
        "examTip": "Write Su = 1000 (0.005)^2 / 0.5 = 0.05 explicitly. Slip: using dx = 0.5 (cm) instead of 0.005 m in Su.",
        "figureHint": "Slab 0 to 0.02 m with five nodes, T = 100 at the left end, T = 200 at the right end, q_G in the middle, dx = 0.005 m.",
    },
    "check": [chk("S_u", "(1000*0.005**2)/0.5", 0.05), chk("N", "0.02/0.005+1", 5.0)] + bs_checks("25-2b", U_b, c_b, T_b) +
             [chk("node 3 equation", "-125.075+2*150.1-175.075", 0.05), chk("T4 sir", "(100.3+3*200)/4", 175.075, 1e-6)],
}

# ---------- m26-3
m3_sys_note = ("Interior rows: $-T_{i-1}+2.01\\,T_i-T_{i+1}=12.73$ for i = 2 to 5.")
sol["m26-3"] = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2b", "note": "Same method as the April 2025 steady FDM, but the source depends on T and one end is a heater flux."},
    "solution": {
        "asks": "Steady conduction in a 50 cm slab with generation (1273 - T), T fixed at x = 0 and a heater flux of 1000 W/m^2 at x = 0.5 m. Find the node temperatures by FDM and Gauss elimination. Sir reads '5 equally spaced node points' as 5 divisions, which is 6 nodes.",
        "terms": [{"t": "Heater flux", "d": "Heat flux entering the slab at x = L, so the one-sided row is T_N - T_(N-1) = q dx / k."},
                  {"t": "q_G = 1273 - T", "d": "Generation falls as T rises, so the T part goes to the diagonal: 2 + dx^2/k."}],
        "given": [r"$q_G=1273-T\ \mathrm{W/m^3},\ k=1\ \mathrm{W/mK}$", r"$L=0.5\ \mathrm{m}$", r"$T(0)=373\ \mathrm{K}$", r"$q(0.5)=1000\ \mathrm{W/m^2}$ (heater)"],
        "find": ["node temperatures"],
        "formulas": [{"name": "Interior equation with T-dependent source", "latex": r"$$-T_{i-1}+(2+\Delta x^2)T_i-T_{i+1}=1273\,\Delta x^2$$", "where": "dx node spacing (m); k = 1"},
                     {"name": "Flux end", "latex": r"$$T_N-T_{N-1}=\frac{q\,\Delta x}{k}$$", "where": "q = 1000 W/m^2 into the slab"}],
        "why": "The 1273 part is a fixed source, and the -T part acts like a loss that is proportional to T, so it appears on the left with the other T_i terms. The heater end uses the first-order one-sided difference of the flux.",
        "steps": [
            {"say": "Step I: develop the GDE.", "latex": r"$$k\frac{d^2T}{dx^2}+q_G=0\ \Rightarrow\ \frac{d^2T}{dx^2}+\frac{1273-T}{k}=0$$"},
            {"say": "Step II: identify the BCs.", "latex": r"$$T|_{x=0}=373\ \mathrm{K},\qquad -k\frac{dT}{dx}\Big|_{x=0.5}=-1000\ \Rightarrow\ \frac{dT}{dx}\Big|_{x=0.5}=1000/k$$"},
            {"say": "Step III: discretise the domain. Sir's rule: 5 equally spaced divisions give 6 nodes.", "latex": r"$$\Delta x=\frac{L}{5}=\frac{0.5}{5}=0.10\ \mathrm{m},\qquad N=6,\ x=0,\ 0.1,\ 0.2,\ 0.3,\ 0.4,\ 0.5\ \mathrm{m}$$"},
            {"say": "Step III: discretise the equation at i = 2 to 5.", "latex": r"$$-T_{i-1}+2T_i-T_{i+1}=(1273-T_i)\Delta x^2\ \Rightarrow\ -T_{i-1}+(2+0.01)T_i-T_{i+1}=12.73$$"},
            {"say": "Step IV: discretise the BCs.", "latex": r"$$i=1:\ T_1=373,\qquad i=6:\ \frac{k(T_6-T_5)}{\Delta x}=1000\ \Rightarrow\ -T_5+T_6=\frac{q\Delta x}{k}=100$$"},
            {"say": "Step V: matrix form.", "latex": system(A_m3, b_m3, ["T_1", "T_2", "T_3", "T_4", "T_5", "T_6"])},
            {"say": "Augmented matrix (coefficients are not rounded; shown to 4 decimals).", "latex": "$$" + aug(A_m3, b_m3) + "$$"},
        ] + st_m3 + [
            {"say": "Final temperature distribution.", "latex": tab_nodes(["0", "0.1", "0.2", "0.3", "0.4", "0.5"], T_m3, r"x\,(\mathrm{m})", 2)},
            {"say": "Check node 6 in the flux row.", "latex": r"$$-T_5+T_6=-828.21+928.21=100\ \checkmark$$"},
        ],
        "answer": "T = 373.00, 497.29, 613.82, 723.76, 828.21, 928.21 K at x = 0, 0.1, 0.2, 0.3, 0.4, 0.5 m.",
        "checklist": ["GDE with the source 1273 - T", "BCs written (T fixed, flux 1000)", "5 divisions, 6 nodes, dx = 0.1 m", "diagonal 2.01 and S_u = 12.73", "flux row -T5 + T6 = 100", "Gauss elimination rows", "final table in K"],
        "assumptions": [
            "'5 equally spaced node points' is read as 5 divisions, 6 nodes (sir's rule and his slides S58 to S68).",
            "Literal reading, 5 nodes, dx = 0.125 m: diagonal 2.015625, S_u = 19.890625, flux row right side 125; the result is T = 373.00, 526.49, 668.32, 800.70, 925.70 K at x = 0, 0.125, 0.25, 0.375, 0.5 m. Use this only if the examiner insists on 5 nodes.",
            "Heater: heat enters the slab at x = 0.5 m. Sir's printed values (373, 497.4, 614.05, 724.08, 828.52, 928.52) differ by 0.1 to 0.3 K because he rounds during hand elimination; the exact solution of the same system is the table above.",
        ],
        "explain": ["Temperature starts at 373 K and climbs towards the heater end.", "The heater pushes 1000 W/m^2 into the slab, which sets the slope near x = 0.5.", "Generation 1273 - T is smaller when the slab is hotter, so the diagonal is a little bigger than 2."],
        "examTip": "State '5 divisions, 6 nodes' in one line, then dx = 0.1. Slip: writing the flux row as T6 - T5 = 1000 without multiplying by dx/k.",
        "figureHint": "Slab 0 to 0.5 m, six nodes, T = 373 K on the left, heater arrow 1000 W/m^2 on the right.",
    },
    "check": [chk("diagonal", "2+0.1**2", 2.01), chk("S_u", "1273*0.1**2", 12.73), chk("flux rhs", "1000*0.1/1", 100.0)] +
             bs_checks("m26-3", U_m3, c_m3, T_m3) +
             [chk("flux row", "-828.209+928.209", 100.0, 1e-3), chk("node 2 equation", "-373+2.01*497.289-613.821", 12.73, 0.02)] +
             [chk("five-node T5 rhs", "1273*0.125**2", float(1273 * Fr("0.125") ** 2), 1e-6)],
}

# ---------- 25-2c
sol["25-2c"] = {
    "topic": "u2-t3", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "Head question of the fully implicit type; m26-4 (Fo = 1) and a1-03 are concept twins."},
    "solution": {
        "asks": "Find the temperature of a thin plate after the first time step dt = 8 s, with the fully implicit scheme, T = 0 at x = 0 and an insulated end at x = 2 cm, starting from 200 C. dx = 0.004 m.",
        "terms": [{"t": "alpha", "d": "Thermal diffusivity k / (rho c)."}, {"t": "Fo", "d": "Fourier number alpha dt / dx^2."}, {"t": "Fully implicit", "d": "Spatial differences taken at the new time level n+1, so the node equations must be solved together."}],
        "given": [r"$k=10\ \mathrm{W/mK},\ \rho c=10\times10^6\ \mathrm{J/m^3K}$", r"$L=0.02\ \mathrm{m},\ \Delta x=0.004\ \mathrm{m},\ \Delta t=8\ \mathrm{s}$", r"$T(x,0)=200^\circ\mathrm{C}$", r"$T(0,t)=0,\ \partial T/\partial x|_{x=0.02}=0$"],
        "find": ["temperature distribution after one time step"],
        "formulas": [{"name": "Fully implicit equation", "latex": r"$$-Fo\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\,T_{i+1}^{n+1}=T_i^n$$", "where": "Fo = alpha dt / dx^2; T_i^n old value"}],
        "why": "In the implicit scheme the space differences use the new temperatures, so all nodes are linked and a matrix has to be solved at each time step. The insulated end has no heat flow, so its temperature equals its neighbour.",
        "steps": [
            {"say": "Step I: develop the GDE.", "latex": r"$$\frac{\partial T}{\partial t}=\alpha\frac{\partial^2T}{\partial x^2},\qquad \alpha=\frac{k}{\rho c}=\frac{10}{10\times10^6}=10^{-6}\ \mathrm{m^2/s}$$"},
            {"say": "Step II: identify the IC and BCs.", "latex": r"$$\text{IC: }T|_{x,t=0}=200^\circ\mathrm{C};\qquad \text{BC: }T|_{x=0}=0^\circ\mathrm{C},\ \ \frac{\partial T}{\partial x}\Big|_{x=0.02}=0$$"},
            {"say": "Step III: discretise the domain. Fourier number.", "latex": r"$$N=\frac{0.02}{0.004}+1=6\ \text{nodes},\qquad Fo=\frac{\alpha\Delta t}{\Delta x^2}=\frac{10^{-6}(8)}{(0.004)^2}=0.5$$"},
            {"say": "Step III: fully implicit equation, i = 2 to 5. Multiply by 2 to clear the 0.5.", "latex": r"$$-0.5T_{i-1}+2T_i-0.5T_{i+1}=T_i^0\ \Rightarrow\ -T_{i-1}+4T_i-T_{i+1}=2T_i^0=400$$"},
            {"say": "Step IV: discretise the IC and BCs.", "latex": r"$$T_i^0=200\ (i=1\ \text{to}\ 6),\qquad T_1=0,\qquad \frac{T_6-T_5}{\Delta x}=0\ \Rightarrow\ -T_5+T_6=0$$"},
            {"say": "Step V: solve by Gauss elimination. Matrix form for the first step (t = 8 s).", "latex": system(A_c, b_c, ["T_1", "T_2", "T_3", "T_4", "T_5", "T_6"])},
            {"say": "Augmented matrix.", "latex": "$$" + aug(A_c, b_c) + "$$"},
        ] + st_c + [
            {"say": "Temperature distribution after the first time step.", "latex": tab_nodes(["0", "0.004", "0.008", "0.012", "0.016", "0.020"], T_c, r"x\,(\mathrm{m})", 2)},
            {"say": "Check node 3 in its own equation.", "latex": r"$$-T_2+4T_3-T_4=-146.405+4(185.621)-196.078=400.0\ \checkmark$$"},
        ],
        "answer": "At t = 8 s: T = 0, 146.41, 185.62, 196.08, 198.69, 198.69 degC at x = 0, 0.004, 0.008, 0.012, 0.016, 0.02 m (sir prints 0, 146.4, 185.62, 196.07, 198.69, 198.69).",
        "checklist": ["GDE and alpha = 1e-6", "IC and BCs", "6 nodes and Fo = 0.5", "implicit equation -T(i-1) + 4T(i) - T(i+1) = 2T(i)^0", "insulated row -T5 + T6 = 0 and T1 = 0", "matrix", "forward elimination and back-substitution", "table at t = 8 s"],
        "assumptions": ["Only one time step is asked, so the table has t = 0 and t = 8 s.", "Insulated end uses the first-order row T_6 = T_5 (sir's April 2025 pages 8 to 11)."],
        "explain": ["Heat flows into the cold end at x = 0, so the nodes near it cool first.", "The far end is insulated, so T_6 = T_5 and both stay close to 200 after one step.", "Fo = 0.5 means one step moves heat about half a grid spacing."],
        "examTip": "Calculate Fo = 0.5 first, then multiply the whole implicit row by 2. Slip: forgetting that the right side becomes 2 T_i^0 = 400, not 200.",
        "figureHint": "Plate 0 to 0.02 m with six nodes, T = 0 at the left, insulated right end, and the time levels n and n+1 stencil.",
    },
    "check": [chk("alpha", "10/(10*10**6)*1e6", 1.0), chk("Fo", "(10/(10*10**6))*8/0.004**2", 0.5, 1e-9), chk("rhs", "2*200", 400.0)] +
             bs_checks("25-2c", U_c, c_c, T_c) + [chk("node 3 equation", "-146.4052+4*185.6209-196.0784", 400.0, 0.01), chk("node 6", "198.6928-198.6928", 0.0)],
}

# ---------- m26-4
rows_m4 = [fm(hist_m4[s][0], 2) for s in range(1)]
sol["m26-4"] = {
    "topic": "u2-t3", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2c", "note": "Same fully implicit scheme with an insulated end (Fo = 1 instead of 0.5, fixed T at the right end)."},
    "solution": {
        "asks": "Find the transient temperatures of a 5 mm slab (insulated at x = 0, T = 250 at x = 5 mm) with the fully implicit FTCS scheme, dx = 1.25 mm, dt = 16.25 s. Step 1 is worked in full; later steps follow from the same matrix.",
        "terms": [{"t": "FTCS", "d": "Forward time, central space."}, {"t": "Fo", "d": "alpha dt / dx^2, which comes to exactly 1 here."}],
        "given": [r"$k=0.25\ \mathrm{W/mK},\ \rho=1300\ \mathrm{kg/m^3},\ c=2000\ \mathrm{J/kgK}$", r"$L=5\ \mathrm{mm},\ \Delta x=1.25\ \mathrm{mm},\ \Delta t=16.25\ \mathrm{s}$", r"$T(x,0)=30^\circ\mathrm{C}$", r"$\partial T/\partial x|_{x=0}=0,\ T(5\,\mathrm{mm})=250^\circ\mathrm{C}$"],
        "find": ["temperature distribution at t = 16.25, 32.5, 48.75 s and later"],
        "formulas": [{"name": "Fully implicit equation", "latex": r"$$-Fo\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\,T_{i+1}^{n+1}=T_i^n$$", "where": "Fo = alpha dt / dx^2"}],
        "why": "dt was chosen so that Fo = 1, which makes the diagonal exactly 3. The insulated left end and the fixed right end give the first and last rows; the old temperatures form the right side of the next step.",
        "steps": [
            {"say": "Step I: develop the GDE.", "latex": r"$$\frac{\partial T}{\partial t}=\alpha\frac{\partial^2T}{\partial x^2},\qquad \alpha=\frac{k}{\rho c}=\frac{0.25}{1300(2000)}=9.6154\times10^{-8}\ \mathrm{m^2/s}$$"},
            {"say": "Step II: identify the IC and BCs.", "latex": r"$$T|_{t=0}=30^\circ\mathrm{C},\qquad \frac{\partial T}{\partial x}\Big|_{x=0}=0,\qquad T|_{x=5\,\mathrm{mm}}=250^\circ\mathrm{C}$$"},
            {"say": "Step III: discretise the domain. Nodes sit on the boundaries; Fourier number.", "latex": r"$$N=\frac{5}{1.25}+1=5,\qquad Fo=\frac{\alpha\Delta t}{\Delta x^2}=\frac{9.6154\times10^{-8}(16.25)}{(1.25\times10^{-3})^2}=1.00$$"},
            {"say": "Step III: fully implicit equation for i = 2, 3, 4 with Fo = 1.", "latex": r"$$-T_{i-1}^{n+1}+3T_i^{n+1}-T_{i+1}^{n+1}=T_i^n$$"},
            {"say": "Step IV: discretise the IC and BCs.", "latex": r"$$T_i^0=30\ (i=1\ \text{to}\ 4),\ \ T_5^0=250;\qquad i=1:\ T_1^{n+1}-T_2^{n+1}=0;\qquad i=5:\ T_5^{n+1}=250$$"},
            {"say": "Step V: Gauss elimination. Matrix form for step 1 (t = 16.25 s), right side = old temperatures.", "latex": system(m264_step(T0_m4)[0], m264_step(T0_m4)[1], ["T_1", "T_2", "T_3", "T_4", "T_5"])},
            {"say": "Augmented matrix.", "latex": "$$" + aug(*m264_step(T0_m4)) + "$$"},
        ] + st_m4 + [
            {"say": "Step 1 result. Repeat with the new temperatures on the right side for each next step.", "latex": tab_time([0, 16.25], hist_m4[:2], 3)},
            {"say": "Table of all steps (each solved by the same elimination).", "latex": tab_time([16.25 * s for s in range(7)], hist_m4, 3)},
            {"say": "Check node 3 at step 1.", "latex": r"$$-T_2+3T_3-T_4=-46.923+3(63.846)-114.615=30.0=T_3^0\ \checkmark$$"},
        ],
        "answer": "t = 16.25 s: T = 46.92, 46.92, 63.85, 114.62, 250 degC; t = 32.5 s: 71.66, 71.66, 96.39, 153.67, 250; t = 48.75 s: 97.39, 97.39, 123.13, 175.60, 250 (nodes 1 to 5, x = 0 to 5 mm). The table above continues to t = 97.5 s.",
        "checklist": ["alpha and Fo = 1", "diagonal 3, -1 off-diagonals", "insulated row T1 - T2 = 0", "T5 = 250 row", "forward elimination", "back-substitution", "table of time steps"],
        "assumptions": ["Nodes: x = 0, 1.25, 2.5, 3.75, 5 mm (4 divisions).", "The question gives no number of time steps; step 1 is shown in full and further steps in the table. Two or three steps are enough in the exam.", "Sir's slides do the same problem with dx = 1 mm (6 nodes, dt = 10.4 s): first step 36.47, 36.47, 42.94, 62.36, 114.12, 250."],
        "explain": ["Heat comes in from the hot end at 250 and spreads left.", "Node 1 is insulated, so it copies node 2 and the pair rise together.", "Every step uses the same matrix; only the right side changes."],
        "examTip": "Show step 1 fully (matrix, elimination, back-substitution), then say 'repeating with T^1 on the right side'. Slip: using the old T_5 = 30 instead of 250.",
        "figureHint": "Slab 0 to 5 mm, five nodes, insulated left end, T = 250 on the right, plus the n and n+1 time levels.",
    },
    "check": [chk("alpha", "0.25/(1300*2000)*1e8", 9.615384615, 1e-6), chk("Fo", "0.25/(1300*2000)*16.25/(1.25e-3)**2", 1.0, 1e-9)] +
             bs_checks("m26-4 step1", U_m4, c_m4, T_m4) +
             [chk("node 3 step 1", "-46.923+3*63.846-114.615", 30.0, 0.01),
              chk("node 2 step 2", "-71.657+3*71.657-96.391", 46.923, 0.01)],
}

# ---------- a1-02
q_case2 = REF["a1-02"]["case2_1000_minus_5T"]
sol["a1-02"] = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2b", "note": "Same method as the April 2025 steady FDM; the source is 1000 - 5T and the right end is a heater flux (closest twin: MST-1 Q3, m26-3)."},
    "solution": {
        "asks": "Steady conduction in a 20 cm slab with generation 1000 - 5T, T = 300 at x = 0 and a heater flux of 1000 W/m^2 at x = 20 cm. Find the five node temperatures and the heat flux at x = 0, and compare with the analytical solution.",
        "terms": [{"t": "Heater flux", "d": "Heat flowing into the slab at the right end."}, {"t": "Analytical solution", "d": "Exact answer T = 232 e^(sqrt5 x) - 132 e^(-sqrt5 x) + 200, used for comparison."}],
        "given": [r"$q_G=1000-5T\ \mathrm{W/m^3},\ k=1\ \mathrm{W/mK}$", r"$L=0.2\ \mathrm{m},\ N=5$", r"$T(0)=300^\circ\mathrm{C},\ q(0.2)=1000\ \mathrm{W/m^2}$"],
        "find": ["T at the 5 nodes", "heat flux at x = 0", "comparison with the analytical values"],
        "formulas": [{"name": "Interior equation", "latex": r"$$-T_{i-1}+\Big(2+\frac{5\Delta x^2}{k}\Big)T_i-T_{i+1}=\frac{1000\Delta x^2}{k}$$", "where": "dx = 0.05 m"},
                     {"name": "Heat flux at x = 0", "latex": r"$$q_0=-k\frac{T_2-T_1}{\Delta x}$$", "where": "first-order one-sided difference"}],
        "why": "Same balance as the April problem, but the -5T term of the source shifts the diagonal, and the heater end uses the flux row T_5 - T_4 = q dx/k. The flux at x = 0 comes from the slope of the first two nodes.",
        "steps": [
            {"say": "Step I: develop the GDE.", "latex": r"$$k\frac{d^2T}{dx^2}+q_G=0\ \Rightarrow\ \frac{d^2T}{dx^2}+\frac{1000-5T}{k}=0$$"},
            {"say": "Step II: identify the BCs.", "latex": r"$$T|_{x=0}=300^\circ\mathrm{C},\qquad k\frac{dT}{dx}\Big|_{x=0.2}=1000\ \text{(heater)}$$"},
            {"say": "Step III: discretise the domain. 5 nodes on the boundaries.", "latex": r"$$\Delta x=\frac{L}{N-1}=\frac{0.2}{4}=0.05\ \mathrm{m},\qquad x=0,\ 0.05,\ 0.10,\ 0.15,\ 0.20\ \mathrm{m}$$"},
            {"say": "Step III: discretise the equation at i = 2, 3, 4.", "latex": r"$$-T_{i-1}+(2+5\Delta x^2)T_i-T_{i+1}=1000\Delta x^2\ \Rightarrow\ -T_{i-1}+2.0125\,T_i-T_{i+1}=2.5$$"},
            {"say": "Step IV: discretise the BCs.", "latex": r"$$i=1:\ T_1=300;\qquad i=5:\ \frac{k(T_5-T_4)}{\Delta x}=1000\ \Rightarrow\ -T_4+T_5=\frac{q\Delta x}{k}=50$$"},
            {"say": "Step V: matrix form.", "latex": system(A_a2, b_a2, ["T_1", "T_2", "T_3", "T_4", "T_5"])},
            {"say": "Augmented matrix (coefficients not rounded; shown to 4 decimals).", "latex": "$$" + aug(A_a2, b_a2) + "$$"},
        ] + st_a2 + [
            {"say": "Numerical against analytical (Table-1).", "latex": r"$$\begin{array}{c|c|c|c}\text{node} & x\,(\mathrm{m}) & \text{analytical} & \text{numerical}\\ \hline 1 & 0.00 & 300.00 & 300.00\\ 2 & 0.05 & 341.41 & 342.93\\ 3 & 0.10 & 384.58 & 387.65\\ 4 & 0.15 & 430.07 & 434.72\\ 5 & 0.20 & 478.43 & 484.72\end{array}$$"},
            {"say": "Heat flux at x = 0.", "latex": r"$$q_0=-k\frac{T_2-T_1}{\Delta x}=-\frac{342.934-300}{0.05}=-858.67\ \mathrm{W/m^2}\quad(\text{analytical }-814)$$"},
            {"say": "Second case printed in the classmate's copy: uniform generation 1000 W/m^3, same grid. Diagonal is 2, S_u = 2.5, same boundary rows.", "latex": system(A_a1, b_a1, ["T_1", "T_2", "T_3", "T_4", "T_5"])},
        ] + [{"say": "Case 1 result.", "latex": tab_nodes(["0.00", "0.05", "0.10", "0.15", "0.20"], T_a1, r"x\,(\mathrm{m})", 2)},
             {"say": "Case 1: numerical against analytical T = -500x^2 + 1200x + 300, and flux at x = 0.", "latex": r"$$\begin{array}{c|c|c}x\,(\mathrm{m}) & \text{analytical} & \text{numerical}\\ \hline 0.00 & 300.00 & 300.00\\ 0.05 & 358.75 & 357.50\\ 0.10 & 415.00 & 412.50\\ 0.15 & 468.75 & 465.00\\ 0.20 & 520.00 & 515.00\end{array}\qquad q_0=-\frac{357.5-300}{0.05}=-1150\ (\text{analytical }-1200)$$"}],
        "answer": "Case 1000 - 5T: T = 300.00, 342.93, 387.65, 434.72, 484.72 degC at x = 0, 0.05, 0.10, 0.15, 0.20 m; q(0) = -858.67 W/m^2 (analytical -814). Case uniform 1000 W/m^3: T = 300.00, 357.50, 412.50, 465.00, 515.00; q(0) = -1150 W/m^2 (analytical -1200).",
        "checklist": ["GDE with 1000 - 5T", "BCs", "5 nodes, dx = 0.05 m", "diagonal 2.0125 and S_u = 2.5", "flux row -T4 + T5 = 50", "Gauss elimination", "table numerical against analytical", "q at x = 0"],
        "assumptions": ["The issued assignment has only the 1000 - 5T case. The uniform 1000 W/m^3 case is from a classmate's copy of the same assignment and is added in case it is asked.", "Numerical values are higher than analytical by up to 6.3 degC at x = 0.2 because the flux row is only first-order accurate; that is the method, not an arithmetic slip.", "Analytical column and flux -814 are as printed in the question and from the reference calculation."],
        "explain": ["The slab warms from the left end at 300 up to the heater end.", "The flux at x = 0 is negative because heat flows out in the direction of -x there.", "The -5T term lets hotter nodes generate less heat, so the temperature rise is a little gentler than for uniform generation."],
        "examTip": "Write 2 + 5 dx^2 = 2.0125 explicitly. Slip: using q dx for the flux row and forgetting to divide by k.",
        "figureHint": "Slab 0 to 0.2 m, five nodes, T = 300 at the left, heater arrow 1000 W/m^2 at the right, q_G inside.",
    },
    "check": [chk("diagonal", "2+5*0.05**2", 2.0125, 1e-9), chk("S_u", "1000*0.05**2", 2.5), chk("flux row", "1000*0.05/1", 50.0)] +
             bs_checks("a1-02 case2", U_a2, c_a2, T_a2) +
             [chk("flux x=0", "-(342.934-300)/0.05", -858.68, 0.02), chk("node 5 flux row", "-434.72+484.72", 50.0, 0.01),
              chk("case1 T5", "515.0", 515.0, 1e-6), chk("case1 flux", "-(357.5-300)/0.05", -1150.0, 1e-6)] +
             bs_checks("a1-02 case1", U_a1, c_a1, T_a1),
}

# ---------- a1-03
def im_step_steps(k):
    A, b, steps_, Tn, Un, cn = im_sys[k]
    return A, b, steps_, Tn, Un, cn

A1, b1, stp1, Tn1, Un1, cn1 = im_step_steps(0)
A4, b4, stp4, Tn4, Un4, cn4 = im_step_steps(3)
ana_ex = REF["a1-03"]["analytical_hist"]
times_a3 = [Fr("32.5") * s for s in range(5)]


def tbl_full(hist, kind):
    cols = {"num": [[fm(v, 3) for v in h] for h in hist]}
    return cols


def compare_table(hist_num, name):
    head = r"\text{node}&x\,(\mathrm{mm})&t=0&32.5\,\mathrm{s}&65\,\mathrm{s}&97.5\,\mathrm{s}&130\,\mathrm{s}"
    xs = ["-5.0", "-2.5", "0.0", "2.5", "5.0"]
    body = []
    for j in range(5):
        cells = ["%d" % (j + 1), xs[j]]
        for s in range(5):
            if s == 0:
                cells.append(fm(hist_num[0][j], 0))
            else:
                cells.append(fm(hist_num[s][j], 3) + " / " + fm(ana_ex[s][j], 3))
        body.append(" & ".join(cells))
    return r"$$\begin{array}{c|c|c|c|c|c|c}" + head + r" \\ \hline " + r" \\ ".join(body) + r"\end{array}$$"


sol["a1-03"] = {
    "topic": "u2-t3", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2c", "note": "Same implicit method as the April 2025 transient FDM; here both faces are fixed, the explicit scheme is added, and four steps are asked."},
    "solution": {
        "asks": "A slab -b to +b (b = 5 mm) starts at 30 C and both faces are raised to 250 C. Find the temperatures for four time steps with the fully explicit scheme and with the fully implicit scheme, and compare with the analytical series.",
        "terms": [{"t": "theta", "d": "0 = fully explicit, 1 = fully implicit."}, {"t": "Analytical column", "d": "The series solution given in the question, quoted as 'numerical / analytical' in the table."}],
        "given": [r"$k=0.25\ \mathrm{W/mK},\ \rho=1300\ \mathrm{kg/m^3},\ c=2000\ \mathrm{J/kgK}$", r"$b=5\ \mathrm{mm},\ T_0=30^\circ\mathrm{C},\ T_b=250^\circ\mathrm{C}$", "5 nodes, 4 time steps"],
        "find": ["T at nodes 1 to 5 for steps 1 to 4, explicit and implicit"],
        "formulas": [{"name": "Fully explicit", "latex": r"$$T_i^{n+1}=Fo\,T_{i-1}^n+(1-2Fo)T_i^n+Fo\,T_{i+1}^n$$", "where": "Fo = 0.5 gives the average of the two neighbours"},
                     {"name": "Fully implicit", "latex": r"$$-Fo\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\,T_{i+1}^{n+1}=T_i^n$$", "where": "same Fo and dt as the explicit scheme"}],
        "why": "The explicit scheme gives each new temperature directly from the old ones and is safe only up to Fo = 1/2, so the question's missing dt is taken at that limit. The implicit scheme needs a small matrix per step but would be stable for any dt.",
        "steps": [
            {"say": "Step I: develop the GDE.", "latex": r"$$\frac{\partial T}{\partial t}=\alpha\frac{\partial^2T}{\partial x^2},\qquad \alpha=\frac{k}{\rho c}=\frac{0.25}{1300(2000)}=9.6154\times10^{-8}\ \mathrm{m^2/s}$$"},
            {"say": "Step II: identify the IC and BCs.", "latex": r"$$T(x,0)=30^\circ\mathrm{C};\qquad T(\pm b,t)=250^\circ\mathrm{C}$$"},
            {"say": "Step III: discretise the domain: the whole slab from -b to +b, 5 nodes, 4 divisions. No dt is given, so take the explicit limit Fo = 0.5 and use the same dt for both schemes.", "latex": r"$$\Delta x=\frac{10}{4}=2.5\ \mathrm{mm},\ \ x=-5,-2.5,0,2.5,5\ \mathrm{mm};\qquad \Delta t=\frac{Fo\,\Delta x^2}{\alpha}=\frac{0.5(2.5\times10^{-3})^2}{9.6154\times10^{-8}}=32.5\ \mathrm{s}$$"},
            {"say": "Step IV: discretise the IC and BCs.", "latex": r"$$T_i^0=30\ (i=2,3,4),\qquad T_1=T_5=250\ \text{at every step}$$"},
            {"say": "Part (i) Fully explicit, theta = 0. With Fo = 0.5 the equation is the average of the two neighbours.", "latex": r"$$T_i^{n+1}=0.5\,T_{i-1}^n+0\cdot T_i^n+0.5\,T_{i+1}^n$$"},
            {"say": "Explicit step 1 (t = 32.5 s).", "latex": r"$$T_2^1=0.5(250+30)=140,\quad T_3^1=0.5(30+30)=30,\quad T_4^1=0.5(30+250)=140$$"},
            {"say": "Explicit step 4 (t = 130 s) from step 3 = (250, 195, 140, 195, 250).", "latex": r"$$T_2^4=0.5(250+140)=195,\quad T_3^4=0.5(195+195)=195,\quad T_4^4=0.5(140+250)=195$$"},
            {"say": "Explicit steps 1 to 4 together.", "latex": tab_time([0, 32.5, 65, 97.5, 130], ex_hist, 2)},
            {"say": "Part (ii) Fully implicit, theta = 1, Fo = 0.5. Multiply by 2.", "latex": r"$$-0.5T_{i-1}+2T_i-0.5T_{i+1}=T_i^n\ \Rightarrow\ -T_{i-1}+4T_i-T_{i+1}=2T_i^n$$"},
            {"say": "Implicit step 1 (t = 32.5 s): system for all 5 nodes (rows 1 and 5 hold the fixed 250).", "latex": system(A1, b1, ["T_1", "T_2", "T_3", "T_4", "T_5"])},
            {"say": "Augmented matrix.", "latex": "$$" + aug(A1, b1) + "$$"},
        ] + stp1 + [
            {"say": "Step 1 result.", "latex": tab_time([0, 32.5], im_hist[:2], 3)},
            {"say": "Implicit step 4 (t = 130 s): the right side is 2 T^3 from step 3 = (250, %s, %s, %s, 250)." % (fm(im_hist[3][1], 3), fm(im_hist[3][2], 3), fm(im_hist[3][3], 3)), "latex": system(A4, b4, ["T_1", "T_2", "T_3", "T_4", "T_5"])},
            {"say": "Augmented matrix.", "latex": "$$" + aug(A4, b4) + "$$"},
        ] + stp4 + [
            {"say": "Implicit steps 1 to 4 together (steps 2 and 3 solved the same way).", "latex": tab_time([0, 32.5, 65, 97.5, 130], im_hist, 3)},
            {"say": "Comparison, explicit: numerical / analytical (the analytical series is from the question).", "latex": compare_table(ex_hist, "explicit")},
            {"say": "Comparison, implicit: numerical / analytical.", "latex": compare_table(im_hist, "implicit")},
        ],
        "answer": "Explicit (nodes 2, 3, 4): step 1 = 140, 30, 140; step 2 = 140, 140, 140; step 3 = 195, 140, 195; step 4 = 195, 195, 195 degC. Implicit: step 1 = 92.86, 61.43, 92.86; step 2 = 133.27, 97.35, 133.27; step 3 = 161.49, 129.42, 161.49; step 4 = 182.19, 155.81, 182.19 degC. Nodes 1 and 5 stay 250. Analytical at step 4: 192.32, 168.43, 192.32.",
        "checklist": ["alpha", "Fo = 0.5 and dt = 32.5 s stated as an assumption", "5 nodes, dx = 2.5 mm", "explicit equation and step 1", "implicit matrix with 4, -1, right side 2T", "forward elimination and back-substitution for step 1", "four steps tabulated", "comparison with analytical"],
        "assumptions": ["No dt is printed. dt = 32.5 s (Fo = 0.5, the explicit stability limit) is used for both schemes.", "Layout: the whole slab -b to +b with 5 nodes (the assignment's table has 5 node rows). Using half the slab with the centre insulated (dx = 1.25 mm, dt = 16.25 s) gives the MST-1 Q4 numbers instead.", "At Fo = 0.5 the explicit values move in jumps (140, 30, 140 then 140, 140, 140), so they sit above and below the analytical column in turn. Both schemes are first-order in time, so a gap from the analytical series is expected. Working values are kept unrounded; the table shows 3 decimals."],
        "explain": ["The faces are suddenly hot at 250, so the outer nodes warm first and the centre last.", "With Fo = 0.5 the explicit rule is simply the average of the two neighbours, so you can do it in your head.", "The implicit scheme smooths more: it is lower than the explicit values early on and closer to the true curve later."],
        "examTip": "Write down Fo = 0.5 and dt = 32.5 s as a stated assumption first. Show step 1 and step 4 in full, then the table. Slip: using 250 for the interior nodes in the right side at step 1 (they start at 30).",
        "figureHint": "Slab -5 to +5 mm with five nodes and both faces at 250 C; time levels 0, 32.5, 65, 97.5, 130 s.",
    },
    "check": [chk("alpha", "0.25/(1300*2000)*1e8", 9.615384615, 1e-6), chk("dt", "0.5*(2.5e-3)**2/(0.25/(1300*2000))", 32.5, 1e-6),
              chk("explicit T2 step1", "0.5*(250+30)", 140.0), chk("explicit T3 step1", "0.5*(30+30)", 30.0),
              chk("explicit T2 step3", "0.5*(250+140)", 195.0), chk("explicit T3 step4", "0.5*(195+195)", 195.0),
              chk("implicit rhs T2 step1", "2*30+250", 310.0)] +
             bs_checks("a1-03 implicit step1 (nodes 1-5)", Un1, cn1, Tn1) +
             bs_checks("a1-03 implicit step4 (nodes 1-5)", Un4, cn4, Tn4),
}

# the implicit tables must match the reference once more through the stored values
assert_list("a1-03 implicit step1 final", Tn1, REF["a1-03"]["implicit_hist"][1], 6e-4)
assert_list("a1-03 implicit step4 final", Tn4, REF["a1-03"]["implicit_hist"][4], 6e-4)

# ================================================================ write everything
def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


dump("unit.json", unit)
dump("topic-1.json", t1())
dump("topic-2.json", t2())
dump("topic-3.json", t3())
dump("topic-4.json", t4())
dump("pyq-solutions.json", sol)
print("written to", OUT)
print("solution checks:", sum(len(v.get("check", [])) for v in sol.values()))
