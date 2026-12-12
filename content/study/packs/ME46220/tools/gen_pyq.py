"""Writes packs/ME46220/pyq-source.json: the 9 MST questions (kept as they are) + the 15 parts of the April 2025 end-sem + the 12 assignment problems.
Texts are word for word with math written in plain text, like the other packs. Run: python -I tools/gen_pyq.py"""
import json, pathlib

PACK = pathlib.Path(__file__).resolve().parent.parent
mst = json.load(open(PACK / "pyq-source.json", encoding="utf-8"))
mst = [q for q in mst if q["id"].startswith("m26")]
for q in mst:
    q.setdefault("code", "")

APR = "End-sem April 2025 (ME46707)"


def apr(i, label, unit, text, note):
    return {"id": i, "year": "2025", "exam": APR, "code": "ME46707", "label": label, "marks": 7, "marksNote": note, "slotUnit": unit, "text": text, "source": "verbatim", "or": False}


NOTE_A = "(a) compulsory; attempt (b) OR (c)"
NOTE_B = "(b) OR (c) of the same unit"
BC_DUCT = ("Consider one-dimensional steady flow of a constant-density fluid through a duct with constant c/s area as shown in figure, which is governed by the Navier-Stokes equation: "
           "d/dx(rho u) = 0 and d/dx(rho u u) = - dP/dx subjected to boundary conditions: ")
FORM_DUCT = ("If the finite volume based discretized momentum equation and pressure correction equation is of the form: u_i = u_i* + d_i [P'_I - P'_(I+1)] and "
             "[C_AP] P'_P = [C_AE] P'_E + [C_AW] P'_W + S_u, then determine the corrected pressure field at nodes ")
CD_COMMON = ("Consider one-dimensional steady-state convection-diffusion transport of a property phi as shown in figure, which is governed by the following differential equation: "
             "d/dx(rho u phi) = d/dx(tau dphi/dx), 0 m <= x <= 2 m; subjected to boundary conditions: phi(x=0 m) = 1 and phi(x=2 m) = 0. "
             "The density is 1 kg/m^3, velocity is 2 m/s and viscosity is 0.8 kg/ms. If the finite volume based discretized equation with the ")
CD_TAIL = " of the form: [C_AP] phi_P = [C_AE] phi_E + [C_AW] phi_W + S_u, then determine the property variation in the domain using Gauss-Elimination method. Take dx = 0.4 m."
A = [
    apr("25-1a", "Q1(a)", "u1", "Draw the basic structure of computational fluid dynamics code using flow chart.", NOTE_A),
    apr("25-1b", "Q1(b)", "u1", "Consider two-dimensional Euler-Tricomi's differential equation is described as: d2phi/dx2 + x d2phi/dy2 = 0, -1 < x < 1. "
        "Predict the mathematical behavior of this equation within the region -1 < x < 1.", NOTE_B),
    apr("25-1c", "Q1(c) (OR)", "u1", "Consider two-dimensional Velocity-Potential equation for compressible flow is described as: (1 - M_inf^2) d2phi/dx2 - 2 M_inf^2 d2phi/dxdy + (1 - M_inf^2) d2phi/dy2 = 0, "
        "1 <= M_inf <= 1 where M_inf is free stream Mach number. Predict the mathematical behavior of this equation for (i) Subsonic flow (M_inf < 1), (ii) Sonic flow (M_inf = 1) and (iii) Supersonic flow (M_inf > 1).", NOTE_B),
    apr("25-2a", "Q2(a)", "u2", "Explain the accuracy of finite difference solutions on basis of (i) Consistency (ii) Stability and (iii) Convergence.", NOTE_A),
    apr("25-2b", "Q2(b)", "u2", "Consider one-dimensional steady state heat conduction with uniform internal heat generation of 1000 W/m^3, which is governed by the following differential equation: "
        "k d2T/dx2 + q_G = 0, 0 cm <= x <= 2 cm; subjected to boundary conditions: T(x=0 cm) = 100 C and T(x=2 cm) = 200 C. The thermal conductivity of material is 0.5 W/m C. "
        "If finite difference based discretized equation with central difference scheme is of the form: 2 T_i = T_(i+1) + T_(i-1) + S_u(i), then calculate the temperature distribution in the domain using Gauss-Elimination method. Take dx = 0.5 cm.", NOTE_B),
    apr("25-2c", "Q2(c) (OR)", "u2", "Consider one-dimensional transient heat conduction through a thin plate, which is governed by the following differential equation: dT/dt = alpha d2T/dx2, 0 cm <= x <= 2 cm; "
        "subjected to initial condition T(x, t=0) = 200 C and boundary conditions: T(x=0, t) = 0 C and dT/dx at (x = 2 cm, t) = 0. The thermophysical properties of thin plate is: k = 10 W/mK, rho c = 10 x 10^6 J/m^3 K. "
        "If finite difference based discretized equation with fully implicit scheme is of the form: (1 + 2 Fo) T_i = (Fo) T_(i+1) + (Fo) T_(i-1) + S_u(i), then calculate the transient temperature distribution of the thin plate using Gauss-Elimination method. Take dx = 0.004 m and dt = 8 s.", NOTE_B),
    apr("25-3a", "Q3(a)", "u3", "Explain the general solution procedure of finite volume method for diffusion problem.", NOTE_A),
    apr("25-3b", "Q3(b)", "u3", "Consider one-dimensional steady-state heat conduction in an insulated rod with uniform internal heat generation of 20 x 10^3 W/m^3, which is governed by following differential equation: "
        "d/dx(k A dT/dx) + A q_G = 0, 0 m <= x <= 1.0 m; subjected to boundary conditions: T(x=0 m) = 100 C and T(x=1.0 m) = 500 C. The thermal conductivity is 5 W/mK. "
        "If finite volume based discretized equation for diffusion term is of the form: [C_AP] T_P = [C_AE] T_E + [C_AW] T_W + S_u, then determine the temperature distribution in a rod using Gauss-Elimination method. Take A = 0.01 m^2 and dx = 0.25 m.", NOTE_B),
    apr("25-3c", "Q3(c) (OR)", "u3", "Consider one-dimensional transient heat conduction through a thin plate, which is governed by the following differential equation: d/dt(rho c T) = d/dx(k dT/dx), 0 cm <= x <= 2 cm; "
        "subjected to initial condition T(x, t=0) = 200 C and boundary conditions: T(x=0, t) = 0 C and dT/dx at (x = 2 cm, t) = 0. The thermophysical properties of thin plate is: k = 10 W/mK, rho c = 10 x 10^6 J/m^3 K. "
        "If finite volume based discretized equation with fully implicit scheme is of the form: [C_AP] T_P = [C_AE] T_E + [C_AW] T_W + S_u, then determine the transient temperature distribution of the thin plate using Gauss-Elimination method. Take dx = 0.004 m and dt = 8 s.", NOTE_B),
    apr("25-4a", "Q4(a)", "u4", "Explain the assessment of the central differencing scheme for convection-diffusion problem on the basis of the different properties of discretization scheme: (i) Conservativeness (ii) Boundedness and (iii) Transportiveness.", NOTE_A),
    apr("25-4b", "Q4(b)", "u4", CD_COMMON + "central differencing scheme for convective and diffusive terms is" + CD_TAIL, NOTE_B),
    apr("25-4c", "Q4(c) (OR)", "u4", CD_COMMON + "upwind differencing scheme for convective and diffusive terms is" + CD_TAIL, NOTE_B),
    apr("25-5a", "Q5(a)", "u5", "Draw the general solution methodology of SIMPLE algorithm for pressure-velocity coupling in steady flow using flow chart.", NOTE_A),
    apr("25-5b", "Q5(b)", "u5", BC_DUCT + "u(x=0) = 15 m/s and P(x=L) = 10 Pa. " + FORM_DUCT + "I = A and B and velocity field at faces i = 2 and 3 using SIMPLE algorithm. "
        "Take d2 = 2.5 and d3 = 7.5. Assume initial guessed velocity field: u2* = 5 m/s, and u3* = 5 m/s.", NOTE_B),
    apr("25-5c", "Q5(c) (OR)", "u5", BC_DUCT + "u(x=0) = 10 m/s and P(x=L) = 0 Pa. " + FORM_DUCT + "I = A, B and C and velocity field at faces i = 2, 3 and 4 using SIMPLE algorithm. "
        "Assume initial guessed velocity field: u2* = 8 m/s, u3* = 11 m/s, and u4* = 7 m/s. (The paper does not print d.)", NOTE_B),
]


def asg(i, label, unit, text, exam):
    return {"id": i, "year": "2026", "exam": exam, "code": None, "label": label, "marks": None, "marksNote": "assignment", "slotUnit": unit, "text": text, "source": "verbatim", "or": False}


A1, A2, A3 = "Assignment 1 (2026)", "Assignment 2 (2026)", "Assignment 3 (2026)"
S = [
    asg("a1-01", "A1 Q1", "u1", "Consider two-dimensional Velocity-Potential equation for compressible flow is described as: (1 - M_inf^2) d2phi/dx2 - 2 M_inf^2 d2phi/dxdy + (1 - M_inf^2) d2phi/dy2 = 0, 1 <= M_inf <= 1, "
        "where M_inf is free stream Mach number. Predict the mathematical behaviour of this equation for (i) Subsonic flow (M_inf = 1/sqrt(2) < 1), (ii) Sonic flow (M_inf = 1) and (iii) Supersonic flow (M_inf = 2 > 1).", A1),
    asg("a1-02", "A1 Q2", "u2", "Consider the one-dimensional steady-state heat conduction in a plane slab of length 20 cm with internal heat generation of 1000 - 5T W/m^3. The left end of the slab (x = 0) is maintained at 300 C. "
        "The right end of the slab (x = 20 cm) is being heated by a heater for which the heat flux is 1000 W/m^2. Take k = 1 W/m C. Determine the steady-state temperature distribution in plane slab and heat flux at x = 0 using finite difference method considering 5 equally spaced node points. "
        "Also compare the numerical solution obtained using finite difference method with the analytical solution for steady-state temperature distribution in plane slab is given by: T(x) = 232 e^(sqrt(5) x) - 132 e^(-sqrt(5) x) + 200, q at x=0 = -814 W/m^2. "
        "Table-1: nodes 1 to 5 at x = 0.0, 0.05, 0.10, 0.15, 0.20 m, columns analytical solution and numerical solution.", A1),
    asg("a1-03", "A1 Q3", "u2", "Consider one-dimensional transient heat conduction in a plane slab of thickness 2b is initially at temperature T0 = 30 C. At certain time t > 0, the boundary temperatures at x = -b and +b are raised to Tb = 250 C. Take b = 5 mm. "
        "The thermophysical properties of plane slab is given by: k = 0.25 W/mK, rho = 1300 kg/m^3, c = 2000 J/kg K. Calculate the transient temperature distribution of plane slab using the finite difference method considering FTCS Scheme with (i) Fully Explicit Scheme (theta = 0) (ii) Fully Implicit Scheme (theta = 1). "
        "Also compare the numerical solution with the analytical solution for transient temperature distribution in plane slab given by: (T(x,t) - Tb)/(T0 - Tb) = 2 sum_{n=1}^{inf} [sin(lambda_n b)/(lambda_n b)] cos(lambda_n x) exp(-alpha lambda_n^2 t), where lambda_n b = (2n - 1) pi/2. "
        "Table-2a (fully explicit) and Table-2b (fully implicit): nodes 1 to 5, time steps 1 to 4, analytical and numerical solution.", A1),
    asg("a2-01", "A2 Q1", "u3", "Consider 1D steady state heat conduction in a plane slab of width 2a with internal heat generation of 20,000 W/m^3. The plane slab on both the sides is exposed to ambient temperature of 20 C and convective heat transfer coefficient of 20 W/m^2 C. "
        "Take a = 0.1 m, k = 2 W/m C. Determine the steady-state temperature distribution in plane slab using finite volume method considering 4 equally spaced control volumes. Also compare the numerical solution obtained using finite volume method with the analytical solution for steady-state temperature distribution in plane slab given by: T(x) = 170 - 5000 x^2. "
        "Table-1: the heat generation in the plane slab is temperature independent; nodes 1 to 5 at x = 0.0, 0.05, 0.10, 0.15, 0.20 m.", A2),
    asg("a2-02", "A2 Q2", "u3", "Consider a one-dimensional steady-state heat transfer in a rectangular fin of length 2 cm, thickness 2 mm, and breadth 20 cm is attached to a plane wall at a base temperature of 225 C. The fin is exposed to an ambient whose heat transfer coefficient is 15 W/m^2 C and is at a temperature of 25 C. Take k = 45 W/m C. "
        "Determine temperature distribution and heat loss from the surface of fin using finite volume method considering 4 equally spaced control volumes. Also compare the numerical solution with the analytical solution for temperature distribution in fin given by: (T(x) - T_inf)/(T_w - T_inf) = cos m(L - x)/cos mL, Q = sqrt(h P k A)(T_w - T_inf) tanh mL, where m = sqrt(hP/kA). "
        "Table-2: nodes 1 to 5 at x = 0, 0.005, 0.010, 0.015, 0.020 m.", A2),
    asg("a2-03", "A2 Q3", "u3", "Consider one-dimensional unsteady-state heat conduction in a plane slab of width 2a is initially at temperature of 120 C. At certain time t > 0, both the sides of the plane slab are exposed to ambient at a temperature of 20 C and convective heat transfer coefficient of 20 W/m^2 C. Take a = 0.1 m. "
        "The thermophysical properties of plane slab is given by: k = 2 W/mK, rho = 1000 kg/m^3, c = 20 J/kg K. Calculate the transient temperature distribution of plane slab using the finite volume method considering 4 equally spaced control volumes, FTCS Scheme with (i) Fully Explicit Scheme (theta = 0) (ii) Fully Implicit Scheme (theta = 1). "
        "Also compare with the analytical solution: (T(x,t) - T_inf)/(T_i - T_inf) = 4 sum_{n=1}^{inf} [sin(lambda_n)/(2 lambda_n + sin(2 lambda_n))] cos(lambda_n x/a) exp(-alpha lambda_n^2 t/a^2), where lambda_n tan(lambda_n) = h a/k. "
        "Table-3a (fully explicit) and Table-3b (fully implicit): nodes 1 to 5, time steps 1 to 4.", A2),
    asg("a3-01", "A3 Q1", "u4", "Air stream flows over a thin-film electronic plate of length 0.6 m at a uniform velocity of 0.4 m/s as shown in figure. The leading edge (x = 0) is subjected to a fixed inlet temperature of 200 C while the trailing edge (x = 0.6 m) is kept at insulated. "
        "An electric current passing through the plate creates a constant internal volumetric heat generation of 40 W/m^3. Take thermophysical properties of air: rho = 1.1 kg/m^3 and Gamma = 0.08 kg/m s. Calculate the steady-state temperature distribution in the domain using the finite volume method with the Central differencing scheme (CDS) considering 4 equally spaced control volume. "
        "Also compare the numerical solution with the analytical solution: T(x) = T0 + (q_G/(rho u)) x + (q_G Gamma/(rho u)^2) [exp(-rho u L/Gamma) - exp(rho u (x - L)/Gamma)]. Table-1: nodes 1 to 5 (the printed table lists x = 0.0, 0.5, 1.0, 1.5, 2.0).", A3),
    asg("a3-02", "A3 Q2", "u4", "Air flows over a flat plate of length 0.5 m at a uniform velocity of 0.1 m/s as shown in figure. The leading edge (x = 0) is subjected to a constant heating of 200 W/m^2, while the trailing edge (x = 0.5 m) is cooled at a fixed temperature of 30 C. "
        "Take thermophysical properties of air: rho = 1.0 kg/m^3 and Gamma = 0.02 kg/m s. Calculate the steady-state temperature distribution in the domain using the finite volume method with the upwind differencing scheme (UDS) considering 4 equally spaced control volume. "
        "Also compare the numerical solution with the analytical solution: T(x) = T_L + (q0/(rho u)) [exp(rho u L/Gamma) - exp(rho u x/Gamma)].", A3),
    asg("a3-03", "A3 Q3", "u4", "Air enters a micro-channel test section on a flat plate of length 0.2 m at a uniform velocity of 0.05 m/s as shown in figure. The leading edge (x = 0) is subjected to a constant heating of 500 W/m^2, while the trailing edge (x = 0.2 m) is kept at a fixed temperature of 320 K. "
        "Take thermophysical properties of air: rho = 1.0 kg/m^3, Cp = 1000 J/kg K and k = 0.025 W/m K. Calculate the steady-state temperature distribution in the domain using the finite volume method with the QUICK differencing scheme considering 4 equally spaced control volume. "
        "Also compare the numerical solution with the analytical solution: T(x) = T_L + (q0/(rho u)) [exp(rho u L/Gamma) - exp(rho u x/Gamma)].", A3),
    asg("a3-04", "A3 Q4", "u5", "Consider one dimensional steady flow of constant-density fluid through a duct with constant c/s area, as shown in figure (u1 = 15 m/s, P_C = 10 Pa). Calculate the corrected pressure field at nodes I = A, B and velocity field at faces i = 2, 3 using SIMPLE algorithm. "
        "Take d2 = 2.5 and d3 = 7.5. Assume initial guessed velocity field: u2* = 5 m/s, and u3* = 5 m/s.", A3),
    asg("a3-05", "A3 Q5", "u5", "Consider one dimensional steady flow of constant-density fluid through a duct with constant c/s area, as shown in figure (u1 = 10 m/s, P_D = 0 Pa). Calculate the corrected pressure field at nodes I = A, B and C and velocity field at faces i = 2, 3 and 4 using SIMPLE algorithm. "
        "Assume initial guessed velocity field: u2* = 8 m/s, u3* = 11 m/s and u4* = 7 m/s. (d is not printed.)", A3),
    asg("a3-06", "A3 Q6", "u5", "Consider one dimensional steady flow of a constant-density fluid through a linearly tapering duct as shown in Figure. The inlet cross-sectional area is A1 = 0.1 m^2 and decreases at each subsequent face: A2 = 0.08 m^2, A3 = 0.06 m^2 and A4 = 0.04 m^2 (u1 = 5 m/s, P_C = 50 Pa). "
        "Calculate the corrected pressure field at nodes I = A, B and velocity field at faces i = 2, 3 using SIMPLE algorithm. Take d2 = 1.5 and d3 = 2.0. Assume initial guessed velocity field: u2* = 6 m/s, and u3* = 7 m/s.", A3),
]
allq = A + mst + S
ids = [q["id"] for q in allq]
assert len(ids) == len(set(ids)), "duplicate ids"
json.dump(allq, open(PACK / "pyq-source.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(len(allq), "questions;", dict(collections.Counter(q["slotUnit"] for q in allq)))
