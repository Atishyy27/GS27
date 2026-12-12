"""Reference numbers for the 7 numerical MST-1/MST-2 2026 CFD questions (ME46220), method of Versteeg & Malalasekera.

Run: python -I tools/ref_numbers.py   (prints a report and writes tools/ref_numbers.json)
Every result is checked: residual of the linear system, and an independent exact or fine-grid result where one exists.
Assumptions are written next to each question; they are the places where a paper could mean something else.
"""
import json, math, os
import numpy as np

OUT = {}


def solve(A, b):
    x = np.linalg.solve(A, b)
    assert np.linalg.norm(A @ x - b) < 1e-8 * max(1, np.linalg.norm(b)), "residual too large"
    return x


# ---------------------------------------------------------------- MST-1 Q2: PDE type
def pde_type():
    rows = []
    for label, M in (("subsonic M=1/2", 0.5), ("sonic M=1/sqrt2", 1 / math.sqrt(2)), ("supersonic M=sqrt2", math.sqrt(2))):
        A, B, C = 1 - M**2, -2 * M**2, 1 - M**2
        disc = B * B - 4 * A * C
        kind = "elliptic" if disc < -1e-12 else "parabolic" if abs(disc) <= 1e-12 else "hyperbolic"
        rows.append({"case": label, "M2": round(M * M, 6), "A": round(A, 6), "B": round(B, 6), "C": round(C, 6), "disc": round(disc, 6), "type": kind})
    OUT["q2"] = rows
    return rows


# ---------------------------------------------------------------- MST-1 Q3: FDM steady conduction with source (1273 - T)
def q3():
    L, n, k, T0, q = 0.5, 5, 1.0, 373.0, 1000.0
    dx = L / (n - 1)
    c = dx * dx / k  # dx^2/k
    # unknowns T2..T5 ; source (1273 - T): T_{i-1} - (2 + c) T_i + T_{i+1} = -1273 c
    A = np.zeros((4, 4)); b = np.zeros(4)
    for i in range(3):  # nodes 2,3,4
        A[i, i] = -(2 + c)
        if i > 0: A[i, i - 1] = 1
        A[i, i + 1] = 1
        b[i] = -1273 * c
    b[0] -= T0
    # node 5, ghost node: T6 = T4 - 2 dx q/k   (q = -k dT/dx = 1000 leaving the slab at x = L)
    A[3, 2] = 2; A[3, 3] = -(2 + c); b[3] = -1273 * c + 2 * dx * q / k   # T6 = T4 - 2 dx q/k moves to the right side as +2 dx q/k
    T = np.concatenate([[T0], solve(A, b)])
    # exact: T'' = T - 1273 (k=1)  ->  T = 1273 + a e^x + b e^-x
    M = np.array([[1, 1], [math.e**L, -math.e**-L]]); r = np.array([T0 - 1273, -q / k])
    a_, b_ = np.linalg.solve(M, r)
    x = np.linspace(0, L, n)
    exact = 1273 + a_ * np.exp(x) + b_ * np.exp(-x)
    variants = {}
    for name, sgn in (("leaves", -1.0), ("enters", +1.0)):        # dT/dx at x=L is sgn*q/k
        dTdxL = sgn * q / k
        Mx = np.array([[1, 1], [math.e**L, -math.e**-L]]); rr = np.array([T0 - 1273, dTdxL])
        a2, b2 = np.linalg.solve(Mx, rr); ex = 1273 + a2 * np.exp(x) + b2 * np.exp(-x)
        Ac = np.zeros((4, 4)); bc = np.zeros(4)                    # class method: (T5 - T4)/dx = dT/dx|L, first order
        for i in range(3):
            Ac[i, i] = -(2 + c); bc[i] = -1273 * c
            if i > 0: Ac[i, i - 1] = 1
            Ac[i, i + 1] = 1
        bc[0] -= T0
        Ac[3, 2] = -1; Ac[3, 3] = 1; bc[3] = dTdxL * dx
        Tc = np.concatenate([[T0], solve(Ac, bc)])
        Ag = Ac.copy(); bg = bc.copy()                             # ghost node: T6 = T4 + 2 dx dT/dx|L
        Ag[3, 2] = 2; Ag[3, 3] = -(2 + c); bg[3] = -1273 * c - 2 * dx * dTdxL
        Tg = np.concatenate([[T0], solve(Ag, bg)])
        variants[name] = {"dTdxL": dTdxL, "class": Tc.tolist(), "ghost": Tg.tolist(), "exact": ex.tolist(),
                          "class_matrix": Ac.tolist(), "class_rhs": bc.tolist(), "ghost_matrix": Ag.tolist(), "ghost_rhs": bg.tolist()}
    OUT["q3"] = {"dx": dx, "c": c, "x": x.tolist(), "T": T.tolist(), "exact": exact.tolist(), "maxerr": float(np.max(np.abs(T - exact))),
                 "matrix": A.tolist(), "rhs": b.tolist(), "variants": variants}
    return OUT["q3"]


# ---------------------------------------------------------------- MST-1 Q4: transient FD, fully implicit, insulated left, T=250 right
def q4():
    k, rho, c, dx, dt = 0.25, 1300.0, 2000.0, 1.25e-3, 16.25
    alpha = k / (rho * c); r = alpha * dt / dx**2
    n = 5  # x = 0, 1.25, 2.5, 3.75, 5 mm ; node 5 fixed 250
    T = np.full(n, 30.0); T[-1] = 250.0
    A = np.zeros((n - 1, n - 1))
    for i in range(n - 1):
        A[i, i] = 1 + 2 * r
        if i > 0: A[i, i - 1] = -r
        if i < n - 2: A[i, i + 1] = -r
    A[0, 1] = -2 * r  # ghost node T0 = T2 (zero gradient)
    hist = [T.tolist()]
    for step in range(1, 9):
        b = T[:-1].copy(); b[-1] += r * 250.0
        T = np.concatenate([solve(A, b), [250.0]])
        hist.append(T.tolist())
    # long-time check: implicit scheme must go to 250 everywhere
    Tl = T.copy()
    for _ in range(2000):
        b = Tl[:-1].copy(); b[-1] += r * 250.0
        Tl = np.concatenate([np.linalg.solve(A, b), [250.0]])
    Ac = A.copy(); Ac[0, 0] = 1.0; Ac[0, 1] = -1.0                 # class method: insulated end written T1 - T2 = 0
    Tc = np.full(n, 30.0); Tc[-1] = 250.0; chist = [Tc.tolist()]
    for step in range(1, 9):
        bc = Tc[:-1].copy(); bc[0] = 0.0; bc[-1] += r * 250.0
        Tc = np.concatenate([solve(Ac, bc), [250.0]]); chist.append(Tc.tolist())
    OUT["q4"] = {"alpha": alpha, "r": r, "hist": hist, "chist": chist, "class_matrix": Ac.tolist(), "dt": dt, "long": Tl.tolist(), "matrix": A.tolist()}
    return OUT["q4"]


# ---------------------------------------------------------------- MST-2 Q1(b): FVM fin, 4 CVs
def q1b(tip="insulated"):
    L, t, b_, Tb, h, Tinf, k, N = 0.02, 0.002, 0.2, 225.0, 15.0, 25.0, 45.0, 4
    P = 2 * (b_ + t); A_ = b_ * t; dx = L / N
    m2 = h * P / (k * A_)
    aK = k * A_ / dx           # conduction conductance between nodes
    aS = h * P * dx            # convection loss conductance of one CV
    A = np.zeros((N, N)); rhs = np.zeros(N)
    for i in range(N):
        A[i, i] = aS
        if i > 0: A[i, i - 1] -= aK; A[i, i] += aK
        if i < N - 1: A[i, i + 1] -= aK; A[i, i] += aK
        rhs[i] = aS * Tinf
    A[0, 0] += 2 * aK; rhs[0] += 2 * aK * Tb              # base node: half-cell distance dx/2
    if tip == "convective": A[N - 1, N - 1] += h * A_; rhs[N - 1] += h * A_ * Tinf
    T = solve(A, rhs)
    Q_base = 2 * aK * (Tb - T[0])
    Q_conv = float(np.sum(aS * (T - Tinf)) + (h * A_ * (T[-1] - Tinf) if tip == "convective" else 0))
    mL = math.sqrt(m2) * L
    Q_exact = math.sqrt(h * P * k * A_) * (Tb - Tinf) * (math.tanh(mL) if tip == "insulated" else
        (math.sinh(mL) + (h / (math.sqrt(m2) * k)) * math.cosh(mL)) / (math.cosh(mL) + (h / (math.sqrt(m2) * k)) * math.sinh(mL)))
    return {"P": P, "A": A_, "dx": dx, "m2": m2, "aK": aK, "aS": aS, "T": T.tolist(), "Q_base": Q_base, "Q_conv": Q_conv, "Q_exact": Q_exact,
            "matrix": A.tolist(), "rhs": rhs.tolist(), "x": ((np.arange(N) + 0.5) * dx).tolist()}


# ---------------------------------------------------------------- MST-2 Q1(c): FVM unsteady, explicit, convective both sides, 4 CVs over 2a
def q1c(dt=10.0):
    a, Ti, Tinf, h, k, rho, c, N = 0.1, 120.0, 20.0, 20.0, 2.0, 1000.0, 20.0, 4
    dx = 2 * a / N
    alpha = k / (rho * c)
    U = 1.0 / (dx / (2 * k) + 1.0 / h)     # node-to-ambient conductance through half CV + film
    cap = rho * c * dx
    T = np.full(N, Ti); hist = [T.tolist()]
    coeff_edge = 1 - dt / cap * (k / dx + U); coeff_int = 1 - dt / cap * (2 * k / dx)
    assert coeff_edge > 0 and coeff_int > 0, "explicit scheme unstable for this dt"
    for step in range(1, 7):
        Tn = T.copy()
        for i in range(N):
            flux = 0.0
            if i > 0: flux += k / dx * (T[i - 1] - T[i])
            if i < N - 1: flux += k / dx * (T[i + 1] - T[i])
            if i in (0, N - 1): flux += -U * (T[i] - Tinf)
            Tn[i] = T[i] + dt / cap * flux
        T = Tn; hist.append(T.tolist())
    return {"dx": dx, "alpha": alpha, "Fo": alpha * dt / dx**2, "U": U, "cap": cap, "dt": dt, "dt_max": 0.5 * dx**2 / alpha,
            "coeff_edge": coeff_edge, "coeff_int": coeff_int, "hist": hist}


# ---------------------------------------------------------------- MST-2 Q2(a)/(b): FVM convection-diffusion, 5 CVs
def convdiff(F, D, N, scheme, west, east, Su_cell=0.0):
    """west/east = ("dirichlet", value) | ("neumann0",) | ("flux_in", q) ; node-centred CVs, half-cell at Dirichlet faces."""
    A = np.zeros((N, N)); b = np.full(N, Su_cell)
    for i in range(N):
        if scheme == "CDS": aW, aE = D + F / 2, D - F / 2
        else: aW, aE = D + max(F, 0), D + max(-F, 0)
        diagP = aW + aE;
        if i > 0: A[i, i - 1] = -aW
        if i < N - 1: A[i, i + 1] = -aE
        A[i, i] = diagP  # (F_e - F_w) = 0 for uniform F
    # west boundary cell 0, east boundary cell N-1: replace the missing neighbour by the boundary condition
    def corner(i, side, bc):
        # remove the (missing) neighbour term from the diagonal and add the boundary treatment
        if scheme == "CDS": aW, aE = D + F / 2, D - F / 2
        else: aW, aE = D + max(F, 0), D + max(-F, 0)
        if side == "W":
            A[i, i] -= aW  # no west neighbour
            if bc[0] == "dirichlet":
                phiA = bc[1]
                if scheme == "CDS": A[i, i] += 2 * D + F; b[i] += (2 * D + F) * phiA   # boundary face value phiA, half-cell diffusion
                else: A[i, i] += 2 * D + max(F, 0); b[i] += (2 * D + max(F, 0)) * phiA
            elif bc[0] == "flux_in":
                A[i, i] += 0.0; b[i] += bc[1]                                          # net flux q entering the west face
                # with a prescribed net flux the convective and diffusive west-face terms are replaced by q
                A[i, i] += 0.0
        else:
            A[i, i] -= aE
            if bc[0] == "dirichlet":
                phiB = bc[1]
                if scheme == "CDS": A[i, i] += 2 * D - F; b[i] += (2 * D - F) * phiB
                else: A[i, i] += 2 * D + max(-F, 0); b[i] += (2 * D + max(-F, 0)) * phiB
            elif bc[0] == "neumann0":
                # zero gradient: phi_e = phi_P, no diffusive flux; convective outflow F*phi_P
                A[i, i] += (F / 2 if scheme == "CDS" else 0.0) * 0  # handled below
    corner(0, "W", west); corner(N - 1, "E", east)
    return A, b


def q2a():
    L, N, u, rho, Gam, S, Tin = 0.5, 5, 0.4, 1.0, 0.08, 40.0, 200.0
    dx = L / N; F = rho * u; D = Gam / dx; Su = S * dx
    A = np.zeros((N, N)); b = np.full(N, Su)
    for i in range(N):
        aW, aE = D + F / 2, D - F / 2
        A[i, i] = aW + aE
        if i > 0: A[i, i - 1] = -aW
        if i < N - 1: A[i, i + 1] = -aE
    # node 1: boundary face value Tin at distance dx/2:  aP = aE + 2D + F ... derived: (3D + F/2) T1 - (D - F/2) T2 = (2D + F) Tin + Su
    A[0, 0] = 3 * D + F / 2; b[0] = (2 * D + F) * Tin + Su
    # node 5: zero gradient at the east face (phi_e = phi_P, diffusive flux 0):  (D + F/2) T5 - (D + F/2) T4 = Su
    A[N - 1, N - 1] = D + F / 2; A[N - 1, N - 2] = -(D + F / 2); b[N - 1] = Su
    T = solve(A, b)
    # global check: outflow F*T5 - inflow F*Tin - diffusive inflow at x=0 = S*L
    diff_in = -2 * D * (T[0] - Tin)            # diffusive flux entering at x=0 face (positive = into domain) : D_A (Tin - T1)
    bal = F * T[-1] - F * Tin - 2 * D * (Tin - T[0]) - S * L
    # fine-grid reference (exact ODE solution by a fine FD solve)
    Nf = 2000; xf = (np.arange(Nf) + 0.5) * (L / Nf); dxf = L / Nf; Df = Gam / dxf
    Af = np.zeros((Nf, Nf)); bf = np.full(Nf, S * dxf)
    for i in range(Nf):
        aW, aE = Df + F / 2, Df - F / 2; Af[i, i] = aW + aE
        if i > 0: Af[i, i - 1] = -aW
        if i < Nf - 1: Af[i, i + 1] = -aE
    Af[0, 0] = 3 * Df + F / 2; bf[0] = (2 * Df + F) * Tin + S * dxf
    Af[-1, -1] = Df + F / 2; Af[-1, -2] = -(Df + F / 2); bf[-1] = S * dxf
    Tf = np.linalg.solve(Af, bf)
    ref = np.interp((np.arange(N) + 0.5) * dx, xf, Tf)
    lam = F / Gam; C2 = -(S / F) / (lam * math.exp(lam * L)); C1 = Tin - C2      # F T' = Gam T'' + S, T(0)=Tin, T'(L)=0
    xs = (np.arange(N) + 0.5) * dx; exact = C1 + C2 * np.exp(lam * xs) + (S / F) * xs
    return {"dx": dx, "F": F, "D": D, "Pe": F / D, "Su": Su, "x": xs.tolist(), "T": T.tolist(), "balance_error": float(bal),
            "fine": ref.tolist(), "exact": exact.tolist(), "matrix": A.tolist(), "rhs": b.tolist()}


def q2b():
    L, N, u, rho, Gam, q, Tout = 0.5, 5, 0.1, 1.0, 0.02, 200.0, 30.0
    dx = L / N; F = rho * u; D = Gam / dx
    A = np.zeros((N, N)); b = np.zeros(N)
    for i in range(N):
        aW, aE = D + F, D
        A[i, i] = aW + aE
        if i > 0: A[i, i - 1] = -aW
        if i < N - 1: A[i, i + 1] = -aE
    # node 1: net flux q enters through the west face:  F T1 - D (T2 - T1) = q   ->  (F + D) T1 - D T2 = q
    A[0, 0] = F + D; A[0, 1] = -D; b[0] = q
    # node 5: east face is the fixed temperature Tout at distance dx/2:  (F + 3D) T5 - (F + D) T4 = 2 D Tout
    A[N - 1, N - 1] = F + 3 * D; A[N - 1, N - 2] = -(F + D); b[N - 1] = 2 * D * Tout
    T = solve(A, b)
    # global check: net flux in (q) = flux leaving at east face = F T5 + 2D (T5 - Tout)
    bal = q - (F * T[-1] + 2 * D * (T[-1] - Tout))
    lam = F / Gam; C1 = q / F; C2 = (Tout - C1) * math.exp(-lam * L)               # F T - Gam T' = q everywhere, T(L)=Tout
    xs = (np.arange(N) + 0.5) * dx; exact = C1 + C2 * np.exp(lam * xs)
    return {"dx": dx, "F": F, "D": D, "Pe": F / D, "x": xs.tolist(), "T": T.tolist(), "balance_error": float(bal), "exact": exact.tolist(),
            "matrix": A.tolist(), "rhs": b.tolist()}


if __name__ == "__main__":
    OUT["q2"] = pde_type(); OUT["q3"] = q3(); OUT["q4"] = q4()
    OUT["q1b"] = q1b("insulated"); OUT["q1b_conv"] = q1b("convective")
    OUT["q1c"] = q1c(); OUT["q2a"] = q2a(); OUT["q2b"] = q2b()
    for key in ("q2",):
        for r in OUT[key]: print(r)
    print("Q3 T =", np.round(OUT["q3"]["T"], 3), "exact =", np.round(OUT["q3"]["exact"], 3), "maxerr", round(OUT["q3"]["maxerr"], 4))
    for nm, v in OUT["q3"]["variants"].items():
        print("Q3", nm, "class =", np.round(v["class"], 3), "ghost =", np.round(v["ghost"], 3), "exact =", np.round(v["exact"], 3))
    print("Q4 class step1 =", np.round(OUT["q4"]["chist"][1], 3), "step2 =", np.round(OUT["q4"]["chist"][2], 3))
    print("Q4 r =", round(OUT["q4"]["r"], 6), "step1 =", np.round(OUT["q4"]["hist"][1], 3), "step2 =", np.round(OUT["q4"]["hist"][2], 3), "long =", np.round(OUT["q4"]["long"], 3))
    f = OUT["q1b"]; print("Q1b m2 =", round(f["m2"], 3), "T =", np.round(f["T"], 3), "Q_base =", round(f["Q_base"], 4), "Q_conv =", round(f["Q_conv"], 4), "Q_exact =", round(f["Q_exact"], 4))
    f = OUT["q1b_conv"]; print("Q1b convective tip: T =", np.round(f["T"], 3), "Q_base =", round(f["Q_base"], 4), "Q_exact =", round(f["Q_exact"], 4))
    c = OUT["q1c"]; print("Q1c Fo =", round(c["Fo"], 4), "U =", c["U"], "dt_max =", c["dt_max"], "steps:", [np.round(h, 3).tolist() for h in c["hist"][:4]])
    a = OUT["q2a"]; print("Q2a F, D, Pe =", a["F"], round(a["D"], 4), round(a["Pe"], 3), "T =", np.round(a["T"], 3), "fine =", np.round(a["fine"], 3), "exact =", np.round(a["exact"], 3), "balance err", a["balance_error"])
    b = OUT["q2b"]; print("Q2b F, D, Pe =", b["F"], round(b["D"], 4), round(b["Pe"], 3), "T =", np.round(b["T"], 3), "exact =", np.round(b["exact"], 3), "balance err", b["balance_error"])
    json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref_numbers.json"), "w"), indent=1)
