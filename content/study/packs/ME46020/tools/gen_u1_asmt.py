import json, math, os
from fractions import Fraction as Fr

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units", "u1", "pyq-solutions.assignment.json")
D = {}


def rep(t="none", of=None, note=""):
    return {"type": t, "of": of, "note": note}


def T(t, d):
    return {"t": t, "d": d}


def theory(topic, repeat, asks, points, why, checklist, explain, tip, terms=None, formulas=None, fig=None, assumptions=None):
    s = {"asks": asks, "terms": terms or [], "why": why,
         "steps": [{"say": p[0], "latex": p[1]} if isinstance(p, tuple) else {"say": p} for p in points],
         "answer": "See the numbered points above; write them in this order.",
         "checklist": checklist, "assumptions": assumptions or [], "explain": explain, "examTip": tip}
    if formulas:
        s["formulas"] = formulas
    if fig:
        s["figureHint"] = fig
    return {"topic": topic, "kind": "theory", "repeat": repeat, "solution": s}


# ---------------- theory ----------------
D["a1-01"] = theory("u1-t1", rep(), "Give a one-line definition of model, simulation and prototype, and how they differ.",
    ["1. Model: a simplified mathematical (or physical) representation of a real system that keeps only the features that matter, such as geometry, material law, loads and boundary conditions. In FEM the model is the governing equations plus the idealised geometry.",
     "2. Simulation: running (solving) the model, usually on a computer, to predict how the system behaves under given conditions (loads, time, temperature) without building it.",
     "3. Prototype: an actual physical, working version of the product (full size or scaled) built to test and validate the design and the simulation results.",
     "Link: real system -> model (idealisation) -> simulation (solution) -> prototype test (validation). Simulation is cheap and fast, prototype is costly but closest to reality."],
    "Engineers cannot test every design on the real product, so they first idealise it (model), predict its behaviour by solving the model (simulation), and finally confirm with a built sample (prototype).",
    ["each of the three defined in one clear sentence", "difference or link between them stated", "FEM context mentioned"],
    ["Model is the drawing in equations, simulation is playing it forward, prototype is the real thing you can touch.",
     "FEM sits in the middle: it solves the model numerically, so it is a simulation tool."],
    "Write three numbered definitions, then one line on how they connect.",
    terms=[T("Model", "Idealised mathematical or physical description of a system."), T("Simulation", "Solving the model to predict behaviour."), T("Prototype", "Physical working sample used for testing.")])

D["a1-02"] = theory("u1-t1", rep(), "State the advantages and the limitations of the Finite Element Method.",
    ["Advantages:",
     "1. Handles complex geometry, irregular boundaries and any shape.",
     "2. Handles different materials in one model (composites, layered, non-homogeneous, anisotropic).",
     "3. Handles all kinds of loads and boundary conditions (point, distributed, thermal, dynamic).",
     "4. Element size can vary: fine mesh where stress changes rapidly, coarse mesh elsewhere.",
     "5. Applies to many fields: structural, heat transfer, fluid flow, vibration, electromagnetics, coupled problems.",
     "6. Reduces the number of prototypes and tests, so saves cost and time; easy to modify a design and re-run.",
     "7. Well suited to computer programming and general-purpose software.",
     "Limitations:",
     "1. Gives an approximate answer, not exact; accuracy depends on mesh, element type and shape functions.",
     "2. Needs a computer and good software; large models need much memory and time.",
     "3. Results can be wrong if the model, boundary conditions or material data are wrong (garbage in, garbage out); the user needs experience to judge the results.",
     "4. Mesh preparation and result post-processing can take long.",
     "5. Stress concentration and singularities (sharp corners, point loads) give mesh-dependent results.",
     "6. A separate run is needed for every change of data; there is no closed-form general solution to study parameter trends."],
    "FEM turns one hard continuum problem into many small simple pieces, which is why it is general (the advantages), but the price is that the answer is numerical and only as good as the model and mesh (the limitations).",
    ["at least 4 advantages", "at least 4 limitations", "approximate nature and need for validation mentioned"],
    ["The strength of FEM is generality: shape, material, load and boundary are all handled the same way.", "The weakness is trust: you must check the result with theory, a simpler model or a test."],
    "Write two headed lists, advantages first, and put 'approximate solution' in the limitations.")

D["a1-03"] = theory("u1-t4", rep(), "State and explain the principle of minimum potential energy, with its mathematical form and use.",
    [("1. Statement: of all displacement fields that satisfy the displacement (essential) boundary conditions, the one that also satisfies equilibrium makes the total potential energy a minimum (for a stable system).", ""),
     ("2. Total potential energy is strain energy minus work done by the external loads.", r"$$\Pi = U - W = U + V$$"),
     ("3. Spring of stiffness $k$ with end load $F$ and displacement $u$:", r"$$\Pi=\tfrac12 k u^2 - F u,\qquad \frac{d\Pi}{du}=0\ \Rightarrow\ k u = F$$"),
     ("4. Bar of area $A$, modulus $E$, distributed load $q(x)$ and end load $P$:", r"$$\Pi=\int_0^L \tfrac12 EA\left(\frac{du}{dx}\right)^2dx-\int_0^L q\,u\,dx-P\,u(L)$$"),
     ("5. Several unknowns $u_1,\\dots,u_n$: set each derivative to zero, which gives the equilibrium equations.", r"$$\frac{\partial \Pi}{\partial u_i}=0\ \Rightarrow\ [K]\{u\}=\{F\}$$"),
     "6. Use: it is the basis of the variational (energy) approach to FEM and of the Rayleigh-Ritz method. Assume an approximate displacement field with unknown constants, write $\\Pi$, and minimise it.",
     "7. Because a trial field is more restricted than the real one, the structure looks stiffer, so the approximate displacements are on the lower side (stiffness upper bound)."],
    "Nature picks the configuration with the least energy. Minimising $\\Pi$ is therefore the same as writing equilibrium, but needs only first derivatives of displacement.",
    ["statement with 'kinematically admissible'", "$\\Pi = U - W$", "derivative set to zero giving $[K]\\{u\\}=\\{F\\}$", "small example (spring or bar)"],
    ["A ball in a bowl rests at the lowest point; a structure rests where the total energy is lowest.", "Setting the slope of energy to zero gives the force balance."],
    "Write $\\Pi=U-W$ first, then the spring example, then say 'set $\\partial\\Pi/\\partial u_i=0$'.",
    formulas=[{"name": "Total potential energy", "latex": r"$$\Pi = U - W$$", "where": "$\\Pi$ = total potential energy (J); $U$ = strain energy stored (J); $W$ = work of external loads (J)"}])

D["a1-04"] = theory("u1-t3", rep(), "Define essential and natural boundary conditions and give examples.",
    ["1. Essential (geometric, Dirichlet) boundary condition: specifies the primary variable itself at the boundary (displacement $u$, temperature $T$, slope $\\theta$). It must be imposed on the trial function; it is not produced by the weak form. Example: fixed end of a bar $u(0)=0$; wall at $T(0)=300^\\circ$C.",
     "2. Natural (force, Neumann) boundary condition: specifies the secondary variable, the quantity that appears in the boundary term after integration by parts: axial force $EA\\,du/dx$, heat flux $-k\\,dT/dx$, shear force, bending moment. It is satisfied automatically (in an average sense) by the weak form or by minimising $\\Pi$. Example: free end of a bar $EA\\,du/dx=0$; end force $EA\\,du/dx=P$.",
     "3. Rule: primary variable (the unknown itself, or one derivative lower than the highest in the weak form) = essential; secondary variable (the 'flux' or force conjugate to it) = natural.",
     "4. In FEM the essential conditions are applied to the stiffness equations (rows and columns removed or penalty); natural conditions go into the load vector.",
     "5. In Rayleigh-Ritz the trial function must satisfy the essential conditions; it need not satisfy the natural ones."],
    "After integrating by parts, the weak form has a boundary term made of the secondary variable. Where the primary variable is known that term is not needed; where it is unknown the term is replaced by the given force or flux. That is why one type must be forced and the other comes free.",
    ["both defined with primary/secondary variable", "an example of each", "how each is treated in FEM or Ritz"],
    ["Essential = 'you tell the solution its value'. Natural = 'the solution finds it itself from the equation'.", "Fixed support is essential; free end or applied load is natural."],
    "Give a bar example: $u(0)=0$ essential, $EA\\,u'(L)=P$ natural.")

D["a1-05"] = theory("u1-t3", rep("concept", "23-1b", "weak form also asked in 23-1b and 25-1c"), "Differentiate strong form and weak form of a differential equation.",
    ["1. Strong form: the differential equation as written, e.g. $EA\\,u''+q=0$, with boundary conditions, required to hold at every point of the domain. Needs $u$ to be twice differentiable (high continuity). Exact solutions exist only for simple cases.",
     "2. Weak form: the equation multiplied by a weight (test) function $w$ and integrated over the domain, then integrated by parts, e.g. $\\int EA\\,w'u'\\,dx=\\int w\\,q\\,dx+[w\\,EA\\,u']$. It holds in an integral (average) sense.",
     "3. Differences:",
     "   (a) Derivative order: strong form needs second derivatives, weak form only first, so simpler (linear) shape functions can be used.",
     "   (b) Boundary conditions: in the strong form both kinds are stated separately; in the weak form natural BCs are built in, only essential BCs are imposed on $u$.",
     "   (c) Satisfaction: strong form point by point; weak form on average over the domain.",
     "   (d) Solution: weak form is equivalent to the strong form for smooth solutions, but allows approximate solutions to be built from piecewise functions.",
     "   (e) Use: weak form leads directly to symmetric stiffness matrices; it is the starting point of Galerkin FEM."],
    "Weakening the equation by integration by parts moves one derivative from the unknown to the weight function, which is exactly what makes simple piecewise polynomial elements legitimate.",
    ["strong form = point-wise differential equation", "weak form = weighted integral with integration by parts", "at least three differences", "natural BC enters weak form"],
    ["Strong: 'true at every single point'. Weak: 'true when averaged against every test function'.", "Fewer derivatives needed means easier elements."],
    "Show one example of both forms of the same equation side by side.")

D["a1-06"] = theory("u1-t2", rep("concept", "23-1b", "weighted residual technique"), "Name the residual (weighted residual) techniques used to solve a differential equation.",
    ["Idea: substitute a trial function $\\hat y=\\sum a_i\\phi_i$ in the equation $L(y)=f$; the leftover is the residual $R(x)$. Force a weighted integral of $R$ to be zero: $\\int W_i\\,R\\,dx=0$. The methods differ only in the choice of $W_i$.",
     "1. Point collocation: $W_i=\\delta(x-x_i)$, so $R(x_i)=0$ at chosen points.",
     "2. Subdomain method: $W_i=1$ on a subdomain and 0 elsewhere, so $\\int_{\\text{subdomain }i}R\\,dx=0$.",
     "3. Least squares method: minimise $\\int R^2dx$, i.e. $W_i=\\partial R/\\partial a_i$.",
     "4. Galerkin method: $W_i=\\phi_i$, the same functions used in the trial solution.",
     "5. (Also named: method of moments, $W_i=x^{i}$; Galerkin gives the same equations as Rayleigh-Ritz when the problem has a functional.)"],
    "All of them ask the residual to vanish 'on average' in a different way; with n unknown constants you need n such conditions.",
    ["four standard methods named", "weight function of each", "general condition $\\int W R\\,dx=0$"],
    ["The trial solution is never exact, so some error (residual) always remains. These methods choose the constants to make that error as small as possible in a chosen sense."],
    "List the four with their weight function in one line each.")

D["a1-07"] = theory("u1-t1", rep(), "Explain numerical error and modelling error.",
    ["1. Modelling error: difference between the real physical system and the mathematical model. It comes from idealisations and assumptions: 1-D or 2-D instead of 3-D, linear material, perfect supports, simplified loads, ignored friction or imperfections, wrong material data. It exists even if the model is solved exactly. Reduced by a better model; detected by validating against experiment.",
     "2. Numerical error: difference between the exact solution of the mathematical model and the computed FEM solution. Sources: discretisation error (the field is approximated by polynomials over finite elements), round-off in computer arithmetic, numerical integration error, solver or iteration tolerance. Reduced by mesh refinement, higher-order elements and better solvers; detected by a convergence study.",
     "3. Total error = modelling error + numerical error. Verification checks the numerical error (are we solving the equations right); validation checks the modelling error (are we solving the right equations)."],
    "Two different gaps stand between reality and the computer number: reality to model (modelling error), and model to computed answer (numerical error). Refining the mesh only attacks the second.",
    ["both errors defined", "sources of each", "how to reduce each"],
    ["Wrong model solved perfectly is still wrong; right model solved coarsely is only approximately right."],
    "Mention mesh refinement for numerical error and experimental validation for modelling error.")

D["a1-08"] = theory("u1-t1", rep(), "Name and describe the different approaches for formulating the finite element equations.",
    ["1. Direct approach: element stiffness is obtained from physical reasoning and equilibrium (force-displacement of a spring, $F=ku$). Limited to simple elements (springs, bars, trusses) but gives the idea of assembly.",
     "2. Variational (energy) approach: use a functional such as total potential energy $\\Pi$; the equations come from $\\partial\\Pi/\\partial u_i=0$ (minimum potential energy, Rayleigh-Ritz). Works when a functional exists (structural problems).",
     "3. Weighted residual approach: work directly from the differential equation, make the weighted residual zero (collocation, subdomain, least squares, Galerkin). Most general, applies to problems with no functional (heat, fluid).",
     "4. (Some books add the energy balance approach: first law of thermodynamics, used for thermal problems.)"],
    "Direct is the simplest idea, variational and weighted residual are the general tools. All three end with the same form $[K]\\{u\\}=\\{F\\}$.",
    ["direct, variational and weighted residual named", "one line on each", "which is general"],
    ["Direct: balance forces. Variational: minimise energy. Weighted residual: shrink the error of the differential equation."],
    "Three numbered points; say all lead to $[K]\\{u\\}=\\{F\\}$.")

D["a1-09"] = theory("u1-t1", rep(), "Why is the variational approach useful in structural FEM?",
    ["Reading: the question prints 'vibrational'; it is taken as the variational (energy) approach.",
     "1. Structural problems have a natural functional, the total potential energy $\\Pi=U-W$; its stationary value gives equilibrium.",
     "2. Needs only first derivatives of displacement, so low-order (linear) elements and continuity $C^0$ are enough; the differential equation need not be written.",
     "3. Natural boundary conditions (loads, free ends) are included automatically; only displacement conditions must be imposed.",
     "4. Gives symmetric, positive-definite stiffness matrices, which are easy and economical to solve.",
     "5. Gives a physical bound: with a restricted displacement field the model is stiffer, so strain energy and stiffness are bounded and results converge monotonically as the mesh is refined.",
     "6. One framework handles bars, beams, trusses, plates and solids; Rayleigh-Ritz is the same method applied over the whole domain."],
    "Energy is a single scalar, so a whole structure reduces to minimising one function of nodal unknowns, which is easier than satisfying many differential equations.",
    ["functional $\\Pi$ named", "lower continuity needed", "natural BCs automatic", "symmetric stiffness matrix"],
    ["You minimise one number instead of solving a differential equation."],
    "State that 'vibrational' was read as 'variational' only if the examiner asks; just answer variational.",
    assumptions=["The question printed 'vibrational'; read as 'variational'."])

D["a1-14"] = theory("u1-t1", rep(), "Define element, node, discretization, degree of freedom and shape (interpolation) function.",
    ["1. Element: a small simple piece (line, triangle, quadrilateral, tetrahedron, brick) into which the body is divided; the field is approximated inside it.",
     "2. Node: a point on an element (usually at corners, sometimes mid-side) where elements connect and where the unknowns are computed.",
     "3. Discretization: dividing the continuous body into a finite number of elements joined at nodes (the mesh), so an infinite-DOF problem becomes a finite one.",
     "4. Degree of freedom (DOF): an independent unknown at a node, such as displacement in x or y, rotation or temperature. DOF of the system = nodes x DOF per node.",
     "5. Shape (interpolation) function $N_i(x)$: a function that gives the field inside an element from its nodal values, $u(x)=\\sum N_i u_i$, with $N_i=1$ at node $i$ and $0$ at the others, and $\\sum N_i=1$."],
    "These five words are the vocabulary of FEM: elements joined at nodes, each node carrying DOF, and shape functions telling how the field varies in between.",
    ["each defined briefly", "$u=\\sum N_iu_i$", "$N_i=1$ at own node, 0 at others"],
    ["Mesh = elements + nodes. Unknowns = DOF at nodes. Shape functions = how to fill in between nodes."],
    "Give the 2-node bar $N_1=1-x/L$, $N_2=x/L$ as example of shape function.")

D["a1-15"] = theory("u1-t1", rep(), "Write down the basic steps involved in the Finite Element Method.",
    ["1. Discretise the domain: divide the body into elements and nodes; number them.",
     "2. Select the interpolation (displacement) model: choose shape functions, $u=\\sum N_iu_i$.",
     "3. Derive the element equations: element stiffness matrix $[k]$ and load vector $\\{f\\}$, by direct, variational or weighted residual approach.",
     "4. Assemble the element equations into the global system $[K]\\{u\\}=\\{F\\}$.",
     "5. Apply boundary conditions (supports, prescribed loads).",
     "6. Solve for the nodal unknowns (displacements, temperatures).",
     "7. Post-process: compute strains, stresses, heat flows, reactions; check and interpret the results."],
    "FEM always follows the same pipeline: split, approximate inside each piece, write each piece's equation, join them, fix supports, solve, then compute the secondary results.",
    ["discretisation", "interpolation model", "element matrices", "assembly", "boundary conditions", "solution", "stresses and results"],
    ["Everything specific to the problem is in step 3; the other steps are the same for any problem."],
    "Number the seven steps in this order; the order is what is marked.")

D["a1-16"] = theory("u1-t1", rep(), "Explain the basic principle of discretizing a domain in FEM and why this step is crucial.",
    ["1. Principle: replace the continuous body (infinite points, infinite unknowns) by a finite number of simple elements connected at nodes; the field inside each element is approximated by shape functions in terms of the nodal values.",
     "2. Guidelines: use finer elements where the field changes rapidly (stress concentration, holes, fillets), coarser elsewhere; keep element shapes regular (avoid very thin or distorted elements); put nodes at load points, supports and material changes; use symmetry.",
     "3. Why crucial: (a) it fixes the number of unknowns, so the problem becomes solvable by matrix algebra; (b) mesh size and element type decide accuracy; error falls as the mesh is refined and the solution converges to the exact one; (c) a poor mesh gives wrong or misleading results even with a correct model; (d) it governs computation time and memory, so a good balance of accuracy and cost is needed; (e) it lets complex geometry and mixed materials be represented."],
    "Accuracy, cost and even the correctness of the result all depend on how the body is cut into elements.",
    ["continuous to finite elements and nodes", "mesh refinement where gradients are high", "link to accuracy and convergence"],
    ["The mesh is the model's resolution, like the pixels of a picture."],
    "Mention convergence with mesh refinement and finer mesh near stress concentrations.")

D["a1-17"] = theory("u1-t1", rep(), "What is the purpose of the interpolation model in the finite element method?",
    ["1. The interpolation (displacement) model assumes how the unknown field varies inside an element, as a polynomial in the nodal values: $u(x)=\\sum N_i(x)\\,u_i$.",
     "2. Purpose: (a) to express the field at any point of the element through a few nodal unknowns, so a continuous field has finitely many DOF; (b) to give strain $\\varepsilon=\\mathrm d u/\\mathrm d x=[B]\\{u\\}$ and stress from the nodal values; (c) to derive the element stiffness $[k]=\\int [B]^T[D][B]\\,dV$ and the load vector; (d) to ensure continuity between elements (compatibility) so no gaps or overlaps arise.",
     "3. Requirements for convergence: continuity inside and across elements, ability to represent rigid-body motion and constant strain, completeness of the polynomial.",
     "4. Accuracy of the solution depends on the order of the assumed polynomial (linear, quadratic, cubic)."],
    "FEM never solves for the field everywhere; it solves for nodal values and uses the interpolation model to rebuild the field between nodes.",
    ["$u=\\sum N_iu_i$", "gives strain and stiffness", "compatibility and convergence requirements"],
    ["Interpolation = connecting the dots, with a polynomial chosen on purpose."],
    "Write $u=[N]\\{u\\}$ and $\\varepsilon=[B]\\{u\\}$ and say these lead to $[k]$.")

D["a1-25"] = theory("u1-t1", rep(), "Summarise what has been learned so far in Finite Element Analysis (ME46020).",
    ["1. Basics: model, simulation, prototype; FEM steps (discretise, interpolation model, element matrices, assemble, boundary conditions, solve, post-process); element, node, DOF, shape function; modelling and numerical error; advantages and limitations; direct, variational and weighted residual approaches.",
     "2. Approximate methods: weighted residual methods (point collocation, subdomain, least squares, Galerkin) on a trial function $\\hat y=\\sum a_i\\phi_i$ with $\\int WR\\,dx=0$; strong form to weak form by integration by parts; essential (primary) and natural (secondary) boundary conditions.",
     "3. Energy methods: total potential energy $\\Pi=U-W$, principle of minimum potential energy, Rayleigh-Ritz method applied to springs and bars, $\\partial\\Pi/\\partial a_i=0$ giving $[K]\\{u\\}=\\{F\\}$.",
     "4. 1-D elements: linear and quadratic shape functions, bar element $[k]=\\dfrac{AE}{L}\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}$, load vector, assembly, stepped bars, self-weight, stress; spring assemblies; 1-D heat conduction and torsion elements as analogues of the bar.",
     "5. Skills gained: formulating a problem from first principles, assembling global matrices, applying boundary conditions, solving for displacements and recovering reactions and stresses, and judging the accuracy of approximate results."],
    "The course builds one idea in layers: approximate the field with simple functions, make an error measure (residual or energy) vanish, and get a matrix equation $[K]\\{u\\}=\\{F\\}$.",
    ["units I and II topics covered in order", "key formulas", "common thread $[K]\\{u\\}=\\{F\\}$"],
    ["Every method here is a different way of getting the same stiffness equation."],
    "This is an open question; keep it to a short numbered summary of the topics covered so far.",
    assumptions=["Open question; the summary covers Units I and II (assignment scope) only."])

# ---------------- worked ----------------
# a1-10
r = lambda: None
a10 = Fr(-(Fr(5, 2) / 3 + 2) / (2 * Fr(5, 2) ** 3 - 2 * Fr(5, 2) ** 2 + 5 * Fr(5, 2)))
assert a10 == Fr(-34, 375)
D["a1-10"] = {"topic": "u1-t2", "kind": "numerical", "repeat": rep("concept", "25-1a", "point collocation on a 2nd-order ODE with Dirichlet BCs, same method as 25-1a"),
 "solution": {
  "asks": "Find an approximate solution of the ODE by the point collocation method: assume a trial function that satisfies both boundary conditions, then force the residual to be zero at as many points as there are unknowns.",
  "terms": [T("Residual", "$R(x)$ = left side of the ODE after putting the trial function in; zero for the exact solution."), T("Point collocation", "Weight function is a Dirac delta, so $R(x_i)=0$ at chosen points $x_i$.")],
  "given": [r"$x^3u''-x\,u'+2=0,\ 1<x<4$", "$u(1)=1,\\ u(4)=0$"],
  "find": ["approximate $u(x)$ by point collocation"],
  "formulas": [{"name": "Point collocation", "latex": r"$$\int W_iR\,dx=0,\ W_i=\delta(x-x_i)\ \Rightarrow\ R(x_i)=0$$", "where": "$R$ = residual; $x_i$ = collocation point; one point per unknown constant"}],
  "why": "A trial function with one free constant $a$ cannot satisfy the ODE everywhere, so we demand the residual be exactly zero at one chosen point; that gives one equation for $a$.",
  "steps": [
   {"say": "The printed equation mixes $y$ and $u$; both are taken as the same unknown $u$ and the first derivative term is $x\\,du/dx$."},
   {"say": "Trial function: a straight line through the end values plus a term that vanishes at both ends, so $u(1)=1$ and $u(4)=0$ hold for any $a$.", "latex": r"$$\hat u=1-\frac{x-1}{3}+a(x-1)(x-4)$$"},
   {"say": "Derivatives.", "latex": r"$$\hat u'=-\frac13+a(2x-5),\qquad \hat u''=2a$$"},
   {"say": "Residual.", "latex": r"$$R=x^3(2a)-x\left[-\tfrac13+a(2x-5)\right]+2=a\,(2x^3-2x^2+5x)+\frac{x}{3}+2$$"},
   {"say": "One unknown, so one collocation point: take the mid-point $x=2.5$ and set $R=0$.", "latex": r"$$a(31.25-12.5+12.5)+\frac{2.5}{3}+2=0\ \Rightarrow\ 31.25\,a=-2.8333$$"},
   {"say": "Solve for $a$.", "latex": r"$$a=-\frac{2.8333}{31.25}=-\frac{34}{375}=-0.09067$$"},
   {"say": "Substitute and expand.", "latex": r"$$\hat u(x)=1-\frac{x-1}{3}-\frac{34}{375}(x-1)(x-4)=\frac{364+45x-34x^2}{375}$$"},
   {"say": "Check: $\\hat u(1)=375/375=1$, $\\hat u(4)=(364+180-544)/375=0$, and $\\hat u(2.5)=264/375=0.704$."}],
  "answer": "$\\hat u(x)=\\dfrac{364+45x-34x^2}{375}=1-\\dfrac{x-1}{3}-0.09067(x-1)(x-4)$; $\\hat u(2.5)=0.704$.",
  "checklist": ["trial function satisfies both BCs", "residual formed correctly", "collocation point stated and $R=0$ there", "value of $a$", "final $\\hat u(x)$"],
  "assumptions": ["Printed equation mixes y and u; treated as one unknown u with the term $x\\,du/dx$.", "One-parameter trial function and the collocation point at the mid-point $x=2.5$ (the question names no point); another point gives a different $a$."],
  "explain": ["Straight line fixes the end values; the bubble term $(x-1)(x-4)$ adds curvature without disturbing them.", "Collocation just says: make the equation exactly true at one point."],
  "examTip": "Say which point you collocate at and why; show that BCs hold before computing the residual.",
  "figureHint": "Sketch $\hat u$ over $1<x<4$ from 1 down to 0, lying above the straight line (because $a<0$ and $(x-1)(x-4)<0$); mark $\hat u(2.5)=0.704$ against the line value 0.5."},
 "check": [
  {"name": "a from R(2.5)=0", "py": "-(2.5/3+2)/(2*2.5**3-2*2.5**2+5*2.5)", "expect": -0.0906667, "tol": 1e-6},
  {"name": "a as fraction", "py": "-34/375", "expect": -0.0906667, "tol": 1e-6},
  {"name": "u(2.5)", "py": "(364+45*2.5-34*2.5**2)/375", "expect": 0.704, "tol": 1e-6},
  {"name": "u(1)", "py": "(364+45*1-34*1)/375", "expect": 1.0, "tol": 1e-9},
  {"name": "u(4)", "py": "(364+45*4-34*16)/375", "expect": 0.0, "tol": 1e-9}]}

# a1-11
e = math.e
a11a = 15 * (e - 3) / 7
D["a1-11"] = {"topic": "u1-t2", "kind": "numerical", "repeat": rep("concept", "25-1b", "Galerkin with polynomial trial function, as 23-1a and 25-1b"),
 "solution": {
  "asks": "Solve two ODEs by Galerkin's method: the weight function is the same function as in the trial solution.",
  "terms": [T("Galerkin method", "Weight function $W=\\phi$, the trial-function shape; $\\int \\phi\\,R\\,dx=0$.")],
  "given": [r"(1) $y''-4y=e^x,\ 0\le x\le1,\ y(0)=y(1)=0$, trial $\hat y=a\,x(1-x)$", r"(2) $y'+3y=x^2,\ 0\le x\le1,\ y(0)=0$"],
  "find": ["constant $a$ and $\\hat y(x)$ in each part"],
  "formulas": [{"name": "Galerkin", "latex": r"$$\int_0^1 \phi_i\,R\,dx=0,\quad \hat y=\sum a_i\phi_i$$", "where": "$R$ = residual; $\\phi_i$ = basis function of the trial solution"}],
  "why": "With $\\hat y=a\\phi$ the residual cannot vanish everywhere, so we make it orthogonal to $\\phi$; that gives exactly one equation for the one constant $a$.",
  "steps": [
   {"say": "Part 1. Trial function $\\hat y=a(x-x^2)$ already satisfies $y(0)=y(1)=0$. Derivative: $\\hat y''=-2a$.", "latex": r"$$R=\hat y''-4\hat y-e^x=-2a-4a\,x(1-x)-e^x$$", "part": "(1)"},
   {"say": "Weight $W=x(1-x)$; integrate over 0 to 1.", "latex": r"$$\int_0^1 x(1-x)\left[-2a-4a\,x(1-x)-e^x\right]dx=0$$", "part": "(1)"},
   {"say": "Integrals needed: $\\int x(1-x)dx=\\tfrac16$, $\\int x^2(1-x)^2dx=\\tfrac1{30}$, $\\int x(1-x)e^xdx=3-e$.", "latex": r"$$-\frac{2a}{6}-\frac{4a}{30}-(3-e)=0\ \Rightarrow\ -\frac{7}{15}a=3-e$$", "part": "(1)"},
   {"say": "Solve.", "latex": r"$$a=\frac{15(e-3)}{7}=-0.6037,\qquad \hat y=-0.6037\,x(1-x)$$", "part": "(1)"},
   {"say": "Part 2. A one-term trial function satisfying $y(0)=0$: $\\hat y=a x$, so $\\hat y'=a$. Weight $W=x$.", "latex": r"$$R=a+3ax-x^2$$", "part": "(2)"},
   {"say": "Galerkin condition.", "latex": r"$$\int_0^1 x\,(a+3ax-x^2)\,dx=\frac a2+a-\frac14=0\ \Rightarrow\ a=\frac16$$", "part": "(2)"},
   {"say": "Result.", "latex": r"$$\hat y=\frac{x}{6}$$", "part": "(2)"}],
  "answer": "(1) $a=15(e-3)/7=-0.6037$, $\\hat y=-0.6037\\,x(1-x)$ (so $\\hat y(0.5)=-0.1509$). (2) $a=1/6$, $\\hat y=x/6$.",
  "checklist": ["trial function satisfies BCs", "residual formed", "weight function = trial basis function", "integrals evaluated correctly", "values of $a$ and $\\hat y$"],
  "assumptions": ["Part 2 has no hint; a one-term trial function $\\hat y=ax$ is assumed (satisfies $y(0)=0$)."],
  "explain": ["Galerkin = weight equals the trial shape.", "Part 1 uses the given hint; part 2 is the simplest function that obeys $y(0)=0$."],
  "examTip": "Write the weight function explicitly and keep the integrals visible; $\\int x(1-x)e^xdx=3-e$ is the usual slip.",
  "figureHint": "None needed."},
 "check": [
  {"name": "a part 1", "py": "15*(exp(1)-3)/7", "expect": a11a, "tol": 1e-6},
  {"name": "y(0.5) part 1", "py": "15*(exp(1)-3)/7*0.25", "expect": a11a * 0.25, "tol": 1e-6},
  {"name": "part 1 condition", "py": "-7*(15*(exp(1)-3)/7)/15-(3-exp(1))", "expect": 0.0, "tol": 1e-9},
  {"name": "a part 2", "py": "0.25/1.5", "expect": 1 / 6, "tol": 1e-9}]}

# a1-12
D["a1-12"] = {"topic": "u1-t2", "kind": "numerical", "repeat": rep(),
 "solution": {
  "asks": "Approximate the solution of the ODE with the Least-Squares method using $\\hat y=ax$: choose $a$ to minimise the integral of the squared residual.",
  "terms": [T("Least squares method", "Minimise $I=\\int R^2dx$; equivalent to weight $W=\\partial R/\\partial a$.")],
  "given": [r"$y'+2y=x^2,\ 0\le x\le1,\ y(0)=0$", r"$\hat y=ax$"],
  "find": ["$a$ and $\\hat y(x)$"],
  "formulas": [{"name": "Least squares", "latex": r"$$I(a)=\int_0^1R^2dx,\quad \frac{dI}{da}=2\int_0^1R\,\frac{\partial R}{\partial a}\,dx=0$$", "where": "$R$ = residual; $a$ = unknown constant"}],
  "why": "The residual measures the error of the trial function; making its squared area as small as possible gives the best constant $a$ in the least-squares sense.",
  "steps": [
   {"say": "The trial function satisfies $\\hat y(0)=0$. $\\hat y'=a$.", "latex": r"$$R=\hat y'+2\hat y-x^2=a(1+2x)-x^2,\qquad \frac{\partial R}{\partial a}=1+2x$$"},
   {"say": "Condition $\\int_0^1R\\,\\partial R/\\partial a\\,dx=0$.", "latex": r"$$\int_0^1(1+2x)\left[a(1+2x)-x^2\right]dx=0$$"},
   {"say": "Integrals: $\\int_0^1(1+2x)^2dx=\\tfrac{13}{3}$, $\\int_0^1(1+2x)x^2dx=\\tfrac13+\\tfrac12=\\tfrac56$.", "latex": r"$$\frac{13}{3}a-\frac56=0\ \Rightarrow\ a=\frac{5}{26}=0.1923$$"},
   {"say": "Result.", "latex": r"$$\hat y=\frac{5}{26}x=0.1923\,x$$"}],
  "answer": "$a=5/26=0.1923$, so $\\hat y(x)=0.1923\\,x$.",
  "checklist": ["residual written", "$\\partial R/\\partial a$ as weight", "both integrals", "value of $a$", "final $\\hat y$"],
  "assumptions": [],
  "explain": ["Pick the constant so the leftover error, squared and summed over the interval, is smallest."],
  "examTip": "Do not forget the factor of 2 cancels; write $\\int R\\,\\partial R/\\partial a\\,dx=0$.",
  "figureHint": "None needed."},
 "check": [
  {"name": "a", "py": "(1/3+1/2)/(13/3)", "expect": 5 / 26, "tol": 1e-9},
  {"name": "int (1+2x)^2", "py": "(27-1)/6", "expect": 13 / 3, "tol": 1e-9},
  {"name": "a numeric", "py": "5/26", "expect": 0.192308, "tol": 1e-6}]}

# a1-13
D["a1-13"] = {"topic": "u1-t2", "kind": "numerical", "repeat": rep(),
 "solution": {
  "asks": "Solve the boundary value problem with the subdomain method: assume a trial function satisfying both BCs and make the integral of the residual over each subdomain zero.",
  "terms": [T("Subdomain method", "Weight is 1 on subdomain $i$ and 0 elsewhere: $\\int_{\\Omega_i}R\\,dx=0$.")],
  "given": [r"$y''+y=x,\ 0\le x\le1,\ y(0)=y(1)=0$"],
  "find": ["approximate $y(x)$"],
  "formulas": [{"name": "Subdomain", "latex": r"$$\int_{x_{i}}^{x_{i+1}}R\,dx=0$$", "where": "$R$ = residual; $[x_i,x_{i+1}]$ = $i$-th subdomain, one per unknown constant"}],
  "why": "Requiring the residual to integrate to zero over a piece of the domain makes the error cancel on average there; one unknown needs one subdomain, the whole interval.",
  "steps": [
   {"say": "Trial function with one constant that satisfies both BCs.", "latex": r"$$\hat y=a\,x(1-x),\qquad \hat y''=-2a$$"},
   {"say": "Residual.", "latex": r"$$R=\hat y''+\hat y-x=-2a+a\,x(1-x)-x$$"},
   {"say": "One unknown, so one subdomain: the whole interval $0\\le x\\le1$.", "latex": r"$$\int_0^1\left[-2a+a(x-x^2)-x\right]dx=-2a+a\left(\tfrac12-\tfrac13\right)-\tfrac12=-\frac{11}{6}a-\frac12=0$$"},
   {"say": "Solve.", "latex": r"$$a=-\frac{3}{11}=-0.2727,\qquad \hat y=-\frac{3}{11}x(1-x)$$"},
   {"say": "Check against the exact solution $y=x-\\sin x/\\sin1$: at $x=0.5$ exact $=-0.0697$, approximate $=-0.0682$."}],
  "answer": "$\\hat y(x)=-\\dfrac{3}{11}\\,x(1-x)=-0.2727\\,x(1-x)$; $\\hat y(0.5)=-0.0682$ (exact $-0.0697$).",
  "checklist": ["trial function satisfies BCs", "residual", "subdomain integral over the chosen interval", "value of $a$", "final $\\hat y$"],
  "assumptions": ["One-parameter trial function $a\\,x(1-x)$ (the question gives none) and a single subdomain $[0,1]$."],
  "explain": ["With one unknown the only subdomain is the whole interval, so the method says: total residual area is zero."],
  "examTip": "State the trial function and the number of subdomains you use.",
  "figureHint": "None needed."},
 "check": [
  {"name": "a", "py": "-0.5/(2-(1/2-1/3))", "expect": -3 / 11, "tol": 1e-9},
  {"name": "y(0.5)", "py": "-3/11*0.25", "expect": -0.0681818, "tol": 1e-6},
  {"name": "exact y(0.5)", "py": "0.5-sin(0.5)/sin(1)", "expect": -0.0697470, "tol": 1e-6}]}

# a1-19  (generic symbols; numeric example for checks)
D["a1-19"] = {"topic": "u1-t4", "kind": "numerical", "repeat": rep("concept", "23-2b", "Rayleigh-Ritz on a bar, same method as the self-weight bar in 23-2b"),
 "solution": {
  "asks": "For a bar fixed at $x=0$ and free at $x=L$ under a uniform axial load, assume a displacement polynomial with unknown constants, write the total potential energy, minimise it, and give the displacement field.",
  "terms": [T("Rayleigh-Ritz", "Assume $\\hat u=\\sum a_i\\phi_i$ obeying the essential BCs, form $\\Pi(a_i)$, set $\\partial\\Pi/\\partial a_i=0$."), T("Admissible field", "A trial displacement that satisfies $u(0)=0$.")],
  "given": ["bar fixed at $x=0$, free at $x=L$", "uniform axial load $q$ (force per unit length, N/m) along $+x$", "axial rigidity $EA$ constant"],
  "find": ["total potential energy $\\Pi$", "approximate displacement field $u(x)$"],
  "formulas": [{"name": "Total potential energy of the bar", "latex": r"$$\Pi=\int_0^L\tfrac12EA\left(\frac{du}{dx}\right)^2dx-\int_0^Lq\,u\,dx$$", "where": "$E$ = modulus (Pa); $A$ = area (m^2); $q$ = load per unit length (N/m); $u$ = axial displacement (m); $L$ = length (m)"}],
  "why": "The true displacement is the one that makes the total potential energy a minimum; restricting $u$ to a polynomial with a few constants turns the minimisation into ordinary calculus.",
  "steps": [
   {"say": "Essential BC: $u(0)=0$. Free end has natural BC $EA\\,u'(L)=0$ (needs no enforcement). Trial function with two constants:", "latex": r"$$\hat u=a_1x+a_2x^2,\qquad \hat u'=a_1+2a_2x$$"},
   {"say": "Strain energy.", "latex": r"$$U=\tfrac12EA\int_0^L(a_1+2a_2x)^2dx=\tfrac12EA\left(a_1^2L+2a_1a_2L^2+\tfrac43a_2^2L^3\right)$$"},
   {"say": "Work of the load.", "latex": r"$$W=\int_0^Lq(a_1x+a_2x^2)dx=q\left(\tfrac{a_1L^2}{2}+\tfrac{a_2L^3}{3}\right)$$"},
   {"say": "Total potential energy.", "latex": r"$$\Pi=EA\left(\tfrac12a_1^2L+a_1a_2L^2+\tfrac23a_2^2L^3\right)-q\left(\tfrac{a_1L^2}{2}+\tfrac{a_2L^3}{3}\right)$$"},
   {"say": "Minimise.", "latex": r"$$\frac{\partial\Pi}{\partial a_1}=EA(a_1L+a_2L^2)-\frac{qL^2}{2}=0,\qquad \frac{\partial\Pi}{\partial a_2}=EA\left(a_1L^2+\tfrac43a_2L^3\right)-\frac{qL^3}{3}=0$$"},
   {"say": "Solve the two equations (eliminate $a_1$: second minus $L$ times first gives $\\tfrac13EA\\,a_2L^3=-\\tfrac16qL^3$).", "latex": r"$$a_2=-\frac{q}{2EA},\qquad a_1=\frac{qL}{EA}$$"},
   {"say": "Displacement field.", "latex": r"$$\hat u(x)=\frac{q}{EA}\left(Lx-\frac{x^2}{2}\right)=\frac{q\,x\,(2L-x)}{2EA}$$"},
   {"say": "Values: tip displacement and the minimum potential energy.", "latex": r"$$u(L)=\frac{qL^2}{2EA},\qquad \Pi_{\min}=-\frac{q^2L^3}{6EA}$$"},
   {"say": "This agrees with the exact solution of $EA\\,u''+q=0$, because the exact field is itself quadratic. A one-term trial $\\hat u=a_1x$ would give $a_1=qL/(2EA)$, $\\Pi=-q^2L^3/(8EA)$, tip $qL^2/(2EA)$ is then $qL^2/(2EA)$ but with a linear (constant-strain) field."}],
  "answer": "$\\Pi=EA\\left(\\tfrac12a_1^2L+a_1a_2L^2+\\tfrac23a_2^2L^3\\right)-q\\left(\\tfrac{a_1L^2}{2}+\\tfrac{a_2L^3}{3}\\right)$; $\\hat u(x)=\\dfrac{q}{EA}\\left(Lx-\\dfrac{x^2}{2}\\right)$, $u(L)=\\dfrac{qL^2}{2EA}$, $\\Pi_{\\min}=-\\dfrac{q^2L^3}{6EA}$.",
  "checklist": ["$u(0)=0$ imposed on the trial function", "$U$ and $W$ written", "$\\Pi$ as a function of $a_1,a_2$", "$\\partial\\Pi/\\partial a_i=0$", "final $u(x)$ and $u(L)$"],
  "assumptions": ["The figure shows an arrow load along the whole length; it is taken as uniform intensity $q$ (N/m) with constant $EA$, no numbers given so the answer is symbolic.", "Two-term polynomial trial function (it contains the exact solution)."],
  "explain": ["The load pulls the free end the most, so displacement grows with $x$ but its slope (strain) falls to zero at the free end, which is why the $x^2$ term is negative.", "Because the exact answer is a parabola, Ritz with two terms hits it exactly."],
  "examTip": "Write $U$ and $W$ separately, then $\\Pi$, then two derivative equations. Do not forget $u(0)=0$.",
  "figureHint": "Sketch the bar fixed on the left, arrows along it, and the parabola $u(x)$ rising from 0 with a horizontal tangent at $x=L$."},
 "check": [
  {"name": "a1 (q=100,L=2,EA=500)", "py": "100*2/500", "expect": 0.4, "tol": 1e-9},
  {"name": "a2", "py": "-100/(2*500)", "expect": -0.1, "tol": 1e-9},
  {"name": "Pi at a1,a2", "py": "500*(0.5*0.4**2*2+0.4*(-0.1)*2**2+2/3*0.1**2*2**3)-100*(0.4*2**2/2+(-0.1)*2**3/3)", "expect": -26.6667, "tol": 1e-3},
  {"name": "Pi min formula", "py": "-100**2*2**3/(6*500)", "expect": -26.6667, "tol": 1e-3},
  {"name": "dPi/da1 = 0", "py": "500*(0.4*2+(-0.1)*2**2)-100*2**2/2", "expect": 0.0, "tol": 1e-9},
  {"name": "dPi/da2 = 0", "py": "500*(0.4*2**2+4/3*(-0.1)*2**3)-100*2**3/3", "expect": 0.0, "tol": 1e-9}]}
# fix the sloppy last step wording of a1-19 (one-term trial)
D["a1-19"]["solution"]["steps"][-1] = {"say": "Remark: this equals the exact solution of $EA\\,u''+q=0$, since the exact field is itself quadratic. A one-term trial $\\hat u=a_1x$ would give $a_1=qL/(2EA)$, $\\Pi=-q^2L^3/(8EA)$, a poorer result with a constant-strain field."}

# a1-21
K = [[902, -300, -302], [-300, 860, -560], [-302, -560, 1312]]
F = [-5000, 0, 30000]


def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


det = det3(K)
nums = []
for j in range(3):
    M = [row[:] for row in K]
    for i in range(3):
        M[i][j] = F[i]
    nums.append(det3(M))
u = [Fr(n, det) for n in nums]
assert det == 436890000 and nums == [8758000000, 15058000000, 18433000000], (det, nums)
uf = [float(v) for v in u]
for i in range(3):
    assert abs(sum(K[i][j] * uf[j] for j in range(3)) - F[i]) < 1e-6
Pi = 0.5 * sum(uf[i] * K[i][j] * uf[j] for i in range(3) for j in range(3)) - sum(uf[i] * F[i] for i in range(3))
assert abs(Pi + 582755.38465) < 1e-3, Pi
D["a1-21"] = {"topic": "u1-t4", "kind": "numerical", "repeat": rep("concept", "23-1c", "spring assembly by assembly or minimum potential energy; also m26-1"),
 "solution": {
  "asks": "Three carts joined by seven springs between two fixed walls: assemble the global stiffness, write the force vector and the total potential energy, get $[K]\\{u\\}=\\{F\\}$ by minimising $\\Pi$ (Rayleigh-Ritz with the cart displacements as unknowns), and solve for each cart's displacement.",
  "terms": [T("Parallel springs", "Springs joining the same two points add: $k_{eq}=k_a+k_b$."), T("Rayleigh-Ritz (here)", "Unknowns are the nodal (cart) displacements; $\\Pi$ is minimised with respect to each.")],
  "given": ["K1 = 100, K2 = 200, K3 = 300, K4 = 302, K5 = 110, K6 = K7 = 450 N/m", "left wall -K1,K2- cart 1; cart 1 -K3- cart 2; cart 1 -K4- cart 3; cart 2 -K5,K6- cart 3; cart 3 -K7- right wall", "5 kN on cart 1 acting to the left; 30 kN on cart 3 acting to the right"],
  "find": ["[K]", "{u}, {F}", "$\\Pi$", "$[K]\\{u\\}=\\{F\\}$", "$u_1,u_2,u_3$"],
  "formulas": [{"name": "Spring energy and total potential energy", "latex": r"$$\Pi=\sum\tfrac12k\,\delta^2-\{u\}^T\{F\},\qquad \frac{\partial\Pi}{\partial u_i}=0$$", "where": "$k$ = spring stiffness (N/m); $\\delta$ = spring elongation (m); $u_i$ = cart displacement (m); $F_i$ = load on cart $i$ (N)"}],
  "why": "Each spring stores $\\tfrac12k\\delta^2$ and the loads do work $F u$. Setting the derivative of the sum with respect to each cart displacement to zero is the force balance on that cart.",
  "steps": [
   {"say": "Unknowns: carts 1, 2, 3 have displacements $u_1,u_2,u_3$ (positive to the right). Walls have zero displacement. Loads in newtons: $F_1=-5000$ (left), $F_2=0$, $F_3=+30000$.", "latex": r"$$\{u\}=\begin{Bmatrix}u_1\\u_2\\u_3\end{Bmatrix},\qquad \{F\}=\begin{Bmatrix}-5000\\0\\30000\end{Bmatrix}\ \mathrm{N}$$"},
   {"say": "Spring connections: K1 and K2 are in parallel between wall and cart 1 ($300$). K3 joins carts 1-2. K4 joins carts 1-3. K5 and K6 are in parallel between carts 2-3 ($110+450=560$). K7 joins cart 3 and the wall.", "latex": ""},
   {"say": "Total potential energy.", "latex": r"$$\Pi=\tfrac12(K_1+K_2)u_1^2+\tfrac12K_3(u_2-u_1)^2+\tfrac12K_4(u_3-u_1)^2+\tfrac12(K_5+K_6)(u_3-u_2)^2+\tfrac12K_7u_3^2-(-5000u_1+30000u_3)$$"},
   {"say": "With numbers.", "latex": r"$$\Pi=150u_1^2+150(u_2-u_1)^2+151(u_3-u_1)^2+280(u_3-u_2)^2+225u_3^2+5000u_1-30000u_3$$"},
   {"say": "$\\partial\\Pi/\\partial u_i=0$ for $i=1,2,3$ (or assemble the element matrices $k\\begin{bmatrix}1&-1\\\\-1&1\\end{bmatrix}$ into the global matrix):", "latex": r"$$[K]=\begin{bmatrix}K_1+K_2+K_3+K_4&-K_3&-K_4\\-K_3&K_3+K_5+K_6&-(K_5+K_6)\\-K_4&-(K_5+K_6)&K_4+K_5+K_6+K_7\end{bmatrix}=\begin{bmatrix}902&-300&-302\\-300&860&-560\\-302&-560&1312\end{bmatrix}\ \mathrm{N/m}$$"},
   {"say": "Equilibrium equation.", "latex": r"$$\begin{bmatrix}902&-300&-302\\-300&860&-560\\-302&-560&1312\end{bmatrix}\begin{Bmatrix}u_1\\u_2\\u_3\end{Bmatrix}=\begin{Bmatrix}-5000\\0\\30000\end{Bmatrix}$$"},
   {"say": "Solve by Cramer's rule: $\\det[K]=436\\,890\\,000$; numerators (column replaced by $F$): $8.758\\times10^{9}$, $1.5058\\times10^{10}$, $1.8433\\times10^{10}$.", "latex": r"$$u_1=\frac{8.758\times10^{9}}{4.3689\times10^{8}}=20.05\ \mathrm{m},\quad u_2=\frac{1.5058\times10^{10}}{4.3689\times10^{8}}=34.47\ \mathrm{m},\quad u_3=\frac{1.8433\times10^{10}}{4.3689\times10^{8}}=42.19\ \mathrm{m}$$"},
   {"say": "Check row 1: $902(20.046)-300(34.466)-302(42.191)=-5000$. Minimum potential energy at the solution:", "latex": r"$$\Pi_{\min}=-\tfrac12\{u\}^T\{F\}=-\tfrac12\left[-5000(20.046)+30000(42.191)\right]=-5.83\times10^{5}\ \mathrm{J}$$"}],
  "answer": "$[K]=\\begin{bmatrix}902&-300&-302\\\\-300&860&-560\\\\-302&-560&1312\\end{bmatrix}$ N/m; $\\{F\\}=\\{-5000,\\,0,\\,30000\\}^T$ N; $u_1=20.05$ m, $u_2=34.47$ m, $u_3=42.19$ m (all to the right); $\\Pi_{\\min}=-5.83\\times10^5$ J.",
  "checklist": ["parallel springs added (K1+K2, K5+K6)", "connection of every spring read correctly", "$\\Pi$ written and differentiated", "[K] symmetric with correct signs", "force vector with sign of 5 kN", "three displacements", "$\\Pi_{\\min}$"],
  "assumptions": ["Forces taken as 5 kN = 5000 N and 30 kN = 30000 N against stiffnesses in N/m, so displacements come out in metres (very large, but that is what the printed data gives).", "From the figure: K1, K2 wall to cart 1; K3 cart 1 to cart 2; K4 cart 1 to cart 3; K5, K6 cart 2 to cart 3; K7 cart 3 to wall; 5 kN pushes cart 1 to the left (negative)."],
  "explain": ["Parallel springs just add. Series chains are handled by the matrix.", "Each row of $[K]$ is the force balance of one cart; the diagonal is the sum of all spring stiffnesses touching that cart.", "The 5 kN acts to the left, so $F_1$ is negative."],
  "examTip": "Draw the figure with the cart numbers, list which springs touch which cart, then fill $[K]$ cart by cart. Check symmetry.",
  "figureHint": "Sketch wall - (K1,K2) - cart 1 - K3 - cart 2 - (K5,K6) - cart 3 - K7 - wall, with K4 as an arc over cart 2 from cart 1 to cart 3; arrows 5 kN (left) on cart 1, 30 kN (right) on cart 3."},
 "check": [
  {"name": "k11", "py": "100+200+300+302", "expect": 902, "tol": 1e-9},
  {"name": "k22", "py": "300+110+450", "expect": 860, "tol": 1e-9},
  {"name": "k33", "py": "302+110+450+450", "expect": 1312, "tol": 1e-9},
  {"name": "det K", "py": "902*(860*1312-560*560)+300*(-300*1312-560*302)-302*(300*560+860*302)", "expect": 436890000, "tol": 0.5},
  {"name": "u1", "py": "8758000000/436890000", "expect": uf[0], "tol": 1e-6},
  {"name": "u2", "py": "15058000000/436890000", "expect": uf[1], "tol": 1e-6},
  {"name": "u3", "py": "18433000000/436890000", "expect": uf[2], "tol": 1e-6},
  {"name": "row1", "py": "902*(8758000000/436890000)-300*(15058000000/436890000)-302*(18433000000/436890000)", "expect": -5000, "tol": 1e-4},
  {"name": "row2", "py": "-300*(8758000000/436890000)+860*(15058000000/436890000)-560*(18433000000/436890000)", "expect": 0, "tol": 1e-4},
  {"name": "row3", "py": "-302*(8758000000/436890000)-560*(15058000000/436890000)+1312*(18433000000/436890000)", "expect": 30000, "tol": 1e-4},
  {"name": "Pi min", "py": "-0.5*(-5000*(8758000000/436890000)+30000*(18433000000/436890000))", "expect": Pi, "tol": 1e-2}]}

ids = ["a1-%02d" % i for i in list(range(1, 18)) + [19, 21, 25]]
missing = [i for i in ids if i not in D]
assert not missing, missing
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({i: D[i] for i in ids}, f, ensure_ascii=False, indent=1)
print("wrote", len(ids), "entries")
