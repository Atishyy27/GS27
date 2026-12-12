"""Reference answers for every DS/ML numerical, computed with numpy (Opus, 1 Dec 2026).
Writes ref-answers.json next to SPEC.md. Solution writers must match these numbers; build checks use them too."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
R = {}


def r(x, n=4):
    return [round(float(v), n) for v in np.ravel(x)]


def ls(id_, A, b):
    A, b = np.array(A, float), np.array(b, float)
    AtA, Atb = A.T @ A, A.T @ b
    x = np.linalg.solve(AtA, Atb)
    e = b - A @ x
    R[id_] = {"AtA": r(AtA), "Atb": r(Atb), "x": r(x), "residual": r(e), "error_norm_sq": round(float(e @ e), 4)}


ls("22-1a", [[4, 0], [0, 2], [1, 1]], [2, 0, 11])
ls("m26-3", [[4, 0], [0, 2], [1, 1]], [2, 0, 11])
ls("25-1a", [[1, -2], [-1, 2], [0, 3], [2, 5]], [3, 1, -4, 2])
ls("23-1a", [[1, -2], [-1, 2], [0, 3], [2, 5]], [3, 1, -4, 2])
ls("24-1b", [[1, 3], [3, -1], [2, 2]], [-2, 4, 1])


def eig(id_, A):
    A = np.array(A, float)
    w, v = np.linalg.eig(A)
    o = np.argsort(-w)
    w, v = w[o], v[:, o]
    # scale eigenvectors so the last nonzero comp is 1 for readability
    vs = [list(np.round(v[:, i] / v[np.argmax(np.abs(v[:, i])), i], 4)) for i in range(len(w))]
    R[id_] = {"char_poly": f"l^2 - {np.trace(A):g} l + {np.linalg.det(A):.4g} = 0", "eigenvalues": r(w),
              "eigenvectors_scaled": vs, "trace": float(np.trace(A)), "det": round(float(np.linalg.det(A)), 4)}


eig("22-1b", [[8, 7], [2, 3]])
eig("m26-1", [[2, 3], [2, 1]])

# projection 23-1b
X = np.array([1, 2, 3.]); v1 = np.array([1, -1, -2.]); v2 = np.array([2, 0, 1.])
V = np.column_stack([v1, v2]); c = np.linalg.solve(V.T @ V, V.T @ X); p = V @ c
R["23-1b"] = {"v1.v2": float(v1 @ v2), "coeffs_c1_c2": r(c), "projection": r(p), "error_vector": r(X - p),
              "note": "v1 and v2 are orthogonal, so p = (X.v1/v1.v1) v1 + (X.v2/v2.v2) v2 = (-7/6) v1 + 1 v2"}


def svd(id_, A):
    A = np.array(A, float)
    AtA = A.T @ A
    w, V = np.linalg.eigh(AtA)
    o = np.argsort(-w); w, V = w[o], V[:, o]
    s = np.sqrt(np.clip(w, 0, None))
    U = A @ V / s
    R[id_] = {"AtA": r(AtA), "eig_AtA": r(w), "singular_values": r(s), "V_columns": r(V.T), "U_columns(Av/s)": r(U.T),
              "reconstruct_ok": bool(np.allclose(U @ np.diag(s) @ V.T, A)),
              "note": "thin SVD A = U S V^T; V from eigenvectors of A^T A, u_i = A v_i / sigma_i; signs of a (u_i, v_i) pair may both flip"}


svd("24-1a", [[2, 1], [1, 0], [0, 1]])
svd("25-1b", [[3, 1], [2, 2], [1, 3]])

# hypothesis tests
from math import sqrt
R["22-2a"] = {"z": round((121 - 112) / (8 * sqrt(1 / 10 + 1 / 10)), 4), "H1": "mu1 > mu2 (one-tailed, new ingredient reduces time)",
              "z_crit_0.05_one_tailed": 1.645, "p_value": round(1 - 0.994132, 6), "decision": "reject H0: new ingredient reduces drying time"}
R["23-2a"] = {"z": round((51.3 - 50) / (2 / sqrt(25)), 4), "z_crit": 1.96, "decision": "reject H0 (two-tailed): mean burning rate is not 50 cm/s"}
R["24-2a"] = {"chi2": round(19 * 0.0153 / 0.01, 4), "chi2_crit": 30.14, "decision": "fail to reject H0: no strong evidence the variance exceeds 0.01 (upper-tailed test)"}
R["25-2a"] = {"z": round((550 - 500) / (100 / sqrt(36)), 4), "z_crit_one_tailed": 2.326, "decision": "reject H0: the course boosts SAT scores"}
R["m26b-1"] = {"z": round((3472 - 3000) / (500 / sqrt(16)), 4), "z_crit_two_tailed": 2.576, "decision": "reject H0: average lecture is not 3000 words"}


# steepest descent with exact line search on a quadratic f = 0.5 x^T Q x + c^T x + k
def sd_exact(id_, Q, c, x0, n=4, f=None):
    Q, c = np.array(Q, float), np.array(c, float); x = np.array(x0, float); it = []
    for i in range(n):
        g = Q @ x + c
        if np.allclose(g, 0):
            break
        S = -g; lam = float(g @ g / (g @ Q @ g)); xn = x + lam * S
        it.append({"i": i + 1, "X": r(x), "grad": r(g), "S": r(S), "lambda": round(lam, 4), "X_next": r(xn), "f_next": round(float(0.5 * xn @ Q @ xn + c @ xn), 4)})
        x = xn
    opt = np.linalg.solve(Q, -c)
    R[id_] = {"iterations": it, "optimum": r(opt), "f_opt": round(float(0.5 * opt @ Q @ opt + c @ opt), 4)}


# f = x1 - x2 + 2x1^2 + 2x1x2 + x2^2  -> Q = [[4,2],[2,2]], c = [1,-1]
sd_exact("25-3a", [[4, 2], [2, 2]], [1, -1], [0, 0], n=5)
sd_exact("23-3a", [[4, 2], [2, 2]], [1, -1], [0, 0], n=5)
# F = 4x1^2 + 3x2^2 - 5x1x2 - 8x1 -> Q = [[8,-5],[-5,6]], c = [-8, 0]
sd_exact("22-3a", [[8, -5], [-5, 6]], [-8, 0], [0, 0], n=4)


def gd_fixed(Q, x0, alpha, n):
    Q = np.array(Q, float); x = np.array(x0, float); out = [r(x)]
    for _ in range(n):
        x = x - alpha * (Q @ x); out.append(r(x))
    return out


# 24-3a f = w1^2 + w2^2 + 4 -> grad = 2w; Q = 2I
R["24-3a"] = {"update": "w_new = w - alpha*2w = (1 - 2 alpha) w", "f_min": 4, "w_min": [0, 0],
              "alpha=2": gd_fixed([[2, 0], [0, 2]], [3, 1], 2, 3), "alpha=1": gd_fixed([[2, 0], [0, 2]], [3, 1], 1, 3),
              "alpha=0.1": gd_fixed([[2, 0], [0, 2]], [3, 1], 0.1, 3), "alpha=0.5": gd_fixed([[2, 0], [0, 2]], [3, 1], 0.5, 2),
              "verdict": "alpha=2 diverges (factor -3), alpha=1 oscillates (factor -1), alpha=0.1 converges slowly (factor 0.8), alpha=0.5 lands on the minimum in one step (factor 0)"}
# m26b-2 f = x1^2 + 2x2^2 -> grad = (2x1, 4x2) -> Q = diag(2,4)
R["m26b-2"] = {"update": "x1 <- 0.8 x1, x2 <- 0.6 x2", "iterates": gd_fixed([[2, 0], [0, 4]], [1, 2], 0.1, 4), "minimum": [0, 0], "f_min": 0,
               "f_values": [round(a * a + 2 * b * b, 4) for a, b in gd_fixed([[2, 0], [0, 4]], [1, 2], 0.1, 4) for _ in [0]]}

# Lagrange 22-3b
lam = 48 / 11
R["22-3b"] = {"x1": round(36 / 11, 4), "x2": round(12 / 11, 4), "lambda": round(lam, 4), "f_min": round(3168 / 121, 4),
              "note": "L = 2x1^2 + 4x2^2 - lambda(3x1 + 2x2 - 12); 4x1 = 3 lambda, 8x2 = 2 lambda; Hessian positive definite so minimum"}


def reg(id_, x, y):
    x, y = np.array(x, float), np.array(y, float); n = len(x)
    Sxx = float(((x - x.mean()) ** 2).sum()); Sxy = float(((x - x.mean()) * (y - y.mean())).sum())
    b1 = Sxy / Sxx; b0 = y.mean() - b1 * x.mean(); yh = b0 + b1 * x
    SSE = float(((y - yh) ** 2).sum()); SST = float(((y - y.mean()) ** 2).sum()); R2 = 1 - SSE / SST
    adj = 1 - (1 - R2) * (n - 1) / (n - 2)
    R[id_] = {"n": n, "sum_x": float(x.sum()), "sum_y": float(y.sum()), "sum_xy": float((x * y).sum()), "sum_x2": float((x * x).sum()),
              "xbar": round(float(x.mean()), 4), "ybar": round(float(y.mean()), 4), "Sxx": round(Sxx, 4), "Sxy": round(Sxy, 4),
              "b1_slope": round(b1, 4), "b0_intercept": round(b0, 4), "yhat": r(yh), "SSE": round(SSE, 4), "SST": round(SST, 4),
              "SSR": round(SST - SSE, 4), "R2": round(R2, 4), "adj_R2": round(adj, 4), "r": round(float(np.corrcoef(x, y)[0, 1]), 4)}


reg("22-4b", [50, 70, 100, 120], [12, 15, 21, 25])
reg("24-4b", [2, 4, 6, 8], [8, 6, 16, 16])
reg("25-4c", [1, 2, 3, 4], [3, 4, 7, 8])
reg("m26b-3", [1, 2, 3, 4, 5], [3, 4, 2, 4, 5])

# 23-4b quadratic fit
x = np.array([1, 1.5, 2, 2.5, 3.0]); y = np.array([1.1, 1.3, 1.6, 2.0, 2.7])
M = np.array([[len(x), x.sum(), (x ** 2).sum()], [x.sum(), (x ** 2).sum(), (x ** 3).sum()], [(x ** 2).sum(), (x ** 3).sum(), (x ** 4).sum()]])
v = np.array([y.sum(), (x * y).sum(), (x * x * y).sum()]); a = np.linalg.solve(M, v)
yh = a[0] + a[1] * x + a[2] * x * x
R["23-4b"] = {"sums": {"n": 5, "Sx": float(x.sum()), "Sx2": float((x ** 2).sum()), "Sx3": round(float((x ** 3).sum()), 4), "Sx4": round(float((x ** 4).sum()), 4),
                       "Sy": round(float(y.sum()), 4), "Sxy": round(float((x * y).sum()), 4), "Sx2y": round(float((x * x * y).sum()), 4)},
              "normal_matrix": r(M), "rhs": r(v), "a0_a1_a2": r(a), "yhat": r(yh), "SSE": round(float(((y - yh) ** 2).sum()), 5)}

# PCA 25-2b (sample covariance, n-1)
D = np.array([[2, 3, 4, 5], [4, 6, 8, 10]], float)
C = np.cov(D); w, V = np.linalg.eigh(C); o = np.argsort(-w); w, V = w[o], V[:, o]
pc1 = V[:, 0] * np.sign(V[0, 0]); Z = pc1 @ (D - D.mean(axis=1, keepdims=True))
R["25-2b"] = {"means": r(D.mean(axis=1)), "cov_matrix_n_minus_1": r(C), "eigenvalues": r(w), "pc1": r(pc1), "explained_ratio_pc1": round(float(w[0] / w.sum()), 4),
              "projected_1D": r(Z), "note": "X2 = 2 X1 exactly, so the second eigenvalue is 0 and PC1 = (1, 2)/sqrt(5) keeps 100% of the variance; with n instead of n-1 the eigenvalue is 6.25 but PC1 and the projections are the same"}

# LDA m26-2 (Fisher, Sw = sum of scatter matrices)
c1 = np.array([[2, 3], [3, 3], [4, 5]], float); c2 = np.array([[6, 8], [7, 9], [8, 7]], float)
m1, m2 = c1.mean(0), c2.mean(0)
S1 = (c1 - m1).T @ (c1 - m1); S2 = (c2 - m2).T @ (c2 - m2); Sw = S1 + S2
wv = np.linalg.solve(Sw, m1 - m2); wn = wv / np.linalg.norm(wv)
t = np.array([5, 6.]); y1, y2, yt = wn @ m1, wn @ m2, wn @ t; thr = (y1 + y2) / 2
R["m26-2"] = {"m1": r(m1), "m2": r(m2), "S1": r(S1), "S2": r(S2), "Sw": r(Sw), "Sw_inv": r(np.linalg.inv(Sw)), "w_unnormalised(Sw^-1(m1-m2))": r(wv),
              "w_unit": r(wn), "proj_m1": round(float(y1), 4), "proj_m2": round(float(y2), 4), "proj_test": round(float(yt), 4), "threshold_midpoint": round(float(thr), 4),
              "class_of_(5,6)": "class 1" if abs(yt - y1) < abs(yt - y2) else "class 2",
              "note": "same decision with covariance matrices (divide by n-1): w only scales. Any positive multiple of w gives the same answer"}

# KNN 24-5a
tr = [((7, 7), "Bad"), ((7, 4), "Bad"), ((3, 4), "Good"), ((1, 4), "Good")]
d = sorted([(float(np.hypot(p[0] - 3, p[1] - 7)), (p[0] - 3) ** 2 + (p[1] - 7) ** 2, p, c) for p, c in tr])
R["24-5a"] = {"distances(euclid, squared, point, class)": [[round(a, 4), b, list(p), c] for a, b, p, c in d], "k3_votes": [c for *_, c in d[:3]], "result": "Good"}

# confusion 25-5a (Cat positive)
act = "D D C D C C C D D C".split(); pre = "C D C D D C C D C C".split()
TP = sum(a == "C" and p == "C" for a, p in zip(act, pre)); TN = sum(a == "D" and p == "D" for a, p in zip(act, pre))
FP = sum(a == "D" and p == "C" for a, p in zip(act, pre)); FN = sum(a == "C" and p == "D" for a, p in zip(act, pre))
P = TP / (TP + FP); Rc = TP / (TP + FN)
R["25-5a"] = {"TP": TP, "FN": FN, "FP": FP, "TN": TN, "accuracy": (TP + TN) / 10, "precision": round(P, 4), "recall_TPR": round(Rc, 4),
              "specificity": round(TN / (TN + FP), 4), "F1": round(2 * P * Rc / (P + Rc), 4), "FPR": round(FP / (FP + TN), 4)}

# 3-class 24-5b
Cm = np.array([[25, 5, 10], [0, 30, 4], [4, 10, 20]], float)
prec = np.diag(Cm) / Cm.sum(0); rec = np.diag(Cm) / Cm.sum(1); f1 = 2 * prec * rec / (prec + rec)
R["24-5b"] = {"precision_per_class": r(prec), "recall_per_class": r(rec), "f1_per_class": r(f1), "macro_precision": round(float(prec.mean()), 4),
              "macro_recall": round(float(rec.mean()), 4), "macro_f1": round(float(f1.mean()), 4), "accuracy": round(float(np.trace(Cm) / Cm.sum()), 4),
              "weighted_f1": round(float((f1 * Cm.sum(1)).sum() / Cm.sum()), 4), "total": int(Cm.sum())}

# K-means 23-5b, initial centroids = obs 1 and obs 5 (state as assumption)
P8 = np.array([[1, 1], [1.5, 1.5], [1, .5], [.8, 1.2], [3.3, 3.1], [2.58, 3.68], [3.5, 2.8], [3, 3]])
cen = P8[[0, 4]].copy(); hist = []
for it in range(5):
    dist = np.linalg.norm(P8[:, None, :] - cen[None], axis=2); lab = dist.argmin(1)
    new = np.array([P8[lab == k].mean(0) for k in range(2)])
    hist.append({"iter": it + 1, "centroids_in": r(cen), "labels(1-based cluster)": [int(v) + 1 for v in lab], "centroids_out": r(new)})
    if np.allclose(new, cen):
        break
    cen = new
R["23-5b"] = {"assumption": "initial centroids = observation 1 (1,1) and observation 5 (3.3,3.1)", "iterations": hist,
              "final_clusters": {"C1": [1, 2, 3, 4], "C2": [5, 6, 7, 8]}, "final_centroids": r(cen)}

# neurons
R["25-5b"] = {"AND": "w1 = w2 = 1, bias b = -1.5, step output y = 1 if w.x + b >= 0: (0,0)->-1.5->0, (0,1)->-0.5->0, (1,0)->-0.5->0, (1,1)->0.5->1"}
R["m25b-2"] = {"OR": "w1 = w2 = 1, bias b = -0.5: (0,0)->-0.5->0, (0,1)->0.5->1, (1,0)->0.5->1, (1,1)->1.5->1"}

json.dump(R, open(os.path.join(PACK, "ref-answers.json"), "w", encoding="utf-8"), indent=1)
for k, v in R.items():
    print(k, json.dumps(v)[:400])
