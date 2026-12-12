import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units")


def sol(asks, terms, formulas, why, steps, answer, checklist, assumptions, explain, examTip,
        given=None, find=None, figureHint=None):
    d = {"asks": asks, "terms": [{"t": t, "d": x} for t, x in terms]}
    if given is not None:
        d["given"] = given
    if find is not None:
        d["find"] = find
    d["formulas"] = [{"name": n, "latex": l, "where": w} for n, l, w in formulas]
    d["why"] = why
    d["steps"] = [({"say": s, "latex": l} if l else {"say": s}) for s, l in steps]
    d["answer"] = answer
    d["checklist"] = checklist
    d["assumptions"] = assumptions
    d["explain"] = explain
    d["examTip"] = examTip
    if figureHint:
        d["figureHint"] = figureHint
    return d


def ent(topic, kind, rtype, of, note, solution, check=None):
    e = {"topic": topic, "kind": kind, "repeat": {"type": rtype, "of": of, "note": note}, "solution": solution}
    if check is not None:
        e["check"] = check
    return e


def chk(name, py, expect, tol):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


U3, U4, U5 = {}, {}, {}

# =====================================================================================
# UNIT 3
# =====================================================================================

# ---------- 23-3a : SS beam, 2 elements, UDL
U3["23-3a"] = ent("u3-t2", "numerical", "concept", "25-3c",
    "Same method as 25-3c: Hermite beam elements, work-equivalent loads for a UDL, assemble, apply supports, solve.",
    sol(
        asks="Model a simply supported beam under a UDL with two equal Euler-Bernoulli beam elements. Replace the UDL by work-equivalent nodal loads, assemble, apply the supports, solve for the midspan deflection and compare with the elementary beam theory value $5qL^4/384EI$.",
        terms=[("Work-equivalent nodal loads", "Nodal forces and moments that do the same virtual work as the distributed load: $\\{f\\}=\\int [N]^T q\\,dx$."),
               ("Beam DOF", "Each node has a deflection $v$ and a slope $\\theta=dv/dx$, so each element has 4 DOF."),
               ("Hermite element", "Cubic shape functions, so the FE answer for a UDL is exact at the nodes.")],
        given=["Simply supported span $L$, UDL $q$ (downward), constant $EI$", "Two equal elements of length $l=L/2$", "Nodes 1, 2, 3 at $x=0,\\,L/2,\\,L$"],
        find=["Midspan deflection $v_2$ from FE", "Comparison with $5qL^4/(384EI)$"],
        formulas=[
            ("Beam element stiffness", r"$$[k]=\frac{EI}{l^3}\begin{bmatrix}12&6l&-12&6l\\6l&4l^2&-6l&2l^2\\-12&-6l&12&-6l\\6l&2l^2&-6l&4l^2\end{bmatrix}$$", "$E$ = Young's modulus (N/m$^2$); $I$ = second moment of area (m$^4$); $l$ = element length (m); DOF order $(v_i,\\theta_i,v_j,\\theta_j)$"),
            ("Work-equivalent loads for UDL", r"$$\{f\}=\left\{\tfrac{ql}{2},\ \tfrac{ql^2}{12},\ \tfrac{ql}{2},\ -\tfrac{ql^2}{12}\right\}^T$$", "$q$ = load per unit length (N/m), positive downward here; $l$ = element length (m). Moments are positive counterclockwise, forces positive in the $v$ direction taken downward"),
            ("Beam theory", r"$$v_{max}=\frac{5qL^4}{384\,EI}$$", "midspan deflection of a simply supported beam; $L$ = span (m)")],
        why="A UDL cannot be applied at a node, so it is converted into equivalent nodal forces and fixed-end moments using the same shape functions the element uses. After assembly the supports remove rows and columns, and the remaining small system is solved.",
        steps=[
            ("Mesh: 2 elements of $l=L/2$, DOF $(v_1,\\theta_1,v_2,\\theta_2,v_3,\\theta_3)$. Take $v$ and loads positive downward so the deflection comes out positive.", None),
            ("Element load vector (same for both elements).", r"$$\{f\}^{(e)}=\left\{\frac{ql}{2},\ \frac{ql^2}{12},\ \frac{ql}{2},\ -\frac{ql^2}{12}\right\}^T$$"),
            ("Assemble the nodal loads: end moments at node 2 cancel, forces add.", r"$$F_{v2}=ql,\quad M_1=\frac{ql^2}{12},\quad M_3=-\frac{ql^2}{12},\quad M_2=0$$"),
            ("Supports: $v_1=0$, $v_3=0$. Free DOF: $\\theta_1,\\ v_2,\\ \\theta_2,\\ \\theta_3$. By symmetry $\\theta_2=0$ and $\\theta_3=-\\theta_1$, which leaves two unknowns $\\theta_1,v_2$.", None),
            ("Row $\\theta_1$ (element 1 only) and row $v_2$ (elements 1 and 2).", r"$$\frac{EI}{l^3}\left[4l^2\theta_1-6l\,v_2\right]=\frac{ql^2}{12},\qquad \frac{EI}{l^3}\left[-12l\,\theta_1+24\,v_2\right]=ql$$"),
            ("Put $\\theta_1=a\\,ql^3/EI$ and $v_2=b\\,ql^4/EI$: then $4a-6b=\\tfrac1{12}$ and $-12a+24b=1$. Solve.", r"$$b=\frac{5}{24},\qquad a=\frac13$$"),
            ("Back to $l=L/2$.", r"$$v_2=\frac{5}{24}\frac{q(L/2)^4}{EI}=\frac{5qL^4}{384\,EI},\qquad \theta_1=\frac{q(L/2)^3}{3EI}=\frac{qL^3}{24EI}$$"),
            ("Compare with elementary theory: identical. Reason: the cubic Hermite element reproduces the exact nodal values for a UDL, so the FE nodal deflection equals beam theory (error 0 %).", r"$$\frac{v_{FE}}{v_{exact}}=\frac{5qL^4/384EI}{5qL^4/384EI}=1$$")],
        answer="$v_{midspan}=\dfrac{5qL^4}{384EI}\approx 0.01302\,\dfrac{qL^4}{EI}$ (downward), $\\theta_1=\\dfrac{qL^3}{24EI}$. The FE result equals the beam-theory value exactly.",
        checklist=["element stiffness matrix written", "work-equivalent loads $ql/2$ and $\\pm ql^2/12$", "assembly with end moments cancelling at the middle node", "boundary conditions $v_1=v_3=0$ applied", "solved value $5qL^4/384EI$", "comparison with beam theory and reason for exactness"],
        assumptions=["Constant $EI$, Euler-Bernoulli theory (no shear deformation).", "Downward $q$ and downward deflection taken positive so no sign clutter; the paper's Figure 3 shows pin at left, roller at right."],
        explain=["The UDL is shared out to the nodes: half the load on each node as a force, plus a pair of opposite moments (the fixed-end moments).",
                 "At the middle node the two moments cancel, so the middle sees only a force $ql$.",
                 "Symmetry says the middle does not rotate, which cuts the problem to 2 unknowns.",
                 "The answer matching $5qL^4/384EI$ is not luck: cubic shape functions are exactly right for a UDL load case."],
        examTip="Write $\\{f\\}$ first, then assemble, then apply supports. Slip: forgetting the sign of the second moment ($-ql^2/12$) or keeping $\\theta_2\\neq 0$ and not using symmetry.",
        figureHint="Sketch the beam with pin and roller, nodes 1,2,3, elements of length L/2, then the equivalent loads: ql/2 up/down forces and ql^2/12 moments at node 1 and 3, force ql at node 2."),
    [chk("v2 coefficient b = 5/24 times (1/2)^4 (q=EI=L=1)", "(5/24)*(1/2)**4", 0.0130208333, 1e-8),
     chk("theta1 = (1/3)(1/2)^3", "(1/3)*(1/2)**3", 0.0416666667, 1e-8),
     chk("beam theory 5/384", "5/384", 0.0130208333, 1e-8),
     chk("a,b satisfy 4a-6b=1/12", "4*(1/3)-6*(5/24)", 1/12, 1e-9),
     chk("a,b satisfy -12a+24b=1", "-12*(1/3)+24*(5/24)", 1.0, 1e-9)])

# ---------- 23-3c : Hermite shape functions derivation
U3["23-3c"] = ent("u3-t2", "derivation", "none", None, "Derivation of the four Hermite shape functions; plots needed.",
    sol(
        asks="Derive the four shape functions of the 2-node Euler-Bernoulli beam element (2 DOF per node: deflection and slope) from a cubic polynomial and plot them over the element.",
        terms=[("Euler-Bernoulli beam", "Beam in which plane sections stay plane and normal to the axis; slope $\\theta=dv/dx$."),
               ("Hermite shape functions", "Cubic functions that interpolate both the value and the slope at the nodes ($C^1$ continuity)."),
               ("DOF", "$\\{d\\}=\\{v_1,\\theta_1,v_2,\\theta_2\\}^T$.")],
        formulas=[
            ("Cubic displacement", r"$$v(x)=a_0+a_1x+a_2x^2+a_3x^3$$", "$v$ = transverse deflection (m); $a_0..a_3$ = constants; $x$ = distance from node 1 (m)"),
            ("Shape functions", r"$$N_1=1-3\xi^2+2\xi^3,\ N_2=L(\xi-2\xi^2+\xi^3),\ N_3=3\xi^2-2\xi^3,\ N_4=L(-\xi^2+\xi^3)$$", "$\\xi=x/L$ (dimensionless); $L$ = element length (m); $N_2,N_4$ have the dimension of length"),
            ("Interpolation", r"$$v(x)=N_1v_1+N_2\theta_1+N_3v_2+N_4\theta_2$$", "$v_i,\\theta_i$ = nodal deflection (m) and slope (rad)")],
        why="Beam bending needs both $v$ and $dv/dx$ continuous across elements, because the strain energy involves $v''$. That fixes 4 conditions per element, so a cubic (4 constants) is the lowest-order polynomial that works.",
        steps=[
            ("Element of length $L$, nodes at $x=0$ and $x=L$; DOF $v_1,\\theta_1,v_2,\\theta_2$. Assume a cubic.", r"$$v=a_0+a_1x+a_2x^2+a_3x^3,\qquad \theta=\frac{dv}{dx}=a_1+2a_2x+3a_3x^2$$"),
            ("Apply the four nodal conditions.", r"$$v(0)=v_1,\ \ \theta(0)=\theta_1,\ \ v(L)=v_2,\ \ \theta(L)=\theta_2$$"),
            ("This gives the constants.", r"$$a_0=v_1,\quad a_1=\theta_1,\quad a_2=\frac{3(v_2-v_1)}{L^2}-\frac{2\theta_1+\theta_2}{L},\quad a_3=\frac{2(v_1-v_2)}{L^3}+\frac{\theta_1+\theta_2}{L^2}$$"),
            ("Substitute and collect the coefficient of each nodal DOF, with $\\xi=x/L$.", r"$$v=\Big(1-3\xi^2+2\xi^3\Big)v_1+L\Big(\xi-2\xi^2+\xi^3\Big)\theta_1+\Big(3\xi^2-2\xi^3\Big)v_2+L\Big(-\xi^2+\xi^3\Big)\theta_2$$"),
            ("Read off the shape functions.", r"$$N_1=1-3\xi^2+2\xi^3,\ \ N_2=L\xi(1-\xi)^2,\ \ N_3=\xi^2(3-2\xi),\ \ N_4=-L\xi^2(1-\xi)$$"),
            ("Check: $N_1+N_3=1$ (rigid translation) and $N_1(0)=1,\\ N_3(L)=1$, slopes $N_2'(0)=1,\\ N_4'(L)=1$, all other nodal values and slopes 0.", None),
            ("Plot: $N_1$ falls from 1 to 0, $N_3$ rises from 0 to 1 (both S-shaped with zero slope at both ends); $N_2$ is a hump starting with slope 1, peak $4L/27$ at $\\xi=1/3$; $N_4$ is a dip with slope 1 at $\\xi=1$, minimum $-4L/27$ at $\\xi=2/3$.", None)],
        answer="$N_1=1-3\\xi^2+2\\xi^3,\\ N_2=L(\\xi-2\\xi^2+\\xi^3),\\ N_3=3\\xi^2-2\\xi^3,\\ N_4=L(-\\xi^2+\\xi^3)$ with $\\xi=x/L$.",
        checklist=["cubic polynomial assumed with reason (4 DOF)", "four nodal conditions written", "constants solved", "all four $N_i$ written", "plots of all four with end values and slopes", "partition-of-unity or end-condition check"],
        assumptions=["Node 1 at $x=0$, node 2 at $x=L$; DOF order $(v_1,\\theta_1,v_2,\\theta_2)$."],
        explain=["A beam node needs two numbers: how far it moved and how much it turned.",
                 "Four numbers per element means a cubic curve has exactly enough freedom.",
                 "Each shape function is 1 for its own DOF and 0 for the other three, like a switch.",
                 "$N_2$ and $N_4$ carry length units because they multiply slopes, not displacements."],
        examTip="Write the four conditions as four equations, then give the final $N_i$ in $\\xi$. Slip: forgetting the factor $L$ in $N_2,N_4$.",
        figureHint="Four small graphs over x from 0 to L. N1: 1 to 0, flat ends. N3: 0 to 1, flat ends. N2: zero at both ends, slope 1 at x=0, positive hump peaking 4L/27 near x=L/3. N4: zero at both ends, slope 1 at x=L, negative dip -4L/27 near x=2L/3."))

# ---------- 25-3a : stiffness of 2D truss element in global coordinates
U3["25-3a"] = ent("u3-t1", "derivation", "none", None, "Derivation in sir's handout style: bar in local frame, transformation matrix, global frame matrix.",
    sol(
        asks="Starting from the 1-D bar element, derive the $4\\times4$ stiffness matrix of a 2-D truss element in global $X$-$Y$ coordinates.",
        terms=[("Truss element", "A bar element that takes only axial load, oriented at angle $\\theta$ to the global $x$ axis, with 2 DOF ($U,V$) per node in global axes."),
               ("Direction cosines", "$l=\\cos\\theta$ and $m=\\sin\\theta$ of the element axis."),
               ("Transformation matrix", "Maps the 4 global DOF to the 2 local axial DOF.")],
        formulas=[
            ("Direction cosines", r"$$l=\cos\theta=\frac{x_j-x_i}{L},\quad m=\sin\theta=\frac{y_j-y_i}{L},\quad L=\sqrt{(x_j-x_i)^2+(y_j-y_i)^2}$$", "$(x_i,y_i),(x_j,y_j)$ = node coordinates (m); $L$ = element length (m)"),
            ("Local bar matrix", r"$$[k']=\frac{AE}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$$", "$A$ = area (m$^2$); $E$ = modulus (Pa); $L$ = length (m)"),
            ("Global truss matrix", r"$$[k]=\frac{AE}{L}\begin{bmatrix}l^2&lm&-l^2&-lm\\lm&m^2&-lm&-m^2\\-l^2&-lm&l^2&lm\\-lm&-m^2&lm&m^2\end{bmatrix}$$", "rows and columns follow $(U_i,V_i,U_j,V_j)$ = global displacements (m)")],
        why="The axial stiffness $AE/L$ is only known along the element. Rotating the displacements to the global axes, with $k=T^Tk'T$, gives a matrix that can be added to other elements that point in different directions.",
        steps=[
            ("Local frame: each truss member is a 1-D bar along its own axis $x'$, with axial displacements $u_i',u_j'$.", r"$$\frac{AE}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\begin{Bmatrix}u_i'\\u_j'\end{Bmatrix}=\begin{Bmatrix}F_i'\\F_j'\end{Bmatrix}$$"),
            ("Global DOF: node $i$ has $(U_i,V_i)$, node $j$ has $(U_j,V_j)$. Project each onto the element axis (axis makes angle $\\theta$ with $X$).", r"$$u_i'=U_i\cos\theta+V_i\sin\theta,\qquad u_j'=U_j\cos\theta+V_j\sin\theta$$"),
            ("In matrix form with transformation matrix $[T]$.", r"$$\begin{Bmatrix}u_i'\\u_j'\end{Bmatrix}=\underbrace{\begin{bmatrix}l&m&0&0\\0&0&l&m\end{bmatrix}}_{[T]}\begin{Bmatrix}U_i\\V_i\\U_j\\V_j\end{Bmatrix}$$"),
            ("Forces transform the same way (virtual work or energy invariance): $\\{f\\}=[T]^T\\{f'\\}$. Strain energy $\\tfrac12\\{u'\\}^T[k']\\{u'\\}=\\tfrac12\\{U\\}^T[T]^T[k'][T]\\{U\\}$ gives", r"$$[k]=[T]^T[k'][T]$$"),
            ("Multiply out $T^T$ ($4\\times2$), $k'$ ($2\\times2$), $T$ ($2\\times4$).", r"$$[k]=\frac{AE}{L}\begin{bmatrix}l\\m\\0\\0\end{bmatrix}\!\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\!\begin{bmatrix}l&m&0&0\\0&0&l&m\end{bmatrix}$$"),
            ("Result.", r"$$[k]=\frac{AE}{L}\begin{bmatrix}l^2&lm&-l^2&-lm\\lm&m^2&-lm&-m^2\\-l^2&-lm&l^2&lm\\-lm&-m^2&lm&m^2\end{bmatrix}$$"),
            ("Check: symmetric; each row sums to zero (rigid-body motion gives no force); determinant zero (rank 1, one axial mode). For $\\theta=0$ it reduces to the bar matrix, for $\\theta=90^\\circ$ only the $V$ terms remain.", None)],
        answer="$[k]=\\dfrac{AE}{L}\\begin{bmatrix}l^2&lm&-l^2&-lm\\\\lm&m^2&-lm&-m^2\\\\-l^2&-lm&l^2&lm\\\\-lm&-m^2&lm&m^2\\end{bmatrix}$ with $l=\\cos\\theta$, $m=\\sin\\theta$, for DOF $(U_i,V_i,U_j,V_j)$.",
        checklist=["figure with local $x'$ and global $X,Y$, angle $\\theta$", "direction cosines from coordinates", "local bar matrix", "transformation matrix $[T]$", "$[k]=[T]^T[k'][T]$ and the final $4\\times4$ matrix", "symmetry / zero row-sum check"],
        assumptions=["Pin-jointed member, only axial force, small displacements.", "Angle $\\theta$ measured counterclockwise from global $X$ to the direction $i\\to j$."],
        explain=["A truss member only pushes or pulls along its own length.",
                 "To add several members together, all must speak the same language: global $X$ and $Y$.",
                 "The $l,m$ terms say how much of an $X$ or $Y$ movement is really stretching the bar.",
                 "The matrix is built from one pattern $[l\\ m]^T[l\\ m]$, so only one stiffness direction exists: along the bar."],
        examTip="Draw the figure with $\\theta$, write $T$, show $k=T^Tk'T$, then the final matrix. Slip: using $\\theta$ measured from the wrong end of the member.",
        figureHint="Member i to j at angle theta from global X, local x' along it, show U_i,V_i,U_j,V_j at both ends and their projections onto the axis."))

# ---------- 25-3b : truss numerical
c1 = "1000*210000/750"
c2 = "1250*210000/sqrt(750**2+500**2)"
lx = "(750/sqrt(750**2+500**2))"
my = "(500/sqrt(750**2+500**2))"
K11 = f"({c1}+{c2}*{lx}**2)"
K12 = f"({c2}*{lx}*{my})"
K22 = f"({c2}*{my}**2)"
DET = f"({K11}*{K22}-{K12}**2)"
U1N = f"(1000*{K12}/{DET})"      # mm
V1N = f"(-1000*{K11}/{DET})"     # mm
S31 = f"(210000/sqrt(750**2+500**2)*({lx}*{U1N}+{my}*{V1N}))"
S21 = f"(210000/750*{U1N})"
U3["25-3b"] = ent("u3-t1", "numerical", "none", None,
    "Two-member truss with one free node; sir's method: element matrices in global form with $l,m$, assemble, eliminate supports, stress $\\sigma=(E/L)[-l\\,-m\\,l\\,m]\\{u\\}$.",
    sol(
        asks="Find the displacement $(U_1,V_1)$ of the loaded node and the stress in member 3-1 of the two-bar truss, using the finite element method as in sir's truss handout.",
        terms=[("Pin-jointed truss", "Members carry axial force only; joints are nodes with 2 DOF."),
               ("Direction cosines", "$l,m$ of each member, from node coordinates."),
               ("Boundary conditions", "Nodes 2 and 3 are pinned to the wall: $U_2=V_2=U_3=V_3=0$.")],
        given=["$E=210\\ \\mathrm{GPa}=210000\\ \\mathrm{N/mm^2}$", "Member 2-1: $A=1000\\ \\mathrm{mm^2}$, horizontal, $L=750$ mm", "Member 3-1: $A=1250\\ \\mathrm{mm^2}$, inclined", "Node 3 at $(0,0)$, node 2 at $(0,500)$, node 1 at $(750,500)$ mm", "Load $F_{1y}=-1000$ N (downward) at node 1"],
        find=["$U_1,V_1$ at node 1", "stress $\\sigma_{3-1}$"],
        formulas=[
            ("Truss element matrix (global)", r"$$[k]=\frac{AE}{L}\begin{bmatrix}l^2&lm&-l^2&-lm\\lm&m^2&-lm&-m^2\\-l^2&-lm&l^2&lm\\-lm&-m^2&lm&m^2\end{bmatrix}$$", "$A$ = area (mm$^2$); $E$ = modulus (N/mm$^2$); $L$ = length (mm); $l=\\cos\\theta,\\ m=\\sin\\theta$"),
            ("Member stress", r"$$\sigma=\frac{E}{L}\begin{bmatrix}-l&-m&l&m\end{bmatrix}\begin{Bmatrix}U_i\\V_i\\U_j\\V_j\end{Bmatrix}$$", "$\\sigma$ = axial stress (N/mm$^2$ = MPa), positive in tension; $U,V$ = nodal displacements (mm)")],
        why="Each bar is a 1-D spring along its own axis. The direction cosines convert that spring into global $X$-$Y$ stiffness. Because nodes 2 and 3 are fixed, only node 1 moves and the whole structure reduces to a $2\\times2$ system.",
        steps=[
            ("Model: element (1) = member 2-1 (nodes 2, 1), element (2) = member 3-1 (nodes 3, 1). Global DOF $(U_1,V_1,U_2,V_2,U_3,V_3)$. Orient each element from the wall node to node 1 so $l,m$ are positive.", None),
            ("Element (1), member 2-1: horizontal.", r"$$L=750,\ l=1,\ m=0,\qquad \frac{AE}{L}=\frac{1000\times210000}{750}=280000\ \mathrm{N/mm}$$"),
            ("Element (2), member 3-1: rise 500, run 750.", r"$$L=\sqrt{750^2+500^2}=901.39,\ l=\frac{750}{901.39}=0.8321,\ m=\frac{500}{901.39}=0.5547,\ \frac{AE}{L}=\frac{1250\times210000}{901.39}=291217.6\ \mathrm{N/mm}$$"),
            ("Element (2) coefficients.", r"$$l^2=0.69231,\quad lm=0.46154,\quad m^2=0.30769$$"),
            ("Free DOF are $U_1,V_1$ only; the global equation reduces to the node 1 block (sum of the $(j,j)$ blocks of both elements).", r"$$\begin{bmatrix}280000+291217.6(0.69231)&291217.6(0.46154)\\291217.6(0.46154)&291217.6(0.30769)\end{bmatrix}\begin{Bmatrix}U_1\\V_1\end{Bmatrix}=\begin{Bmatrix}0\\-1000\end{Bmatrix}$$"),
            ("Numbers.", r"$$\begin{bmatrix}481611&134408\\134408&89605\end{bmatrix}\begin{Bmatrix}U_1\\V_1\end{Bmatrix}=\begin{Bmatrix}0\\-1000\end{Bmatrix}$$"),
            ("Solve ($\\det=481611\\times89605-134408^2=2.5086\\times10^{10}$).", r"$$U_1=\frac{1000\times134408}{\det}=5.357\times10^{-3}\ \mathrm{mm},\qquad V_1=\frac{-1000\times481611}{\det}=-1.9196\times10^{-2}\ \mathrm{mm}$$"),
            ("Stress in member 3-1 with $\\{U_3,V_3,U_1,V_1\\}=\\{0,0,U_1,V_1\\}$.", r"$$\sigma_{3-1}=\frac{210000}{901.39}\left[-0.8321\ -0.5547\ \ 0.8321\ \ 0.5547\right]\begin{Bmatrix}0\\0\\0.005357\\-0.019196\end{Bmatrix}=233.0\,(0.004458-0.010648)$$"),
            ("Result: compressive.", r"$$\sigma_{3-1}=-1.442\ \mathrm{MPa}\ \ (\text{compression}),\quad\text{axial force}=-1.442\times1250=-1803\ \mathrm{N}$$"),
            ("Check by joint equilibrium at node 1: $F_{31}\\sin\\theta=1000\\Rightarrow F_{31}=1000/0.5547=1802.8$ N compression; $F_{21}=1802.8\\times0.8321=1500$ N tension, $\\sigma_{2-1}=1.5$ MPa, and $U_1=1500\\times750/(1000\\times210000)=0.005357$ mm. Matches.", None)],
        answer="$U_1=5.36\\times10^{-3}$ mm (to the right), $V_1=-1.92\\times10^{-2}$ mm (downward); $\\sigma_{3-1}=-1.44$ MPa (compression, force 1803 N). Also $\\sigma_{2-1}=+1.50$ MPa (tension).",
        checklist=["figure with node numbers, coordinates and DOF", "direction cosines and length of each member", "element matrices in global form", "assembly and boundary conditions $U_2=V_2=U_3=V_3=0$", "reduced $2\\times2$ system solved", "stress formula $(E/L)[-l\\,-m\\,l\\,m]\\{u\\}$ with sign (tension/compression)", "equilibrium check"],
        assumptions=["Figure read as: node 3 at the lower wall support, node 2 at the upper wall support 500 mm above it, node 1 at 750 mm from the wall at the level of node 2; so member 2-1 is horizontal and member 3-1 rises from node 3 to node 1.",
                     "Load of 1000 N acts vertically downward at node 1 (not on the wall nodes).",
                     "Units N and mm; $E=210000$ N/mm$^2$ for both members; small displacements."],
        explain=["Only node 1 can move, so there are just two unknowns, $U_1$ and $V_1$.",
                 "The upper bar is horizontal and the lower bar slopes, so together they resist both horizontal and vertical movement.",
                 "The stress is the stretch of the member (projection of node 1 movement on the member axis) times $E/L$.",
                 "Negative stress means the inclined bar is being squeezed, as joint equilibrium also shows."],
        examTip="Show $L,l,m$ for both members in a small table, then the $2\\times2$ system. Slip: using mm for length but m for $E$, or forgetting that the stress sign follows the element direction used for $l,m$ (here it does not change since $\\sigma$ is computed with the same orientation).",
        figureHint="Draw the truss: wall with nodes 2 (top) and 3 (bottom) 500 mm apart, node 1 750 mm out at the top level, horizontal member 2-1, inclined member 3-1, 1000 N down at node 1. Mark angle theta = atan(500/750) = 33.69 deg for member 3-1."),
    [chk("U1 mm", U1N, 0.0053571649, 1e-7),
     chk("V1 mm", V1N, -0.0191957, 2e-7),
     chk("stress 3-1 MPa", S31, -1.4422205, 1e-4),
     chk("stress 2-1 MPa", S21, 1.5, 1e-4),
     chk("equilibrium: force in 3-1 N", "1000/(500/sqrt(750**2+500**2))", 1802.7756, 1e-2),
     chk("l of member 3-1", "750/sqrt(750**2+500**2)", 0.83205, 1e-4)])

# ---------- 25-3c : beam with overhang
EIe = "(200e9*118.6e-6)"
# theta2 = (w L^3/48 - Mh L/4)/EI  (sign: counterclockwise positive, v up positive)
TH2 = f"((25000*5**3/48-78125*5/4)/{EIe})"
V3 = f"(({TH2})*2.5-25000*2.5**4/8/{EIe})*1000"
U3["25-3c"] = ent("u3-t2", "numerical", "concept", "23-3a",
    "Same method as 23-3a (Hermite elements, work-equivalent UDL loads) on a fixed-roller-free beam with two elements of different length.",
    sol(
        asks="Model the beam (fixed at node 1, roller at node 2, free end node 3) with two beam elements, convert the UDL to nodal loads, solve and give the vertical displacement of the free end node 3.",
        terms=[("Hermite beam element", "2 nodes, DOF $(v,\\theta)$ per node, cubic deflection."),
               ("Work-equivalent loads", "$\\{f\\}=\\int[N]^Tq\\,dx$; for a UDL $(qL/2,\\ qL^2/12,\\ qL/2,\\ -qL^2/12)$."),
               ("Reaction", "Obtained after solving from $\\{R\\}=[K]\\{U\\}-\\{F\\}$ at the constrained DOF.")],
        given=["Element 1: nodes 1-2, $L_1=5$ m; element 2: nodes 2-3, $L_2=2.5$ m", "$E=200$ GPa, $I=118.6\\times10^6\\ \\mathrm{mm^4}=118.6\\times10^{-6}\\ \\mathrm{m^4}$", "$EI=200\\times10^9\\times118.6\\times10^{-6}=23.72\\times10^{6}\\ \\mathrm{N\\,m^2}$", "UDL $q=25000$ N/m downward over the full 7.5 m", "$A=6650\\ \\mathrm{mm^2}$ and depth 317 mm are not needed for the deflection"],
        find=["vertical displacement $v_3$ of node 3"],
        formulas=[
            ("Beam element stiffness", r"$$[k]=\frac{EI}{L^3}\begin{bmatrix}12&6L&-12&6L\\6L&4L^2&-6L&2L^2\\-12&-6L&12&-6L\\6L&2L^2&-6L&4L^2\end{bmatrix}$$", "$EI$ = flexural rigidity (N m$^2$); $L$ = element length (m); DOF $(v_i,\\theta_i,v_j,\\theta_j)$"),
            ("UDL equivalent loads", r"$$\{f\}=\left\{\frac{qL}{2},\ \frac{qL^2}{12},\ \frac{qL}{2},\ -\frac{qL^2}{12}\right\}^T$$", "$q$ = load per length (N/m, here $-25000$ with $v$ positive upward); $L$ = element length (m)")],
        why="Each element has 4 DOF; the UDL becomes nodal forces and moments, supports remove DOF $v_1,\\theta_1,v_2$, and the remaining three equations give $\\theta_2,v_3,\\theta_3$.",
        steps=[
            ("Axes: $v$ positive upward, $\\theta$ counterclockwise, so the load is $q=-25000$ N/m. DOF order $(v_1,\\theta_1,v_2,\\theta_2,v_3,\\theta_3)$. Constraints: $v_1=\\theta_1=0$ (fixed), $v_2=0$ (roller). Free DOF $\\theta_2,v_3,\\theta_3$.", None),
            ("Equivalent loads, element 1 ($L=5$).", r"$$\{f\}^{(1)}=\{-62500,\ -52083.3,\ -62500,\ +52083.3\}^T$$"),
            ("Element 2 ($L=2.5$).", r"$$\{f\}^{(2)}=\{-31250,\ -13020.8,\ -31250,\ +13020.8\}^T$$"),
            ("Assembled loads on the free DOF.", r"$$F_{\theta2}=52083.3-13020.8=39062.5,\quad F_{v3}=-31250,\quad F_{\theta3}=13020.8$$"),
            ("Stiffness on the free DOF (in units of $EI$): element 1 gives $4/5=0.8$ to $\\theta_2\\theta_2$; element 2 gives the rest.", r"$$EI\begin{bmatrix}2.4&-0.96&0.8\\-0.96&0.768&-0.96\\0.8&-0.96&1.6\end{bmatrix}\begin{Bmatrix}\theta_2\\v_3\\\theta_3\end{Bmatrix}=\begin{Bmatrix}39062.5\\-31250\\13020.8\end{Bmatrix}$$"),
            ("Solve with $EI=23.72\\times10^6$.", r"$$\theta_2=-1.372\times10^{-3}\ \mathrm{rad},\quad v_3=-8.577\times10^{-3}\ \mathrm{m},\quad \theta_3=-4.117\times10^{-3}\ \mathrm{rad}$$"),
            ("Reactions $\\{R\\}=[K]\\{U\\}-\\{F\\}$ at the constrained DOF.", r"$$R_1=54687.5\ \mathrm{N},\quad M_1=39062.5\ \mathrm{N\,m},\quad R_2=132812.5\ \mathrm{N},\quad R_1+R_2=187500=25000\times7.5\ \checkmark$$"),
            ("Independent check by superposition: the overhang puts a hogging moment $qL_2^2/2=78125$ N m on node 2, so $\\theta_2=\\dfrac{qL_1^3/48-78125L_1/4}{EI}=-1.372\\times10^{-3}$ and $v_3=\\theta_2L_2-\\dfrac{qL_2^4}{8EI}$, same value.", r"$$v_3=(-1.372\times10^{-3})(2.5)-\frac{25000(2.5)^4}{8(23.72\times10^6)}=-8.577\times10^{-3}\ \mathrm{m}$$")],
        answer="$v_3=-8.58$ mm (the free end moves 8.58 mm downward); $\\theta_2=-1.372\\times10^{-3}$ rad, $\\theta_3=-4.117\\times10^{-3}$ rad; reactions $R_1=54.69$ kN, $M_1=39.06$ kN m, $R_2=132.8$ kN.",
        checklist=["$EI$ computed with consistent units", "two elements with $L=5$ and $2.5$ m", "work-equivalent loads for both elements", "boundary conditions $v_1=\\theta_1=v_2=0$", "reduced $3\\times3$ system and solution", "$v_3$ with sign and unit"],
        assumptions=["Euler-Bernoulli beam, constant $E,I$; area and depth are not needed.", "Roller allows rotation, so $\\theta_2$ is free and $v_2=0$.", "$v$ positive upward, so the downward deflection is negative."],
        explain=["The overhang (2.5 m) wants to rotate the beam about the roller, which lifts node 1's side and tilts node 2.",
                 "Only three unknowns survive: how much the roller point and the free end turn, and how far the free end drops.",
                 "The check by superposition and the reaction sum both confirm the result is physically right.",
                 "8.6 mm over a 7.5 m beam is small, as expected for a stiff $I$ section."],
        examTip="Convert $I$ to m$^4$ first ($118.6\\times10^{-6}$). Slip: using the 7.5 m as one element, or mixing mm and m so $EI$ is off by $10^{6}$.",
        figureHint="Beam: fixed wall at node 1, roller at node 2 (5 m), free node 3 (2.5 m further), UDL 25 kN/m on top. Below it the equivalent nodal loads on each element."),
    [chk("EI N m2", EIe, 23.72e6, 1),
     chk("v3 mm (superposition formula)", V3, -8.5771720, 1e-4),
     chk("theta2 rad magnitude", f"abs({TH2})", 0.0013723475, 1e-8),
     chk("F_theta2 N m", "25000*5**2/12-25000*2.5**2/12", 39062.5, 1e-6),
     chk("R1 N", f"6*{EIe}*({TH2})/5**2+62500", 54687.5, 0.1),
     chk("sum of reactions = total load", "54687.5+132812.5", 25000*7.5, 1e-6)])

# ---------- m26-3 : bar vs truss, transformation (4 marks)
U3["m26-3"] = ent("u3-t1", "theory", "concept", "25-3a",
    "MST-I theory question; same transformation as the 25-3a derivation.",
    sol(
        asks="Say how a bar element differs from a truss element, and how the element equations (written in the local axial frame) are transformed to global axes so a truss can be assembled and solved.",
        terms=[("Bar element", "1-D element along one axis, 1 DOF per node (axial $u$)."),
               ("Truss element", "Bar placed anywhere in a plane (or space), 2 DOF per node in global axes.")],
        formulas=[
            ("Local equation", r"$$\frac{AE}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\begin{Bmatrix}u_i'\\u_j'\end{Bmatrix}=\begin{Bmatrix}F_i'\\F_j'\end{Bmatrix}$$", "$A$ = area, $E$ = modulus, $L$ = length; $u'$ = axial displacement; $F'$ = axial force"),
            ("Transformation", r"$$\{u'\}=[T]\{U\},\quad [T]=\begin{bmatrix}l&m&0&0\\0&0&l&m\end{bmatrix},\quad [k]=[T]^T[k'][T]$$", "$l=\\cos\\theta$, $m=\\sin\\theta$; $\\{U\\}=(U_i,V_i,U_j,V_j)$ global DOF")],
        why="Truss members point in different directions, but the structure has one global $X$-$Y$ system, so every element matrix must be expressed in it before assembly.",
        steps=[
            ("Difference: a bar is a 1-D element lying along one fixed axis with 1 DOF per node and a $2\\times2$ matrix; a truss element is a bar at angle $\\theta$ to global $X$, with 2 DOF per node ($U,V$) and a $4\\times4$ matrix. Both carry only axial force; the stiffness $AE/L$ is the same.", None),
            ("Step 1: write each element in its own local frame (axial).", r"$$\frac{AE}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\{u'\}=\{F'\}$$"),
            ("Step 2: relate local to global DOF by direction cosines.", r"$$u_i'=lU_i+mV_i,\ \ u_j'=lU_j+mV_j,\qquad l=\frac{x_j-x_i}{L},\ m=\frac{y_j-y_i}{L}$$"),
            ("Step 3: transform: $[k]=[T]^T[k'][T]$, giving the $4\\times4$ global matrix with $l^2,lm,m^2$ terms.", None),
            ("Step 4: assemble all elements by DOF numbers, apply supports, solve $[K]\\{U\\}=\\{F\\}$, then member stress $\\sigma=\\frac{E}{L}[-l\\ -m\\ l\\ m]\\{U\\}$.", None)],
        answer="Bar: 1-D, 1 DOF/node, $2\\times2$. Truss: bar at angle $\\theta$, 2 DOF/node, $4\\times4$ $[k]=[T]^T[k'][T]$ with $[T]=\\begin{bmatrix}l&m&0&0\\\\0&0&l&m\\end{bmatrix}$.",
        checklist=["clear difference in DOF and orientation", "local bar equation", "transformation matrix with direction cosines", "$[k]=T^TkT$", "assembly in global axes"],
        assumptions=["Planar (2-D) truss."],
        explain=["Bar equals one axis, truss equals the same bar tilted in a plane.",
                 "The tilted bar still only stretches along its length; the transformation just says how $X$ and $Y$ movements project onto that length.",
                 "Once every member is in $X$-$Y$ form, assembly is plain addition."],
        examTip="Four marks: 2 for the difference, 2 for the transformation. Write $T$ and $k=T^TkT$ explicitly."))

# =====================================================================================
# UNIT 4
# =====================================================================================

# ---------- 23-4a : isoparametric 4-node shape functions
U4["23-4a"] = ent("u4-t2", "derivation", "concept", "25-4c",
    "Same natural-coordinate bilinear shape functions as 25-4c; 25-4a derives them on a rectangle in $x,y$ (same functions after mapping).",
    sol(
        asks="Derive the interpolation (shape) functions of a 4-node quadrilateral in natural coordinates $(\\xi,\\eta)$ and show how they interpolate both the field and the geometry (isoparametric).",
        terms=[("Natural coordinates", "Dimensionless $(\\xi,\\eta)$ from $-1$ to $+1$ on the parent square."),
               ("Isoparametric", "The same shape functions interpolate the geometry $(x,y)$ and the field $(u,v)$."),
               ("Bilinear", "Linear in $\\xi$ and linear in $\\eta$ with the cross term $\\xi\\eta$.")],
        formulas=[
            ("Trial function", r"$$\phi=\alpha_1+\alpha_2\xi+\alpha_3\eta+\alpha_4\xi\eta$$", "$\\phi$ = field variable; $\\alpha_i$ = constants; $(\\xi,\\eta)$ = natural coordinates"),
            ("Shape functions", r"$$N_i=\tfrac14(1+\xi\xi_i)(1+\eta\eta_i)$$", "$(\\xi_i,\\eta_i)$ = natural coordinates of node $i$ ($\\pm1$)"),
            ("Isoparametric map", r"$$x=\sum N_ix_i,\ \ y=\sum N_iy_i,\ \ u=\sum N_iu_i,\ \ v=\sum N_iv_i$$", "$x_i,y_i$ = global node coordinates (m); $u_i,v_i$ = nodal displacements (m)")],
        why="Four nodal values fix four constants, so a bilinear polynomial is chosen. Written in $(\\xi,\\eta)$ with nodes at $\\pm1$, the algebra is the same for every element, and the same $N_i$ also map the real distorted shape.",
        steps=[
            ("Parent element: nodes 1 $(-1,-1)$, 2 $(1,-1)$, 3 $(1,1)$, 4 $(-1,1)$. Assume four constants.", r"$$\phi=\alpha_1+\alpha_2\xi+\alpha_3\eta+\alpha_4\xi\eta$$"),
            ("Apply the nodal values.", r"$$\begin{aligned}\phi_1&=\alpha_1-\alpha_2-\alpha_3+\alpha_4\\\phi_2&=\alpha_1+\alpha_2-\alpha_3-\alpha_4\\\phi_3&=\alpha_1+\alpha_2+\alpha_3+\alpha_4\\\phi_4&=\alpha_1-\alpha_2+\alpha_3-\alpha_4\end{aligned}$$"),
            ("Solve for the constants.", r"$$\alpha_1=\tfrac14(\phi_1+\phi_2+\phi_3+\phi_4),\ \ \alpha_2=\tfrac14(-\phi_1+\phi_2+\phi_3-\phi_4),\ \ \alpha_3=\tfrac14(-\phi_1-\phi_2+\phi_3+\phi_4),\ \ \alpha_4=\tfrac14(\phi_1-\phi_2+\phi_3-\phi_4)$$"),
            ("Substitute and collect each $\\phi_i$.", r"$$N_1=\tfrac14(1-\xi)(1-\eta),\ \ N_2=\tfrac14(1+\xi)(1-\eta),\ \ N_3=\tfrac14(1+\xi)(1+\eta),\ \ N_4=\tfrac14(1-\xi)(1+\eta)$$"),
            ("General form.", r"$$N_i=\tfrac14(1+\xi\xi_i)(1+\eta\eta_i)$$"),
            ("Properties: $N_i=1$ at node $i$ and 0 at the others; $\\sum N_i=1$ (check: $\\tfrac14[(1-\\xi)+(1+\\xi)](1-\\eta)+\\tfrac14[(1+\\xi)+(1-\\xi)](1+\\eta)=1$).", None),
            ("Interpolation of geometry and field (isoparametric).", r"$$x=\sum_{i=1}^4N_ix_i,\ \ y=\sum_{i=1}^4N_iy_i,\qquad u=\sum_{i=1}^4N_iu_i,\ \ v=\sum_{i=1}^4N_iv_i$$")],
        answer="$N_i=\\tfrac14(1+\\xi\\xi_i)(1+\\eta\\eta_i)$, i.e. $N_1=\\tfrac14(1-\\xi)(1-\\eta)$, $N_2=\\tfrac14(1+\\xi)(1-\\eta)$, $N_3=\\tfrac14(1+\\xi)(1+\\eta)$, $N_4=\\tfrac14(1-\\xi)(1+\\eta)$; $x=\\sum N_ix_i$, $u=\\sum N_iu_i$.",
        checklist=["figure of the square with node coordinates", "bilinear trial function", "four nodal equations and constants", "all four $N_i$", "$\\sum N_i=1$ and Kronecker property", "isoparametric statement $x=\\sum N_ix_i$"],
        assumptions=["Node numbering counterclockwise starting at $(-1,-1)$, as in Fig. 4."],
        explain=["Each $N_i$ is a flat 'tent' that is 1 at its own corner and 0 at the other three.",
                 "Adding the four tents always gives 1, so a constant field is reproduced exactly.",
                 "'Isoparametric' means the same tents describe where the corner points are and what the field does there."],
        examTip="Write the $4\\times4$ nodal equations once, then give $N_i$ directly; do not skip the $\\sum N_i=1$ check. Slip: wrong node order in $\\xi_i,\\eta_i$.",
        figureHint="Square from -1 to 1 with nodes 1 (-1,-1), 2 (1,-1), 3 (1,1), 4 (-1,1). Then 3-D sketches of each N_i as a surface equal to 1 at its node and 0 at the other three."))

# ---------- 23-4b / 25-4b : CST interpolation
CST_N1 = "(7-2*2-2)/4"
CST_N2 = "(-1+2*2-2)/4"
CST_N3 = "(-2+2*2)/4"


def cst_entry(rtype, of, note):
    return ent("u4-t1", "numerical", rtype, of, note,
        sol(
            asks="Use the linear (CST) triangle shape functions to find $u$ and $v$ at point P(2,2) from the nodal displacements.",
            terms=[("CST element", "Constant-strain triangle: linear displacement field, 3 nodes, 2 DOF per node."),
                   ("Area coordinates", "$N_1,N_2,N_3$ are the shape functions; each equals the ratio of a sub-triangle area to the full area."),
                   ("Interpolation", "$u=\\sum N_iu_i$, $v=\\sum N_iv_i$.")],
            given=["Nodes 1 (1,1), 2 (3,1), 3 (2,3)", "$u_1=2,u_2=3,u_3=5$", "$v_1=1,v_2=2,v_3=3$", "Point P(2,2)"],
            find=["$u$ and $v$ at P"],
            formulas=[
                ("Shape functions", r"$$N_i=\frac{a_i+b_ix+c_iy}{2A}$$", "$A$ = triangle area; $a_1=x_2y_3-x_3y_2$, $b_1=y_2-y_3$, $c_1=x_3-x_2$; others by cyclic permutation (1,2,3)"),
                ("Area", r"$$2A=x_1(y_2-y_3)+x_2(y_3-y_1)+x_3(y_1-y_2)$$", "$x_i,y_i$ = nodal coordinates"),
                ("Interpolation", r"$$u=N_1u_1+N_2u_2+N_3u_3,\quad v=N_1v_1+N_2v_2+N_3v_3$$", "$u_i,v_i$ = nodal displacements")],
            why="A linear field is fully fixed by three nodal values. The shape functions tell how much of each nodal value is felt at P, and they are 1 at their own node and sum to 1 everywhere.",
            steps=[
                ("Area of the triangle (base 2, height 2).", r"$$2A=1(1-3)+3(3-1)+2(1-1)=-2+6+0=4,\qquad A=2$$"),
                ("Constants for $N_1$ (cyclic).", r"$$a_1=x_2y_3-x_3y_2=9-2=7,\ \ b_1=y_2-y_3=-2,\ \ c_1=x_3-x_2=-1$$"),
                ("Constants for $N_2,N_3$.", r"$$a_2=x_3y_1-x_1y_3=2-3=-1,\ b_2=y_3-y_1=2,\ c_2=x_1-x_3=-1;\quad a_3=x_1y_2-x_2y_1=1-3=-2,\ b_3=0,\ c_3=x_2-x_1=2$$"),
                ("Shape functions.", r"$$N_1=\frac{7-2x-y}{4},\quad N_2=\frac{-1+2x-y}{4},\quad N_3=\frac{-2+2y}{4}$$"),
                ("Evaluate at P(2,2).", r"$$N_1=\frac{7-4-2}{4}=0.25,\quad N_2=\frac{-1+4-2}{4}=0.25,\quad N_3=\frac{-2+4}{4}=0.5,\quad \sum N_i=1\ \checkmark$$"),
                ("Interpolate.", r"$$u=0.25(2)+0.25(3)+0.5(5)=0.5+0.75+2.5=3.75$$"),
                ("", r"$$v=0.25(1)+0.25(2)+0.5(3)=0.25+0.5+1.5=2.25$$")],
            answer="$u(P)=3.75$, $v(P)=2.25$ (same units as the nodal values); shape functions at P are $N_1=0.25,\\ N_2=0.25,\\ N_3=0.5$.",
            checklist=["area $A=2$", "$a_i,b_i,c_i$ or area-ratio method", "$N_i$ at P with $\\sum N_i=1$", "$u$ and $v$ by interpolation", "final values with check"],
            assumptions=["Nodal values taken as given in the paper (no units stated)."],
            explain=["P sits closer to node 3 (the top) than to nodes 1 and 2, so node 3 carries half the weight.",
                     "The three weights $0.25,0.25,0.5$ add to 1, which is the sanity check.",
                     "Because the field is linear, the answer is just a weighted average of the corner values."],
            examTip="Always show $N_1+N_2+N_3=1$. Slip: using $2A$ with the wrong sign (use absolute area for positive counterclockwise ordering; here $2A=4$).",
            figureHint="Triangle with nodes 1 (1,1), 2 (3,1), 3 (2,3) and point P (2,2); optional dotted sub-triangles P-2-3, P-3-1, P-1-2 with areas 0.5, 0.5, 1 giving N1=0.25, N2=0.25, N3=0.5."),
        [chk("2A", "1*(1-3)+3*(3-1)+2*(1-1)", 4, 1e-9),
         chk("N1 at P", CST_N1, 0.25, 1e-9),
         chk("N2 at P", CST_N2, 0.25, 1e-9),
         chk("N3 at P", CST_N3, 0.5, 1e-9),
         chk("u at P", f"{CST_N1}*2+{CST_N2}*3+{CST_N3}*5", 3.75, 1e-9),
         chk("v at P", f"{CST_N1}*1+{CST_N2}*2+{CST_N3}*3", 2.25, 1e-9)])


U4["23-4b"] = cst_entry("exact", "25-4b", "Identical data and question to 25-4b (April 2025).")
U4["25-4b"] = cst_entry("exact", "23-4b", "Same question as 23-4b (Feb 2023); full solution here.")

# ---------- 23-4c : Gauss quadrature
F2P = "(3*exp(-1/sqrt(3))+(1/sqrt(3))**2+1/(2-1/sqrt(3)))+(3*exp(1/sqrt(3))+(1/sqrt(3))**2+1/(2+1/sqrt(3)))"
U4["23-4c"] = ent("u4-t3", "numerical", "none", None, "Gauss quadrature numerical on $[-1,1]$ with 1 and 2 points.",
    sol(
        asks="Define numerical integration, then evaluate $I=\\int_{-1}^{1}[3e^x+x^2+1/(x+2)]dx$ by 1-point and 2-point Gauss quadrature.",
        terms=[("Numerical integration", "Replacing $\\int f\\,dx$ by a weighted sum of function values at chosen points: $\\sum w_if(x_i)$."),
               ("Gauss points", "Sampling points $x_i$ and weights $w_i$ chosen so an $n$-point rule is exact for polynomials up to degree $2n-1$."),
               ("Use in FEM", "Element stiffness matrices contain integrals over the element that are evaluated numerically.")],
        given=["$f(x)=3e^x+x^2+\\dfrac1{x+2}$", "limits $-1$ to $1$"],
        find=["$I_{1pt}$", "$I_{2pt}$", "comparison with exact"],
        formulas=[
            ("Gauss rule on $[-1,1]$", r"$$\int_{-1}^{1}f(x)\,dx\approx\sum_{i=1}^{n}w_if(x_i)$$", "$x_i$ = Gauss points; $w_i$ = weights; $n$ = number of points"),
            ("1-point", r"$$x_1=0,\ w_1=2$$", "midpoint rule, exact up to degree 1"),
            ("2-point", r"$$x_{1,2}=\pm\frac1{\sqrt3}=\pm0.57735,\ \ w_1=w_2=1$$", "exact up to degree 3")],
        why="Many integrals in FEM have no simple closed form, or are too costly to do symbolically. Gauss points give the best accuracy for a given number of function evaluations.",
        steps=[
            ("Numerical integration approximates the integral as a weighted sum of integrand values at special points; Gauss quadrature picks the points and weights to be exact for polynomials up to degree $2n-1$.", None),
            ("1-point rule: $x=0$, $w=2$.", r"$$f(0)=3e^0+0+\frac12=3.5\ \Rightarrow\ I_{1pt}=2(3.5)=7.0$$"),
            ("2-point rule: evaluate at $x=\\pm0.57735$.", r"$$f(-0.57735)=3(0.56138)+0.33333+\frac1{1.42265}=2.72040$$"),
            ("", r"$$f(+0.57735)=3(1.78131)+0.33333+\frac1{2.57735}=6.06527$$"),
            ("Sum with $w=1$ each.", r"$$I_{2pt}=2.72040+6.06527=8.78566$$"),
            ("Exact value for comparison.", r"$$I=3(e-e^{-1})+\frac23+\ln3=7.05121+0.66667+1.09861=8.81649$$"),
            ("Errors: 1-point $7.0$ ($-20.6\\%$), 2-point $8.7857$ ($-0.35\\%$). The 2-point rule is exact for the $x^2$ term; the error is only from $e^x$ and $1/(x+2)$ which are not polynomials.", None)],
        answer="$I_{1pt}=7.000$, $I_{2pt}=8.786$ (exact $8.816$).",
        checklist=["definition of numerical integration", "Gauss points and weights stated", "1-point evaluation", "2-point evaluation at $\\pm1/\\sqrt3$", "exact value or error comment"],
        assumptions=["Limits are already $-1$ to $1$, so no change of variable is needed."],
        explain=["Instead of integrating, we just look at the function at one or two smart places and weight them.",
                 "One point at the centre is just area = width $\\times$ height at the middle.",
                 "Two points at $\\pm0.577$ give the right answer for any cubic, so they handle the $x^2$ term perfectly."],
        examTip="Show $f$ at each point with numbers, sum with weights, and state weights. Slip: using $\\pm0.5$ instead of $1/\\sqrt3=0.57735$.",
        figureHint="Plot f(x) on [-1,1] with the vertical lines at x=0 (1-point) and at x=-0.577, +0.577 (2-point)."),
    [chk("I 1-point", "2*(3*exp(0)+0+1/(0+2))", 7.0, 1e-9),
     chk("I 2-point", F2P, 8.785664, 1e-5),
     chk("I exact", "3*(exp(1)-exp(-1))+2/3+log(3)", 8.816486, 1e-5),
     chk("f(-1/sqrt3)", "3*exp(-1/sqrt(3))+(1/sqrt(3))**2+1/(2-1/sqrt(3))", 2.720399, 1e-5)])

# ---------- 25-4a : rectangle shape functions
U4["25-4a"] = ent("u4-t2", "derivation", "concept", "23-4a",
    "Same bilinear idea as 23-4a, here on an $a\\times b$ rectangle in $x,y$ with the plots.",
    sol(
        asks="Assume a 4-constant polynomial for the field on the $a\\times b$ rectangle, derive the four shape functions and plot them.",
        terms=[("Rectangular element", "4 nodes at the corners, 1 field value per node."),
               ("Bilinear polynomial", "$\\phi=\\alpha_1+\\alpha_2x+\\alpha_3y+\\alpha_4xy$.")],
        formulas=[
            ("Trial function", r"$$\phi(x,y)=\alpha_1+\alpha_2x+\alpha_3y+\alpha_4xy$$", "$\\phi$ = field variable; $\\alpha_i$ = constants; $x,y$ = coordinates (m)"),
            ("Shape functions", r"$$N_1=\Big(1-\frac xa\Big)\Big(1-\frac yb\Big),\ N_2=\frac xa\Big(1-\frac yb\Big),\ N_3=\frac{xy}{ab},\ N_4=\Big(1-\frac xa\Big)\frac yb$$", "$a,b$ = side lengths (m)")],
        why="Four nodal values determine the four constants of the bilinear polynomial. Along each edge the field is linear, so neighbouring elements agree on shared edges.",
        steps=[
            ("Nodes: 1 $(0,0)$, 2 $(a,0)$, 3 $(a,b)$, 4 $(0,b)$. Assume the trial function.", r"$$\phi=\alpha_1+\alpha_2x+\alpha_3y+\alpha_4xy$$"),
            ("Apply the nodal values.", r"$$\begin{aligned}\phi_1&=\alpha_1\\\phi_2&=\alpha_1+a\alpha_2\\\phi_3&=\alpha_1+a\alpha_2+b\alpha_3+ab\alpha_4\\\phi_4&=\alpha_1+b\alpha_3\end{aligned}$$"),
            ("Solve.", r"$$\alpha_1=\phi_1,\ \ \alpha_2=\frac{\phi_2-\phi_1}{a},\ \ \alpha_3=\frac{\phi_4-\phi_1}{b},\ \ \alpha_4=\frac{\phi_1-\phi_2+\phi_3-\phi_4}{ab}$$"),
            ("Substitute and group by $\\phi_i$.", r"$$\phi=\Big(1-\frac xa-\frac yb+\frac{xy}{ab}\Big)\phi_1+\Big(\frac xa-\frac{xy}{ab}\Big)\phi_2+\frac{xy}{ab}\phi_3+\Big(\frac yb-\frac{xy}{ab}\Big)\phi_4$$"),
            ("Shape functions.", r"$$N_1=\Big(1-\frac xa\Big)\Big(1-\frac yb\Big),\ \ N_2=\frac xa\Big(1-\frac yb\Big),\ \ N_3=\frac{xy}{ab},\ \ N_4=\Big(1-\frac xa\Big)\frac yb$$"),
            ("Checks: $N_i=1$ at own node, $0$ at others; $\\sum N_i=1$. Plots: each $N_i$ is a twisted surface (hyperbolic paraboloid) equal to 1 at its node, 0 at the other three, and linear along each edge.", None)],
        answer="$N_1=(1-x/a)(1-y/b)$, $N_2=(x/a)(1-y/b)$, $N_3=xy/(ab)$, $N_4=(1-x/a)(y/b)$.",
        checklist=["figure with corner coordinates", "4-constant polynomial", "nodal equations", "all four $N_i$", "$\\sum N_i=1$ check", "plot of all four"],
        assumptions=["Node 4 is printed as $(b,0)$ in Figure-4 but is clearly at $(0,b)$ (top-left corner, above node 1); it is used as $(0,b)$.", "Nodes numbered counterclockwise from the origin."],
        explain=["Each shape function equals 1 at its own corner and 0 at the other three.",
                 "Along any one edge each function is a straight line.",
                 "Together they add to 1 everywhere, so a uniform field is reproduced exactly."],
        examTip="Draw the plots (even sketchy 3-D surfaces or contour lines). Slip: writing node 4 at $(b,0)$ as printed.",
        figureHint="Rectangle a x b with node 1 (0,0), 2 (a,0), 3 (a,b), 4 (0,b). For each N_i draw a surface over the rectangle that is 1 at node i and 0 at the other three corners, straight along the edges."))

# ---------- 25-4c : natural coordinates
U4["25-4c"] = ent("u4-t2", "theory", "concept", "23-4a",
    "Importance of natural coordinates; shape functions are those of 23-4a.",
    sol(
        asks="Explain why natural coordinates are important, list the natural coordinates of the corner nodes of a general 4-node quadrilateral, and write its shape functions.",
        terms=[("Natural coordinates", "Local, dimensionless coordinates $(\\xi,\\eta)$ in $[-1,1]$ fixed to the element."),
               ("Parent element", "The square $-1\\le\\xi,\\eta\\le1$ that maps onto the real quadrilateral.")],
        formulas=[
            ("Shape functions", r"$$N_i=\tfrac14(1+\xi\xi_i)(1+\eta\eta_i)$$", "$(\\xi_i,\\eta_i)$ = natural coordinates of node $i$"),
            ("Mapping", r"$$x=\sum N_ix_i,\ \ y=\sum N_iy_i$$", "$x_i,y_i$ = real corner coordinates")],
        why="A distorted quadrilateral has no simple $x,y$ shape functions. Mapping it from a perfect square lets one set of $N_i(\\xi,\\eta)$ serve every shape, and the integrals can be done by Gauss quadrature on $[-1,1]$.",
        steps=[
            ("Importance: (1) shape functions are the same for every element, written once; (2) any quadrilateral shape (skewed, curved sides with higher-order elements) maps from one square; (3) integration limits are always $-1$ to $+1$, so Gauss quadrature applies directly; (4) the field and geometry use the same $N_i$ (isoparametric); (5) element position independent, so easy to code.", None),
            ("Natural coordinates of the four corners.", r"$$\text{node 1: }(-1,-1),\quad 2:(1,-1),\quad 3:(1,1),\quad 4:(-1,1)$$"),
            ("Shape functions.", r"$$N_1=\tfrac14(1-\xi)(1-\eta),\ N_2=\tfrac14(1+\xi)(1-\eta),\ N_3=\tfrac14(1+\xi)(1+\eta),\ N_4=\tfrac14(1-\xi)(1+\eta)$$"),
            ("Mapping to the real element, with Jacobian for derivatives and area: $dA=\\det[J]\\,d\\xi\\,d\\eta$.", r"$$x=\sum N_ix_i,\ \ y=\sum N_iy_i,\qquad \sum N_i=1$$")],
        answer="Natural coordinates of nodes: $(-1,-1),(1,-1),(1,1),(-1,1)$; $N_i=\\tfrac14(1+\\xi\\xi_i)(1+\\eta\\eta_i)$.",
        checklist=["at least 3 reasons for importance", "four node coordinates", "four shape functions", "isoparametric map and Jacobian mention"],
        assumptions=["4-node (bilinear) quadrilateral; node numbering counterclockwise."],
        explain=["A skewed quadrilateral is hard to work with directly; a unit square is easy.",
                 "Natural coordinates let us do all the work on the square and then stretch the result onto the real element.",
                 "The same $N_i$ stretch the field and the geometry, which is why the element is isoparametric."],
        examTip="Give a bullet list of reasons first, then the table of node coordinates, then $N_i$.",
        figureHint="Left: real skewed quadrilateral in x-y. Right: parent square in xi-eta with nodes at (+-1,+-1) and an arrow labelled mapping."))

# =====================================================================================
# UNIT 5
# =====================================================================================

MASS_NOTE = "Same derivation as 25-5a (April 2025); this is the older copy."


def mass_entry(rtype, of, note):
    return ent("u5-t1", "derivation", rtype, of, note,
        sol(
            asks="Derive the consistent element mass matrix of a 2-node bar (link) element for axial vibration, using the shape functions of the element.",
            terms=[("Consistent mass matrix", "Mass matrix built from the same shape functions as the stiffness: $[m]=\\int\\rho[N]^T[N]\\,dV$."),
                   ("Linear shape functions", "$N_1=1-x/l,\\ N_2=x/l$."),
                   ("Kinetic energy", "$T=\\tfrac12\\int\\rho A\\dot u^2dx$.")],
            formulas=[
                ("Shape functions", r"$$N_1=1-\frac xl,\qquad N_2=\frac xl$$", "$x$ = coordinate along the element (m); $l$ = element length (m)"),
                ("Consistent mass", r"$$[m]=\int_0^l\rho A\,[N]^T[N]\,dx$$", "$\\rho$ = density (kg/m$^3$); $A$ = cross-section area (m$^2$)"),
                ("Result", r"$$[m]=\frac{\rho Al}{6}\begin{bmatrix}2&1\\1&2\end{bmatrix}$$", "$\\rho Al$ = total element mass (kg)")],
            why="From Hamilton's or Lagrange's equation the inertia term is $[m]\\{\\ddot d\\}$ with $[m]$ found from kinetic energy. Using the same $N_i$ as in the stiffness distributes the mass consistently along the element.",
            steps=[
                ("Displacement in the element: $u(x,t)=N_1u_1(t)+N_2u_2(t)=[N]\\{d\\}$, with $N_1=1-x/l$, $N_2=x/l$. Velocity: $\\dot u=[N]\\{\\dot d\\}$.", None),
                ("Kinetic energy of the element.", r"$$T=\frac12\int_0^l\rho A\,\dot u^2\,dx=\frac12\{\dot d\}^T\left[\int_0^l\rho A[N]^T[N]dx\right]\{\dot d\}$$"),
                ("So the element mass matrix is", r"$$[m]=\rho A\int_0^l\begin{bmatrix}N_1^2&N_1N_2\\N_1N_2&N_2^2\end{bmatrix}dx$$"),
                ("Integrals (use $\\xi=x/l$).", r"$$\int_0^lN_1^2dx=l\!\int_0^1(1-\xi)^2d\xi=\frac l3,\quad \int_0^lN_1N_2dx=l\!\int_0^1\xi(1-\xi)d\xi=\frac l6,\quad \int_0^lN_2^2dx=\frac l3$$"),
                ("Result.", r"$$[m]=\frac{\rho Al}{6}\begin{bmatrix}2&1\\1&2\end{bmatrix}$$"),
                ("Check: sum of all entries $=\rho Al$, the total mass. For comparison, the lumped (diagonal) form is $\frac{\rho Al}{2}$ times the identity matrix. The element equation of motion is $[m]\{\ddot d\}+[k]\{d\}=\{f\}$.", None)],
            answer="$[m]=\\dfrac{\\rho Al}{6}\\begin{bmatrix}2&1\\\\1&2\\end{bmatrix}$ (consistent); lumped alternative $\\dfrac{\\rho Al}{2}\\mathbf I$.",
            checklist=["shape functions", "kinetic energy expression", "integral $\\int\\rho A[N]^T[N]dx$", "three integrals $l/3,\\ l/6,\\ l/3$", "final matrix and total-mass check"],
            assumptions=["Uniform bar (constant $\\rho,A$), axial vibration, linear displacement field."],
            explain=["Mass is spread along the bar, so each node feels part of its neighbour's mass; that is the off-diagonal $1$.",
                     "The $1/6$ and the $2,1$ come from integrating products of the straight-line shape functions.",
                     "All four entries add to $6\\times\\rho Al/6=\\rho Al$, the whole element mass."],
            examTip="Show the three integrals explicitly. Slip: forgetting $\\rho A$ or giving the lumped matrix when the question wants the element (consistent) one.",
            figureHint="Bar element of length l with nodes 1 and 2, displacement u1, u2; mini-plots of N1 and N2 as straight lines."))


U5["23-5b"] = mass_entry("exact", "25-5a", "Identical question to 25-5a (April 2025).")
U5["25-5a"] = mass_entry("exact", "23-5b", "Same question as 23-5b (Feb 2023); full solution here.")

# ---------- 23-5a / 25-5b : natural frequency of fixed-fixed bar
W2 = "sqrt(3)"
W3 = "sqrt(2.7)"


def bar_entry(rtype, of, note, which):
    return ent("u5-t1", "numerical", rtype, of, note,
        sol(
            asks="Find the first natural frequency of a 2 m bar fixed at both ends by FEM (2 equal elements, consistent mass) and compare with the exact value.",
            terms=[("Natural frequency", "Frequency at which the structure vibrates freely, $\\omega=\\sqrt{\\lambda}$ from $([K]-\\omega^2[M])\\{\\phi\\}=0$."),
                   ("Consistent mass matrix", "$[m]=\\frac{\\rho Al}{6}\\begin{bmatrix}2&1\\\\1&2\\end{bmatrix}$."),
                   ("Eigenvalue problem", "Non-trivial $\\{\\phi\\}$ requires $\\det([K]-\\omega^2[M])=0$.")],
            given=["Bar length $L=2$ m, fixed at both ends", "$E,\\rho,A$ symbols (not numbers)", "2 equal elements, $l=1$ m"],
            find=["$\\omega_1$ in terms of $E,\\rho$", "comparison with exact $\\omega_1=\\dfrac{\\pi}{L}\\sqrt{E/\\rho}$"],
            formulas=[
                ("Element matrices", r"$$[k]=\frac{AE}{l}\begin{bmatrix}1&-1\\-1&1\end{bmatrix},\quad [m]=\frac{\rho Al}{6}\begin{bmatrix}2&1\\1&2\end{bmatrix}$$", "$A$ = area (m$^2$); $E$ = modulus (Pa); $\\rho$ = density (kg/m$^3$); $l$ = element length (m)"),
                ("Eigenvalue equation", r"$$\big([K]-\omega^2[M]\big)\{\phi\}=0$$", "$\\omega$ = natural circular frequency (rad/s); $\\{\\phi\\}$ = mode shape"),
                ("Exact", r"$$\omega_n=\frac{n\pi}{L}\sqrt{\frac E\rho}$$", "$L$ = bar length (m)")],
            why="Assembling the stiffness and consistent mass matrices and removing the fixed DOF leaves a small eigenvalue problem; the smallest eigenvalue gives the first natural frequency.",
            steps=[
                ("Mesh: nodes 1, 2, 3 at $x=0,1,2$ m; elements $l=1$ m. DOF $u_1,u_2,u_3$ with $u_1=u_3=0$ (fixed). Only $u_2$ is free.", None),
                ("Assemble the global matrices.", r"$$[K]=\frac{AE}{l}\begin{bmatrix}1&-1&0\\-1&2&-1\\0&-1&1\end{bmatrix},\quad [M]=\frac{\rho Al}{6}\begin{bmatrix}2&1&0\\1&4&1\\0&1&2\end{bmatrix}$$"),
                ("Apply $u_1=u_3=0$: keep the middle entry.", r"$$K_{22}=\frac{2AE}{l},\qquad M_{22}=\frac{4\rho Al}{6}=\frac{2\rho Al}{3}$$"),
                ("Eigenvalue equation (one DOF).", r"$$\Big(\frac{2AE}{l}-\omega^2\frac{2\rho Al}{3}\Big)u_2=0\ \Rightarrow\ \omega^2=\frac{3E}{\rho l^2}$$"),
                ("With $l=1$ m.", r"$$\omega_1=\sqrt3\,\sqrt{\frac E\rho}=1.732\sqrt{\frac E\rho}\ \ \text{rad/s}$$"),
                ("Exact value for $L=2$ m.", r"$$\omega_1=\frac\pi2\sqrt{\frac E\rho}=1.5708\sqrt{\frac E\rho}$$"),
                ("Comparison: FE is $10.3\\%$ high (consistent mass always gives an upper bound).", r"$$\frac{1.7321-1.5708}{1.5708}=0.103$$"),
                ("Remark (more elements): 3 elements ($l=2/3$) give $\\omega_1=1.6432\\sqrt{E/\\rho}$ (4.6 % high); 4 elements give $1.6114\\sqrt{E/\\rho}$ (2.6 % high). Lumped mass with 2 elements gives $\\sqrt2=1.414\\sqrt{E/\\rho}$ (below exact).", None)],
            answer="$\\omega_1\\approx\\sqrt3\\sqrt{E/\\rho}=1.732\\sqrt{E/\\rho}$ rad/s (2 elements); exact $\\dfrac\\pi2\\sqrt{E/\\rho}=1.571\\sqrt{E/\\rho}$; error $+10.3\\%$. Frequency $f=\\omega/2\\pi$.",
            checklist=["element $[k]$ and $[m]$", "assembled $[K],[M]$", "boundary conditions $u_1=u_3=0$", "reduced equation and $\\omega^2=3E/(\\rho l^2)$", "numeric coefficient 1.732 with $l=1$ m", "comparison with exact $\\pi/L\\sqrt{E/\\rho}$"],
            assumptions=["Uniform bar, axial vibration; consistent mass matrix.", "$E,\\rho,A$ left as symbols since no numbers are given; the answer is expressed as a multiple of $\\sqrt{E/\\rho}$.", "Two equal elements of 1 m (the minimum for a non-trivial problem)."],
            explain=["With both ends fixed and two elements, only the middle node can move, so there is a single frequency.",
                     "Mass and stiffness both come from integrating over the element; the ratio $K/M$ gives $\\omega^2$.",
                     "FE gives 1.732 versus exact 1.571; adding elements brings it down toward the exact value from above."],
            examTip="Write $[K]$ and $[M]$ with the factors outside, strike rows and columns 1 and 3, then solve the single equation. Slip: using $l=2$ m (whole bar) instead of $l=1$ m.",
            figureHint="Bar of 2 m, nodes 1-2-3, fixed walls at both ends, elements of 1 m. Optionally the exact first mode sin(pi x/L) and the FE piecewise-linear mode."),
        [chk("omega^2 coefficient: K22/M22 with l=1 (E=rho=A=1)", "(2/1)/(4/6)", 3.0, 1e-9),
         chk("omega1 FE (coefficient of sqrt(E/rho))", W2, 1.7320508, 1e-6),
         chk("omega1 exact pi/L", "pi/2", 1.5707963, 1e-6),
         chk("error percent", "(sqrt(3)-pi/2)/(pi/2)*100", 10.27, 0.02),
         chk("3-element FE", W3, 1.6431677, 1e-6)])


U5["23-5a"] = bar_entry("concept", "25-5b", "Same method as 25-5b (April 2025: 'at least two elements'); same data.", 1)
U5["25-5b"] = bar_entry("concept", "23-5a", "Same method as 23-5a (Feb 2023: fixed-fixed 2 m bar).", 2)

# ---------- 23-5c : Hamilton's principle
U5["23-5c"] = ent("u5-t2", "theory", "none", None, "Statement and description of Hamilton's principle.",
    sol(
        asks="State Hamilton's principle and describe how it is used to get the equation of motion for dynamic analysis, ending with $[M]\\{\\ddot d\\}+[K]\\{d\\}=\\{F\\}$.",
        terms=[("Kinetic energy $T$", "$\\tfrac12\\int\\rho\\dot u^2dV$."),
               ("Potential energy $\\Pi$", "Strain energy minus work of external loads, $U-W$."),
               ("Lagrangian", "$L=T-\\Pi$.")],
        formulas=[
            ("Hamilton's principle", r"$$\delta\int_{t_1}^{t_2}(T-\Pi)\,dt=0$$", "$T$ = kinetic energy (J); $\\Pi$ = total potential energy (J); $t_1,t_2$ = two fixed times (s)"),
            ("FE equation of motion", r"$$[M]\{\ddot d\}+[K]\{d\}=\{F\}$$", "$[M]$ = mass matrix; $[K]$ = stiffness matrix; $\\{d\\}$ = nodal displacements; $\\{F\\}$ = nodal loads")],
        why="It is the dynamic counterpart of minimum potential energy: among all motions between two instants $t_1$ and $t_2$ that start and end at the true configurations, the real motion makes the action $\\int(T-\\Pi)dt$ stationary.",
        steps=[
            ("Statement: Of all admissible motions of a system between times $t_1$ and $t_2$, with the configurations at $t_1$ and $t_2$ prescribed (so $\\delta u=0$ there), the actual motion is the one for which the integral $\\int_{t_1}^{t_2}(T-\\Pi)\\,dt$ is stationary.", r"$$\delta\int_{t_1}^{t_2}(T-\Pi)\,dt=0$$"),
            ("Meaning of terms: $T$ kinetic energy, $\\Pi=U-W$ with $U$ strain energy and $W$ work of external forces (including nonconservative terms through $\\delta W$ when present).", None),
            ("Apply in FEM: $u=[N]\\{d(t)\\}$. Then", r"$$T=\tfrac12\{\dot d\}^T[M]\{\dot d\},\quad U=\tfrac12\{d\}^T[K]\{d\},\quad W=\{d\}^T\{F\}$$"),
            ("Vary and integrate the $\\delta\\dot d$ term by parts in time (boundary terms vanish because $\\delta d=0$ at $t_1,t_2$).", r"$$\int_{t_1}^{t_2}\Big(-\{\delta d\}^T[M]\{\ddot d\}-\{\delta d\}^T[K]\{d\}+\{\delta d\}^T\{F\}\Big)dt=0$$"),
            ("Since $\\delta d$ is arbitrary, the bracket must vanish.", r"$$[M]\{\ddot d\}+[K]\{d\}=\{F\}$$"),
            ("Uses: gives equations of motion for bars, beams and 2-D/3-D bodies; with damping, add $[C]\\{\\dot d\\}$ from a dissipation term; for free vibration set $F=0$ and take $\\{d\\}=\\{\\phi\\}e^{i\\omega t}$, giving the eigenvalue problem $([K]-\\omega^2[M])\\{\\phi\\}=0$.", None)],
        answer="Hamilton: $\\delta\\int_{t_1}^{t_2}(T-\\Pi)dt=0$, leading in FEM to $[M]\\{\\ddot d\\}+[K]\\{d\\}=\\{F\\}$.",
        checklist=["statement with conditions at $t_1,t_2$", "definitions of $T$ and $\\Pi$", "FE substitution into energies", "integration by parts in time", "final $[M]\\{\\ddot d\\}+[K]\\{d\\}=\\{F\\}$"],
        assumptions=["Conservative loads for the main derivation; damping added separately."],
        explain=["Statics asks the system to sit at minimum energy; dynamics asks the whole motion to make $T-\\Pi$ stationary over time.",
                 "Fixing the start and end states lets the boundary terms vanish when integrating by parts.",
                 "The result looks like Newton's law $m\\ddot x+kx=F$ but in matrix form for the whole mesh."],
        examTip="State it in words and as a formula, then show the 4-line derivation to $M\\ddot d+Kd=F$.",
        figureHint="Optional: time axis t1 to t2 with the true path and a varied path that meets it at both ends."))

# ---------- 25-5c : eigenvalues, eigenvectors, modal analysis
U5["25-5c"] = ent("u5-t2", "theory", "none", None, "Meaning of eigenvalues/eigenvectors and modal analysis.",
    sol(
        asks="Explain what eigenvalues and eigenvectors mean in vibration analysis and what modal analysis is.",
        terms=[("Eigenvalue", "$\\lambda=\\omega^2$, the square of a natural frequency."),
               ("Eigenvector", "Mode shape $\\{\\phi\\}$, the pattern of motion at that frequency."),
               ("Modal analysis", "Finding natural frequencies and mode shapes (and, with them, the response).")],
        formulas=[
            ("Free vibration", r"$$[M]\{\ddot d\}+[K]\{d\}=\{0\}\ \Rightarrow\ \big([K]-\omega^2[M]\big)\{\phi\}=\{0\}$$", "$\\omega$ = natural circular frequency (rad/s); $\\{\\phi\\}$ = mode shape"),
            ("Frequency equation", r"$$\det\big([K]-\omega^2[M]\big)=0$$", "roots $\\omega_i^2$ are the eigenvalues"),
            ("Orthogonality", r"$$\{\phi_i\}^T[M]\{\phi_j\}=0\ \ (i\ne j)$$", "$i,j$ = mode numbers")],
        why="If a structure is given a displacement and released, it vibrates freely. Assuming $\\{d\\}=\\{\\phi\\}\\sin\\omega t$ turns the equations of motion into a generalized eigenvalue problem. Its solutions tell the structure's natural behaviour independent of the load.",
        steps=[
            ("Free undamped vibration: $[M]\\{\\ddot d\\}+[K]\\{d\\}=0$. Take $\\{d\\}=\\{\\phi\\}\\sin\\omega t$.", r"$$([K]-\omega^2[M])\{\phi\}=0$$"),
            ("A non-trivial solution exists only if the determinant is zero. The roots $\\omega_i^2$ are the eigenvalues: $\\omega_i$ is the $i$th natural frequency; the lowest is the fundamental.", r"$$\det([K]-\omega^2[M])=0$$"),
            ("For each $\\omega_i$ the corresponding $\\{\\phi_i\\}$ is the eigenvector: the mode shape, i.e. the relative displacement pattern in which all nodes oscillate in phase at that frequency. Its magnitude is arbitrary (only the ratios matter, so it is often normalized, e.g. $\\{\\phi\\}^T[M]\\{\\phi\\}=1$).", None),
            ("Properties: for an $n$-DOF system there are $n$ eigenpairs; modes are orthogonal with respect to $[M]$ and $[K]$.", None),
            ("Modal analysis: computing natural frequencies and mode shapes. It is also used for modal superposition, writing the response as $\\{d\\}=\\sum q_i(t)\\{\\phi_i\\}$ so that the coupled equations become $n$ independent single-DOF equations $\\ddot q_i+\\omega_i^2q_i=f_i(t)$.", None),
            ("Uses: avoid resonance (keep forcing frequency away from $\\omega_i$), understand dynamic behaviour, reduce the model by keeping only the lowest few modes, and test against experimental modal analysis.", None)],
        answer="Eigenvalue $=\\omega_i^2$ (natural frequency squared); eigenvector $=$ mode shape $\\{\\phi_i\\}$; modal analysis $=$ finding them and using them (modal superposition) to understand or compute the dynamic response.",
        checklist=["eigenproblem $([K]-\\omega^2[M])\\{\\phi\\}=0$", "eigenvalue = $\\omega^2$", "eigenvector = mode shape with arbitrary scale", "orthogonality", "modal analysis definition and use (resonance, superposition)"],
        assumptions=["Undamped free vibration; linear system."],
        explain=["Every structure has a few special ways of shaking that it prefers; the eigenvalue says how fast, the eigenvector says what shape.",
                 "Modal analysis is just finding those preferred shapes and speeds.",
                 "Once you know them, any complicated vibration is a sum of these simple ones."],
        examTip="Write the eigenproblem first, then say in one line each what $\\omega^2$ and $\\{\\phi\\}$ mean; add one sentence about resonance.",
        figureHint="Sketch the first two mode shapes of a fixed-fixed bar or cantilever with frequencies omega1 < omega2."))

# =====================================================================================
for name, data in (("u3", U3), ("u4", U4), ("u5", U5)):
    d = os.path.join(ROOT, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "pyq-solutions.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
print("written", {k: len(v) for k, v in (("u3", U3), ("u4", U4), ("u5", U5))})
