"""Generator for ME46220 unit u4 (FVM convection-diffusion). Writes unit.json, topic-1/2.json, pyq-solutions.json."""
import json, os, math
from fractions import Fraction as Fr

PACK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PACK, "units", "u4")
os.makedirs(OUT, exist_ok=True)
REF = json.load(open(os.path.join(PACK, "ref-answers.json"), encoding="utf8"))


# ---------------------------------------------------------------- helpers
def dec(x, nd=4):
    x = Fr(x)
    for k in range(0, 9):
        if (x * 10 ** k).denominator == 1:
            return f"{float(x):.{k}f}"
    return f"{float(x):.{nd}f}"


def num(x):
    return repr(float(x))


def bmat(rows):
    return r"\begin{bmatrix}" + r"\\".join("&".join(r) for r in rows) + r"\end{bmatrix}"


def sysmat(A, b, sym):
    n = len(A)
    left = bmat([[dec(v) for v in row] for row in A])
    xs = bmat([[f"{sym}_{{{j + 1}}}"] for j in range(n)])
    rhs = bmat([[dec(v)] for v in b])
    return "$$" + left + xs + "=" + rhs + "$$"


def aug(A, b, label="A^{*}"):
    n = len(A)
    body = r"\\".join("&".join(dec(v) for v in A[i]) + "&" + dec(b[i]) for i in range(n))
    return "$$" + label + r"=\left[\begin{array}{" + "c" * n + r"|c}" + body + r"\end{array}\right]$$"


def roweq(row, rhs, sym):
    s = ""
    for j, v in enumerate(row):
        if v == 0:
            continue
        a = abs(v)
        coef = "" if a == 1 else dec(a)
        term = f"{coef}{sym}_{{{j + 1}}}"
        if not s:
            s = ("-" if v < 0 else "") + term
        else:
            s += (" - " if v < 0 else " + ") + term
    return f"{s}={dec(rhs)}"


def eliminate(A0, b0, sym):
    """Sir's Gauss elimination: lower row x pivot above + upper row x |entry|. Returns steps, U, c."""
    A = [[Fr(v) for v in r] for r in A0]
    b = [Fr(v) for v in b0]
    n = len(A)
    steps = []
    for i in range(1, n):
        m = -A[i][i - 1]
        if m == 0:
            continue
        p = A[i - 1][i - 1]
        for j in range(n):
            A[i][j] = p * A[i][j] + m * A[i - 1][j]
        b[i] = p * b[i] + m * b[i - 1]
        R, U = f"R_{i + 1}", f"R_{i}"
        mm = "" if m == 1 else dec(m)
        if p == 1:
            op = f"{R}\\rightarrow {R}+{mm}{U}"
        else:
            op = f"{R}\\rightarrow {dec(p)}{R}+{mm}{U}"
        steps.append({
            "say": f"Forward elimination, row {i + 1}: multiply row {i + 1} by the pivot above ({dec(p)}), add row {i} times {dec(m)}. This removes the sub-diagonal entry.",
            "latex": "$$" + op + r":\quad " + roweq(A[i], b[i], sym) + "$$"})
        assert A[i][i - 1] == 0
    return steps, A, b


def backsub(U, c, sym, nd=4, fmt=None):
    n = len(U)
    T = [None] * n
    steps = []
    for i in range(n - 1, -1, -1):
        d = U[i][i]
        e = U[i][i + 1] if i + 1 < n else Fr(0)
        T[i] = (c[i] - e * (T[i + 1] if i + 1 < n else 0)) / d
        v = fmt(T[i]) if fmt else dec(T[i], nd)
        if i == n - 1 or e == 0:
            if d == 1:
                tx = f"{sym}_{{{i + 1}}}={v}"
            else:
                tx = f"{dec(d)}{sym}_{{{i + 1}}}={dec(c[i])}\\ \\Rightarrow\\ {sym}_{{{i + 1}}}=\\frac{{{dec(c[i])}}}{{{dec(d)}}}={v}"
        else:
            nxt = fmt(T[i + 1]) if fmt else dec(T[i + 1], nd)
            sgn = "+" if e > 0 else "-"
            ec = dec(abs(e)) if abs(e) != 1 else ""
            tx = (f"{dec(d)}{sym}_{{{i + 1}}}{sgn}{ec}{sym}_{{{i + 2}}}={dec(c[i])}"
                  f"\\ \\Rightarrow\\ {sym}_{{{i + 1}}}=\\frac{{{dec(c[i])}{'+' if e < 0 else '-'}{dec(abs(e))}\\times {nxt}}}{{{dec(d)}}}={v}")
        steps.append({"say": f"Backward substitution, node {i + 1}.", "latex": "$$" + tx + "$$"})
    return steps, T


def table(xs, vals, sym, unit, nd, fmt=None):
    rows = r"\\".join(f"{i + 1}&{dec(xs[i], 4)}&{(fmt(vals[i]) if fmt else dec(vals[i], nd))}" for i in range(len(vals)))
    return ("$$\\begin{array}{c|c|c}\\text{node}&x\\ (\\mathrm{m})&" + sym + "\\ (" + unit + r")\\\hline " + rows + r"\end{array}$$")


def fmt2(x):
    return f"{float(x):.2f}"


def fmt1(x):
    return f"{float(x):.1f}"


def chain_checks(A0, b0, U, c, Tref, tol, tag, resid_rows=(1, 2), rtol=None):
    """back-substitution checks from the eliminated rows using the reference node values, plus residual checks on the original rows."""
    n = len(U)
    out = []
    for i in range(n - 1, -1, -1):
        d, e = U[i][i], (U[i][i + 1] if i + 1 < n else Fr(0))
        if e == 0:
            expr = f"{num(c[i])}/{num(d)}"
        else:
            expr = f"({num(c[i])}-({num(e)})*{Tref[i + 1]})/{num(d)}"
        out.append({"name": f"{tag} back-substitution node {i + 1}", "py": expr, "expect": Tref[i], "tol": tol})
    for r in resid_rows:
        terms = "+".join(f"({num(A0[r][j])})*{Tref[j]}" for j in range(n) if A0[r][j] != 0)
        out.append({"name": f"{tag} substitute into equation {r + 1}", "py": terms, "expect": float(b0[r]), "tol": rtol or tol * 2})
    return out


def solve_system(A0, b0, sym, Tref, tol, tag, fmt=None, nd=4, rtol=None):
    A = [[Fr(v) for v in r] for r in A0]
    b = [Fr(v) for v in b0]
    el, U, c = eliminate(A, b, sym)
    bs, T = backsub(U, c, sym, nd, fmt)
    for i, t in enumerate(T):
        assert abs(float(t) - Tref[i]) <= tol, (tag, i, float(t), Tref[i])
    final_aug = aug(U, c, "A^{*}")
    steps = [
        {"say": "Step V: Solve the algebraic equations. Write the system in matrix form [A][" + sym + "] = [S_u].", "latex": sysmat(A, b, sym)},
        {"say": "Augmented matrix A* = [A : S_u].", "latex": aug(A, b)},
    ] + el + [
        {"say": "After forward elimination the matrix is upper triangular (only the last row has one unknown).", "latex": final_aug}
    ] + bs
    checks = chain_checks(A, b, U, c, Tref, tol, tag, rtol=rtol)
    return steps, T, checks


def s(say, latex=None):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


# ================================================================ PYQ SOLUTIONS
sols = {}

# ---------------------------------------------------------------- 25-4a theory
sols["25-4a"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first appearance (April 2025 only); a3-03 is the only other question on scheme properties"},
    "solution": {
        "asks": "Assess the central differencing scheme (CDS) for convection-diffusion on three properties a good scheme must have: conservativeness, boundedness, transportiveness. Write the criterion for each, then say whether CDS passes (7 marks, sir's April 2025 pages 21 and 22).",
        "terms": [
            {"t": "Conservativeness", "d": "Flux of phi leaving one control volume through a face equals the flux entering the next control volume through the same face."},
            {"t": "Boundedness", "d": "Without sources, inside values of phi stay between its boundary values; no wiggles."},
            {"t": "Transportiveness", "d": "The scheme respects the flow direction, depending on the Peclet number Pe = F/D."},
            {"t": "Scarborough criterion", "d": "Sufficient condition for an iterative method to converge: sum of |neighbour coefficients| over |a_P| is at most 1 at all nodes and below 1 at one node at least."},
        ],
        "formulas": [
            {"name": "CDS coefficients", "latex": r"$$C_{AW}=D_w+\frac{F_w}{2},\quad C_{AE}=D_e-\frac{F_e}{2},\quad C_{AP}=C_{AE}+C_{AW}+(F_e-F_w)$$", "where": "F = rho u convection strength, D = Gamma/dx diffusion strength; F_e = F_w for continuity so C_AP = C_AE + C_AW"},
            {"name": "Scarborough criterion", "latex": r"$$\frac{\sum |a_{nb}|}{|a_P|}\begin{cases}\le 1 & \text{at all nodes}\\ <1 & \text{at at least one node}\end{cases}$$", "where": "a_nb = neighbour coefficients (C_AW, C_AE), a_P = C_AP"},
            {"name": "Peclet number", "latex": r"$$Pe=\frac{F}{D}=\frac{\rho u}{\Gamma/\Delta x}$$", "where": "rho density, u velocity, Gamma diffusion coefficient, dx cell width"},
        ],
        "why": "A numerical scheme can look correct on paper and still give a wrong or wiggly answer. Conservativeness, boundedness and transportiveness are the three tests. CDS passes the first, passes the second only while Pe < 2 (neighbour coefficients stay positive), and fails the third at high Pe because it treats upstream and downstream alike.",
        "steps": [
            s("Introduction: the CDS takes the face value as the average of the two nodes, phi_e = (phi_P + phi_E)/2. A discretisation scheme is judged on three properties: (i) conservativeness, (ii) boundedness, (iii) transportiveness."),
            s("(i) Conservativeness: to ensure conservation of phi for the whole solution domain, the flux of phi leaving a control volume across a certain face must be equal to the flux of phi entering the adjacent control volume through the same face. Write it as the shared-face condition phi_w (of one CV) = phi_e (of the neighbour). Draw the W, P, E control volumes with the same face value drawn on both sides (fig: consistent flux of the diffusive term)."),
            s("Flux consistency ensures conservation of phi over the entire domain for the central difference formulation of the diffusive flux. Inconsistent flux interpolation formulae (different face values for the two neighbours, phi_w not equal to phi_e) give rise to unsuitable schemes that do not satisfy overall conservation. CDS uses one face value for both neighbours, so CDS is conservative."),
            s("(ii) Boundedness: according to the Scarborough criterion, the sufficient condition for a convergent iterative method is sum|a_nb| / |a_P| <= 1 at all nodes and < 1 at at least one node.", r"$$\frac{\sum |a_{nb}|}{|a_P|}\begin{cases}\le 1 & \text{at all nodes}\\ <1 & \text{at at least one node}\end{cases}$$"),
            s("The sufficient condition to satisfy boundedness is that the coefficient matrix should be diagonally dominant. For CDS the coefficients are:", r"$$C_{AW}=D_w+\frac{F_w}{2},\qquad C_{AE}=D_e-\frac{F_e}{2},\qquad C_{AP}=C_{AE}+C_{AW}+(F_e-F_w)\ \ (F_e-F_w=0)$$"),
            s("Diagonal dominance is a desirable feature for satisfying the bounded criterion. It says that, in the absence of sources, the internal nodal values of the property phi should be bounded by its boundary values. If the scheme does not satisfy the boundedness criterion, the solution may not converge at all. The coefficients produced by CDS satisfy the condition of boundedness while Pe < 2: C_AE = D - F/2 is positive and sum|a_nb| / a_P = 1. For Pe > 2, C_AE turns negative and sum|a_nb| / a_P = Pe/2 > 1, so boundedness is lost (wiggles)."),
            s("(iii) Transportiveness: it can be illustrated by the effect of a constant source of phi at a point P. Define the Peclet number Pe = F / D = rho u / (Gamma / dx). Draw W, P, E with the flow u from left to right and two contour shapes around P.", r"$$Pe=\frac{F}{D}=\frac{\rho u}{\Gamma/\Delta x}$$"),
            s("(a) Pure diffusion, Pe tends to 0: the influence of the source at P spreads equally in all directions (a circle around P). (b) Pure convection, Pe tends to infinity: the influence of P is felt only downstream (a thin contour towards E); in between the contour is an egg shape shifted downstream. A transportive scheme must show the same behaviour."),
            s("CDS does not recognise the direction of the flow or the strength of convection relative to diffusion (phi_e depends equally on phi_P and phi_E). Thus it does not possess the transportiveness property at high Peclet number (Pe > 2)."),
            s("Conclusion: CDS is conservative; bounded only for Pe < 2; transportive only for Pe < 2. It is second-order accurate but unsuitable at Pe > 2, where the upwind scheme (UDS) is used instead."),
        ],
        "answer": "CDS is conservative (one shared face value), bounded only when Pe < 2 (Scarborough criterion; C_AE = D - F/2 stays positive) and not transportive for Pe > 2 (it ignores the flow direction). So use CDS only for Pe < 2.",
        "checklist": [
            "Definition of conservativeness with the shared face condition phi_w = phi_e and a figure of W, P, E",
            "Flux consistency; inconsistent formulae are unsuitable",
            "Scarborough criterion written with both inequalities (<= 1 at all nodes, < 1 at one node)",
            "Diagonal dominance and the three CDS coefficients",
            "Boundedness verdict tied to Pe < 2",
            "Transportiveness with Pe = F/D, pure diffusion and pure convection",
            "CDS does not recognise flow direction; fails for Pe > 2",
        ],
        "assumptions": [
            "Sir's page states 'the coefficients that produced by the CDS satisfy the condition of boundedness' without the Pe condition; the Pe < 2 restriction is added here because C_AE = D - F/2 is negative for Pe > 2 (from sir's slide 67: C_AE >= 0, Pe <= 2).",
            "The sentence 'CDS is conservative' is the conclusion of his flux-consistency paragraph, written out in full.",
            "Strict inequality Pe < 2 is used (the slides print Pe <= 2 for C_AE >= 0; at Pe = 2 exactly C_AE = 0).",
        ],
        "explain": [
            "Conservative means no flux is lost or created at a face: what leaves one box enters the next.",
            "Bounded means the answer between two fixed ends cannot go above the hot end or below the cold end when there is no source.",
            "Transportive means the scheme knows which way the wind blows; strong wind carries the effect only downstream.",
            "CDS averages both neighbours, so it cannot tell upstream from downstream. That is fine for slow flow (Pe < 2) and wrong for fast flow.",
        ],
        "examTip": "Write the three headings (i), (ii), (iii) with sir's definitions in order and draw the W, P, E figure once for conservativeness and the Pe contour figure for transportiveness. Slip: forgetting the Scarborough inequality pair (both <= 1 and < 1).",
        "figureHint": "Fig 1: three CVs W, P, E with the shared faces w and e, phi_w and phi_e marked, dx/2, dx, dx/2. Fig 2: W P E on a line with u to the right; a circle around P for Pe = 0 and a long oval pointing to E for Pe tends to infinity.",
    },
}

# ---------------------------------------------------------------- 25-4b CDS
r = REF["25-4b"]
A = [[1, 0, 0, 0, 0, 0], [-3, 4, -1, 0, 0, 0], [0, -3, 4, -1, 0, 0], [0, 0, -3, 4, -1, 0], [0, 0, 0, -3, 4, -1], [0, 0, 0, 0, 0, 1]]
b = [1, 0, 0, 0, 0, 0]
stepsV, T, chk = solve_system(A, b, r"\phi", r["phi"], 0.0006, "25-4b", rtol=0.003)
xs = [Fr(2, 5) * i for i in range(6)]
steps = [
    s("Step I: Develop the governing differential equation (steady 1-D convection-diffusion, no source).", r"$$\frac{d}{dx}\left(\rho u\phi\right)=\frac{d}{dx}\left(\tau\frac{d\phi}{dx}\right)$$"),
    s("Step II: Identify the boundary conditions.", r"$$\phi\big|_{x=0\,\mathrm{m}}=1,\qquad \phi\big|_{x=2\,\mathrm{m}}=0$$"),
    s("Step III: Discretise the domain. dx = 0.4 m gives 5 control volumes, so N = 6 nodes (node 1 at x = 0 and node 6 at x = 2 m).", r"$$\Delta x=\frac{L}{N-1}\ \Rightarrow\ N-1=\frac{2}{0.4}=5,\ \ N=6$$"),
    s("Strength of convection and diffusion, and the Peclet check (CDS needs Pe < 2).", r"$$F=\rho u=1\times2=2,\qquad D=\frac{\tau}{\Delta x}=\frac{0.8}{0.4}=2,\qquad Pe=\frac{F}{D}=\frac{2}{2}=1<2$$"),
    s("Discretised equation with CDS: face values phi_e = (phi_P + phi_E)/2 and phi_w = (phi_W + phi_P)/2.", r"$$[C_{AP}]\phi_P=[C_{AE}]\phi_E+[C_{AW}]\phi_W+S_u$$"),
    s("Table: calculation of coefficients (uniform grid and constant F, D, so F_e = F_w = 2 and D_e = D_w = 2).",
      r"$$\begin{array}{c|c|c|c}C_{AW}=D_w+\frac{F_w}{2}&C_{AE}=D_e-\frac{F_e}{2}&C_{AP}=D_e+\frac{F_e}{2}+D_w-\frac{F_w}{2}&S_u\\\hline 2+1=3&2-1=1&2+1+2-1=4&0\end{array}$$"),
    s("Algebraic equation for the interior nodes i = 2 to N-1 = 5.", r"$$4\phi_i=\phi_{i+1}+3\phi_{i-1}\ \Rightarrow\ -3\phi_{i-1}+4\phi_i-\phi_{i+1}=0$$"),
    s("Step IV: Discretise the boundary conditions. Both ends are fixed values, so the end rows are just the values.", r"$$i=1:\ \phi_1=1,\qquad i=6:\ \phi_6=0$$"),
] + stepsV + [
    s("Table of results (exact arithmetic; sir carries 3 decimals so his values differ in the last digit only).", table(xs, T, r"\phi", "-", 4)),
]
cb = [
    {"name": "F = rho u", "py": "1*2", "expect": r["F"], "tol": 0.001},
    {"name": "D = tau/dx", "py": "0.8/0.4", "expect": r["D"], "tol": 0.001},
    {"name": "Pe = F/D", "py": "(1*2)/(0.8/0.4)", "expect": r["Pe"], "tol": 0.001},
    {"name": "C_AW = D + F/2", "py": "2+2/2", "expect": r["CAW"], "tol": 0.001},
    {"name": "C_AE = D - F/2", "py": "2-2/2", "expect": r["CAE"], "tol": 0.001},
    {"name": "C_AP = C_AW + C_AE", "py": "(2+2/2)+(2-2/2)", "expect": r["CAP"], "tol": 0.001},
    {"name": "number of nodes", "py": "2/0.4+1", "expect": 6, "tol": 0.001},
    {"name": "sir's eliminated row 5 (121 phi5 = 81) gives phi5", "py": "81/121", "expect": r["phi"][4], "tol": 0.0006},
    {"name": "sir's row 4 (40 phi4 = 27 + 13 phi5)", "py": "(27+13*(81/121))/40", "expect": r["phi"][3], "tol": 0.0006},
    {"name": "sir's row 3 (13 phi3 = 9 + 4 phi4)", "py": "(9+4*((27+13*(81/121))/40))/13", "expect": r["phi"][2], "tol": 0.0006},
] + chk
sols["25-4b"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first appearance in the order April 2025, MST-1, MST-2, assignments; 25-4c is the same data with UDS, m26b-2a and a3-01 reuse the method with a source and an insulated end"},
    "solution": {
        "asks": "Solve 1-D steady convection-diffusion of phi on 0 to 2 m with phi(0) = 1, phi(2) = 0 by the finite volume method with central differencing and dx = 0.4 m, using Gauss elimination (7 marks, sir's April 2025 pages 23 to 26).",
        "terms": [
            {"t": "F = rho u", "d": "Convection strength: how fast the flow carries phi across a face."},
            {"t": "D = tau/dx", "d": "Diffusion strength: how fast phi spreads by itself across one cell."},
            {"t": "Pe = F/D", "d": "Cell Peclet number; CDS is acceptable only for Pe < 2."},
            {"t": "CDS", "d": "Central differencing: the face value is the mean of the two neighbouring nodes."},
        ],
        "given": [r"$\rho=1\ \mathrm{kg/m^3}$", r"$u=2\ \mathrm{m/s}$", r"$\tau=0.8\ \mathrm{kg/ms}$", r"$L=2\ \mathrm{m},\ \Delta x=0.4\ \mathrm{m}$", r"$\phi(0)=1,\ \phi(2)=0$"],
        "find": [r"$\phi$ at the 6 nodes"],
        "formulas": [
            {"name": "CDS coefficients", "latex": r"$$C_{AW}=D_w+\frac{F_w}{2},\ \ C_{AE}=D_e-\frac{F_e}{2},\ \ C_{AP}=D_e+\frac{F_e}{2}+D_w-\frac{F_w}{2},\ \ S_u=S\Delta x$$", "where": "F = rho u, D = tau/dx, S = source (0 here)"},
            {"name": "Peclet number", "latex": r"$$Pe=\frac{F}{D}$$", "where": "must be less than 2 for CDS"},
        ],
        "why": "Integrating the equation over a control volume gives F_e phi_e - F_w phi_w = D_e(phi_E - phi_P) - D_w(phi_P - phi_W). CDS replaces the unknown face values by the mean of the two nodes. Every interior node then gives one linear equation in its two neighbours; the two end nodes are fixed values; Gauss elimination solves the 6 equations.",
        "steps": steps,
        "answer": r"$\phi_1,\dots,\phi_6=1,\ 0.9917,\ 0.9669,\ 0.8926,\ 0.6694,\ 0$ (sir's 3-decimal values: 1, 0.992, 0.966, 0.892, 0.669, 0).",
        "checklist": [
            "Step I governing equation and Step II boundary conditions",
            "F = 2, D = 2, Pe = 1 < 2 stated before using CDS",
            "N = 6 nodes from dx = L/(N-1)",
            "Coefficient table 3, 1, 4, 0 and the equation -3 phi(i-1) + 4 phi(i) - phi(i+1) = 0",
            "Boundary rows phi1 = 1 and phi6 = 0",
            "Matrix, forward elimination rows (R2+3R1, 4R3+3R2, 13R4+3R3, 40R5+3R4), then backward substitution",
            "Final vector with the six values",
        ],
        "assumptions": [
            "The 6-node, 5-CV reading follows from dx = 0.4 m over 2 m, as in sir's solution (N = 6).",
            "Viscosity tau is used as the diffusion coefficient Gamma, as in the question.",
            "Values are quoted to 4 decimals from exact arithmetic; sir rounds each substitution to 3 or 4 decimals, so the 4th decimal can differ by 1.",
        ],
        "explain": [
            "Pe = 1 means diffusion and convection are about equal. That is within the CDS limit (Pe < 2), so all neighbour coefficients stay positive and the answer is smooth.",
            "The numbers fall from 1 to 0 and the drop is steeper near the outflow end because the flow drags phi downstream.",
            "Each elimination step multiplies the lower row by the pivot above and adds the upper row, which cancels the -3 under the pivot.",
        ],
        "examTip": "Write F, D and Pe first and say Pe < 2 so CDS is allowed. Then the table, the equation, the two boundary rows, the matrix and the elimination. Slip: forgetting that N = 6 nodes for 5 divisions.",
        "figureHint": "Line from x = 0 to 2 m with 6 nodes, spacing 0.4 m, nodes 2 to 5 drawn as W, P, E control volumes with faces w and e; end nodes marked phi = 1 and phi = 0.",
    },
    "check": cb,
}

# ---------------------------------------------------------------- 25-4c UDS
r = REF["25-4c"]
A = [[1, 0, 0, 0, 0, 0], [-2, 3, -1, 0, 0, 0], [0, -2, 3, -1, 0, 0], [0, 0, -2, 3, -1, 0], [0, 0, 0, -2, 3, -1], [0, 0, 0, 0, 0, 1]]
b = [1, 0, 0, 0, 0, 0]
stepsV, T, chk = solve_system(A, b, r"\phi", r["phi"], 0.0006, "25-4c", rtol=0.003)
steps = [
    s("Step I: Develop the governing differential equation.", r"$$\frac{d}{dx}\left(\rho u\phi\right)=\frac{d}{dx}\left(\tau\frac{d\phi}{dx}\right)$$"),
    s("Step II: Identify the boundary conditions.", r"$$\phi\big|_{x=0\,\mathrm{m}}=1,\qquad \phi\big|_{x=2\,\mathrm{m}}=0$$"),
    s("Step III: Discretise the domain. dx = 0.4 m gives 5 control volumes, N = 1 + 5 = 6 nodes. The flow is in the +x direction (F > 0), so upwind means phi_e = phi_P and phi_w = phi_W.", r"$$\Delta x=\frac{L}{N-1}\ \Rightarrow\ N=1+5=6$$"),
    s("Convection and diffusion strengths.", r"$$F=\rho u=2,\qquad D=\frac{\tau}{\Delta x}=\frac{0.8}{0.4}=2,\qquad Pe=\frac{F}{D}=1<2$$"),
    s("Discretised equation with UDS.", r"$$[C_{AP}]\phi_i=[C_{AE}]\phi_{i+1}+[C_{AW}]\phi_{i-1}+S_{u}$$"),
    s("Table: calculation of coefficients (UDS, flow in +x).", r"$$\begin{array}{c|c|c|c}C_{AW}=D_w+F_w&C_{AE}=D_e&C_{AP}=D_e+F_e+D_w&S_u\\\hline 2+2=4&2&2+2+2=6&0\end{array}$$"),
    s("Algebraic equation for i = 2 to N-1 = 5, divided by 2 as in sir's solution.", r"$$6\phi_i=2\phi_{i+1}+4\phi_{i-1}\ \Rightarrow\ -2\phi_{i-1}+3\phi_i-\phi_{i+1}=0$$"),
    s("Step IV: Discretise the boundary conditions.", r"$$\phi_1=1.0,\qquad \phi_6=0.0$$"),
] + stepsV + [
    s("Table of results (sir's 3-decimal values in the answer line).", table(xs, T, r"\phi", "-", 4)),
]
cb = [
    {"name": "D = tau/dx", "py": "0.8/0.4", "expect": r["D"], "tol": 0.001},
    {"name": "F = rho u", "py": "1*2", "expect": r["F"], "tol": 0.001},
    {"name": "C_AW = D + F", "py": "2+2", "expect": r["CAW"], "tol": 0.001},
    {"name": "C_AE = D", "py": "2", "expect": r["CAE"], "tol": 0.001},
    {"name": "C_AP = D + F + D", "py": "2+2+2", "expect": r["CAP"], "tol": 0.001},
    {"name": "sir's row 5: 31 phi5 = 16", "py": "16/31", "expect": r["phi"][4], "tol": 0.0006},
    {"name": "sir's row 4: 15 phi4 = 8 + 7 phi5", "py": "(8+7*(16/31))/15", "expect": r["phi"][3], "tol": 0.0006},
    {"name": "sir's row 3: 7 phi3 = 4 + 3 phi4", "py": "(4+3*((8+7*(16/31))/15))/7", "expect": r["phi"][2], "tol": 0.0006},
    {"name": "sir's row 2: 3 phi2 = 2 + phi3", "py": "(2+(4+3*((8+7*(16/31))/15))/7)/3", "expect": r["phi"][1], "tol": 0.0006},
] + chk
sols["25-4c"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-4b", "note": "same data and grid as 25-4b, upwind instead of central; a3-02 and m26b-2b use UDS with a heated inlet"},
    "solution": {
        "asks": "Same problem as Q4(b) but with the upwind differencing scheme (UDS) for the convective term; find phi at the nodes by Gauss elimination (7 marks, sir's April 2025 pages 27 to 30).",
        "terms": [
            {"t": "UDS", "d": "Upwind differencing: the face value is taken from the node on the side the flow comes from."},
            {"t": "F > 0", "d": "Flow goes in the +x direction, so the upstream node of a face is its west neighbour."},
        ],
        "given": [r"$\rho=1,\ u=2\ \mathrm{m/s},\ \tau=0.8$", r"$L=2\ \mathrm{m},\ \Delta x=0.4\ \mathrm{m}$", r"$\phi(0)=1,\ \phi(2)=0$"],
        "find": [r"$\phi$ at the 6 nodes (UDS)"],
        "formulas": [
            {"name": "UDS coefficients, F > 0", "latex": r"$$C_{AW}=D_w+F_w,\quad C_{AE}=D_e,\quad C_{AP}=D_e+F_e+D_w,\quad S_u=S\Delta x$$", "where": "F = rho u, D = tau/dx"},
        ],
        "why": "In UDS the face value is the value of the node upstream: phi_e = phi_P and phi_w = phi_W for flow in +x. All coefficients are then positive for any Peclet number, so the scheme is bounded and transportive; the price is first-order accuracy.",
        "steps": steps,
        "answer": r"$\phi_1,\dots,\phi_6=1,\ 0.9677,\ 0.9032,\ 0.7742,\ 0.5161,\ 0$ (sir's 3-decimal values: 1, 0.967, 0.903, 0.775, 0.516, 0).",
        "checklist": [
            "Same Steps I and II as the CDS answer",
            "UDS face values phi_e = phi_P, phi_w = phi_W for F > 0",
            "Coefficient table 4, 2, 6, 0 and the equation -2 phi(i-1) + 3 phi(i) - phi(i+1) = 0",
            "Boundary rows phi1 = 1, phi6 = 0",
            "Forward elimination (R2+2R1, 3R3+2R2, 7R4+2R3, 15R5+2R4), backward substitution",
            "Final vector",
        ],
        "assumptions": [
            "Flow in +x (u = 2 m/s positive), so the F > 0 table is used.",
            "The 3 phi_i row is the CAP = 6 equation divided by 2 (sir does the same); this does not change the solution.",
        ],
        "explain": [
            "UDS looks only upstream for the convective part, so the matrix has a larger diagonal (6 against 4) and is always safe.",
            "The profile is less steep than CDS at the outflow end (phi5 = 0.5161 against 0.6694): upwind adds artificial smearing (false diffusion).",
        ],
        "examTip": "Say 'flow in +x, so phi_e = phi_P and phi_w = phi_W' before the table. Slip: using the CDS table (3, 1, 4) by habit.",
        "figureHint": "Same 6-node line as 25-4b; mark the flow arrow and show phi_w taken from W and phi_e taken from P.",
    },
    "check": cb,
}

# ---------------------------------------------------------------- m26b-2a CDS with source
r = REF["m26b-2a"]
A = [[1, 0, 0, 0, 0, 0], [-1, "1.6", "-0.6", 0, 0, 0], [0, -1, "1.6", "-0.6", 0, 0], [0, 0, -1, "1.6", "-0.6", 0], [0, 0, 0, -1, "1.6", "-0.6"], [0, 0, 0, 0, -1, 1]]
A = [[Fr(str(v)) for v in row] for row in A]
b = [200, 4, 4, 4, 4, 2]
stepsV, T, chk = solve_system(A, b, "T", r["T"], 0.002, "m26b-2a", fmt=fmt2, rtol=0.01)
xs = [Fr(1, 10) * i for i in range(6)]
steps = [
    s("Step I: Governing equation (steady 1-D convection-diffusion with a uniform heat source S).", r"$$\frac{d}{dx}\left(\rho uT\right)=\frac{d}{dx}\left(\Gamma\frac{dT}{dx}\right)+S$$"),
    s("Step II: Boundary conditions.", r"$$T\big|_{x=0}=200\ ^{\circ}\mathrm{C},\qquad \frac{dT}{dx}\Big|_{x=0.5\,\mathrm{m}}=0,\qquad S=40\ \mathrm{W/m^3}$$"),
    s("Step III: Discretise the domain. 5 equal control volumes give N = 6 nodes with dx = 0.5/5 = 0.1 m. Node 1 and node 6 sit on the boundaries (half control volumes).", r"$$\Delta x=\frac{0.5}{5}=0.1\ \mathrm{m}$$"),
    s("Convection and diffusion strengths and the Peclet check.", r"$$F=\rho u=1.0\times0.4=0.4,\qquad D=\frac{\Gamma}{\Delta x}=\frac{0.08}{0.1}=0.8,\qquad Pe=\frac{F}{D}=0.5<2$$"),
    s("Discretised equation with CDS for the interior nodes i = 2 to 5.", r"$$[C_{AP}]T_i=[C_{AE}]T_{i+1}+[C_{AW}]T_{i-1}+S_u$$"),
    s("Table: calculation of coefficients.", r"$$\begin{array}{c|c|c|c}C_{AW}=D_w+\frac{F_w}{2}&C_{AE}=D_e-\frac{F_e}{2}&C_{AP}=C_{AW}+C_{AE}&S_u=S\Delta x\\\hline 0.8+0.2=1.0&0.8-0.2=0.6&1.6&40\times0.1=4\end{array}$$"),
    s("Algebraic equation for the interior nodes.", r"$$-T_{i-1}+1.6T_i-0.6T_{i+1}=4$$"),
    s("Step IV: Discretise the boundary conditions. Node 1 is fixed. Node 6 is insulated: apply the balance on the half control volume (convective flux through the west face is F times the mean of T5 and T6, diffusive flux through the insulated end is 0).", r"$$T_1=200$$"),
    s("Node 6 balance over dx/2: F T6 - F (T5+T6)/2 = -D (T6 - T5) + S dx/2.", r"$$-\left(D+\frac{F}{2}\right)T_5+\left(D+\frac{F}{2}\right)T_6=\frac{S\Delta x}{2}\ \Rightarrow\ -T_5+T_6=2$$"),
] + stepsV + [
    s("Table of results (exact solution of the printed equations).", table(xs, T, "T", r"^{\circ}\mathrm{C}", 2, fmt2)),
]
cb = [
    {"name": "F = rho u", "py": "1.0*0.4", "expect": r["F"], "tol": 0.0005},
    {"name": "D = Gamma/dx", "py": "0.08/(0.5/5)", "expect": r["D"], "tol": 0.0005},
    {"name": "C_AW = D + F/2", "py": "0.8+0.4/2", "expect": r["CAW"], "tol": 0.0005},
    {"name": "C_AE = D - F/2", "py": "0.8-0.4/2", "expect": r["CAE"], "tol": 0.0005},
    {"name": "S_u = S dx", "py": "40*0.1", "expect": r["Su"], "tol": 0.0005},
    {"name": "node 6 right side = S dx/2", "py": "40*0.1/2", "expect": 2, "tol": 0.0005},
    {"name": "eliminated last row: 1.0 T6 = 2.3056*2 + 226.944", "py": "2.3056*2+226.944", "expect": r["T"][5], "tol": 0.002},
    {"name": "node 4 exact (sir's slide prints 224.55, a typo)", "py": "(218.24+1.176*229.555)/2.176", "expect": r["T"][3], "tol": 0.002},
] + chk
sols["m26b-2a"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-4b", "note": "same CDS method as April Q4(b), now with a heat source and an insulated end; a3-01 is the same layout with other data"},
    "solution": {
        "asks": "Air flows over a thin-film plate of length 0.5 m at 0.4 m/s with inlet temperature 200 C, insulated far end and 40 W/m^3 heat generation. Find the steady temperature distribution by FVM with CDS and 5 equal control volumes (10 marks, sir's solved problem, slides 54 to 64).",
        "terms": [
            {"t": "Insulated end", "d": "dT/dx = 0, so no diffusive flux crosses that boundary."},
            {"t": "Half control volume", "d": "A boundary node has only half a cell (dx/2) inside the domain."},
            {"t": "S_u = S dx", "d": "The heat generated inside one full control volume."},
        ],
        "given": [r"$L=0.5\ \mathrm{m},\ u=0.4\ \mathrm{m/s}$", r"$T(0)=200\ ^{\circ}\mathrm{C},\ dT/dx|_{L}=0$", r"$S=40\ \mathrm{W/m^3}$", r"$\rho=1.0,\ \Gamma=0.08\ \mathrm{kg/ms}$"],
        "find": ["T at 6 nodes (5 control volumes)"],
        "formulas": [
            {"name": "CDS coefficients with source", "latex": r"$$C_{AW}=D_w+\frac{F_w}{2},\ C_{AE}=D_e-\frac{F_e}{2},\ C_{AP}=C_{AW}+C_{AE},\ S_u=S\Delta x$$", "where": "F = rho u, D = Gamma/dx, S = source per unit volume"},
            {"name": "Insulated end node", "latex": r"$$-\left(D+\frac{F}{2}\right)T_{N-1}+\left(D+\frac{F}{2}\right)T_N=\frac{S\Delta x}{2}$$", "where": "half control volume at the last node"},
        ],
        "why": "The FVM balance over each control volume is: convection out minus convection in equals diffusion in minus diffusion out plus the heat generated. CDS gives the face values; the insulated end removes the diffusive flux and keeps only half the heat generation (half cell).",
        "steps": steps,
        "answer": r"$T_1,\dots,T_6=200,\ 208.96,\ 217.24,\ 224.36,\ 229.56,\ 231.56\ ^{\circ}\mathrm{C}$ (exact; sir's slide prints 224.55 for $T_4$, a typo, the exact value is 224.355).",
        "checklist": [
            "Steps I and II with the insulated condition",
            "F = 0.4, D = 0.8, Pe = 0.5 < 2",
            "dx = 0.1 m, 6 nodes",
            "Table: 1.0, 0.6, 1.6, 4 and the interior equation",
            "Node 1: T1 = 200; node 6: -T5 + T6 = 2",
            "Matrix and forward elimination, backward substitution",
            "Final temperature table",
        ],
        "assumptions": [
            "5 control volumes are read as 5 divisions, 6 nodes, dx = 0.1 m (sir's slides).",
            "Sir's slide 64 prints T4 = 224.55; the exact solution of his own equations is 224.355 (his slide 103 also uses 224.3552 for the T3 line). All other nodes agree to 0.01.",
            "Source S is constant and the half-cell at node 6 gets S dx/2.",
        ],
        "explain": [
            "Interior rows say: 1.6 times the node equals 0.6 of the downstream plus 1.0 of the upstream neighbour plus the heat made in the cell (4).",
            "The last node is insulated, so the only things in its half cell are the flow coming in from node 5 and the heat made in half a cell; the equation is -T5 + T6 = 2.",
            "The temperature rises along the plate because heat is generated and the air carries it forward.",
        ],
        "examTip": "Write Pe = 0.5 < 2 so CDS is justified, then keep the order Step I to Step V. Slip: using S dx at the insulated node instead of S dx/2.",
        "figureHint": "Plate of 0.5 m with 6 nodes 0.1 m apart, flow arrow, T = 200 at the left, 'insulated' at the right; half control volumes shaded at nodes 1 and 6.",
    },
    "check": cb,
}

# ---------------------------------------------------------------- m26b-2b UDS heated inlet
r = REF["m26b-2b"]
A = [[Fr("0.2"), Fr("-0.2"), 0, 0, 0, 0], [Fr("-0.3"), Fr("0.5"), Fr("-0.2"), 0, 0, 0], [0, Fr("-0.3"), Fr("0.5"), Fr("-0.2"), 0, 0],
     [0, 0, Fr("-0.3"), Fr("0.5"), Fr("-0.2"), 0], [0, 0, 0, Fr("-0.3"), Fr("0.5"), Fr("-0.2")], [0, 0, 0, 0, 0, 1]]
b = [200, 0, 0, 0, 0, 30]
stepsV, T, chk = solve_system(A, b, "T", r["T"], 0.002, "m26b-2b", fmt=fmt1, rtol=0.05)
steps = [
    s("Step I: Governing equation (no source).", r"$$\frac{d}{dx}\left(\rho uT\right)=\frac{d}{dx}\left(\Gamma\frac{dT}{dx}\right)$$"),
    s("Step II: Boundary conditions. A heat flux of 200 W/m^2 enters at x = 0 and the far end is fixed at 30 C.", r"$$-\Gamma\frac{dT}{dx}\Big|_{x=0}=q=200\ \mathrm{W/m^2},\qquad T\big|_{x=0.5}=30\ ^{\circ}\mathrm{C}$$"),
    s("Step III: Discretise the domain. 5 equal control volumes give 6 nodes, dx = 0.5/5 = 0.1 m.", r"$$\Delta x=0.1\ \mathrm{m}$$"),
    s("Convection and diffusion strengths. Flow is in +x, so the UDS table for F > 0 is used.", r"$$F=\rho u=1\times0.1=0.1,\qquad D=\frac{\Gamma}{\Delta x}=\frac{0.02}{0.1}=0.2,\qquad Pe=\frac{F}{D}=0.5$$"),
    s("Table: calculation of coefficients for interior nodes (UDS, F > 0).", r"$$\begin{array}{c|c|c|c}C_{AW}=D_w+F_w&C_{AE}=D_e&C_{AP}=D_e+F_e+D_w&S_u\\\hline 0.2+0.1=0.3&0.2&0.2+0.1+0.2=0.5&0\end{array}$$"),
    s("Algebraic equation for i = 2 to 5.", r"$$-0.3T_{i-1}+0.5T_i-0.2T_{i+1}=0$$"),
    s("Step IV: Discretise the boundary conditions. Node 1 (inlet half CV, flux in): with UDS the convective terms cancel (phi_e = phi_w = T1), leaving only the diffusive flux plus the supplied heat flux.", r"$$D\,(T_1-T_2)=q\ \Rightarrow\ 0.2T_1-0.2T_2=200$$"),
    s("Node 6 is a fixed value.", r"$$T_6=30$$"),
] + stepsV + [
    s("Table of results.", table([Fr(1, 10) * i for i in range(6)], T, "T", r"^{\circ}\mathrm{C}", 1, fmt1)),
]
cb = [
    {"name": "F = rho u", "py": "1*0.1", "expect": r["F"], "tol": 0.0005},
    {"name": "D = Gamma/dx", "py": "0.02/(0.5/5)", "expect": r["D"], "tol": 0.0005},
    {"name": "C_AW = D + F", "py": "0.2+0.1", "expect": r["CAW"], "tol": 0.0005},
    {"name": "C_AE = D", "py": "0.2", "expect": r["CAE"], "tol": 0.0005},
    {"name": "C_AP = 2D + F", "py": "2*0.2+0.1", "expect": 0.5, "tol": 0.0005},
    {"name": "node 1 flux row right side = q", "py": "0.2*13217.5-0.2*12217.5", "expect": 200, "tol": 0.01},
    {"name": "last eliminated row: 0.00032 T5 - 0.00032 T6 = 1.62 gives T5", "py": "30+1.62/0.00032", "expect": r["T"][4], "tol": 0.01},
] + chk
sols["m26b-2b"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-4c", "note": "same UDS method as April Q4(c); here the inlet carries a heat flux (flux boundary row); a3-02 is the same layout with 4 CVs"},
    "solution": {
        "asks": "Air flows over a plate 0.5 m long at 0.1 m/s, heated at x = 0 with 200 W/m^2 and held at 30 C at x = 0.5 m. Find the steady temperature by FVM with UDS and 5 CVs (10 marks, sir's solved problem, slides 65 to 75).",
        "terms": [
            {"t": "Flux boundary at the inlet", "d": "A given heat flux enters the half control volume at node 1; the convective terms cancel with UDS."},
            {"t": "False diffusion", "d": "Extra smearing that first-order upwind adds to the solution."},
        ],
        "given": [r"$L=0.5\ \mathrm{m},\ u=0.1\ \mathrm{m/s}$", r"$q=200\ \mathrm{W/m^2}$ at $x=0$, $T(0.5)=30\ ^{\circ}\mathrm{C}$", r"$\rho=1.0,\ \Gamma=0.02$"],
        "find": ["T at 6 nodes (UDS, 5 CVs)"],
        "formulas": [
            {"name": "UDS coefficients, F > 0", "latex": r"$$C_{AW}=D_w+F_w,\ C_{AE}=D_e,\ C_{AP}=D_e+F_e+D_w$$", "where": "F = rho u, D = Gamma/dx"},
            {"name": "UDS flux row at the inlet node", "latex": r"$$D\,T_1-D\,T_2=q$$", "where": "q = heat flux entering at x = 0 (W/m^2)"},
        ],
        "why": "For flow in +x, UDS takes the face value from the upstream node. At the inlet half cell the convective flux entering through the boundary and leaving through the east face are both F T1, so they cancel and the balance is purely diffusive plus the applied heat flux.",
        "steps": steps,
        "answer": r"$T_1,\dots,T_6=13217.5,\ 12217.5,\ 10717.5,\ 8467.5,\ 5092.5,\ 30\ ^{\circ}\mathrm{C}$ (the same as sir's printed values).",
        "checklist": [
            "Steps I and II with the flux condition",
            "F = 0.1, D = 0.2, Pe = 0.5",
            "Table 0.3, 0.2, 0.5, 0 and interior equation",
            "Node 1 flux row 0.2 T1 - 0.2 T2 = 200 and node 6 T6 = 30",
            "Matrix and Gauss elimination",
            "Final temperatures",
        ],
        "assumptions": [
            "The very large temperatures are the paper's data (heat flux 200 W/m^2 against Gamma = 0.02); sir's printed answer is the same, so do not 'correct' them.",
            "5 control volumes are read as 5 divisions, 6 nodes (sir's slides); the inlet flux acts on the half cell at node 1.",
            "Sir's text prints the fixed temperature as 300 C in one place and 30 C in the figure; 30 C is used (as in the question).",
        ],
        "explain": [
            "A 200 W/m^2 flux pushed into a thin diffusive stream has to be carried by a steep gradient, which is why T1 is so high.",
            "The first row has no convection term because the incoming and outgoing convective terms cancel.",
            "The exact solution (slide 118) is higher: 22394.99 at x = 0. UDS is first order and adds false diffusion, so the numerical values lie well below it.",
        ],
        "examTip": "Do not forget that node 1 uses D (T1 - T2) = q and not the interior coefficients. Slip: putting F in the node 1 row.",
        "figureHint": "Plate of 0.5 m, 6 nodes, flow arrow, 'q = 200 W/m^2' arrow at the left end, 'T = 30 C' at the right end.",
    },
    "check": cb,
}

# ---------------------------------------------------------------- a3-01 CDS L=0.6
r = REF["a3-01"]
L = Fr(6, 10)
dx = L / 4
F = Fr("1.1") * Fr("0.4")
D = Fr("0.08") / dx
CAW = D + F / 2
CAE = D - F / 2
CAP = CAW + CAE
Su = 40 * dx
half = Su / 2
A = [[1, 0, 0, 0, 0], [-CAW, CAP, -CAE, 0, 0], [0, -CAW, CAP, -CAE, 0], [0, 0, -CAW, CAP, -CAE], [0, 0, 0, -CAW, CAW]]
b = [200, Su, Su, Su, half]
assert abs(float(F) - r["F"]) < 1e-9 and abs(float(D) - r["D"]) < 1e-4 and abs(float(CAW) - r["CAW"]) < 1e-4 and abs(float(CAE) - r["CAE"]) < 1e-4
stepsV, T, chk = solve_system(A, b, "T", r["T"], 0.002, "a3-01", fmt=fmt2, rtol=0.01)
x_an = [0, Fr(15, 100), Fr(30, 100), Fr(45, 100), Fr(60, 100)]


def an1(x):
    rho_u = 1.1 * 0.4
    return 200 + 40 / rho_u * x + (40 * 0.08 / rho_u ** 2) * (math.exp(-rho_u * 0.6 / 0.08) - math.exp(rho_u * (x - 0.6) / 0.08))


for i, x in enumerate(x_an):
    assert abs(an1(float(x)) - r["analytical"][i]) < 0.002, (i, an1(float(x)), r["analytical"][i])
an_rows = r"\\".join(f"{i + 1}&{dec(x_an[i], 4)}&{r['analytical'][i]:.2f}&{float(T[i]):.2f}" for i in range(5))
steps = [
    s("Step I: Governing equation (steady 1-D convection-diffusion with a heat source).", r"$$\frac{d}{dx}\left(\rho uT\right)=\frac{d}{dx}\left(\Gamma\frac{dT}{dx}\right)+S$$"),
    s("Step II: Boundary conditions.", r"$$T\big|_{x=0}=200\ ^{\circ}\mathrm{C},\qquad \frac{dT}{dx}\Big|_{x=0.6}=0,\qquad S=40\ \mathrm{W/m^3}$$"),
    s("Step III: Discretise the domain. 4 equal control volumes give N = 5 nodes, dx = 0.6/4 = 0.15 m.", r"$$\Delta x=\frac{0.6}{4}=0.15\ \mathrm{m}$$"),
    s("Strengths and the Peclet check (here rho = 1.1).", r"$$F=\rho u=1.1\times0.4=0.44,\quad D=\frac{\Gamma}{\Delta x}=\frac{0.08}{0.15}=0.5333,\quad Pe=\frac{F}{D}=0.825<2$$"),
    s("Table of coefficients (CDS).", r"$$\begin{array}{c|c|c|c}C_{AW}=D+\frac{F}{2}&C_{AE}=D-\frac{F}{2}&C_{AP}=C_{AW}+C_{AE}&S_u=S\Delta x\\\hline 0.7533&0.3133&1.0667&40\times0.15=6\end{array}$$"),
    s("Interior equation (i = 2 to 4).", r"$$-0.7533\,T_{i-1}+1.0667\,T_i-0.3133\,T_{i+1}=6$$"),
    s("Step IV: Discretise the boundary conditions. Node 1 fixed; node 5 is insulated, half cell: -(D+F/2) T4 + (D+F/2) T5 = S dx/2.", r"$$T_1=200,\qquad -0.7533\,T_4+0.7533\,T_5=\frac{40\times0.15}{2}=3$$"),
] + stepsV + [
    s("Compare with the analytical solution T(x) = T0 + (q_G/(rho u)) x + (q_G Gamma/(rho u)^2)[exp(-rho u L/Gamma) - exp(rho u (x-L)/Gamma)].",
      "$$\\begin{array}{c|c|c|c}\\text{node}&x\\ (\\mathrm m)&T_{analytical}&T_{FVM}\\\\\\hline " + an_rows + r"\end{array}$$"),
]
cb = [
    {"name": "dx = L/4", "py": "0.6/4", "expect": 0.15, "tol": 0.0001},
    {"name": "F = rho u", "py": "1.1*0.4", "expect": r["F"], "tol": 0.0005},
    {"name": "D = Gamma/dx", "py": "0.08/0.15", "expect": r["D"], "tol": 0.0005},
    {"name": "Pe = F/D", "py": "(1.1*0.4)/(0.08/0.15)", "expect": 0.825, "tol": 0.0005},
    {"name": "C_AW = D + F/2", "py": "0.08/0.15+1.1*0.4/2", "expect": r["CAW"], "tol": 0.0005},
    {"name": "C_AE = D - F/2", "py": "0.08/0.15-1.1*0.4/2", "expect": 0.3133, "tol": 0.0005},
    {"name": "S_u = S dx", "py": "40*0.15", "expect": 6, "tol": 0.0005},
    {"name": "analytical T at x = 0.6", "py": "200+40/(1.1*0.4)*0.6+(40*0.08/(1.1*0.4)**2)*(exp(-1.1*0.4*0.6/0.08)-exp(0))", "expect": r["analytical"][4], "tol": 0.002},
    {"name": "analytical T at x = 0.3", "py": "200+40/(1.1*0.4)*0.3+(40*0.08/(1.1*0.4)**2)*(exp(-1.1*0.4*0.6/0.08)-exp(1.1*0.4*(0.3-0.6)/0.08))", "expect": r["analytical"][2], "tol": 0.002},
] + chk
sols["a3-01"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "m26b-2a", "note": "same CDS layout as MST-2 Q2(a); here L = 0.6 m, rho = 1.1, 4 CVs, plus a comparison with the analytical solution"},
    "solution": {
        "asks": "Same as MST-2 Q2(a) but with L = 0.6 m, rho = 1.1 and 4 equal control volumes (5 nodes); then compare the FVM temperatures with the analytical solution.",
        "terms": [
            {"t": "Analytical solution", "d": "Closed-form T(x) used to judge the numerical result."},
            {"t": "CDS", "d": "Face value = mean of the two neighbouring nodes."},
        ],
        "given": [r"$L=0.6\ \mathrm{m},\ u=0.4\ \mathrm{m/s}$", r"$T(0)=200\ ^{\circ}\mathrm{C}$, insulated at $x=0.6$", r"$S=40\ \mathrm{W/m^3}$", r"$\rho=1.1,\ \Gamma=0.08$", "4 equal control volumes"],
        "find": ["T at 5 nodes and the comparison with the analytical T(x)"],
        "formulas": [
            {"name": "CDS coefficients with source", "latex": r"$$C_{AW}=D+\frac{F}{2},\ C_{AE}=D-\frac{F}{2},\ C_{AP}=C_{AW}+C_{AE},\ S_u=S\Delta x$$", "where": "F = rho u, D = Gamma/dx"},
            {"name": "Insulated end", "latex": r"$$-\left(D+\frac{F}{2}\right)T_{N-1}+\left(D+\frac{F}{2}\right)T_N=\frac{S\Delta x}{2}$$", "where": "half control volume"},
        ],
        "why": "Same balance as in MST-2 Q2(a). Only the numbers change: a different density changes F, and 4 CVs change dx and D. The analytical comparison shows how close the first FVM answer is.",
        "steps": steps,
        "answer": r"$T_1,\dots,T_5=200,\ 212.94,\ 224.91,\ 234.53,\ 238.51\ ^{\circ}\mathrm{C}$; analytical 200, 212.86, 224.71, 234.28, 238.63 (FVM within 0.25 C of it).",
        "checklist": [
            "dx = 0.15 m, 5 nodes",
            "F = 0.44, D = 0.5333, Pe = 0.825 < 2",
            "Coefficients 0.7533, 0.3133, 1.0667 and S_u = 6",
            "Insulated node row with S dx/2 = 3",
            "Matrix, elimination, back-substitution",
            "Comparison table with the analytical values",
        ],
        "assumptions": [
            "The printed Table-1 lists x = 0.0, 0.5, 1.0, 1.5, 2.0, which does not fit L = 0.6 m (copy-paste from another problem). The 5 nodes at x = 0, 0.15, 0.30, 0.45, 0.60 m are used instead.",
            "Coefficients are shown to 4 decimals; the elimination uses the exact fractions (D = 8/15, F = 11/25).",
        ],
        "explain": [
            "Pe is 0.825, below 2, so CDS is accepted and the answer lies close to the exact curve.",
            "Only 4 cells, so the numbers differ from the analytical ones by a few tenths of a degree.",
        ],
        "examTip": "State that the printed x values in Table-1 do not fit L = 0.6 m and use the correct ones. Slip: computing D with dx = 0.1 instead of 0.15.",
        "figureHint": "Plate of 0.6 m with 5 nodes at 0.15 m, half cells at both ends, flow arrow, T = 200 left, insulated right.",
    },
    "check": cb,
}

# ---------------------------------------------------------------- a3-02 UDS L=0.5 4 CVs
r = REF["a3-02"]
A = [[Fr("0.16"), Fr("-0.16"), 0, 0, 0], [Fr("-0.26"), Fr("0.42"), Fr("-0.16"), 0, 0], [0, Fr("-0.26"), Fr("0.42"), Fr("-0.16"), 0],
     [0, 0, Fr("-0.26"), Fr("0.42"), Fr("-0.16")], [0, 0, 0, 0, 1]]
b = [200, 0, 0, 0, 30]
stepsV, T, chk = solve_system(A, b, "T", r["T"], 0.06, "a3-02", fmt=fmt1, rtol=0.1)


def an2(x):
    return 30 + 200 / 0.1 * (math.exp(0.1 * 0.5 / 0.02) - math.exp(0.1 * x / 0.02))


x2 = [Fr(125, 1000) * i for i in range(5)]
for i, x in enumerate(x2):
    assert abs(an2(float(x)) - r["analytical"][i]) < 0.02, (i, an2(float(x)), r["analytical"][i])
an_rows = r"\\".join(f"{i + 1}&{dec(x2[i], 4)}&{r['analytical'][i]:.1f}&{float(T[i]):.1f}" for i in range(5))
gap = (r["analytical"][0] - r["T"][0]) / r["analytical"][0] * 100
assert 46 < gap < 48
steps = [
    s("Step I: Governing equation (no source).", r"$$\frac{d}{dx}\left(\rho uT\right)=\frac{d}{dx}\left(\Gamma\frac{dT}{dx}\right)$$"),
    s("Step II: Boundary conditions.", r"$$-\Gamma\frac{dT}{dx}\Big|_{x=0}=q=200\ \mathrm{W/m^2},\qquad T\big|_{x=0.5}=30\ ^{\circ}\mathrm{C}$$"),
    s("Step III: Discretise the domain. 4 equal control volumes give N = 5 nodes, dx = 0.5/4 = 0.125 m.", r"$$\Delta x=0.125\ \mathrm{m}$$"),
    s("Strengths (flow in +x, UDS).", r"$$F=\rho u=0.1,\qquad D=\frac{\Gamma}{\Delta x}=\frac{0.02}{0.125}=0.16,\qquad Pe=\frac{F}{D}=0.625$$"),
    s("Table of coefficients (UDS, F > 0).", r"$$\begin{array}{c|c|c|c}C_{AW}=D+F&C_{AE}=D&C_{AP}=2D+F&S_u\\\hline 0.26&0.16&0.42&0\end{array}$$"),
    s("Interior equation (i = 2 to 4).", r"$$-0.26\,T_{i-1}+0.42\,T_i-0.16\,T_{i+1}=0$$"),
    s("Step IV: Discretise the boundary conditions. Node 1 (inlet flux, convective terms cancel); node 5 fixed.", r"$$D\,(T_1-T_2)=q\ \Rightarrow\ 0.16T_1-0.16T_2=200,\qquad T_5=30$$"),
] + stepsV + [
    s("Compare with the analytical solution T(x) = T_L + (q0/(rho u))[exp(rho u L/Gamma) - exp(rho u x/Gamma)].",
      "$$\\begin{array}{c|c|c|c}\\text{node}&x\\ (\\mathrm m)&T_{analytical}&T_{UDS}\\\\\\hline " + an_rows + r"\end{array}$$"),
    s("Comment: at x = 0 the numerical value is about 46.5 per cent below the analytical one. UDS is first order (false diffusion), the flux boundary row is first order, and the grid is only 4 cells.")]
cb = [
    {"name": "dx = L/4", "py": "0.5/4", "expect": 0.125, "tol": 0.0001},
    {"name": "D = Gamma/dx", "py": "0.02/0.125", "expect": r["D"], "tol": 0.0005},
    {"name": "F = rho u", "py": "1*0.1", "expect": r["F"], "tol": 0.0005},
    {"name": "C_AW = D + F", "py": "0.02/0.125+0.1", "expect": r["CAW"], "tol": 0.0005},
    {"name": "C_AE = D", "py": "0.02/0.125", "expect": r["CAE"], "tol": 0.0005},
    {"name": "analytical T(0)", "py": "30+200/0.1*(exp(0.1*0.5/0.02)-1)", "expect": r["analytical"][0], "tol": 0.02},
    {"name": "analytical T(0.25)", "py": "30+200/0.1*(exp(0.1*0.5/0.02)-exp(0.1*0.25/0.02))", "expect": r["analytical"][2], "tol": 0.02},
    {"name": "gap at x = 0 in per cent", "py": "(22394.99-11975.8)/22394.99*100", "expect": 46.5, "tol": 1.0},
] + chk
sols["a3-02"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": {"type": "concept", "of": "m26b-2b", "note": "same UDS heated-inlet layout as MST-2 Q2(b) with 4 CVs, plus the analytical comparison"},
    "solution": {
        "asks": "Same as MST-2 Q2(b) with 4 equal control volumes (5 nodes); then compare the UDS numerical solution with the analytical solution.",
        "terms": [
            {"t": "False diffusion", "d": "The smearing error that first-order upwind adds."},
            {"t": "Flux boundary", "d": "Given heat flux at x = 0; written as D(T1 - T2) = q."},
        ],
        "given": [r"$L=0.5\ \mathrm{m},\ u=0.1\ \mathrm{m/s}$", r"$q=200\ \mathrm{W/m^2}$ at $x=0$, $T(0.5)=30\ ^{\circ}\mathrm{C}$", r"$\rho=1.0,\ \Gamma=0.02$", "4 equal control volumes"],
        "find": ["T at 5 nodes and the comparison with the analytical T(x)"],
        "formulas": [
            {"name": "UDS coefficients, F > 0", "latex": r"$$C_{AW}=D+F,\ C_{AE}=D,\ C_{AP}=2D+F$$", "where": "F = rho u, D = Gamma/dx"},
            {"name": "Inlet flux row", "latex": r"$$D\,(T_1-T_2)=q$$", "where": "q = 200 W/m^2"},
        ],
        "why": "Same method as MST-2 Q2(b). UDS is only first-order accurate, and the boundary flux row is also first order, so a coarse grid gives a numerical solution that is far from the exact one when Gamma is tiny.",
        "steps": steps,
        "answer": r"$T_1,\dots,T_5=11975.8,\ 10725.8,\ 8694.6,\ 5393.8,\ 30\ ^{\circ}\mathrm{C}$; analytical 22395.0, 20658.5, 17414.3, 11353.4, 30. The numerical value at $x=0$ is about 46.5 per cent below the analytical one.",
        "checklist": [
            "dx = 0.125, 5 nodes",
            "F = 0.1, D = 0.16, coefficients 0.26, 0.16, 0.42",
            "Node 1 flux row and node 5 fixed value",
            "Matrix and Gauss elimination",
            "Comparison table and one line on the 47 per cent gap",
        ],
        "assumptions": [
            "UDS with F > 0 is used (flow in +x).",
            "The large gap is a property of first-order UDS and the first-order flux boundary on a 4-cell grid; the numbers are correct and are not 'fixed'. Sir's own 5-CV MST answer (13217.5 against 22395) shows the same gap.",
        ],
        "explain": [
            "Upwind is safe (all coefficients positive) but smears the solution; this is the price of first order.",
            "With a very small Gamma the analytical solution has a thin boundary layer at the inlet that 4 cells cannot resolve.",
        ],
        "examTip": "Write the comparison table and one line: 'UDS is first order and adds false diffusion, so the numerical value is lower'. Slip: using the interior equation for node 1.",
        "figureHint": "Plate of 0.5 m with 5 nodes at 0.125 m, flow arrow, q = 200 W/m^2 at the left, T = 30 C at the right.",
    },
    "check": cb,
}

# ---------------------------------------------------------------- a3-03 QUICK
r = REF["a3-03"]
D3 = 0.025 / (0.2 / 4)
F3 = 1.0 * 0.05 * 1000
assert abs(D3 - r["D"]) < 1e-9 and abs(F3 - r["F_times_cp"]) < 1e-9
aW = D3 + 0.75 * F3 + 0.125 * F3
aE = D3 - 0.375 * F3
aWW = -0.125 * F3
aP = aW + aE + aWW
assert (aW, aE, aWW, aP) == (r["aW"], r["aE"], r["aWW"], r["aP"]), (aW, aE, aWW, aP)
ratio = (abs(aW) + abs(aE) + abs(aWW)) / aP
sols["a3-03"] = {
    "topic": "u4-t2", "kind": "numerical",
    "repeat": {"type": "extension", "of": None, "note": "QUICK is not in sir's notes and not in the April 2025 paper; assignment only. Give the formulas and the coefficient table, and state that this problem is degenerate."},
    "solution": {
        "asks": "Set up the FVM equations with the QUICK scheme for a plate of 0.2 m with 4 CVs, inlet heat flux 500 W/m^2, T = 320 K at the outlet, rho = 1, cp = 1000, k = 0.025, u = 0.05 m/s; compare with the analytical solution. Not in sir's notes.",
        "terms": [
            {"t": "QUICK", "d": "Quadratic Upstream Interpolation for Convective Kinematics: the face value uses a parabola through two upstream nodes and one downstream node."},
            {"t": "Cell Peclet number", "d": "F/D with F = rho u cp and D = k/dx."},
            {"t": "Not in sir's notes", "d": "The 119-slide deck covers only CDS and UDS; the QUICK formulas below are from the textbook (Versteeg and Malalasekera, section 5.9)."},
        ],
        "given": [r"$L=0.2\ \mathrm{m},\ u=0.05\ \mathrm{m/s}$", r"$q=500\ \mathrm{W/m^2}$ at $x=0$, $T(0.2)=320\ \mathrm{K}$", r"$\rho=1.0,\ c_p=1000,\ k=0.025$", "4 equal control volumes, dx = 0.05 m"],
        "find": ["QUICK face formulas and coefficient table; assess the result"],
        "formulas": [
            {"name": "QUICK face values (flow in +x)", "latex": r"$$\phi_e=\tfrac68\phi_P+\tfrac38\phi_E-\tfrac18\phi_W,\qquad \phi_w=\tfrac68\phi_W+\tfrac38\phi_P-\tfrac18\phi_{WW}$$", "where": "WW = the node west of W"},
            {"name": "QUICK coefficients", "latex": r"$$a_W=D_w+\tfrac68F_w+\tfrac18F_e,\quad a_E=D_e-\tfrac38F_e,\quad a_{WW}=-\tfrac18F_w,\quad a_P=a_W+a_E+a_{WW}+(F_e-F_w)$$", "where": "F = rho u cp (energy form), D = k/dx"},
        ],
        "why": "QUICK fits a parabola through two upstream nodes and one downstream node to get the face value. This raises the accuracy (third order on the face value) but it can create negative coefficients, so the scheme is conditionally bounded.",
        "steps": [
            s("Step I: Governing equation, energy form (multiply the temperature equation by cp).", r"$$\frac{d}{dx}\left(\rho u c_pT\right)=\frac{d}{dx}\left(k\frac{dT}{dx}\right)$$"),
            s("Step II: Boundary conditions.", r"$$-k\frac{dT}{dx}\Big|_{x=0}=500\ \mathrm{W/m^2},\qquad T\big|_{x=0.2}=320\ \mathrm{K}$$"),
            s("Step III: Discretise the domain: 4 CVs give 5 nodes, dx = 0.2/4 = 0.05 m. Strengths:", r"$$F=\rho uc_p=1.0\times0.05\times1000=50,\qquad D=\frac{k}{\Delta x}=\frac{0.025}{0.05}=0.5,\qquad Pe_{cell}=\frac{F}{D}=100$$"),
            s("QUICK face values for flow in +x (extension, textbook formulas):", r"$$\phi_e=\tfrac68\phi_P+\tfrac38\phi_E-\tfrac18\phi_W,\qquad \phi_w=\tfrac68\phi_W+\tfrac38\phi_P-\tfrac18\phi_{WW}$$"),
            s("Substitute in F_e phi_e - F_w phi_w = D_e (phi_E - phi_P) - D_w (phi_P - phi_W) and collect. With F_e = F_w = F and D_e = D_w = D:", r"$$a_W=D+\tfrac68F+\tfrac18F,\ \ a_E=D-\tfrac38F,\ \ a_{WW}=-\tfrac18F,\ \ a_P=a_W+a_E+a_{WW}$$"),
            s("Table of coefficients with the numbers.", r"$$\begin{array}{c|c|c|c}a_W&a_E&a_{WW}&a_P\\\hline 0.5+37.5+6.25=44.25&0.5-18.75=-18.25&-6.25&44.25-18.25-6.25=19.75\end{array}$$"),
            s("Equation for the nodes with two upstream neighbours (i = 3, 4):", r"$$19.75\,T_i=44.25\,T_{i-1}-18.25\,T_{i+1}-6.25\,T_{i-2}$$"),
            s("Boundary treatment (assumption): next to the inlet there is no node WW, so take phi_WW = 2 phi_W - phi_P, which turns that face into central differencing; node 1 uses the flux row D(T1 - T2) = q; node 5 is T5 = 320."),
            s("Assessment: a_E = -18.25 is negative, so the Scarborough sum |a_nb| / a_P is far above 1.", r"$$\frac{\sum|a_{nb}|}{a_P}=\frac{44.25+18.25+6.25}{19.75}=3.48>1$$"),
            s("Conclusion: the cell Peclet number is 100, so the QUICK coefficients are unbounded and the temperature table from this set-up would oscillate and not be physical. The analytical solution contains exp(rho u L/Gamma), about exp(400) for this data, so the comparison is not meaningful either. Report the face formulas, the coefficient table and this remark, as asked."),
        ],
        "answer": "QUICK coefficients: a_W = 44.25, a_E = -18.25, a_WW = -6.25, a_P = 19.75 (F = 50, D = 0.5, cell Pe = 100). The coefficients are negative or unbounded (sum |a_nb| / a_P = 3.48), so the full temperature solution is not physical and no table of temperatures is given.",
        "checklist": [
            "QUICK face formulas phi_e and phi_w with the 6/8, 3/8, 1/8 weights",
            "F = rho u cp = 50, D = k/dx = 0.5, cell Pe = 100",
            "Coefficients 44.25, -18.25, -6.25, 19.75",
            "Remark on the node next to the inlet (no WW node)",
            "Statement that the result is not physical, with the reason",
            "Label: not in sir's notes",
        ],
        "assumptions": [
            "QUICK is not in sir's notes or the April 2025 paper; the formulas are from the textbook (Versteeg and Malalasekera, section 5.9).",
            "The problem is degenerate: with cell Pe = 100 the analytical solution has exp(400). Only the set-up and coefficients are given.",
            "Node next to the inlet: phi_WW = 2 phi_W - phi_P (central differencing for that face) is one common choice; the paper does not say.",
            "The inlet flux row is taken as D(T1 - T2) = q (first-order treatment).",
        ],
        "explain": [
            "QUICK is a more accurate guess of the face value than the plain average or upwind; it leans upstream.",
            "But the weights 6/8, 3/8, -1/8 include a negative one, and at very high Pe that gives a negative a_E.",
            "That breaks the boundedness rule, so the answer wiggles. Here Pe is 100, far beyond what the scheme can handle on this grid.",
        ],
        "examTip": "Write the two face formulas, the coefficient table and one clear sentence that the result is not physical because the cell Peclet number is 100. Do not invent a temperature table. Slip: forgetting to multiply by cp (F = 0.05 instead of 50).",
        "figureHint": "W, P, E and WW nodes with faces w and e and the parabola through WW, W, P (or W, P, E).",
    },
    "check": [
        {"name": "F = rho u cp", "py": "1.0*0.05*1000", "expect": r["F_times_cp"], "tol": 0.001},
        {"name": "D = k/dx", "py": "0.025/(0.2/4)", "expect": r["D"], "tol": 0.0005},
        {"name": "cell Pe", "py": "(1.0*0.05*1000)/(0.025/(0.2/4))", "expect": r["cell_Pe"], "tol": 0.001},
        {"name": "a_W = D + 6/8 F + 1/8 F", "py": "0.5+6/8*50+1/8*50", "expect": r["aW"], "tol": 0.001},
        {"name": "a_E = D - 3/8 F", "py": "0.5-3/8*50", "expect": r["aE"], "tol": 0.001},
        {"name": "a_WW = -1/8 F", "py": "-1/8*50", "expect": r["aWW"], "tol": 0.001},
        {"name": "a_P = a_W + a_E + a_WW", "py": "44.25-18.25-6.25", "expect": r["aP"], "tol": 0.001},
        {"name": "sum|a_nb| / a_P", "py": "(44.25+18.25+6.25)/19.75", "expect": ratio, "tol": 0.005},
    ],
}

# ================================================================ TOPICS
FIG1 = ("<svg viewBox='0 0 540 230' role='img'><g stroke='currentColor' fill='none' stroke-width='2'>"
        "<line x1='20' y1='110' x2='160' y2='110' stroke-dasharray='3 3'/><line x1='200' y1='110' x2='340' y2='110' stroke-dasharray='3 3'/><line x1='380' y1='110' x2='520' y2='110' stroke-dasharray='3 3'/>"
        "<circle cx='90' cy='110' r='45' fill='var(--c3)' fill-opacity='0.35'/>"
        "<ellipse cx='290' cy='110' rx='65' ry='38' fill='var(--c3)' fill-opacity='0.35'/>"
        "<ellipse cx='480' cy='110' rx='60' ry='11' fill='var(--c3)' fill-opacity='0.35'/>"
        "</g><g fill='currentColor' font-size='13' font-family='sans-serif'>"
        "<circle cx='90' cy='110' r='4'/><circle cx='270' cy='110' r='4'/><circle cx='430' cy='110' r='4'/>"
        "<text x='84' y='132'>P</text><text x='264' y='132'>P</text><text x='424' y='132'>P</text>"
        "<text x='30' y='45'>Pe tends to 0</text><text x='30' y='62'>pure diffusion</text>"
        "<text x='215' y='45'>Pe about 1 to 2</text><text x='215' y='62'>mixed</text>"
        "<text x='390' y='45'>Pe tends to infinity</text><text x='390' y='62'>pure convection</text>"
        "<text x='30' y='195'>spreads equally</text><text x='30' y='212'>in all directions</text>"
        "<text x='215' y='195'>shifted downstream</text>"
        "<text x='390' y='195'>felt only downstream</text>"
        "<polygon points='360,40 380,40 370,34' fill='none'/>"
        "<text x='200' y='160'>flow u</text><line x1='240' y1='155' x2='300' y2='155' stroke='currentColor' stroke-width='2'/><polygon points='300,150 310,155 300,160'/>"
        "</g></svg>")
FIG2 = ("<svg viewBox='0 0 540 230' role='img'><g stroke='currentColor' fill='none' stroke-width='2'>"
        "<line x1='30' y1='100' x2='510' y2='100'/>"
        "<line x1='190' y1='70' x2='190' y2='130' stroke-dasharray='5 3'/><line x1='350' y1='70' x2='350' y2='130' stroke-dasharray='5 3'/>"
        "<circle cx='110' cy='100' r='6' fill='var(--c1)'/><circle cx='270' cy='100' r='6' fill='var(--c3)'/><circle cx='430' cy='100' r='6' fill='var(--c1)'/>"
        "<line x1='190' y1='150' x2='350' y2='150'/><line x1='190' y1='144' x2='190' y2='156'/><line x1='350' y1='144' x2='350' y2='156'/>"
        "</g><g fill='currentColor' font-size='13' font-family='sans-serif'>"
        "<text x='104' y='86'>W</text><text x='264' y='86'>P</text><text x='424' y='86'>E</text>"
        "<text x='183' y='62'>w</text><text x='343' y='62'>e</text>"
        "<text x='255' y='170'>dx</text>"
        "<text x='20' y='200'>CDS: phi_e = (phi_P + phi_E)/2,  phi_w = (phi_W + phi_P)/2</text>"
        "<text x='20' y='220'>UDS (F &gt; 0): phi_e = phi_P,  phi_w = phi_W</text>"
        "<text x='30' y='30'>flow u</text><line x1='80' y1='26' x2='160' y2='26' stroke='currentColor' stroke-width='2'/><polygon points='160,21 170,26 160,31'/>"
        "</g></svg>")
FIG3 = ("<svg viewBox='0 0 540 250' role='img'><g stroke='currentColor' fill='none' stroke-width='2'>"
        "<line x1='60' y1='20' x2='60' y2='220'/><line x1='60' y1='120' x2='500' y2='120'/>"
        "<line x1='60' y1='40' x2='460' y2='200' stroke='var(--c1)'/>"
        "<line x1='60' y1='40' x2='460' y2='40' stroke='var(--c3)'/>"
        "<line x1='260' y1='112' x2='260' y2='128' />"
        "</g><g fill='currentColor' font-size='13' font-family='sans-serif'>"
        "<text x='262' y='140'>Pe = 2</text><text x='455' y='138'>Pe</text>"
        "<text x='15' y='45'>+1</text><text x='15' y='125'>0</text><text x='12' y='205'>-1</text>"
        "<text x='70' y='15'>C_AE / D</text>"
        "<text x='330' y='60'>UDS: C_AE / D = 1</text><text x='340' y='180'>CDS: 1 - Pe/2</text>"
        "<text x='290' y='225'>CDS goes negative after Pe = 2</text>"
        "</g></svg>")


def mcq(id_, q, opts, ans, why):
    return {"id": id_, "marks": 1, "q": q, "options": opts, "answer": ans, "why": why}


t1 = {
    "id": "u4-t1", "unit": "u4", "order": 1,
    "title": "1-D steady convection-diffusion: F, D, Peclet number, CDS and UDS",
    "priority": "high",
    "intro": {
        "what": "Convection-diffusion is the transport of a quantity (temperature, concentration) that is both carried by a flow (convection) and spreads by itself (diffusion). The finite volume method turns it into one algebraic equation per node.",
        "why": "The 14-mark question of Unit IV includes a numerical (April 2025 is the only past end-sem I have): April 2025 Q4(b) CDS and Q4(c) UDS, MST-2 Q2(a) CDS with a source, Q2(b) UDS with a heated inlet, and assignment A3 Q1 and Q2.",
        "where": "Cooling air over electronics, pollutants in a river, any heat or species carried by a stream.",
        "learn": [
            "define F, D and the Peclet number",
            "write the CDS and UDS coefficients",
            "build and solve the 5-CV problem by Gauss elimination",
            "treat a source, an insulated end and a flux inlet",
        ],
    },
    "beginner": [
        {"h": "Two ways a quantity moves", "body": [
            "Drop ink in a slow river. The ink is carried downstream by the water (convection) and also slowly spreads sideways by itself (diffusion).",
            "The governing equation puts both together: the carried part rho u phi on the left, the spreading part Gamma dphi/dx on the right, and a source S if heat is generated.",
        ], "analogy": "Convection is a conveyor belt; diffusion is the crowd on the belt drifting apart.",
         "terms": [{"t": "convection", "d": "transport by the flow"}, {"t": "diffusion", "d": "spreading from high to low value"}, {"t": "source", "d": "something that creates the quantity inside the cell, for example heat generation"}]},
        {"h": "F, D and the Peclet number", "body": [
            "F = rho u says how strongly the flow carries phi across a face. D = Gamma/dx says how strongly diffusion spreads it across one cell.",
            "Their ratio Pe = F/D is the cell Peclet number. Small Pe: diffusion wins and the quantity spreads both ways. Large Pe: convection wins and the quantity travels only downstream (see figure u4-f1).",
        ], "analogy": "Pe is the strength of the wind divided by how fast the smell spreads in still air.",
         "terms": [{"t": "F", "d": "rho times u"}, {"t": "D", "d": "Gamma divided by dx"}, {"t": "Pe", "d": "F divided by D"}]},
        {"h": "The finite volume recipe (sir's five steps)", "body": [
            "Step I write the governing equation. Step II write the boundary conditions. Step III cut the domain into control volumes, N nodes, dx = L/(N-1), and write the discretised equation with a coefficient table (C_AW, C_AE, C_AP, S_u). Step IV write the boundary rows. Step V build the matrix and solve it by Gauss elimination.",
            "Integrating over one cell gives F_e phi_e - F_w phi_w = D_e (phi_E - phi_P) - D_w (phi_P - phi_W) + S dx. Only the face values phi_e and phi_w are unknown; the scheme decides how to find them from the nodes.",
        ], "analogy": "Like balancing a bank account for each cell: what flows in minus what flows out plus what is made inside must be zero.",
         "terms": [{"t": "control volume", "d": "the small cell around a node"}, {"t": "face", "d": "the cell boundary, w on the west and e on the east"}]},
        {"h": "Choosing the face value: CDS or UDS", "body": [
            "Central differencing (CDS) says the face value is the average of the two nodes: phi_e = (phi_P + phi_E)/2. It is accurate but needs Pe < 2 or a coefficient goes negative.",
            "Upwind differencing (UDS) says the face value is the node the flow comes from: phi_e = phi_P and phi_w = phi_W when F > 0. It works for any Pe but smears the answer (false diffusion, first order).",
            "Figure u4-f2 shows the cell with its nodes W, P, E and faces w and e.",
        ], "analogy": "CDS asks both neighbours. UDS asks only the neighbour upwind, because that is where the water came from.",
         "terms": [{"t": "CDS", "d": "central differencing scheme"}, {"t": "UDS", "d": "upwind differencing scheme"}, {"t": "false diffusion", "d": "artificial smearing from first-order upwind"}]},
        {"h": "Boundary nodes, sources and fluxes", "body": [
            "Nodes sit on the boundaries; a boundary node owns only half a cell (dx/2). A fixed-value end is just T = value. An insulated end with CDS gives -(D+F/2) T(N-1) + (D+F/2) T(N) = S dx/2 (source in the half cell only). This form assumes the face value at the end equals the end node, as in sir's solution.",
            "A heat flux q entering at the inlet of a UDS problem gives D (T1 - T2) = q: the convective terms cancel (with upwind both faces of the half cell carry T1, so F T1 - F T1 = 0).",
            "Gauss elimination: multiply the lower row by the pivot above and add the upper row times the size of the entry under the pivot (3 for an entry of -3); then substitute backwards.",
        ], "analogy": "The half cell at the edge is the half of a bread slice that is left after cutting at the edge.",
         "terms": [{"t": "half cell", "d": "the control volume of a boundary node, width dx/2"}, {"t": "insulated", "d": "no heat crosses, dT/dx = 0"}]},
    ],
    "figures": [
        {"id": "u4-f1", "kind": "svg", "svg": FIG1, "alt": "Three contour sketches of the influence of a source at P for small, medium and large Peclet number",
         "caption": "Influence of a constant source at P: pure diffusion (circle), mixed (egg shape shifted downstream), pure convection (only downstream). Own schematic after sir's April 2025 page 22.",
         "explain": ["Left: Pe tends to 0, the effect of P spreads equally in all directions.", "Middle: moderate Pe, the egg is shifted downstream.", "Right: Pe tends to infinity, the effect is felt only downstream.", "A transportive scheme must reproduce this; CDS does not for Pe > 2."], "source": "own schematic"},
        {"id": "u4-f2", "kind": "svg", "svg": FIG2, "alt": "Control volume with nodes W, P, E, faces w and e, and the CDS and UDS face values",
         "caption": "One control volume: nodes W, P, E, faces w and e, width dx. Face values for CDS and UDS. Own schematic.",
         "explain": ["The cell around P runs from face w to face e.", "CDS takes the mean of the two nodes beside each face.", "UDS (flow to the right) takes the node on the upstream side."], "source": "own schematic"},
    ],
    "definitions": {
        "dense": "Steady 1-D convection-diffusion is d(rho u phi)/dx = d(Gamma dphi/dx)/dx + S. Integrated over a control volume it gives F_e phi_e - F_w phi_w = D_e(phi_E - phi_P) - D_w(phi_P - phi_W) + S dx with F = rho u and D = Gamma/dx; the cell Peclet number is Pe = F/D.",
        "book": "Sir's slides 65 to 70: F is the advection strength and D the diffusion strength. CDS: C_AW = D_w + F_w/2, C_AE = D_e - F_e/2, C_AP = D_e + F_e/2 + D_w - F_w/2, valid for Pe <= 2. UDS (F > 0): C_AW = D_w + F_w, C_AE = D_e, C_AP = D_e + F_e + D_w.",
        "simple": "The flow carries the quantity along while diffusion spreads it out. Pe tells which one is stronger, and the scheme decides how to read the value on each cell face.",
        "real": "Hot air blown over a circuit board: the air carries heat along the board while heat also conducts through the air.",
    },
    "formulas": [
        {"id": "u4-t1-F1", "name": "F, D and Peclet number", "latex": r"$$F=\rho u,\qquad D=\frac{\Gamma}{\Delta x},\qquad Pe=\frac{F}{D}$$",
         "symbols": [{"sym": r"$\rho$", "meaning": "density", "unit": "kg/m^3"}, {"sym": "$u$", "meaning": "velocity", "unit": "m/s"}, {"sym": r"$\Gamma$", "meaning": "diffusion coefficient", "unit": "kg/ms"}, {"sym": r"$\Delta x$", "meaning": "cell width", "unit": "m"}],
         "when": "First line of every convection-diffusion numerical.", "conditions": "Uniform grid, constant properties.", "mistakes": ["Using the whole length instead of dx in D.", "Forgetting rho in F."]},
        {"id": "u4-t1-F2", "name": "CDS coefficients", "latex": r"$$C_{AW}=D_w+\frac{F_w}{2},\ \ C_{AE}=D_e-\frac{F_e}{2},\ \ C_{AP}=D_e+\frac{F_e}{2}+D_w-\frac{F_w}{2},\ \ S_u=S\Delta x$$",
         "symbols": [{"sym": "$C_{AW},C_{AE}$", "meaning": "neighbour coefficients", "unit": "-"}, {"sym": "$S_u$", "meaning": "source term of the cell", "unit": "same units as D times phi"}],
         "when": "Pe < 2.", "conditions": "Pe <= 2 so that C_AE is not negative.", "mistakes": ["Using it when Pe > 2.", "Swapping the signs of F/2 in C_AW and C_AE."]},
        {"id": "u4-t1-F3", "name": "UDS coefficients (F > 0)", "latex": r"$$C_{AW}=D_w+F_w,\ \ C_{AE}=D_e,\ \ C_{AP}=D_e+F_e+D_w,\ \ S_u=S\Delta x$$",
         "symbols": [{"sym": "$F$", "meaning": "convection strength, positive for flow in +x", "unit": "kg/m^2 s"}],
         "when": "Any Pe, flow in the +x direction.", "conditions": "For F < 0 use C_AW = D_w, C_AE = D_e - F_e, C_AP = D_e + D_w - F_w.", "mistakes": ["Using the CDS table by habit."]},
        {"id": "u4-t1-F4", "name": "Boundary rows", "latex": r"$$\text{CDS insulated end: }-\left(D+\tfrac F2\right)T_{N-1}+\left(D+\tfrac F2\right)T_N=\tfrac{S\Delta x}{2};\qquad \text{UDS flux inlet: }D(T_1-T_2)=q$$",
         "symbols": [{"sym": "$q$", "meaning": "heat flux entering at the inlet", "unit": "W/m^2"}],
         "when": "End nodes with an insulated or flux condition.", "conditions": "Half control volume at the boundary node; the insulated CDS row assumes the end face value equals the end node.", "mistakes": ["Using S dx instead of S dx/2 at the boundary."]},
    ],
    "examples": [
        {"id": "u4-t1-e1", "level": "easy", "question": "For rho = 1, u = 0.4 m/s, Gamma = 0.08 and dx = 0.1 m find F, D, Pe and the CDS coefficients.",
         "given": [{"sym": r"$\rho$", "val": "1", "unit": "kg/m^3"}, {"sym": "$u$", "val": "0.4", "unit": "m/s"}, {"sym": r"$\Gamma$", "val": "0.08", "unit": "kg/ms"}, {"sym": r"$\Delta x$", "val": "0.1", "unit": "m"}],
         "find": "F, D, Pe, C_AW, C_AE, C_AP", "formulaRef": "u4-t1-F2",
         "why": "The coefficients decide whether the equation is safe to use.",
         "steps": [s("Strengths.", r"$$F=\rho u=0.4,\qquad D=\frac{0.08}{0.1}=0.8,\qquad Pe=\frac{0.4}{0.8}=0.5<2$$"),
                   s("CDS coefficients.", r"$$C_{AW}=0.8+0.2=1.0,\quad C_{AE}=0.8-0.2=0.6,\quad C_{AP}=1.6$$")],
         "answer": {"text": "F = 0.4, D = 0.8, Pe = 0.5, C_AW = 1.0, C_AE = 0.6, C_AP = 1.6"},
         "interpret": "Pe is below 2, so the coefficient C_AE stays positive and CDS is acceptable (this is sir's MST-2 problem).",
         "check": [{"name": "F", "py": "1*0.4", "expect": 0.4, "tol": 0.0005}, {"name": "D", "py": "0.08/0.1", "expect": 0.8, "tol": 0.0005}, {"name": "C_AE", "py": "0.8-0.4/2", "expect": 0.6, "tol": 0.0005}, {"name": "C_AP", "py": "(0.8+0.4/2)+(0.8-0.4/2)", "expect": 1.6, "tol": 0.0005}]},
        {"id": "u4-t1-e2", "level": "exam", "question": "Own data: F = 2 and D = 0.5. Compare the CDS and UDS coefficients.",
         "given": [{"sym": "$F$", "val": "2", "unit": "-"}, {"sym": "$D$", "val": "0.5", "unit": "-"}],
         "find": "Pe, and C_AW, C_AE, C_AP for both schemes", "formulaRef": "u4-t1-F3",
         "why": "Shows why CDS fails at Pe above 2 and UDS does not.",
         "steps": [s("Peclet number.", r"$$Pe=\frac{2}{0.5}=4>2$$"),
                   s("CDS.", r"$$C_{AW}=0.5+1=1.5,\quad C_{AE}=0.5-1=-0.5,\quad C_{AP}=1.0$$"),
                   s("UDS (F > 0).", r"$$C_{AW}=0.5+2=2.5,\quad C_{AE}=0.5,\quad C_{AP}=0.5+2+0.5=3.0$$")],
         "answer": {"text": "Pe = 4. CDS: 1.5, -0.5, 1.0 (negative C_AE, not allowed). UDS: 2.5, 0.5, 3.0 (all positive)."},
         "interpret": "A negative neighbour coefficient breaks boundedness, so CDS is not used here; upwind is.",
         "check": [{"name": "Pe", "py": "2/0.5", "expect": 4.0, "tol": 0.0005}, {"name": "CDS C_AE", "py": "0.5-2/2", "expect": -0.5, "tol": 0.0005}, {"name": "UDS C_AW", "py": "0.5+2", "expect": 2.5, "tol": 0.0005}, {"name": "UDS C_AP", "py": "0.5+2+0.5", "expect": 3.0, "tol": 0.0005}]},
    ],
    "exam": {
        "two": {"format": "Define F and D and give Pe = F/D in two lines, with the CDS limit Pe < 2.", "keywords": ["F = rho u", "D = Gamma/dx", "Pe = F/D", "Pe < 2"], "drawing": "none"},
        "three": {"format": "Write the CDS or UDS coefficient table with the formula for each and say which scheme suits which Pe.", "keywords": ["C_AW", "C_AE", "C_AP", "upwind", "central"], "drawing": "Control volume figure u4-f2"},
        "seven": {"format": "Full numerical: Step I GDE, Step II BCs, Step III discretise (N, dx, F, D, Pe, coefficient table, interior equation), Step IV boundary rows, Step V matrix, forward elimination, backward substitution, final table.", "keywords": ["Pe", "coefficient table", "half control volume", "forward elimination", "backward substitution"], "drawing": "Domain with nodes and half control volumes (u4-f2)",
                  "structure": ["Step I governing equation", "Step II boundary conditions", "Step III N, dx, F, D, Pe, table, interior equation", "Step IV boundary equations", "Step V matrix, elimination, back-substitution, final values"]},
        "mistakes": ["Using CDS when Pe is above 2 without comment.", "Taking N = 5 nodes for 5 divisions (it is 6 nodes).", "Using S dx instead of S dx/2 at a boundary node.", "Wrong elimination multiplier: multiply the lower row by the pivot above, add the upper row times the size of the entry under the pivot (3 for -3).", "Forgetting rho in F when rho is not 1 (A3 Q1 has 1.1)."],
    },
    "recall": {
        "short": [
            {"id": "u4-t1-s1", "marks": 2, "q": "Define F, D and the Peclet number for 1-D convection-diffusion.", "a": "F = rho u (convection strength), D = Gamma/dx (diffusion strength), Pe = F/D."},
            {"id": "u4-t1-s2", "marks": 2, "q": "Write the CDS coefficients C_AW, C_AE, C_AP.", "a": "C_AW = D_w + F_w/2, C_AE = D_e - F_e/2, C_AP = D_e + F_e/2 + D_w - F_w/2."},
            {"id": "u4-t1-s3", "marks": 2, "q": "Write the UDS coefficients for F > 0.", "a": "C_AW = D_w + F_w, C_AE = D_e, C_AP = D_e + F_e + D_w."},
            {"id": "u4-t1-s4", "marks": 3, "q": "What is the boundary equation at an insulated end with CDS?", "a": "-(D + F/2) T(N-1) + (D + F/2) T(N) = S dx/2, from the half control volume."},
        ],
        "mcq": [
            mcq("u4-t1-m1", "The cell Peclet number is", ["rho u / Gamma times dx", "Gamma / (rho u dx)", "rho u dx / Gamma squared", "D / F"], 0,
                ["Correct: F/D = rho u / (Gamma/dx).", "This is D/F, the inverse.", "Gamma is not squared.", "D/F is the inverse of Pe."]),
            mcq("u4-t1-m2", "For CDS the coefficient C_AE stays positive when", ["Pe < 2", "Pe > 2", "Pe = 10", "F > D"], 0,
                ["Correct: C_AE = D - F/2 > 0 means F/D < 2.", "At Pe > 2, C_AE is negative.", "At Pe = 10, C_AE is negative.", "F > D alone does not decide: you need F > 2D to fail."]),
            mcq("u4-t1-m3", "In UDS with flow in +x the east face value is", ["phi_P", "phi_E", "(phi_P + phi_E)/2", "phi_W"], 0,
                ["Correct: the upstream node of the east face is P.", "E is downstream.", "That is CDS.", "W is upstream of the west face, not the east face."]),
            mcq("u4-t1-m4", "A boundary node of an FVM grid has a control volume of width", ["dx/2", "dx", "2 dx", "zero"], 0,
                ["Correct: half cell.", "A full cell is for interior nodes.", "Twice as wide is wrong.", "It has half a cell, not zero."]),
        ],
    },
    "summary": {
        "takeaways": [
            "F = rho u, D = Gamma/dx, Pe = F/D; check Pe < 2 before using CDS.",
            "CDS: C_AW = D + F/2, C_AE = D - F/2, C_AP = C_AW + C_AE; UDS (F > 0): C_AW = D + F, C_AE = D, C_AP = 2D + F.",
            "N divisions give N + 1 nodes; boundary nodes are half cells.",
            "Boundary rows: fixed value T = T0; insulated end with CDS: -(D+F/2)T(N-1) + (D+F/2)T(N) = S dx/2; flux inlet with UDS: D(T1 - T2) = q.",
            "Solve by Gauss elimination: lower row times the pivot above plus the upper row times the size of the entry under the pivot (3 for -3), then back-substitute.",
        ],
        "formulas": ["u4-t1-F1", "u4-t1-F2", "u4-t1-F3", "u4-t1-F4"],
        "mustDraw": ["u4-f1", "u4-f2"],
        "oneMinute": "Convection-diffusion: F = rho u, D = Gamma/dx, Pe = F/D. CDS: C_AW = D + F/2, C_AE = D - F/2, valid for Pe < 2. UDS for F > 0: C_AW = D + F, C_AE = D. Nodes on the boundaries, half cells at the ends, N divisions give N + 1 nodes. Five steps: GDE, BCs, discretise, boundary rows, solve by Gauss elimination.",
    },
    "pyqRefs": ["25-4b", "25-4c", "m26b-2a", "m26b-2b", "a3-01", "a3-02"],
}

t2 = {
    "id": "u4-t2", "unit": "u4", "order": 2,
    "title": "Properties of schemes: conservativeness, boundedness, transportiveness; assessment of CDS; QUICK, hybrid, power-law",
    "priority": "high",
    "intro": {
        "what": "Three tests that a convection-diffusion scheme must pass: conservativeness (fluxes match at shared faces), boundedness (no values outside the boundary values; Scarborough criterion) and transportiveness (respects the flow direction).",
        "why": "April 2025 Q4(a) asks for the assessment of CDS on these three properties (7 marks). Assignment A3 adds QUICK, which is not in sir's notes.",
        "where": "Choosing a scheme in any CFD code.",
        "learn": [
            "state each property with sir's criterion",
            "assess CDS and say where it fails (Pe > 2)",
            "compare CDS and UDS",
            "name QUICK, hybrid and power-law in one line each",
        ],
    },
    "beginner": [
        {"h": "Conservativeness: no flux lost at a face", "body": [
            "Two neighbouring cells share a face. The flux that leaves one cell through that face must be exactly the flux that enters the other. If each cell used a different face value, the total would not balance.",
            "Using one face value for both neighbours (as CDS and UDS do) keeps the scheme conservative.",
        ], "analogy": "Money paid from one account must arrive in the other account for the bank to balance.", "terms": [{"t": "consistent flux", "d": "same face value used on both sides of the face"}]},
        {"h": "Boundedness: the answer stays between its ends", "body": [
            "Without a source, the interior values must lie between the boundary values. Scarborough criterion: sum of |neighbour coefficients| divided by |a_P| is at most 1 at every node and below 1 at one node at least. This means the matrix is diagonally dominant.",
            "CDS coefficients: C_AW = D + F/2, C_AE = D - F/2. For Pe < 2 both are positive and C_AP = C_AW + C_AE, so the ratio is exactly 1: bounded. For Pe > 2, C_AE is negative and the ratio is Pe/2 > 1: not bounded, wiggles appear (see figure u4-f3).",
        ], "analogy": "A room between a hot wall and a cold wall must not be hotter than the hot wall.", "terms": [{"t": "diagonal dominance", "d": "the diagonal entry is at least the sum of the other entries in its row"}, {"t": "Scarborough criterion", "d": "sum|a_nb|/|a_P| <= 1 everywhere and < 1 somewhere"}]},
        {"h": "Transportiveness: the scheme must know the flow direction", "body": [
            "Put a constant source at P. For pure diffusion (Pe tends to 0) it is felt in all directions. For pure convection (Pe tends to infinity) it is felt only downstream (figure u4-f1).",
            "CDS uses the two neighbours equally, so it does not recognise the flow direction or the strength of convection against diffusion. It is not transportive for Pe > 2. UDS uses the upstream node only and is transportive.",
        ], "analogy": "Smoke from a chimney in strong wind: it goes with the wind, not against it.", "terms": [{"t": "transportive", "d": "reflects the flow direction according to Pe"}]},
        {"h": "Assessment table of the schemes", "body": [
            "CDS: conservative, bounded only for Pe < 2, transportive only for Pe < 2; second-order accurate on a smooth solution. UDS: conservative, bounded for any Pe (all coefficients positive), transportive; first order, with false diffusion.",
            "This is the textbook picture (Versteeg and Malalasekera). In sir's slides, CDS is limited to Pe <= 2 and UDS is the scheme used above 2.",
        ], "analogy": "CDS is accurate but fragile; UDS is safe but blurry.", "terms": [{"t": "false diffusion", "d": "numerical smearing from first-order upwind"}]},
        {"h": "QUICK, hybrid and power-law (not in sir's notes)", "body": [
            "Not in sir's notes: keep each to a line. QUICK: quadratic upstream interpolation, phi_e = 6/8 phi_P + 3/8 phi_E - 1/8 phi_W for F > 0; conservative and transportive, more accurate, but can be unbounded.",
            "Hybrid: use CDS for |Pe| < 2 and UDS (diffusion kept, convection upwinded) for |Pe| >= 2; bounded and first order at high Pe. Power-law: Patankar's fit of the exact 1-D solution, a_E/D_e = max[0, (1 - 0.1|Pe|)^5] + max[-Pe, 0].",
        ], "analogy": "Hybrid switches gear: central for slow, upwind for fast. Power-law follows the exact curve closely.", "terms": [{"t": "QUICK", "d": "quadratic upstream interpolation for convective kinematics"}, {"t": "hybrid", "d": "central for low Pe, upwind for high Pe"}, {"t": "power-law", "d": "polynomial fit of the exact solution"}]},
    ],
    "figures": [
        {"id": "u4-f3", "kind": "svg", "svg": FIG3, "alt": "Plot of C_AE over D against the Peclet number for CDS and UDS",
         "caption": "C_AE / D = 1 - Pe/2 for CDS (negative after Pe = 2) and C_AE / D = 1 for UDS (always positive). Own schematic.",
         "explain": ["The sloping line is CDS; it crosses zero at Pe = 2.", "Beyond Pe = 2 the coefficient is negative and the Scarborough criterion fails.", "The flat line is UDS: always positive."], "source": "own schematic"},
    ],
    "definitions": {
        "dense": "A convection-diffusion scheme is judged on conservativeness (the flux leaving a CV through a face equals the flux entering the neighbour through the same face), boundedness (the Scarborough criterion sum|a_nb|/|a_P| <= 1 at all nodes, < 1 at one node, diagonal dominance) and transportiveness (the scheme reflects the flow direction according to Pe = F/D).",
        "book": "Sir's April 2025 solution pages 21 and 22: conservativeness needs consistent flux expressions; boundedness follows the Scarborough criterion; CDS is not transportive at Pe > 2. QUICK, hybrid and power-law are textbook (Versteeg and Malalasekera chapter 5), not in sir's slides.",
        "simple": "A good scheme loses no flux, makes no value higher than its ends and follows the wind.",
        "real": "Like a map of pollution: totals must add up, no spot may be cleaner than the clean source nor dirtier than the dirty one, and the plume must drift with the wind.",
    },
    "formulas": [
        {"id": "u4-t2-F1", "name": "Scarborough criterion", "latex": r"$$\frac{\sum|a_{nb}|}{|a_P|}\le1\ \text{at all nodes},\quad <1\ \text{at one node at least}$$",
         "symbols": [{"sym": "$a_{nb}$", "meaning": "neighbour coefficients", "unit": "-"}, {"sym": "$a_P$", "meaning": "central coefficient", "unit": "-"}],
         "when": "Boundedness test.", "conditions": "Sufficient condition for a convergent iterative method.", "mistakes": ["Writing only the <= 1 part."]},
        {"id": "u4-t2-F2", "name": "CDS neighbour ratio", "latex": r"$$\frac{C_{AW}+|C_{AE}|}{C_{AP}}=\begin{cases}1&Pe<2\\ Pe/2&Pe>2\end{cases}$$",
         "symbols": [{"sym": "$Pe$", "meaning": "cell Peclet number", "unit": "-"}],
         "when": "Show where CDS stops being bounded.", "conditions": "Uniform F, D and no source.", "mistakes": ["Forgetting that C_AP = C_AW + C_AE for constant F."]},
        {"id": "u4-t2-F3", "name": "QUICK face values (extension)", "latex": r"$$\phi_e=\tfrac68\phi_P+\tfrac38\phi_E-\tfrac18\phi_W\qquad(F>0)$$",
         "symbols": [{"sym": r"$\phi_W,\phi_P,\phi_E$", "meaning": "nodal values", "unit": "-"}],
         "when": "Assignment A3 Q3 (not in sir's notes).", "conditions": "Flow in +x; needs a node WW at the west face.", "mistakes": ["Wrong weights; they sum to 1."]},
    ],
    "examples": [
        {"id": "u4-t2-e1", "level": "easy", "question": "For F = 2 and D = 0.5 test the boundedness of CDS with the Scarborough ratio.",
         "given": [{"sym": "$F$", "val": "2", "unit": "-"}, {"sym": "$D$", "val": "0.5", "unit": "-"}],
         "find": "sum|a_nb| / a_P and the verdict", "formulaRef": "u4-t2-F2",
         "why": "A ratio above 1 means the scheme is not bounded.",
         "steps": [s("Coefficients.", r"$$C_{AW}=D+\frac F2=1.5,\quad C_{AE}=D-\frac F2=-0.5,\quad C_{AP}=1.0$$"),
                   s("Ratio.", r"$$\frac{1.5+0.5}{1.0}=2.0=\frac{Pe}{2},\quad Pe=4$$")],
         "answer": {"text": "Ratio = 2 > 1, so CDS is not bounded at Pe = 4 (use UDS)."},
         "interpret": "Matches sum|a_nb|/a_P = Pe/2 for Pe > 2.",
         "check": [{"name": "ratio", "py": "(0.5+2/2+abs(0.5-2/2))/((0.5+2/2)+(0.5-2/2))", "expect": 2.0, "tol": 0.0005}]},
    ],
    "exam": {
        "two": {"format": "State the Scarborough criterion in one line, or state why CDS fails for Pe > 2.", "keywords": ["Scarborough", "sum|a_nb|/|a_P| <= 1", "diagonally dominant", "Pe > 2"], "drawing": "none"},
        "three": {"format": "Define one property with its criterion and say whether CDS satisfies it.", "keywords": ["conservativeness", "boundedness", "transportiveness"], "drawing": "W, P, E figure or the Pe contour figure"},
        "seven": {"format": "Three headings (i) conservativeness with the shared-face condition and figure, (ii) boundedness with the Scarborough criterion, CDS coefficients, Pe < 2, (iii) transportiveness with Pe = F/D, pure diffusion and pure convection, CDS does not recognise flow direction at Pe > 2. Close with the verdict.", "keywords": ["conservativeness", "Scarborough criterion", "diagonal dominance", "Pe = F/D", "does not recognise the direction of flow"], "drawing": "Figures u4-f1 and the W P E control volume",
                  "structure": ["introduction line", "(i) conservativeness with figure", "(ii) boundedness with Scarborough and the CDS coefficients", "(iii) transportiveness with Pe and the contour figure", "verdict: use CDS only for Pe < 2"]},
        "mistakes": ["Writing only one inequality of the Scarborough criterion.", "Saying CDS is always bounded: it is only for Pe < 2.", "Mixing transportiveness with conservativeness.", "Writing QUICK facts as if they were in sir's notes."],
    },
    "recall": {
        "short": [
            {"id": "u4-t2-s1", "marks": 2, "q": "State the Scarborough criterion.", "a": "sum|a_nb| / |a_P| <= 1 at all nodes and < 1 at at least one node."},
            {"id": "u4-t2-s2", "marks": 2, "q": "What does conservativeness require?", "a": "The flux of phi leaving a control volume through a face equals the flux entering the adjacent CV through the same face (phi_w of one CV equals phi_e of the neighbour)."},
            {"id": "u4-t2-s3", "marks": 3, "q": "Why is CDS not transportive at high Peclet number?", "a": "It uses the two neighbours equally, so it does not recognise the flow direction or the strength of convection relative to diffusion; at Pe > 2 it fails."},
            {"id": "u4-t2-s4", "marks": 2, "q": "Name three schemes not in sir's notes and what each does.", "a": "QUICK (quadratic upstream interpolation), hybrid (central for low Pe, upwind for high Pe), power-law (fit of the exact 1-D solution)."},
        ],
        "mcq": [
            mcq("u4-t2-m1", "CDS is bounded only when", ["Pe < 2", "Pe > 2", "Pe = infinity", "F = 0 is impossible"], 0,
                ["Correct: C_AE = D - F/2 stays positive.", "Above 2, C_AE is negative.", "Pe infinity is pure convection, C_AE is negative.", "F = 0 is allowed (pure diffusion) and bounded, so the statement is not the condition."]),
            mcq("u4-t2-m2", "The scheme that is transportive but only first order is", ["UDS", "CDS", "None", "Both"], 0,
                ["Correct: UDS follows the flow direction, first order.", "CDS is not transportive at high Pe.", "UDS qualifies.", "CDS is second order, not first."]),
            mcq("u4-t2-m3", "If CDS neighbour coefficients are 1.5 and -0.5 with C_AP = 1.0, the ratio sum|a_nb|/a_P is", ["2", "1", "0.5", "3"], 0,
                ["Correct: (1.5 + 0.5)/1.0 = 2.", "A ratio of 1 needs C_AP = 2.0 (both coefficients positive); here C_AP = 1.0, so the ratio is 2.", "0.5 is not the sum.", "3 is not the sum."]),
            mcq("u4-t2-m4", "Conservativeness is satisfied when", ["the same face value is used for both neighbours", "all coefficients are negative", "Pe is zero", "the grid is fine"], 0,
                ["Correct: consistent flux at each shared face.", "Negative coefficients violate boundedness.", "Not a requirement.", "A fine grid does not fix inconsistent fluxes."]),
        ],
    },
    "summary": {
        "takeaways": [
            "Conservativeness: flux leaving one CV through a face equals the flux entering the neighbour through the same face; CDS and UDS are conservative.",
            "Boundedness: Scarborough criterion sum|a_nb|/|a_P| <= 1 everywhere and < 1 somewhere; diagonally dominant matrix.",
            "CDS is bounded and transportive only for Pe < 2; at Pe > 2, C_AE = D - F/2 is negative and the ratio is Pe/2.",
            "Transportiveness: Pe = F/D; pure diffusion spreads in all directions, pure convection only downstream; UDS respects this, CDS does not.",
            "QUICK, hybrid, power-law are not in sir's notes: QUICK is more accurate but can be unbounded, hybrid switches CDS to UDS at Pe = 2, power-law fits the exact solution.",
        ],
        "formulas": ["u4-t2-F1", "u4-t2-F2", "u4-t2-F3"],
        "mustDraw": ["u4-f1", "u4-f3"],
        "oneMinute": "Three tests for a scheme: conservative (same face flux both sides), bounded (Scarborough: sum|a_nb|/a_P <= 1, diagonal dominance) and transportive (follows flow, depends on Pe = F/D). CDS passes the first, the second only for Pe < 2, fails the third for Pe > 2. UDS passes all three but is first order. QUICK, hybrid, power-law: not in sir's notes.",
    },
    "pyqRefs": ["25-4a", "a3-03"],
}

# ================================================================ UNIT
unit = {
    "id": "u4", "no": 4, "title": "Finite volume method for convection-diffusion",
    "syllabus": "Central, upwind, hybrid, power-law, QUICK; conservativeness, boundedness, transportiveness",
    "blurb": "F, D and the Peclet number, CDS and UDS coefficient tables, Gauss elimination for 5-CV problems, and the three properties of a scheme.",
    "weight": "One of five end-semester questions: 14 of 70 marks (part (a) theory plus (b) OR (c) numerical, 7 marks each).",
    "topicOrder": ["u4-t1", "u4-t2"],
    "numericalTypes": [
        {"id": "N1", "name": "CDS convection-diffusion (with or without source)", "formula": r"$C_{AW}=D+\frac F2,\ C_{AE}=D-\frac F2,\ C_{AP}=C_{AW}+C_{AE}$",
         "asked": ["25-4b", "m26b-2a", "a3-01"], "how": "Find F, D, Pe (< 2), write the coefficient table, the interior equation, the boundary rows, then Gauss elimination."},
        {"id": "N2", "name": "UDS convection-diffusion (with or without flux inlet)", "formula": r"$C_{AW}=D+F,\ C_{AE}=D,\ C_{AP}=2D+F$",
         "asked": ["25-4c", "m26b-2b", "a3-02"], "how": "Same five steps with the UDS table; a flux inlet gives D(T1 - T2) = q."},
        {"id": "N3", "name": "QUICK set-up (extension)", "formula": r"$a_W=D+\tfrac68F+\tfrac18F,\ a_E=D-\tfrac38F,\ a_{WW}=-\tfrac18F$",
         "asked": ["a3-03"], "how": "Write the face formulas and the coefficient table; state that cell Pe = 100 makes the result unphysical."},
    ],
    "revision": {
        "formulas": [
            {"name": "F, D, Pe", "latex": r"$F=\rho u,\ D=\frac{\Gamma}{\Delta x},\ Pe=\frac FD$", "symbols": "rho density; u velocity; Gamma diffusion coefficient; dx cell width"},
            {"name": "CDS coefficients", "latex": r"$C_{AW}=D_w+\frac{F_w}{2},\ C_{AE}=D_e-\frac{F_e}{2},\ C_{AP}=C_{AW}+C_{AE}$", "symbols": "valid for Pe < 2"},
            {"name": "UDS coefficients (F > 0)", "latex": r"$C_{AW}=D_w+F_w,\ C_{AE}=D_e,\ C_{AP}=D_e+F_e+D_w$", "symbols": "any Pe, flow in +x"},
            {"name": "Scarborough criterion", "latex": r"$\frac{\sum|a_{nb}|}{|a_P|}\le1\ \text{at all nodes},\ <1\ \text{at one}$", "symbols": "a_nb neighbour coefficients; a_P central coefficient"},
        ],
        "definitions": [
            {"term": "Peclet number", "def": "Pe = F/D = rho u dx / Gamma, the ratio of convection to diffusion in a cell."},
            {"term": "Conservativeness", "def": "The flux leaving a CV through a face equals the flux entering the neighbour through the same face."},
            {"term": "Boundedness", "def": "Interior values stay between the boundary values without sources; Scarborough criterion."},
            {"term": "Transportiveness", "def": "The scheme respects the flow direction according to the Peclet number."},
        ],
        "mustDraw": [
            {"title": "Control volume with W, P, E and faces w, e", "hint": "show dx, face values for CDS and UDS"},
            {"title": "Influence contours of a source at P for Pe tends to 0 and infinity", "hint": "circle and long oval, flow u to the right"},
        ],
        "twoMarkers": [
            {"q": "Define the Peclet number.", "a": "Pe = F/D = rho u / (Gamma/dx)."},
            {"q": "Up to what Pe is CDS used?", "a": "Pe < 2, so that C_AE = D - F/2 stays positive."},
            {"q": "Write the Scarborough criterion.", "a": "sum|a_nb|/|a_P| <= 1 at all nodes and < 1 at at least one node."},
        ],
        "sevenMarkers": [
            {"title": "1-D convection-diffusion numerical (CDS or UDS)", "steps": ["Step I governing equation", "Step II boundary conditions", "Step III N, dx, F, D, Pe, coefficient table, interior equation", "Step IV boundary equations (half cells)", "Step V matrix, forward elimination, back-substitution, final table"], "keywords": ["Pe", "coefficient table", "forward elimination", "backward substitution"]},
            {"title": "Assessment of CDS", "steps": ["conservativeness: flux consistency", "boundedness: Scarborough criterion, diagonal dominance", "transportiveness: Pe = F/D, pure diffusion and pure convection", "verdict: only for Pe < 2"], "keywords": ["conservativeness", "Scarborough", "transportiveness", "Pe > 2"]},
        ],
        "checklist": [
            "Compute F, D and Pe first and state Pe < 2 for CDS",
            "N divisions give N + 1 nodes; dx = L/(N-1) with N nodes",
            "Boundary nodes are half cells; source at a boundary is S dx/2",
            "Elimination: lower row times the pivot above plus the upper row times the size of the entry under the pivot (3 for -3)",
            "Do not round the coefficients before the elimination",
        ],
    },
    "map": [
        {"h": "★★★ CDS and UDS numericals with 5 CVs: every paper and assignment", "sub": ["April 2025 Q4(b) CDS, Q4(c) UDS; MST-2 Q2(a) CDS with source, Q2(b) UDS with flux inlet; A3 Q1, Q2", "F = 2, D = 2: 1, 0.9917, 0.9669, 0.8926, 0.6694, 0 (CDS); 1, 0.9677, 0.9032, 0.7742, 0.5161, 0 (UDS)"]},
        {"h": "★★ Theory: assessment of CDS (conservativeness, boundedness, transportiveness)", "sub": ["April 2025 Q4(a); write Scarborough criterion and Pe > 2"]},
        {"h": "★ QUICK (extension, not in sir's notes)", "sub": ["A3 Q3 only; coefficients 44.25, -18.25, -6.25, 19.75; result not physical (cell Pe 100)"]},
    ],
}


def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


dump("unit.json", unit)
dump("topic-1.json", t1)
dump("topic-2.json", t2)
dump("pyq-solutions.json", sols)
n_checks = sum(len(v.get("check", [])) for v in sols.values())
print("written", OUT, "questions", len(sols), "numerical checks", n_checks)
