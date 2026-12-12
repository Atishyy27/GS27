import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
B = chr(92)


def L(s):
    return s.replace("@", B)


E = dict(year="2026", exam="MST-II October 2026", code=None, marksNote=None, source="verbatim", **{"or": False})
NEW = [
    dict(id="m26b-1", label="Q1", marks=8, slotUnit="u3", text="For the pin jointed truss shown in Figure 1 find the nodal displacement of node 1 and stress in element joining node 1 and 3. [Figure 1: same truss as 2025 Q3(b): nodes 2 and 3 on the wall 500 mm apart, node 1 750 mm out level with node 2; member 2-1 1000 mm^2, member 3-1 1250 mm^2; 1000 N down at node 1.]"),
    dict(id="m26b-1or", label="Q1 OR", marks=8, slotUnit="u3", text="For the beam shown in Figure 2, find (i) Global stiffness and load vector, (ii) deflection at node 3 and slope at node 2. [Figure 2: node 1 fixed at the wall; roller support at node 2, 4 m from node 1; node 3 free, 4 m beyond node 2; UDL 8 kN/m on element 2-3 only; E = 70 GPa, I = 3 x 10^-4 m^4.]"),
    dict(id="m26b-2", label="Q2", marks=6, slotUnit="u4", text="What is the importance of natural co-ordinates in finite element analysis? Write the natural co-ordinates of the nodes for a general quadrilateral element. Also write the expressions of shape functions for the element in the natural co-ordinates."),
    dict(id="m26b-3", label="Q3", marks=6, slotUnit="u4", text="Evaluate the following using numerical integration considering two and three point Gauss rule. I = integral from -1 to 1 of cos(pi x / 2) dx."),
]

src_p = os.path.join(PACK, "pyq-source.json")
src = json.load(open(src_p, encoding="utf-8"))
have = {q["id"] for q in src}
for q in NEW:
    if q["id"] not in have:
        src.append({**E, **q})
json.dump(src, open(src_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

u3p, u4p = (os.path.join(PACK, "units", u, "pyq-solutions.json") for u in ("u3", "u4"))
u3, u4 = (json.load(open(p, encoding="utf-8")) for p in (u3p, u4p))

t = copy.deepcopy(u3["25-3b"])
t["repeat"] = {"type": "exact", "of": "25-3b", "note": "Same answer as Q3(b) 2025 (sir reused it in MST-II)"}
u3["m26b-1"] = t

beam = {
    "topic": "u3-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-3c", "note": "Same method as Q3(c) 2025 (different data)"},
    "solution": {
        "asks": "Two Euler-Bernoulli beam elements: assemble the 6x6 stiffness and the work-equivalent load vector, apply the supports, solve for the slope at node 2 and the deflection at node 3.",
        "terms": [{"t": "Work-equivalent load", "d": L("UDL on an element of length $L$ becomes $wL/2$ at each node and moments $@pm wL^2/12$.")}],
        "given": [L("$L_1=L_2=4$ m"), L("$w=8$ kN/m on element 2-3 only"), L("$E=70$ GPa, $I=3@times10^{-4}$ m$^4$, $EI=2.1@times10^{7}$ N m$^2$"), L("$v_1=@theta_1=0$ (fixed), $v_2=0$ (roller)")],
        "find": ["(i) global [K] and {F}", L("(ii) $v_3$ and $@theta_2$")],
        "formulas": [
            {"name": "Beam element stiffness", "latex": L("$$[k]=@frac{EI}{L^3}@begin{bmatrix}12&6L&-12&6L@@6L&4L^2&-6L&2L^2@@-12&-6L&12&-6L@@6L&2L^2&-6L&4L^2@end{bmatrix}$$"), "where": L("DOF order $v_i,@theta_i,v_j,@theta_j$; $E$ in Pa, $I$ in m$^4$, $L$ in m")},
            {"name": "UDL load vector", "latex": L("$${f}=@left@{-@frac{wL}{2},-@frac{wL^2}{12},-@frac{wL}{2},+@frac{wL^2}{12}@right@}$$"), "where": "v up and theta counter-clockwise positive; w downward (N/m)"},
        ],
        "why": "Each element is a Hermite beam element. Only element 2 carries the load, so only its nodes get load terms. Fixed node 1 and the roller at node 2 remove three DOFs, leaving theta2, v3, theta3.",
        "steps": [
            {"say": L("Element stiffness, both elements identical: $EI/L^3 = 2.1@times10^7/64 = 3.281@times10^5$ N/m."), "latex": L("$$[k_1]=[k_2]=3.281@times10^{5}@begin{bmatrix}12&24&-12&24@@24&64&-24&32@@-12&-24&12&-24@@24&32&-24&64@end{bmatrix}$$")},
            {"say": "(i) Assemble into the 6x6 global matrix (DOF v1, theta1, v2, theta2, v3, theta3); node 2 entries add.", "latex": L("$$[K]=3.281@times10^{5}@begin{bmatrix}12&24&-12&24&0&0@@24&64&-24&32&0&0@@-12&-24&24&0&-12&24@@24&32&0&128&-24&32@@0&0&-12&-24&12&-24@@0&0&24&32&-24&64@end{bmatrix}$$")},
            {"say": L("Load vector: element 2 only, $wL/2=16$ kN, $wL^2/12=10.667$ kN m."), "latex": L("$${F}=@{R_1,@;M_1,@;R_2-16000,@;-10667,@;-16000,@;+10667@}^T$$")},
            {"say": L("(ii) Apply $v_1=@theta_1=v_2=0$: keep rows and columns of $@theta_2, v_3, @theta_3$."), "latex": L("$$3.281@times10^{5}@begin{bmatrix}128&-24&32@@-24&12&-24@@32&-24&64@end{bmatrix}@begin{Bmatrix}@theta_2@@v_3@@@theta_3@end{Bmatrix}=@begin{Bmatrix}-10667@@-16000@@10667@end{Bmatrix}$$")},
            {"say": "Solve.", "latex": L("$$@theta_2=-@frac{wL^3}{8EI}=-3.048@times10^{-3}@ @mathrm{rad},@quad v_3=-@frac{wL^4}{4EI}=-0.02438@ @mathrm{m},@quad @theta_3=-@frac{7wL^3}{24EI}=-7.111@times10^{-3}@ @mathrm{rad}$$")},
            {"say": "Check by beam theory: the overhang moment at the roller is wL^2/2 = 64 kN m; span 1-2 (propped) gives theta2 = ML/(4EI) = 3.048e-3 rad; v3 = cantilever wL^4/(8EI) + theta2 L = 0.01219 + 0.01219 = 0.02438 m. Reactions: R1 = -24 kN (down), M1 = 32 kN m, R2 = 56 kN; R1 + R2 = 32 kN = total load."},
        ],
        "answer": L("(i) [K] and {F} as above. (ii) $v_3=-24.38$ mm (downward), $@theta_2=-3.048@times10^{-3}$ rad (clockwise)."),
        "checklist": ["element [k] with EI/L^3 value", "6x6 assembly with node-2 overlap", "load vector on element 2 only", "BCs v1, theta1, v2 = 0 applied", "3x3 solve", "v3 and theta2 with units and sense"],
        "assumptions": ["v positive up, theta counter-clockwise positive; the UDL acts downward on element 2-3 only, as drawn."],
        "explain": ["Only the overhang carries load, so it bends down and tips node 2 clockwise.", "The fixed end at node 1 resists that rotation, which is why its reaction pulls down (R1 = -24 kN)."],
        "examTip": "Write [k] once with numbers, show the 6x6 assembly, strike rows 1, 2, 3, then solve the 3x3. State the sign convention before the answer.",
        "figureHint": "Beam 1-2-3, wall at 1, roller at 2, UDL drawn on 2-3 only.",
    },
    "check": [
        {"name": "EI", "py": "70e9*3e-4", "expect": 2.1e7, "tol": 1},
        {"name": "theta2", "py": "-8000*4**3/(8*2.1e7)", "expect": -0.0030476, "tol": 1e-6},
        {"name": "v3 m", "py": "-8000*4**4/(4*2.1e7)", "expect": -0.024381, "tol": 1e-6},
        {"name": "theta3", "py": "-7*8000*4**3/(24*2.1e7)", "expect": -0.0071111, "tol": 1e-6},
        {"name": "v3 by superposition", "py": "8000*4**4/(8*2.1e7) + (8000*4**2/2)*4/(4*2.1e7)*4", "expect": 0.024381, "tol": 1e-6},
        {"name": "R1 N", "py": "-3*(8000*4**2/2)/(2*4)", "expect": -24000, "tol": 1},
    ],
}
u3["m26b-1or"] = beam

q2 = copy.deepcopy(u4["25-4c"])
q2["repeat"] = {"type": "exact", "of": "25-4c", "note": "Same answer as Q4(c) 2025 (sir reused it in MST-II)"}
u4["m26b-2"] = q2

gauss = {
    "topic": "u4-t3", "kind": "numerical",
    "repeat": {"type": "concept", "of": "23-4c", "note": "Same method as Q4(c) 2023 (different integrand, 3-point rule added)"},
    "solution": {
        "asks": "Gauss-Legendre quadrature on [-1, 1]: replace the integral by a weighted sum of the function at the Gauss points.",
        "terms": [{"t": "Gauss points", "d": L("2-point: $@xi=@pm1/@sqrt3$, weights 1. 3-point: $@xi=0$ (weight 8/9) and $@xi=@pm@sqrt{0.6}$ (weights 5/9).")}],
        "given": [L("$f(x)=@cos(@pi x/2)$ on $[-1,1]$")],
        "find": ["I by 2-point and 3-point Gauss rule"],
        "formulas": [
            {"name": "Gauss rule", "latex": L("$$I=@int_{-1}^{1}f(x)@,dx@approx@sum_{i=1}^{n}W_i@,f(x_i)$$"), "where": L("$x_i$ = Gauss points, $W_i$ = weights; an n-point rule is exact for polynomials up to degree $2n-1$")},
        ],
        "why": "No change of limits is needed because the integral is already on -1 to 1. The 3-point rule is exact up to degree 5, so it lands closer to the exact value 4/pi.",
        "steps": [
            {"say": L("2-point: $x=@pm0.57735$, $W=1$."), "latex": L("$$I_2=@cos(0.9069)+@cos(-0.9069)=2(0.61619)=1.2324$$")},
            {"say": L("3-point: $x=0$ ($W=8/9$), $x=@pm0.77460$ ($W=5/9$)."), "latex": L("$$I_3=@tfrac89@cos0+@tfrac59@left[@cos(1.2167)+@cos(-1.2167)@right]=0.8889+@tfrac59(2)(0.34668)=1.2741$$")},
            {"say": L("Exact for comparison: $@int_{-1}^{1}@cos(@pi x/2)dx=4/@pi=1.2732$. Errors: 2-point -3.2 percent, 3-point +0.07 percent.")},
        ],
        "answer": L("$I_{2pt}=1.2324$, $I_{3pt}=1.2741$ (exact $4/@pi=1.2732$)."),
        "checklist": ["Gauss points and weights written", "function evaluated at each point (radians)", "both sums shown", "comparison with exact value"],
        "assumptions": ["Angles in radians."],
        "explain": ["Gauss quadrature picks the best points so that few evaluations give an accurate integral.", "More points, higher exact degree, smaller error."],
        "examTip": "Write the table of points and weights first, keep the calculator in radians.",
    },
    "check": [
        {"name": "2pt", "py": "2*cos(pi/(2*sqrt(3)))", "expect": 1.23238, "tol": 1e-4},
        {"name": "3pt", "py": "8/9 + 10/9*cos(pi*sqrt(0.6)/2)", "expect": 1.27412, "tol": 1e-4},
        {"name": "exact", "py": "4/pi", "expect": 1.27324, "tol": 1e-4},
    ],
}
u4["m26b-3"] = gauss

for p, d in ((u3p, u3), (u4p, u4)):
    s = json.dumps(d, ensure_ascii=False)
    assert not any(ord(c) < 32 for c in s), "control char"
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("added", [q["id"] for q in NEW])
