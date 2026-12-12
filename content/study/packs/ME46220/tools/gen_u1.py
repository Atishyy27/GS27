import json
import os

OUT = "C:/Users/Atishay Jain/Desktop/codes masti/masti/cnc/college/auto/packs/ME46220/units/u1"
os.makedirs(OUT, exist_ok=True)


def S(say, latex=None):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


def C(name, py, expect, tol=0.001):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


# ---------------------------------------------------------------- figures
def box(x, y, w, h, title, bullets):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#f4f7fb" stroke="#000" stroke-width="1.5"/>'
    s += f'<text x="{x + w // 2}" y="{y + 22}" text-anchor="middle" font-size="15" font-weight="bold">{title}</text>'
    yy = y + 44
    for b in bullets:
        s += f'<text x="{x + 16}" y="{yy}" font-size="12">- {b}</text>'
        yy += 19
    return s


def arrow(x, y1, y2):
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 - 8}" stroke="#000" stroke-width="1.8"/>'
            f'<polygon points="{x - 6},{y2 - 9} {x + 6},{y2 - 9} {x},{y2}" fill="#000"/>')


svg1 = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 520" font-family="Arial" font-size="13">'
        '<rect width="640" height="520" fill="#fff"/>'
        '<text x="320" y="24" text-anchor="middle" font-size="15" font-weight="bold">Basic structure of a CFD code (flow chart)</text>'
        + box(60, 40, 520, 150, "PRE-PROCESSOR", [
            "define the computational domain",
            "generate the grid / mesh",
            "select the physical model",
            "define thermo-physical properties of fluid and solid",
            "specify the initial and boundary conditions"])
        + arrow(320, 190, 222)
        + box(60, 222, 520, 130, "SOLVER", [
            "select the method for pressure-velocity coupling (SIMPLE, SIMPLEC, PISO)",
            "specify the discretisation method (first-order accuracy)",
            "set the convergence criterion for the solution",
            "initialise the solution"])
        + arrow(320, 352, 384)
        + box(60, 384, 520, 110, "POST-PROCESSOR", [
            "generate vector and contour plots",
            "plot line and 2-D surface plots",
            "extract the post-script data file"])
        + '</svg>')

svg2 = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 220" font-family="Arial" font-size="13">'
        '<rect width="640" height="220" fill="#fff"/>'
        '<text x="320" y="24" text-anchor="middle" font-size="15" font-weight="bold">Euler-Tricomi: type changes with x (D = -4x)</text>'
        '<rect x="60" y="80" width="260" height="40" fill="#dce9f7" stroke="#000"/>'
        '<rect x="320" y="80" width="260" height="40" fill="#f7e3d3" stroke="#000"/>'
        '<line x1="320" y1="62" x2="320" y2="140" stroke="#000" stroke-width="3" stroke-dasharray="6,3"/>'
        '<text x="190" y="105" text-anchor="middle">hyperbolic (D &gt; 0)</text>'
        '<text x="450" y="105" text-anchor="middle">elliptic (D &lt; 0)</text>'
        '<text x="320" y="56" text-anchor="middle">x = 0: parabolic (D = 0)</text>'
        '<text x="60" y="160" text-anchor="middle">x = -1</text>'
        '<text x="320" y="160" text-anchor="middle">0</text>'
        '<text x="580" y="160" text-anchor="middle">x = 1</text>'
        '<text x="190" y="190" text-anchor="middle" font-size="12">D = +4 at x = -1</text>'
        '<text x="450" y="190" text-anchor="middle" font-size="12">D = -4 at x = 1</text>'
        '</svg>')

fig1 = {
    "id": "u1-f1", "kind": "svg", "svg": svg1,
    "alt": "Flow chart: pre-processor, solver, post-processor joined by arrows with sir's bullets under each",
    "caption": "Basic structure of a CFD code, in sir's April 2025 order and wording. Draw this for Q1(a) (7 marks) and MST-1 Q1 (4 marks).",
    "explain": [
        "Three boxes, top to bottom, joined by arrows. The data flows downward only.",
        "Pre-processor: everything you set up before running (geometry, mesh, model, properties, boundary and initial conditions).",
        "Solver: the numerical work (coupling method, discretisation, convergence criterion, initial values), then the iteration runs until converged.",
        "Post-processor: reading the answer (vector and contour plots, line and surface plots, data file).",
    ],
    "source": "own drawing from sir's April 2025 solution page 1",
}
fig2 = {
    "id": "u1-f2", "kind": "svg", "svg": svg2,
    "alt": "Line from x = -1 to x = 1: hyperbolic on the left, parabolic at x = 0, elliptic on the right",
    "caption": "Euler-Tricomi equation: B^2 - 4AC = -4x, so the type changes across the line x = 0.",
    "explain": [
        "For -1 < x < 0 the discriminant is positive, so the equation is hyperbolic.",
        "At x = 0 the discriminant is zero, so it is parabolic.",
        "For 0 < x < 1 the discriminant is negative, so it is elliptic.",
        "Sir's table uses the three sample values x = 1, 0, -1.",
    ],
    "source": "own drawing, from D = -4x (sir's April 2025 page 2)",
}

# ---------------------------------------------------------------- topic 1
t1 = {
    "id": "u1-t1", "unit": "u1", "order": 1,
    "title": "What CFD is, how a CFD code works and the general transport equation",
    "priority": "high",
    "intro": {
        "what": "CFD (computational fluid dynamics) is the numerical simulation of fluid flow and heat transfer by solving the governing equations on a computer. A CFD code has three stages: pre-processor, solver and post-processor. All the governing equations (mass, momentum, energy) are special cases of one general transport equation.",
        "why": "The flow chart is asked every time (7 marks in April 2025, 4 marks in MST-1). It is a pure memory answer: draw three boxes and write the bullets in sir's order.",
        "learn": [
            "define CFD in one line",
            "draw the three-box flow chart with sir's bullets",
            "write the general transport equation and name its four terms",
            "get mass, momentum and energy from it by choosing phi, S and Gamma",
        ],
    },
    "beginner": [
        {"h": "What CFD means", "body": [
            "Fluids obey a few laws: mass is conserved, momentum is conserved (Newton), energy is conserved. Written for a small piece of fluid, each law is a partial differential equation (PDE).",
            "These PDEs cannot usually be solved by hand for a real geometry. CFD cuts the space into many small cells, turns each PDE into simple algebra for every cell, and lets the computer solve the algebra.",
            "Sir's line to remember: CFD is the numerical simulation of fluid flow and heat transfer by solving the governing equations on a computer.",
        ]},
        {"h": "How a CFD code works: three stages", "body": [
            "Pre-processor (set up the problem): define the computational domain, generate the grid or mesh, select the physical model, define the thermo-physical properties of fluid and solid, specify the initial and boundary conditions.",
            "Solver (do the maths): select the solution method for pressure-velocity coupling (SIMPLE, SIMPLEC, PISO), specify the discretisation method for first-order accuracy, set the convergence criterion, initialise the solution. Then it iterates until the answer stops changing.",
            "Post-processor (look at the answer): generate vector and contour plots, plot line and 2-D surface plots, extract the post-script data file.",
            "Think of it as: describe the problem, calculate, then draw the result.",
        ]},
        {"h": "The general transport equation", "body": [
            "One equation describes how any quantity phi is carried along by the flow, spreads out by diffusion, and is created or destroyed by a source.",
            "In words: rate of change in time + advection (carried by the flow) = source + diffusion.",
            "Choose what phi, the source S and the diffusion coefficient Gamma are, and the same equation becomes the mass, momentum, energy or species equation. This is why a CFD code can use one numerical method for everything.",
        ]},
        {"h": "Which choice gives which equation", "body": [
            "Mass: phi = 1, S = 0, Gamma = 0. This gives the continuity equation.",
            "Momentum: phi = velocity V, S = rho g - grad p (gravity and pressure force), Gamma = mu (viscosity).",
            "Energy: phi = C_p T, S = the heat generated per unit volume, Gamma = k / C_p.",
            "Species: phi = Y_i, S = R_i + S_i, Gamma = rho D.",
        ]},
    ],
    "figures": [fig1],
    "definitions": {
        "dense": "CFD is the numerical simulation of fluid flow and heat transfer by solving the governing equations (continuity, momentum, energy) on a computer. A code has a pre-processor (domain, mesh, models, properties, boundary and initial conditions), a solver (coupling method, discretisation, convergence criterion, initialisation, iteration) and a post-processor (plots and data file).",
        "book": "The general transport equation is d(rho phi)/dt + div(rho phi V) = S_phi + div(Gamma grad phi). Its terms are transient, advection, source and diffusion.",
        "simple": "CFD is a virtual wind tunnel: the computer cuts the flow into small cells and solves the physics cell by cell.",
        "real": "Predicting the air flow over a car, or the cooling of a chip, without building the car or the chip first.",
    },
    "exam": {
        "two": "Define CFD in one line, or write the general transport equation and name its four terms.",
        "three": "Name the three stages of a CFD code and list two points under each.",
        "seven": "Draw the three-box flow chart (pre-processor, solver, post-processor) with sir's bullets under each box, joined by arrows. Add one line on what each stage does. For the transport equation: write it, name the four terms, and give phi, S, Gamma for mass, momentum and energy.",
        "mistakes": [
            "drawing only one box, or putting the solver before the pre-processor",
            "forgetting the pressure-velocity coupling methods (SIMPLE, SIMPLEC, PISO) in the solver box",
            "writing the mesh under the solver instead of the pre-processor",
            "for the transport equation: forgetting that the mass equation has S = 0 and Gamma = 0",
        ],
    },
    "recall": {
        "short": [
            {"id": "u1-t1-s1", "marks": 2, "q": "Define CFD.", "a": "Numerical simulation of fluid flow and heat transfer by solving the governing equations on a computer."},
            {"id": "u1-t1-s2", "marks": 2, "q": "Name the three parts of a CFD code.", "a": "Pre-processor, solver, post-processor."},
            {"id": "u1-t1-s3", "marks": 3, "q": "Name the four terms of the general transport equation.", "a": "Transient (time) term, advection term, source term and diffusion term."},
            {"id": "u1-t1-s4", "marks": 3, "q": "Give phi, S and Gamma for the energy equation.", "a": "phi = C_p T, S = heat generated per unit volume, Gamma = k / C_p."},
        ],
        "mcq": [
            {"id": "u1-t1-m1", "marks": 1, "q": "Mesh generation belongs to the",
             "options": ["pre-processor", "solver", "post-processor", "iteration loop"], "answer": 0,
             "why": ["Correct: the domain and the mesh are set up before solving.", "The solver works on an existing mesh.", "The post-processor only shows results.", "The iteration loop is inside the solver."]},
            {"id": "u1-t1-m2", "marks": 1, "q": "SIMPLE, SIMPLEC and PISO are chosen in the",
             "options": ["pre-processor", "post-processor", "geometry step", "solver"], "answer": 3,
             "why": ["The pre-processor sets the problem, not the algorithm.", "The post-processor does not solve.", "Geometry has no algorithm.", "Correct: they are pressure-velocity coupling methods of the solver."]},
            {"id": "u1-t1-m3", "marks": 1, "q": "Which choice of phi, S and Gamma turns the transport equation into the mass equation?",
             "options": ["phi = V, Gamma = mu", "phi = 1, S = 0, Gamma = 0", "phi = C_p T, Gamma = k / C_p", "phi = Y_i, Gamma = rho D"], "answer": 1,
             "why": ["That is the momentum equation.", "Correct: phi = 1 with no source and no diffusion gives continuity.", "That is the energy equation.", "That is the species equation."]},
            {"id": "u1-t1-m4", "marks": 1, "q": "Vector and contour plots are produced in the",
             "options": ["solver", "pre-processor", "post-processor", "mesh generator"], "answer": 2,
             "why": ["The solver produces numbers, not plots.", "The pre-processor runs before any results exist.", "Correct: plotting results is the post-processor's job.", "The mesh generator is part of the pre-processor."]},
        ],
    },
    "summary": {
        "takeaways": [
            "CFD is the numerical simulation of fluid flow and heat transfer by solving the governing equations on a computer.",
            "A CFD code has three stages in this order: pre-processor, solver, post-processor.",
            "Pre-processor: domain, mesh, physical model, properties, initial and boundary conditions.",
            "Solver: pressure-velocity coupling (SIMPLE, SIMPLEC, PISO), discretisation, convergence criterion, initialisation.",
            "The general transport equation has transient, advection, source and diffusion terms; mass, momentum and energy are special choices of phi, S and Gamma.",
        ],
        "oneMinute": "Three boxes: pre-processor (domain, mesh, model, properties, BCs), solver (coupling, discretisation, convergence, initialise), post-processor (vector and contour plots, line and surface plots, data file). One transport equation: transient + advection = source + diffusion.",
    },
    "pyqRefs": ["25-1a", "m26-1"],
}

# ---------------------------------------------------------------- topic 2
t2 = {
    "id": "u1-t2", "unit": "u1", "order": 2,
    "title": "Boundary conditions: Dirichlet, Neumann, Robin and interface",
    "priority": "medium",
    "intro": {
        "what": "A boundary condition (BC) tells the equation what happens at the edge of the domain. The three basic kinds are Dirichlet (value given), Neumann (flux or gradient given) and Robin (convection, a mix of value and gradient). A fourth case is the interface between two materials.",
        "why": "Without BCs a PDE has many solutions. Every numerical in the later units (Steps II and IV of sir's method) starts by writing the BCs, and the flux end or insulated end changes the boundary row of the matrix.",
        "learn": [
            "write the Dirichlet, Neumann (flux and insulated) and Robin forms",
            "write the two interface conditions and the effective conductivity",
            "turn a flux BC into the one-sided difference used in the matrix",
        ],
    },
    "beginner": [
        {"h": "Dirichlet: the value is given", "body": [
            "The temperature (or any variable) at the boundary is a known number. Example: the left face is held at T_0.",
            "Written: T at x = 0 equals T_0, and T at x = L equals T_L.",
            "In the matrix the boundary row is simply T_1 = T_0.",
        ]},
        {"h": "Neumann: the flux is given", "body": [
            "The heat flux (the slope of T) at the boundary is known. Finite flux: q'' = -k dT/dx at x = 0, and q'' = k dT/dx at x = L (sign follows the direction of the heat flow).",
            "Insulated (adiabatic) wall: no heat flows, so dT/dx = 0 at the surface. This is the special case q'' = 0.",
            "In the matrix, sir uses the one-sided difference. Insulated last node: T_N = T_(N-1). Heater flux q into the slab at the last node: T_N - T_(N-1) = q dx / k.",
            "Sir's example: k = 1, dx = 0.1, q = 1000 gives -T_5 + T_6 = 100.",
        ]},
        {"h": "Robin: convection at the surface", "body": [
            "A fluid at temperature T_inf with heat transfer coefficient h touches the wall. The heat conducted to the surface equals the heat taken away by convection.",
            "Written: at x = 0, -k dT/dx = h (T - T_inf); at x = L, k dT/dx = h (T - T_inf).",
            "It mixes the value T and the slope dT/dx, which is why it is called a mixed condition.",
        ]},
        {"h": "Interface between two materials", "body": [
            "Two solids A and B touch at x = a. Two things must match at the join: the temperature (no jump) and the heat flux (nothing is lost at the join).",
            "T_A = T_B at x = a, and k_A dT/dx on the A side = k_B dT/dx on the B side.",
            "For two layers of equal thickness the effective conductivity is k_eff = 2 k_A k_B / (k_A + k_B), from 1/k_eff = (1/2)(1/k_A + 1/k_B).",
        ]},
    ],
    "figures": [],
    "definitions": {
        "dense": "Dirichlet BC fixes the value of the variable at the boundary (T = T_0). Neumann BC fixes its normal gradient, that is the flux (q'' = -k dT/dx), with dT/dx = 0 for an insulated wall. Robin BC is a convective condition, -k dT/dx = h (T - T_inf) at x = 0, linking value and gradient. At an interface of two materials the temperature and the heat flux are continuous.",
        "book": "Dirichlet: T|x=0 = T_0. Neumann: q'' = -k dT/dx|x=0. Robin: -k dT/dx|x=0 = h [T|x=0 - T_inf]. Interface: T_A = T_B and k_A dT/dx|a- = k_B dT/dx|a+.",
        "simple": "Dirichlet says what the temperature is, Neumann says how much heat flows, Robin says the wall cools by air.",
        "real": "A plate held at 100 C on one side (Dirichlet), a heater pad supplying fixed watts (Neumann), a hot plate cooled by a fan (Robin).",
    },
    "exam": {
        "two": "Write one BC formula with the name (Dirichlet T = T_0, or Neumann q'' = -k dT/dx, or Robin).",
        "three": "Write the three BC types with one formula each and say which variable is given.",
        "seven": "Define Dirichlet, Neumann (finite flux and insulated) and Robin with the formulas at x = 0 and x = L and one example each, then the two interface conditions and k_eff. Add how a flux BC becomes a matrix row.",
        "mistakes": [
            "using the wrong sign: flux at x = 0 is -k dT/dx, at x = L it is +k dT/dx",
            "calling the convection condition Neumann (it is Robin)",
            "forgetting that the insulated wall is a Neumann condition with zero gradient",
            "writing only the temperature continuity at an interface and forgetting the flux continuity",
        ],
    },
    "recall": {
        "short": [
            {"id": "u1-t2-s1", "marks": 2, "q": "Write the Dirichlet boundary condition at x = 0 for a slab.", "a": "T at x = 0 equals T_0 (the temperature is specified)."},
            {"id": "u1-t2-s2", "marks": 2, "q": "What is the insulated (adiabatic) boundary condition?", "a": "dT/dx = 0 at the surface, no heat flux. It is a Neumann condition."},
            {"id": "u1-t2-s3", "marks": 3, "q": "Write the Robin boundary condition at x = 0.", "a": "-k dT/dx at x = 0 equals h [T at x = 0 minus T_inf]."},
            {"id": "u1-t2-s4", "marks": 3, "q": "State the two conditions at an interface between materials A and B.", "a": "Temperature is continuous (T_A = T_B) and heat flux is continuous (k_A dT/dx = k_B dT/dx at the interface)."},
        ],
        "mcq": [
            {"id": "u1-t2-m1", "marks": 1, "q": "A surface cooled by moving air is modelled by a",
             "options": ["Dirichlet condition", "Neumann condition", "Robin condition", "periodic condition"], "answer": 2,
             "why": ["Dirichlet would fix the wall temperature.", "Neumann would fix the flux.", "Correct: convection gives -k dT/dx = h (T - T_inf), a Robin condition.", "Periodic is not a heat-transfer BC."]},
            {"id": "u1-t2-m2", "marks": 1, "q": "An insulated end of a slab has",
             "options": ["T = 0", "dT/dx = 0", "T = T_inf", "k = 0"], "answer": 1,
             "why": ["The temperature is not zero.", "Correct: no heat flows, so the gradient is zero.", "That would be a fixed ambient temperature.", "Conductivity is a material property, not the BC."]},
            {"id": "u1-t2-m3", "marks": 1, "q": "At the interface of two materials the continuous quantities are",
             "options": ["conductivity and temperature", "temperature and heat flux", "gradient and conductivity", "flux and h"], "answer": 1,
             "why": ["Conductivity jumps between materials.", "Correct: T_A = T_B and the heat flux matches.", "The gradient jumps because k differs.", "h belongs to convection, not the interface."]},
        ],
        "numerical": [
            {"id": "u1-t2-n1", "marks": 2, "level": "easy",
             "question": "Practice (my numbers): two layers of equal thickness have k_A = 10 and k_B = 40 W/mK. Find k_eff.",
             "given": [{"sym": "$k_A$", "val": "10", "unit": "W/mK"}, {"sym": "$k_B$", "val": "40", "unit": "W/mK"}],
             "find": "$k_{eff}$",
             "steps": [
                 {"say": "Use the effective conductivity for equal thickness.", "latex": r"$$k_{eff}=\frac{2k_Ak_B}{k_A+k_B}=\frac{2(10)(40)}{10+40}=\frac{800}{50}=16$$"},
             ],
             "answer": {"text": "k_eff = 16 W/mK"},
             "check": [C("k_eff", "2*10*40/(10+40)", 16.0, 0.0001)],
             "formulas": [{"name": "Effective conductivity", "latex": r"$$k_{eff}=\frac{2k_Ak_B}{k_A+k_B}$$"}]},
            {"id": "u1-t2-n2", "marks": 2, "level": "easy",
             "question": "Sir's flux example: k = 1 W/mK, dx = 0.1 m, heater flux q = 1000 W/m2 into the slab at the last node. Write the BC row.",
             "given": [{"sym": "$k$", "val": "1", "unit": "W/mK"}, {"sym": "$\\Delta x$", "val": "0.1", "unit": "m"}, {"sym": "$q$", "val": "1000", "unit": "W/m2"}],
             "find": "right side of $T_6-T_5$",
             "steps": [
                 {"say": "One-sided difference at the flux end.", "latex": r"$$k\frac{T_6-T_5}{\Delta x}=q\ \Rightarrow\ T_6-T_5=\frac{q\,\Delta x}{k}=\frac{1000(0.1)}{1}=100$$"},
             ],
             "answer": {"text": "-T_5 + T_6 = 100"},
             "check": [C("rhs", "1000*0.1/1", 100.0, 0.0001)],
             "formulas": [{"name": "Flux end", "latex": r"$$T_N-T_{N-1}=\frac{q\,\Delta x}{k}$$"}]},
        ],
    },
    "summary": {
        "takeaways": [
            "Dirichlet: the value is given, T = T_0 at the boundary.",
            "Neumann: the flux is given, q'' = -k dT/dx at x = 0 and +k dT/dx at x = L; insulated means dT/dx = 0.",
            "Robin: convection, -k dT/dx = h (T - T_inf) at x = 0 and k dT/dx = h (T - T_inf) at x = L.",
            "Interface: temperature and heat flux are both continuous; equal thickness gives k_eff = 2 k_A k_B / (k_A + k_B).",
            "A flux end in the matrix uses the one-sided difference, T_N - T_(N-1) = q dx / k.",
        ],
        "oneMinute": "Dirichlet = value, Neumann = flux (insulated = zero gradient), Robin = convection. Interface: T and flux continuous. Flux end: T_N - T_(N-1) = q dx / k.",
    },
    "pyqRefs": [],
}

# ---------------------------------------------------------------- topic 3
t3 = {
    "id": "u1-t3", "unit": "u1", "order": 3,
    "title": "Classification of second-order PDEs: elliptic, parabolic, hyperbolic",
    "priority": "high",
    "intro": {
        "what": "A second-order PDE in two variables is elliptic, parabolic or hyperbolic. The type is decided by the sign of the discriminant B^2 - 4AC, where A, B, C are the coefficients of phi_xx, phi_xy and phi_yy.",
        "why": "This is the one calculation of Unit 1 and it is asked every time: Euler-Tricomi, and the velocity-potential equation for three Mach numbers (April 2025, MST-1 and Assignment 1). The type tells you how to solve the equation numerically.",
        "learn": [
            "write the general form and read off A, B, C",
            "compute B^2 - 4AC and apply the sign rule",
            "know the model equation of each type (Laplace, heat, wave)",
            "do the velocity-potential table: D = 4(2 M^2 - 1)",
        ],
    },
    "beginner": [
        {"h": "The general equation and the discriminant", "body": [
            "Every linear second-order equation in x and y can be written A phi_xx + B phi_xy + C phi_yy + (terms with phi_x, phi_y, phi and a constant) = 0.",
            "Only A, B and C decide the type. Compute the discriminant B^2 - 4AC (the same quantity as in the quadratic formula).",
            "B^2 - 4AC < 0: elliptic. B^2 - 4AC = 0: parabolic. B^2 - 4AC > 0: hyperbolic.",
            "Sir's characteristic equation is A (dy/dx)^2 - B (dy/dx) + C = 0, with roots dy/dx = [B +- sqrt(B^2 - 4AC)] / 2A. The discriminant is the quantity under the square root: no real characteristics (elliptic), one (parabolic), two (hyperbolic).",
        ]},
        {"h": "The three model equations", "body": [
            "Elliptic: Laplace equation phi_xx + phi_yy = 0 (A = 1, B = 0, C = 1, D = -4). Steady equilibrium problems. The value at a point depends on the boundary all round it.",
            "Parabolic: heat diffusion d phi/dt = alpha d2 phi/dx2 (only one second derivative, D = 0). Marches forward in time.",
            "Hyperbolic: wave equation d2 phi/dt2 = c^2 d2 phi/dx2 (here A and C have opposite signs, so B^2 - 4AC > 0; in general hyperbolic means B^2 - 4AC > 0). Disturbances travel with a finite speed along characteristics.",
        ]},
        {"h": "The eigenvalue method (know it exists)", "body": [
            "Write the coefficient matrix of the second-order terms and solve det(A_ij - lambda I) = 0 for its eigenvalues lambda.",
            "All lambda non-zero and of the same sign: elliptic. At least one lambda = 0: parabolic. All non-zero with one of opposite sign: hyperbolic.",
            "For the exam use the discriminant. Sir's eigenvalue slide builds the matrix with B in the off-diagonal place instead of B/2, so at M = 1/sqrt2 it gives hyperbolic while the discriminant gives parabolic. Write the discriminant answer.",
        ]},
        {"h": "Worked pattern: Euler-Tricomi", "body": [
            "phi_xx + x phi_yy = 0 has A = 1, B = 0, C = x. So B^2 - 4AC = -4x.",
            "x = 1: -4 < 0 elliptic. x = 0: 0 parabolic. x = -1: +4 > 0 hyperbolic.",
            "The type changes with position, which is why the question says predict the behaviour within -1 < x < 1.",
        ]},
        {"h": "Worked pattern: velocity potential", "body": [
            "(1 - M^2) phi_xx - 2 M^2 phi_xy + (1 - M^2) phi_yy = 0 gives A = C = 1 - M^2 and B = -2 M^2.",
            "B^2 - 4AC = 4 M^4 - 4 (1 - M^2)^2 = 4 [ (M^2)^2 - (1 - M^2)^2 ] = 4 (2 M^2 - 1).",
            "So the type depends only on M. D < 0 when M^2 < 1/2 (elliptic), D = 0 at M = 1/sqrt2 (parabolic), D > 0 when M^2 > 1/2 (hyperbolic).",
            "Sir's table values: M = 1/2 gives -2, M = 1/sqrt2 gives 0, M = 1 gives 4, M = sqrt2 gives 12, M = 2 gives 28.",
            "Note the classification flips at M = 1/sqrt2, not at M = 1. The paper's words subsonic, sonic and supersonic are only labels: always classify with the number you are given.",
        ]},
    ],
    "figures": [fig2],
    "definitions": {
        "dense": "For A phi_xx + B phi_xy + C phi_yy + lower-order terms = 0, the discriminant B^2 - 4AC decides the type: less than zero elliptic (Laplace equation), equal to zero parabolic (heat equation), greater than zero hyperbolic (wave equation). The same classification follows from the eigenvalues of the symmetric coefficient matrix.",
        "book": "Characteristic equation A (dy/dx)^2 - B (dy/dx) + C = 0; dy/dx = [B +- sqrt(B^2 - 4AC)] / 2A.",
        "simple": "Look at the sign of B^2 - 4AC: negative is elliptic, zero is parabolic, positive is hyperbolic.",
        "real": "Elliptic: steady temperature in a plate. Parabolic: a heated rod warming up in time. Hyperbolic: a wave or supersonic flow.",
    },
    "exam": {
        "two": "State the rule: B^2 - 4AC < 0 elliptic, = 0 parabolic, > 0 hyperbolic, with one model equation each.",
        "three": "Write A, B, C for the given equation, compute B^2 - 4AC and name the type.",
        "seven": "Write the general form, read A, B, C, find B^2 - 4AC, then draw the table of cases with the discriminant value and the type. For the velocity potential reduce to D = 4(2 M^2 - 1) first. End with one line of conclusion.",
        "mistakes": [
            "taking B = 0 for the velocity potential: the cross term gives B = -2 M^2",
            "taking C = 1 for Euler-Tricomi: C = x, so D = -4x and the sign depends on x",
            "classifying at M = 1/sqrt2 as hyperbolic (eigenvalue slide): the discriminant is 0, so parabolic",
            "calling M = 1 parabolic because it is sonic: D = 4, hyperbolic",
            "squaring wrongly: (-2 M^2)^2 = 4 M^4, not -4 M^4",
        ],
    },
    "recall": {
        "short": [
            {"id": "u1-t3-s1", "marks": 2, "q": "State the discriminant rule for the type of a second-order PDE.", "a": "B^2 - 4AC < 0 elliptic, = 0 parabolic, > 0 hyperbolic."},
            {"id": "u1-t3-s2", "marks": 2, "q": "Give a model equation for each type.", "a": "Elliptic: Laplace phi_xx + phi_yy = 0. Parabolic: heat d phi/dt = alpha phi_xx. Hyperbolic: wave phi_tt = c^2 phi_xx."},
            {"id": "u1-t3-s3", "marks": 3, "q": "Write the characteristic equation of a second-order PDE.", "a": "A (dy/dx)^2 - B (dy/dx) + C = 0, so dy/dx = [B +- sqrt(B^2 - 4AC)] / 2A."},
            {"id": "u1-t3-s4", "marks": 3, "q": "State the eigenvalue test for the type.", "a": "Solve det(A_ij - lambda I) = 0. Same-sign non-zero eigenvalues: elliptic. One zero eigenvalue: parabolic. Mixed signs: hyperbolic."},
        ],
        "mcq": [
            {"id": "u1-t3-m1", "marks": 1, "q": "Euler-Tricomi phi_xx + x phi_yy = 0 at x = -1 is",
             "options": ["elliptic", "parabolic", "hyperbolic", "not a PDE"], "answer": 2,
             "why": ["Elliptic needs D < 0, here D = -4x = +4.", "Parabolic needs D = 0, that is x = 0.", "Correct: D = -4(-1) = 4 > 0.", "It is a second-order PDE."]},
            {"id": "u1-t3-m2", "marks": 1, "q": "For the velocity-potential equation the discriminant is",
             "options": ["4 (1 - 2 M^2)", "4 (2 M^2 - 1)", "-4 M^4", "4 (1 - M^2)^2"], "answer": 1,
             "why": ["Sign reversed.", "Correct: 4 M^4 - 4 (1 - M^2)^2 = 4 (2 M^2 - 1).", "The second term is missing.", "The first term is missing."]},
            {"id": "u1-t3-m3", "marks": 1, "q": "At M = 2 the velocity-potential equation is",
             "options": ["elliptic, D = -2", "parabolic, D = 0", "hyperbolic, D = 28", "hyperbolic, D = 12"], "answer": 2,
             "why": ["D = -2 is the value at M = 1/2.", "D = 0 is the value at M = 1/sqrt2.", "Correct: 4 (2 x 4 - 1) = 28 > 0.", "D = 12 is the value at M = sqrt2."]},
            {"id": "u1-t3-m4", "marks": 1, "q": "The heat equation d phi/dt = alpha d2 phi/dx2 is",
             "options": ["elliptic", "hyperbolic", "parabolic", "of first order"], "answer": 2,
             "why": ["Elliptic needs both second derivatives.", "Hyperbolic needs opposite-sign second derivatives (wave).", "Correct: only one second derivative, so B^2 - 4AC = 0.", "It has a second derivative in x, so it is second order."]},
        ],
        "numerical": [
            {"id": "u1-t3-n1", "marks": 2, "level": "easy",
             "question": "Practice (my numbers): classify 3 phi_xx + 2 phi_xy + phi_yy = 0.",
             "given": [{"sym": "$A,B,C$", "val": "3, 2, 1", "unit": ""}],
             "find": "type",
             "steps": [
                 {"say": "Discriminant.", "latex": r"$$B^2-4AC=2^2-4(3)(1)=4-12=-8<0$$"},
             ],
             "answer": {"text": "B^2 - 4AC = -8 < 0, elliptic"},
             "check": [C("D", "2**2-4*3*1", -8.0, 0.0001)],
             "formulas": [{"name": "Discriminant", "latex": r"$$D=B^2-4AC$$"}]},
            {"id": "u1-t3-n2", "marks": 2, "level": "exam",
             "question": "Velocity potential equation at M = 1/2: find the discriminant and the type.",
             "given": [{"sym": "$M_\\infty$", "val": "1/2", "unit": ""}],
             "find": "$B^2-4AC$ and type",
             "steps": [
                 {"say": "A = C and B for M = 1/2 (M squared = 1/4).", "latex": r"$$A=C=1-\tfrac14=\tfrac34,\quad B=-2\left(\tfrac14\right)=-\tfrac12$$"},
                 {"say": "Discriminant.", "latex": r"$$B^2-4AC=\tfrac14-4\left(\tfrac{9}{16}\right)=\tfrac14-\tfrac94=-2<0$$"},
             ],
             "answer": {"text": "D = -2 < 0, elliptic"},
             "check": [C("D", "(-0.5)**2-4*0.75*0.75", -2.0, 0.0001), C("D formula", "4*(2*0.25-1)", -2.0, 0.0001)],
             "formulas": [{"name": "Velocity potential discriminant", "latex": r"$$D=4(2M_\infty^2-1)$$"}]},
        ],
    },
    "summary": {
        "takeaways": [
            "Read A, B, C from A phi_xx + B phi_xy + C phi_yy; the type is the sign of B^2 - 4AC.",
            "Negative is elliptic (Laplace), zero is parabolic (heat), positive is hyperbolic (wave).",
            "Euler-Tricomi: A = 1, B = 0, C = x, D = -4x: elliptic for x > 0, parabolic at x = 0, hyperbolic for x < 0.",
            "Velocity potential: A = C = 1 - M^2, B = -2 M^2, D = 4 (2 M^2 - 1): D = -2, 0, 4, 12, 28 for M = 1/2, 1/sqrt2, 1, sqrt2, 2.",
            "Use the discriminant, not the eigenvalue slide: at M = 1/sqrt2 the answer is parabolic.",
        ],
        "oneMinute": "Write A, B, C. D = B^2 - 4AC. D < 0 elliptic, D = 0 parabolic, D > 0 hyperbolic. Euler-Tricomi D = -4x. Velocity potential D = 4(2 M^2 - 1): zero at M = 1/sqrt2.",
    },
    "pyqRefs": ["25-1b", "25-1c", "m26-2", "a1-01"],
}

# ---------------------------------------------------------------- solutions
sols = {}

flow_steps = [
    S("Definition: the basic structure of a CFD code has three parts, joined in this order by arrows: Pre-Processor, Solver, Post-Processing. Draw three boxes, one below the other, with an arrow from each to the next."),
    S("Box 1, Pre-Processor, (i) define the computational domain."),
    S("(ii) Generate the grid / mesh."),
    S("(iii) Select the physical model."),
    S("(iv) Define the thermo-physical properties of fluid and solid."),
    S("(v) Specify the initial and boundary conditions."),
    S("Arrow down to Box 2, Solver, (i) select the solution method for pressure-velocity coupling, i.e. SIMPLE, SIMPLEC, PISO."),
    S("(ii) Specify the discretisation method for first-order accuracy."),
    S("(iii) Set the convergence criterion for the solution."),
    S("(iv) Initialise the solution."),
    S("Arrow down to Box 3, Post-Processing, (i) generate the vector and contour plots."),
    S("(ii) Plot the line and 2-D surface plots."),
    S("(iii) Extract the post-script data file."),
]

sols["25-1a"] = {
    "topic": "u1-t1", "kind": "theory",
    "repeat": {"type": "none", "of": None, "note": "first appearance; m26-1 is the same question (4 marks)"},
    "solution": {
        "asks": "Draw the three-block flow chart of a CFD code (pre-processor, solver, post-processor) and write sir's points under each block.",
        "terms": [
            {"t": "Pre-processor", "d": "Everything set before the run: domain, mesh, physical model, properties, initial and boundary conditions."},
            {"t": "Solver", "d": "The numerical part: coupling method, discretisation, convergence criterion, initialisation, iteration."},
            {"t": "Post-processor", "d": "Plots and data extraction to read the result."},
        ],
        "why": "A CFD code always runs in the same order: set up the problem, solve it numerically, then look at the answer. The flow chart shows the data flowing in one direction through these three stages.",
        "steps": flow_steps,
        "figureHint": "Three boxes, one under the other, joined by downward arrows. Box 1 'Pre-Processor' with 5 bullets, Box 2 'Solver' with 4 bullets, Box 3 'Post-Processing' with 3 bullets, written exactly as above.",
        "figures": ["u1-f1"],
        "answer": "Flow chart: Pre-Processor (domain, mesh, physical model, properties, initial and boundary conditions), then Solver (pressure-velocity coupling SIMPLE/SIMPLEC/PISO, discretisation, convergence criterion, initialise), then Post-Processing (vector and contour plots, line and 2-D surface plots, post-script data file).",
        "checklist": [
            "three boxes in the order pre-processor, solver, post-processor, with arrows",
            "5 points under the pre-processor",
            "4 points under the solver, including SIMPLE, SIMPLEC, PISO",
            "3 points under the post-processor",
            "neat diagram with headings",
        ],
        "assumptions": ["Sir's April 2025 page 1 is followed word for word. The iteration until convergence is part of the solver box; he draws no separate loop."],
        "explain": [
            "A CFD program is like a three-room workflow: first you set up the problem, then the computer solves it, then you look at the pictures.",
            "The pre-processor is where you spend most human time: drawing the shape, making the mesh and entering the boundary conditions.",
            "The solver solves the discretised equations again and again until the change between two iterations is below the convergence criterion.",
            "The post-processor turns numbers into contour plots, vector plots and data files.",
        ],
        "examTip": "Draw the three boxes first (that gets the diagram marks), then write the bullets in his order. Do not forget SIMPLE, SIMPLEC, PISO in the solver box.",
    },
}

sols["m26-1"] = {
    "topic": "u1-t1", "kind": "theory",
    "repeat": {"type": "concept", "of": "25-1a", "note": "Same question as Q1(a) April 2025; this one is 4 marks, write the same chart with shorter points", "tier": "identical"},
    "solution": {
        "asks": "Draw the three-block flow chart of a CFD code (4 marks).",
        "terms": [
            {"t": "Pre-processor", "d": "Set up the problem: domain, mesh, model, properties, boundary and initial conditions."},
            {"t": "Solver", "d": "Discretise and solve the equations iteratively."},
            {"t": "Post-processor", "d": "Plots and data of the result."},
        ],
        "why": "A CFD code runs in a fixed order: set up, solve, look at the result. For 4 marks the three boxes with the main bullets are enough.",
        "steps": [
            S("Draw three boxes joined by downward arrows: Pre-Processor, Solver, Post-Processing."),
            S("Pre-Processor: define the computational domain; generate the grid / mesh; select the physical model; define the thermo-physical properties of fluid and solid; specify the initial and boundary conditions."),
            S("Solver: select the method for pressure-velocity coupling (SIMPLE, SIMPLEC, PISO); specify the discretisation method; set the convergence criterion; initialise the solution."),
            S("Post-Processing: generate the vector and contour plots; plot the line and 2-D surface plots; extract the data file."),
        ],
        "figureHint": "Same chart as 25-1a: three boxes with arrows, the bullets written inside or beside each box.",
        "figures": ["u1-f1"],
        "answer": "Pre-Processor, then Solver, then Post-Processing, each with its bullets (domain, mesh, model, properties, BCs; coupling, discretisation, convergence, initialise; plots and data file).",
        "checklist": [
            "three boxes with arrows in the right order",
            "pre-processor points: domain, mesh, model, properties, BCs",
            "solver points: coupling method, discretisation, convergence criterion, initialise",
            "post-processor points: vector and contour plots, line and surface plots, data file",
        ],
        "assumptions": ["Same chart as 25-1a; for 4 marks the bullets can be shortened."],
        "explain": [
            "This is the same question as Q1(a) in April 2025, only worth 4 marks.",
            "Draw the three boxes and write at least three points in the pre-processor and solver and two in the post-processor.",
        ],
        "examTip": "The diagram and the order of the boxes carry most of the 4 marks. Learn the 5 + 4 + 3 bullets once and reuse them.",
    },
}

# ---- 25-1b
sols["25-1b"] = {
    "topic": "u1-t3", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first appearance; no other Euler-Tricomi question in the 2026 papers"},
    "solution": {
        "asks": "Find the type (elliptic, parabolic or hyperbolic) of the Euler-Tricomi equation for -1 < x < 1, using the discriminant B^2 - 4AC.",
        "terms": [
            {"t": "Discriminant", "d": "$B^2-4AC$, built from the coefficients of $\\phi_{xx}$, $\\phi_{xy}$, $\\phi_{yy}$."},
            {"t": "Elliptic / parabolic / hyperbolic", "d": "Discriminant negative / zero / positive."},
        ],
        "given": [r"$\dfrac{\partial^2\phi}{\partial x^2}+x\dfrac{\partial^2\phi}{\partial y^2}=0$", r"$-1<x<1$"],
        "find": ["mathematical behaviour (type) of the equation in the region -1 < x < 1"],
        "formulas": [
            {"name": "General second-order equation", "latex": r"$$A\frac{\partial^2\phi}{\partial x^2}+B\frac{\partial^2\phi}{\partial x\partial y}+C\frac{\partial^2\phi}{\partial y^2}=0$$", "where": "A, B, C = coefficients of the second derivatives"},
            {"name": "Discriminant", "latex": r"$$D=B^2-4AC$$", "where": "D < 0 elliptic; D = 0 parabolic; D > 0 hyperbolic"},
        ],
        "why": "The type of a second-order PDE depends only on the sign of B^2 - 4AC. Here C = x changes sign inside the region, so the type changes with x.",
        "steps": [
            S("2-D Euler-Tricomi equation:", r"$$\frac{\partial^2\phi}{\partial x^2}+x\frac{\partial^2\phi}{\partial y^2}=0,\qquad -1<x<1$$"),
            S("General second-order differential equation:", r"$$A\frac{\partial^2\phi}{\partial x^2}+B\frac{\partial^2\phi}{\partial x\partial y}+C\frac{\partial^2\phi}{\partial y^2}=0$$"),
            S("Comparing the two equations (there is no cross term, so B = 0):", r"$$A=1,\qquad B=0,\qquad C=x$$"),
            S("Discriminant:", r"$$B^2-4AC=0-4(1)(x)=-4x$$"),
            S("Rule: B^2 - 4AC < 0 elliptic; B^2 - 4AC = 0 parabolic; B^2 - 4AC > 0 hyperbolic."),
            S("Table: mathematical behaviour of Euler-Tricomi's equation.", r"$$\begin{array}{c|c|c|l} \text{Case} & x & B^2-4AC=-4x & \text{Behaviour}\\ \hline \text{I} & x=1>0 & -4<0 & \text{Elliptic PDE}\\ \text{II} & x=0 & 0 & \text{Parabolic PDE}\\ \text{III} & x=-1<0 & +4>0 & \text{Hyperbolic PDE}\end{array}$$"),
            S("Region wise: for 0 < x < 1, D = -4x < 0, elliptic. At x = 0, D = 0, parabolic. For -1 < x < 0, D = -4x > 0, hyperbolic."),
            S("Conclusion: the equation changes its type with x. It is elliptic for x > 0, parabolic at x = 0 and hyperbolic for x < 0."),
        ],
        "figures": ["u1-f2"],
        "answer": "B^2 - 4AC = -4x. Elliptic for 0 < x < 1 (D = -4 at x = 1), parabolic at x = 0 (D = 0), hyperbolic for -1 < x < 0 (D = +4 at x = -1).",
        "checklist": [
            "write the Euler-Tricomi equation and the general form",
            "A = 1, B = 0, C = x",
            "B^2 - 4AC = -4x",
            "sign rule for elliptic, parabolic, hyperbolic",
            "table with x = 1, 0, -1 and the type for each",
            "conclusion that the type changes with x",
        ],
        "assumptions": ["Sir's table uses the three sample values x = 1, 0, -1; the region statement for the whole interval follows from D = -4x."],
        "explain": [
            "Only the sign of B squared minus 4AC matters. Here B is zero, so the sign is the opposite of the sign of x.",
            "Positive x gives a negative discriminant, so the equation is elliptic there. Negative x flips it to hyperbolic. At x = 0 it is parabolic.",
            "So one equation has all three types in one region, which is exactly what the question wants you to notice.",
        ],
        "examTip": "Write A, B, C first, then B^2 - 4AC = -4x, then the three-row table. Slip: taking C = 1 and calling it elliptic everywhere.",
    },
    "check": [
        C("D at x=1", "0**2-4*1*1", -4.0),
        C("D at x=0", "0**2-4*1*0", 0.0),
        C("D at x=-1", "0**2-4*1*(-1)", 4.0),
    ],
}


# ---- velocity potential helper
def vp_steps(rows_intro, table_rows, closing, extra_notes):
    st = [
        S("2-D velocity-potential equation for compressible flow:", r"$$(1-M_\infty^2)\frac{\partial^2\phi}{\partial x^2}-2M_\infty^2\frac{\partial^2\phi}{\partial x\partial y}+(1-M_\infty^2)\frac{\partial^2\phi}{\partial y^2}=0\qquad (1)$$"),
        S("General second-order differential equation:", r"$$A\frac{\partial^2\phi}{\partial x^2}+B\frac{\partial^2\phi}{\partial x\partial y}+C\frac{\partial^2\phi}{\partial y^2}=0\qquad (2)$$"),
        S("Comparing (1) and (2):", r"$$A=1-M_\infty^2,\qquad B=-2M_\infty^2,\qquad C=1-M_\infty^2$$"),
        S("Discriminant:", r"$$B^2-4AC=(-2M_\infty^2)^2-4(1-M_\infty^2)^2=4\left[(M_\infty^2)^2-(1-M_\infty^2)^2\right]=4(2M_\infty^2-1)$$"),
        S("Rule: B^2 - 4AC < 0 elliptic; = 0 parabolic; > 0 hyperbolic."),
    ]
    st += rows_intro
    st.append(S("Table: mathematical behaviour of the velocity-potential equation.", table_rows))
    st.append(S(closing))
    st += extra_notes
    return st


# ---- 25-1c
rows_25 = [
    S(r"Case I, subsonic flow, $M_\infty=\tfrac12<1$, so $M_\infty^2=\tfrac14$:", r"$$B^2-4AC=4\left[\left(\tfrac14\right)^2-\left(\tfrac34\right)^2\right]=4\left[\tfrac1{16}-\tfrac9{16}\right]=-2<0$$"),
    S(r"Case II, sonic flow, $M_\infty=1$, so $M_\infty^2=1$:", r"$$B^2-4AC=4\left[1^2-0^2\right]=4>0$$"),
    S(r"Case III, supersonic flow, $M_\infty=2>1$, so $M_\infty^2=4$:", r"$$B^2-4AC=4\left[4^2-(-3)^2\right]=4(16-9)=28>0$$"),
]
tab_25 = r"$$\begin{array}{c|l|c|l} \text{Case} & \text{Compressible flow type} & B^2-4AC=4(2M_\infty^2-1) & \text{Behaviour}\\ \hline \text{I} & \text{Subsonic, } M_\infty=\tfrac12<1 & -2<0 & \text{Elliptic PDE}\\ \text{II} & \text{Sonic, } M_\infty=1 & 4>0 & \text{Hyperbolic PDE}\\ \text{III} & \text{Supersonic, } M_\infty=2>1 & 28>0 & \text{Hyperbolic PDE}\end{array}$$"

sols["25-1c"] = {
    "topic": "u1-t3", "kind": "numerical",
    "repeat": {"type": "none", "of": None, "note": "first appearance; m26-2 and a1-01 ask the same equation with Mach numbers given"},
    "solution": {
        "asks": "Find the type (elliptic, parabolic or hyperbolic) of the velocity-potential equation for subsonic, sonic and supersonic free-stream Mach numbers, using B^2 - 4AC. The paper gives no Mach numbers; sir's solution uses M = 1/2, 1 and 2.",
        "terms": [
            {"t": "Free-stream Mach number", "d": "$M_\\infty$ = flow speed divided by the speed of sound, far from the body."},
            {"t": "Velocity potential", "d": "$\\phi$ with velocity $=\\nabla\\phi$; it satisfies the second-order PDE given."},
        ],
        "given": [
            r"$(1-M_\infty^2)\phi_{xx}-2M_\infty^2\phi_{xy}+(1-M_\infty^2)\phi_{yy}=0$",
            r"Subsonic $M_\infty=\tfrac12$, sonic $M_\infty=1$, supersonic $M_\infty=2$ (sir's choice, the paper prints none)",
        ],
        "find": ["type of the equation for subsonic, sonic and supersonic flow"],
        "formulas": [
            {"name": "Discriminant", "latex": r"$$B^2-4AC=4(2M_\infty^2-1)$$", "where": "A = C = 1 - M^2, B = -2 M^2"},
        ],
        "why": "A, B, C all depend on M, so the discriminant is a function of M. Its sign decides the type: the equation changes character with the flow speed.",
        "steps": vp_steps(rows_25, tab_25, "Conclusion: the equation is elliptic for subsonic flow (M = 1/2) and hyperbolic for sonic (M = 1) and supersonic (M = 2) flow.", [
            S("Remark: the sign change is at M = 1/sqrt2 (D = 0, parabolic), not at M = 1. M = 1/2 is below it, so elliptic."),
        ]),
        "answer": "D = 4(2M^2 - 1). Subsonic M = 1/2: D = -2, elliptic. Sonic M = 1: D = 4, hyperbolic. Supersonic M = 2: D = 28, hyperbolic.",
        "checklist": [
            "equation (1) and general form (2)",
            "A = 1 - M^2, B = -2 M^2, C = 1 - M^2",
            "B^2 - 4AC simplified to 4(2 M^2 - 1)",
            "table with three cases and the values -2, 4, 28",
            "type of each case",
        ],
        "assumptions": [
            "The paper prints the range '1 <= M <= 1' and no Mach numbers; sir's solution uses M = 1/2, 1, 2 and this answer follows it.",
            "Discriminant method only, as sir does.",
        ],
        "explain": [
            "Put the given equation next to the general form and read A, B, C. The cross term has a minus sign and a 2, so B = -2 M squared.",
            "Squaring B gives 4 M^4 and 4AC gives 4 (1 - M^2)^2. The difference simplifies to 4 (2 M^2 - 1).",
            "Then plug in the three Mach numbers: -2 (elliptic), 4 and 28 (hyperbolic).",
        ],
        "examTip": "Write A, B, C and the simplified D = 4(2M^2 - 1) before the table. Slip: forgetting that (1 - M^2) is negative for M = 2, so (1 - M^2)^2 = 9.",
    },
    "check": [
        C("A at M=1/2", "1-0.25", 0.75),
        C("B at M=1/2", "-2*0.25", -0.5),
        C("D at M=1/2", "(-2*0.25)**2-4*(1-0.25)**2", -2.0),
        C("D at M=1", "(-2*1)**2-4*(1-1)**2", 4.0),
        C("D at M=2", "(-2*4)**2-4*(1-4)**2", 28.0),
        C("D formula M=2", "4*(2*4-1)", 28.0),
    ],
}

# ---- m26-2
rows_m = [
    S(r"Case I, subsonic flow, $M_\infty=\tfrac12<1$, $M_\infty^2=\tfrac14$:", r"$$B^2-4AC=4\left[\tfrac1{16}-\tfrac9{16}\right]=4(2\cdot\tfrac14-1)=-2<0$$"),
    S(r"Case II, printed as sonic flow, $M_\infty=\dfrac1{\sqrt2}$, $M_\infty^2=\tfrac12$:", r"$$B^2-4AC=4\left[\left(\tfrac12\right)^2-\left(\tfrac12\right)^2\right]=4(2\cdot\tfrac12-1)=0$$"),
    S(r"Case III, supersonic flow, $M_\infty=\sqrt2>1$, $M_\infty^2=2$:", r"$$B^2-4AC=4\left[2^2-(-1)^2\right]=4(4-1)=12>0$$"),
]
tab_m = r"$$\begin{array}{c|l|c|l} \text{Case} & \text{Flow} & B^2-4AC=4(2M_\infty^2-1) & \text{Behaviour}\\ \hline \text{I} & \text{Subsonic, } M_\infty=\tfrac12<1 & -2<0 & \text{Elliptic PDE}\\ \text{II} & \text{Sonic (as printed), } M_\infty=\tfrac1{\sqrt2} & 0 & \text{Parabolic PDE}\\ \text{III} & \text{Supersonic, } M_\infty=\sqrt2>1 & 12>0 & \text{Hyperbolic PDE}\end{array}$$"
sols["m26-2"] = {
    "topic": "u1-t3", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-1c", "note": "Same equation and method as Q1(c) April 2025; Mach numbers 1/2, 1/sqrt2, sqrt2 are given", "tier": "different"},
    "solution": {
        "asks": "Find the type of the velocity-potential equation for M = 1/2, M = 1/sqrt2 (printed as sonic) and M = sqrt2, using B^2 - 4AC.",
        "terms": [
            {"t": "Discriminant", "d": "$B^2-4AC=4(2M_\\infty^2-1)$ for this equation."},
        ],
        "given": [
            r"$(1-M_\infty^2)\phi_{xx}-2M_\infty^2\phi_{xy}+(1-M_\infty^2)\phi_{yy}=0$",
            r"$M_\infty=\tfrac12$ (subsonic), $M_\infty=\tfrac1{\sqrt2}$ (printed as sonic), $M_\infty=\sqrt2$ (supersonic)",
        ],
        "find": ["type of the equation in each case"],
        "formulas": [
            {"name": "Discriminant", "latex": r"$$B^2-4AC=4(2M_\infty^2-1)$$", "where": "A = C = 1 - M^2, B = -2 M^2"},
        ],
        "why": "Same method as April 2025: the sign of 4(2M^2 - 1) gives the type. The middle value M = 1/sqrt2 makes it exactly zero.",
        "steps": vp_steps(rows_m, tab_m, "Conclusion: elliptic for M = 1/2, parabolic for M = 1/sqrt2 and hyperbolic for M = sqrt2.", [
            S("Note: the paper calls M = 1/sqrt2 sonic. Write the value you are given and its D. For true sonic flow, M = 1, D = 4 > 0, so hyperbolic."),
        ]),
        "answer": "M = 1/2: D = -2, elliptic. M = 1/sqrt2: D = 0, parabolic. M = sqrt2: D = 12, hyperbolic.",
        "checklist": [
            "A, B, C identified",
            "D = 4(2 M^2 - 1)",
            "D = -2 at M = 1/2",
            "D = 0 at M = 1/sqrt2",
            "D = 12 at M = sqrt2",
            "type for each case in a table",
        ],
        "assumptions": [
            "The paper labels M = 1/sqrt2 as sonic; physically sonic is M = 1. The answer uses the value given and notes the label.",
            "Discriminant method. Sir's eigenvalue slide calls M = 1/sqrt2 hyperbolic because it puts B instead of B/2 in the matrix; use the discriminant result.",
        ],
        "explain": [
            "Same steps as the April question with different Mach numbers.",
            "At M = 1/sqrt2 the square M^2 is exactly 1/2, so 2 M^2 - 1 = 0 and the equation is parabolic.",
            "At M = sqrt2, M^2 = 2, so D = 4 x 3 = 12, hyperbolic.",
        ],
        "examTip": "Do not skip the case M = 1/sqrt2: it is the one case that gives zero. State parabolic and add the one-line note about the label.",
    },
    "check": [
        C("D at M=1/2", "4*(2*0.25-1)", -2.0),
        C("D at M=1/sqrt2", "4*(2*(1/sqrt(2))**2-1)", 0.0),
        C("D at M=sqrt2", "4*(2*sqrt(2)**2-1)", 12.0),
        C("D from A,B,C at sqrt2", "(-2*2)**2-4*(1-2)**2", 12.0),
        C("D from A,B,C at 1/sqrt2", "(-2*0.5)**2-4*(1-0.5)**2", 0.0),
    ],
}

# ---- a1-01
rows_a = [
    S(r"Case I, subsonic flow, $M_\infty=\dfrac1{\sqrt2}<1$, $M_\infty^2=\tfrac12$:", r"$$B^2-4AC=4\left[\left(\tfrac12\right)^2-\left(\tfrac12\right)^2\right]=4(2\cdot\tfrac12-1)=0$$"),
    S(r"Case II, sonic flow, $M_\infty=1$, $M_\infty^2=1$:", r"$$B^2-4AC=4\left[1^2-0^2\right]=4>0$$"),
    S(r"Case III, supersonic flow, $M_\infty=2>1$, $M_\infty^2=4$:", r"$$B^2-4AC=4\left[4^2-(-3)^2\right]=4(16-9)=28>0$$"),
]
tab_a = r"$$\begin{array}{c|l|c|l} \text{Case} & \text{Flow} & B^2-4AC=4(2M_\infty^2-1) & \text{Behaviour}\\ \hline \text{I} & \text{Subsonic, } M_\infty=\tfrac1{\sqrt2}<1 & 0 & \text{Parabolic PDE}\\ \text{II} & \text{Sonic, } M_\infty=1 & 4>0 & \text{Hyperbolic PDE}\\ \text{III} & \text{Supersonic, } M_\infty=2>1 & 28>0 & \text{Hyperbolic PDE}\end{array}$$"
sols["a1-01"] = {
    "topic": "u1-t3", "kind": "numerical",
    "repeat": {"type": "concept", "of": "25-1c", "note": "Same equation and method as Q1(c) April 2025; M = 1/sqrt2 replaces M = 1/2, so the subsonic case is parabolic", "tier": "different"},
    "solution": {
        "asks": "Find the type of the velocity-potential equation for M = 1/sqrt2 (subsonic), M = 1 (sonic) and M = 2 (supersonic).",
        "terms": [
            {"t": "Discriminant", "d": "$B^2-4AC=4(2M_\\infty^2-1)$ for this equation."},
        ],
        "given": [
            r"$(1-M_\infty^2)\phi_{xx}-2M_\infty^2\phi_{xy}+(1-M_\infty^2)\phi_{yy}=0$",
            r"$M_\infty=\tfrac1{\sqrt2}$, $M_\infty=1$, $M_\infty=2$",
        ],
        "find": ["type of the equation in each case"],
        "formulas": [
            {"name": "Discriminant", "latex": r"$$B^2-4AC=4(2M_\infty^2-1)$$", "where": "A = C = 1 - M^2, B = -2 M^2"},
        ],
        "why": "Same method as April 2025. Here the subsonic case sits exactly on the boundary D = 0, so it is parabolic, not elliptic.",
        "steps": vp_steps(rows_a, tab_a, "Conclusion: parabolic for M = 1/sqrt2, hyperbolic for M = 1 and M = 2.", [
            S("Note: the subsonic value M = 1/sqrt2 is exactly the point where the type changes from elliptic (M < 1/sqrt2) to hyperbolic (M > 1/sqrt2)."),
        ]),
        "answer": "M = 1/sqrt2: D = 0, parabolic. M = 1: D = 4, hyperbolic. M = 2: D = 28, hyperbolic.",
        "checklist": [
            "A, B, C identified",
            "D = 4(2 M^2 - 1)",
            "D = 0 at M = 1/sqrt2, parabolic",
            "D = 4 at M = 1 and D = 28 at M = 2, hyperbolic",
            "type for each case in a table",
        ],
        "assumptions": [
            "The assignment prints the range '1 <= M <= 1', which is unreadable as a range; the three Mach numbers given in the question are used.",
            "Discriminant method.",
        ],
        "explain": [
            "Same working as the April question; only the Mach numbers differ.",
            "Because M^2 = 1/2 makes 2 M^2 - 1 equal to zero, the first case is parabolic, not elliptic. Many students write elliptic because the flow is subsonic.",
            "M = 1 and M = 2 give positive values 4 and 28, so hyperbolic.",
        ],
        "examTip": "Do not write 'subsonic means elliptic'. Use the number: here D = 0, so parabolic.",
    },
    "check": [
        C("D at M=1/sqrt2", "4*(2*(1/sqrt(2))**2-1)", 0.0),
        C("D from A,B,C at 1/sqrt2", "(-2*0.5)**2-4*(1-0.5)**2", 0.0),
        C("D at M=1", "4*(2*1-1)", 4.0),
        C("D at M=2", "4*(2*4-1)", 28.0),
        C("D from A,B,C at M=2", "(-2*4)**2-4*(1-4)**2", 28.0),
    ],
}

# ---------------------------------------------------------------- unit.json
unit = {
    "id": "u1", "no": 1,
    "title": "Governing equations, boundary conditions and type of PDE",
    "syllabus": "Continuity, momentum, energy, boundary conditions, turbulence averaging, PDE types (elliptic, parabolic, hyperbolic)",
    "blurb": "The flow chart of a CFD code, the general transport equation, boundary conditions, and classifying a second-order PDE with B^2 - 4AC.",
    "weight": "One of five end-semester questions: 14 of 70 marks (part (a) 7 marks theory, then part (b) OR part (c), 7 marks each). MST-1 asks the same flow chart (4 marks) and the velocity-potential classification (6 marks).",
    "topicOrder": ["u1-t1", "u1-t2", "u1-t3"],
    "numericalTypes": [
        {"id": "N1", "name": "Classify a second-order PDE",
         "formula": r"$B^2-4AC$",
         "asked": ["25-1b", "25-1c", "m26-2", "a1-01"],
         "how": "Read A, B, C from the coefficients of phi_xx, phi_xy, phi_yy. Compute B^2 - 4AC. Negative elliptic, zero parabolic, positive hyperbolic. Table the cases."}
    ],
    "revision": {
        "formulas": [
            {"name": "Discriminant", "latex": r"$B^2-4AC$", "symbols": "A, B, C coefficients of phi_xx, phi_xy, phi_yy; < 0 elliptic, = 0 parabolic, > 0 hyperbolic"},
            {"name": "Velocity-potential discriminant", "latex": r"$4(2M_\infty^2-1)$", "symbols": "M_inf free-stream Mach number; A = C = 1 - M^2, B = -2 M^2"},
            {"name": "Euler-Tricomi discriminant", "latex": r"$-4x$", "symbols": "A = 1, B = 0, C = x"},
            {"name": "General transport equation", "latex": r"$\dfrac{\partial(\rho\phi)}{\partial t}+\nabla\cdot(\rho\phi\vec V)=S_\phi+\nabla\cdot(\Gamma\nabla\phi)$", "symbols": "phi transported quantity; S source; Gamma diffusion coefficient"},
            {"name": "Flux BC", "latex": r"$q''=-k\dfrac{dT}{dx}$", "symbols": "q'' heat flux; k conductivity; insulated means dT/dx = 0"},
            {"name": "Robin BC", "latex": r"$-k\dfrac{dT}{dx}=h(T-T_\infty)$", "symbols": "h heat transfer coefficient; T_inf fluid temperature"},
        ],
        "definitions": [
            {"term": "CFD", "def": "Numerical simulation of fluid flow and heat transfer by solving the governing equations on a computer."},
            {"term": "Dirichlet BC", "def": "The value of the variable is specified at the boundary."},
            {"term": "Neumann BC", "def": "The flux (gradient) is specified at the boundary; insulated means zero gradient."},
            {"term": "Robin BC", "def": "Convective condition relating gradient and value, -k dT/dx = h (T - T_inf)."},
            {"term": "Elliptic / parabolic / hyperbolic", "def": "Discriminant B^2 - 4AC negative / zero / positive."},
        ],
        "mustDraw": [
            {"title": "CFD code flow chart", "hint": "three boxes with arrows: Pre-Processor (5 points), Solver (4 points), Post-Processing (3 points)"},
            {"title": "Table of PDE type against the parameter", "hint": "columns: case, parameter value, B^2 - 4AC, behaviour"},
        ],
        "twoMarkers": [
            {"q": "Define CFD.", "a": "Numerical simulation of fluid flow and heat transfer by solving the governing equations on a computer."},
            {"q": "Name the three parts of a CFD code.", "a": "Pre-processor, solver, post-processor."},
            {"q": "State the discriminant rule.", "a": "B^2 - 4AC < 0 elliptic, = 0 parabolic, > 0 hyperbolic."},
            {"q": "Write the Robin condition at x = 0.", "a": "-k dT/dx = h (T - T_inf)."},
        ],
        "sevenMarkers": [
            {"title": "Flow chart of a CFD code (25-1a, m26-1)",
             "steps": ["three boxes with arrows: Pre-Processor, Solver, Post-Processing",
                       "pre-processor: domain, mesh, physical model, properties, initial and boundary conditions",
                       "solver: pressure-velocity coupling (SIMPLE, SIMPLEC, PISO), discretisation, convergence criterion, initialise",
                       "post-processor: vector and contour plots, line and surface plots, data file"],
             "keywords": ["pre-processor", "solver", "post-processor", "SIMPLE", "convergence"]},
            {"title": "Type of a second-order PDE (25-1b, 25-1c, m26-2, a1-01)",
             "steps": ["write the equation and the general form",
                       "read A, B, C",
                       "compute B^2 - 4AC (velocity potential 4(2M^2 - 1), Euler-Tricomi -4x)",
                       "table of cases with value and type",
                       "one-line conclusion"],
             "keywords": ["B^2 - 4AC", "elliptic", "parabolic", "hyperbolic", "table"]},
        ],
        "checklist": [
            "Draw the three boxes before writing bullets",
            "Write A, B and C before the discriminant",
            "Use the discriminant, not the eigenvalue slide",
            "Give D with its sign and the type in every case row",
        ],
    },
    "map": [
        {"h": "★★★ CFD code flow chart: April 2025 Q1(a) and MST-1 Q1",
         "sub": ["25-1a (7 marks) = m26-1 (4 marks), same question", "Pre-processor 5 points, solver 4, post-processor 3"]},
        {"h": "★★★ Velocity-potential type: 3x (April 2025 Q1(c), MST-1 Q2, Assignment 1 Q1)",
         "sub": ["D = 4(2M^2 - 1)", "April: M = 1/2, 1, 2 gives -2, 4, 28", "MST-1: M = 1/2, 1/sqrt2, sqrt2 gives -2, 0, 12", "A1: M = 1/sqrt2, 1, 2 gives 0, 4, 28"]},
        {"h": "★★ Euler-Tricomi type: April 2025 Q1(b)",
         "sub": ["D = -4x; elliptic x > 0, parabolic x = 0, hyperbolic x < 0"]},
        {"h": "★ Boundary conditions and the transport equation: short theory",
         "sub": ["Dirichlet, Neumann, Robin, interface", "mass, momentum, energy from one equation"]},
    ],
}


def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


dump("unit.json", unit)
dump("topic-1.json", t1)
dump("topic-2.json", t2)
dump("topic-3.json", t3)
dump("pyq-solutions.json", sols)

n = sum(len(v.get("check", [])) for v in sols.values())
n += sum(len(q.get("check", [])) for t in (t2, t3) for q in t["recall"].get("numerical", []))
print("written; numerical checks:", n)
