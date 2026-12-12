import json, copy, os, re

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def load(u):
    with open(os.path.join(BASE, 'units', u, 'pyq-solutions.json'), encoding='utf8') as f:
        return json.load(f)


def save(u, d):
    s = json.dumps(d, ensure_ascii=False, indent=1)
    for ch in s:
        if ord(ch) < 32 and ch not in '\n':
            raise SystemExit('control char in ' + u)
    with open(os.path.join(BASE, 'units', u, 'pyq-solutions.json'), 'w', encoding='utf8') as f:
        f.write(s)


U = {u: load(u) for u in ['u1', 'u2', 'u3', 'u4', 'u5']}


def rep(t, of, note):
    return {"type": t, "of": of, "note": note}


def chk(name, py, expect, tol):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


# ---------------------------------------------------------------- 24-1a
e = copy.deepcopy(U['u1']['23-1b'])
e['topic'] = 'u1-t2'
e['kind'] = 'theory'
e['repeat'] = rep('concept', '23-1b', 'Same weighted-residual content as 23-1b; Q1(a) 2024 adds a short opening on approximate methods and asks WRM only in brief.')
s = e['solution']
s['asks'] = 'Explain why and how approximate methods are used for engineering problems, then describe the weighted residual method in brief (residual, weights, the four weight choices, one short example).'
s['terms'] = [
    {"t": "Approximate method", "d": "Assume a solution of known form with unknown constants and fix the constants by a condition (zero weighted residual or minimum energy)."},
    {"t": "Trial function", "d": "The assumed form $\\hat y=\\sum a_i\\phi_i(x)$; each $\\phi_i$ satisfies the essential (displacement) boundary conditions."},
    {"t": "Residual", "d": "The error left when the trial function is put into the differential equation, $R(x)=\\mathcal D(\\hat y)-f$."},
    {"t": "Weight function", "d": "A function $W_i(x)$ that multiplies $R$ inside an integral; one for each unknown constant."},
]
s['formulas'] = [
    {"name": "Trial solution", "latex": "$$\\hat y(x)=\\sum_{i=1}^{n}a_i\\phi_i(x)$$", "where": "$a_i$ = unknown constants; $\\phi_i$ = chosen functions satisfying the essential BC"},
    {"name": "Residual", "latex": "$$R(x)=\\mathcal D(\\hat y)-f(x)$$", "where": "$\\mathcal D$ = differential operator of the problem; $f$ = right-hand side (load)"},
    {"name": "Weighted residual statement", "latex": "$$\\int_0^L W_i\\,R\\,dx=0,\\quad i=1,\\dots,n$$", "where": "$W_i$ = weight function; $L$ = length of the domain; $n$ equations for $n$ constants"},
]
s['why'] = ("Exact solutions exist only for simple shapes, loads and supports. Real problems need an approximation: assume a shape with a few unknown constants and choose the constants so that the error is as small as possible in some averaged sense. "
            "Weighted residual methods work directly on the differential equation (error = residual); energy methods (Rayleigh-Ritz, minimum potential energy) work on the energy. FEM applies the same idea piece by piece with simple trial functions on each element.")
intro = [
    {"say": "Why approximate: the governing differential equation with the real geometry, loads and boundary conditions usually cannot be solved in closed form. So we look for an approximate solution of an assumed form."},
    {"say": "Two families of approximate methods. (i) Weighted residual methods (collocation, subdomain, least squares, Galerkin) start from the differential equation. (ii) Variational or energy methods (Rayleigh-Ritz, minimum potential energy) start from the energy functional $\\Pi$. Finite difference and FEM are the numerical versions."},
    {"say": "Common pattern of all of them: assume $\\hat y=\\sum a_i\\phi_i(x)$ with the essential boundary conditions satisfied, then fix the $a_i$ by one condition per unknown. The more terms, the closer to the exact answer."},
    {"say": "Weighted residual method in brief. Put $\\hat y$ into the equation to get the residual, then make a weighted average of it vanish for each weight $W_i$."},
]
old = s['steps']
keep = [old[1], old[2], old[3]]
# old[0] (trial function) is already covered in the intro; keep residual, weighted statement, weight choices
example = [
    {"say": "Example. $y''+y=1$ on $0<x<1$ with $y(0)=0$, $y'(1)=0$. Trial $\\hat y=a(2x-x^2)$ satisfies both conditions. Residual:",
     "latex": "$$R=\\hat y''+\\hat y-1=a(-2+2x-x^2)-1$$"},
    {"say": "Galerkin, $W=2x-x^2$: $\\int_0^1W R\\,dx=0$ with $\\int_0^1(2x-x^2)(-2+2x-x^2)dx=-0.8$ and $\\int_0^1(2x-x^2)dx=\\tfrac23$.",
     "latex": "$$-0.8\\,a-\\tfrac23=0\\ \\Rightarrow\\ a=-\\tfrac56,\\qquad \\hat y=-\\tfrac56(2x-x^2)$$"},
    {"say": "Weak form (one line): integrating $\\int w y''dx$ by parts moves one derivative onto $w$, so only first derivatives appear and the natural boundary condition enters through the boundary term.",
     "latex": "$$\\int_0^1\\left(w'y'-wy\\right)dx=-\\int_0^1 w\\,dx$$"},
]
s['steps'] = intro + keep + example
s['answer'] = ("Approximate methods replace the exact solution by an assumed form with unknown constants fixed by a weighted-residual or an energy condition. "
               "Weighted residual: force $\\int W_iR\\,dx=0$, one equation per unknown; choices of $W_i$ give point collocation, subdomain, least squares and Galerkin ($W_i=\\phi_i$). Example result $\\hat y=-\\tfrac56(2x-x^2)$.")
s['checklist'] = ['need for approximate methods stated', 'two families (weighted residual and energy) named', 'trial function, residual defined', '$\\int WR\\,dx=0$ with one weight per unknown', 'the four weight choices named', 'a short example or the weak form line']
s['assumptions'] = ["Example chosen by me: $y''+y=1$, $y(0)=0$, $y'(1)=0$ (same data as 25-1b); any simple ODE is acceptable."]
s['explain'] = ["You cannot make the error zero everywhere, so you make its weighted average zero, once for each unknown constant.",
                "The method is named by the weight: collocation (a point), subdomain (a piece), least squares (the error itself), Galerkin (the trial shapes).",
                "FEM is this idea applied element by element, which is why Galerkin is the usual choice."]
s['examTip'] = "Open with 2 lines on why approximate methods, then the residual, $\\int WR=0$ and the four weights; the example is a bonus. Slip: calling the residual the 'error in the answer' instead of the error left in the equation."
s['figureHint'] = "Sketch exact $y$ and trial $\\hat y$ on 0 to 1 with the residual $R(x)$ below."
U['u1']['24-1a'] = e

# ---------------------------------------------------------------- 24-1b
e = copy.deepcopy(U['u1']['23-3b'])
e['topic'] = 'u1-t4'
e['kind'] = 'derivation'
e['repeat'] = rep('concept', '23-3b', 'Same Rayleigh-Ritz method; 23-3b asks the cantilever example, Q1(b) 2024 asks the basis and steps (the cantilever is the illustration).')
s = e['solution']
s['asks'] = 'State the mathematical basis of the Rayleigh-Ritz method (minimum total potential energy with a trial function) and list the steps for a structural problem; illustrate with a cantilever of length $L$ and tip load $W$.'
s['terms'] = [
    {"t": "Total potential energy", "d": "$\\Pi=U-W$: strain energy minus work of the loads."},
    {"t": "Trial function", "d": "$v=\\sum a_i\\phi_i(x)$ with each $\\phi_i$ satisfying the essential boundary conditions (kinematically admissible)."},
    {"t": "Stationarity", "d": "The true displacement makes $\\Pi$ a minimum, so $\\partial\\Pi/\\partial a_i=0$."},
]
s['formulas'] = [
    {"name": "Total potential energy", "latex": "$$\\Pi=U-W$$", "where": "$U$ = strain energy (J); $W$ = work of external loads (J)"},
    {"name": "Ritz equations", "latex": "$$\\frac{\\partial\\Pi}{\\partial a_i}=0,\\ i=1..n\\ \\Rightarrow\\ [K]\\{a\\}=\\{F\\}$$", "where": "$a_i$ = unknown constants; $[K]$ = stiffness matrix of the constants; $\\{F\\}$ = load vector"},
    {"name": "Beam energy", "latex": "$$U=\\frac{EI}{2}\\int_0^L\\left(v''\\right)^2dx$$", "where": "$E$ = Young's modulus (Pa); $I$ = second moment of area ($\\mathrm{m^4}$); $v''$ = curvature (1/m)"},
]
s['why'] = ("Among all displacement fields that respect the supports, the true one makes the total potential energy a minimum. "
            "Rayleigh-Ritz restricts the search to a family $\\sum a_i\\phi_i$, so $\\Pi$ becomes an ordinary function of $n$ numbers and minimising it is just $n$ derivatives set to zero. "
            "The restricted shape is stiffer than the real one, so the deflection comes out a little low unless the true shape is in the family.")
basis = [
    {"say": "Mathematical basis: of all displacement fields satisfying the essential boundary conditions, the true one makes $\\Pi=U-W$ stationary (a minimum for stable systems).",
     "latex": "$$\\delta\\Pi=0,\\qquad \\Pi=U-W$$"},
    {"say": "Step 1. Choose a trial function with unknown constants that satisfies the essential boundary conditions.",
     "latex": "$$v(x)=\\sum_{i=1}^{n}a_i\\phi_i(x)$$"},
    {"say": "Step 2. Write $U$ and $W$ in terms of the $a_i$ and form $\\Pi(a_1,\\dots,a_n)$."},
    {"say": "Step 3. Minimise: $\\partial\\Pi/\\partial a_i=0$ for every $i$. This gives $n$ linear equations.",
     "latex": "$$[K]\\{a\\}=\\{F\\}$$"},
    {"say": "Step 4. Solve for the $a_i$, put them back in $v(x)$, then get slope, moment, stress from derivatives of $v$."},
    {"say": "Illustration: cantilever, length $L$, tip load $W$ (worked below)."},
]
s['steps'] = basis + s['steps']
s['checklist'] = ['statement $\\delta\\Pi=0$ with $\\Pi=U-W$', 'trial function satisfying the essential BC', '$\\Pi$ written in the constants', '$\\partial\\Pi/\\partial a_i=0$ giving equations', 'solve and back-substitute', 'cantilever example with $WL^3/3EI$']
U['u1']['24-1b'] = e

# ---------------------------------------------------------------- 24-1c
e = {
    "topic": "u1-t4", "kind": "numerical",
    "repeat": rep('concept', 'm26-1', 'Same method as m26-1 (minimum potential energy on a spring network), different network and loads.'),
    "solution": {
        "asks": "Write the total potential energy $\\Pi=U-W$ of the spring system in terms of the free node displacements $u_1,u_2,u_3$ (both walls are fixed), set $\\partial\\Pi/\\partial u_i=0$ and solve the three equations.",
        "terms": [
            {"t": "Principle of minimum potential energy", "d": "Among displacements that satisfy the supports, the real one makes $\\Pi$ a minimum, so $\\partial\\Pi/\\partial u_i=0$."},
            {"t": "Strain energy of a spring", "d": "$\\tfrac12k(\\Delta u)^2$ with $\\Delta u$ the relative displacement of its two ends."},
        ],
        "given": [
            "Springs: wall-1 $k=60$, 1-2 $k=40$, 1-3 $k=50$, 3-wall $k=80$ N/mm",
            "Loads: $F_2=100$ N, $F_3=70$ N (both $+x$); no load at node 1",
            "Both walls fixed, nodes 1, 2, 3 free",
        ],
        "find": ["$u_1,u_2,u_3$"],
        "formulas": [{"name": "Total potential energy", "latex": "$$\\Pi=\\sum\\tfrac12k_e(\\Delta u_e)^2-\\sum F_iu_i$$", "where": "$k_e$ = spring stiffness (N/mm); $\\Delta u_e$ = stretch of the spring (mm); $F_i$ = nodal load (N); $u_i$ = nodal displacement (mm)"}],
        "why": "Each spring stores $\\tfrac12k\\Delta^2$ and each load loses potential $Fu$. Equilibrium is where $\\Pi$ is flat in every free direction, and the three flat-slope conditions are exactly the force balances at nodes 1, 2, 3.",
        "steps": [
            {"say": "Unknowns: $u_1,u_2,u_3$. Wall ends have zero displacement. Strain energy:",
             "latex": "$$U=\\tfrac12(60)u_1^2+\\tfrac12(40)(u_2-u_1)^2+\\tfrac12(50)(u_3-u_1)^2+\\tfrac12(80)u_3^2$$"},
            {"say": "Work of loads, then $\\Pi$.", "latex": "$$W=100u_2+70u_3,\\qquad \\Pi=U-W$$"},
            {"say": "$\\partial\\Pi/\\partial u_1=0$.", "latex": "$$60u_1-40(u_2-u_1)-50(u_3-u_1)=0\\ \\Rightarrow\\ 150u_1-40u_2-50u_3=0\\quad(1)$$"},
            {"say": "$\\partial\\Pi/\\partial u_2=0$.", "latex": "$$40(u_2-u_1)-100=0\\ \\Rightarrow\\ -40u_1+40u_2=100\\quad(2)$$"},
            {"say": "$\\partial\\Pi/\\partial u_3=0$.", "latex": "$$50(u_3-u_1)+80u_3-70=0\\ \\Rightarrow\\ -50u_1+130u_3=70\\quad(3)$$"},
            {"say": "From (2) and (3) express $u_2,u_3$ in $u_1$.", "latex": "$$u_2=u_1+2.5,\\qquad u_3=\\frac{70+50u_1}{130}$$"},
            {"say": "Put in (1) and multiply by 130.", "latex": "$$14300u_1-13000-3500-2500u_1=0\\ \\Rightarrow\\ 11800u_1=16500$$"},
            {"say": "Displacements (N and N/mm give mm).", "latex": "$$u_1=\\tfrac{165}{118}=1.398\\ \\mathrm{mm},\\quad u_2=\\tfrac{230}{59}=3.898\\ \\mathrm{mm},\\quad u_3=\\tfrac{127}{118}=1.076\\ \\mathrm{mm}$$"},
            {"say": "Check: wall reactions $60u_1=83.90$ N and $80u_3=86.10$ N sum to $170$ N, which balances $100+70$ N."},
        ],
        "answer": "$u_1=1.398$ mm, $u_2=3.898$ mm, $u_3=1.076$ mm (all in $+x$).",
        "checklist": ["$U$ written with both wall ends at zero", "$W=100u_2+70u_3$", "three equations $\\partial\\Pi/\\partial u_i=0$", "correct elimination", "three displacements with units", "reaction check"],
        "assumptions": ["Units N and N/mm give displacement in mm.", "Figure read as: node 1 joined to the left wall by 60, to node 2 by 40 and to node 3 by 50; node 3 joined to the right wall by 80; 100 N at node 2 and 70 N at node 3 both pointing right."],
        "explain": ["Write the energy in each spring, subtract the work of the two loads.", "Setting the slope of the energy to zero in each free direction is the same as force balance at that node.", "Node 2 hangs only on spring 40, so it moves $100/40=2.5$ mm more than node 1."],
        "examTip": "Order: $U$, $W$, $\\Pi$, three derivatives, solve. Slip: forgetting that spring 1-3 carries $(u_3-u_1)$, and that the 80 spring carries $u_3$ alone.",
        "figureHint": "Redraw Figure 1 with node numbers, 100 N at node 2, 70 N at node 3, walls at both ends.",
    },
    "check": [
        chk("eq1", "150*(165/118)-40*(230/59)-50*(127/118)", 0.0, 1e-9),
        chk("eq2", "-40*(165/118)+40*(230/59)", 100.0, 1e-9),
        chk("eq3", "-50*(165/118)+130*(127/118)", 70.0, 1e-9),
        chk("u1 mm", "165/118", 1.39831, 0.0005),
        chk("u2 mm", "230/59", 3.89831, 0.0005),
        chk("u3 mm", "127/118", 1.07627, 0.0005),
        chk("reaction sum", "60*(165/118)+80*(127/118)", 170.0, 1e-9),
    ],
}
U['u1']['24-1c'] = e

# ---------------------------------------------------------------- 24-3c
e = copy.deepcopy(U['u1']['a1-03'])
e['topic'] = 'u1-t4'
e['kind'] = 'theory'
e['repeat'] = rep('concept', 'a1-03', 'Same principle; Q3(c) 2024 adds how it gives the element-level equations.')
s = e['solution']
s['asks'] = 'State the principle of minimum potential energy and show how it gives the element-level equation $[k]\\{d\\}=\\{f\\}$ (shape functions, element $\\Pi_e$, differentiate).'
s['formulas'] = s['formulas'] + [
    {"name": "Element potential energy", "latex": "$$\\Pi_e=\\tfrac12\\{d\\}^T[k]\\{d\\}-\\{d\\}^T\\{f\\}$$", "where": "$\\{d\\}$ = nodal displacements of the element; $[k]$ = element stiffness; $\\{f\\}$ = element nodal load vector"},
]
s['steps'] = s['steps'][:6] + [
    {"say": "Use at element level. Take one element, interpolate the displacement with shape functions from the nodal values, and write strain and stress from it.",
     "latex": "$$u(x)=[N]\\{d\\},\\qquad \\varepsilon=[B]\\{d\\},\\qquad \\sigma=E[B]\\{d\\}$$"},
    {"say": "Strain energy and work of loads of the element (bar of area $A$, body load $q$ per length, point load $P$ on a node).",
     "latex": "$$U_e=\\tfrac12\\{d\\}^T\\!\\left[\\int_0^{l}[B]^TEA[B]dx\\right]\\{d\\},\\qquad W_e=\\{d\\}^T\\!\\left[\\int_0^{l}[N]^Tq\\,dx+\\{P\\}\\right]$$"},
    {"say": "$\\Pi_e=U_e-W_e$ is now a function of the nodal values only. Set $\\partial\\Pi_e/\\partial\\{d\\}=0$.",
     "latex": "$$[k]\\{d\\}=\\{f\\},\\quad [k]=\\int_0^l[B]^TEA[B]\\,dx,\\quad \\{f\\}=\\int_0^l[N]^Tq\\,dx+\\{P\\}$$"},
    {"say": "For the 2-node bar, $[B]=\\frac1l[-1\\ \\ 1]$, so the result is the familiar element equation.",
     "latex": "$$\\frac{EA}{l}\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}\\begin{Bmatrix}u_1\\\\u_2\\end{Bmatrix}=\\frac{ql}{2}\\begin{Bmatrix}1\\\\1\\end{Bmatrix}$$"},
    {"say": "Whole structure: $\\Pi=\\sum_e\\Pi_e$, so the element matrices are added (assembled) into $[K]\\{D\\}=\\{F\\}$; apply the supports and solve."},
] + [s['steps'][6]]
s['answer'] = ("Principle: of all displacement fields satisfying the essential boundary conditions, the equilibrium one makes $\\Pi=U-W$ a minimum. "
               "Element level: interpolate $u=[N]\\{d\\}$, write $\\Pi_e=\\tfrac12\\{d\\}^T[k]\\{d\\}-\\{d\\}^T\\{f\\}$ and set $\\partial\\Pi_e/\\partial\\{d\\}=0$, giving $[k]\\{d\\}=\\{f\\}$ with $[k]=\\int[B]^TEA[B]dx$ and $\\{f\\}=\\int[N]^Tq\\,dx+\\{P\\}$; assemble over elements.")
s['checklist'] = ["statement with 'kinematically admissible'", '$\\Pi = U - W$', 'shape-function interpolation $u=[N]\\{d\\}$', '$\\Pi_e$ in nodal values', '$\\partial\\Pi_e/\\partial\\{d\\}=0$ giving $[k]\\{d\\}=\\{f\\}$', 'assembly over elements']
s['examTip'] = 'Statement first, then $\\Pi=U-W$, then the 4 lines of the element derivation ending in $[k]\\{d\\}=\\{f\\}$. Slip: leaving out the load term $\\{d\\}^T\\{f\\}$.'
U['u1']['24-3c'] = e

# ================================================================ u2
# ---------------------------------------------------------------- 24-2a
e = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": rep('concept', 'm26-2', 'Same stepped-bar method as m26-2 (two elements, aluminium and steel); here both ends are fixed and P acts at the junction.'),
    "solution": {
        "asks": "Number the nodes and elements, write the two element stiffnesses, assemble the global system, apply both fixed ends, solve for the junction displacement $u_2$, then get the stress in each element (bonus: wall reactions).",
        "terms": [
            {"t": "Element stiffness", "d": "$k=EA/L$ is the axial force needed per unit elongation of the element."},
            {"t": "Assembly", "d": "The junction node 2 is shared, so the global $K_{22}$ adds both element stiffnesses."},
            {"t": "Element stress", "d": "$\\sigma=E\\,(u_j-u_i)/L$, tension positive."},
        ],
        "given": [
            "Element 1 aluminium: $L_1=300$ mm, $A_1=2400\\ \\mathrm{mm^2}$, $E_1=70\\times10^9\\ \\mathrm{N/m^2}=70\\times10^3\\ \\mathrm{N/mm^2}$",
            "Element 2 steel: $L_2=400$ mm, $A_2=600\\ \\mathrm{mm^2}$, $E_2=200\\times10^3\\ \\mathrm{N/mm^2}$",
            "$P=300$ kN $=300\\times10^3$ N at node 2 in $+x$; $u_1=u_3=0$ (walls)",
        ],
        "find": ["(i) nodal displacements", "(ii) stress in each material"],
        "formulas": [
            {"name": "Element stiffness", "latex": "$$k_e=\\frac{E_eA_e}{L_e}$$", "where": "$E_e$ = modulus (N/mm$^2$); $A_e$ = area (mm$^2$); $L_e$ = length (mm); $k_e$ in N/mm"},
            {"name": "Stress", "latex": "$$\\sigma_e=E_e\\frac{u_j-u_i}{L_e}$$", "where": "$u_i,u_j$ = displacements of the element's end nodes (mm)"},
        ],
        "why": "Each element behaves like a spring of stiffness $EA/L$. Two springs in series between two walls, loaded at the joint: the joint moves until the two spring forces together balance $P$.",
        "steps": [
            {"say": "Nodes 1, 2, 3 from left to right; element 1 = nodes 1-2, element 2 = nodes 2-3. Element stiffnesses (N and mm):",
             "latex": "$$k_1=\\frac{70\\times10^3\\times2400}{300}=560\\times10^3\\ \\mathrm{N/mm},\\qquad k_2=\\frac{200\\times10^3\\times600}{400}=300\\times10^3\\ \\mathrm{N/mm}$$"},
            {"say": "Assemble the global matrix.",
             "latex": "$$[K]=10^3\\begin{bmatrix}560&-560&0\\\\-560&860&-300\\\\0&-300&300\\end{bmatrix}\\mathrm{N/mm},\\qquad \\{F\\}=\\{R_1,\\ 300\\times10^3,\\ R_3\\}^T$$"},
            {"say": "Apply $u_1=u_3=0$: delete rows and columns 1 and 3. Only the second equation remains.",
             "latex": "$$860\\times10^3\\,u_2=300\\times10^3$$"},
            {"say": "Solve.", "latex": "$$u_2=\\frac{300}{860}=0.3488\\ \\mathrm{mm}\\ (+x),\\qquad u_1=u_3=0$$"},
            {"say": "Stresses (tension positive).",
             "latex": "$$\\sigma_1=E_1\\frac{u_2-0}{L_1}=70\\times10^3\\frac{0.3488}{300}=81.40\\ \\mathrm{MPa}\\ (\\text{tension, Al})$$"},
            {"say": "Steel is compressed.", "latex": "$$\\sigma_2=E_2\\frac{0-u_2}{L_2}=200\\times10^3\\frac{-0.3488}{400}=-174.42\\ \\mathrm{MPa}\\ (\\text{compression, steel})$$"},
            {"say": "Bonus, reactions $R=k(\\Delta u)$ from the removed rows.",
             "latex": "$$R_1=-560\\times10^3u_2=-195.35\\ \\mathrm{kN},\\qquad R_3=-300\\times10^3u_2=-104.65\\ \\mathrm{kN}$$"},
            {"say": "Check: $R_1+R_3+P=-195.35-104.65+300=0$, and $\\sigma_1A_1=81.40\\times2400=195.35$ kN equals $|R_1|$."},
        ],
        "answer": "$u_1=0$, $u_2=0.3488$ mm, $u_3=0$; $\\sigma_{Al}=+81.40$ MPa (tension), $\\sigma_{steel}=-174.42$ MPa (compression); reactions $R_1=-195.35$ kN, $R_3=-104.65$ kN (both walls push left).",
        "checklist": ["element numbering and connectivity", "$k_1=560\\times10^3$ and $k_2=300\\times10^3$ N/mm", "3x3 global matrix", "boundary conditions applied", "$u_2=0.3488$ mm", "both stresses with sign", "reaction check"],
        "assumptions": ["$P$ acts at the junction node 2 in the $+x$ direction (figure).", "Unit conversion: $70\\times10^9\\ \\mathrm{N/m^2}=70\\times10^3\\ \\mathrm{N/mm^2}$, so N and mm are used throughout.", "Positive $x$ to the right; tension positive."],
        "explain": ["Two springs in parallel to the wall, because the junction pushes both. The load splits in proportion to stiffness: 560 and 300 out of 860.", "The aluminium bar carries 65 percent of $P$ and the steel 35 percent, but steel has only a quarter of the area, so its stress is higher.", "The stress sign shows aluminium stretched and steel squeezed."],
        "examTip": "Write $k_1,k_2$ with units first, then the 3x3. Slip: mixing $\\mathrm{N/m^2}$ with mm; convert $E$ to $\\mathrm{N/mm^2}$.",
        "figureHint": "Two-element bar between two walls, nodes 1-2-3, P at node 2.",
    },
    "check": [
        chk("k1 N/mm", "70e3*2400/300", 560000.0, 1e-6),
        chk("k2 N/mm", "200e3*600/400", 300000.0, 1e-6),
        chk("u2 mm", "300e3/(560e3+300e3)", 0.348837, 1e-5),
        chk("sigma Al", "70e3*(300e3/860e3)/300", 81.3953, 1e-3),
        chk("sigma steel", "-200e3*(300e3/860e3)/400", -174.4186, 1e-3),
        chk("R1 kN", "-560e3*(300e3/860e3)/1000", -195.3488, 1e-3),
        chk("R3 kN", "-300e3*(300e3/860e3)/1000", -104.6512, 1e-3),
        chk("force balance", "-560e3*(300e3/860e3)/1000-300e3*(300e3/860e3)/1000+300", 0.0, 1e-9),
    ],
}
U['u2']['24-2a'] = e

# ---------------------------------------------------------------- 24-2b
e = copy.deepcopy(U['u2']['25-2b'])
e['repeat'] = rep('concept', '25-2b', 'Same derivation of the 2-node bar stiffness matrix; Q2(b) 2024 does not ask the load vector.')
e['solution']['asks'] = 'Derive the stiffness matrix of the 2-node bar element (1 DOF per node, axial displacement) from the linear shape functions: $[k]=\\dfrac{EA}{L}\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}$.'
U['u2']['24-2b'] = e

# ---------------------------------------------------------------- 24-2c
e = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": rep('none', None, 'first appearance (bar and spring in series, three elements)'),
    "solution": {
        "asks": "Number the nodes 1-4 and the three elements (bar, bar, spring), assemble the 4x4 global stiffness, apply the fixed ends at nodes 1 and 4, apply the 8 kN load and solve for $u_2$ and $u_3$.",
        "terms": [
            {"t": "Bar element", "d": "$k=EA/L$ for each of the two bars."},
            {"t": "Spring element", "d": "A spring of stiffness $k$ gives the same $2\\times2$ matrix $k\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}$."},
        ],
        "given": [
            "$E=210$ GPa $=210\\times10^6$ kN/m$^2$, $A=2\\times10^{-4}$ m$^2$",
            "Elements 1 and 2: bars of 2 m each; element 3: spring $k_3=2000$ kN/m",
            "Load 8 kN assumed at node 2 in $+x$; $u_1=u_4=0$",
        ],
        "find": ["$u_2,u_3$"],
        "formulas": [{"name": "Bar stiffness", "latex": "$$k=\\frac{EA}{L}\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}$$", "where": "$E$ = modulus (kN/m$^2$); $A$ = area (m$^2$); $L$ = length (m); $k$ in kN/m"}],
        "why": "A bar and a spring have the same stiffness matrix form, so the chain bar-bar-spring is assembled like three springs in series with walls at both ends.",
        "steps": [
            {"say": "Element stiffnesses (kN and m).", "latex": "$$k_1=k_2=\\frac{210\\times10^{6}\\times2\\times10^{-4}}{2}=21000\\ \\mathrm{kN/m},\\qquad k_3=2000\\ \\mathrm{kN/m}$$"},
            {"say": "Connectivity: element 1 (1,2), element 2 (2,3), element 3 (3,4). Assemble.",
             "latex": "$$[K]=\\begin{bmatrix}21000&-21000&0&0\\\\-21000&42000&-21000&0\\\\0&-21000&23000&-2000\\\\0&0&-2000&2000\\end{bmatrix}\\mathrm{kN/m}$$"},
            {"say": "Boundary conditions $u_1=u_4=0$: keep rows and columns 2 and 3. Load 8 kN at node 2, none at node 3.",
             "latex": "$$\\begin{bmatrix}42000&-21000\\\\-21000&23000\\end{bmatrix}\\begin{Bmatrix}u_2\\\\u_3\\end{Bmatrix}=\\begin{Bmatrix}8\\\\0\\end{Bmatrix}$$"},
            {"say": "Determinant $=42000\\times23000-21000^2=525\\times10^6$. Solve.",
             "latex": "$$u_2=\\frac{8\\times23000}{525\\times10^6}=3.505\\times10^{-4}\\ \\mathrm m=0.3505\\ \\mathrm{mm},\\qquad u_3=\\frac{8\\times21000}{525\\times10^6}=3.2\\times10^{-4}\\ \\mathrm m=0.320\\ \\mathrm{mm}$$"},
            {"say": "Check by reactions: $R_1=-21000u_2=-7.36$ kN and $R_4=-2000u_3=-0.64$ kN; they sum to $-8$ kN, balancing the load."},
            {"say": "If the 8 kN were applied at node 3 instead (right-hand side $\\{0,8\\}^T$): $u_2=0.320$ mm and $u_3=0.640$ mm.",
             "latex": "$$u_2=\\frac{8\\times21000}{525\\times10^6}=0.32\\ \\mathrm{mm},\\qquad u_3=\\frac{8\\times42000}{525\\times10^6}=0.64\\ \\mathrm{mm}$$"},
        ],
        "answer": "With 8 kN at node 2 ($+x$): $u_2=0.3505$ mm, $u_3=0.320$ mm. (If the load is at node 3: $u_2=0.320$ mm, $u_3=0.640$ mm.)",
        "checklist": ["$k_1=k_2=21000$ kN/m and $k_3=2000$ kN/m", "4x4 assembly", "$u_1=u_4=0$ applied", "2x2 solved correctly", "answers in mm with units", "reaction or force-balance check"],
        "assumptions": ["The 8 kN is printed on element 2 with no clear arrow; it is taken as a nodal load of 8 kN acting at node 2 in $+x$ (standard textbook version of this figure). The result for a load at node 3 is also given.", "$E=210$ GPa $=210\\times10^6$ kN/m$^2$, so kN and m are used throughout.", "Fixed wall at node 1 and at node 4 (end of the spring)."],
        "explain": ["A bar and a spring give identical $2\\times2$ matrices, so mix them freely.", "Fix nodes 1 and 4, then only $u_2,u_3$ remain: a $2\\times2$ system.", "The bar is much stiffer than the spring at node 3, so the spring end moves little."],
        "examTip": "State the load assumption in one line at the start. Slip: using GPa and mm mixed; convert $E$ to kN/m$^2$ first.",
        "figureHint": "Draw nodes 1-4, element numbers, 8 kN at node 2, wall at both ends.",
    },
    "check": [
        chk("k bar kN/m", "210e6*2e-4/2", 21000.0, 1e-6),
        chk("det", "42000*23000-21000*21000", 525e6, 1.0),
        chk("u2 mm", "8*23000/525e6*1000", 0.350476, 1e-5),
        chk("u3 mm", "8*21000/525e6*1000", 0.32, 1e-9),
        chk("eq2 residual", "-21000*(8*23000/525e6)+23000*(8*21000/525e6)", 0.0, 1e-9),
        chk("reaction balance", "21000*(8*23000/525e6)+2000*(8*21000/525e6)", 8.0, 1e-9),
        chk("alt load at 3, u2 mm", "8*21000/525e6*1000", 0.32, 1e-9),
        chk("alt load at 3, u3 mm", "8*42000/525e6*1000", 0.64, 1e-9),
    ],
}
U['u2']['24-2c'] = e

# ================================================================ u3
# ---------------------------------------------------------------- 24-3a
e = {
    "topic": "u3-t2", "kind": "numerical",
    "repeat": rep('concept', '25-3c', 'Same method as 25-3c: two Hermite beam elements, work-equivalent loads, solve for the free slopes.'),
    "solution": {
        "asks": "Use one beam element for AB (length $L$) and one for BC (length $2L$), convert the UDL on AB into nodal loads, assemble, apply the supports (A fixed; $v=0$ at B and C), and solve for the slopes $\\theta_B$ and $\\theta_C$.",
        "terms": [
            {"t": "Beam element DOF", "d": "At each node: deflection $v$ and slope $\\theta=dv/dx$."},
            {"t": "Work-equivalent load", "d": "A UDL on an element is replaced by nodal forces and moments that do the same work."},
        ],
        "given": ["$EI=2$ (constant)", "Element 1 (A-B): $L$; element 2 (B-C): $2L$", "UDL $w$ per unit length downward on AB only", "A fixed; B and C are rollers: $v_A=\\theta_A=v_B=v_C=0$"],
        "find": ["$\\theta_B,\\theta_C$ in terms of $w$ and $L$"],
        "formulas": [
            {"name": "Beam element stiffness", "latex": "$$[k]=\\frac{EI}{l^3}\\begin{bmatrix}12&6l&-12&6l\\\\6l&4l^2&-6l&2l^2\\\\-12&-6l&12&-6l\\\\6l&2l^2&-6l&4l^2\\end{bmatrix}$$", "where": "$EI$ = flexural rigidity; $l$ = element length; DOF order $(v_1,\\theta_1,v_2,\\theta_2)$"},
            {"name": "UDL load vector (downward $w$)", "latex": "$$\\{f\\}=\\left\\{-\\frac{wl}{2},\\ -\\frac{wl^2}{12},\\ -\\frac{wl}{2},\\ +\\frac{wl^2}{12}\\right\\}^T$$", "where": "$w$ = load per unit length; $v$ up and $\\theta$ counter-clockwise positive"},
        ],
        "why": "Only the two rotations are unknown, because the fixed end and the rollers remove every deflection and the wall rotation. So the global system collapses to a 2x2 for $\\theta_B,\\theta_C$.",
        "steps": [
            {"say": "Nodes A, B, C; DOF $(v_A,\\theta_A,v_B,\\theta_B,v_C,\\theta_C)$. Supports leave only $\\theta_B,\\theta_C$ free."},
            {"say": "Stiffness terms we need (element 1: $l=L$; element 2: $l=2L$), $EI=2$.",
             "latex": "$$\\text{el.1: }k_{\\theta B\\theta B}=\\frac{4EI}{L}=\\frac8L;\\qquad \\text{el.2: }k_{\\theta B\\theta B}=\\frac{4EI}{2L}=\\frac4L,\\ \\ k_{\\theta B\\theta C}=\\frac{2EI}{2L}=\\frac2L,\\ \\ k_{\\theta C\\theta C}=\\frac{4EI}{2L}=\\frac4L$$"},
            {"say": "Load on element 1 (UDL), moment at B: $+wL^2/12$. No load on element 2.",
             "latex": "$$F_{\\theta B}=+\\frac{wL^2}{12},\\qquad F_{\\theta C}=0$$"},
            {"say": "Reduced system for $\\theta_B,\\theta_C$.",
             "latex": "$$\\frac1L\\begin{bmatrix}12&2\\\\2&4\\end{bmatrix}\\begin{Bmatrix}\\theta_B\\\\\\theta_C\\end{Bmatrix}=\\begin{Bmatrix}wL^2/12\\\\0\\end{Bmatrix}$$"},
            {"say": "Second row: $2\\theta_B+4\\theta_C=0$, so $\\theta_C=-\\theta_B/2$. Put in the first row: $\\tfrac{11}{L}\\theta_B=\\tfrac{wL^2}{12}$.",
             "latex": "$$\\theta_B=\\frac{wL^3}{132},\\qquad \\theta_C=-\\frac{wL^3}{264}$$"},
            {"say": "Check by slope-deflection (independent): $M_{BA}+M_{BC}=0$ with $\\theta_C=-\\theta_B/2$ gives $\\tfrac{5.5EI}{L}\\theta_B=\\tfrac{wL^2}{12}$, i.e. $\\theta_B=\\tfrac{wL^3}{66EI}=\\tfrac{wL^3}{132}$ for $EI=2$."},
        ],
        "answer": "$\\theta_B=\\dfrac{wL^3}{132}$ and $\\theta_C=-\\dfrac{wL^3}{264}$ rad (counter-clockwise positive; $\\theta_B=wL^3/66EI$ in general).",
        "checklist": ["DOF and which are zero", "element stiffness of both beams ($l=L$ and $2L$)", "UDL work-equivalent loads $-wL/2$, $-wL^2/12$, $+wL^2/12$", "reduced 2x2 system", "$\\theta_B=wL^3/132$", "$\\theta_C=-wL^3/264$"],
        "assumptions": ["Euler-Bernoulli beams, constant $EI=2$ in consistent units; the answer is in $w$ and $L$ as asked.", "$v$ up and $\\theta$ counter-clockwise positive; $w$ acts downward on AB only.", "A is a fixed wall; B and C are rollers (zero deflection, free rotation)."],
        "explain": ["Fixed end and rollers remove all deflections, so only the two slopes are unknown.", "The UDL acts only on AB; it enters as a moment $wL^2/12$ at B.", "$\\theta_C$ is opposite in sign to $\\theta_B$: span BC pivots about the roller at C."],
        "examTip": "Write the 2x2 early; most marks are for the correct stiffness terms and the $wL^2/12$ load. Slip: using $l=L$ for element 2.",
        "figureHint": "Beam A-B-C with fixed wall at A, rollers at B and C, UDL $w$ on AB, spans $L$ and $2L$.",
    },
    "check": [
        chk("K_BB coefficient", "8+4", 12.0, 1e-9),
        chk("thetaB (w=L=1)", "1/132", 0.0075758, 1e-6),
        chk("thetaC (w=L=1)", "-1/264", -0.0037879, 1e-6),
        chk("row 1 residual", "12*(1/132)+2*(-1/264)-1/12", 0.0, 1e-12),
        chk("row 2 residual", "2*(1/132)+4*(-1/264)", 0.0, 1e-12),
        chk("slope-deflection thetaB", "(1/12)/5.5/2", 0.0075758, 1e-6),
    ],
}
U['u3']['24-3a'] = e

# ---------------------------------------------------------------- 24-3b
e = copy.deepcopy(U['u3']['23-3c'])
e['repeat'] = rep('concept', '23-3c', 'Same answer: Hermite shape functions of the 2-node beam element (this entry copies 23-3c).')
e['solution']['asks'] = 'Derive the shape functions of the 2-node beam element with two DOF per node (deflection and slope) from a cubic polynomial.'
U['u3']['24-3b'] = e
steps23 = U['u3']['23-3c']['solution']['steps']
note = {"say": "Also asked as Q3(b) 2024: write this same answer."}
if not any(s.get('say') == note['say'] for s in steps23):
    steps23.append(note)

# ================================================================ u4
# ---------------------------------------------------------------- 24-4a
e = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep('none', None, 'first appearance'),
    "solution": {
        "asks": "Differentiate plane stress from plane strain: geometry, which stress or strain is zero, the third normal quantity, $[D]$ matrix, examples.",
        "terms": [
            {"t": "Plane stress", "d": "Thin body loaded only in its own plane; $\\sigma_z=\\tau_{xz}=\\tau_{yz}=0$."},
            {"t": "Plane strain", "d": "Long prismatic body loaded in its cross-section plane and not free to stretch along its axis; $\\varepsilon_z=\\gamma_{xz}=\\gamma_{yz}=0$."},
        ],
        "formulas": [
            {"name": "Plane stress $[D]$", "latex": "$$[D]=\\frac{E}{1-\\nu^2}\\begin{bmatrix}1&\\nu&0\\\\\\nu&1&0\\\\0&0&\\frac{1-\\nu}2\\end{bmatrix}$$", "where": "$E$ = Young's modulus (Pa); $\\nu$ = Poisson's ratio"},
            {"name": "Plane strain $[D]$", "latex": "$$[D]=\\frac{E}{(1+\\nu)(1-2\\nu)}\\begin{bmatrix}1-\\nu&\\nu&0\\\\\\nu&1-\\nu&0\\\\0&0&\\frac{1-2\\nu}2\\end{bmatrix}$$", "where": "same symbols; $\\nu<0.5$"},
        ],
        "why": "Both reduce a 3-D body to a 2-D problem with 3 stresses and 3 strains $(x,y,xy)$. What differs is which of the out-of-plane quantities is forced to zero, and that changes the $[D]$ matrix.",
        "steps": [
            {"say": "Plane stress: body is thin (thickness small compared with in-plane size), loads act in the plane and are uniform across the thickness.",
             "latex": "$$\\sigma_z=\\tau_{xz}=\\tau_{yz}=0,\\qquad \\varepsilon_z=-\\frac{\\nu}{E}(\\sigma_x+\\sigma_y)\\ne0$$"},
            {"say": "Plane strain: body is very long in $z$ and the cross-section does not change along the length; the ends are restrained.",
             "latex": "$$\\varepsilon_z=\\gamma_{xz}=\\gamma_{yz}=0,\\qquad \\sigma_z=\\nu(\\sigma_x+\\sigma_y)\\ne0$$"},
            {"say": "Constitutive matrices: write $[D]$ for plane stress and plane strain as in the formulas. Both give $\\{\\sigma\\}=[D]\\{\\varepsilon\\}$ with $\\{\\sigma\\}=\\{\\sigma_x,\\sigma_y,\\tau_{xy}\\}^T$."},
            {"say": "Link: the plane strain $[D]$ follows from the plane stress one by replacing $E\\to E/(1-\\nu^2)$ and $\\nu\\to\\nu/(1-\\nu)$, so one FE code serves both."},
            {"say": "Examples. Plane stress: thin plate with a hole, thin disc, gear web, thin bracket. Plane strain: long dam, retaining wall, tunnel, long pressurised pipe, rolling contact of a long roller."},
            {"say": "In the element stiffness $[k]=tA[B]^T[D][B]$, plane stress uses the actual thickness $t$; plane strain uses $t=1$ (unit length strip)."},
        ],
        "answer": "Plane stress: thin plate, $\\sigma_z=0$, $\\varepsilon_z\\ne0$, $[D]=\\frac{E}{1-\\nu^2}[\\dots]$. Plane strain: long body, $\\varepsilon_z=0$, $\\sigma_z=\\nu(\\sigma_x+\\sigma_y)$, $[D]=\\frac{E}{(1+\\nu)(1-2\\nu)}[\\dots]$.",
        "checklist": ["geometry of each case", "zero out-of-plane quantities", "non-zero $\\varepsilon_z$ or $\\sigma_z$ with formula", "both $[D]$ matrices", "one example each"],
        "assumptions": [],
        "explain": ["Thin plate: free faces, so no stress through the thickness. Long body: neighbouring slices stop it stretching along the axis, so no strain along it.", "Same 3x3 form of $[D]$, different numbers.", "For $\\nu=0$ the two matrices are identical."],
        "examTip": "Draw the thin plate and the long dam side by side, then write the zero quantities and both $[D]$ matrices. Slip: saying plane stress has no $z$ deformation.",
        "figureHint": "Left: thin plate with in-plane load. Right: long prismatic dam cross-section with a unit slice.",
    },
}
U['u4']['24-4a'] = e

# ---------------------------------------------------------------- 24-4b
e = copy.deepcopy(U['u4']['23-4c'])
e['repeat'] = rep('exact', '23-4c', 'Same integral and ask as 23-4c.')
e['solution']['asks'] = 'Evaluate $I=\\int_{-1}^{1}\\left[3e^x+x^2+\\frac1{x+2}\\right]dx$ by 1-point and 2-point Gauss quadrature (and compare with the exact value).'
U['u4']['24-4b'] = e

# ---------------------------------------------------------------- 24-4c
e = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep('none', None, 'first appearance'),
    "solution": {
        "asks": "Explain, step by step, how a plane stress or plane strain problem is solved with 3-node triangular (CST) elements, up to the stresses.",
        "terms": [
            {"t": "CST element", "d": "Constant strain triangle: 3 nodes, 6 DOF $(u_i,v_i)$, linear displacement so strain and stress are constant inside."},
            {"t": "Shape functions", "d": "$N_i=(a_i+b_ix+c_iy)/2A$, equal to 1 at node $i$ and 0 at the other two."},
        ],
        "formulas": [
            {"name": "Displacement", "latex": "$$\\begin{Bmatrix}u\\\\v\\end{Bmatrix}=\\begin{bmatrix}N_1&0&N_2&0&N_3&0\\\\0&N_1&0&N_2&0&N_3\\end{bmatrix}\\{d\\}$$", "where": "$\\{d\\}=\\{u_1,v_1,u_2,v_2,u_3,v_3\\}^T$ nodal displacements"},
            {"name": "Strain-displacement", "latex": "$$[B]=\\frac1{2A}\\begin{bmatrix}b_1&0&b_2&0&b_3&0\\\\0&c_1&0&c_2&0&c_3\\\\c_1&b_1&c_2&b_2&c_3&b_3\\end{bmatrix},\\ b_1=y_2-y_3,\\ c_1=x_3-x_2\\ (\\text{cyclic})$$", "where": "$A$ = triangle area; $x_i,y_i$ = node coordinates, numbered counter-clockwise"},
            {"name": "Element stiffness", "latex": "$$[k]=t\\,A\\,[B]^T[D][B]$$", "where": "$t$ = thickness; $[D]$ = plane stress or plane strain matrix"},
        ],
        "why": "A triangle with linear displacement is the simplest 2-D element; constant $[B]$ means the stiffness needs no integration, only $tA[B]^T[D][B]$.",
        "steps": [
            {"say": "1. Idealise: decide plane stress (thin) or plane strain (long); pick thickness, $E$, $\\nu$ and the matching $[D]$."},
            {"say": "2. Discretise the region into triangles; number the nodes and elements; list coordinates and connectivity (nodes counter-clockwise). Use finer mesh near stress concentrations."},
            {"say": "3. For each element compute the area $A$ and $b_i,c_i$.",
             "latex": "$$2A=x_1(y_2-y_3)+x_2(y_3-y_1)+x_3(y_1-y_2)$$"},
            {"say": "4. Form $[B]$ and $[D]$, then the element stiffness.", "latex": "$$[k]=tA[B]^T[D][B]\\quad(6\\times6)$$"},
            {"say": "5. Element load vectors: body force, traction on an edge, point loads, converted to nodes (each node gets one third of a body force, half of an edge traction)."},
            {"say": "6. Assemble $[K]$ and $\\{F\\}$ by connectivity (2 DOF per node).", "latex": "$$[K]\\{D\\}=\\{F\\}$$"},
            {"say": "7. Apply the boundary conditions (eliminate fixed DOF) and solve for the nodal displacements."},
            {"say": "8. Post-process: strain and stress in each element; reactions; principal stresses and von Mises.", "latex": "$$\\{\\varepsilon\\}=[B]\\{d\\},\\qquad \\{\\sigma\\}=[D][B]\\{d\\}$$"},
        ],
        "answer": "Idealise, mesh, compute $A,b,c$, form $[B]$ and $[D]$, $[k]=tA[B]^T[D][B]$, element loads, assemble, apply BC, solve $[K]\\{D\\}=\\{F\\}$, then $\\{\\varepsilon\\}=[B]\\{d\\}$ and $\\{\\sigma\\}=[D][B]\\{d\\}$.",
        "checklist": ["plane stress or strain choice and $[D]$", "discretisation, nodes, connectivity", "shape functions or $[B]$", "$[k]=tA[B]^TD B$", "load conversion", "assembly, BC, solve", "stress recovery"],
        "assumptions": ["Linear elastic, small deformations, constant thickness for plane stress."],
        "explain": ["Cut the body into triangles, give each triangle a stiffness, join them at nodes, then solve like a truss but with 2 DOF per node.", "Strain is constant in each triangle, so a fine mesh is needed where strain changes quickly.", "Stresses are found after the displacements, element by element."],
        "examTip": "Write the 8 steps as a numbered list, then the three key formulas. Slip: numbering nodes clockwise makes $A$ negative.",
        "figureHint": "A plate meshed with triangles with node and element numbers; one triangle with $(x_i,y_i)$ and 6 DOF.",
    },
}
U['u4']['24-4c'] = e

# ================================================================ u5
# ---------------------------------------------------------------- 24-5a
e = copy.deepcopy(U['u5']['25-5a'])
e['repeat'] = rep('exact', '25-5a', 'Same derivation of the consistent element mass matrix of the 2-node bar.')
U['u5']['24-5a'] = e

# ---------------------------------------------------------------- 24-5b
e = copy.deepcopy(U['u5']['23-5c'])
e['repeat'] = rep('concept', '23-5c', "Same content: Hamilton's principle and the element-level equation of motion.")
e['solution']['asks'] = "State Hamilton's principle and explain, step by step, how it gives the element-level equation of motion $[m]\\{\\ddot d\\}+[k]\\{d\\}=\\{f\\}$ of a dynamic problem."
e['solution']['steps'].append({"say": "At element level the same steps give $[m]\\{\\ddot d\\}+[k]\\{d\\}=\\{f\\}$ with $[m]=\\int\\rho[N]^T[N]\\,dV$; assembly over elements gives the global equation."})
U['u5']['24-5b'] = e

# ---------------------------------------------------------------- 24-5c
e = copy.deepcopy(U['u5']['25-5b'])
e['repeat'] = rep('exact', '25-5b', 'Same bar, same ask as 25-5b (2 m bar fixed at both ends).')
e['solution']['asks'] = 'Find the natural frequency of a 2 m bar fixed at both ends using at least two finite elements (2 equal elements, consistent mass) and compare with the exact value.'
e['solution']['steps'].append({"say": "Numbers for steel ($E=200$ GPa, $\\rho=7850\\ \\mathrm{kg/m^3}$): $\\sqrt{E/\\rho}=5047.5$ m/s, so $\\omega_1\\approx1.732\\times5047.5=8742.6$ rad/s, $f_1=\\omega_1/2\\pi=1391$ Hz (exact $\\omega_1=7928$ rad/s)."})
e['solution']['assumptions'].append('Steel values are given only as an optional numerical illustration; the question gives no material data.')
e['check'] = e.get('check', []) + [
    chk("steel omega", "sqrt(3*200e9/7850)", 8742.6, 0.1),
    chk("steel f Hz", "sqrt(3*200e9/7850)/(2*pi)", 1391.43, 0.05),
    chk("steel exact omega", "pi/2*sqrt(200e9/7850)", 7928.8, 0.5),
]
U['u5']['24-5c'] = e

for u in U:
    save(u, U[u])
print('written')
