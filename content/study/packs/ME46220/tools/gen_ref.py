"""Writes packs/ME46220/ref-answers.json: reference numbers per question id, from tools/ref_lodhi.json (MST key, validated against sir's printed MST answers)
and tools/ref_assign.json (validated against sir's printed April 2025 answers). Writers must match these numbers. Run: python -I tools/gen_ref.py"""
import json, pathlib, math

HERE = pathlib.Path(__file__).resolve().parent
L = json.load(open(HERE / "ref_lodhi.json", encoding="utf-8"))
R = json.load(open(HERE / "ref_assign.json", encoding="utf-8"))


def r(v, n=4):
    if isinstance(v, list): return [r(x, n) for x in v]
    return round(float(v), n)


O = {}
D = lambda m2: 4 * (2 * m2 - 1)
O["25-1b"] = {"D": {"x=1": -4, "x=0": 0, "x=-1": 4}, "types": {"x=1": "elliptic", "x=0": "parabolic", "x=-1": "hyperbolic"}}
O["25-1c"] = {"D": {"M=1/2": D(0.25), "M=1": D(1.0), "M=2": D(4.0)}, "types": {"M=1/2": "elliptic", "M=1": "hyperbolic", "M=2": "hyperbolic"}, "note": "the paper gives no Mach numbers; sir's handwritten solution uses M = 1/2, 1, 2"}
O["a1-01"] = {"D": {"M=1/sqrt2": D(0.5), "M=1": D(1.0), "M=2": D(4.0)}, "types": {"M=1/sqrt2": "parabolic", "M=1": "hyperbolic", "M=2": "hyperbolic"}}
O["m26-2"] = {"D": {"M=1/2": D(0.25), "M=1/sqrt2 (printed as sonic)": D(0.5), "M=sqrt2": D(2.0)}, "types": ["elliptic", "parabolic", "hyperbolic"]}
O["25-2b"] = {"T": r(R["v_q2b"]["mine"]), "sir_printed": R["v_q2b"]["his"], "dx": 0.005, "Su": 0.05, "matrix": "rows: [1 0 0 0 0 | 100], [-1 2 -1 0 0 | 0.05] x3, [0 0 0 0 1 | 200]"}
O["25-2c"] = {"T_after_step_1": r(R["v_q2c"]["mine"]), "sir_printed": R["v_q2c"]["his"], "Fo": 0.5, "rows": "T1=0; -T(i-1)+4T(i)-T(i+1)=400 for i=2..5; -T5+T6=0", "alpha": 1e-6}
O["25-3b"] = {"T": r(R["v_q3b"]["mine"]), "sir_printed": R["v_q3b"]["his"], "CAW": 20, "CAE": 20, "CAP": 40, "Su": 5000}
O["25-3c"] = {"T_after_step_1": r(R["v_q3c"]["mine"]), "sir_printed": R["v_q3c"]["his"], "convention": "sir's April 2025 solution uses the FULL storage term at the insulated end node: row -T5 + 3 T6 = 2 T6^0 (CAP0 = 5000, CAP = 7500 at node 6); interior -T(i-1)+4T(i)-T(i+1)=400"}
O["25-4b"] = {"phi": r(R["v_q4b"]["mine"]), "sir_printed": R["v_q4b"]["his"], "F": 2, "D": 2, "Pe": 1, "CAW": 3, "CAE": 1, "CAP": 4}
O["25-4c"] = {"phi": r(R["v_q4c"]["mine"]), "sir_printed": R["v_q4c"]["his"], "F": 2, "D": 2, "CAW": 4, "CAE": 2, "CAP": 6}
s4 = R["a3q4"]; s5 = R["a3q5"]; s6 = R["a3q6"]
simple = lambda s: {"u_star": r(s["ustar"]), "rows": s["rows"], "Pprime": r(s["Pprime"]), "P": r(s["P"]), "u": r(s["u"]), "mass_AuA": r(s["mass"])}
O["25-5b"] = dict(simple(s4), convention="P* = 0 at A and B; u_i* = u_hat_i + d_i (P*_(I-1) - P*_I), outlet P given. Sir prints u3* = -70, P'_A = 15.33, P'_B = 11.33; the final answer is independent of the guess")
O["a3-04"] = O["25-5b"]
O["25-5c"] = dict(simple(s5), convention="d is not printed; sir's solution uses d2 = d3 = d4 = 1.0")
O["a3-05"] = O["25-5c"]
O["a3-06"] = dict(simple(s6), areas=[0.1, 0.08, 0.06], note="coefficients carry A: CAW = A_w d_w, CAE = A_e d_e, Su = A_w u*_w - A_e u*_e; A4 = 0.04 is not used")
O["a1-02"] = {"case2_1000_minus_5T": {"T": r(R["a1q2"]["T"], 3), "analytical": r(R["a1q2"]["ana"], 3), "flux_x0_numerical": r(R["a1q2"]["flux0_num"], 2), "flux_x0_analytical": -814},
              "case1_uniform_1000": {"T": r(R["a1q2_case1"]["T"], 3), "analytical": r(R["a1q2_case1"]["ana"], 3), "flux_x0_numerical": r(R["a1q2_case1"]["flux0_num"], 2), "flux_x0_analytical": -1200},
              "setup": "5 nodes dx = 0.05; interior -T(i-1) + 2.0125 T(i) - T(i+1) = 2.5 (case 2) or 2.5 with diagonal 2 (case 1); T1 = 300; T5 - T4 = q dx/k = 50", "note": "the classmate's notebook version of A1 Q3 has both cases; the issued PDF has case 2 only"}
e = R["a1q3_explicit"]; im = R["a1q3_implicit"]
O["a1-03"] = {"layout": "whole slab -b..b, 5 nodes dx = 2.5 mm, dt = 32.5 s, Fo = 0.5 (explicit limit), same dt for both schemes; node x = -5, -2.5, 0, 2.5, 5 mm", "alpha": e["alpha"],
              "explicit_hist": r(e["hist"], 3), "implicit_hist": r(im["hist"], 3), "analytical_hist": r(e["ana"], 3), "alt_half_slab_implicit_dx_1.25mm_dt_16.25": r(R["a1q3_half_implicit"]["hist"], 3)}
O["m26-4"] = {"hist": r(L["q4"]["hist"], 3), "Fo": L["q4"]["Fo"], "dt": 16.25, "alpha": L["q4"]["alpha"], "note": "MST-1 Q4: dx = 1.25 mm, 5 nodes, insulated centre, T5 = 250"}
O["m26-3"] = {"six_nodes_T": r(L["q3"]["six_nodes"]["T"], 3), "sir_printed_six_nodes": L["q3"]["six_nodes"]["his_printed"], "five_nodes_T": r(L["q3"]["five_nodes"]["T"], 3), "note": "sir reads '5 equally spaced node points' as 5 divisions, 6 nodes; heater flux enters at x = 0.5 m"}
a21 = R["a2q1"]
O["a2-01"] = {"T": r(a21["T"], 3), "x_from_left": a21["x_left"], "x_from_centre": a21["x_centre"], "analytical": r(a21["ana"], 3), "matrix_rows": "end node: 60 T1 - 40 T2 = 900; interior -40 T(i-1) + 80 T(i) - 40 T(i+1) = 1000; k/dx = 40, h = 20", "note": "FVM reproduces the analytical solution exactly at the nodes"}
f = R["a2q2"]
O["a2-02"] = {"T": r(f["T"], 3), "analytical_cosh": r(f["ana"], 3), "Q_numerical": r(f["Q"], 3), "Q_analytical": r(f["Q_ana"], 3), "m": r(f["m"], 3), "note": "the assignment prints cos, a fin gives cosh; P = 2b = 0.4 as in sir's solution"}
O["m26b-1b"] = O["a2-02"]
O["a2-03"] = {"explicit_hist": r(R["a2q3_explicit"]["hist"], 3), "implicit_hist": r(R["a2q3_implicit"]["hist"], 3), "analytical_hist": r(R["a2q3_explicit"]["ana"], 3), "Fo": 0.4, "Bi_dx": 0.25, "dt": 2.5, "layout": "half slab 0..a, 4 CVs dx = 0.025, node 1 centre (insulated half CV), node 5 face (convective half CV); same dt for both schemes"}
O["m26b-1c"] = {"note": "MST-1 2026 Q1(c) = A2 Q3(i) word for word, explicit; no dt printed: stability gives dt <= 2.5 s", "explicit_hist": O["a2-03"]["explicit_hist"], "dt_max": r(L["q1c"]["dt_max"], 3), "Fo_max": r(L["q1c"]["Fo_max"], 4)}
O["a3-01"] = {"T": r(R["a3q1"]["T"], 3), "analytical": r(R["a3q1"]["ana"], 3), "F": r(R["a3q1"]["F"], 4), "D": r(R["a3q1"]["D"], 4), "CAW": r(R["a3q1"]["aW"], 4), "CAE": r(R["a3q1"]["aE"], 4)}
O["a3-02"] = {"T": r(R["a3q2"]["T"], 2), "analytical": r(R["a3q2"]["ana"], 2), "F": 0.1, "D": r(R["a3q2"]["D"], 4), "CAW": r(R["a3q2"]["aW"], 4), "CAE": r(R["a3q2"]["aE"], 4), "note": "UDS and the first-order inlet flux condition make the numerical values about 47% below the analytical ones at x = 0; sir's own MST answer for the 5-CV version shows the same gap"}
O["a3-03"] = {"F_times_cp": 50, "D": 0.5, "cell_Pe": 100, "aW": 44.25, "aE": -18.25, "aWW": -6.25, "aP": 19.75, "note": "degenerate problem: cell Peclet number 100, the analytical expression contains exp(400); give the QUICK set-up and say the result is not physical"}
O["m26b-2a"] = {"T": r(L["q2a"]["T"], 3), "sir_printed": L["check_q2a"]["his"], "F": 0.4, "D": 0.8, "CAW": 1.0, "CAE": 0.6, "Su": 4, "note": "sir's slide 64 prints T4 = 224.55, a typo; the exact value is 224.355"}
O["m26b-2b"] = {"T": r(L["q2b"]["T"], 1), "sir_printed": L["check_q2b"]["his"], "F": 0.1, "D": 0.2, "CAW": 0.3, "CAE": 0.2}
json.dump(O, open(HERE.parent / "ref-answers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(O), "entries written")
