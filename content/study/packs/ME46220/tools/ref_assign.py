"""Reference numbers for the 3 CFD assignments, in the method of Dr. Lodhi's 2026 slides and the April 2025 end-sem solution.

Conventions (identical in both sources): nodes sit ON the boundaries, N nodes <-> dx = L/(N-1); a boundary node of an FVM grid is a half control volume;
a flux or insulated end uses the one-sided difference (T_end = T_prev for insulated); coefficients are not rounded.
VALIDATION FIRST: every solver below must reproduce the numbers printed in the April 2025 end-sem solution (ME46707, 40 handwritten pages) before it is used on the assignments.
Run: python -I tools/ref_assign.py   (writes tools/ref_assign.json)
"""
import json, math, os
import numpy as np
from scipy.optimize import brentq


def solve(A, b):
    A = np.array(A, float); b = np.array(b, float)
    x = np.linalg.solve(A, b)
    assert np.linalg.norm(A @ x - b) < 1e-8 * max(1, np.linalg.norm(b))
    return x


def close(a, b, tol, what):
    err = float(np.max(np.abs(np.array(a, float) - np.array(b, float))))
    assert err <= tol, f"{what}: max difference {err:.5f} > {tol}"
    return err


# ---------------------------------------------------------------- FDM steady, source q0 + beta*T, fixed T left, fixed T or flux right
def fdm_steady(L, N, k, q0, beta, T_left, flux_right_into=None, T_right=None):
    M = N + 1; dx = L / N
    A = np.zeros((M, M)); b = np.zeros(M)
    A[0, 0] = 1; b[0] = T_left
    for i in range(1, M - 1):
        A[i, i - 1] = -1; A[i, i] = 2 - beta * dx * dx / k; A[i, i + 1] = -1; b[i] = q0 * dx * dx / k
    if T_right is not None: A[-1, -1] = 1; b[-1] = T_right
    else: A[-1, -2] = -1; A[-1, -1] = 1; b[-1] = flux_right_into / k * dx
    return dx, A, b, solve(A, b)


# ---------------------------------------------------------------- FDM transient on the half slab: node 1 insulated (centre), last node fixed
def fdm_transient_half(Lh, N, alpha, dt, steps, T0, Tb, scheme):
    M = N + 1; dx = Lh / N; Fo = alpha * dt / dx**2
    T = np.full(M, float(T0)); T[-1] = Tb; hist = [T.copy()]
    if scheme == "implicit":
        A = np.zeros((M, M)); A[0, 0] = 1; A[0, 1] = -1
        for i in range(1, M - 1): A[i, i - 1] = -Fo; A[i, i] = 1 + 2 * Fo; A[i, i + 1] = -Fo
        A[-1, -1] = 1
        for _ in range(steps):
            b = T.copy(); b[0] = 0.0; b[-1] = Tb; T = solve(A, b); hist.append(T.copy())
    else:
        assert Fo <= 0.5 + 1e-12, "explicit FTCS unstable"
        for _ in range(steps):
            Tn = T.copy()
            for i in range(1, M - 1): Tn[i] = T[i] + Fo * (T[i - 1] - 2 * T[i] + T[i + 1])
            Tn[0] = Tn[1]; Tn[-1] = Tb; T = Tn; hist.append(T.copy())
    return dx, Fo, np.array(hist)


def fdm_transient_full(b, N, alpha, dt, steps, T0, Tb, scheme):
    """whole slab -b..+b, N divisions (N+1 nodes), both faces fixed at Tb. This is the layout of the assignment's 5-row table."""
    M = N + 1; dx = 2 * b / N; Fo = alpha * dt / dx**2
    T = np.full(M, float(T0)); T[0] = T[-1] = Tb; hist = [T.copy()]
    if scheme == "implicit":
        A = np.zeros((M, M)); A[0, 0] = A[-1, -1] = 1
        for i in range(1, M - 1): A[i, i - 1] = -Fo; A[i, i] = 1 + 2 * Fo; A[i, i + 1] = -Fo
        for _ in range(steps):
            rhs = T.copy(); rhs[0] = rhs[-1] = Tb; T = solve(A, rhs); hist.append(T.copy())
    else:
        assert Fo <= 0.5 + 1e-12, "explicit FTCS unstable"
        for _ in range(steps):
            Tn = T.copy()
            for i in range(1, M - 1): Tn[i] = T[i] + Fo * (T[i - 1] - 2 * T[i] + T[i + 1])
            T = Tn; hist.append(T.copy())
    return dx, Fo, np.array(hist)


def slab_series_dirichlet(x, t, b, alpha, T0, Tb, terms=200):
    s = 0.0
    for n in range(1, terms + 1):
        lb = (2 * n - 1) * math.pi / 2; lam = lb / b
        s += math.sin(lb) / lb * math.cos(lam * x) * math.exp(-alpha * lam * lam * t)
    return Tb + (T0 - Tb) * 2 * s


# ---------------------------------------------------------------- FVM steady slab with generation and convection at both end faces
def fvm_slab_conv(width, N, k, q, h, Tinf):
    M = N + 1; dx = width / N
    A = np.zeros((M, M)); b = np.zeros(M)
    A[0, 0] = k / dx + h; A[0, 1] = -k / dx; b[0] = h * Tinf + q * dx / 2
    for i in range(1, M - 1): A[i, i - 1] = -k / dx; A[i, i] = 2 * k / dx; A[i, i + 1] = -k / dx; b[i] = q * dx
    A[-1, -2] = -k / dx; A[-1, -1] = k / dx + h; b[-1] = h * Tinf + q * dx / 2
    return dx, A, b, solve(A, b)


def fvm_fin(L, N, k, Ac, h, P, Tb, Tinf):
    M = N + 1; dx = L / N
    A = np.zeros((M, M)); b = np.zeros(M)
    A[0, 0] = 1; b[0] = Tb
    for i in range(1, M - 1):
        A[i, i - 1] = -k * Ac / dx; A[i, i] = 2 * k * Ac / dx + h * P * dx; A[i, i + 1] = -k * Ac / dx; b[i] = h * P * Tinf * dx
    A[-1, -2] = -k * Ac / dx; A[-1, -1] = k * Ac / dx + h * P * dx / 2; b[-1] = h * P * Tinf * dx / 2
    T = solve(A, b); w = np.ones(M); w[0] = w[-1] = 0.5
    return dx, A, b, T, float(np.sum(w * h * P * dx * (T - Tinf)))


# ---------------------------------------------------------------- FVM unsteady, half slab 0..a (symmetry at 0, convection at a)
def fvm_unsteady(a, N, k, rho, c, h, Tinf, Ti, dt, steps, scheme):
    M = N + 1; dx = a / N; cap = rho * c * dx / dt; alpha = k / (rho * c); Fo = alpha * dt / dx**2; Bi = h * dx / k
    T = np.full(M, float(Ti)); hist = [T.copy()]
    if scheme == "implicit":
        A = np.zeros((M, M)); A[0, 0] = cap / 2 + k / dx; A[0, 1] = -k / dx
        for i in range(1, M - 1): A[i, i - 1] = -k / dx; A[i, i] = cap + 2 * k / dx; A[i, i + 1] = -k / dx
        A[-1, -2] = -k / dx; A[-1, -1] = cap / 2 + k / dx + h
        for _ in range(steps):
            b = np.concatenate([[cap / 2 * T[0]], cap * T[1:-1], [cap / 2 * T[-1] + h * Tinf]]); T = solve(A, b); hist.append(T.copy())
    else:
        assert 2 * Fo * (1 + Bi) <= 1 + 1e-12, "explicit FVM unstable"
        for _ in range(steps):
            Tn = T.copy(); Tn[0] = T[0] + 2 * Fo * (T[1] - T[0])
            for i in range(1, M - 1): Tn[i] = T[i] + Fo * (T[i - 1] - 2 * T[i] + T[i + 1])
            Tn[-1] = T[-1] + 2 * Fo * ((T[-2] - T[-1]) + Bi * (Tinf - T[-1])); T = Tn; hist.append(T.copy())
    return dx, Fo, Bi, np.array(hist)


def slab_series_conv(x, t, a, alpha, Ti, Tinf, Bi_a, terms=80):
    s = 0.0
    for n in range(1, terms + 1):
        lam = brentq(lambda z: z * math.tan(z) - Bi_a, (n - 1) * math.pi + 1e-9, (n - 1) * math.pi + math.pi / 2 - 1e-9)
        s += math.sin(lam) / (2 * lam + math.sin(2 * lam)) * math.cos(lam * x / a) * math.exp(-alpha * lam * lam * t / a**2)
    return Tinf + (Ti - Tinf) * 4 * s


# ---------------------------------------------------------------- FVM convection-diffusion (his layout), CDS / UDS
def fvm_convdiff(L, N, rho, u, Gamma, scheme, left, right, S=0.0):
    M = N + 1; dx = L / N; D = Gamma / dx; F = rho * u
    aW = D + F / 2 if scheme == "CDS" else D + F
    aE = D - F / 2 if scheme == "CDS" else D
    A = np.zeros((M, M)); b = np.zeros(M)
    for i in range(1, M - 1): A[i, i - 1] = -aW; A[i, i] = aW + aE; A[i, i + 1] = -aE; b[i] = S * dx
    if left[0] == "T": A[0, 0] = 1; b[0] = left[1]
    else: A[0, 0] = D; A[0, 1] = -D; b[0] = left[1]
    if right[0] == "T": A[-1, -1] = 1; b[-1] = right[1]
    else: A[-1, -2] = -(D + F / 2); A[-1, -1] = D + F / 2; b[-1] = S * dx / 2
    return dx, D, F, aW, aE, A, b, solve(A, b)


# ---------------------------------------------------------------- QUICK, 1-D, F > 0, nodes on boundaries, linear extrapolation next to the inlet
def fvm_quick(L, N, F, kcond, left_flux, T_right):
    M = N + 1; dx = L / N; D = kcond / dx
    A = np.zeros((M, M)); b = np.zeros(M)
    A[0, 0] = D; A[0, 1] = -D; b[0] = left_flux
    for i in range(1, M - 1):
        # face e: 6/8 T_i + 3/8 T_{i+1} - 1/8 T_{i-1};  face w: 6/8 T_{i-1} + 3/8 T_i - 1/8 T_{i-2}  (T_{-1} = 2 T_0 - T_1 next to the inlet)
        ce = {i: 6 / 8, i + 1: 3 / 8, i - 1: -1 / 8}
        if i >= 2: cw = {i - 1: 6 / 8, i: 3 / 8, i - 2: -1 / 8}
        else: cw = {i - 1: 0.5, i: 0.5}
        for j, v in ce.items(): A[i, j] += F * v
        for j, v in cw.items(): A[i, j] -= F * v
        A[i, i + 1] -= D; A[i, i] += 2 * D; A[i, i - 1] -= D
    A[-1, -1] = 1; b[-1] = T_right
    return dx, D, A, b, solve(A, b)


# ---------------------------------------------------------------- SIMPLE, 1-D duct, constant density, one outer iteration, staggered grid
def simple_duct(Aface, d, uhat, u1, Pout, Pguess=0.0):
    """faces 1..n (index 0..n-1), nodes 1..n (outlet node n has the given pressure). u_i* = uhat_i + d_i (P*_{i-1} - P*_i)."""
    n = len(Aface); m = n - 1                        # unknown nodes 1..m, unknown faces 2..n
    Pst = np.array([Pguess] * m + [Pout], float)
    ust = np.zeros(n); ust[0] = u1
    for i in range(1, n): ust[i] = uhat[i] + d[i] * (Pst[i - 1] - Pst[i])
    A = np.zeros((m, m)); b = np.zeros(m); rows = []
    for I in range(m):                                   # node I sits between face I and face I+1
        aw = Aface[I] * (d[I] if I >= 1 else 0.0); ae = Aface[I + 1] * d[I + 1]
        A[I, I] = aw + ae
        if I >= 1: A[I, I - 1] = -aw
        if I + 1 < m: A[I, I + 1] = -ae
        b[I] = Aface[I] * ust[I] - Aface[I + 1] * ust[I + 1]
        rows.append({"node": I + 1, "CAW": aw, "CAE": ae, "CAP": aw + ae, "Su": b[I]})
    Pp = solve(A, b) if m else np.array([])
    Ppf = np.concatenate([Pp, [0.0]])
    u = ust.copy()
    for i in range(1, n): u[i] = ust[i] + d[i] * (Ppf[i - 1] - Ppf[i])
    mass = [float(Aface[i] * u[i]) for i in range(n)]
    assert max(mass) - min(mass) < 1e-9, "continuity not satisfied after correction"
    return {"ustar": ust.tolist(), "rows": rows, "A": A.tolist(), "b": b.tolist(), "Pprime": Pp.tolist(), "P": (Pst[:m] + Pp).tolist(), "Pout": Pout, "u": u.tolist(), "mass": mass}


OUT = {}

# ====================== VALIDATION against the April 2025 end-sem solution (his printed numbers) ======================
# Q2(b): steady FDM, uniform source, 5 nodes: his T = 100, 125.075, 150.10, 175.075, 200
dx, A, b, T = fdm_steady(0.02, 4, 0.5, 1000.0, 0.0, 100.0, T_right=200.0)
OUT["v_q2b"] = {"mine": T.tolist(), "his": [100, 125.075, 150.10, 175.075, 200], "diff": close(T, [100, 125.075, 150.10, 175.075, 200], 0.002, "Apr25 Q2b")}
# Q2(c): transient FDM implicit, fixed 0 at left, insulated right (T6 = T5), 6 nodes, Fo = 0.5: his T = 0, 146.4, 185.62, 196.07, 198.69, 198.69
M = 6; Fo = 1e-6 * 8 / 0.004**2
A = np.zeros((M, M)); A[0, 0] = 1
for i in range(1, 5): A[i, i - 1] = -Fo; A[i, i] = 1 + 2 * Fo; A[i, i + 1] = -Fo
A[5, 4] = -1; A[5, 5] = 1
T = solve(A, np.array([0, 200, 200, 200, 200, 0.0]))
OUT["v_q2c"] = {"Fo": Fo, "mine": T.tolist(), "his": [0, 146.4, 185.62, 196.07, 198.69, 198.69], "diff": close(T, [0, 146.4, 185.62, 196.07, 198.69, 198.69], 0.02, "Apr25 Q2c")}
# Q3(b): steady FVM, uniform source, fixed ends: his T = 100, 575, 800, 775, 500
dx, A, b, T = fdm_steady(1.0, 4, 5.0, 20000.0, 0.0, 100.0, T_right=500.0)
OUT["v_q3b"] = {"mine": T.tolist(), "his": [100, 575, 800, 775, 500], "diff": close(T, [100, 575, 800, 775, 500], 1e-6, "Apr25 Q3b")}
# Q3(c): transient FVM, the end node uses the FULL capacity term (his row -T5 + 3 T6 = 2 T6^0): his T = 0, 146.41, 185.64, 196.15, 198.95, 199.65
A = np.zeros((6, 6)); A[0, 0] = 1
for i in range(1, 5): A[i, i - 1] = -1; A[i, i] = 4; A[i, i + 1] = -1
A[5, 4] = -1; A[5, 5] = 3
T = solve(A, np.array([0, 400, 400, 400, 400, 400.0]))
OUT["v_q3c"] = {"mine": T.tolist(), "his": [0, 146.41, 185.64, 196.15, 198.95, 199.65], "diff": close(T, [0, 146.41, 185.64, 196.15, 198.95, 199.65], 0.02, "Apr25 Q3c")}
# Q4(b) CDS and Q4(c) UDS: L = 2, rho u = 2, Gamma = 0.8, phi 1 -> 0, 5 CVs
r = fvm_convdiff(2.0, 5, 1.0, 2.0, 0.8, "CDS", ("T", 1.0), ("T", 0.0)); T = r[-1]
OUT["v_q4b"] = {"mine": T.tolist(), "his": [1, 0.992, 0.966, 0.892, 0.669, 0], "diff": close(T, [1, 0.992, 0.966, 0.892, 0.669, 0], 0.002, "Apr25 Q4b")}
r = fvm_convdiff(2.0, 5, 1.0, 2.0, 0.8, "UDS", ("T", 1.0), ("T", 0.0)); T = r[-1]
OUT["v_q4c"] = {"mine": T.tolist(), "his": [1, 0.967, 0.903, 0.775, 0.516, 0], "diff": close(T, [1, 0.967, 0.903, 0.775, 0.516, 0], 0.002, "Apr25 Q4c")}
# Q5(b) and Q5(c): SIMPLE
s = simple_duct([1, 1, 1], [0, 2.5, 7.5], [0, 5, 5], 15.0, 10.0)
OUT["v_q5b"] = {"mine": {"P": s["P"], "u": s["u"], "ustar": s["ustar"]}, "his": {"P": [15.33, 11.33], "u": [15, 15, 15], "ustar": [15, 5, -70]},
                "diff": max(close(s["P"], [15.33, 11.33], 0.01, "Apr25 Q5b P"), close(s["u"], [15, 15, 15], 1e-9, "Apr25 Q5b u"), close(s["ustar"], [15, 5, -70], 1e-9, "Apr25 Q5b u*"))}
s = simple_duct([1, 1, 1, 1], [0, 1, 1, 1], [0, 8, 11, 7], 10.0, 0.0)
OUT["v_q5c"] = {"mine": {"P": s["P"], "u": s["u"]}, "his": {"P": [4, 2, 3], "u": [10, 10, 10, 10]},
                "diff": max(close(s["P"], [4, 2, 3], 1e-9, "Apr25 Q5c P"), close(s["u"], [10] * 4, 1e-9, "Apr25 Q5c u"))}

# ====================== ASSIGNMENT 1 ======================
# Q2: L = 0.2 m, generation 1000 - 5T, T(0) = 300, heater 1000 W/m2 at x = 0.2, k = 1, 5 nodes
dx, A, b, T = fdm_steady(0.2, 4, 1.0, 1000.0, -5.0, 300.0, flux_right_into=1000.0)
x = np.linspace(0, 0.2, 5); ana = 232 * np.exp(math.sqrt(5) * x) - 132 * np.exp(-math.sqrt(5) * x) + 200
assert abs(-math.sqrt(5) * (232 + 132) + 814) < 0.1 and abs(math.sqrt(5) * (232 * math.exp(math.sqrt(5) * 0.2) + 132 * math.exp(-math.sqrt(5) * 0.2)) - 1000) < 0.2
OUT["a1q2"] = {"dx": dx, "A": A.tolist(), "b": b.tolist(), "x": x.tolist(), "T": T.tolist(), "ana": ana.tolist(), "flux0_num": float(-1.0 * (T[1] - T[0]) / dx), "flux0_ana": -814.0}
# Q2 case 1 (uniform generation 1000 W/m3; his notebook version of the assignment): T = -500 x^2 + 1200 x + 300, q(0) = -1200
dx, A, b, T = fdm_steady(0.2, 4, 1.0, 1000.0, 0.0, 300.0, flux_right_into=1000.0)
x = np.linspace(0, 0.2, 5); ana = -500 * x**2 + 1200 * x + 300
OUT["a1q2_case1"] = {"A": A.tolist(), "b": b.tolist(), "x": x.tolist(), "T": T.tolist(), "ana": ana.tolist(), "flux0_num": float(-(T[1] - T[0]) / dx), "flux0_ana": -1200.0}
# Q3: slab 2b = 10 mm, whole slab -b..b, 4 divisions (5 nodes, dx = 2.5 mm), T0 = 30, Tb = 250; dt = 32.5 s = the explicit limit Fo = 0.5, used for both schemes
alpha = 0.25 / (1300 * 2000.0); b_ = 0.005; dt3 = 32.5
xs = np.linspace(-b_, b_, 5)
anaH = [[slab_series_dirichlet(xx, s_ * dt3, b_, alpha, 30.0, 250.0) for xx in xs] for s_ in range(5)]
anaH[0] = [250.0, 30.0, 30.0, 30.0, 250.0]                 # t = 0: exact initial state (the series is not converged at t = 0)
for name in ("explicit", "implicit"):
    dx, Fo, H = fdm_transient_full(b_, 4, alpha, dt3, 4, 30.0, 250.0, name)
    OUT[f"a1q3_{name}"] = {"dx": dx, "Fo": Fo, "dt": dt3, "x": xs.tolist(), "hist": H.tolist(), "ana": anaH, "alpha": alpha}
# the half-slab layout of MST-1 Q4 (dx = 1.25 mm, insulated centre) for reference
dxh, Foh, Hh = fdm_transient_half(b_, 4, alpha, 16.25, 4, 30.0, 250.0, "implicit")
OUT["a1q3_half_implicit"] = {"dx": dxh, "Fo": Foh, "dt": 16.25, "hist": Hh.tolist()}

# ====================== ASSIGNMENT 2 ======================
# Q1: slab width 2a = 0.2, 4 CVs, nodes x = 0..0.2 from the left face; ambient 20, h = 20, k = 2, generation 20000
dx, A, b, T = fvm_slab_conv(0.2, 4, 2.0, 20000.0, 20.0, 20.0)
xc = np.linspace(-0.1, 0.1, 5); ana = 170 - 5000 * xc**2
OUT["a2q1"] = {"dx": dx, "A": A.tolist(), "b": b.tolist(), "x_left": np.linspace(0, 0.2, 5).tolist(), "x_centre": xc.tolist(), "T": T.tolist(), "ana": ana.tolist(), "diff": close(T, ana, 1e-6, "A2Q1 vs analytical")}
# Q2: fin = MST-2 Q1(b); analytical uses cosh (the printed 'cos' is a typo)
dxf, A, b, T, Q = fvm_fin(0.02, 4, 45.0, 0.2 * 0.002, 15.0, 0.4, 225.0, 25.0)
m = math.sqrt(15.0 * 0.4 / (45.0 * 0.2 * 0.002)); xf = np.linspace(0, 0.02, 5)
anaf = 25 + 200 * np.cosh(m * (0.02 - xf)) / np.cosh(m * 0.02)
OUT["a2q2"] = {"x": xf.tolist(), "T": T.tolist(), "ana": anaf.tolist(), "m": m, "Q": Q, "Q_ana": math.sqrt(15 * 0.4 * 45 * 0.2 * 0.002) * 200 * math.tanh(m * 0.02),
               "ana_cos_typo": (25 + 200 * np.cos(m * (0.02 - xf)) / np.cos(m * 0.02)).tolist()}
# Q3: unsteady FVM, half slab a = 0.1, 4 CVs, dt = 2.5 s for both schemes
for scheme in ("explicit", "implicit"):
    dx, Fo, Bi, H = fvm_unsteady(0.1, 4, 2.0, 1000.0, 20.0, 20.0, 20.0, 120.0, 2.5, 4, scheme)
    xs = np.linspace(0, 0.1, 5)
    anaH = [[slab_series_conv(xx, s_ * 2.5, 0.1, 2.0 / 20000.0, 120.0, 20.0, 20.0 * 0.1 / 2.0) for xx in xs] for s_ in range(5)]
    anaH[0] = [120.0] * 5                           # t = 0: exact initial state (the series is not converged at t = 0)
    OUT[f"a2q3_{scheme}"] = {"dx": dx, "Fo": Fo, "Bi": Bi, "dt": 2.5, "x": xs.tolist(), "hist": H.tolist(), "ana": anaH}

# ====================== ASSIGNMENT 3 ======================
# Q1: CDS, L = 0.6, u = 0.4, rho = 1.1, Gamma = 0.08, T(0) = 200, dT/dx = 0 at L, generation 40, 4 CVs
dx, D, F, aW, aE, A, b, T = fvm_convdiff(0.6, 4, 1.1, 0.4, 0.08, "CDS", ("T", 200.0), ("insulated",), S=40.0)
x = np.linspace(0, 0.6, 5); rho, u, G, L, q = 1.1, 0.4, 0.08, 0.6, 40.0
ana = 200 + q / (rho * u) * x + q * G / (rho * u) ** 2 * (math.exp(-rho * u * L / G) - np.exp(rho * u * (x - L) / G))
OUT["a3q1"] = {"dx": dx, "D": D, "F": F, "aW": aW, "aE": aE, "A": A.tolist(), "b": b.tolist(), "x": x.tolist(), "T": T.tolist(), "ana": ana.tolist()}
# Q2: UDS, L = 0.5, u = 0.1, rho = 1, Gamma = 0.02, heating 200 at x = 0, T(L) = 30, 4 CVs
dx, D, F, aW, aE, A, b, T = fvm_convdiff(0.5, 4, 1.0, 0.1, 0.02, "UDS", ("flux", 200.0), ("T", 30.0))
x = np.linspace(0, 0.5, 5); ana = 30 + 200 / (1.0 * 0.1) * (math.exp(0.1 * 0.5 / 0.02) - np.exp(0.1 * x / 0.02))
OUT["a3q2"] = {"dx": dx, "D": D, "F": F, "aW": aW, "aE": aE, "A": A.tolist(), "b": b.tolist(), "x": x.tolist(), "T": T.tolist(), "ana": ana.tolist()}
# Q3: QUICK, L = 0.2, u = 0.05, rho = 1, cp = 1000, k = 0.025, heating 500 at x = 0, T(L) = 320 K, 4 CVs; energy equation x cp so F = rho u cp, D = k/dx
F = 1.0 * 0.05 * 1000.0
dx, D, A, b, T = fvm_quick(0.2, 4, F, 0.025, 500.0, 320.0)
dxu, Du, Fu, aWu, aEu, Au, bu, Tu = fvm_convdiff(0.2, 4, 1.0 * 1000.0, 0.05, 0.025, "UDS", ("flux", 500.0), ("T", 320.0))
OUT["a3q3"] = {"dx": dx, "F": F, "D": D, "A": A.tolist(), "b": b.tolist(), "T": T.tolist(), "T_uds": Tu.tolist(), "x": np.linspace(0, 0.2, 5).tolist(), "Pe_cell": F / D}
# Q4, Q5, Q6: SIMPLE (pressure guess P* = 0 at the unknown nodes, as in his worked example)
OUT["a3q4"] = simple_duct([1, 1, 1], [0, 2.5, 7.5], [0, 5, 5], 15.0, 10.0)
OUT["a3q5"] = simple_duct([1, 1, 1, 1], [0, 1.0, 1.0, 1.0], [0, 8, 11, 7], 10.0, 0.0)            # d is not printed in the assignment; 1.0 is his April 2025 value for this same problem
OUT["a3q6"] = simple_duct([0.1, 0.08, 0.06], [0, 1.5, 2.0], [0, 6, 7], 5.0, 50.0)
OUT["a3q5_d_other"] = {str(dd): simple_duct([1, 1, 1, 1], [0, dd, dd, dd], [0, 8, 11, 7], 10.0, 0.0) for dd in (0.5, 2.0, 2.5)}

json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref_assign.json"), "w"), indent=1)
if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True, linewidth=150)
    print("VALIDATION against the April 2025 solution (largest difference):")
    for k_ in ("v_q2b", "v_q2c", "v_q3b", "v_q3c", "v_q4b", "v_q4c", "v_q5b", "v_q5c"): print(f"  {k_}: {OUT[k_]['diff']:.5f}")
    a = OUT["a1q2"]; print("A1Q2 T", np.array(a["T"]), "ana", np.array(a["ana"]), "flux0", a["flux0_num"], a["flux0_ana"])
    for n in ("explicit", "implicit"):
        a = OUT[f"a1q3_{n}"]; print("A1Q3", n, "Fo", a["Fo"], "dt", a["dt"]); print(np.array(a["hist"])[:5]); print(np.array(a["ana"])[:5])
    a = OUT["a2q1"]; print("A2Q1 T", np.array(a["T"]), "ana", np.array(a["ana"]))
    a = OUT["a2q2"]; print("A2Q2 T", np.array(a["T"]), "ana", np.array(a["ana"]), "Q", a["Q"], a["Q_ana"], "m", a["m"])
    for n in ("explicit", "implicit"):
        a = OUT[f"a2q3_{n}"]; print("A2Q3", n, "Fo", a["Fo"], "Bi", a["Bi"]); print(np.array(a["hist"])[:5]); print(np.array(a["ana"])[:5])
    for n in ("a3q1", "a3q2"):
        a = OUT[n]; print(n, "D", a["D"], "F", a["F"], "T", np.array(a["T"]), "ana", np.array(a["ana"]))
    a = OUT["a3q3"]; print("A3Q3 QUICK T", np.array(a["T"]), "UDS", np.array(a["T_uds"]), "cell Pe", a["Pe_cell"])
    for n in ("a3q4", "a3q5", "a3q6"):
        a = OUT[n]; print(n, "u*", a["ustar"], "P'", np.array(a["Pprime"]), "P", np.array(a["P"]), "u", np.array(a["u"]))
