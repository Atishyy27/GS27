import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = os.path.join(os.path.dirname(HERE), "units")

# counts from pyq-source.json: 2023 end-sem, 2025 end-sem, MST-I 2026, Assignment-I 2026 (units I-II only)
MAP = {
    "u1": [
        ("★ Spring assembly by min potential energy: 4x", ["2023 Q1(c), 2024 Q1(c), MST Q1 (+ A1 Q21)", "Assemble K, strike fixed rows, solve; write Pi and dPi/du = 0"]),
        ("★ Galerkin method: 2x + assignment", ["2023 Q1(a), 2025 Q1(b) (+ A1 Q11)", "Trial satisfying essential BC, weight = trial function, integrate, solve a"]),
        ("★ Weighted residual / weak form theory: 3x", ["2023 Q1(b), 2024 Q1(a), 2025 Q1(c) (+ A1 Q20)", "Residual, 4 weightings, integrate by parts, natural vs essential BC"]),
        ("Rayleigh-Ritz: 3x", ["2023 Q2(b) bar own weight, 2023 Q3(b) cantilever, 2024 Q1(b) steps (+ MST Q1 OR)", "Pi = U - W, polynomial trial, dPi/da = 0"]),
        ("Point collocation: 1x + assignment", ["2025 Q1(a) (+ A1 Q10)", "Trial c x(1-x), residual = 0 at x = 1/2"]),
        ("Min potential energy for element equations: 1x", ["2024 Q3(c)"]),
    ],
    "u2": [
        ("★ Stepped bar: 4x", ["2023 Q2(a), 2024 Q2(a) both ends fixed, 2025 Q2(c), MST Q2", "k = EA/L each, assemble, BC, solve, stress = E(u2-u1)/L, reactions"]),
        ("★ Bar element stiffness derivation: 2x", ["2024 Q2(b), 2025 Q2(b) (with distributed load)", "k = EA/L[1 -1; -1 1], f = cL/2{1, 1}"]),
        ("★ Shape functions, linear + quadratic bar: 2x + assignment", ["2023 Q2(c), 2025 Q2(a) (+ A1 Q18)", "Derive, plot, sum Ni = 1; quadratic ends dip to -1/8"]),
        ("Bar + spring, 3 elements: 1x", ["2024 Q2(c)"]),
    ],
    "u3": [
        ("★ Beam with UDL, two elements: 3x + MST-II", ["2023 Q3(a), 2024 Q3(a), 2025 Q3(c), MST-II Q1 OR", "Hermite k, loads qL/2, qL^2/12, apply BCs, solve slopes/deflection"]),
        ("★ Hermite beam shape functions: 2x word for word", ["2023 Q3(c), 2024 Q3(b)", "Four cubics, plot, slope DOF"]),
        ("★★ Truss: 2025 x2 + both MSTs (MST-II reused 2025 Q3(b) word for word)", ["2025 Q3(a) derive global k, 2025 Q3(b) numerical = MST-II Q1, MST-I Q3", "Sir's layout: two 4x4 k, assemble, strike supports, solve, stress"]),
    ],
    "u4": [
        ("★★ CST: P(2,2) word for word twice + procedure", ["2023 Q4(b) = 2025 Q4(b); 2024 Q4(c) procedure", "N = (0.25, 0.25, 0.5), u = 3.75, v = 2.25"]),
        ("★★ Gauss quadrature: 2x same integral + MST-II", ["2023 Q4(c) = 2024 Q4(b); MST-II Q3 cos(pi x/2), 2- and 3-point", "1-point 7.000, 2-point 8.786, exact 8.816"]),
        ("★★ Quadrilateral / natural coordinates: 3x + MST-II (2025 Q4(c) reused word for word)", ["2023 Q4(a), 2025 Q4(a), 2025 Q4(c) = MST-II Q2", "Ni = (1 +- xi)(1 +- eta)/4; Jacobian, node table"]),
        ("Plane stress vs plane strain: 1x", ["2024 Q4(a)"]),
    ],
    "u5": [
        ("★★★ Mass matrix, 2-node bar: all 3 years word for word", ["2023 Q5(b), 2024 Q5(a), 2025 Q5(a)", "m = rho A l/6 [2 1; 1 2] from kinetic energy"]),
        ("★★★ Natural frequency, 2 m bar fixed both ends: all 3 years", ["2023 Q5(a), 2024 Q5(c), 2025 Q5(b)", "2 elements: omega = sqrt(3) sqrt(E/rho); exact (pi/2) sqrt(E/rho)"]),
        ("★ Hamilton's principle: 2x", ["2023 Q5(c), 2024 Q5(b)", "Statement, integral of (T - V + Wnc) dt stationary, element equations M u'' + K u = F"]),
        ("Eigenvalues and modal analysis: 1x", ["2025 Q5(c)"]),
    ],
}

for u, rows in MAP.items():
    p = os.path.join(UNITS, u, "unit.json")
    d = json.load(open(p, encoding="utf-8"))
    d["map"] = [{"h": h, "sub": s} for h, s in rows]
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("map set for", len(MAP), "units")
