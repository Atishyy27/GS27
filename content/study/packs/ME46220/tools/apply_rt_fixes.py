"""Applies the red-team corrections (wording checker, 8 Dec 2026) to packs/ME46220/units/*.json and mirrors the plain-text ones into tools/gen_u*.py.
Run once: python -I tools/apply_rt_fixes.py  (idempotent: a pair that is already applied is reported as 0 hits)."""
import json, pathlib

PACK = pathlib.Path(__file__).resolve().parent.parent
UNITS = sorted((PACK / "units").glob("u*/*.json"))
GEN = sorted((PACK / "tools").glob("gen_u*.py"))

PAIRS = [
    ("That forgets to square dx.", "Not the formula S_u = q dx^2 / k: 0.5 comes from a slip such as dividing by 0.05 instead of k."),
    ("That uses dx instead of dx squared wrongly.", "That doubles the 5T coefficient: 2 + 10 (0.05)^2 = 2.025."),
    ("1 would need both positive.", "A ratio of 1 needs C_AP = 2.0 (both coefficients positive); here C_AP = 1.0, so the ratio is 2."),
    ("is iterative and uses updated values at once", "is iterative and uses each updated value as soon as it is computed"),
    ("multiply the lower row by the pivot above and add the upper row times the number under the pivot", "multiply the lower row by the pivot above and add the upper row times the size of the entry under the pivot (3 for an entry of -3)"),
    ("multiply the lower row by the pivot above, add the upper row times the entry.", "multiply the lower row by the pivot above, add the upper row times the size of the entry under the pivot (3 for -3)."),
    ("lower row times the pivot above plus the upper row times the entry", "lower row times the pivot above plus the upper row times the size of the entry under the pivot (3 for -3)"),
    ("multiply the lower row by p and add the upper row.", "multiply the lower row by p and add the upper row (for an entry of -c, add c times the upper row)."),
    ("multiply the lower row by the pivot and add the upper row)", "multiply the lower row by the pivot and add the upper row; for an entry of -c add c times the upper row)"),
    ("add the upper row (sir's rule)", "add the upper row (sir's rule; for an entry of -c add c times the upper row)"),
    ("u_e* = (sum a_nb u_nb*)/a_e + d_e [P_P* - P_E*] + b.", "u_e* = (sum a_nb u_nb* + b)/a_e + d_e [P_P* - P_E*] (sir's flow chart writes the source term b at the end of the line)."),
    ("update P = P' and u = u*", "update P = P* + P' and u = u*"),
    ("Crank-Nicolson: sir's slide prints Fo <= 1 and also calls it unconditionally stable. Quote both as printed.",
     "Crank-Nicolson: sir's slide prints Fo <= 1 (it keeps the old-value coefficient 1 - Fo non-negative, a test against oscillation) and then calls the scheme unconditionally stable. Quote both as printed, but Fo <= 1 is not a stability limit."),
    ("(source in the half cell only).", "(source in the half cell only). This form assumes the face value at the end equals the end node, as in sir's solution."),
    ("Half control volume at the boundary node.", "Half control volume at the boundary node; the insulated CDS row assumes the end face value equals the end node."),
    ("the convective terms cancel.", "the convective terms cancel (with upwind both faces of the half cell carry T1, so F T1 - F T1 = 0)."),
    ("Every linear second-order equation in x and y can be written A phi_xx + B phi_xy + C phi_yy + D phi_x + E phi_y + F phi + G = 0.",
     "Every linear second-order equation in x and y can be written A phi_xx + B phi_xy + C phi_yy + (terms with phi_x, phi_y, phi and a constant) = 0."),
    ("(A and C have opposite signs, D > 0)", "(here A and C have opposite signs, so B^2 - 4AC > 0; in general hyperbolic means B^2 - 4AC > 0)"),
    ("phi = e = C_p T", "phi = C_p T"),
    ("is a numerical every year: April 2025", "includes a numerical (April 2025 is the only past end-sem I have): April 2025"),
    ("Every year the April paper asks the SIMPLE flow chart", "The April 2025 paper (the only past end-sem I have) asks the SIMPLE flow chart"),
    (r"A convective surface node needs $2Fo(1+Bi)\le1$.", r"A convective surface node needs $2Fo(1+Bi)\le1$, where $Bi=h\Delta x/k$."),
    ("about 47 per cent", "about 46.5 per cent"),
    ("The numerical solution is about 47% below", "The numerical solution is about 46.5% below"),
]
# path-specific replacements (JSON only): file, path, new value
SET = [
    ("u2/topic-3.json", ["recall", "mcq", 1, "why"], ["Correct: 1 + 2Fo = 3.", "The diagonal 1 + 2Fo is 3 at Fo = 1, not 1.", "The off-diagonals must be -Fo = -1 here, not +1.", "A diagonal of 2 would need Fo = 0.5, but then the off-diagonals are -0.5, not -1."]),
]
STEP_FIX_25_5A = {
    2: ("Step II: solve the discretised momentum equation with the guessed pressure to get u* (sir's flow chart writes the source term b at the end of the line).", r"$$u_e^*=\frac{\sum a_{nb}u_{nb}^*+b}{a_e}+d_e\,[P_P^*-P_E^*]$$"),
    3: ("Step III: solve the pressure-correction equation (the discretised continuity equation) for P', with C_AE = rho_e d_e, C_AW = rho_w d_w, C_AP = C_AE + C_AW and S_u = rho_w u_w* - rho_e u_e*.", None),
    5: ("Step V: check for convergence, that is the mass imbalance b = u_w* - u_e* = 0 (with the updated velocities) at every node.", r"$$b=u_w^*-u_e^*=0\ ?$$"),
}
EXTRA_STEP = {"say": "Salient features (sir's Unit V sheet): SIMPLE is semi-implicit; it exaggerates the pressure correction because the neighbour velocity corrections are dropped; it is the incompressible version; it uses relaxation, u_new = alpha u_calc + (1 - alpha) u_old; boundary conditions for the corrections: d_e = 0 where u is given and P' = 0 where P is given."}


def walk(o, fn):
    if isinstance(o, dict): return {k: walk(v, fn) for k, v in o.items()}
    if isinstance(o, list): return [walk(v, fn) for v in o]
    if isinstance(o, str): return fn(o)
    return o


hits = {i: 0 for i in range(len(PAIRS))}
for p in UNITS:
    d = json.load(open(p, encoding="utf-8"))

    def fn(s):
        for i, (a, b) in enumerate(PAIRS):
            if a in s:
                s = s.replace(a, b); hits[i] += 1
        return s
    d = walk(d, fn)
    rel = p.relative_to(PACK / "units").as_posix()
    for f, path, val in SET:
        if f == rel:
            o = d
            for k in path[:-1]: o = o[k]
            o[path[-1]] = val; hits["set:" + f] = 1
    if rel == "u5/pyq-solutions.json":
        e = d["25-5a"]["solution"]; st = e["steps"]
        for i, (say, lat) in STEP_FIX_25_5A.items():
            st[i]["say"] = say
            if lat: st[i]["latex"] = lat
        if not any(s.get("say", "").startswith("Salient features") for s in st): st.append(EXTRA_STEP)
        e["answer"] = e["answer"].replace("Step V converged (b = u_w - u_e = 0)?", "Step V converged (b = u_w* - u_e* = 0)?")
        hits["25-5a"] = 1
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("JSON pair hits:", {k: v for k, v in hits.items()})
print("JSON pairs with 0 hits:", [PAIRS[i][0][:50] for i in range(len(PAIRS)) if hits[i] == 0])

# mirror the plain-text pairs into the generators (so a re-run does not undo them)
miss = []
for g in GEN:
    t = open(g, encoding="utf-8", newline="").read(); n0 = t
    for a, b in PAIRS:
        for va, vb in ((a, b), (a.replace("\\", "\\\\"), b.replace("\\", "\\\\"))):
            if va in t:
                t = t.replace(va, vb); break
    if t != n0: open(g, "w", encoding="utf-8", newline="").write(t); print("mirrored into", g.name)
print("note: set-path edits (u2-t3 mcq why, 25-5a steps) are in the JSON only; do not re-run gen_u2.py / gen_u5.py without re-applying this script.")
