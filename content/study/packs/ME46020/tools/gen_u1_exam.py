import json, math, os
from sympy import symbols, integrate, diff, solve, Rational, cos, pi, expand, simplify, N, Function, dsolve

OUT = r"C:/Users/Atishay Jain/Desktop/codes masti/masti/cnc/college/auto/packs/ME46020/units/u1/pyq-solutions.json"

# ---------------- sympy verification of every closed form used in the text ----------------
x = symbols('x')
A, B = symbols('A B')
# 23-1a
y = 200 + A*x + B*x**2
R = diff(y, x) - 50*(1 + cos(x)) + y/20
eqs = [expand(integrate(expand(R*w), (x, 0, 2*pi))) for w in (x, x**2)]
s = solve(eqs, [A, B])
a1_23, a2_23 = float(N(s[A], 15)), float(N(s[B], 15))
assert abs(a1_23 + 16.9657282771) < 1e-6 and abs(a2_23 - 6.4625722787) < 1e-6
c = [[float(N(e.coeff(t), 15)) for t in (A, B)] + [float(N(-e.subs({A: 0, B: 0}), 15))] for e in eqs]
# closed forms in text
pyc = math.pi
assert abs(c[0][0] - (2*pyc**2 + 2*pyc**3/15)) < 1e-9
assert abs(c[0][1] - (16*pyc**3/3 + pyc**4/5)) < 1e-9
assert abs(c[0][2] - 80*pyc**2) < 1e-9
assert abs(c[1][0] - (8*pyc**3/3 + pyc**4/5)) < 1e-9
assert abs(c[1][1] - (8*pyc**4 + 0.32*pyc**5)) < 1e-9
assert abs(c[1][2] - (320*pyc**3/3 + 200*pyc)) < 1e-9
Y = Function('Y')
ex = dsolve(Y(x).diff(x) + Y(x)/20 - 50*(1 + cos(x)), ics={Y(0): 200}).rhs
yap = lambda v: 200 + a1_23*v + a2_23*v*v
yex = lambda v: float(N(ex.subs(x, v), 15))
print('23-1a', a1_23, a2_23, yap(pyc), yex(pyc), yap(2*pyc), yex(2*pyc))

# 25-1a
cc = symbols('cc')
assert solve((diff(cc*x*(1-x), x, 2) - 10*x**2 - 5).subs(x, Rational(1, 2)), cc) == [Rational(-15, 4)]
# 25-1b
a = symbols('a')
w = 2*x - x**2
yb = a*w
assert solve(integrate(expand((diff(yb, x, 2) + yb - 1)*w), (x, 0, 1)), a) == [Rational(-5, 6)]
assert integrate((2 - 2*x)**2, (x, 0, 1)) == Rational(4, 3)
assert integrate(expand(w*w), (x, 0, 1)) == Rational(8, 15)
assert integrate(w, (x, 0, 1)) == Rational(2, 3)
# 23-3b
L_, E_, I_, W_ = symbols('L E I W')
p, q = symbols('p q')
v = p*x**2 + q*x**3
Pi_ = Rational(1, 2)*E_*I_*integrate(diff(v, x, 2)**2, (x, 0, L_)) - W_*v.subs(x, L_)
sol = solve([diff(Pi_, p), diff(Pi_, q)], [p, q], dict=True)[0]
assert simplify(sol[p] - W_*L_/(2*E_*I_)) == 0 and simplify(sol[q] + W_/(6*E_*I_)) == 0
assert simplify(Pi_.subs(sol) + W_**2*L_**3/(6*E_*I_)) == 0
# 23-2b / m26-1or
rg = symbols('rg')
u = p*x + q*x**2
Pu = Rational(1, 2)*E_*integrate(diff(u, x)**2, (x, 0, L_)) - rg*integrate(u, (x, 0, L_))
sol2 = solve([diff(Pu, p), diff(Pu, q)], [p, q], dict=True)[0]
assert simplify(sol2[p] - rg*L_/E_) == 0 and simplify(sol2[q] + rg/(2*E_)) == 0
assert simplify(Pu.subs(sol2) + rg**2*L_**3/(6*E_)) == 0
# m26-1or Galerkin
c1 = symbols('c1')
ug = c1*(x - x**2/(2*L_))
Rg = E_*diff(ug, x, 2) + rg
assert solve(integrate(expand(diff(ug, c1)*Rg), (x, 0, L_)), c1) == [L_*rg/E_]
assert integrate(x - x**2/(2*L_), (x, 0, L_)) == L_**2/3
# m26-1
u1, u2, u4 = symbols('u1 u2 u4')
Pm = Rational(1, 2)*(3000*u2**2 + 1000*(u1 - u2)**2 + 1500*(u4 - u2)**2 + 2000*u4**2) - 10*u1 - 20*u4
sm = solve([diff(Pm, t) for t in (u1, u2, u4)], [u1, u2, u4])
assert sm[u1] == Rational(2, 135) and sm[u2] == Rational(13, 2700) and sm[u4] == Rational(7, 900)
print('verified')


def E_entry(topic, kind, repeat, sol, check=None):
    d = {"topic": topic, "kind": kind, "repeat": repeat, "solution": sol}
    if check is not None:
        d["check"] = check
    return d


def T(t, d):
    return {"t": t, "d": d}


def F(name, latex, where):
    return {"name": name, "latex": latex, "where": where}


def S(say, latex=None, **kw):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    d.update(kw)
    return d


def C(name, py, expect, tol):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


data = {}

# =====================================================================================
# 23-1a  Galerkin, two parameters
# =====================================================================================
n11 = c[0]
n12 = c[1]
data["23-1a"] = E_entry("u1-t2", "numerical",
    {"type": "none", "of": None, "note": "Galerkin on a first-order ODE with an initial condition; a1-11 part 2 is a simpler first-order Galerkin"},
    {
     "asks": "Solve the first-order ODE approximately with a two-parameter trial function, using Galerkin's method (weights = the trial-function shape terms). Result: the two constants and the approximate y(x).",
     "terms": [
        T("Trial function", "An assumed function with unknown constants that already satisfies the boundary/initial condition."),
        T("Residual R(x)", "What is left when the trial function is put into the ODE: $R = y' + 0.05y - 50(1+\\cos x)$. Exact solution would make $R=0$ everywhere."),
        T("Galerkin weight", "Weight functions are the same functions that multiply the unknowns in the trial function: $W_i = \\partial y/\\partial a_i$."),
     ],
     "given": ["$\\dfrac{dy}{dx}=50(1+\\cos x)-0.05\\,y$", "$0\\le x\\le 2\\pi$", "$y(0)=200$"],
     "find": ["two-parameter Galerkin solution $\\hat y(x)$, i.e. $a_1,a_2$"],
     "formulas": [
        F("Galerkin condition", r"$$\int_0^{2\pi} W_i\,R\,dx=0,\quad W_i=\frac{\partial \hat y}{\partial a_i}\quad (i=1,2)$$", "$W_i$ = weight function; $R(x)$ = residual; $a_i$ = trial-function constants; the range of integration is the whole domain $0$ to $2\\pi$."),
        F("Integrals used", r"$$\int_0^{2\pi}x\cos x\,dx=0,\quad \int_0^{2\pi}x^2\cos x\,dx=4\pi$$", "by parts; the integrals of $x^n$ are $(2\\pi)^{n+1}/(n+1)$."),
     ],
     "why": "A polynomial with unknown constants cannot satisfy the ODE at every point, so we ask that the error R is orthogonal to each trial shape, which gives exactly as many equations as unknowns. Choosing the trial shapes themselves as weights is Galerkin's method.",
     "steps": [
        S("Choose a polynomial that satisfies the initial condition (assumption: two parameters means two polynomial terms).", r"$$\hat y=200+a_1x+a_2x^2,\qquad \hat y(0)=200\ \checkmark$$"),
        S("Weights from the trial function.", r"$$W_1=\frac{\partial\hat y}{\partial a_1}=x,\qquad W_2=\frac{\partial\hat y}{\partial a_2}=x^2$$"),
        S("Residual: put $\\hat y'=a_1+2a_2x$ into the ODE.", r"$$R=a_1+2a_2x+0.05(200+a_1x+a_2x^2)-50-50\cos x=-40+a_1(1+0.05x)+a_2(2x+0.05x^2)-50\cos x$$"),
        S("Galerkin equation 1, weight $x$ (the $x\\cos x$ integral is zero).", r"$$\int_0^{2\pi}xR\,dx=0\ \Rightarrow\ \left(2\pi^2+\tfrac{2\pi^3}{15}\right)a_1+\left(\tfrac{16\pi^3}{3}+\tfrac{\pi^4}{5}\right)a_2=80\pi^2$$"),
        S("Galerkin equation 2, weight $x^2$ (the $x^2\\cos x$ integral is $4\\pi$).", r"$$\int_0^{2\pi}x^2R\,dx=0\ \Rightarrow\ \left(\tfrac{8\pi^3}{3}+\tfrac{\pi^4}{5}\right)a_1+\left(8\pi^4+0.32\pi^5\right)a_2=\tfrac{320\pi^3}{3}+200\pi$$"),
        S("Numerical form of the two equations.", rf"$$\begin{{bmatrix}}{n11[0]:.3f}&{n11[1]:.3f}\\{n12[0]:.3f}&{n12[1]:.3f}\end{{bmatrix}}\begin{{Bmatrix}}a_1\\a_2\end{{Bmatrix}}=\begin{{Bmatrix}}{n11[2]:.3f}\\{n12[2]:.3f}\end{{Bmatrix}}$$"),
        S("Solve the 2x2 system.", rf"$$a_1={a1_23:.4f},\qquad a_2={a2_23:.4f}$$"),
        S("Approximate solution.", rf"$$\hat y(x)=200-{abs(a1_23):.3f}\,x+{a2_23:.3f}\,x^2$$"),
        S("Sample values for comparison with the exact solution $y=1000+\\frac{1000\\cos x+20000\\sin x}{401}-\\frac{321800}{401}e^{-x/20}$.", rf"$$\hat y(\pi)={yap(pyc):.1f}\ (\text{{exact }}{yex(pyc):.1f}),\quad \hat y(2\pi)={yap(2*pyc):.1f}\ (\text{{exact }}{yex(2*pyc):.1f})$$"),
     ],
     "answer": f"$a_1={a1_23:.4f}$, $a_2={a2_23:.4f}$; $\\hat y(x)=200-{abs(a1_23):.3f}x+{a2_23:.3f}x^2$. (A quadratic is a crude fit over $0$ to $2\\pi$: $\\hat y(\\pi)={yap(pyc):.1f}$ against exact ${yex(pyc):.1f}$.)",
     "checklist": ["trial function satisfying $y(0)=200$", "weights $W_1=x$, $W_2=x^2$ stated", "residual written correctly", "both integrals set to zero over $0$ to $2\\pi$", "2x2 system solved, $a_1$ and $a_2$ with values", "final $\\hat y(x)$ written"],
     "assumptions": ["The paper does not name the trial function. 'Two parameters' is taken as $\\hat y=200+a_1x+a_2x^2$ (polynomial, satisfies $y(0)=200$).", "The two-term quadratic is a poor approximation over the long interval (exact solution oscillates); a different two-parameter basis would give different constants.", "Exact solution quoted only for comparison; it is not required in the answer."],
     "explain": ["The trial function is a guess with two free knobs. The ODE cannot be satisfied everywhere, so we measure the leftover error R.", "Galerkin says: make the error have zero average when weighted by each guess shape. Two knobs, two equations.", "All the work is integrals of simple powers of x plus two cosine integrals done by parts, then one 2x2 solve."],
     "examTip": "State your trial function and that it satisfies y(0)=200 first. The only slip is the cosine integrals: the integral of x cos x over a full period is 0 and of x^2 cos x is 4*pi. Write the matrix equation before solving.",
     "figureHint": "Optional: sketch the exact curve against the quadratic over 0 to 2*pi to show the approximation error."
    },
    [
     C("eq1 coef a1", "2*pi**2+2*pi**3/15", round(n11[0], 6), 1e-4),
     C("eq1 coef a2", "16*pi**3/3+pi**4/5", round(n11[1], 6), 1e-4),
     C("eq1 rhs", "80*pi**2", round(n11[2], 6), 1e-3),
     C("eq2 coef a1", "8*pi**3/3+pi**4/5", round(n12[0], 6), 1e-4),
     C("eq2 coef a2", "8*pi**4+0.32*pi**5", round(n12[1], 6), 1e-3),
     C("eq2 rhs", "320*pi**3/3+200*pi", round(n12[2], 6), 1e-3),
     C("a1 by Cramer", "((80*pi**2)*(8*pi**4+0.32*pi**5)-(16*pi**3/3+pi**4/5)*(320*pi**3/3+200*pi))/((2*pi**2+2*pi**3/15)*(8*pi**4+0.32*pi**5)-(16*pi**3/3+pi**4/5)*(8*pi**3/3+pi**4/5))", round(a1_23, 6), 1e-4),
     C("a2 by Cramer", "((2*pi**2+2*pi**3/15)*(320*pi**3/3+200*pi)-(8*pi**3/3+pi**4/5)*(80*pi**2))/((2*pi**2+2*pi**3/15)*(8*pi**4+0.32*pi**5)-(16*pi**3/3+pi**4/5)*(8*pi**3/3+pi**4/5))", round(a2_23, 6), 1e-4),
     C("y(pi) approx", "200-16.9657282771*pi+6.46257227875*pi**2", round(yap(pyc), 4), 1e-3),
    ])

# =====================================================================================
# 23-1b  theory
# =====================================================================================
data["23-1b"] = E_entry("u1-t2", "theory",
    {"type": "concept", "of": "25-1c", "note": "weak form appears again in 25-1c; weighted residual again in 25-1a, 25-1b, 23-1a, m26-1or"},
    {
     "asks": "Explain the weighted residual technique and the weak form, and show both on one example differential equation.",
     "terms": [
        T("Residual", "The error left when an approximate (trial) solution is put into the differential equation."),
        T("Weight function", "A function that multiplies the residual before it is integrated; the choice of weight names the method."),
        T("Strong form", "The differential equation itself plus boundary conditions; needs $2$nd derivative of $y$ here."),
        T("Weak form", "The weighted-residual integral after integration by parts; derivatives are shared between $y$ and the weight, so only first derivatives are needed."),
        T("Essential / natural BC", "Essential: value of $y$ prescribed (weight is zero there). Natural: derivative (flux) condition, appears in the boundary term of the weak form."),
     ],
     "formulas": [
        F("Residual", r"$$R(x)=\mathcal D(\hat y)-f$$", "$\\mathcal D$ = differential operator; $\\hat y$ = trial solution; $f$ = right-hand side"),
        F("Weighted residual statement", r"$$\int_0^L W_i(x)\,R(x)\,dx=0,\quad i=1,\dots,n$$", "$W_i$ = weight function; $n$ = number of unknown constants; $L$ = length of domain"),
        F("Choices of weight", r"$$\text{collocation: }W_i=\delta(x-x_i);\ \text{subdomain: }W_i=1\text{ on }\Omega_i;\ \text{least squares: }W_i=\frac{\partial R}{\partial a_i};\ \text{Galerkin: }W_i=\frac{\partial\hat y}{\partial a_i}$$", "$x_i$ = collocation point; $\\Omega_i$ = i-th subdomain; $a_i$ = unknown constants"),
     ],
     "why": "An exact solution has zero residual at every point. An approximate one cannot, so instead of forcing R = 0 pointwise we force a weighted average of R to be zero, once for each unknown. The weak form then moves one derivative onto the weight by integration by parts, which lowers the smoothness needed (linear elements become usable), makes the equations symmetric, and brings the natural boundary conditions in automatically.",
     "steps": [
        S("Step 1, trial function. Choose $\\hat y=\\sum a_i\\phi_i(x)$ that satisfies the essential (value) conditions.", r"$$\hat y=\sum_{i=1}^{n}a_i\phi_i(x)$$"),
        S("Step 2, residual. Substitute into the ODE.", r"$$R(x)=\mathcal D(\hat y)-f\ne0$$"),
        S("Step 3, force a weighted integral of R to zero, one equation per unknown.", r"$$\int_0^L W_iR\,dx=0$$"),
        S("Step 4, name of the method comes from $W_i$: point collocation (R=0 at chosen points), subdomain (average of R zero over pieces), least squares (minimise $\\int R^2dx$), Galerkin ($W_i=\\phi_i$, the trial shapes)."),
        S("Step 5, weak form. Take the example $y''+y=1$, $0<x<1$, $y(0)=0$, $y'(1)=0$. Weighted residual with a weight $w$ that vanishes where $y$ is prescribed ($w(0)=0$):", r"$$\int_0^1 w\,(y''+y-1)\,dx=0$$"),
        S("Integrate $\int w y''dx$ by parts to move one derivative to $w$; the boundary term vanishes because $w(0)=0$ and $y'(1)=0$ (natural BC).", r"$$\int_0^1 w y''dx=[\,w y'\,]_0^1-\int_0^1 w'y'dx=0-\int_0^1 w'y'dx$$"),
        S("Weak form: only first derivatives of $y$ and $w$ appear.", r"$$\int_0^1\left(w'y'-wy\right)dx=-\int_0^1 w\,dx$$"),
        S("Use it: $\\hat y=a(2x-x^2)$, $w=2x-x^2$ (Galerkin). Then $\\int w'y'=\\tfrac43a$, $\\int wy=\\tfrac8{15}a$, $\\int w=\\tfrac23$.", r"$$\tfrac43a-\tfrac8{15}a=-\tfrac23\ \Rightarrow\ \tfrac{12}{15}a=-\tfrac23\ \Rightarrow\ a=-\tfrac56$$"),
        S("So $\\hat y=-\\tfrac56(2x-x^2)$; this equals what the strong-form Galerkin gives (see 25-1b), but needed no second derivative.", r"$$\hat y(1)=-0.8333\ \ (\text{exact }1-\sec 1=-0.8508)$$"),
     ],
     "answer": "Weighted residual: force $\\int W_iR\\,dx=0$ for as many weights as unknowns (collocation, subdomain, least squares, Galerkin). Weak form: integrate by parts to get $\\int(w'y'-wy)dx=-\\int w\\,dx$ with natural BC in the boundary term. Example gives $\\hat y=-\\tfrac56(2x-x^2)$.",
     "checklist": ["residual defined", "$\\int WR\\,dx=0$ with number of weights = number of unknowns", "the four weight choices named", "weak form obtained by integration by parts", "essential vs natural BC role", "worked example with a number"],
     "assumptions": ["Example chosen by me: $y''+y=1$ with $y(0)=0$, $y'(1)=0$ (same data as 25-1b); any simple ODE is acceptable."],
     "explain": ["Weighted residual: you cannot make the error zero everywhere, so you make its weighted average zero, once per unknown.", "Weak form: integrate by parts so the derivative load is shared by y and the weight. Easier trial functions, symmetric matrix, natural boundary conditions for free.", "Galerkin is the weighted residual method where the weights are the trial shapes; on weak form it gives the finite element equations."],
     "examTip": "Write the 4 weight choices and the integration by parts line; these two earn most marks. Slip: forgetting the boundary term, or not saying why $w=0$ at an essential BC.",
     "figureHint": "Sketch the exact y and the trial y(x) on 0 to 1 with the residual R(x) below it."
    })

# =====================================================================================
# 23-1c  springs
# =====================================================================================
data["23-1c"] = E_entry("u1-t4", "numerical",
    {"type": "concept", "of": "m26-1", "note": "same spring-chain method as m26-1 (different data) and a1-21; here direct stiffness assembly, there minimum potential energy"},
    {
     "asks": "Assemble the global stiffness matrix of three springs in series (4 nodes), apply the fixed ends at nodes 1 and 4, solve for $u_2,u_3$, then find the wall reactions.",
     "terms": [
        T("Spring element matrix", "$\\begin{bmatrix}k&-k\\\\-k&k\\end{bmatrix}$ relating the two nodal forces to the two nodal displacements."),
        T("Assembly", "Adding each element matrix into the rows/columns of the global matrix that match its node numbers."),
        T("Reaction", "Force at a fixed node, found from the full equations after $u$ is known: $R=K_{\\text{row}}\\,u-F$."),
     ],
     "given": ["$k_1=100$ N/m (nodes 1-2)", "$k_2=200$ N/m (nodes 2-3)", "$k_3=100$ N/m (nodes 3-4)", "$P=500$ N at node 3 in $+x$", "$u_1=u_4=0$"],
     "find": ["global $[K]$", "$u_2,u_3$", "reactions $R_1,R_4$"],
     "formulas": [
        F("Spring element", r"$$[k^e]=\begin{bmatrix}k&-k\\-k&k\end{bmatrix}$$", "$k$ = spring stiffness (N/m)"),
        F("System equation", r"$$[K]\{u\}=\{F\}$$", "$[K]$ = global stiffness (N/m); $u$ = nodal displacement (m); $F$ = nodal force (N)"),
     ],
     "why": "Each spring pulls its two end nodes with force $k\\times$(relative stretch). Writing equilibrium at every node and collecting terms gives the global matrix; fixed nodes have $u=0$ so their rows and columns are dropped to solve, and then restored to get the reactions.",
     "steps": [
        S("Element matrices (node pairs 1-2, 2-3, 3-4) are added into a 4x4 matrix.", r"$$[K]=\begin{bmatrix}100&-100&0&0\\-100&300&-200&0\\0&-200&300&-100\\0&0&-100&100\end{bmatrix}\ \mathrm{N/m}$$"),
        S("Equation $[K]\\{u\\}=\\{F\\}$ with unknown reactions $R_1,R_4$.", r"$$\begin{Bmatrix}R_1\\0\\500\\R_4\end{Bmatrix}=[K]\begin{Bmatrix}0\\u_2\\u_3\\0\end{Bmatrix}$$"),
        S("Delete rows/columns 1 and 4 (since $u_1=u_4=0$).", r"$$\begin{bmatrix}300&-200\\-200&300\end{bmatrix}\begin{Bmatrix}u_2\\u_3\end{Bmatrix}=\begin{Bmatrix}0\\500\end{Bmatrix}$$"),
        S("Solve. Determinant $=300\\cdot300-200\\cdot200=50000$.", r"$$u_2=\frac{200\times500}{50000}=2\ \mathrm m,\qquad u_3=\frac{300\times500}{50000}=3\ \mathrm m$$"),
        S("Reactions from rows 1 and 4.", r"$$R_1=-100u_2=-200\ \mathrm N,\qquad R_4=-100u_3=-300\ \mathrm N$$"),
        S("Check: $R_1+R_4+P=-200-300+500=0$ (equilibrium).", None),
     ],
     "answer": "$[K]$ as above; $u_2=2$ m, $u_3=3$ m; $R_1=-200$ N, $R_4=-300$ N (both act in the $-x$ direction); $R_1+R_4+P=0$.",
     "checklist": ["4x4 global matrix correct", "boundary conditions applied (rows/columns 1 and 4 removed)", "2x2 reduced system", "$u_2=2$, $u_3=3$ with units", "reactions with sign and equilibrium check"],
     "assumptions": ["Solved in the N/m printed in the paper, so $u_2=2$ m and $u_3=3$ m (large for a spring in metres, but that is the data). The textbook version of this same problem uses N/mm, giving $u_2=2$ mm and $u_3=3$ mm with the same reactions.", "Reaction sign: negative means the wall pushes in the $-x$ direction."],
     "explain": ["Three springs in a row: stiff springs move little, soft ones a lot. Node 3 gets the push, node 2 is dragged along.", "Assembly is just adding each spring's 2x2 block where its nodes sit. Fixed nodes make two rows disappear.", "Reactions are the leftover force at the walls: the springs attached to the wall times their stretch. They must add up to $-P$."],
     "examTip": "Draw the 3-spring chain with node numbers, write the 4x4 matrix straight away, strike rows/columns 1 and 4, solve 2x2. Say clearly that units are N/m so displacement is in m.",
     "figureHint": "Draw wall - k1 - node2 - k2 - node3 - k3 - wall with node numbers 1 to 4 and P at node 3."
    },
    [
     C("det reduced", "300*300-200*200", 50000, 1e-6),
     C("u2", "200*500/(300*300-200*200)", 2.0, 1e-9),
     C("u3", "300*500/(300*300-200*200)", 3.0, 1e-9),
     C("R1", "-100*(200*500/(300*300-200*200))", -200.0, 1e-9),
     C("R4", "-100*(300*500/(300*300-200*200))", -300.0, 1e-9),
     C("equilibrium", "-100*2-100*3+500", 0.0, 1e-9),
    ])

# =====================================================================================
# 23-2b  R-R vertical bar self weight
# =====================================================================================
data["23-2b"] = E_entry("u1-t4", "derivation",
    {"type": "concept", "of": "m26-1or", "note": "same bar under self-weight; m26-1or solves it by Galerkin, here Rayleigh-Ritz on the potential energy; both give the exact $u=\\frac{\\rho g}{E}(Lx-\\frac{x^2}{2})$"},
    {
     "asks": "Find the axial deflection of a uniform vertical bar hanging under its own weight, by writing the total potential energy for an assumed polynomial and minimising it.",
     "terms": [
        T("Rayleigh-Ritz", "Assume $u=\\sum a_i\\phi_i$ satisfying the essential BC, write $\\Pi(a_i)$, and set $\\partial\\Pi/\\partial a_i=0$."),
        T("Total potential energy", "$\\Pi=U-W_{ext}$: strain energy minus work of the loads."),
        T("Body force", "Self weight per unit length $=\\rho gA$."),
     ],
     "formulas": [
        F("Potential energy of the bar", r"$$\Pi=\frac12\int_0^L EA\left(\frac{du}{dx}\right)^2dx-\int_0^L\rho gA\,u\,dx$$", "$E$ = modulus (Pa); $A$ = area (m2); $u(x)$ = axial displacement (m); $\\rho$ = density (kg/m3); $g$ = gravity (m/s2); $L$ = length (m); $x$ measured down from the fixed top"),
        F("Stationarity", r"$$\frac{\partial\Pi}{\partial a_i}=0$$", "$a_i$ = unknown constants of the trial function"),
     ],
     "why": "Of all displacement fields that satisfy the support condition, the true one makes the total potential energy a minimum. Restricting to a family with a few constants turns this into ordinary algebra. The weight acts on every element of the bar, so the load term is an integral, not a point load.",
     "steps": [
        S("Set-up: $x$ downward from the fixed top, $u(0)=0$. Trial function with two constants (satisfies $u(0)=0$):", r"$$u=a_1x+a_2x^2,\qquad u'=a_1+2a_2x$$"),
        S("Strain energy.", r"$$U=\frac{EA}{2}\int_0^L(a_1+2a_2x)^2dx=\frac{EA}{2}\left(a_1^2L+2a_1a_2L^2+\frac{4}{3}a_2^2L^3\right)$$"),
        S("Work of the weight.", r"$$W_{ext}=\rho gA\int_0^L(a_1x+a_2x^2)dx=\rho gA\left(\frac{a_1L^2}{2}+\frac{a_2L^3}{3}\right)$$"),
        S("$\\partial\\Pi/\\partial a_1=0$ (divide by $AL$).", r"$$E(a_1+a_2L)=\frac{\rho gL}{2}$$"),
        S("$\\partial\\Pi/\\partial a_2=0$ (divide by $AL^2$).", r"$$E\left(a_1+\frac43a_2L\right)=\frac{\rho gL}{3}$$"),
        S("Subtract: $\\tfrac13EL\\,a_2=-\\tfrac16\\rho gL$, so", r"$$a_2=-\frac{\rho g}{2E},\qquad a_1=\frac{\rho gL}{E}$$"),
        S("Deflection.", r"$$u(x)=\frac{\rho g}{E}\left(Lx-\frac{x^2}{2}\right)$$"),
        S("Consequences: tip deflection and stress.", r"$$u_{max}=u(L)=\frac{\rho gL^2}{2E},\qquad \sigma=E\,u'=\rho g(L-x)$$"),
        S("Remark: a one-term trial $u=a_1x$ gives $a_1=\\rho gL/(2E)$ and $u(L)=\\rho gL^2/(4E)$, half the true value; the quadratic term lets the trial include the exact solution."),
     ],
     "answer": "$u(x)=\\dfrac{\\rho g}{E}\\left(Lx-\\dfrac{x^2}{2}\\right)$, maximum at the free end $u(L)=\\dfrac{\\rho gL^2}{2E}$ (this is the exact solution).",
     "checklist": ["$\\Pi=U-W$ with the distributed weight as an integral", "trial function satisfying $u(0)=0$", "both $\\partial\\Pi/\\partial a_i=0$ equations", "$a_1=\\rho gL/E$, $a_2=-\\rho g/(2E)$", "final $u(x)$ and tip value"],
     "assumptions": ["Paper does not name the trial function; a two-term polynomial $a_1x+a_2x^2$ is used (a one-term linear trial is shown as a remark).", "$x$ is measured downward from the fixed upper end; bar is prismatic, so $A$ cancels."],
     "explain": ["The bar stretches because of its own weight; the top carries the whole weight, the bottom nothing, so the stretch grows fast near the top and slowly near the bottom.", "R-R: guess a curve, compute stored energy minus work of the weight, and choose the constants that make this smallest.", "A straight line guess is too stiff (gets half the answer); adding $x^2$ lets the guess bend like the real shape, so it becomes exact."],
     "examTip": "Write the energy expression first, then differentiate. Common slip: using the weight as a point load $\\rho gAL$ at the tip instead of the distributed load $\\rho gA\\,dx$.",
     "figureHint": "Sketch the vertical bar fixed at top, x downward, length L, distributed weight arrows, and u(x) growing towards the free end."
    })

# =====================================================================================
# 23-3b  R-R cantilever
# =====================================================================================
data["23-3b"] = E_entry("u1-t4", "derivation",
    {"type": "none", "of": None, "note": "Rayleigh-Ritz on a beam; first beam appearance in unit 1"},
    {
     "asks": "Using Rayleigh-Ritz, find the deflection of a cantilever of length $L$ with end load $W$: write the total potential energy for an assumed deflection and minimise it.",
     "terms": [
        T("Essential BC (cantilever)", "$v(0)=0$ and $v'(0)=0$ at the fixed end; the trial function must satisfy them."),
        T("Bending strain energy", "$U=\\frac12\\int EI\\,(v'')^2dx$."),
     ],
     "formulas": [
        F("Potential energy of a beam", r"$$\Pi=\frac12\int_0^L EI\left(\frac{d^2v}{dx^2}\right)^2dx-W\,v(L)$$", "$E$ = modulus (Pa); $I$ = second moment of area (m4); $v(x)$ = deflection (m); $W$ = end load (N); $L$ = length (m); $x$ from the fixed end"),
     ],
     "why": "The true deflection minimises the energy stored in bending minus the work done by the load. We choose a polynomial that already satisfies the fixed-end conditions, with enough freedom to be able to represent the real shape.",
     "steps": [
        S("Trial function with $v(0)=v'(0)=0$.", r"$$v=a_1x^2+a_2x^3,\qquad v''=2a_1+6a_2x$$"),
        S("Strain energy.", r"$$U=\frac{EI}{2}\int_0^L(2a_1+6a_2x)^2dx=\frac{EI}{2}\left(4a_1^2L+12a_1a_2L^2+12a_2^2L^3\right)$$"),
        S("Work of the load, with $v(L)=a_1L^2+a_2L^3$.", r"$$\Pi=U-W(a_1L^2+a_2L^3)$$"),
        S("$\\partial\\Pi/\\partial a_1=0$.", r"$$EI(4a_1L+6a_2L^2)=WL^2\ \Rightarrow\ 4a_1+6a_2L=\frac{WL}{EI}$$"),
        S("$\\partial\\Pi/\\partial a_2=0$.", r"$$EI(6a_1L^2+12a_2L^3)=WL^3\ \Rightarrow\ 6a_1+12a_2L=\frac{WL}{EI}$$"),
        S("Solve the pair.", r"$$a_2=-\frac{W}{6EI},\qquad a_1=\frac{WL}{2EI}$$"),
        S("Deflection.", r"$$v(x)=\frac{W}{6EI}\left(3Lx^2-x^3\right)=\frac{Wx^2}{6EI}(3L-x)$$"),
        S("Tip deflection and minimum energy.", r"$$v(L)=\frac{WL^3}{3EI},\qquad \Pi_{min}=-\frac{W^2L^3}{6EI}$$"),
        S("Remark: a one-term trial $v=a_1x^2$ gives $a_1=WL/(4EI)$ and $v(L)=WL^3/(4EI)$, 25 percent low; the cubic term gives the exact (strength-of-materials) result."),
     ],
     "answer": "$v(x)=\\dfrac{Wx^2}{6EI}(3L-x)$, tip deflection $v(L)=\\dfrac{WL^3}{3EI}$ (exact).",
     "checklist": ["$\\Pi=U-W v(L)$ written", "trial function satisfying both fixed-end conditions", "both stationarity equations", "$a_1=WL/(2EI)$, $a_2=-W/(6EI)$", "final $v(x)$ and tip deflection"],
     "assumptions": ["Trial function is not given; $v=a_1x^2+a_2x^3$ is chosen (satisfies $v(0)=v'(0)=0$). Beam is prismatic with constant $EI$, shear deformation ignored (Euler-Bernoulli)."],
     "explain": ["Bending stores energy in the curvature; the load does work on the tip. The beam settles where energy minus work is smallest.", "Because the trial includes both $x^2$ and $x^3$, it can reproduce the exact cubic shape, so the answer is exact.", "A one-term guess gives $WL^3/4EI$, which is stiffer than reality: R-R always overestimates stiffness (underestimates deflection)."],
     "examTip": "Say first that the trial function satisfies v(0)=0 and v'(0)=0. Slip: using $(v')^2$ instead of $(v'')^2$ in the energy.",
     "figureHint": "Cantilever fixed at x=0, length L, load W down at the free end, dashed deflection curve."
    })

# =====================================================================================
# 25-1a  point collocation
# =====================================================================================
data["25-1a"] = E_entry("u1-t2", "numerical",
    {"type": "none", "of": None, "note": "point collocation; a1-10 is a related collocation question with different ODE"},
    {
     "asks": "Find an approximate solution of $y''-10x^2=5$ with $y(0)=y(1)=0$ by point collocation: assume a trial function, form the residual, and make it zero at chosen point(s).",
     "terms": [
        T("Point collocation", "Weight is a Dirac delta, so the residual is forced to zero at as many points as there are unknowns."),
        T("Residual", "$R(x)=\\hat y''-10x^2-5$."),
     ],
     "given": ["$y''-10x^2=5$", "$0<x<1$", "$y(0)=0,\\ y(1)=0$"],
     "find": ["approximate $\\hat y(x)$"],
     "formulas": [
        F("Collocation condition", r"$$R(x_i)=0,\quad i=1,\dots,n$$", "$x_i$ = collocation points; $n$ = number of unknown constants"),
     ],
     "why": "The trial function has one constant, so one equation suffices: the residual is made exactly zero at one point, chosen at the middle of the domain.",
     "steps": [
        S("Trial function satisfying both BC, one parameter.", r"$$\hat y=c\,x(1-x),\qquad \hat y''=-2c$$"),
        S("Residual.", r"$$R(x)=-2c-10x^2-5$$"),
        S("Collocate at the midpoint $x=\\tfrac12$.", r"$$R(\tfrac12)=-2c-\tfrac{10}{4}-5=0\ \Rightarrow\ c=-\frac{15}{4}=-3.75$$"),
        S("Approximate solution.", r"$$\hat y(x)=-3.75\,x(1-x)=3.75x^2-3.75x$$"),
        S("Comparison: exact solution $y=\\tfrac56x^4+\\tfrac52x^2-\\tfrac{10}{3}x$; at $x=0.5$, $\\hat y=-0.9375$ and exact $=-0.9896$.", None),
     ],
     "answer": "$\\hat y(x)=-3.75\\,x(1-x)$ (one-parameter, collocated at $x=1/2$).",
     "checklist": ["trial function satisfying $y(0)=y(1)=0$", "residual formed", "collocation point stated", "$c=-3.75$", "final $\\hat y$"],
     "assumptions": ["Trial function $cx(1-x)$ and the collocation point $x=1/2$ are my choices (not given). Another point (e.g. $x=1/3$) gives a different $c$, so state the point used."],
     "explain": ["A parabola through both ends has one free height $c$. We pick $c$ so the differential equation is exactly true at the middle.", "It will not be exact elsewhere because the true solution is a quartic.", "Compare with the exact: the guess is within about 5 percent at the middle."],
     "examTip": "Write trial function with BC check, then R, then substitute your collocation point. Slip: forgetting that $\\hat y''=-2c$ has a negative sign.",
     "figureHint": "Optional: plot exact and approximate curves on 0 to 1 (both negative, minimum near x=0.5)."
    },
    [
     C("c", "-(10*0.25+5)/2", -3.75, 1e-9),
     C("yhat(0.5)", "-3.75*0.5*0.5", -0.9375, 1e-9),
     C("exact(0.5)", "5/6*0.5**4+5/2*0.5**2-10/3*0.5", -0.989583, 1e-5),
    ])

# =====================================================================================
# 25-1b  Galerkin quadratic
# =====================================================================================
data["25-1b"] = E_entry("u1-t2", "numerical",
    {"type": "none", "of": None, "note": "Galerkin with a quadratic trial function and a natural (derivative) BC; same data reused as the example in 23-1b"},
    {
     "asks": "Solve $y''+y=1$ on $0<x<1$ with $y(0)=0$ and $y'(1)=0$ by Galerkin using a quadratic trial function.",
     "terms": [
        T("Quadratic approximation", "$\\hat y=a_1x+a_2x^2$ (no constant term, since $y(0)=0$)."),
        T("Galerkin weight", "Weight $=\\partial\\hat y/\\partial a$; after applying the BC the trial has one free constant."),
     ],
     "given": ["$y''+y=1$", "$0<x<1$", "$y(0)=0,\\ y'(1)=0$"],
     "find": ["$\\hat y(x)$"],
     "formulas": [F("Galerkin condition", r"$$\int_0^1 W\,R\,dx=0,\quad W=\frac{\partial\hat y}{\partial a}$$", "$W$ = weight; $R=\\hat y''+\\hat y-1$ = residual")],
     "why": "Two conditions on a quadratic remove both unknowns down to one: $y(0)=0$ kills the constant, $y'(1)=0$ ties $a_1$ to $a_2$. Galerkin then fixes the last constant.",
     "steps": [
        S("Quadratic trial, apply $y(0)=0$.", r"$$\hat y=a_1x+a_2x^2$$"),
        S("Apply $y'(1)=a_1+2a_2=0$, so $a_1=-2a_2$. Put $a=-a_2$:", r"$$\hat y=a\,(2x-x^2),\qquad \hat y''=-2a$$"),
        S("Weight.", r"$$W=\frac{\partial\hat y}{\partial a}=2x-x^2$$"),
        S("Residual.", r"$$R=-2a+a(2x-x^2)-1=a(2x-x^2-2)-1$$"),
        S("Galerkin: $\\int_0^1(2x-x^2)\\,R\\,dx=0$. Use $\\int w=\\tfrac23$, $\\int w^2=\\tfrac8{15}$ with $w=2x-x^2$.", r"$$a\left(\tfrac8{15}-2\cdot\tfrac23\right)-\tfrac23=0\ \Rightarrow\ a\left(-\tfrac{12}{15}\right)=\tfrac23$$"),
        S("Solve.", r"$$a=-\frac56$$"),
        S("Approximate solution.", r"$$\hat y(x)=-\frac56(2x-x^2)=\frac56x^2-\frac53x$$"),
        S("Check against the exact $y=1-\\dfrac{\\cos(1-x)}{\\cos1}$: $\\hat y(1)=-0.8333$ (exact $-0.8508$); $\\hat y(0.5)=-0.6250$ (exact $-0.6242$).", None),
     ],
     "answer": "$\\hat y(x)=-\\tfrac56(2x-x^2)=\\tfrac56x^2-\\tfrac53x$; $\\hat y(1)=-0.833$.",
     "checklist": ["trial function with both BC applied", "weight $W=2x-x^2$", "residual correct", "integral of $WR$ zero over $0$ to $1$", "$a=-5/6$", "final $\\hat y$"],
     "assumptions": ["The trial function is applied as the strong-form Galerkin (second derivative taken directly). Quadratic form $a_1x+a_2x^2$ chosen because $y(0)=0$ removes the constant."],
     "explain": ["The two boundary conditions leave a parabola with only one free height $a$.", "Galerkin chooses $a$ so the leftover error is orthogonal to the parabola shape.", "The result is already within 2 percent at the free end."],
     "examTip": "Apply both BC to the quadratic before doing Galerkin; otherwise you will have two unknowns and need two weights. Slip: the sign of $y''=-2a$.",
     "figureHint": "Optional: plot approximate parabola and exact curve on 0 to 1; both end with zero slope at x=1."
    },
    [
     C("int w squared", "4/3-1+1/5", 8/15, 1e-9),
     C("a", "(2/3)/(8/15-2*(2/3))", -5/6, 1e-9),
     C("yhat(1)", "-5/6", -0.833333, 1e-5),
     C("exact y(1)", "1-1/cos(1)", -0.850816, 1e-5),
     C("yhat(0.5)", "-5/6*(2*0.5-0.25)", -0.625, 1e-9),
     C("exact y(0.5)", "1-cos(0.5)/cos(1)", -0.624244, 1e-5),
    ])

# =====================================================================================
# 25-1c  weak form of heat conduction
# =====================================================================================
data["25-1c"] = E_entry("u1-t3", "derivation",
    {"type": "concept", "of": "a1-20", "note": "same weak-form derivation as the assignment problem a1-20 (there $q=q_0$ constant)"},
    {
     "asks": "Derive the weak form of the 1-D heat conduction equation $kT''+q(x)=0$: multiply by a weight function, integrate, and integrate by parts once.",
     "terms": [
        T("Strong form", "The differential equation with boundary conditions."),
        T("Weak form", "Integral statement that holds for every admissible weight $w$; needs only first derivatives."),
        T("Essential BC", "Prescribed temperature $T$; weight $w=0$ at that point."),
        T("Natural BC", "Prescribed heat flux $k\\,dT/dx$; appears in the boundary term."),
     ],
     "formulas": [
        F("Weak form of 1-D heat conduction", r"$$\int_0^L k\,\frac{dw}{dx}\frac{dT}{dx}\,dx=\int_0^L w\,q\,dx+\Big[w\,k\frac{dT}{dx}\Big]_0^L$$", "$k$ = conductivity (W/m K); $T$ = temperature (K); $w(x)$ = weight function (arbitrary); $q$ = heat source (W/m3); $L$ = length (m); cross-section area taken constant"),
     ],
     "why": "The differential equation is satisfied only on average with a weight. Integrating by parts transfers one derivative from $T$ to $w$, so $T$ and $w$ need only be once-differentiable, the left side is symmetric in $T$ and $w$ (gives a symmetric stiffness matrix), and the boundary term carries the flux condition.",
     "steps": [
        S("Strong form with BC (essential at an end, e.g. $T(0)=T_0$; natural at the other, flux given).", r"$$k\frac{d^2T}{dx^2}+q(x)=0,\quad 0<x<L$$"),
        S("Multiply by an arbitrary weight $w(x)$ and integrate over the domain.", r"$$\int_0^L w\left(k\frac{d^2T}{dx^2}+q\right)dx=0$$"),
        S("Split into two integrals.", r"$$k\int_0^L w\frac{d^2T}{dx^2}dx+\int_0^L wq\,dx=0$$"),
        S("Integrate the first term by parts ($u=w$, $dv=T''dx$).", r"$$k\int_0^L w\,T''dx=k\Big[wT'\Big]_0^L-k\int_0^L w'T'dx$$"),
        S("Substitute back.", r"$$-k\int_0^L\frac{dw}{dx}\frac{dT}{dx}dx+\Big[w\,k\frac{dT}{dx}\Big]_0^L+\int_0^L wq\,dx=0$$"),
        S("Weak form.", r"$$\int_0^L k\frac{dw}{dx}\frac{dT}{dx}dx=\int_0^L wq\,dx+\Big[w\,k\frac{dT}{dx}\Big]_0^L$$"),
        S("Boundary terms. With flux $\\bar q=-k\\,dT/dx$: $[w\\,kT']_0^L=-w(L)\\bar q(L)+w(0)\\bar q(0)$. At an essential (temperature) end $w=0$ so the term vanishes; at a natural end it is where the prescribed flux enters.", None),
     ],
     "answer": "$\\displaystyle\\int_0^L k\\,w'\\,T'\\,dx=\\int_0^L w\\,q\\,dx+\\big[w\\,k\\,T'\\big]_0^L$, with $w=0$ where $T$ is prescribed and the flux $k\\,T'$ supplied where it is the boundary condition.",
     "checklist": ["strong form and BC stated", "multiplied by weight $w$ and integrated", "integration by parts shown", "boundary term identified as flux", "essential vs natural BC discussed", "final weak form"],
     "assumptions": ["Constant cross-section area, so area cancels (otherwise $kA$ and $qA$ replace $k$ and $q$). Constant $k$. Domain $0<x<L$ with the BCs not specified in the paper."],
     "explain": ["Strong form: the equation must hold at every point and needs second derivatives of $T$.", "Weak form: only needs it on average against any test function, but with one derivative moved onto $w$.", "The leftover boundary term is the heat flux through the ends, which is how heat-flux boundary conditions get in without extra effort."],
     "examTip": "Write the by-parts line explicitly and say w = 0 where T is prescribed. Slip: sign of the boundary term and dropping k.",
     "figureHint": "Draw a 1-D rod of length L, with heat source q(x) along it and end fluxes/temperatures."
    })

# =====================================================================================
# m26-1  min potential energy springs
# =====================================================================================
data["m26-1"] = E_entry("u1-t4", "numerical",
    {"type": "concept", "of": "23-1c", "note": "same spring-network idea as 23-1c, here by minimum potential energy (sir's method); a1-21 is the 3-cart version"},
    {
     "asks": "Write the total potential energy $\\Pi=U-W$ of the spring network in terms of the free displacements $u_1,u_2,u_4$ (nodes 3 and 5 are fixed), set $\\partial\\Pi/\\partial u_i=0$, and solve the three equations.",
     "terms": [
        T("Principle of minimum potential energy", "Among all displacements satisfying the supports, the real one makes $\\Pi$ a minimum, so $\\partial\\Pi/\\partial u_i=0$."),
        T("Strain energy of a spring", "$\\frac12k(\\Delta u)^2$ where $\\Delta u$ is the stretch."),
     ],
     "given": ["$k_{32}=3000$, $k_{21}=1000$, $k_{24}=1500$, $k_{45}=2000$ kN/m", "$F_1=10$ kN, $F_4=20$ kN (both $+x$)", "$u_3=u_5=0$"],
     "find": ["$u_1,u_2,u_4$"],
     "formulas": [F("Total potential energy", r"$$\Pi=\sum\tfrac12k_e(\Delta u_e)^2-\sum F_iu_i$$", "$k_e$ = spring stiffness (kN/m); $\\Delta u_e$ = relative displacement of its two nodes (m); $F_i$ = nodal load (kN); $u_i$ = nodal displacement (m)")],
     "why": "Springs store energy $\\tfrac12k\\Delta^2$ and the loads lose potential $Fu$. Equilibrium is the point where $\\Pi$ stops changing for small changes of every free displacement, which gives the stiffness equations directly.",
     "steps": [
        S("Strain energy with $u_3=u_5=0$.", r"$$U=\tfrac12(3000)u_2^2+\tfrac12(1000)(u_1-u_2)^2+\tfrac12(1500)(u_4-u_2)^2+\tfrac12(2000)u_4^2$$"),
        S("Work of loads (no load at node 2).", r"$$W=10u_1+0\cdot u_2+20u_4,\qquad \Pi=U-W$$"),
        S("$\\partial\\Pi/\\partial u_1=0$.", r"$$1000(u_1-u_2)-10=0\ \Rightarrow\ 1000u_1-1000u_2=10\quad(1)$$"),
        S("$\\partial\\Pi/\\partial u_2=0$.", r"$$3000u_2-1000(u_1-u_2)-1500(u_4-u_2)=0\ \Rightarrow\ -1000u_1+5500u_2-1500u_4=0\quad(2)$$"),
        S("$\\partial\\Pi/\\partial u_4=0$.", r"$$1500(u_4-u_2)+2000u_4-20=0\ \Rightarrow\ -1500u_2+3500u_4=20\quad(3)$$"),
        S("From (1) and (3).", r"$$u_1=u_2+0.01,\qquad u_4=\tfrac37u_2+\tfrac1{175}$$"),
        S("Put in (2).", r"$$-1000(u_2+0.01)+5500u_2-1500\left(\tfrac37u_2+\tfrac1{175}\right)=0\ \Rightarrow\ \tfrac{27000}{7}u_2=\tfrac{130}{7}$$"),
        S("Displacements (kN and kN/m give metres).", r"$$u_2=\tfrac{13}{2700}\ \mathrm m=4.815\ \mathrm{mm},\quad u_1=\tfrac{2}{135}=14.815\ \mathrm{mm},\quad u_4=\tfrac{7}{900}=7.778\ \mathrm{mm}$$"),
        S("Check: equation (2) residual is zero, and the wall reactions $-3000u_2=-14.44$ kN and $-2000u_4=-15.56$ kN sum to $-30$ kN, balancing $10+20$ kN.", None),
     ],
     "answer": "$u_1=14.815$ mm, $u_2=4.815$ mm, $u_4=7.778$ mm (all in $+x$).",
     "checklist": ["$U$ written with $u_3=u_5=0$ applied", "$W=10u_1+20u_4$", "three equations $\\partial\\Pi/\\partial u_i=0$", "correct elimination", "three displacements with units", "matches the sir-solution values"],
     "assumptions": ["Units: kN and kN/m give displacement in m; converted to mm. Matches sir's printed solution ($u_2=13/2700$ m)."],
     "explain": ["Write the energy stored in each spring and subtract the work of the two loads.", "Setting the slope of the energy to zero in each free direction is the same as force balance at each free node.", "Node 1 only has one spring, so it moves 10 mm more than node 2; node 4 is held back by the wall spring."],
     "examTip": "Follow sir's order: $U$, $W$, $\\Pi$, three derivatives, then solve. Slip: forgetting that spring 2-4 has $(u_4-u_2)$, not $u_4$.",
     "figureHint": "Redraw Figure 1 with node numbers, loads 10 kN at node 1 and 20 kN at node 4, supports at nodes 3 and 5."
    },
    [
     C("eq1", "1000*(2/135)-1000*(13/2700)", 10.0, 1e-9),
     C("eq2", "-1000*(2/135)+5500*(13/2700)-1500*(7/900)", 0.0, 1e-9),
     C("eq3", "-1500*(13/2700)+3500*(7/900)", 20.0, 1e-9),
     C("u1 mm", "2/135*1000", 14.8148, 1e-3),
     C("u2 mm", "13/2700*1000", 4.8148, 1e-3),
     C("u4 mm", "7/900*1000", 7.7778, 1e-3),
     C("reaction sum", "3000*(13/2700)+2000*(7/900)", 30.0, 1e-9),
    ])

# =====================================================================================
# m26-1or  weighted residual, bar self weight
# =====================================================================================
data["m26-1or"] = E_entry("u1-t2", "derivation",
    {"type": "concept", "of": "23-2b", "note": "same bar under self-weight as 23-2b; there Rayleigh-Ritz, here weighted residual (Galerkin); both give the exact $u=\\frac{\\rho g}{E}(Lx-\\frac{x^2}2)$; a1-22 is the FE version"},
    {
     "asks": "Find the displacement $u(x)$ of a vertical bar hanging from its upper end under its own weight, by the weighted residual (Galerkin) method: governing ODE and BC, trial function, residual, weight, solve.",
     "terms": [
        T("Governing equation", "Equilibrium of a slice: $EA\\,u''+\\rho gA=0$."),
        T("Essential BC", "$u(0)=0$ at the fixed top."),
        T("Natural BC", "$u'(L)=0$ at the free bottom (no stress)."),
        T("Galerkin", "Weight function $W=\\partial u/\\partial c$, the trial shape."),
     ],
     "formulas": [
        F("Governing ODE", r"$$E\frac{d^2u}{dx^2}+\rho g=0,\quad 0\le x\le L$$", "$E$ = modulus (Pa); $u$ = axial displacement (m); $\\rho$ = density (kg/m3); $g$ = gravity (m/s2); $x$ measured downward from the fixed end; $A$ cancels"),
        F("Galerkin", r"$$\int_0^L W\,R\,dx=0,\quad W=\frac{\partial u}{\partial c_1}$$", "$R$ = residual; $c_1$ = unknown constant"),
     ],
     "why": "The trial function is chosen to satisfy both boundary conditions, so only the differential equation is left; its residual is weighted by the trial shape and integrated to zero, which fixes the one remaining constant.",
     "steps": [
        S("Governing equation and BC ($x$ downward from the fixed end, body force $b=\\rho g$).", r"$$EA\frac{d^2u}{dx^2}+\rho gA=0\ \Rightarrow\ E\frac{d^2u}{dx^2}+\rho g=0;\qquad u(0)=0,\ \ u'(L)=0$$"),
        S("Trial function $u=c_1x+c_2x^2$ satisfies $u(0)=0$. Natural BC $u'(L)=c_1+2c_2L=0$ gives $c_2=-c_1/(2L)$.", r"$$u(x)=c_1\left(x-\frac{x^2}{2L}\right)$$"),
        S("Residual.", r"$$R=E\,u''+\rho g=\rho g-\frac{Ec_1}{L}$$"),
        S("Galerkin weight.", r"$$W_1=\frac{\partial u}{\partial c_1}=x-\frac{x^2}{2L}$$"),
        S("Weighted residual set to zero.", r"$$\int_0^L\left(x-\frac{x^2}{2L}\right)\left(\rho g-\frac{Ec_1}{L}\right)dx=0$$"),
        S("The bracket $(\\rho g-Ec_1/L)$ does not depend on $x$ and $\\int_0^L(x-\\frac{x^2}{2L})dx=\\frac{L^2}{3}\\ne0$, so the bracket is zero.", r"$$\rho g-\frac{Ec_1}{L}=0\ \Rightarrow\ c_1=\frac{\rho gL}{E}$$"),
        S("Displacement.", r"$$u(x)=\frac{\rho gL}{E}\left(x-\frac{x^2}{2L}\right)=\frac{\rho g}{E}\left(Lx-\frac{x^2}{2}\right)$$"),
        S("Tip value and stress: this is the exact solution.", r"$$u(L)=\frac{\rho gL^2}{2E},\qquad \sigma=E\,u'=\rho g(L-x)$$"),
     ],
     "answer": "$u(x)=\\dfrac{\\rho g}{E}\\left(Lx-\\dfrac{x^2}{2}\\right)$, maximum $u(L)=\\dfrac{\\rho gL^2}{2E}$ at the free end (exact solution).",
     "checklist": ["ODE $Eu''+\\rho g=0$ with BC", "trial function satisfies $u(0)=0$ and natural BC used to link $c_2$ to $c_1$", "residual $R=\\rho g-Ec_1/L$", "weight $=x-x^2/(2L)$", "$c_1=\\rho gL/E$", "final $u(x)$"],
     "assumptions": ["Weighted residual method taken as Galerkin (as in sir's solution). $x$ measured downward from the fixed top; $g$ acts along $+x$; $A$ constant and cancels."],
     "explain": ["The bar's own weight is a load spread along its length; the equation of equilibrium says stiffness times curvature balances that weight.", "We pick a trial shape that already has zero displacement at the top and zero strain at the free end.", "The residual turns out to be a constant, so Galerkin just makes it zero; the trial shape happens to contain the exact answer."],
     "examTip": "Follow sir's six steps: ODE and BC, trial function, residual, Galerkin weight, integral, substitute. Slip: forgetting to use the natural BC to remove $c_2$.",
     "figureHint": "Bar hanging from a fixed support at x=0, x pointing down to x=L, g arrows along the length, and the parabola u(x) growing to the free end."
    })

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print("wrote", len(data))
