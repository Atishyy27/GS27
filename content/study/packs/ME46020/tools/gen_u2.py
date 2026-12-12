"""Generator for packs/ME46020/units/u2/pyq-solutions.json (Unit 2, 1-D elements).
Numbers were first computed in a scratch numpy script (assemble, solve, reactions); the check[] entries repeat them
as closed-form Python expressions. Run: python gen_u2.py"""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units", "u2", "pyq-solutions.json")


def chk(name, py, expect, tol):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


# ---------------------------------------------------------------- shape functions (23-2c, 25-2a, a1-18)
def shape_entry(which):
    lin_steps = [
        {"say": "Linear (2-node) element: nodes 1 and 2 at $x=0$ and $x=L$. Assume a complete linear polynomial for the displacement.",
         "latex": r"$$u(x)=a_0+a_1x$$"},
        {"say": "Apply the nodal conditions $u(0)=u_1$ and $u(L)=u_2$ and solve for the constants.",
         "latex": r"$$a_0=u_1,\qquad a_1=\frac{u_2-u_1}{L}$$"},
        {"say": "Substitute back and collect the coefficient of each nodal value. Those coefficients are the shape functions.",
         "latex": r"$$u=\Big(1-\frac{x}{L}\Big)u_1+\frac{x}{L}\,u_2=N_1u_1+N_2u_2,\qquad N_1=1-\frac{x}{L},\ \ N_2=\frac{x}{L}$$"},
        {"say": "Same result in the natural coordinate $\\xi=\\dfrac{2x}{L}-1$ ($-1\\le\\xi\\le1$).",
         "latex": r"$$N_1=\frac{1-\xi}{2},\qquad N_2=\frac{1+\xi}{2}$$"},
        {"say": "Check: $N_1+N_2=1$ everywhere, and $N_i=1$ at its own node, $0$ at the other.",
         "latex": r"$$N_1(0)=1,\ N_1(L)=0,\ N_2(0)=0,\ N_2(L)=1$$"},
    ]
    quad_steps = [
        {"say": "Quadratic (3-node) element: nodes 1, 2, 3 at $x=0,\\ L/2,\\ L$ (middle node at the centre). Assume a complete quadratic polynomial.",
         "latex": r"$$u(x)=a_0+a_1x+a_2x^2$$"},
        {"say": "Apply the three nodal conditions.",
         "latex": r"$$u_1=a_0,\qquad u_2=a_0+a_1\frac{L}{2}+a_2\frac{L^2}{4},\qquad u_3=a_0+a_1L+a_2L^2$$"},
        {"say": "Solve the three equations for $a_0,a_1,a_2$.",
         "latex": r"$$a_0=u_1,\qquad a_1=\frac{-3u_1+4u_2-u_3}{L},\qquad a_2=\frac{2u_1-4u_2+2u_3}{L^2}$$"},
        {"say": "Substitute and collect the coefficient of $u_1$, $u_2$, $u_3$.",
         "latex": r"$$N_1=1-\frac{3x}{L}+\frac{2x^2}{L^2}=\Big(1-\frac{x}{L}\Big)\Big(1-\frac{2x}{L}\Big),\quad N_2=\frac{4x}{L}-\frac{4x^2}{L^2}=\frac{4x}{L}\Big(1-\frac{x}{L}\Big),\quad N_3=-\frac{x}{L}+\frac{2x^2}{L^2}=\frac{x}{L}\Big(\frac{2x}{L}-1\Big)$$"},
        {"say": "Same functions in the natural coordinate $\\xi=\\dfrac{2x}{L}-1$.",
         "latex": r"$$N_1=\frac{\xi(\xi-1)}{2},\qquad N_2=1-\xi^2,\qquad N_3=\frac{\xi(\xi+1)}{2}$$"},
        {"say": "Check: $N_1+N_2+N_3=1$; each $N_i=1$ at its own node and $0$ at the other two.",
         "latex": r"$$N_1+N_2+N_3=\Big(1-\tfrac{3x}{L}+\tfrac{2x^2}{L^2}\Big)+\Big(\tfrac{4x}{L}-\tfrac{4x^2}{L^2}\Big)+\Big(-\tfrac{x}{L}+\tfrac{2x^2}{L^2}\Big)=1$$"},
    ]
    defn = [{"say": "Definition: a shape (interpolation) function $N_i$ is the function that gives the field inside the element from the nodal values, $u(x)=\\sum N_i(x)\\,u_i$. Properties: $N_i=1$ at node $i$ and $0$ at the other nodes (Kronecker delta), and $\\sum N_i=1$ (rigid-body motion is represented).",
             "latex": r"$$u(x)=\sum_i N_i(x)\,u_i,\qquad N_i(x_j)=\delta_{ij},\qquad \sum_i N_i=1$$"}]
    plot = [{"say": "Plot (sketch on a $0$ to $L$ axis). Linear: $N_1$ falls as a straight line from 1 to 0, $N_2$ rises from 0 to 1, they cross at $0.5$ at $x=L/2$. Quadratic: $N_2$ is a parabola, zero at the end nodes and 1 at mid-node; $N_1$ and $N_3$ are parabolas equal to 1 at their own node, 0 at the other two, and dip to $-0.125$ (below zero) between the other nodes: $N_3$ at $x=L/4$ and $N_1$ at $x=3L/4$.",
             "latex": r"$$N_1(L/4)=\tfrac38,\ N_2(L/4)=\tfrac34,\ N_3(L/4)=-\tfrac18$$"}]
    base = {
        "terms": [
            {"t": "Shape (interpolation) function", "d": "Function $N_i(x)$ that is 1 at node $i$ and 0 at all other nodes; it spreads the nodal values over the element."},
            {"t": "Polynomial basis", "d": "The assumed displacement polynomial: 2 nodes need a linear one (2 constants), 3 nodes a quadratic (3 constants)."},
            {"t": "Natural coordinate $\\xi$", "d": "Element-local coordinate running from $-1$ to $+1$, independent of the element length."},
        ],
        "formulas": [
            {"name": "Linear element shape functions", "latex": r"$$N_1=1-\frac{x}{L},\quad N_2=\frac{x}{L}$$",
             "where": "$x$ = distance from node 1 (m); $L$ = element length (m); $N_1,N_2$ = dimensionless shape functions of nodes 1 and 2"},
            {"name": "Quadratic element shape functions", "latex": r"$$N_1=\Big(1-\frac{x}{L}\Big)\Big(1-\frac{2x}{L}\Big),\ N_2=\frac{4x}{L}\Big(1-\frac{x}{L}\Big),\ N_3=\frac{x}{L}\Big(\frac{2x}{L}-1\Big)$$",
             "where": "$x$ = distance from node 1 (m); $L$ = element length (m); node 2 is at the mid-point $x=L/2$; $N_1,N_2,N_3$ dimensionless"},
        ],
        "why": "Inside an element we do not know the field, only its values at the nodes. We assume a polynomial with as many constants as nodes, force it to pass through the nodal values, and rewrite it as $u=\\sum N_i u_i$. Doing this once, generally, gives functions of position that are re-used for every element in the stiffness, load and stress calculations.",
        "checklist": ["Polynomial assumed with number of constants = number of nodes", "Nodal conditions written and constants solved", "Final $N_i$ written in $x$ (and/or $\\xi$)", "Check $\\sum N_i=1$ and Kronecker-delta property", "Neat sketch with node values marked"],
        "assumptions": ["Middle node of the 3-node element is at the exact mid-point $x=L/2$.", "Displacement only (1 DOF per node); $x$ measured from node 1."],
        "explain": ["Each shape function is a hat that is 1 at its own node and 0 at the others, so the sum of (hat times nodal value) passes exactly through every nodal value.",
                    "Two nodes can only fix a straight line, three nodes fix a parabola; that is why the polynomial degree rises with the node count.",
                    "Writing the answer in $\\xi$ from $-1$ to $1$ is the same thing, just independent of $L$; later units (isoparametric elements) use this form."],
        "examTip": "Write assumed polynomial, nodal conditions, solved constants, then N's, in that order, and draw the plot with node values marked. Slip: forgetting that the middle node sits at $L/2$ (not at an end), which changes the quadratic result.",
        "figureHint": "One axis $x$ from 0 to $L$ with nodes marked. Linear: two straight lines (1 to 0 and 0 to 1) crossing at 0.5. Quadratic: three parabolas; $N_2$ is a hump with peak 1 at $L/2$, $N_1$ and $N_3$ equal 1 at their own end and dip below zero between the other two nodes.",
    }
    if which == "23-2c":
        steps = lin_steps + quad_steps
        asks = "Derive the interpolation (shape) functions for the linear (2-node) and the quadratic (3-node) bar element: assume a polynomial, apply the nodal conditions, solve, and read off $N_i$."
        rep = {"type": "concept", "of": "25-2a", "note": "Same derivation asked in 25-2a (three-node only, with a plot) and a1-18 (two- and three-node with plots)."}
    elif which == "25-2a":
        steps = defn + quad_steps + plot
        asks = "Say what shape functions are, derive them for the 3-node line element (assume quadratic polynomial, apply nodal conditions) and plot them over the element."
        rep = {"type": "concept", "of": "23-2c", "note": "Newest end-sem appearance (carries the full solution). Same derivation as 23-2c (2-node and 3-node) and a1-18; here the definition and the plot are asked as well."}
    else:  # a1-18
        steps = lin_steps + quad_steps + plot
        asks = "Derive the shape functions for the 2-node and 3-node bar elements and plot them between the nodes of the element."
        rep = {"type": "concept", "of": "25-2a", "note": "Same as 23-2c and 25-2a; this one asks both elements and the plots."}
    sol = dict(base)
    sol["asks"] = asks
    sol["steps"] = steps
    sol["answer"] = ("Linear: $N_1=1-x/L$, $N_2=x/L$. Quadratic (mid-node at $L/2$): $N_1=1-3x/L+2x^2/L^2$, $N_2=4x/L-4x^2/L^2$, "
                     "$N_3=-x/L+2x^2/L^2$; equivalently in $\\xi$: $\\xi(\\xi-1)/2,\\ 1-\\xi^2,\\ \\xi(\\xi+1)/2$.")
    if which == "25-2a":
        sol["formulas"] = [base["formulas"][1]]
    ent = {"topic": "u2-t1", "kind": "derivation", "repeat": rep, "solution": sol,
           "check": [
               chk("N1+N2+N3 at x/L=0.3 (partition of unity)", "(1-3*0.3+2*0.3**2)+(4*0.3-4*0.3**2)+(-0.3+2*0.3**2)", 1.0, 1e-9),
               chk("N2 at midpoint x/L=0.5", "4*0.5-4*0.5**2", 1.0, 1e-9),
               chk("N1 at x/L=0.25", "1-3*0.25+2*0.25**2", 0.375, 1e-9),
               chk("N3 at x/L=0.25", "-0.25+2*0.25**2", -0.125, 1e-9),
           ]}
    return ent


# ---------------------------------------------------------------- 25-2b
e_25_2b = {
    "topic": "u2-t2", "kind": "derivation",
    "repeat": {"type": "none", "of": None, "note": "Derivation of the bar stiffness matrix and the distributed-load vector; the same $\\mathbf{k}$ and $\\mathbf{f}$ are used in the numericals 25-2c, 23-2a, a1-22."},
    "solution": {
        "asks": "Derive $\\mathbf{k}$ of the 2-node bar element from the linear shape functions and the strain-displacement relation, and the consistent nodal load vector for an axial distributed load.",
        "terms": [
            {"t": "Strain-displacement matrix $\\mathbf{B}$", "d": "Gives strain from nodal displacements: $\\varepsilon=du/dx=\\mathbf{B}\\mathbf{d}$."},
            {"t": "Distributed axial load $c(x)$", "d": "Axial force per unit length (N/m) acting along the bar (e.g. self-weight $\\rho A g$)."},
            {"t": "Consistent (work-equivalent) nodal load", "d": "Nodal forces that do the same work as the distributed load: $\\mathbf{f}=\\int \\mathbf{N}^T c\\,dx$."},
        ],
        "formulas": [
            {"name": "Element stiffness", "latex": r"$$\mathbf{k}=\int_0^L \mathbf{B}^T EA\,\mathbf{B}\,dx=\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$$",
             "where": "$E$ = Young's modulus (Pa); $A$ = cross-section area (m^2); $L$ = element length (m); $\\mathbf{k}$ in N/m"},
            {"name": "Equivalent nodal load for uniform $c$", "latex": r"$$\mathbf{f}=\int_0^L\mathbf{N}^Tc\,dx=\frac{cL}{2}\begin{Bmatrix}1\\1\end{Bmatrix}$$",
             "where": "$c$ = axial load per unit length (N/m); $L$ = element length (m); $\\mathbf{f}$ in N"},
        ],
        "why": "The element is in equilibrium when the total potential energy $\\Pi=\\tfrac12\\int EA\\,(u')^2dx-\\int c\\,u\\,dx-\\sum F_iu_i$ is stationary. Putting $u=\\mathbf{N}\\mathbf{d}$ turns $\\Pi$ into $\\tfrac12\\mathbf{d}^T\\mathbf{k}\\mathbf{d}-\\mathbf{d}^T\\mathbf{f}$ and $\\partial\\Pi/\\partial\\mathbf{d}=0$ gives $\\mathbf{k}\\mathbf{d}=\\mathbf{f}$. (The weak form of $\\tfrac{d}{dx}(EA\\,u')+c=0$ gives the same result.)",
        "steps": [
            {"say": "Governing equation of the bar under distributed axial load $c(x)$ (N/m).",
             "latex": r"$$\frac{d}{dx}\Big(EA\frac{du}{dx}\Big)+c(x)=0$$"},
            {"say": "Linear interpolation over the 2-node element (nodes at $x=0$ and $x=L$).",
             "latex": r"$$u=N_1u_1+N_2u_2,\qquad N_1=1-\frac{x}{L},\ \ N_2=\frac{x}{L}$$"},
            {"say": "Strain is the derivative; $\\mathbf{B}$ is constant, so the element is a constant-strain element.",
             "latex": r"$$\varepsilon=\frac{du}{dx}=\begin{bmatrix}-\tfrac1L&\tfrac1L\end{bmatrix}\begin{Bmatrix}u_1\\u_2\end{Bmatrix}=\mathbf{B}\mathbf{d}$$"},
            {"say": "Strain energy and work of the distributed load, then total potential energy.",
             "latex": r"$$\Pi=\frac12\int_0^L EA\,\mathbf{d}^T\mathbf{B}^T\mathbf{B}\,\mathbf{d}\,dx-\int_0^L c\,\mathbf{N}\mathbf{d}\,dx-\mathbf{d}^T\mathbf{F}$$"},
            {"say": "Set $\\partial\\Pi/\\partial\\mathbf{d}=0$: stiffness integral ($EA$ constant).",
             "latex": r"$$\mathbf{k}=EA\,L\begin{Bmatrix}-\tfrac1L\\ \tfrac1L\end{Bmatrix}\begin{bmatrix}-\tfrac1L&\tfrac1L\end{bmatrix}=\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$$"},
            {"say": "Consistent load vector for the distributed load; for uniform $c$ each node takes half the total load $cL$.",
             "latex": r"$$\mathbf{f}=\int_0^L\begin{Bmatrix}1-x/L\\x/L\end{Bmatrix}c\,dx=\frac{cL}{2}\begin{Bmatrix}1\\1\end{Bmatrix}$$"},
            {"say": "If the load varies linearly, $c=c_1N_1+c_2N_2$, the vector becomes unequal (extra, only if asked).",
             "latex": r"$$\mathbf{f}=\frac{L}{6}\begin{Bmatrix}2c_1+c_2\\c_1+2c_2\end{Bmatrix}$$"},
            {"say": "Element equation, with $F_1,F_2$ any concentrated nodal loads.",
             "latex": r"$$\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\begin{Bmatrix}u_1\\u_2\end{Bmatrix}=\frac{cL}{2}\begin{Bmatrix}1\\1\end{Bmatrix}+\begin{Bmatrix}F_1\\F_2\end{Bmatrix}$$"},
        ],
        "answer": "$\\mathbf{k}=\\dfrac{EA}{L}\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}$ and, for uniform axial load $c$ per unit length, $\\mathbf{f}=\\dfrac{cL}{2}\\{1,\\ 1\\}^T$.",
        "checklist": ["Governing equation or energy statement written", "Linear shape functions and $\\mathbf{B}=[-1/L,\\ 1/L]$", "Integration giving $EA/L$ matrix", "Load vector $\\int\\mathbf{N}^Tc\\,dx=cL/2$ each node", "Final element equation $\\mathbf{k}\\mathbf{d}=\\mathbf{f}$"],
        "assumptions": ["Prismatic element: $E$ and $A$ constant over the element.", "Load $c$ is uniform for the quoted $cL/2$ result (linear variation shown as an extra).", "Small strain, linear elastic, 1 DOF per node."],
        "explain": ["$EA/L$ is the stiffness of a simple spring made from the bar, the matrix pattern $[1,-1;-1,1]$ is just that spring's stiffness written for two nodes.",
                    "$\\mathbf{B}$ is constant because the displacement is a straight line, so the strain is the same everywhere in the element.",
                    "A uniform distributed load is shared equally by the two nodes, each takes half of the total $cL$; that is why the self-weight vector is $\\rho AgL/2$ per node."],
        "examTip": "State $\\mathbf{B}=[-1/L,\\ 1/L]$ and the two integrals clearly, then box $\\mathbf{k}$ and $\\mathbf{f}$. Slip: forgetting the load vector (the question says distributed loading), or leaving out the factor $L$ from the integral of a constant.",
        "figureHint": "Sketch the bar element from node 1 to node 2 with length $L$, the uniform arrows of load $c$ along it, and the equivalent nodal forces $cL/2$ at each end.",
    },
}

# ---------------------------------------------------------------- a1-20 heat-conduction weak form
e_a1_20 = {
    "topic": "u2-t3", "kind": "derivation",
    "repeat": {"type": "concept", "of": "25-1c", "note": "Same weak form with constant source $q_0$; 25-1c asks it with $q(x)$. Here the element equations (linear element) are also asked."},
    "solution": {
        "asks": "Write the weighted-residual weak form of $k\\,T''+q_0=0$ over one element, integrate by parts to move one derivative to the weight function, and then substitute linear shape functions to get the element equation $\\mathbf{k}\\mathbf{T}=\\mathbf{f}+\\mathbf{Q}$.",
        "terms": [
            {"t": "Weak form", "d": "Integral statement obtained by multiplying the equation by a weight function $w$ and integrating by parts so only first derivatives remain."},
            {"t": "Essential BC", "d": "Prescribed temperature $T$ at a node (must be imposed on the trial functions)."},
            {"t": "Natural BC", "d": "Prescribed heat flux $-kT'$; appears automatically through the boundary term $Q_1,Q_2$."},
            {"t": "$q_0$", "d": "Internal heat generated per unit volume (W/m^3), constant."},
        ],
        "formulas": [
            {"name": "Weak form (one element $x_a\\le x\\le x_b$)", "latex": r"$$\int_{x_a}^{x_b}k\frac{dw}{dx}\frac{dT}{dx}\,dx=\int_{x_a}^{x_b}w\,q_0\,dx+w(x_a)Q_1+w(x_b)Q_2$$",
             "where": "$w$ = weight function; $T$ = temperature (C); $k$ = conductivity (W/m K); $q_0$ = heat source (W/m^3); $Q_1=-kT'(x_a)$, $Q_2=kT'(x_b)$ = heat inflow at the end nodes (W/m^2 per unit area)"},
            {"name": "Element equation, linear element", "latex": r"$$\frac{k}{h}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\begin{Bmatrix}T_1\\T_2\end{Bmatrix}=\frac{q_0h}{2}\begin{Bmatrix}1\\1\end{Bmatrix}+\begin{Bmatrix}Q_1\\Q_2\end{Bmatrix}$$",
             "where": "$h$ = element length (m); $T_1,T_2$ = nodal temperatures (C); for cross-section $A$ multiply $k$ and $q_0$ terms by $A$ and $Q$ becomes heat flow (W)"},
        ],
        "why": "The differential equation must hold at every point, which is too strong for a polynomial approximation. Multiplying by an arbitrary weight $w$ and integrating asks it to hold on average. Integration by parts lowers the derivative order so linear shape functions can be used, and creates the boundary terms that carry the heat-flux (natural) conditions.",
        "steps": [
            {"say": "Governing equation over the element and its residual weighted by $w(x)$, set to zero.",
             "latex": r"$$k\frac{d^2T}{dx^2}+q_0=0\ \Rightarrow\ \int_{x_a}^{x_b}w\Big(k\frac{d^2T}{dx^2}+q_0\Big)dx=0$$"},
            {"say": "Integrate the second-derivative term by parts once.",
             "latex": r"$$\int_{x_a}^{x_b}w\,k\,T''dx=\Big[w\,k\,T'\Big]_{x_a}^{x_b}-\int_{x_a}^{x_b}k\,w'T'\,dx$$"},
            {"say": "Substitute: this is the weak form. Move the integral with $w'T'$ to the left.",
             "latex": r"$$\int_{x_a}^{x_b}k\,w'T'\,dx=\int_{x_a}^{x_b}w\,q_0\,dx+\Big[w\,k\,T'\Big]_{x_a}^{x_b}$$"},
            {"say": "Name the boundary terms: $Q_1=-kT'(x_a)$, $Q_2=kT'(x_b)$ (heat inflow at the end nodes). Then the boundary term is $w(x_a)Q_1+w(x_b)Q_2$.",
             "latex": r"$$\Big[w\,kT'\Big]_{x_a}^{x_b}=w(x_b)\,kT'(x_b)-w(x_a)\,kT'(x_a)=w(x_a)Q_1+w(x_b)Q_2$$"},
            {"say": "Boundary conditions: $T$ prescribed is essential (imposed on $T$ and $w=0$ there); flux prescribed is natural (goes into $Q$).",
             "latex": r"$$T(x)=T_{\text{given}}\ \ (\text{essential}),\qquad -k\,T'=q_{\text{given}}\ \ (\text{natural})$$"},
            {"say": "Linear element, $h=x_b-x_a$: interpolate $T=N_1T_1+N_2T_2$ and use Galerkin weights $w=N_i$ ($i=1,2$).",
             "latex": r"$$N_1=1-\frac{x-x_a}{h},\quad N_2=\frac{x-x_a}{h},\quad N_1'=-\frac1h,\ \ N_2'=\frac1h$$"},
            {"say": "Left-hand side gives $\\mathbf{k}$ ($K_{ij}=\\int kN_i'N_j'dx$).",
             "latex": r"$$K_{11}=\int_0^h k\frac{1}{h^2}dx=\frac kh,\ \ K_{12}=-\frac kh,\ \ \mathbf{k}=\frac kh\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$$"},
            {"say": "Source term gives $\\mathbf{f}$ ($f_i=\\int N_iq_0dx$).",
             "latex": r"$$f_1=\int_0^h\Big(1-\frac xh\Big)q_0\,dx=\frac{q_0h}{2},\quad f_2=\frac{q_0h}{2}$$"},
            {"say": "Assemble the element equation.",
             "latex": r"$$\frac kh\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\begin{Bmatrix}T_1\\T_2\end{Bmatrix}=\frac{q_0h}{2}\begin{Bmatrix}1\\1\end{Bmatrix}+\begin{Bmatrix}Q_1\\Q_2\end{Bmatrix}$$"},
        ],
        "answer": "Weak form: $\\int k\\,w'T'dx=\\int w\\,q_0dx+w(x_a)Q_1+w(x_b)Q_2$. Element equation: $\\dfrac{k}{h}\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}\\{T_1,T_2\\}^T=\\dfrac{q_0h}{2}\\{1,1\\}^T+\\{Q_1,Q_2\\}^T$ (with area $A$ multiply by $A$).",
        "checklist": ["Weighted residual integral written", "Integration by parts shown", "Boundary terms identified as heat flux; essential vs natural BC named", "Linear shape functions and derivatives", "$\\mathbf{k}$, $\\mathbf{f}$ and final element equation"],
        "assumptions": ["Question gives no area, so the equation is written per unit cross-section area (for area $A$ multiply $k$, $q_0$ terms by $A$).", "Linear 2-node element, Galerkin weights $w=N_i$, constant $k$ and $q_0$.", "Sign: $Q_1=-kT'(x_a)$ and $Q_2=kT'(x_b)$ are heat inflows at the two nodes."],
        "explain": ["Multiply by $w$ and integrate: you ask the heat balance to hold on average over the element, not at every point.",
                    "Integration by parts lets you use straight-line temperatures in the element, because only first derivatives remain.",
                    "The boundary term that falls out is exactly the heat flux through the end nodes; so flux conditions need no extra work, while fixed temperatures must be imposed."],
        "examTip": "Show the integration by parts line explicitly (that is where the marks are) and name $Q_1,Q_2$ as flux terms. Slip: dropping the boundary term or getting its sign wrong.",
        "figureHint": "Draw the 1-D element from $x_a$ to $x_b$ (length $h$), temperatures $T_1,T_2$ at the ends, heat inflow $Q_1,Q_2$ arrows at the ends and the uniform heat source $q_0$ inside.",
    },
}

# ---------------------------------------------------------------- 23-2a
e_23_2a = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2c", "note": "Same two-element bar assembly; here one section, compressive end load, stresses from nodal displacements."},
    "solution": {
        "asks": "Model the rod as 2 equal bar elements, assemble $[K]\\{u\\}=\\{F\\}$, apply the fixed end at node 1, find $u_2,u_3$ and the stress in each element from $\\sigma=E\\,\\Delta u/L$.",
        "terms": [
            {"t": "Bar element stiffness", "d": "$k=AE/L$, the axial spring stiffness of one element."},
            {"t": "Compressive load", "d": "Load pushing toward the wall, so it is negative in the $+x$ (away from wall) convention."},
        ],
        "given": ["$E=207\\ \\mathrm{GPa}=207\\times10^9\\ \\mathrm{N/m^2}$", "$A=500\\ \\mathrm{mm^2}=500\\times10^{-6}\\ \\mathrm{m^2}$", "$L_1=L_2=0.5\\ \\mathrm{m}$", "$F_3=-12\\ \\mathrm{kN}$ (compression), node 1 fixed"],
        "find": ["Nodal displacements $u_2,u_3$", "Axial stress in elements 1 and 2"],
        "formulas": [
            {"name": "Element stiffness matrix", "latex": r"$$\mathbf{k}=\frac{AE}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$$", "where": "$A$ = area (m^2); $E$ = modulus (N/m^2); $L$ = element length (m); $\\mathbf{k}$ in N/m"},
            {"name": "Element stress", "latex": r"$$\sigma=E\,\frac{u_j-u_i}{L}$$", "where": "$u_i,u_j$ = nodal displacements of the element (m); $E$ (Pa); $L$ (m); $\\sigma$ in Pa"},
        ],
        "why": "A bar element behaves like a spring of stiffness $AE/L$. Assembling the element matrices gives the structure's spring chain, removing the fixed DOF removes the rigid-body mode, and the remaining equations give the displacements. Stress follows from the constant strain of each element.",
        "steps": [
            {"say": "Mesh: node 1 (wall), 2, 3; element 1 = nodes (1,2), element 2 = nodes (2,3), $x$ positive away from the wall. Both elements have the same stiffness.",
             "latex": r"$$k=\frac{AE}{L}=\frac{(500\times10^{-6})(207\times10^{9})}{0.5}=207\times10^{6}\ \mathrm{N/m}$$"},
            {"say": "Assemble the global equations. The compressive load is $-12\\,000$ N at node 3.",
             "latex": r"$$207\times10^{6}\begin{bmatrix}1&-1&0\\-1&2&-1\\0&-1&1\end{bmatrix}\begin{Bmatrix}u_1\\u_2\\u_3\end{Bmatrix}=\begin{Bmatrix}R_1\\0\\-12000\end{Bmatrix}$$"},
            {"say": "Boundary condition $u_1=0$: delete row and column 1. Reduced system:",
             "latex": r"$$207\times10^{6}\begin{bmatrix}2&-1\\-1&1\end{bmatrix}\begin{Bmatrix}u_2\\u_3\end{Bmatrix}=\begin{Bmatrix}0\\-12000\end{Bmatrix}$$"},
            {"say": "Solve: from row 1 $u_3=2u_2$; row 2 then gives $u_2$.",
             "latex": r"$$u_2=\frac{-12000}{207\times10^{6}}=-5.797\times10^{-5}\ \mathrm{m},\qquad u_3=2u_2=-1.159\times10^{-4}\ \mathrm{m}$$"},
            {"say": "Stress in each element (negative means compression).",
             "latex": r"$$\sigma_1=E\frac{u_2-u_1}{L}=207\times10^{9}\frac{-5.797\times10^{-5}}{0.5}=-24.0\ \mathrm{MPa},\quad \sigma_2=E\frac{u_3-u_2}{L}=-24.0\ \mathrm{MPa}$$"},
            {"say": "Check by statics: the force is the same in both elements, so the stress is the same.",
             "latex": r"$$\sigma=\frac{P}{A}=\frac{-12000}{500\times10^{-6}}=-24.0\ \mathrm{MPa},\qquad R_1=+12\ \mathrm{kN}$$"},
        ],
        "answer": "$u_2=-5.797\\times10^{-5}$ m ($-0.0580$ mm), $u_3=-1.159\\times10^{-4}$ m ($-0.1159$ mm); stress in both elements $=-24.0$ MPa (compressive); wall reaction $R_1=+12$ kN.",
        "checklist": ["Element stiffness $AE/L$ computed with consistent units", "Global matrix assembled correctly", "Boundary condition $u_1=0$ applied and reduced system solved", "Both displacements with sign and units", "Stress in each element via $E\\,\\Delta u/L$, sign = compression", "Statics check $P/A$"],
        "assumptions": ["Positive $x$ points from the wall (node 1) to the free end; so a compressive load is $-12$ kN.", "Both elements 0.5 m with the same $E$ and $A$ (taken from Fig. 2).", "Self-weight neglected."],
        "explain": ["Each element is a spring of stiffness 207 MN/m; two springs in series carry the same 12 kN, so each stretches (compresses) by 12000/207e6 m.",
                    "The tip moves twice as much as the mid-node because both elements compress equally, $u_3=2u_2$.",
                    "Stress is simply force over area here; the FEM stress and the hand check match because the load is carried only at the end."],
        "examTip": "Write $k=AE/L$ with units, the 2x2 reduced system, then the answers with signs. Slip: mixing mm$^2$ and m$^2$, or forgetting the compressive load is negative.",
        "figureHint": "Redraw the rod: wall, nodes 1-2-3 with 0.5 m spacing, element numbers, the 12 kN arrow pointing toward the wall at node 3 and the $x$ axis.",
    },
    "check": [
        chk("k = AE/L (N/m)", "500e-6*207e9/0.5", 207e6, 1.0),
        chk("u2 (m)", "-12000/(500e-6*207e9/0.5)", -5.7971e-5, 1e-9),
        chk("u3 (m)", "2*(-12000)/(500e-6*207e9/0.5)", -1.15942e-4, 1e-9),
        chk("stress element 1 (MPa)", "207e9*(-12000/(500e-6*207e9/0.5))/0.5/1e6", -24.0, 0.001),
        chk("stress element 2 (MPa)", "207e9*((-12000/(500e-6*207e9/0.5))*(2-1))/0.5/1e6", -24.0, 0.001),
        chk("P/A (MPa)", "-12000/500e-6/1e6", -24.0, 0.001),
    ],
}

# ---------------------------------------------------------------- 25-2c
e_25_2c = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "m26-2", "note": "Newest end-sem appearance (carries the full solution). Same stepped-bar assembly as m26-2 (MST-I, sir's solution) with different data."},
    "solution": {
        "asks": "Two-element stepped bar fixed at node 1 with a tensile load $P=200$ kN at node 3. Assemble, apply $u_1=0$, solve for $u_2,u_3$, then find the stress in each element and the support reaction.",
        "terms": [
            {"t": "Stepped bar", "d": "Bar whose cross-section or material changes; each segment is one element."},
            {"t": "Reaction", "d": "Force the support exerts; found from the first row of $[K]\\{u\\}=\\{F\\}$ after solving."},
        ],
        "given": ["Element 1 (aluminium): $L_1=300$ mm, $A_1=2400\\ \\mathrm{mm^2}$, $E_1=70\\times10^9\\ \\mathrm{N/m^2}=70\\,000\\ \\mathrm{N/mm^2}$",
                  "Element 2 (steel): $L_2=300$ mm, $A_2=600\\ \\mathrm{mm^2}$, $E_2=200\\times10^9\\ \\mathrm{N/m^2}=200\\,000\\ \\mathrm{N/mm^2}$",
                  "$P=200$ kN at node 3 in $+x$; node 1 fixed"],
        "find": ["(i) nodal displacements", "(ii) stress in each material", "(iii) reaction at the support"],
        "formulas": [
            {"name": "Element stiffness", "latex": r"$$k_e=\frac{A_eE_e}{L_e}$$", "where": "$A_e$ = area (mm^2); $E_e$ = modulus (N/mm^2); $L_e$ = length (mm); $k_e$ in N/mm"},
            {"name": "Stress", "latex": r"$$\sigma_e=E_e\frac{u_{j}-u_{i}}{L_e}$$", "where": "$u_i,u_j$ = nodal displacements of the element (mm); $\\sigma_e$ in N/mm^2 = MPa"},
        ],
        "why": "Each segment is a spring $A E/L$; the two springs are in series and the global matrix couples them at node 2. After fixing node 1, the load on node 3 is carried by both, and the first row of the system returns the wall reaction.",
        "steps": [
            {"say": "Units: work in N and mm. $70\\times10^9$ N/m$^2$ = 70 000 N/mm$^2$. Nodes 1,2,3; element 1 = (1,2), element 2 = (2,3).",
             "latex": r"$$k_1=\frac{2400\times70000}{300}=5.6\times10^{5}\ \mathrm{N/mm},\qquad k_2=\frac{600\times200000}{300}=4.0\times10^{5}\ \mathrm{N/mm}$$"},
            {"say": "Assemble.",
             "latex": r"$$\begin{bmatrix}k_1&-k_1&0\\-k_1&k_1+k_2&-k_2\\0&-k_2&k_2\end{bmatrix}\begin{Bmatrix}u_1\\u_2\\u_3\end{Bmatrix}=\begin{Bmatrix}R_1\\0\\P\end{Bmatrix},\quad 10^{5}\begin{bmatrix}5.6&-5.6&0\\-5.6&9.6&-4\\0&-4&4\end{bmatrix}$$"},
            {"say": "Apply $u_1=0$; reduced equations:",
             "latex": r"$$10^{5}\begin{bmatrix}9.6&-4\\-4&4\end{bmatrix}\begin{Bmatrix}u_2\\u_3\end{Bmatrix}=\begin{Bmatrix}0\\200000\end{Bmatrix}$$"},
            {"say": "Solve. Row 1: $9.6u_2=4u_3$. Adding the rows (series springs): $k_1u_2=P$.",
             "latex": r"$$u_2=\frac{P}{k_1}=\frac{200000}{5.6\times10^{5}}=0.3571\ \mathrm{mm},\qquad u_3=u_2+\frac{P}{k_2}=0.3571+0.5=0.8571\ \mathrm{mm}$$"},
            {"say": "Stresses (both tensile).",
             "latex": r"$$\sigma_1=70000\frac{0.3571-0}{300}=83.33\ \mathrm{MPa},\qquad \sigma_2=200000\frac{0.8571-0.3571}{300}=333.33\ \mathrm{MPa}$$"},
            {"say": "Reaction from row 1 of the global system. Equals $-P$ (wall pulls back).",
             "latex": r"$$R_1=k_1(u_1-u_2)=-5.6\times10^{5}\times0.3571=-200\,000\ \mathrm{N}=-200\ \mathrm{kN}$$"},
            {"say": "Check by statics: $P/A_1=200000/2400=83.33$ MPa and $P/A_2=200000/600=333.33$ MPa.",
             "latex": r"$$\sigma_1=\frac{P}{A_1}=83.33\ \mathrm{MPa},\qquad \sigma_2=\frac{P}{A_2}=333.33\ \mathrm{MPa}$$"},
        ],
        "answer": "(i) $u_1=0$, $u_2=0.3571$ mm, $u_3=0.8571$ mm; (ii) $\\sigma_{Al}=83.33$ MPa, $\\sigma_{steel}=333.33$ MPa (both tensile); (iii) $R_1=-200$ kN (200 kN acting toward $-x$, opposite to $P$).",
        "checklist": ["Consistent units (N, mm)", "$k_1$ and $k_2$ correct", "Global matrix assembled", "Reduced system solved, $u_2$ and $u_3$", "Stress in each element", "Reaction with direction; statics check"],
        "assumptions": ["Only one support exists (node 1, left); the reaction asked ('supports') is that one.", "$E$ values given in N/m$^2$ are converted to N/mm$^2$.", "$x$ positive to the right, load $P$ tensile."],
        "explain": ["The steel half is thinner so it carries a stress four times higher, 333 vs 83 MPa, even though the force is the same.",
                    "The mid-node moves by $P/k_1$ because the whole force passes through the aluminium spring first.",
                    "Reaction equals the applied load because the bar is in equilibrium; this is the checking step."],
        "examTip": "Convert units first and keep N, mm throughout. Slip: using E in N/m$^2$ with A in mm$^2$, which makes $k$ wrong by $10^6$.",
        "figureHint": "Sketch the stepped bar: wall at node 1, aluminium element 1 (thick), steel element 2 (thin), node 3 with $P$ pointing right; label $u_1=0,u_2,u_3$.",
    },
    "check": [
        chk("k1 (N/mm)", "2400*70000/300", 560000.0, 1.0),
        chk("k2 (N/mm)", "600*200000/300", 400000.0, 1.0),
        chk("u2 (mm)", "200000/(2400*70000/300)", 0.357143, 1e-5),
        chk("u3 (mm)", "200000/(2400*70000/300)+200000/(600*200000/300)", 0.857143, 1e-5),
        chk("stress Al (MPa)", "70000*(200000/(2400*70000/300))/300", 83.3333, 1e-3),
        chk("stress steel (MPa)", "200000*(200000/(600*200000/300))/300", 333.3333, 1e-3),
        chk("R1 (kN)", "-(2400*70000/300)*(200000/(2400*70000/300))/1000", -200.0, 1e-6),
    ],
}

# ---------------------------------------------------------------- m26-2
e_m26_2 = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-2c", "note": "Same stepped-bar FEM method as 25-2c, but here the end displacement is given and the force is the unknown. Sir's own MST-I solution is followed."},
    "solution": {
        "asks": "Aluminium (800 mm, 60x60) fixed on the left, steel (600 mm, 30x30) to its right, compressive $P$ at the free end, total shortening 0.3 mm. Do (a) numbering and connectivity, (c) element and global stiffness, then (b) and (d) solve for $u_2$, the force $P$ and the wall reaction, as in sir's solution.",
        "terms": [
            {"t": "Connectivity", "d": "Table of which two global nodes belong to each element."},
            {"t": "Prescribed displacement", "d": "Here the tip displacement $u_3=-0.3$ mm is given; $P$ is then found from the third equation."},
        ],
        "given": ["Aluminium: $L=800$ mm, $A=60\\times60=3600\\ \\mathrm{mm^2}$", "Steel: $L=600$ mm, $A=30\\times30=900\\ \\mathrm{mm^2}$",
                  "$E_{al}=70\\ \\mathrm{GPa}=70\\times10^3\\ \\mathrm{N/mm^2}$, $E_{st}=200\\ \\mathrm{GPa}=200\\times10^3\\ \\mathrm{N/mm^2}$ (assumed, not printed)",
                  "Total decrease in length $0.3$ mm: $u_1=0$, $u_3=-0.3$ mm"],
        "find": ["(a) node/element numbering and connectivity", "(b) value of $P$", "(c) element and global stiffness matrices", "(d) nodal displacements and reaction at the fixed node"],
        "formulas": [
            {"name": "Element stiffness", "latex": r"$$k_e=\frac{A_eE_e}{L_e}$$", "where": "$A_e$ = area (mm^2); $E_e$ = modulus (N/mm^2); $L_e$ = length (mm); $k_e$ in N/mm"},
            {"name": "Global system", "latex": r"$$[K]\{u\}=\{F\}$$", "where": "$[K]$ = assembled stiffness (N/mm); $\\{u\\}$ = nodal displacements (mm); $\\{F\\}$ = nodal forces (N) including the reaction"},
        ],
        "why": "The bar is two springs in series. The structure shortens by 0.3 mm in total, which fixes the tip displacement; the equation at the free node then gives the force that causes that shortening, and the first equation gives the wall reaction.",
        "steps": [
            {"say": "(a) Numbering: 3 nodes, 2 elements; node 1 at the wall. Connectivity:",
             "latex": r"$$\text{Element 1 (Al): nodes }(1,2),\ L=800,\ A=3600;\qquad \text{Element 2 (steel): nodes }(2,3),\ L=600,\ A=900$$"},
            {"say": "Boundary conditions: $u_1=0$ (wall); total contraction gives $u_3=-0.3$ mm. Assumed $E_{al}=70$ GPa and $E_{st}=200$ GPa.",
             "latex": r"$$u_1=0,\qquad u_3=-0.3\ \mathrm{mm}$$"},
            {"say": "(c) Element stiffness values.",
             "latex": r"$$k_1=\frac{3600\times70\times10^{3}}{800}=315\times10^{3}\ \mathrm{N/mm},\qquad k_2=\frac{900\times200\times10^{3}}{600}=300\times10^{3}\ \mathrm{N/mm}$$"},
            {"say": "Element matrices, with their DOFs.",
             "latex": r"$$K^{(1)}=10^{3}\begin{bmatrix}315&-315\\-315&315\end{bmatrix}_{(u_1,u_2)},\qquad K^{(2)}=10^{3}\begin{bmatrix}300&-300\\-300&300\end{bmatrix}_{(u_2,u_3)}$$"},
            {"say": "Assembled global matrix (overlap at node 2: $315+300=615$).",
             "latex": r"$$[K]=10^{3}\begin{bmatrix}315&-315&0\\-315&615&-300\\0&-300&300\end{bmatrix}\ \mathrm{N/mm}$$"},
            {"say": "(b),(d) Equilibrium equations; the compressive force is $-P$ at node 3, $R_1$ at node 1.",
             "latex": r"$$10^{3}\begin{bmatrix}315&-315&0\\-315&615&-300\\0&-300&300\end{bmatrix}\begin{Bmatrix}u_1\\u_2\\u_3\end{Bmatrix}=\begin{Bmatrix}R_1\\0\\-P\end{Bmatrix}$$"},
            {"say": "Row 2 (no external load at node 2) gives $u_2$.",
             "latex": r"$$-315(0)+615u_2-300(-0.3)=0\ \Rightarrow\ u_2=-\frac{90}{615}=-0.1463\ \mathrm{mm}$$"},
            {"say": "Row 3 gives the force. With exact $u_2$: $P=46.10$ kN (sir rounds $u_2$ to $-0.1463$ and writes 46.11 kN).",
             "latex": r"$$10^{3}[-300u_2+300u_3]=-P\ \Rightarrow\ 10^{3}[43.90-90]=-P\ \Rightarrow\ P=46.10\ \mathrm{kN}$$"},
            {"say": "Row 1 gives the reaction at the fixed node.",
             "latex": r"$$R_1=10^{3}[315(0)-315(-0.1463)]=+46.10\ \mathrm{kN}\ \ (\text{towards }+x)$$"},
            {"say": "Check (extra): stresses from $F/A$, element force $=k\\,\\Delta u$.",
             "latex": r"$$\sigma_{al}=\frac{315\times10^{3}(-0.1463)}{3600}=-12.80\ \mathrm{MPa},\qquad \sigma_{st}=\frac{300\times10^{3}(-0.3+0.1463)}{900}=-51.22\ \mathrm{MPa}$$"},
        ],
        "answer": "$u_1=0$, $u_2=-0.1463$ mm, $u_3=-0.3$ mm; applied force $P=46.10$ kN (sir's rounded value 46.11 kN); reaction at the fixed node $R_1=+46.10$ kN; $[K]=10^3\\begin{bmatrix}315&-315&0\\\\-315&615&-300\\\\0&-300&300\\end{bmatrix}$ N/mm.",
        "checklist": ["(a) Table of elements, nodes, lengths, areas", "(c) $k_1=315\\times10^3$, $k_2=300\\times10^3$ N/mm with matrices", "Global $[K]$ assembled", "Boundary conditions $u_1=0$, $u_3=-0.3$ mm used", "$u_2$ from row 2, $P$ from row 3, $R_1$ from row 1", "Units and sign of reaction"],
        "assumptions": ["E is not printed in the question: assumed $E_{steel}=200$ GPa and $E_{al}=70$ GPa (standard values, same as sir's solution).", "Total 0.3 mm shortening is the tip displacement relative to the fixed wall: $u_3=-0.3$ mm.", "$x$ positive to the right (away from the wall); compressive $P$ acts as $-P$."],
        "explain": ["Because the displacement of the tip is given, the problem runs backwards: first find the middle node, then the force that must have caused it.",
                    "The aluminium is thicker so it is stiffer in area but longer; both are of similar stiffness (315 and 300 MN/m), hence $u_2$ is roughly half of 0.3 mm.",
                    "The reaction equals $P$; that is the equilibrium check."],
        "examTip": "Follow the order (a), (c), then (b)/(d). Write units N/mm throughout and state the assumed E. Slip: assuming P is known and solving for the displacement, or using wrong signs for the compressive load.",
        "figureHint": "Redraw Fig. 3 with node 1 at the wall, node 2 at the junction, node 3 at the right end with the compressive $P$ arrow pointing left; mark elements (1) Al 800 and (2) steel 600.",
    },
    "check": [
        chk("k1 (N/mm)", "3600*70e3/800", 315000.0, 1e-6),
        chk("k2 (N/mm)", "900*200e3/600", 300000.0, 1e-6),
        chk("K22 = k1+k2", "3600*70e3/800+900*200e3/600", 615000.0, 1e-6),
        chk("u2 (mm)", "-300000*0.3/(3600*70e3/800+900*200e3/600)", -0.146341, 1e-6),
        chk("P (kN)", "-(-300000*(-300000*0.3/615000)+300000*(-0.3))/1000", 46.0976, 1e-3),
        chk("R1 (kN)", "-315000*(-300000*0.3/615000)/1000", 46.0976, 1e-3),
        chk("steel stress (MPa)", "300000*(-0.3-(-300000*0.3/615000))/900", -51.2195, 1e-3),
        chk("Al stress (MPa)", "315000*(-300000*0.3/615000)/3600", -12.8049, 1e-3),
    ],
}

# ---------------------------------------------------------------- a1-22
e_a1_22 = {
    "topic": "u2-t2", "kind": "numerical",
    "repeat": {"type": "concept", "of": "23-2b", "note": "Same hanging bar under self-weight as 23-2b (Rayleigh-Ritz); here solved by FEM with 3 bar elements."},
    "solution": {
        "asks": "Hanging steel rod, 3 equal bar elements, self-weight. Build $[K]$, the consistent nodal weight loads, apply the fixed top, solve for the nodal displacements, the elongation and the stress in each element.",
        "terms": [
            {"t": "Self-weight (body force)", "d": "Distributed axial load $c=\\rho A g$ (N/m) along the rod."},
            {"t": "Consistent nodal load", "d": "Half of each element's weight goes to each of its two nodes."},
        ],
        "given": ["$\\rho=7886\\ \\mathrm{kg/m^3}$", "$E=210\\ \\mathrm{GPa}$", "$L=4$ m, $d=10$ mm", "$g=9.81\\ \\mathrm{m/s^2}$", "3 equal elements: $h=L/3=1.3333$ m"],
        "find": ["Global stiffness matrix", "Nodal displacements", "Deformation (elongation) of the rod", "Stress in each element"],
        "formulas": [
            {"name": "Element stiffness", "latex": r"$$k=\frac{AE}{h}$$", "where": "$A=\\pi d^2/4$ (m^2); $E$ (Pa); $h$ = element length (m); $k$ in N/m"},
            {"name": "Self-weight nodal load", "latex": r"$$\mathbf{f}_e=\frac{\rho A g h}{2}\begin{Bmatrix}1\\1\end{Bmatrix}$$", "where": "$\\rho$ = density (kg/m^3); $g$ = 9.81 m/s^2; $A$ (m^2); $h$ (m); $\\mathbf{f}_e$ in N"},
            {"name": "Element stress", "latex": r"$$\sigma_e=E\frac{u_{e+1}-u_e}{h}$$", "where": "$u$ = nodal displacements (m); $E$ (Pa); $h$ (m)"},
        ],
        "why": "The weight is a distributed load, so it is converted into work-equivalent nodal forces: each element hands half its weight to each node. Node 1 is at the fixed top, $x$ measured downward, so the weight is positive. Nodal values are exact for this load in 1-D; the stress is constant per element.",
        "steps": [
            {"say": "Data: area, element length, stiffness, weight of one element.",
             "latex": r"$$A=\frac{\pi}{4}(0.01)^2=7.854\times10^{-5}\ \mathrm{m^2},\quad k=\frac{AE}{h}=\frac{7.854\times10^{-5}\times210\times10^{9}}{1.3333}=1.2370\times10^{7}\ \mathrm{N/m}$$"},
            {"say": "Weight of one element $w=\\rho A g h$.",
             "latex": r"$$w=7886\times7.854\times10^{-5}\times9.81\times1.3333=8.1013\ \mathrm{N},\qquad W_{total}=3w=24.304\ \mathrm{N}$$"},
            {"say": "Nodes 1 (fixed top) to 4 (free bottom), $x$ downward. Global stiffness matrix:",
             "latex": r"$$[K]=k\begin{bmatrix}1&-1&0&0\\-1&2&-1&0\\0&-1&2&-1\\0&0&-1&1\end{bmatrix},\qquad k=1.2370\times10^{7}\ \mathrm{N/m}$$"},
            {"say": "Nodal loads: end nodes get $w/2$, interior nodes get $w$ (halves of two elements).",
             "latex": r"$$\{F\}=\begin{Bmatrix}R_1+4.0506\\8.1013\\8.1013\\4.0506\end{Bmatrix}\ \mathrm{N}$$"},
            {"say": "Apply $u_1=0$; reduced system (rows/cols 2 to 4):",
             "latex": r"$$k\begin{bmatrix}2&-1&0\\-1&2&-1\\0&-1&1\end{bmatrix}\begin{Bmatrix}u_2\\u_3\\u_4\end{Bmatrix}=w\begin{Bmatrix}1\\1\\0.5\end{Bmatrix}$$"},
            {"say": "Solve (in units of $w/k=6.549\\times10^{-7}$ m).",
             "latex": r"$$u_2=2.5\frac wk=1.637\times10^{-6},\quad u_3=4.0\frac wk=2.620\times10^{-6},\quad u_4=4.5\frac wk=2.947\times10^{-6}\ \mathrm{m}$$"},
            {"say": "Deformation of the rod = displacement of the free end. It matches the exact $\\rho gL^2/(2E)$.",
             "latex": r"$$\delta=u_4=2.947\times10^{-6}\ \mathrm{m}=2.947\times10^{-3}\ \mathrm{mm},\qquad \frac{\rho gL^2}{2E}=\frac{7886\times9.81\times16}{2\times210\times10^{9}}=2.947\times10^{-6}\ \mathrm{m}$$"},
            {"say": "Element stresses (tension).",
             "latex": r"$$\sigma_1=E\frac{u_2-0}{h}=0.2579\ \mathrm{MPa},\quad \sigma_2=E\frac{u_3-u_2}{h}=0.1547\ \mathrm{MPa},\quad \sigma_3=E\frac{u_4-u_3}{h}=0.0516\ \mathrm{MPa}$$"},
            {"say": "Reaction from row 1; it carries the total weight (upward).",
             "latex": r"$$R_1=-k\,u_2-4.0506=-24.304\ \mathrm{N}$$"},
        ],
        "answer": "$u_2=1.637\\times10^{-6}$ m, $u_3=2.620\\times10^{-6}$ m, $u_4=2.947\\times10^{-6}$ m; elongation of the rod $2.947\\times10^{-3}$ mm; stresses $\\sigma_1=0.2579$, $\\sigma_2=0.1547$, $\\sigma_3=0.0516$ MPa (tension); support reaction 24.30 N upward (= total weight).",
        "checklist": ["$A$, $h$, $k$ computed", "Global $[K]$ for 3 elements", "Nodal loads $w/2, w, w, w/2$", "Reduced system solved", "Free-end deformation and cross-check with $\\rho gL^2/2E$", "Stress in each element; reaction = total weight"],
        "assumptions": ["Exactly 3 equal elements (the minimum asked, 'at least three').", "$x$ measured downward from the fixed top node, so weight is positive; stress positive = tension.", "Self-weight is the only load; element stress is the constant value $E\\,\\Delta u/h$ (equals the exact stress at the element mid-point)."],
        "explain": ["The rod is stretched by its own weight, with the largest stress at the top, since the top section carries everything below it.",
                    "Each element's weight is split in half to its two nodes; so the bottom node gets only half an element's weight and the top reaction carries all 24.3 N.",
                    "FEM stress is one constant value per element: 0.258 MPa is the true stress at the middle of the top element, $\\rho g (L-x)$ with $x=2/3$ m."],
        "examTip": "Compute $A$ in m$^2$, $k$, $w$, then write the 4x4 $[K]$ and the load vector before anything else. Slip: giving the end nodes the full element weight, or loading the fixed node into the reduced system.",
        "figureHint": "Draw the vertical rod, top fixed, three elements, nodes 1 to 4 downward, with the nodal weights $w/2, w, w, w/2$ as arrows pointing down.",
    },
    "check": [
        chk("A (m^2)", "pi/4*0.01**2", 7.853982e-5, 1e-10),
        chk("k (N/m)", "210e9*(pi/4*0.01**2)/(4/3)", 1.2370021e7, 1.0),
        chk("w element weight (N)", "7886*(pi/4*0.01**2)*9.81*(4/3)", 8.10129, 1e-4),
        chk("u2 (m)", "2.5*7886*9.81*(4/3)**2/210e9", 1.63728e-6, 1e-10),
        chk("u3 (m)", "4.0*7886*9.81*(4/3)**2/210e9", 2.61965e-6, 1e-10),
        chk("u4 (m)", "4.5*7886*9.81*(4/3)**2/210e9", 2.94711e-6, 1e-10),
        chk("exact tip rho g L^2/2E (m)", "7886*9.81*4**2/(2*210e9)", 2.94711e-6, 1e-10),
        chk("stress 1 (Pa)", "7886*9.81*(4/3)*2.5", 257872.2, 0.5),
        chk("stress 2 (Pa)", "7886*9.81*(4/3)*1.5", 154723.3, 0.5),
        chk("stress 3 (Pa)", "7886*9.81*(4/3)*0.5", 51574.4, 0.5),
        chk("reaction = total weight (N)", "7886*(pi/4*0.01**2)*9.81*4", 24.3039, 1e-3),
    ],
}

# ---------------------------------------------------------------- a1-23
e_a1_23 = {
    "topic": "u2-t3", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "1-D heat-conduction FEM on a composite wall; same assembly as a spring or bar problem with $k_e=kA/L$ playing the role of stiffness."},
    "solution": {
        "asks": "Two elements (one per segment), assemble the conduction matrix, impose $T_1=300$ and $T_3=100$, solve for the middle temperature, then find the heat flow in each element.",
        "terms": [
            {"t": "Conductance $kA/L$", "d": "Heat flow per degree of temperature difference across an element (W/K); the analogue of spring stiffness."},
            {"t": "Heat flow rate", "d": "$Q=\\dfrac{kA}{L}(T_i-T_j)$ in W, from hot to cold node."},
        ],
        "given": ["$L_1=0.4$ m, $L_2=0.6$ m", "$k_1=60$, $k_2=20\\ \\mathrm{W/m\\,K}$", "$A=0.01\\ \\mathrm{m^2}$", "$T(0)=300\\,^\\circ$C, $T(L)=100\\,^\\circ$C"],
        "find": ["Discretisation (2 elements)", "Nodal temperatures", "Heat flow rate in each element"],
        "formulas": [
            {"name": "Element conduction matrix", "latex": r"$$\mathbf{k}_e=\frac{k_eA}{L_e}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$$", "where": "$k_e$ = conductivity (W/m K); $A$ = area (m^2); $L_e$ = length (m); $\\mathbf{k}_e$ in W/K"},
            {"name": "Heat flow in an element", "latex": r"$$Q_e=\frac{k_eA}{L_e}(T_i-T_j)$$", "where": "$T_i,T_j$ = nodal temperatures (C) of the element, flow from $i$ to $j$; $Q_e$ in W"},
        ],
        "why": "Steady conduction through a bar has the same equation as an elastic bar: $-kA\\,T'=Q$ is constant, so the temperature plays the role of displacement and heat flow plays the role of force. Each segment is therefore a thermal 'spring' of conductance $kA/L$.",
        "steps": [
            {"say": "Discretise: nodes 1, 2, 3 at $x=0,\\ 0.4,\\ 1.0$ m; element 1 = (1,2) with $k_1$, $L_1$; element 2 = (2,3) with $k_2$, $L_2$.",
             "latex": r"$$\text{Element 1: }\frac{k_1A}{L_1}=\frac{60\times0.01}{0.4}=1.5\ \mathrm{W/K},\qquad \text{Element 2: }\frac{k_2A}{L_2}=\frac{20\times0.01}{0.6}=0.3333\ \mathrm{W/K}$$"},
            {"say": "Assemble the global system, $Q_1,Q_3$ unknown heat at the end nodes, no heat input at node 2.",
             "latex": r"$$\begin{bmatrix}1.5&-1.5&0\\-1.5&1.8333&-0.3333\\0&-0.3333&0.3333\end{bmatrix}\begin{Bmatrix}T_1\\T_2\\T_3\end{Bmatrix}=\begin{Bmatrix}Q_1\\0\\Q_3\end{Bmatrix}$$"},
            {"say": "Apply $T_1=300$, $T_3=100$ and use row 2.",
             "latex": r"$$-1.5(300)+1.8333\,T_2-0.3333(100)=0\ \Rightarrow\ T_2=\frac{450+33.333}{1.8333}=263.64\,^\circ\mathrm{C}$$"},
            {"say": "Heat flow in each element.",
             "latex": r"$$Q_1=1.5(300-263.64)=54.55\ \mathrm{W},\qquad Q_2=0.3333(263.64-100)=54.55\ \mathrm{W}$$"},
            {"say": "Check: series resistances, $Q=\\Delta T/\\sum(L/kA)=200/(0.6667+3)=54.55$ W. Heat flows from the hot end (300 C) to the cold end.",
             "latex": r"$$Q=\frac{300-100}{\frac{0.4}{60\times0.01}+\frac{0.6}{20\times0.01}}=\frac{200}{0.6667+3.0}=54.55\ \mathrm{W}$$"},
        ],
        "answer": "$T_1=300\\,^\\circ$C, $T_2=263.64\\,^\\circ$C, $T_3=100\\,^\\circ$C; heat flow $Q=54.55$ W in element 1 and in element 2 (equal, as it must be in steady state).",
        "checklist": ["2 elements, node numbering, conductances computed", "Global matrix assembled", "Boundary temperatures applied", "$T_2$ solved", "Heat flow in each element, equal values", "Check by series thermal resistance"],
        "assumptions": ["Steady state, 1-D conduction, no internal heat generation and no convection/losses.", "Linear 2-node elements, one per segment (so the 2 element nodal solution is exact)."],
        "explain": ["Heat flow through two layers in a row is the same in both, like force in two springs in a row.",
                    "The middle node sits close to the hot end because element 1 conducts well (large $k_1$, short), so little temperature is lost across it.",
                    "The FEM answer equals the resistance-network answer; use the second as a check."],
        "examTip": "Write the two conductances first, then the 3x3 system, then one row for $T_2$. Slip: using $L$ total instead of each element length, or forgetting that the two heat flows must be equal.",
        "figureHint": "Draw the composite bar with nodes 1, 2, 3, labels $k_1,L_1$ and $k_2,L_2$, and the end temperatures 300 C and 100 C.",
    },
    "check": [
        chk("conductance 1 (W/K)", "60*0.01/0.4", 1.5, 1e-9),
        chk("conductance 2 (W/K)", "20*0.01/0.6", 0.333333, 1e-6),
        chk("T2 (C)", "(60*0.01/0.4*300+20*0.01/0.6*100)/(60*0.01/0.4+20*0.01/0.6)", 263.6364, 1e-3),
        chk("Q element 1 (W)", "60*0.01/0.4*(300-(60*0.01/0.4*300+20*0.01/0.6*100)/(60*0.01/0.4+20*0.01/0.6))", 54.5455, 1e-3),
        chk("Q element 2 (W)", "20*0.01/0.6*((60*0.01/0.4*300+20*0.01/0.6*100)/(60*0.01/0.4+20*0.01/0.6)-100)", 54.5455, 1e-3),
        chk("series check Q (W)", "200/(0.4/(60*0.01)+0.6/(20*0.01))", 54.5455, 1e-3),
    ],
}

# ---------------------------------------------------------------- a1-24
e_a1_24 = {
    "topic": "u2-t3", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "Torsion analogue of the bar element: $GJ/L$ is stiffness, twist $\\varphi$ is displacement, torque is force; uniform torque gives consistent nodal torques like the self-weight load."},
    "solution": {
        "asks": "Shaft fixed at both ends under uniform distributed torque. Use 4 equal torsion elements, build $[K]$, the equivalent nodal torques, impose $\\varphi_1=\\varphi_5=0$, solve for the nodal twists and then find the torque in each element.",
        "terms": [
            {"t": "Torsion element", "d": "Same as a bar element with $GJ/L$ for stiffness, twist angle $\\varphi$ for displacement, torque for force."},
            {"t": "Consistent nodal torque", "d": "Distributed torque $T_0$ per unit length shared as $T_0 L_e/2$ to each node of the element."},
        ],
        "given": ["$L=2.0$ m, $GJ=4.0\\times10^{4}\\ \\mathrm{N\\,m^2}$ (printed 4.0x104)", "$T_0=500\\ \\mathrm{N\\,m/m}$ uniform", "Fixed at both ends: $\\varphi_1=\\varphi_5=0$", "4 equal elements: $L_e=0.5$ m"],
        "find": ["Discretisation", "Nodal twists", "Torque in each element"],
        "formulas": [
            {"name": "Torsion element matrix", "latex": r"$$\mathbf{k}=\frac{GJ}{L_e}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$$", "where": "$G$ = shear modulus (Pa); $J$ = polar moment (m^4); $L_e$ = element length (m); $\\mathbf{k}$ in N m/rad"},
            {"name": "Nodal torque from uniform $T_0$", "latex": r"$$\mathbf{f}=\frac{T_0L_e}{2}\begin{Bmatrix}1\\1\end{Bmatrix}$$", "where": "$T_0$ = torque per unit length (N m/m); $L_e$ (m); $\\mathbf{f}$ in N m"},
            {"name": "Element torque", "latex": r"$$T_e=\frac{GJ}{L_e}(\varphi_{e+1}-\varphi_e)$$", "where": "$\\varphi$ = nodal twist (rad); $GJ$ (N m^2); $L_e$ (m)"},
        ],
        "why": "The governing equation $GJ\\,\\varphi''+T_0=0$ is the same as a bar under distributed axial load. So the bar element machinery applies with $GJ$ in place of $EA$, twist in place of displacement.",
        "steps": [
            {"say": "Discretise into 4 elements, 5 nodes at $x=0,0.5,1.0,1.5,2.0$ m.",
             "latex": r"$$k=\frac{GJ}{L_e}=\frac{4\times10^{4}}{0.5}=8\times10^{4}\ \mathrm{N\,m/rad}$$"},
            {"say": "Equivalent nodal torques: end nodes get $T_0L_e/2=125$, interior nodes get $T_0L_e=250$ N m.",
             "latex": r"$$\{F\}=\{R_1+125,\ 250,\ 250,\ 250,\ R_5+125\}^T\ \mathrm{N\,m}$$"},
            {"say": "Global matrix, then apply $\\varphi_1=\\varphi_5=0$ (reduced $3\\times3$ system for $\\varphi_2,\\varphi_3,\\varphi_4$).",
             "latex": r"$$8\times10^{4}\begin{bmatrix}2&-1&0\\-1&2&-1\\0&-1&2\end{bmatrix}\begin{Bmatrix}\varphi_2\\\varphi_3\\\varphi_4\end{Bmatrix}=\begin{Bmatrix}250\\250\\250\end{Bmatrix}$$"},
            {"say": "Solve (symmetry gives $\\varphi_2=\\varphi_4$).",
             "latex": r"$$\varphi_2=\varphi_4=4.6875\times10^{-3}\ \mathrm{rad},\qquad \varphi_3=6.25\times10^{-3}\ \mathrm{rad}$$"},
            {"say": "Torque in each element (positive = twist increasing along $x$).",
             "latex": r"$$T_1=8\times10^{4}(4.6875\times10^{-3})=375,\ \ T_2=8\times10^{4}(1.5625\times10^{-3})=125,\ \ T_3=-125,\ \ T_4=-375\ \mathrm{N\,m}$$"},
            {"say": "Reactions from rows 1 and 5 (each end carries half of the total applied $1000$ N m).",
             "latex": r"$$R_1=-k\varphi_2-125=-500\ \mathrm{N\,m},\qquad R_5=-k\varphi_4-125=-500\ \mathrm{N\,m}$$"},
            {"say": "Check with the exact solution $\\varphi(x)=\\dfrac{T_0x(L-x)}{2GJ}$: at $x=0.5$ and $1.0$ m.",
             "latex": r"$$\varphi(0.5)=\frac{500(0.5)(1.5)}{2(4\times10^{4})}=4.6875\times10^{-3},\qquad \varphi(1.0)=6.25\times10^{-3}$$"},
        ],
        "answer": "$\\varphi_1=0$, $\\varphi_2=4.6875\\times10^{-3}$, $\\varphi_3=6.25\\times10^{-3}$, $\\varphi_4=4.6875\\times10^{-3}$, $\\varphi_5=0$ rad; element torques $375,\\ 125,\\ -125,\\ -375$ N m; end reactions $-500$ N m each (magnitude 500 N m, opposing the applied torque).",
        "checklist": ["4 elements, $k=GJ/L_e$", "Equivalent nodal torques 125/250/250/250/125", "Boundary conditions applied, reduced system", "Nodal twists", "Element torques $GJ\\,\\Delta\\varphi/L_e$", "Reactions and check with the exact twist"],
        "assumptions": ["$GJ$ is printed as 4.0x104; taken as $4.0\\times10^{4}$ N m$^2$.", "Uniform $T_0$ per unit length over the whole shaft, linear torsion elements.", "Sign: torque positive when twist increases with $x$; both end reactions oppose the applied torque."],
        "explain": ["It is the self-weight bar problem again: twist replaces displacement, so twist is largest in the middle between the two fixed ends.",
                    "Each element passes the torque difference of the load it carries; element 1 carries 375, falling to 0 at the centre, then reversing.",
                    "FEM nodal twists equal the exact parabola at the nodes (a property of 1-D problems with this load); the torque inside an element is constant."],
        "examTip": "Give the stiffness $GJ/L_e=8\\times10^4$ and the 125/250 nodal-torque pattern first. Slip: giving the end nodes 250 instead of 125.",
        "figureHint": "Draw the shaft fixed at both ends, 5 nodes with 4 elements of 0.5 m, the uniform torque $T_0$ along it and the nodal torques 125-250-250-250-125.",
    },
    "check": [
        chk("k = GJ/Le (N m/rad)", "4e4/0.5", 80000.0, 1e-6),
        chk("phi2 (rad)", "500*0.5*(2-0.5)/(2*4e4)", 4.6875e-3, 1e-9),
        chk("phi3 (rad)", "500*1.0*(2-1.0)/(2*4e4)", 6.25e-3, 1e-9),
        chk("T1 (N m)", "4e4/0.5*(500*0.5*(2-0.5)/(2*4e4))", 375.0, 1e-6),
        chk("T2 (N m)", "4e4/0.5*(500*1.0*(2-1.0)/(2*4e4)-500*0.5*(2-0.5)/(2*4e4))", 125.0, 1e-6),
        chk("reaction R1 (N m)", "-4e4/0.5*(500*0.5*(2-0.5)/(2*4e4))-500*0.5/2", -500.0, 1e-6),
    ],
}

data = {
    "23-2a": e_23_2a,
    "23-2c": shape_entry("23-2c"),
    "25-2a": shape_entry("25-2a"),
    "25-2b": e_25_2b,
    "25-2c": e_25_2c,
    "m26-2": e_m26_2,
    "a1-18": shape_entry("a1-18"),
    "a1-20": e_a1_20,
    "a1-22": e_a1_22,
    "a1-23": e_a1_23,
    "a1-24": e_a1_24,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print("wrote", os.path.normpath(OUT), len(data), "entries")
