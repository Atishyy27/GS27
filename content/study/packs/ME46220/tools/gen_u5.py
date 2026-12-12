"""Generator for ME46220 unit 5 (Flow field by FVM: SIMPLE). Writes units/u5/*.json."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "units", "u5")
os.makedirs(OUT, exist_ok=True)
REF = json.load(open(os.path.join(HERE, "..", "ref-answers.json"), encoding="utf8"))


def fm(x, n=4):
    s = ("%.*f" % (n, x)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def S(say, latex=None):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


# ---------------------------------------------------------------- figures
FIG_GRID = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 300" font-family="Arial" font-size="13">'
    '<rect width="640" height="300" fill="#fff"/>'
    '<text x="320" y="22" text-anchor="middle" font-size="15" font-weight="bold">Staggered grid for a 1-D duct (3 pressure nodes, 3 velocity faces)</text>'
    '<line x1="20" y1="150" x2="620" y2="150" stroke="#333" stroke-width="2"/>'
    # main CV of node B: from face 2 (x=230) to face 3 (x=400)
    '<rect x="230" y="105" width="170" height="90" fill="#cfe8ff" fill-opacity="0.55" stroke="#1565c0" stroke-width="2"/>'
    '<text x="315" y="100" text-anchor="middle" fill="#1565c0">main CV (pressure CV of node B)</text>'
    # staggered CV of face 2: from node A (145) to node B (315)
    '<rect x="145" y="120" width="170" height="60" fill="none" stroke="#c62828" stroke-width="2" stroke-dasharray="6 4"/>'
    '<text x="230" y="205" text-anchor="middle" fill="#c62828">staggered CV (velocity CV of face 2)</text>'
    # faces
    '<g stroke="#2e7d32" stroke-width="3">'
    '<line x1="60" y1="130" x2="60" y2="170"/><line x1="230" y1="130" x2="230" y2="170"/><line x1="400" y1="130" x2="400" y2="170"/></g>'
    '<g fill="#2e7d32" font-weight="bold" text-anchor="middle">'
    '<text x="60" y="124">u1 (face i=1)</text><text x="230" y="124">u2 (i=2)</text><text x="400" y="124">u3 (i=3)</text></g>'
    '<g fill="#2e7d32" text-anchor="middle"><text x="60" y="190">w of node A</text><text x="230" y="238">w of B, e of A</text><text x="400" y="238">e of B, w of C</text></g>'
    # nodes
    '<g fill="#000"><circle cx="145" cy="150" r="6"/><circle cx="315" cy="150" r="6"/><circle cx="485" cy="150" r="6"/></g>'
    '<g font-weight="bold" text-anchor="middle"><text x="145" y="272">P1 = node A (I=1)</text><text x="315" y="272">P2 = node B (I=2)</text><text x="485" y="272">P3 = node C (I=3)</text></g>'
    '<text x="485" y="290" text-anchor="middle" fill="#6a1b9a">P3 is given (outlet)</text>'
    '<text x="60" y="80" text-anchor="middle" fill="#6a1b9a">u1 is given (inlet)</text>'
    '<line x1="60" y1="86" x2="60" y2="104" stroke="#6a1b9a" marker-end="url(#a)"/>'
    '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#6a1b9a"/></marker></defs>'
    '<text x="600" y="143" text-anchor="end" fill="#555">flow</text>'
    '<path d="M560 160 L610 160" stroke="#555" marker-end="url(#a)"/>'
    '<text x="320" y="48" text-anchor="middle" fill="#333">Pressure sits at the nodes (dots). Velocity sits at the faces (green bars).</text>'
    '</svg>'
)


def box(y, h, title, body):
    return (
        '<rect x="90" y="%d" width="380" height="%d" rx="6" fill="#fff8e1" stroke="#555" stroke-width="1.5"/>'
        '<text x="280" y="%d" text-anchor="middle" font-weight="bold">%s</text>'
        '<text x="280" y="%d" text-anchor="middle">%s</text>' % (y, h, y + 20, title, y + 40, body)
    )


def arrow(y1, y2):
    return '<line x1="280" y1="%d" x2="280" y2="%d" stroke="#333" stroke-width="2" marker-end="url(#ar)"/>' % (y1, y2)


FIG_FLOW = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 560" font-family="Arial" font-size="13">'
    '<rect width="640" height="560" fill="#fff"/>'
    '<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#333"/></marker></defs>'
    '<rect x="230" y="8" width="100" height="26" rx="13" fill="#e8f5e9" stroke="#2e7d32"/><text x="280" y="26" text-anchor="middle">Start</text>'
    + arrow(34, 52)
    + box(52, 52, "Step I: initial guess P*, u*", "guess the pressure field P* (u* from it)")
    + arrow(104, 124)
    + box(124, 56, "Step II: solve discretised momentum eq", "u_e* = (sum a_nb u_nb)/a_e + d_e [P_P* - P_E*]")
    + arrow(180, 200)
    + box(200, 56, "Step III: solve pressure-correction eq", "[CAP] P_P' = [CAE] P_E' + [CAW] P_W' + Su")
    + arrow(256, 276)
    + box(276, 56, "Step IV: update pressure and velocity", "P = P* + P' ;  u_e = u_e* + d_e [P_P' - P_E']")
    + arrow(332, 352)
    + box(352, 52, "Step V: check for convergence", "b = u_w - u_e = 0 ?  (mass imbalance)")
    + arrow(404, 430)
    + '<text x="296" y="422" fill="#2e7d32" font-weight="bold">YES</text>'
    + '<rect x="230" y="430" width="100" height="26" rx="13" fill="#ffebee" stroke="#c62828"/><text x="280" y="448" text-anchor="middle">Stop</text>'
    + '<path d="M470 378 L580 378 L580 80 L470 80" fill="none" stroke="#c62828" stroke-width="2" marker-end="url(#ar)"/>'
    + '<text x="590" y="230" fill="#c62828" font-weight="bold" transform="rotate(90 590 230)">NO</text>'
    + '<text x="520" y="396" fill="#c62828" text-anchor="middle">set P* = P, u* = u</text>'
    + '<text x="520" y="412" fill="#c62828" text-anchor="middle">and go back to Step II</text>'
    + '<text x="320" y="500" text-anchor="middle" fill="#333">SIMPLE = Semi-Implicit Method for Pressure-Linked Equations</text>'
    + '<text x="320" y="520" text-anchor="middle" fill="#333">(Patankar and Spalding, 1972)</text>'
    + '</svg>'
)

# ---------------------------------------------------------------- tiny linear solver for number checks
def solve(M, b):
    n = len(b)
    M = [r[:] + [b[i]] for i, r in enumerate(M)]
    for i in range(n):
        p = M[i][i]
        for j in range(i + 1, n):
            f = M[j][i] / p
            M[j] = [x - f * y for x, y in zip(M[j], M[i])]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


def approx(a, b, tol=2e-4):
    assert abs(a - b) < tol, (a, b)


# ---------------------------------------------------------------- numerical engine (constant area duct)
TABLE_TEMPLATE = (
    r"$$\begin{array}{|c|c|c|c|}\hline C_{AW}&C_{AE}&C_{AP}&S_u\\\hline "
    r"d_w&d_e&d_e+d_w&u_w^*-u_e^*\\\hline\end{array}$$"
)


def duct_solution(ref_id, uin, Pout, uhat, d, nodes, outlet, extra_solve, uin_txt=None):
    """uhat, d : dict face->value for faces 2..m+1. nodes: letters for I=1..m."""
    m = len(nodes)
    ref = REF[ref_id]
    Pst = [0.0] * m + [Pout]  # P*_I for I=1..m+1 (index I-1)
    ustar = {1: float(uin)}
    for i in range(2, m + 2):
        ustar[i] = uhat[i] + d[i] * (Pst[i - 2] - Pst[i - 1])
    dd = {1: 0.0}
    dd.update(d)
    rows = []
    for I in range(1, m + 1):
        caw, cae = dd[I], dd[I + 1]
        rows.append((caw, cae, caw + cae, ustar[I] - ustar[I + 1]))
    M = [[0.0] * m for _ in range(m)]
    for I in range(1, m + 1):
        caw, cae, cap, su = rows[I - 1]
        M[I - 1][I - 1] = cap
        if I > 1:
            M[I - 1][I - 2] = -caw
        if I < m:
            M[I - 1][I] = -cae
    Pp = solve(M, [r[3] for r in rows])
    Pprime = Pp + [0.0]
    u = {1: float(uin)}
    for i in range(2, m + 2):
        u[i] = ustar[i] + dd[i] * (Pprime[i - 2] - Pprime[i - 1])
    # verify against reference
    for k in range(m):
        approx(Pp[k], ref["Pprime"][k])
        approx(Pp[k], ref["P"][k])
        approx(rows[k][0], ref["rows"][k]["CAW"])
        approx(rows[k][1], ref["rows"][k]["CAE"])
        approx(rows[k][2], ref["rows"][k]["CAP"])
        approx(rows[k][3], ref["rows"][k]["Su"])
    for i in range(1, m + 2):
        approx(u[i], ref["u"][i - 1])
        approx(ustar[i], ref["u_star"][i - 1])
    n_faces = m + 1
    allnodes = nodes + [outlet]
    face_nodes = {i: (allnodes[i - 2] if i >= 2 else None, allnodes[i - 1]) for i in range(2, n_faces + 1)}

    steps = []
    steps.append(S("Step I: develop the governing equations (steady, constant density, 1-D, constant area).",
                   r"$$\text{(i) mass: }\frac{d}{dx}(\rho u)=0\qquad\text{(ii) x-momentum: }\frac{d}{dx}(\rho u u)=-\frac{dP}{dx}$$"))
    steps.append(S("Step II: identify the boundary conditions (velocity given at the inlet, pressure given at the outlet).",
                   r"$$u\big|_{x=0}=%s\ \mathrm{m/s}\qquad P\big|_{x=L}=%s\ \mathrm{Pa}$$" % (fm(uin), fm(Pout))))
    steps.append(S("Step III: discretise the domain (FVM, staggered grid). Velocities u1, ..., u%d sit on the faces i = 1 to %d. Pressures sit at the nodes I = 1 to %d (I = 1 is node %s, I = %d is node %s, the outlet). The main CV is a pressure CV, the staggered CV is a velocity CV."
                   % (n_faces, n_faces, n_faces, nodes[0], n_faces, outlet)))
    steps.append(S("Discretised momentum equation (this is the velocity-correction equation), with u_i* the velocity from the guessed pressure:",
                   r"$$u_i=u_i^*+d_i\,[P'_I-P'_{I+1}]\quad\Rightarrow\quad u_i=u_i^*+d_i\,[P'_{i-1}-P'_{i}]$$"))
    steps.append(S("Discretised continuity equation (this is the pressure-correction equation), written for each unknown node:",
                   r"$$[C_{AP}]P'_P=[C_{AE}]P'_E+[C_{AW}]P'_W+S_u\quad\Rightarrow\quad -[C_{AW}]P'_{I-1}+[C_{AP}]P'_I-[C_{AE}]P'_{I+1}=S_u$$"))
    steps.append(S("Table: calculation of coefficients (d_1 = 0 because u_1 is fixed by the inlet condition).", TABLE_TEMPLATE))
    steps.append(S("Step IV: discretise the boundary conditions. The inlet velocity is fixed, so there is no correction there (d_1 = 0). The outlet pressure is fixed, so its correction is zero.",
                   r"$$u_1=%s\ \mathrm{m/s},\qquad P_%d=%s\ \mathrm{Pa}\ \Rightarrow\ P'_%d=0$$" % (fm(uin), n_faces, fm(Pout), n_faces)))
    steps.append(S("Step V: solve the velocity and pressure field using the SIMPLE algorithm."))
    gl = ",\\ ".join("P_%d^*" % (k + 1) for k in range(m)) + "=0,\\ " + ",\\ ".join("u_%d^*=%s" % (i, fm(uhat[i])) for i in range(2, n_faces + 1))
    steps.append(S("SIMPLE Step I: assume the initial guesses (P* = 0 at the unknown nodes; the given numbers are the guessed velocities).",
                   r"$$%s\ \ (P_%d=%s\ \text{is the given outlet pressure})$$" % (gl, n_faces, fm(Pout))))
    # step II table
    arr = r"\begin{array}{|c|c|c|c|}\hline \text{face}&u_i^*\,(\hat u)&d_i&u_i=\hat u+d_i[P^*_{i-1}-P^*_i]\\\hline "
    for i in range(2, n_faces + 1):
        pl = "0" if i - 2 < m else fm(Pout)
        pr = fm(Pst[i - 2]) if i - 2 < m + 1 else "0"
        pr = fm(Pst[i - 1])
        pl = fm(Pst[i - 2])
        arr += r"i=%d&%s&%s&%s+%s[%s-%s]=%s\\\hline " % (i, fm(uhat[i]), fm(d[i]), fm(uhat[i]), fm(d[i]), pl, pr, fm(ustar[i]))
    arr += r"\end{array}"
    steps.append(S("SIMPLE Step II: solve the discretised momentum (velocity-correction) equation with P* to get u*. Table of the velocity field:", "$$" + arr + "$$"))
    ustar_txt = ",\\ ".join("u_%d^*=%s" % (i, fm(ustar[i])) for i in range(1, n_faces + 1))
    steps.append(S("So the starred velocity field (u_1* is the inlet value):", "$$" + ustar_txt + r"\ \mathrm{m/s}$$"))
    arr = r"\begin{array}{|c|c|c|c|c|}\hline \text{node}&C_{AW}&C_{AE}&C_{AP}&S_u=u_I^*-u_{I+1}^*\\\hline "
    for I in range(1, m + 1):
        caw, cae, cap, su = rows[I - 1]
        arr += r"I=%d&d_%d=%s&d_%d=%s&%s+%s=%s&%s-%s=%s\\\hline " % (
            I, I, fm(caw), I + 1, fm(cae), fm(caw), fm(cae), fm(cap), fm(ustar[I]), fm(ustar[I + 1]), fm(su))
    arr += r"\end{array}"
    steps.append(S("SIMPLE Step III: solve the discretised continuity (pressure-correction) equation. Table of coefficients:", "$$" + arr + "$$"))
    steps.extend(extra_solve["eqs"])
    steps.append(S("SIMPLE Step IV: update the pressure and the velocity field (P* = 0 at the unknown nodes, so P = P').",
                   extra_solve["update"]))
    steps.append(S("SIMPLE Step V: check for convergence (mass imbalance b = u_w - u_e at every node).", extra_solve["check"]))
    steps.append(S("The corrected pressure and velocity field is given by the table.", extra_solve["final"]))
    steps.append(S("Shortcut check (not in sir's layout, 1 minute, do it on the side): the final answer does not depend on the pressure guess. Continuity gives the same u in every face of a constant-area duct, and u_i = u_hat_i + d_i (P_(i-1) - P_i) then gives the pressure drop across each face, counted back from the known outlet pressure.",
                   extra_solve["short"]))
    return steps, dict(ustar=ustar, rows=rows, Pp=Pp, u=u)


# ---------------------------------------------------------------- 25-5b / a3-04 data
def sol_5b(ref_id):
    eqs = [
        S("Node I = 1 and I = 2 equations, written from -[CAW]P'(I-1) + [CAP]P'(I) - [CAE]P'(I+1) = Su, with P'_3 = 0:",
          r"$$\begin{aligned}2.5P_1'-2.5P_2'&=10&&\Rightarrow\ P_1'-P_2'=4\\-2.5P_1'+10P_2'&=75&&\Rightarrow\ -P_1'+4P_2'=30\end{aligned}$$"),
        S("In matrix form:", r"$$\begin{bmatrix}1&-1\\-1&4\end{bmatrix}\begin{bmatrix}P_1'\\P_2'\end{bmatrix}=\begin{bmatrix}4\\30\end{bmatrix}$$"),
        S("Gauss elimination, forward elimination: R2 to R2 + R1.",
          r"$$\left[\begin{array}{cc|c}1&-1&4\\-1&4&30\end{array}\right]\ \xrightarrow{R_2\to R_2+R_1}\ \left[\begin{array}{cc|c}1&-1&4\\0&3&34\end{array}\right]$$"),
        S("Backward substitution:",
          r"$$3P_2'=34\Rightarrow P_2'=\frac{34}{3}=11.333\ \mathrm{Pa}\qquad P_1'=4+P_2'=4+11.333=15.333\ \mathrm{Pa}$$"),
    ]
    update = (r"$$\begin{aligned}P_1&=P_1^*+P_1'=0+15.333=15.333\ \mathrm{Pa}\qquad P_2=P_2^*+P_2'=0+11.333=11.333\ \mathrm{Pa}\\"
              r"u_2&=u_2^*+d_2[P_1'-P_2']=5+2.5[15.333-11.333]=5+2.5\times4=15\ \mathrm{m/s}\\"
              r"u_3&=u_3^*+d_3[P_2'-P_3']=-70+7.5\,[11.333-0]=-70+85=15\ \mathrm{m/s}\end{aligned}$$")
    check = (r"$$\text{node 1: } b=u_1-u_2=15-15=0\qquad \text{node 2: } b=u_2-u_3=15-15=0$$")
    final = (r"$$\begin{array}{|c|c|c|c|}\hline \text{node}&P\ (\mathrm{Pa})&\text{face}&u\ (\mathrm{m/s})\\\hline "
             r"I=1\ (A)&15.333&i=1&15\\\hline I=2\ (B)&11.333&i=2&15\\\hline I=3\ (C)&10&i=3&15\\\hline\end{array}$$")
    short = (r"$$P_B=P_C+\frac{u-\hat u_3}{d_3}=10+\frac{15-5}{7.5}=11.333,\qquad P_A=P_B+\frac{u-\hat u_2}{d_2}=11.333+\frac{15-5}{2.5}=15.333$$")
    return dict(eqs=eqs, update=update, check=check, final=final, short=short)


def sol_5c():
    eqs = [
        S("Node I = 1, 2, 3 equations with d = 1.0 everywhere and P'_4 = 0:",
          r"$$\begin{aligned}P_1'-P_2'&=2\\-P_1'+2P_2'-P_3'&=-3\\-P_2'+2P_3'&=4\end{aligned}$$"),
        S("In matrix form:", r"$$\begin{bmatrix}1&-1&0\\-1&2&-1\\0&-1&2\end{bmatrix}\begin{bmatrix}P_1'\\P_2'\\P_3'\end{bmatrix}=\begin{bmatrix}2\\-3\\4\end{bmatrix}$$"),
        S("Gauss elimination, forward elimination: R2 to R2 + R1, then R3 to R3 + R2.",
          r"$$\left[\begin{array}{ccc|c}1&-1&0&2\\-1&2&-1&-3\\0&-1&2&4\end{array}\right]\xrightarrow{R_2\to R_2+R_1}\left[\begin{array}{ccc|c}1&-1&0&2\\0&1&-1&-1\\0&-1&2&4\end{array}\right]\xrightarrow{R_3\to R_3+R_2}\left[\begin{array}{ccc|c}1&-1&0&2\\0&1&-1&-1\\0&0&1&3\end{array}\right]$$"),
        S("Backward substitution:",
          r"$$P_3'=3\ \mathrm{Pa}\qquad P_2'=-1+P_3'=-1+3=2\ \mathrm{Pa}\qquad P_1'=2+P_2'=2+2=4\ \mathrm{Pa}$$"),
    ]
    update = (r"$$\begin{aligned}P_1&=0+4=4\ \mathrm{Pa},\quad P_2=0+2=2\ \mathrm{Pa},\quad P_3=0+3=3\ \mathrm{Pa}\\"
              r"u_2&=u_2^*+d_2[P_1'-P_2']=8+1.0[4-2]=10\ \mathrm{m/s}\\"
              r"u_3&=u_3^*+d_3[P_2'-P_3']=11+1.0[2-3]=10\ \mathrm{m/s}\\"
              r"u_4&=u_4^*+d_4[P_3'-P_4']=7+1.0[3-0]=10\ \mathrm{m/s}\end{aligned}$$")
    check = r"$$b=u_1-u_2=10-10=0,\quad u_2-u_3=10-10=0,\quad u_3-u_4=10-10=0$$"
    final = (r"$$\begin{array}{|c|c|c|c|}\hline \text{node}&P\ (\mathrm{Pa})&\text{face}&u\ (\mathrm{m/s})\\\hline "
             r"I=1\ (A)&4&i=1&10\\\hline I=2\ (B)&2&i=2&10\\\hline I=3\ (C)&3&i=3&10\\\hline I=4\ (D)&0&i=4&10\\\hline\end{array}$$")
    short = (r"$$P_C=P_D+\frac{u-\hat u_4}{d_4}=0+\frac{10-7}{1}=3,\quad P_B=P_C+\frac{10-11}{1}=2,\quad P_A=P_B+\frac{10-8}{1}=4$$")
    return dict(eqs=eqs, update=update, check=check, final=final, short=short)


steps_5b, _ = duct_solution("25-5b", 15, 10, {2: 5.0, 3: 5.0}, {2: 2.5, 3: 7.5}, ["A", "B"], "C", sol_5b("25-5b"))
steps_5c, _ = duct_solution("25-5c", 10, 0, {2: 8.0, 3: 11.0, 4: 7.0}, {2: 1.0, 3: 1.0, 4: 1.0}, ["A", "B", "C"], "D", sol_5c())

CHECK_5B = [
    {"name": "u3* = 5 + 7.5(0-10)", "py": "5+7.5*(0-10)", "expect": -70, "tol": 0.001},
    {"name": "u2* = 5 + 2.5(0-0)", "py": "5+2.5*(0-0)", "expect": 5, "tol": 0.001},
    {"name": "Su node 1", "py": "15-5", "expect": 10, "tol": 0.001},
    {"name": "Su node 2", "py": "5-(-70)", "expect": 75, "tol": 0.001},
    {"name": "CAP node 2", "py": "2.5+7.5", "expect": 10, "tol": 0.001},
    {"name": "eliminated row: 4*1 - 1 + ... = R2+R1 right side", "py": "30+4", "expect": 34, "tol": 0.001},
    {"name": "P2' = 34/3", "py": "34/3", "expect": 11.3333, "tol": 0.001},
    {"name": "P1' = 4 + 34/3", "py": "4+34/3", "expect": 15.3333, "tol": 0.001},
    {"name": "substitute in eq 1: 2.5P1' - 2.5P2'", "py": "2.5*(4+34/3)-2.5*(34/3)", "expect": 10, "tol": 0.001},
    {"name": "substitute in eq 2: -2.5P1' + 10P2'", "py": "-2.5*(4+34/3)+10*(34/3)", "expect": 75, "tol": 0.001},
    {"name": "u2 corrected", "py": "5+2.5*((4+34/3)-34/3)", "expect": 15, "tol": 0.001},
    {"name": "u3 corrected", "py": "-70+7.5*(34/3-0)", "expect": 15, "tol": 0.001},
    {"name": "shortcut P_B (guess-free)", "py": "10+(15-5)/7.5", "expect": 11.3333, "tol": 0.001},
    {"name": "shortcut P_A (guess-free)", "py": "10+(15-5)/7.5+(15-5)/2.5", "expect": 15.3333, "tol": 0.001},
]
CHECK_5C = [
    {"name": "Su node 1 = u1 - u2*", "py": "10-8", "expect": 2, "tol": 0.001},
    {"name": "Su node 2 = u2* - u3*", "py": "8-11", "expect": -3, "tol": 0.001},
    {"name": "Su node 3 = u3* - u4*", "py": "11-7", "expect": 4, "tol": 0.001},
    {"name": "CAP node 2 = d2 + d3", "py": "1.0+1.0", "expect": 2, "tol": 0.001},
    {"name": "eliminated row 2 right side: -3 + 2", "py": "-3+2", "expect": -1, "tol": 0.001},
    {"name": "eliminated row 3 right side: 4 + (-1)", "py": "4+(-1)", "expect": 3, "tol": 0.001},
    {"name": "P3'", "py": "3", "expect": 3, "tol": 0.001},
    {"name": "P2' = -1 + 3", "py": "-1+3", "expect": 2, "tol": 0.001},
    {"name": "P1' = 2 + 2", "py": "2+2", "expect": 4, "tol": 0.001},
    {"name": "substitute in eq 2: -P1' + 2P2' - P3'", "py": "-4+2*2-3", "expect": -3, "tol": 0.001},
    {"name": "substitute in eq 3: -P2' + 2P3'", "py": "-2+2*3", "expect": 4, "tol": 0.001},
    {"name": "u2 corrected", "py": "8+1.0*(4-2)", "expect": 10, "tol": 0.001},
    {"name": "u3 corrected", "py": "11+1.0*(2-3)", "expect": 10, "tol": 0.001},
    {"name": "u4 corrected", "py": "7+1.0*(3-0)", "expect": 10, "tol": 0.001},
    {"name": "shortcut P_C (guess-free)", "py": "0+(10-7)/1.0", "expect": 3, "tol": 0.001},
]

# ---------------------------------------------------------------- a3-06 tapering duct
A1, A2, A3 = 0.1, 0.08, 0.06
d2, d3 = 1.5, 2.0
u1, uh2, uh3, PC = 5.0, 6.0, 7.0, 50.0
us3 = uh3 + d3 * (0 - PC)
caw1, cae1 = 0.0, A2 * d2
caw2, cae2 = A2 * d2, A3 * d3
su1 = A1 * u1 - A2 * uh2
su2 = A2 * uh2 - A3 * us3
sol6 = solve([[caw1 + cae1, -cae1], [-caw2, caw2 + cae2]], [su1, su2])
approx(us3, REF["a3-06"]["u_star"][2])
approx(su1, REF["a3-06"]["rows"][0]["Su"])
approx(su2, REF["a3-06"]["rows"][1]["Su"])
approx(sol6[0], REF["a3-06"]["Pprime"][0])
approx(sol6[1], REF["a3-06"]["Pprime"][1])
u2c = uh2 + d2 * (sol6[0] - sol6[1])
u3c = us3 + d3 * (sol6[1] - 0)
approx(u2c, REF["a3-06"]["u"][1])
approx(u3c, REF["a3-06"]["u"][2])

steps_6 = [
    S("Step I: governing equations. The area now changes, so the mass flow rho u A is constant, not u.",
      r"$$\text{(i) mass: }\frac{d}{dx}(\rho uA)=0\qquad\text{(ii) x-momentum: }\frac{d}{dx}(\rho uuA)=-A\frac{dP}{dx}$$"),
    S("Step II: boundary conditions and areas.",
      r"$$u_1=5\ \mathrm{m/s},\qquad P_C=50\ \mathrm{Pa},\qquad A_1=0.1,\ A_2=0.08,\ A_3=0.06,\ A_4=0.04\ \mathrm{m^2}$$"),
    S("Step III: discretise the domain (staggered grid, faces i = 1, 2, 3 carry u and the area A_i; nodes A, B, C carry P, C is the outlet). The face areas stay inside the coefficients (area-weighted):",
      r"$$u_i=u_i^*+d_i[P'_{i-1}-P'_i]\qquad -[C_{AW}]P'_{I-1}+[C_{AP}]P'_I-[C_{AE}]P'_{I+1}=S_u$$"),
    S("Table: calculation of coefficients (the area of the west face and east face of the node enter; A_4 is not used because the outlet node C is a given pressure).",
      r"$$\begin{array}{|c|c|c|c|}\hline C_{AW}&C_{AE}&C_{AP}&S_u\\\hline A_wd_w&A_ed_e&C_{AW}+C_{AE}&A_wu_w^*-A_eu_e^*\\\hline\end{array}$$"),
    S("Step IV: discretise the boundary conditions. d_1 = 0 (u_1 fixed) and P'_3 = 0 (P_C fixed).",
      r"$$u_1=5\ \mathrm{m/s},\qquad P_3=50\ \mathrm{Pa}\Rightarrow P_3'=0$$"),
    S("Step V: solve with SIMPLE. SIMPLE Step I: initial guesses.",
      r"$$P_1^*=P_2^*=0,\qquad u_2^*=6\ \mathrm{m/s},\quad u_3^*=7\ \mathrm{m/s}\ (\text{guessed velocities, "
      r"}d_2=1.5,\ d_3=2.0)$$"),
    S("SIMPLE Step II: solve the momentum (velocity-correction) equation with P* to get u*.",
      r"$$u_2^*=6+1.5[0-0]=6\ \mathrm{m/s}\qquad u_3^*=7+2.0[0-50]=-93\ \mathrm{m/s}$$"),
    S("SIMPLE Step III: table of coefficients with the areas.",
      r"$$\begin{array}{|c|c|c|c|c|}\hline \text{node}&C_{AW}&C_{AE}&C_{AP}&S_u\\\hline "
      r"I=1&0&A_2d_2=0.08\times1.5=0.12&0.12&A_1u_1-A_2u_2^*=0.1\times5-0.08\times6=0.02\\\hline "
      r"I=2&A_2d_2=0.12&A_3d_3=0.06\times2.0=0.12&0.24&A_2u_2^*-A_3u_3^*=0.08\times6-0.06\times(-93)=6.06\\\hline\end{array}$$"),
    S("The two pressure-correction equations (P'_3 = 0):",
      r"$$\begin{aligned}0.12P_1'-0.12P_2'&=0.02&&\Rightarrow\ P_1'-P_2'=0.1667\\-0.12P_1'+0.24P_2'&=6.06&&\Rightarrow\ -P_1'+2P_2'=50.5\end{aligned}$$"),
    S("In matrix form:", r"$$\begin{bmatrix}1&-1\\-1&2\end{bmatrix}\begin{bmatrix}P_1'\\P_2'\end{bmatrix}=\begin{bmatrix}0.1667\\50.5\end{bmatrix}$$"),
    S("Gauss elimination, forward elimination: R2 to R2 + R1.",
      r"$$\left[\begin{array}{cc|c}1&-1&0.1667\\-1&2&50.5\end{array}\right]\xrightarrow{R_2\to R_2+R_1}\left[\begin{array}{cc|c}1&-1&0.1667\\0&1&50.6667\end{array}\right]$$"),
    S("Backward substitution:",
      r"$$P_2'=50.667\ \mathrm{Pa}\qquad P_1'=0.1667+50.667=50.833\ \mathrm{Pa}$$"),
    S("SIMPLE Step IV: update the pressure and the velocity field (P* = 0 at A and B, so P = P').",
      r"$$\begin{aligned}P_1&=0+50.833=50.833\ \mathrm{Pa}\qquad P_2=0+50.667=50.667\ \mathrm{Pa}\\"
      r"u_2&=u_2^*+d_2[P_1'-P_2']=6+1.5\,[50.833-50.667]=6+1.5\times0.1667=6.25\ \mathrm{m/s}\\"
      r"u_3&=u_3^*+d_3[P_2'-P_3']=-93+2.0\,[50.667-0]=-93+101.333=8.333\ \mathrm{m/s}\end{aligned}$$"),
    S("SIMPLE Step V: check for convergence. Mass flow rho u A is the same at every face, so b = A_w u_w - A_e u_e = 0.",
      r"$$A_1u_1=0.1\times5=0.5,\quad A_2u_2=0.08\times6.25=0.5,\quad A_3u_3=0.06\times8.333=0.5\Rightarrow b=0$$"),
    S("The corrected pressure and velocity field is given by the table.",
      r"$$\begin{array}{|c|c|c|c|}\hline \text{node}&P\ (\mathrm{Pa})&\text{face}&u\ (\mathrm{m/s})\\\hline "
      r"I=1\ (A)&50.833&i=1&5\\\hline I=2\ (B)&50.667&i=2&6.25\\\hline I=3\ (C)&50&i=3&8.333\\\hline\end{array}$$"),
    S("Shortcut check (not in sir's layout): the answer does not depend on the guess. Continuity A u = 0.5 gives u_2 = 0.5/0.08 = 6.25 and u_3 = 0.5/0.06 = 8.333, then u_i = u_hat_i + d_i (P_(i-1) - P_i) gives the pressure drops from the known P_C.",
      r"$$P_B=50+\frac{8.333-7}{2.0}=50.667,\qquad P_A=P_B+\frac{6.25-6}{1.5}=50.833$$"),
]
CHECK_6 = [
    {"name": "u3* = 7 + 2.0(0-50)", "py": "7+2.0*(0-50)", "expect": -93, "tol": 0.001},
    {"name": "CAE node 1 = A2 d2", "py": "0.08*1.5", "expect": 0.12, "tol": 0.0001},
    {"name": "CAE node 2 = A3 d3", "py": "0.06*2.0", "expect": 0.12, "tol": 0.0001},
    {"name": "Su node 1 = A1 u1 - A2 u2*", "py": "0.1*5-0.08*6", "expect": 0.02, "tol": 0.0001},
    {"name": "Su node 2 = A2 u2* - A3 u3*", "py": "0.08*6-0.06*(-93)", "expect": 6.06, "tol": 0.0001},
    {"name": "eliminated row: 50.5 + 0.1667", "py": "6.06/0.12+0.02/0.12", "expect": 50.6667, "tol": 0.001},
    {"name": "P2'", "py": "6.06/0.12+0.02/0.12", "expect": 50.6667, "tol": 0.001},
    {"name": "P1' = P2' + 0.02/0.12", "py": "6.06/0.12+0.02/0.12+0.02/0.12", "expect": 50.8333, "tol": 0.001},
    {"name": "substitute in eq 1", "py": "0.12*50.8333-0.12*50.6667", "expect": 0.02, "tol": 0.0005},
    {"name": "substitute in eq 2", "py": "-0.12*50.8333+0.24*50.6667", "expect": 6.06, "tol": 0.001},
    {"name": "u2 corrected", "py": "6+1.5*(50.8333-50.6667)", "expect": 6.25, "tol": 0.001},
    {"name": "u3 corrected", "py": "-93+2.0*(50.6667-0)", "expect": 8.3333, "tol": 0.001},
    {"name": "mass flow at face 3", "py": "0.06*(-93+2.0*50.6667)", "expect": 0.5, "tol": 0.001},
    {"name": "shortcut u3 = 0.5/0.06", "py": "0.5/0.06", "expect": 8.3333, "tol": 0.001},
    {"name": "shortcut P_B", "py": "50+(0.5/0.06-7)/2.0", "expect": 50.6667, "tol": 0.001},
    {"name": "shortcut P_A", "py": "50+(0.5/0.06-7)/2.0+(0.5/0.08-6)/1.5", "expect": 50.8333, "tol": 0.001},
]

# ---------------------------------------------------------------- pyq entries
def numerical_entry(topic, repeat, asks, given, find, why, steps, answer, assumptions, explain, tip, check, extra_formulas=None):
    formulas = [
        {"name": "Velocity-correction equation", "latex": r"$$u_i=u_i^*+d_i\,[P'_{I}-P'_{I+1}]$$", "where": "u_i* = velocity from the guessed pressure (m/s); d_i = A_i/a_i (given); P' = pressure correction (Pa); I and I+1 are the nodes on the two sides of face i"},
        {"name": "Pressure-correction equation", "latex": r"$$[C_{AP}]P'_P=[C_{AE}]P'_E+[C_{AW}]P'_W+S_u$$", "where": "CAW = d_w, CAE = d_e, CAP = d_e + d_w, Su = u_w* - u_e* (b is the mass imbalance)"},
        {"name": "Update", "latex": r"$$P=P^*+P',\qquad u_i=u_i^*+d_i[P'_{I}-P'_{I+1}]$$", "where": "P* = guessed pressure (Pa)"},
    ]
    if extra_formulas:
        formulas = extra_formulas
    return {
        "topic": topic, "kind": "numerical", "repeat": repeat,
        "solution": {
            "asks": asks,
            "terms": [
                {"t": "Staggered grid", "d": "Pressure is stored at the nodes, velocity at the faces between nodes."},
                {"t": "u*, P*", "d": "The velocity and pressure we start with (guess). u* does not yet satisfy continuity."},
                {"t": "P'", "d": "The pressure correction. It is solved so that the corrected velocity does satisfy continuity."},
                {"t": "d_i", "d": "The multiplier A_i / a_i that turns a pressure difference into a velocity change."},
            ],
            "given": given, "find": find, "formulas": formulas, "why": why, "steps": steps, "answer": answer,
            "checklist": [
                "Step I governing equations and Step II boundary conditions written",
                "staggered grid sketch with faces i and nodes I",
                "velocity-correction and pressure-correction equations with the coefficient table",
                "u* from the guess (Step II of SIMPLE) with the numbers",
                "coefficient table filled (CAW, CAE, CAP, Su)",
                "Gauss elimination written as forward elimination then back substitution",
                "update P = P* + P' and u = u* + d (P' - P')",
                "convergence check b = 0 and the final table",
            ],
            "assumptions": assumptions, "explain": explain, "examTip": tip,
            "figures": ["u5-f1"],
        },
        "check": check,
    }


SIMPLE_GIVEN_NOTE = "Indexing: the paper writes u_i = u_i* + d_i [P'_I - P'_(I+1)]; face i = 2 lies between nodes I = 1 and I = 2, so u_2 = u_2* + d_2 [P'_1 - P'_2], as in sir's solution."

sols = {}

# ---- 25-5a theory
sols["25-5a"] = {
    "topic": "u5-t2", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first appearance; no other paper asks the flow chart alone (A3 asks the numericals)"},
    "solution": {
        "asks": "Draw the SIMPLE algorithm for pressure-velocity coupling in steady flow as a flow chart, with the equation of each step.",
        "terms": [
            {"t": "SIMPLE", "d": "Semi-Implicit Method for Pressure-Linked Equations (Patankar and Spalding, 1972): guess the pressure, solve momentum, correct pressure from continuity, repeat."},
            {"t": "Pressure correction P'", "d": "The change that must be added to the guessed pressure so the velocity satisfies continuity."},
            {"t": "Staggered grid", "d": "Pressure at the nodes, velocity at the faces."},
        ],
        "formulas": [
            {"name": "Momentum for u*", "latex": r"$$u_e^*=\frac{\sum a_{nb}u_{nb}^*+b}{a_e}+d_e\,[P_P^*-P_E^*]$$", "where": "a = momentum coefficients; d_e = A_e / a_e; P* = guessed pressure"},
            {"name": "Pressure correction", "latex": r"$$[C_{AP}]P_P'=[C_{AE}]P_E'+[C_{AW}]P_W'+S_u$$", "where": "CAE = rho_e d_e, CAW = rho_w d_w, CAP = CAE + CAW, Su = rho_w u_w* - rho_e u_e*"},
            {"name": "Update", "latex": r"$$P=P^*+P',\qquad u_e=u_e^*+d_e\,[P_P'-P_E']$$", "where": "P' = pressure correction"},
        ],
        "why": "There is no separate equation for pressure. SIMPLE guesses it, solves momentum with the guess, then uses continuity to find the correction that fixes the mismatch. The loop repeats until the correction is zero.",
        "steps": [
            S("Start. The flow chart has five boxes joined by arrows, with a loop back from the last box to the second."),
            S("Step I: initial guess. Guess the pressure field P* (and the velocity field u*).", r"$$P^*,\ u^*$$"),
            S("Step II: solve the discretised momentum equation with the guessed pressure to get u*.", r"$$u_e^*=\frac{\sum a_{nb}u_{nb}^*}{a_e}+d_e\,[P_P^*-P_E^*]+b$$"),
            S("Step III: solve the pressure-correction equation (the discretised continuity equation) for P'.", r"$$[C_{AP}]P_P'=[C_{AE}]P_E'+[C_{AW}]P_W'+S_u$$"),
            S("Step IV: update the pressure and velocity field.", r"$$P=P^*+P',\qquad u_e=u_e^*+d_e\,[P_P'-P_E']$$"),
            S("Step V: check for convergence, that is the mass imbalance b = u_w - u_e = 0 at every node.", r"$$b=u_w-u_e=0\ ?$$"),
            S("If NO: set P* = P and u* = u and go back to Step II. This is the loop arrow of the chart."),
            S("If YES: stop. The pressure and velocity fields are the solution."),
        ],
        "answer": "SIMPLE flow chart: Start, Step I guess P* and u*, Step II solve momentum for u*, Step III solve pressure-correction equation for P', Step IV update P = P* + P' and u = u* + d (P'P - P'E), Step V converged (b = u_w - u_e = 0)? NO: set P* = P, u* = u and return to Step II; YES: stop.",
        "checklist": [
            "five boxes in order with the equation inside each box",
            "loop arrow back with 'set P* = P, u* = u'",
            "convergence test b = u_w - u_e = 0",
            "Start and Stop ovals",
            "name SIMPLE (semi-implicit method for pressure-linked equations)",
        ],
        "assumptions": ["Sir's flow chart (page 31 of his April 2025 solution) has exactly these five boxes. SIMPLER, SIMPLEC and PISO are in the syllabus but not in sir's notes, so they are not part of this answer."],
        "explain": [
            "You cannot read the pressure from an equation, so you guess it and fix the guess step by step.",
            "Momentum with the guessed pressure gives velocities that break mass conservation.",
            "Continuity tells us how much pressure change repairs the mass balance. We add it and test again.",
        ],
        "examTip": "Draw the flow chart first (marks are for the boxes and the loop), then add the five equations inside the boxes. Slip: forgetting the loop arrow 'P* = P, u* = u'.",
        "figureHint": "Vertical chart: Start; Step I Initial guess P*, u*; Step II Solve discretised momentum equation (ue* = ...); Step III Solve pressure correction equation; Step IV Update the pressure and velocity field; Step V Check for convergence b = uw - ue = 0; YES to Stop; NO arrow up the left side with the label 'Set P* = P, u* = u' back to Step II.",
        "figures": ["u5-f2"],
    },
}

# ---- 25-5b
asks_b = "Find the corrected pressure at nodes A and B and the corrected velocity at faces 2 and 3 for a constant-area duct, using one SIMPLE cycle. Method: write the velocity-correction and pressure-correction equations, find u* from the guess P* = 0, build and solve the 2-node pressure-correction system, then update."
given_b = [r"$u_1=15\ \mathrm{m/s}$ (inlet)", r"$P_C=10\ \mathrm{Pa}$ (outlet, node $I=3$)", r"$d_2=2.5,\ d_3=7.5$", r"guessed velocities $u_2=5,\ u_3=5\ \mathrm{m/s}$", r"guess $P_A^*=P_B^*=0$"]
find_b = [r"$P_A,\ P_B$", r"$u_2,\ u_3$"]
why_b = "The guessed pressure gives u* that does not conserve mass. The pressure-correction equation is continuity written in terms of P'. Solving it and adding P' to the pressure (and d P' to the velocity) restores continuity. One cycle is enough here because the momentum equation is exactly linear in the pressure."
sols["25-5b"] = numerical_entry(
    "u5-t2", {"type": "none", "of": None, "note": "first appearance; a3-04 is the same question, 25-5c and a3-05/a3-06 use the same method"},
    asks_b, given_b, find_b, why_b, steps_5b,
    "P_A = 15.333 Pa, P_B = 11.333 Pa (P_C = 10 Pa); u_2 = u_3 = 15 m/s (u_1 = 15 m/s). Mass balance b = 0 at both nodes.",
    ["P* = 0 at A and B (sir's guess). The velocities 5 m/s and 5 m/s printed in the question are used as u-hat in u_i* = u-hat_i + d_i [P*_(I-1) - P*_I], which gives u_3* = 5 + 7.5(0 - 10) = -70 as sir prints.",
     SIMPLE_GIVEN_NOTE,
     "Density is constant and cancels, so CAW = d_w, CAE = d_e, Su = u_w* - u_e*; d_1 = 0 at the inlet. Rounding: 7.5 x 11.333 = 85 as sir writes (84.9975 with the 2-decimal value)."],
    ["We guess the pressure to be zero in the pipe. With it, face 3 is told that the pressure drops from 0 to 10 over its cell, which pushes the fluid backwards: u3* = -70. That breaks mass balance badly.",
     "The pressure-correction equations measure the mismatch (Su = 10 at node A, 75 at node B) and find the pressures that remove it.",
     "After the update every face carries 15 m/s, the same as the inlet, which is what continuity demands in a duct of constant area."],
    "Write Steps I to IV exactly as sir does (GDE, BCs, domain with staggered figure, discretised BCs), then SIMPLE Steps I to V with the two tables. Slip: using u_3* = 5 without adding d_3 (0 - 10).",
    CHECK_5B)

# ---- 25-5c
asks_c = "Find the corrected pressure at nodes A, B, C and the corrected velocity at faces 2, 3, 4 for a constant-area duct, using SIMPLE. The paper does not print d, so sir takes d = 1.0 at every face."
given_c = [r"$u_1=10\ \mathrm{m/s}$ (inlet)", r"$P_D=0\ \mathrm{Pa}$ (outlet, node $I=4$)", r"guessed velocities $u_2=8,\ u_3=11,\ u_4=7\ \mathrm{m/s}$", r"$d=1.0$ at every face (sir's value; not printed)", r"guess $P_A^*=P_B^*=P_C^*=0$"]
find_c = [r"$P_A,\ P_B,\ P_C$", r"$u_2,\ u_3,\ u_4$"]
sols["25-5c"] = numerical_entry(
    "u5-t2", {"type": "concept", "of": "25-5b", "note": "same method as 25-5b with 3 unknown nodes, other data; a3-05 repeats this question word for word"},
    asks_c, given_c, find_c,
    "Same idea as 25-5b with one more node: the pressure correction is solved from a 3 x 3 tri-diagonal system. With P_D = 0 the guess P* = 0 is already right at the outlet, so every u* equals the guessed velocity.",
    steps_5c,
    "P_A = 4 Pa, P_B = 2 Pa, P_C = 3 Pa (P_D = 0); u_2 = u_3 = u_4 = 10 m/s (u_1 = 10 m/s). Mass balance b = 0 at all three nodes.",
    ["The paper does not print d. Sir's solution uses d_2 = d_3 = d_4 = 1.0, so that value is used here.",
     "P* = 0 at A, B, C. The velocities 8, 11, 7 m/s are used as u-hat; since P* = 0 and P_D = 0, u_i* = u-hat_i.",
     SIMPLE_GIVEN_NOTE],
    ["With P* = 0 and the outlet at 0 Pa, the guess adds nothing, so u* is just the guessed velocity: 8, 11, 7.",
     "The mismatch per node is Su = 2, -3, 4. The 3 x 3 system turns those mismatches into P' = 4, 2, 3 Pa.",
     "After the update all faces carry 10 m/s, equal to the inlet velocity, as continuity demands."],
    "Write the table with d = 1.0 and say that d is taken as 1.0 because it is not printed. Slip: forgetting P'_4 = 0 in the last row.",
    CHECK_5C)

# ---- a3-04, a3-05 (exact repeats) reuse the same steps
import copy
e = copy.deepcopy(sols["25-5b"])
e["repeat"] = {"type": "concept", "of": "25-5b", "note": "same data as 25-5b (u1 = 15, P_C = 10, d2 = 2.5, d3 = 7.5, guesses 5, 5); same answer"}
sols["a3-04"] = e
e = copy.deepcopy(sols["25-5c"])
e["repeat"] = {"type": "concept", "of": "25-5c", "note": "same data as 25-5c (u1 = 10, P_D = 0, guesses 8, 11, 7, d not printed); same answer"}
sols["a3-05"] = e

# ---- a3-06
sols["a3-06"] = {
    "topic": "u5-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-5b", "note": "same SIMPLE method as 25-5b, but the duct tapers, so the face areas A_i go into the coefficients"},
    "solution": {
        "asks": "Find the corrected pressure at nodes A and B and the corrected velocity at faces 2 and 3 for a linearly tapering duct using SIMPLE. The difference from a constant-area duct: the mass flow is rho u A, so the areas multiply d and u in the coefficients.",
        "terms": [
            {"t": "Tapering duct", "d": "Area falls from face to face (0.1, 0.08, 0.06, 0.04 m^2), so u must rise to keep the mass flow the same."},
            {"t": "Area-weighted coefficient", "d": "CAW = A_w d_w and CAE = A_e d_e, and Su = A_w u_w* - A_e u_e* (the mass imbalance)."},
        ],
        "given": [r"$u_1=5\ \mathrm{m/s}$", r"$P_C=50\ \mathrm{Pa}$", r"$A_1=0.1,\ A_2=0.08,\ A_3=0.06,\ A_4=0.04\ \mathrm{m^2}$", r"$d_2=1.5,\ d_3=2.0$", r"guessed velocities $u_2=6,\ u_3=7\ \mathrm{m/s}$", r"guess $P_A^*=P_B^*=0$"],
        "find": [r"$P_A,\ P_B$", r"$u_2,\ u_3$"],
        "formulas": [
            {"name": "Velocity correction", "latex": r"$$u_i=u_i^*+d_i[P'_{i-1}-P'_i]$$", "where": "d_i given; P' pressure correction"},
            {"name": "Area-weighted pressure-correction coefficients", "latex": r"$$C_{AW}=A_wd_w,\quad C_{AE}=A_ed_e,\quad C_{AP}=C_{AW}+C_{AE},\quad S_u=A_wu_w^*-A_eu_e^*$$", "where": "A_w, A_e = areas of the west and east faces of the node (m^2)"},
        ],
        "why": "Continuity for a duct of changing area is A_w u_w = A_e u_e. Substituting u = u* + d P' into this puts the areas inside the coefficients. If all areas were equal they would cancel and we are back to 25-5b.",
        "steps": steps_6,
        "answer": "P_A = 50.833 Pa, P_B = 50.667 Pa (P_C = 50 Pa); u_2 = 6.25 m/s, u_3 = 8.333 m/s (u_1 = 5 m/s). Mass flow A u = 0.5 at every face.",
        "checklist": [
            "Step I to IV with the areas stated",
            "u3* = -93 from the guess",
            "area-weighted coefficient table CAW = A_w d_w, CAE = A_e d_e, Su = A_w u_w* - A_e u_e*",
            "Gauss elimination written out",
            "update P and u, check A u is constant (0.5)",
            "final table",
        ],
        "assumptions": ["A_4 = 0.04 is not used: the outlet is node C with a given pressure, and face 4 does not appear in the two unknown node equations.",
                        "P* = 0 at A and B (sir's convention); the printed velocities 6 and 7 m/s are u-hat.",
                        SIMPLE_GIVEN_NOTE],
        "explain": [
            "In a narrowing duct the same mass flow must pass through a smaller area, so the fluid speeds up: 5, 6.25, 8.333 m/s.",
            "That is why the areas have to be kept in the continuity (pressure-correction) equation.",
            "The pressure falls slightly along the duct, 50.833 then 50.667 then 50, since the fluid is accelerated."],
        "examTip": "State the area-weighted table first, then follow the 25-5b layout. Slip: dropping the areas from Su (A_1 u_1 - A_2 u_2* = 0.02, not -1).",
        "figures": ["u5-f1"],
    },
    "check": CHECK_6,
}

# ---------------------------------------------------------------- topics
T1 = {
    "id": "u5-t1", "unit": "u5", "order": 1, "priority": "high",
    "title": "Pressure-velocity coupling: staggered grid, momentum and pressure-correction equations",
    "intro": {
        "what": "In an incompressible flow the pressure has no equation of its own. It sits inside the momentum equation, and the velocity it produces must also obey continuity. This topic shows how that link is handled with a staggered grid and a pressure-correction equation.",
        "why": "This is the derivation sir expects in Unit V theory, and the equations are the base of the 5(b) and 5(c) numericals (14 of 70 marks sit in this unit).",
        "learn": ["why pressure and velocity are coupled and why a staggered grid is used",
                  "the discretised momentum equation and the velocity-correction equation u_e = u_e* + d_e [P'_P - P'_E]",
                  "the pressure-correction equation and its coefficient table CAW, CAE, CAP, Su",
                  "the boundary conditions for the corrections (d = 0 where u is given, P' = 0 where P is given)"],
    },
    "beginner": [
        {"h": "The coupling problem in plain words", "body": [
            "For a steady incompressible flow we have two equations in 1-D: continuity d(rho u A)/dx = 0 and x-momentum u d(rho u A)/dx = -A dP/dx. Unknowns: u and P.",
            "Continuity does not contain P. Momentum contains P only as a gradient. So we cannot simply solve one equation for P. This is the pressure-velocity coupling problem.",
            "The way out: guess P, solve momentum for u, then use continuity to find how wrong the guess was and correct it. That is the SIMPLE idea (topic 2)."]},
        {"h": "Staggered grid: where each quantity lives", "body": [
            "Pressure P is stored at the cell nodes W, P, E. Velocity u is stored at the cell faces w, e, which lie half a cell away from the nodes.",
            "So there are two sets of control volumes: the main CV (a pressure CV around a node) and the staggered CV (a velocity CV around a face). The pressure difference P_P - P_E then sits directly across the velocity point e, which is what the momentum equation for u_e needs.",
            "In sir's numbering: faces i = 1, 2, 3 carry u, nodes I = 1, 2, 3 carry P. Face i = 2 lies between nodes I = 1 and I = 2."]},
        {"h": "Integrating the equations over the control volume", "body": [
            "Continuity over the main CV: rho u_e A_e - rho u_w A_w = 0, that is F_e - F_w = 0. For a constant area and density this gives u_e = u_w.",
            "Momentum over the staggered CV, with the pressure at the two nodes on either side: (F_e u_e - F_w u_w) A = A (P_P - P_E).",
            "Collecting terms gives the discretised momentum equation a_e u_e = sum(a_nb u_nb) + b + A_e (P_P - P_E). Dividing by a_e: u_e = (sum a_nb u_nb + b)/a_e + d_e (P_P - P_E) with d_e = A_e / a_e."]},
        {"h": "Guess, correct, and the velocity-correction equation", "body": [
            "With the guessed pressure P*, the same equation gives u*: a_e u_e* = sum(a_nb u_nb*) + b + A_e (P_P* - P_E*).",
            "True minus guessed: u = u* + u', P = P* + P'. Subtracting the two equations gives a_e u_e' = sum(a_nb u_nb') + A_e (P_P' - P_E').",
            "SIMPLE drops the neighbour term sum(a_nb u_nb'), so u_e' = d_e (P_P' - P_E'). This is the velocity-correction equation: u_e = u_e* + d_e (P_P' - P_E') and u_w = u_w* + d_w (P_W' - P_P')."]},
        {"h": "Deriving the pressure-correction equation", "body": [
            "The corrected velocity must satisfy continuity: rho_e u_e = rho_w u_w (constant area).",
            "Substitute the velocity-correction equations: rho_e [u_e* + d_e (P_P' - P_E')] = rho_w [u_w* + d_w (P_W' - P_P')].",
            "Collect P_P' on the left: (rho_e d_e + rho_w d_w) P_P' = (rho_e d_e) P_E' + (rho_w d_w) P_W' + (rho_w u_w* - rho_e u_e*).",
            "That is [CAP] P_P' = [CAE] P_E' + [CAW] P_W' + Su with CAE = rho_e d_e, CAW = rho_w d_w, CAP = CAE + CAW, Su = rho_w u_w* - rho_e u_e*. For constant density rho cancels: CAW = d_w, CAE = d_e, Su = u_w* - u_e*."]},
        {"h": "Boundary conditions for the corrections, and a small number example", "body": [
            "Where u is given at a boundary, u' = 0, so d = 0 there (d_1 = 0 at the inlet). Where P is given, P' = 0 (outlet P' = 0).",
            "Example (sir's data of 25-5b): d_2 = 2.5, d_3 = 7.5, guess P* = 0, outlet P = 10 Pa. u_2* = 5 + 2.5 (0 - 0) = 5 m/s and u_3* = 5 + 7.5 (0 - 10) = -70 m/s. Su at node 1 = 15 - 5 = 10 and at node 2 = 5 - (-70) = 75.",
            "Sir's unit V pages do not show how d is computed (it is given in the numericals), and they print the pressure line of the integration with the sign of A (P_w - P_e); use A (P_P - P_E) as above."]},
    ],
    "figures": [{
        "id": "u5-f1", "kind": "svg", "svg": FIG_GRID,
        "alt": "Staggered grid with pressure nodes A, B, C, velocity faces 1, 2, 3 and the main and staggered control volumes",
        "caption": "Staggered grid of a 1-D duct (own drawing following sir's Unit V figure): pressure at the nodes, velocity at the faces, and the two kinds of control volume.",
        "explain": [
            "The black dots are the pressure nodes A, B, C (I = 1, 2, 3). The green bars are the velocity faces i = 1, 2, 3.",
            "Face i = 2 sits between node A and node B, so the velocity u_2 is driven by the pressure difference P_A - P_B.",
            "The blue box is the main (pressure) CV of node B; the red dashed box is the staggered (velocity) CV of face 2. u_1 (inlet) and P_3 (outlet) are the given boundary values."],
        "source": "own drawing, after sir's Unit V pages 1 to 2 and his April 2025 solution (page 32)"}],
    "definitions": {
        "dense": "Pressure-velocity coupling: the pressure appears only as a gradient in the momentum equation and has no equation of its own, while the velocity must also satisfy continuity. On a staggered grid pressure is stored at the nodes and velocity at the faces; the velocity is corrected by u = u* + d (P'_up - P'_down), with d = A/a, and the pressure correction P' follows from putting this into discretised continuity.",
        "book": "Pressure-correction equation: [CAP] P_P' = [CAE] P_E' + [CAW] P_W' + Su, with CAE = rho_e d_e, CAW = rho_w d_w, CAP = CAE + CAW, Su = rho_w u_w* - rho_e u_e*; velocity correction u_e = u_e* + d_e (P_P' - P_E').",
        "simple": "We cannot read pressure from an equation, so we guess it and then repair the guess using mass conservation.",
        "real": "Like balancing a water network: you guess the pump pressure, see which pipes get too much or too little flow, and nudge the pressure until every junction balances."},
    "exam": {
        "two": "State that velocity is stored at the faces and pressure at the nodes (staggered grid) and write u_e = u_e* + d_e (P'_P - P'_E).",
        "three": "Draw the staggered grid with main and staggered CV, then write the velocity-correction equation and the definition d_e = A_e / a_e.",
        "seven": "Derive the pressure-correction equation: discretised continuity, substitute the velocity corrections, collect terms, give the coefficient table CAE, CAW, CAP, Su, and state the boundary conditions (d = 0 where u given, P' = 0 where P given).",
        "mistakes": [
            "writing the pressure term with the wrong sign (the face velocity is driven by P_P - P_E)",
            "forgetting that the neighbour term sum(a_nb u_nb') is dropped in SIMPLE",
            "mixing up the two control volumes: main CV is for pressure/continuity, staggered CV is for velocity/momentum",
            "forgetting d_1 = 0 at the inlet and P' = 0 at the outlet"]},
    "recall": {
        "short": [
            {"id": "u5-t1-s1", "marks": 2, "q": "Where are pressure and velocity stored on a staggered grid?", "a": "Pressure at the cell nodes, velocity at the cell faces (half a cell away)."},
            {"id": "u5-t1-s2", "marks": 2, "q": "Write the velocity-correction equation.", "a": "u_e = u_e* + d_e (P_P' - P_E'), with d_e = A_e / a_e."},
            {"id": "u5-t1-s3", "marks": 3, "q": "Give the coefficient table of the pressure-correction equation.", "a": "CAE = rho_e d_e, CAW = rho_w d_w, CAP = CAE + CAW, Su = rho_w u_w* - rho_e u_e* (constant density: CAW = d_w, CAE = d_e, Su = u_w* - u_e*)."},
            {"id": "u5-t1-s4", "marks": 3, "q": "What are the boundary conditions for the corrections?", "a": "d_e = 0 (so u' = 0) where u is specified; P' = 0 where P is specified."},
        ],
        "mcq": [
            {"id": "u5-t1-m1", "marks": 1, "q": "In the velocity-correction equation u_e = u_e* + d_e (P_P' - P_E'), d_e equals", "options": ["A_e a_e", "A_e / a_e", "a_e / A_e", "rho_e A_e"], "answer": 1, "why": ["A product is not what comes out of dividing by a_e.", "Correct: d_e = A_e / a_e.", "That is the inverse.", "That is a mass flux per velocity, not d_e."]},
            {"id": "u5-t1-m2", "marks": 1, "q": "On a staggered grid the velocity u_e is stored at", "options": ["the cell node P", "the east face of the main CV", "the west node W", "the centre of the domain"], "answer": 1, "why": ["Nodes hold pressure.", "Correct: velocity sits on the faces.", "W is a pressure node.", "Not related to the grid."]},
            {"id": "u5-t1-m3", "marks": 1, "q": "At a boundary where the velocity is specified, the velocity correction is", "options": ["u' = u*", "u' = P'", "u' = 0, so d = 0 there", "u' = 1"], "answer": 2, "why": ["u* is the starred velocity, not the correction.", "Not a boundary rule.", "Correct: a given velocity cannot change, so d = 0.", "Not a rule."]},
        ]},
    "summary": {"takeaways": [
        "Pressure has no equation of its own; it must be found so that the velocity obeys continuity.",
        "A staggered grid keeps pressure at the nodes and velocity at the faces.",
        "The velocity-correction equation is u_e = u_e* + d_e (P_P' - P_E') with d_e = A_e / a_e.",
        "Putting it into continuity gives [CAP] P_P' = [CAE] P_E' + [CAW] P_W' + Su with Su = u_w* - u_e*.",
        "d = 0 where u is given and P' = 0 where P is given."]},
    "pyqRefs": [],
}

T2 = {
    "id": "u5-t2", "unit": "u5", "order": 2, "priority": "high",
    "title": "SIMPLE algorithm (flow chart, steps) and 1-D duct numericals",
    "intro": {
        "what": "SIMPLE is the guess-and-correct loop that uses the equations of topic 1: guess P*, solve for u*, solve for P', update, check, repeat. The 1-D duct numericals (3 nodes, 4 nodes, tapering duct) are one cycle of this loop.",
        "why": "The April 2025 paper (the only past end-sem I have) asks the SIMPLE flow chart in 5(a) and one duct numerical in 5(b) or 5(c). Assignment 3 Q4 to Q6 repeat these, so the same three problems cover the whole unit.",
        "learn": ["the five SIMPLE steps and the flow chart",
                  "the salient features, including under-relaxation",
                  "the 3-node, 4-node and tapering duct numericals in sir's layout",
                  "the shortcut check that the final answer does not depend on the guessed pressure"],
    },
    "beginner": [
        {"h": "What SIMPLE is", "body": [
            "SIMPLE = Semi-Implicit Method for Pressure-Linked Equations (Patankar and Spalding, 1972). It is a guess-and-correct procedure to calculate pressure on a staggered grid.",
            "Idea in one line: a wrong pressure gives a velocity that does not conserve mass; the pressure-correction equation tells us how to fix the pressure until it does."]},
        {"h": "The five steps (sir's flow chart)", "body": [
            "Step I: guess the pressure field P* (and the velocity field u*).",
            "Step II: solve the discretised momentum equation for u*: u_e* = (sum a_nb u_nb* + b)/a_e + d_e [P_P* - P_E*] (sir's flow chart writes the source term b at the end of the line).",
            "Step III: solve the pressure-correction equation [CAP] P_P' = [CAE] P_E' + [CAW] P_W' + Su (CAE = rho_e d_e, CAW = rho_w d_w, CAP = CAE + CAW, Su = rho_w u_w* - rho_e u_e*).",
            "Step IV: update P = P* + P' and u_e = u_e* + d_e [P_P' - P_E'].",
            "Step V: check convergence, b = u_w - u_e = 0. If not, set P* = P, u* = u and go back to Step II."]},
        {"h": "Salient features of SIMPLE (sir's page 7)", "body": [
            "It is a semi-implicit scheme.",
            "It exaggerates the pressure correction P', because the neighbour velocity corrections are neglected.",
            "It is the incompressible version: the effect of density on the pressure correction is not considered.",
            "It uses a relaxation parameter for the velocity and pressure correction equations: new = alpha x calculated + (1 - alpha) x old. alpha < 1 is under-relaxation, alpha > 1 is over-relaxation. Sir's notes give no reason in words; the usual purpose is to keep the iteration from diverging because P' is exaggerated.",
            "Boundary conditions: d_e = 0 where u is given, P' = 0 where P is given."]},
        {"h": "How to write the numerical in sir's layout", "body": [
            "Step I: GDE (mass and x-momentum). Step II: boundary conditions. Step III: discretise the domain (staggered figure), the velocity-correction equation, the pressure-correction equation and the table of coefficients. Step IV: discretise the BCs.",
            "Step V: solve with SIMPLE: guess P* = 0 at the unknown nodes; u_i* = u-hat_i + d_i [P*_(I-1) - P*_I] (the given velocity is u-hat, and the outlet node has the given P); coefficient table; write the equations, matrix, Gauss elimination (forward, then backward); update P = P* + P' and u = u* + d [P' - P']; check b = 0; final table.",
            "Tapering duct: the same layout, but CAW = A_w d_w, CAE = A_e d_e, Su = A_w u_w* - A_e u_e* because the mass flow is rho u A."]},
        {"h": "Worked example in short (25-5b: 3 nodes) and the shortcut check", "body": [
            "u_1 = 15 m/s, P_C = 10 Pa, d_2 = 2.5, d_3 = 7.5, guess u-hat = 5, 5. u_2* = 5, u_3* = -70. Su = 10, 75. Equations P_1' - P_2' = 4 and -P_1' + 4P_2' = 30 give P_2' = 11.333, P_1' = 15.333. u_2 = 5 + 2.5 x 4 = 15, u_3 = -70 + 7.5 x 11.333 = 15.",
            "Shortcut check: in a constant-area duct continuity forces u = 15 everywhere. Then u_i = u-hat_i + d_i (P_(i-1) - P_i) gives the pressure drops (15 - 5)/7.5 = 1.333 and (15 - 5)/2.5 = 4. From P_C = 10: P_B = 11.333, P_A = 15.333. The guess P* never appears, so the answer does not depend on it.",
            "The 4-node problem (25-5c) has d = 1.0 (not printed) and gives P = 4, 2, 3 Pa with u = 10 m/s. The tapering duct gives P = 50.833, 50.667 Pa and u_2 = 6.25, u_3 = 8.333 m/s."]},
        {"h": "In the syllabus but not in sir's notes", "body": [
            "SIMPLER (SIMPLE-Revised), SIMPLEC (SIMPLE-Consistent), PISO (pressure implicit with splitting of operators) and the turbulence models are in the syllabus, but not in sir's 11 pages of Unit V. They are variants and add-ons to SIMPLE; do not write detailed content from this site. Use your own class notes for them."]},
    ],
    "figures": [{
        "id": "u5-f2", "kind": "svg", "svg": FIG_FLOW,
        "alt": "SIMPLE flow chart: Start, guess, momentum, pressure correction, update, convergence check with loop back",
        "caption": "SIMPLE flow chart (own drawing following sir's page 31): five steps and the loop back from the convergence test.",
        "explain": [
            "Read from the top: guess P*, get u* from momentum, get P' from continuity, update P and u, then test the mass imbalance b.",
            "If b is not zero, the updated P and u become the new guess (P* = P, u* = u) and the loop restarts at Step II.",
            "When b = u_w - u_e = 0 at every node the flow is mass-conserving and the loop stops."],
        "source": "own drawing, after sir's Unit V page 6 and April 2025 solution page 31"}],
    "definitions": {
        "dense": "SIMPLE (Semi-Implicit Method for Pressure-Linked Equations, Patankar and Spalding 1972) is a guess-and-correct procedure for the pressure on a staggered grid: guess P*, solve the momentum equation for u*, solve the pressure-correction equation for P', update P = P* + P' and u = u* + d (P' difference), and repeat until the mass imbalance b = u_w - u_e is zero.",
        "book": "Under-relaxation: phi_new = alpha phi_calculated + (1 - alpha) phi_old; alpha < 1 under-relaxation, alpha > 1 over-relaxation. Sir's notes list it as a feature of SIMPLE for the velocity and pressure correction equations.",
        "simple": "Guess the pressure, see which way the flow breaks mass balance, fix the pressure, and repeat.",
        "real": "Like tuning a tap on a water network: you set a guess, check each junction for in-flow = out-flow, and adjust until all junctions balance."},
    "exam": {
        "two": "Expand SIMPLE (Semi-Implicit Method for Pressure-Linked Equations) and name its five steps in order.",
        "three": "Draw the flow chart with the equation in each box, and add the loop back (set P* = P, u* = u).",
        "seven": "Flow chart with the five boxes and equations, then the salient features (semi-implicit, exaggerated P', incompressible version, relaxation, BC for u' and P'), or a full duct numerical in sir's layout with GDE, BCs, domain figure, coefficient table, Gauss elimination, update, check and final table.",
        "mistakes": [
            "using u* = guessed velocity without adding d (P* difference), which loses u_3* = -70",
            "leaving out d_1 = 0 or P'_outlet = 0",
            "using CAW and CAE the wrong way round in the matrix (the matrix has -CAW to the left and -CAE to the right)",
            "forgetting the loop arrow and the convergence test b = 0 in the flow chart",
            "dropping the areas from the coefficients in a tapering duct"]},
    "recall": {
        "short": [
            {"id": "u5-t2-s1", "marks": 2, "q": "What does SIMPLE stand for?", "a": "Semi-Implicit Method for Pressure-Linked Equations (Patankar and Spalding, 1972)."},
            {"id": "u5-t2-s2", "marks": 3, "q": "Name the five steps of SIMPLE.", "a": "I guess P*, u*; II solve momentum for u*; III solve the pressure-correction equation for P'; IV update P = P* + P' and u; V check convergence b = u_w - u_e = 0, else set P* = P, u* = u and repeat from II."},
            {"id": "u5-t2-s3", "marks": 3, "q": "Give three salient features of SIMPLE.", "a": "Semi-implicit; exaggerates the pressure correction (neighbour corrections neglected); incompressible version with a relaxation parameter; d = 0 where u is given and P' = 0 where P is given."},
            {"id": "u5-t2-s4", "marks": 2, "q": "Write the under-relaxation formula.", "a": "phi_new = alpha phi_calculated + (1 - alpha) phi_old, with alpha < 1 for under-relaxation."},
        ],
        "mcq": [
            {"id": "u5-t2-m1", "marks": 1, "q": "In SIMPLE the corrected pressure is", "options": ["P = P* - P'", "P = P* + P'", "P = P' only", "P = P* x P'"], "answer": 1, "why": ["The correction is added, not subtracted.", "Correct: P = P* + P'.", "Only when P* = 0.", "No product is used."]},
            {"id": "u5-t2-m2", "marks": 1, "q": "For the pressure-correction equation of a constant-density duct, Su at a node equals", "options": ["u_e* - u_w*", "u_w* - u_e*", "u_w* + u_e*", "d_w - d_e"], "answer": 1, "why": ["This has the wrong sign.", "Correct: Su = u_w* - u_e*, the mass imbalance.", "A sum is not a mass imbalance.", "Those are coefficients, not the source."]},
            {"id": "u5-t2-m3", "marks": 1, "q": "SIMPLE has converged when", "options": ["P' = P*", "b = u_w - u_e = 0 at every node", "d = 0 everywhere", "u* = 0"], "answer": 1, "why": ["Not a convergence test.", "Correct: mass imbalance is zero.", "d = 0 only at specified-velocity boundaries.", "u* is a guess, not the test."]},
        ]},
    "summary": {"takeaways": [
        "SIMPLE guesses P*, solves momentum for u*, solves the pressure correction P', updates, and loops until b = 0.",
        "Update rules: P = P* + P' and u = u* + d (P' difference); the pressure-correction table is CAW = d_w, CAE = d_e, CAP = d_e + d_w, Su = u_w* - u_e*.",
        "Duct numericals: u_i* = u-hat_i + d_i [P*_(I-1) - P*_I] with P* = 0 and the outlet P given; d_1 = 0 and P'_outlet = 0.",
        "Answers: 25-5b gives P = 15.333, 11.333 Pa and u = 15 m/s; 25-5c gives P = 4, 2, 3 Pa and u = 10 m/s; the tapering duct gives P = 50.833, 50.667 Pa and u = 6.25, 8.333 m/s.",
        "The final answer does not depend on the guessed pressure; SIMPLER, SIMPLEC, PISO and turbulence models are in the syllabus but not in sir's notes."]},
    "pyqRefs": ["25-5a", "25-5b", "25-5c", "a3-04", "a3-05", "a3-06"],
}

UNIT = {
    "id": "u5", "no": 5,
    "title": "Flow field by FVM: SIMPLE",
    "syllabus": "Finite volume method for flow field: pressure-velocity coupling, staggered grid, SIMPLE algorithm (with SIMPLER, SIMPLEC and PISO) and turbulence modelling as listed in the course syllabus; sir's Unit V notes cover the staggered grid, the pressure-correction derivation, SIMPLE and the 1-D duct example.",
    "blurb": "Staggered grid and pressure-correction derivation, the SIMPLE flow chart, and the 1-D duct numericals (3 nodes, 4 nodes, tapering duct).",
    "weight": "One of five end-semester questions: 14 of 70 marks (part (a) theory 7 marks, then part (b) OR part (c), 7 marks).",
    "topicOrder": ["u5-t1", "u5-t2"],
    "numericalTypes": [
        {"id": "N1", "name": "SIMPLE on a constant-area duct (3 or 4 nodes)",
         "formula": r"$u_i=u_i^*+d_i[P'_{I}-P'_{I+1}],\quad -C_{AW}P'_{I-1}+C_{AP}P'_I-C_{AE}P'_{I+1}=S_u$",
         "asked": ["25-5b", "25-5c", "a3-04", "a3-05"],
         "how": "Guess P* = 0, find u* = u-hat + d (P* difference), fill CAW, CAE, CAP, Su, solve for P' by Gauss elimination, update P = P* + P' and u = u* + d (P' difference), check b = 0."},
        {"id": "N2", "name": "SIMPLE on a tapering duct",
         "formula": r"$C_{AW}=A_wd_w,\ C_{AE}=A_ed_e,\ S_u=A_wu_w^*-A_eu_e^*$",
         "asked": ["a3-06"],
         "how": "Same as N1, but put the face areas into the coefficients and Su."}],
    "revision": {
        "formulas": [
            {"name": "Velocity-correction equation", "latex": r"$u_e=u_e^*+d_e[P_P'-P_E'],\quad d_e=A_e/a_e$", "symbols": "u* from guessed P*; d_e = A_e/a_e; P' pressure correction"},
            {"name": "Pressure-correction equation", "latex": r"$[C_{AP}]P_P'=[C_{AE}]P_E'+[C_{AW}]P_W'+S_u$", "symbols": "CAE = rho_e d_e, CAW = rho_w d_w, CAP = CAE + CAW, Su = rho_w u_w* - rho_e u_e*"},
            {"name": "Update", "latex": r"$P=P^*+P',\qquad u=u^*+d\,[P'_{up}-P'_{down}]$", "symbols": "P* guessed pressure"},
            {"name": "Under-relaxation", "latex": r"$\phi^{new}=\alpha\,\phi^{calc}+(1-\alpha)\,\phi^{old}$", "symbols": "alpha < 1 under-relaxation, alpha > 1 over-relaxation"},
        ],
        "definitions": [
            {"term": "SIMPLE", "def": "Semi-Implicit Method for Pressure-Linked Equations (Patankar and Spalding, 1972): guess-and-correct procedure for pressure on a staggered grid."},
            {"term": "Staggered grid", "def": "Pressure at the cell nodes, velocity at the cell faces."},
            {"term": "Pressure correction P'", "def": "The correction added to P* so that the corrected velocity satisfies continuity."},
        ],
        "mustDraw": [
            {"title": "SIMPLE flow chart", "hint": "five boxes Step I guess P*, u*; II momentum; III pressure correction; IV update; V convergence b = 0, loop back P* = P, u* = u"},
            {"title": "Staggered grid of a 1-D duct", "hint": "nodes A B C (pressure), faces 1 2 3 (velocity), main CV and staggered CV"},
        ],
        "twoMarkers": [
            {"q": "Expand SIMPLE.", "a": "Semi-Implicit Method for Pressure-Linked Equations."},
            {"q": "Why is a staggered grid used?", "a": "Pressure at nodes and velocity at faces puts the pressure difference directly across the velocity point (sir's notes state SIMPLE is the procedure for pressure on a staggered grid)."},
            {"q": "What is d_e?", "a": "d_e = A_e / a_e, the multiplier from a pressure difference to a velocity change."},
        ],
        "sevenMarkers": [
            {"title": "SIMPLE flow chart",
             "steps": ["Step I guess P*, u*", "Step II solve momentum for u*", "Step III solve pressure correction P'", "Step IV update P = P* + P' and u", "Step V check b = u_w - u_e = 0, else P* = P, u* = u and repeat"],
             "keywords": ["guess", "pressure correction", "update", "convergence", "loop"]},
            {"title": "Pressure-correction derivation",
             "steps": ["velocity correction u = u* + d (P' difference)", "discretised continuity rho_e u_e = rho_w u_w", "substitute and collect P_P'", "coefficient table CAE, CAW, CAP, Su", "BCs: d = 0 where u given, P' = 0 where P given"],
             "keywords": ["staggered grid", "d_e = A_e/a_e", "CAP", "Su"]},
            {"title": "1-D duct SIMPLE numerical",
             "steps": ["Step I GDE, Step II BCs", "Step III staggered grid, equations and coefficient table", "Step IV discretise BCs", "Step V: guess P*, u*, coefficient values, Gauss elimination", "update P and u, check b = 0, final table"],
             "keywords": ["u*", "CAW", "Gauss elimination", "b = 0"]},
        ],
        "checklist": [
            "write the GDE and BCs first",
            "draw the staggered grid with faces i and nodes I",
            "state d_1 = 0 and P'_outlet = 0",
            "show Gauss elimination (forward, then backward)",
            "check b = u_w - u_e = 0 and draw the final table",
        ],
    },
    "map": [
        {"h": "SIMPLE numerical: 3 and 4 nodes (5b, 5c), repeated in Assignment 3 (Q4, Q5)",
         "sub": ["25-5b = a3-04: P = 15.333, 11.333 Pa; u = 15 m/s", "25-5c = a3-05: P = 4, 2, 3 Pa; u = 10 m/s (d = 1.0)"]},
        {"h": "Tapering duct, areas in the coefficients (Assignment 3 Q6)",
         "sub": ["P = 50.833, 50.667 Pa; u_2 = 6.25, u_3 = 8.333 m/s"]},
        {"h": "SIMPLE flow chart (5a)", "sub": ["five steps with a loop back; salient features"]},
        {"h": "In the syllabus, not in sir's notes", "sub": ["SIMPLER, SIMPLEC, PISO, turbulence models"]},
    ],
}


def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


dump("unit.json", UNIT)
dump("topic-1.json", T1)
dump("topic-2.json", T2)
dump("pyq-solutions.json", sols)
print("written", sorted(os.listdir(OUT)))
