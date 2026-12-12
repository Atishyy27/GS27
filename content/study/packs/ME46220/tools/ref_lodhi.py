"""Reference numbers for the CFD MST questions in Dr. M. S. Lodhi's method (his file ME46207_MST Paper Solution.pdf, 75 slides).

His conventions, read from the slides:
  - N equally spaced divisions / control volumes give N+1 nodes, dx = L/N.
  - Nodes sit ON the boundaries. A boundary node is a half control volume (width dx/2); T1 = value if the end is fixed.
  - FDM flux or insulated ends: first-order one-sided difference, T1 - T2 = 0 for insulated; (T_end - T_prev)/dx = dT/dx.
  - FVM tables: C_AW, C_AE, C_AP, S_u. D = Gamma/dx, F = rho*u. Convection-diffusion inlet flux (UDS): D (T1 - T2) = q.
  - Fin perimeter P = 2b (thickness ignored). Unsteady slab of width 2a: solved on half (0..a) by symmetry.
VALIDATION: every solver below must first reproduce the numbers printed on his slides, for his parameters; the asserts below fail otherwise.
Run: python -I tools/ref_lodhi.py   (writes tools/ref_lodhi.json)
"""
import json, math, os
import numpy as np


def solve(A, b):
    A = np.array(A, float); b = np.array(b, float)
    x = np.linalg.solve(A, b)
    assert np.linalg.norm(A @ x - b) < 1e-8 * max(1, np.linalg.norm(b))
    return x


def close(a, b, tol, what):
    a = np.array(a, float); b = np.array(b, float)
    err = float(np.max(np.abs(a - b)))
    assert err <= tol, f"{what}: max difference {err:.4f} > {tol}"
    return err


# ------------------------------------------------------------------ FDM steady with source q0 + beta*T, flux or fixed ends
def fdm_steady(L, N, k, q0, beta, T_left, flux_right_into=None, T_right=None):
    M = N + 1; dx = L / N
    A = np.zeros((M, M)); b = np.zeros(M)
    A[0, 0] = 1; b[0] = T_left
    for i in range(1, M - 1):
        A[i, i - 1] = -1; A[i, i] = 2 - beta * dx * dx / k; A[i, i + 1] = -1; b[i] = q0 * dx * dx / k
    if T_right is not None:
        A[-1, -1] = 1; b[-1] = T_right
    else:                                               # (T_M - T_{M-1})/dx = dT/dx, with dT/dx = +q_in/k at the right end
        A[-1, -2] = -1; A[-1, -1] = 1; b[-1] = flux_right_into / k * dx
    return A, b, solve(A, b)


# ------------------------------------------------------------------ FDM transient, theta=1 (fully implicit), insulated left, fixed right
def fdm_implicit(L, N, alpha, dt, steps, T0, T_right):
    M = N + 1; dx = L / N; Fo = alpha * dt / dx**2
    A = np.zeros((M, M))
    A[0, 0] = 1; A[0, 1] = -1
    for i in range(1, M - 1):
        A[i, i - 1] = -Fo; A[i, i] = 1 + 2 * Fo; A[i, i + 1] = -Fo
    A[-1, -1] = 1
    T = np.full(M, float(T0)); T[-1] = T_right; hist = [T.copy()]
    for _ in range(steps):
        b = T.copy(); b[0] = 0.0; b[-1] = T_right
        T = solve(A, b); hist.append(T.copy())
    return Fo, A, np.array(hist)


# ------------------------------------------------------------------ FVM fin (his table)
def fvm_fin(L, N, k, Ac, h, P, Tb, Tinf):
    M = N + 1; dx = L / N
    A = np.zeros((M, M)); b = np.zeros(M)
    A[0, 0] = 1; b[0] = Tb
    for i in range(1, M - 1):
        A[i, i - 1] = -k * Ac / dx; A[i, i] = 2 * k * Ac / dx + h * P * dx; A[i, i + 1] = -k * Ac / dx; b[i] = h * P * Tinf * dx
    A[-1, -2] = -k * Ac / dx; A[-1, -1] = k * Ac / dx + h * P * dx / 2; b[-1] = h * P * Tinf * dx / 2   # insulated tip, half CV
    T = solve(A, b)
    w = np.ones(M); w[0] = w[-1] = 0.5
    Q = float(np.sum(w * h * P * dx * (T - Tinf)))           # all heat leaves by convection, half weights at the two end CVs
    Q_cond = k * Ac * (T[0] - T[1]) / dx + h * P * dx / 2 * (T[0] - Tinf)
    return dx, A, b, T, Q, Q_cond


def fin_exact(L, k, Ac, h, P, Tb, Tinf):
    m = math.sqrt(h * P / (k * Ac))
    return math.sqrt(h * P * k * Ac) * (Tb - Tinf) * math.tanh(m * L)


# ------------------------------------------------------------------ FVM unsteady slab, half domain 0..a (symmetry at x=0, convection at x=a)
def fvm_unsteady_implicit(a, N, k, rho, c, h, Tinf, Ti, dt, steps):
    M = N + 1; dx = a / N; cap = rho * c * dx / dt
    A = np.zeros((M, M))
    A[0, 0] = cap / 2 + k / dx; A[0, 1] = -k / dx
    for i in range(1, M - 1):
        A[i, i - 1] = -k / dx; A[i, i] = cap + 2 * k / dx; A[i, i + 1] = -k / dx
    A[-1, -2] = -k / dx; A[-1, -1] = cap / 2 + k / dx + h
    T = np.full(M, float(Ti)); hist = [T.copy()]
    for _ in range(steps):
        b = np.concatenate([[cap / 2 * T[0]], cap * T[1:-1], [cap / 2 * T[-1] + h * Tinf]])
        T = solve(A, b); hist.append(T.copy())
    return dx, A, np.array(hist)


def fvm_unsteady_explicit(a, N, k, rho, c, h, Tinf, Ti, dt, steps):
    M = N + 1; dx = a / N; alpha = k / (rho * c); Fo = alpha * dt / dx**2; Bi = h * dx / k
    T = np.full(M, float(Ti)); hist = [T.copy()]
    for _ in range(steps):
        Tn = T.copy()
        Tn[0] = T[0] + 2 * Fo * (T[1] - T[0])
        for i in range(1, M - 1): Tn[i] = T[i] + Fo * (T[i - 1] - 2 * T[i] + T[i + 1])
        Tn[-1] = T[-1] + 2 * Fo * ((T[-2] - T[-1]) + Bi * (Tinf - T[-1]))
        T = Tn; hist.append(T.copy())
    stable = (1 - 2 * Fo) >= -1e-12 and (1 - 2 * Fo * (1 + Bi)) >= -1e-12
    return dx, Fo, Bi, stable, np.array(hist)


# ------------------------------------------------------------------ FVM convection-diffusion (his layout)
def fvm_convdiff(L, N, rho, u, Gamma, scheme, left, right, S=0.0):
    M = N + 1; dx = L / N; D = Gamma / dx; F = rho * u
    aW = D + F / 2 if scheme == "CDS" else D + F
    aE = D - F / 2 if scheme == "CDS" else D
    A = np.zeros((M, M)); b = np.zeros(M)
    for i in range(1, M - 1):
        A[i, i - 1] = -aW; A[i, i] = aW + aE; A[i, i + 1] = -aE; b[i] = S * dx
    if left[0] == "T": A[0, 0] = 1; b[0] = left[1]
    else:                                              # prescribed diffusive flux q at the inlet node (his UDS slide): D (T1 - T2) = q
        A[0, 0] = D; A[0, 1] = -D; b[0] = left[1]
    if right[0] == "T": A[-1, -1] = 1; b[-1] = right[1]
    else:                                              # insulated outlet, half CV, CDS: -(D+F/2) T_{M-1} + (D+F/2) T_M = S dx/2
        A[-1, -2] = -(D + F / 2); A[-1, -1] = D + F / 2; b[-1] = S * dx / 2
    return dx, D, F, A, b, solve(A, b)


OUT = {}

# ================== VALIDATION 1: his printed numbers, his parameters ==================
# Q3 as printed (6 nodes, flux enters from the heater). His slide values carry hand-rounding of up to ~0.35 K.
A, b, T = fdm_steady(0.5, 5, 1.0, 1273.0, -1.0, 373.0, flux_right_into=1000.0)
OUT["check_q3"] = {"mine": T.tolist(), "his": [373, 497.40, 614.05, 724.08, 828.52, 928.52], "maxdiff": close(T, [373, 497.40, 614.05, 724.08, 828.52, 928.52], 0.40, "Q3")}
alpha = 0.25 / (1300 * 2000)
Fo, A, H = fdm_implicit(0.005, 5, alpha, 10.40, 1, 30.0, 250.0)       # his Q4: dx = 1 mm, dt = 10.40 s
OUT["check_q4"] = {"mine": H[1].tolist(), "his": [36.47, 36.47, 42.94, 62.36, 114.12, 250], "maxdiff": close(H[1], [36.47, 36.47, 42.94, 62.36, 114.12, 250], 0.02, "Q4")}
dx, A, b, T, Q, Qc = fvm_fin(0.02, 5, 45.0, 0.2 * 0.002, 15.0, 0.4, 225.0, 25.0)   # his fin: 5 CVs, P = 2b = 0.4
# his coefficients (4.5, 9.024, 4.512, S_u 0.6 and 0.3) must be mine exactly; his printed temperatures come from the system he normalised
# by 4.5 and ROUNDED (2.005, 0.133, 1.002, 0.0666), which drifts up to ~1.5 K from the exact solution of the same equations.
close([A[1, 0], A[1, 1], A[5, 5], b[1], b[5]], [-4.5, 9.024, 4.512, 0.6, 0.3], 1e-9, "fin coefficients")
Ar = np.zeros((6, 6)); br = np.zeros(6); Ar[0, 0] = 1; br[0] = 225
for i in range(1, 5): Ar[i, i - 1] = -1; Ar[i, i] = 2.005; Ar[i, i + 1] = -1; br[i] = 0.133
Ar[5, 4] = -1; Ar[5, 5] = 1.002; br[5] = 0.0666
Trnd = solve(Ar, br)
OUT["check_fin"] = {"mine_exact": T.tolist(), "his_rounded_system": Trnd.tolist(), "his": [225, 220.86, 217.69, 215.48, 214.20, 213.85],
                    "maxdiff_rounded_system": close(Trnd, [225, 220.86, 217.69, 215.48, 214.20, 213.85], 0.15, "fin (his rounded system)"),
                    "rounding_drift": float(np.max(np.abs(T - np.array([225, 220.86, 217.69, 215.48, 214.20, 213.85]))))}
dx, A, H = fvm_unsteady_implicit(0.10, 5, 2.0, 1000.0, 20.0, 20.0, 20.0, 120.0, 4.0, 1)   # his Q1(c): implicit, dt = 4 s, 5 CVs
OUT["check_q1c"] = {"mine": H[1].tolist(), "his": [119.75, 119.62, 119.12, 117.78, 114.20, 104.82], "maxdiff": close(H[1], [119.75, 119.62, 119.12, 117.78, 114.20, 104.82], 0.02, "Q1c")}
dx, D, F, A, b, T = fvm_convdiff(0.5, 5, 1.0, 0.4, 0.08, "CDS", ("T", 200.0), ("insulated",), S=40.0)
# slide 64 prints T4 = 224.55, but the exact solution of his own printed system (and of mine) is 224.355: a typo on his slide. All other nodes agree to 0.006.
his_q2a = [200, 208.96, 217.23, 224.55, 229.55, 231.55]; keep = [0, 1, 2, 4, 5]
OUT["check_q2a"] = {"mine": T.tolist(), "his": his_q2a, "maxdiff": close(T[keep], np.array(his_q2a)[keep], 0.02, "Q2a (without the typo)"),
                    "his_T4_typo": his_q2a[3], "exact_T4": float(T[3])}
assert abs(T[3] - 224.3552) < 1e-3
dx, D, F, A, b, T = fvm_convdiff(0.5, 5, 1.0, 0.1, 0.02, "UDS", ("flux", 200.0), ("T", 30.0))
OUT["check_q2b"] = {"mine": T.tolist(), "his": [13217.5, 12217.5, 10717.5, 8467.5, 5092.5, 30], "maxdiff": close(T, [13217.5, 12217.5, 10717.5, 8467.5, 5092.5, 30], 0.6, "Q2b")}

# ================== RESULTS FOR THE 2026 PAPER'S OWN PARAMETERS ==================
# Q3: the paper says "5 equally spaced node points"; the lecturer solves it with 5 divisions = 6 nodes. Both are given.
A6, b6, T6 = fdm_steady(0.5, 5, 1.0, 1273.0, -1.0, 373.0, flux_right_into=1000.0)
A5, b5, T5 = fdm_steady(0.5, 4, 1.0, 1273.0, -1.0, 373.0, flux_right_into=1000.0)
A6l, b6l, T6l = fdm_steady(0.5, 5, 1.0, 1273.0, -1.0, 373.0, flux_right_into=-1000.0)
OUT["q3"] = {"six_nodes": {"x": np.linspace(0, 0.5, 6).tolist(), "T": T6.tolist(), "A": A6.tolist(), "b": b6.tolist(), "his_printed": [373, 497.40, 614.05, 724.08, 828.52, 928.52]},
             "five_nodes": {"x": np.linspace(0, 0.5, 5).tolist(), "T": T5.tolist(), "A": A5.tolist(), "b": b5.tolist()},
             "leaves_six_nodes": T6l.tolist()}
# Q4: dx = 1.25 mm, dt = 16.25 s -> 4 divisions, 5 nodes, Fo = 1
Fo, A, H = fdm_implicit(0.005, 4, alpha, 16.25, 6, 30.0, 250.0)
OUT["q4"] = {"Fo": Fo, "alpha": alpha, "A": A.tolist(), "hist": H.tolist(), "dt": 16.25}
# Q1(b): fin, 4 CVs -> 5 nodes; P = 2b as in the lecturer's solution
dx, A, b, T, Q, Qc = fvm_fin(0.02, 4, 45.0, 0.2 * 0.002, 15.0, 0.4, 225.0, 25.0)
OUT["q1b"] = {"dx": dx, "A": A.tolist(), "b": b.tolist(), "T": T.tolist(), "Q": Q, "Q_cond": Qc, "Q_exact": fin_exact(0.02, 45.0, 0.2 * 0.002, 15.0, 0.4, 225.0, 25.0),
              "x": (np.arange(5) * dx).tolist(), "P": 0.4}
dx, A, b, T2, Q2, _ = fvm_fin(0.02, 4, 45.0, 0.2 * 0.002, 15.0, 0.404, 225.0, 25.0)
OUT["q1b_Pfull"] = {"T": T2.tolist(), "Q": Q2, "P": 0.404}
# Q1(c): paper says fully EXPLICIT, 4 CVs, no dt: half slab 0..a, dx = a/4 = 0.025, 5 nodes. dt from stability: 2 Fo (1 + Bi) <= 1
a_, k_, rho_, c_, h_ = 0.10, 2.0, 1000.0, 20.0, 20.0
dxc = a_ / 4; alpha_c = k_ / (rho_ * c_); Bi = h_ * dxc / k_
Fo_max = 1 / (2 * (1 + Bi)); dt_max = Fo_max * dxc**2 / alpha_c
runs = {}
for label, dt in (("dt=2.5", 2.5), ("dt=3.125", 3.125)):
    dx_, Fo_, Bi_, stable, H = fvm_unsteady_explicit(a_, 4, k_, rho_, c_, h_, 20.0, 120.0, dt, 6)
    runs[label] = {"dt": dt, "Fo": Fo_, "stable": bool(stable), "hist": H.tolist()}
OUT["q1c"] = {"dx": dxc, "alpha": alpha_c, "Bi": Bi, "Fo_max": Fo_max, "dt_max": dt_max, "runs": runs}
# Q2(a), Q2(b): the paper's own problems = the lecturer's solved problems
dx, D, F, A, b, T = fvm_convdiff(0.5, 5, 1.0, 0.4, 0.08, "CDS", ("T", 200.0), ("insulated",), S=40.0)
OUT["q2a"] = {"dx": dx, "D": D, "F": F, "A": A.tolist(), "b": b.tolist(), "T": T.tolist(), "x": np.linspace(0, 0.5, 6).tolist()}
dx, D, F, A, b, T = fvm_convdiff(0.5, 5, 1.0, 0.1, 0.02, "UDS", ("flux", 200.0), ("T", 30.0))
OUT["q2b"] = {"dx": dx, "D": D, "F": F, "A": A.tolist(), "b": b.tolist(), "T": T.tolist(), "x": np.linspace(0, 0.5, 6).tolist()}
# Q2 (PDE type), unchanged
OUT["q2"] = [{"case": c, "M2": m2, "disc": 4 * (2 * m2 - 1)} for c, m2 in (("subsonic M=1/2", 0.25), ("sonic M=1/sqrt2", 0.5), ("supersonic M=sqrt2", 2.0))]

json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref_lodhi.json"), "w"), indent=1)
if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True, linewidth=140)
    print("VALIDATION against his printed numbers (max difference):")
    for key in ("check_q3", "check_q4", "check_q1c", "check_q2a", "check_q2b"):
        print(f"  {key}: {OUT[key]['maxdiff']:.4f}")
    print(f"  check_fin: his rounded system within {OUT['check_fin']['maxdiff_rounded_system']:.3f}; exact solution drifts {OUT['check_fin']['rounding_drift']:.2f} from his printed values")
    print("Q3 six nodes:", np.round(OUT["q3"]["six_nodes"]["T"], 2), "| five nodes:", np.round(OUT["q3"]["five_nodes"]["T"], 2))
    print("Q4 step1:", np.round(OUT["q4"]["hist"][1], 2), "step2:", np.round(OUT["q4"]["hist"][2], 2), "Fo", OUT["q4"]["Fo"])
    print("Q1b T:", np.round(OUT["q1b"]["T"], 3), "Q:", round(OUT["q1b"]["Q"], 3), "Qcond:", round(OUT["q1b"]["Q_cond"], 3), "exact:", round(OUT["q1b"]["Q_exact"], 3))
    print("Q1c: Bi", OUT["q1c"]["Bi"], "Fo_max", round(OUT["q1c"]["Fo_max"], 4), "dt_max", round(OUT["q1c"]["dt_max"], 3))
    for k_, v in OUT["q1c"]["runs"].items(): print("  ", k_, "stable", v["stable"], "step1", np.round(v["hist"][1], 3), "step2", np.round(v["hist"][2], 3))
    print("Q2a:", np.round(OUT["q2a"]["T"], 2), "| Q2b:", np.round(OUT["q2b"]["T"], 1))
