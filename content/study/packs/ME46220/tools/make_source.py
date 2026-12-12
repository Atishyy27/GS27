"""Write packs/ME46220/pyq-source.json: CFD questions word for word.
MSTs transcribed by hand (Opus, 3 Dec 2026) from raw/png/mst1_2026.jpg and mst2_2026.jpg.
End-sem papers 2022-2025: NOT on the laptop yet (he is collecting them); add them here when they arrive."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)


def q(id_, label, marks, unit, text, exam, note=None):
    return {"id": id_, "year": "2026", "exam": exam, "code": "", "label": label, "marks": marks,
            "marksNote": note, "slotUnit": unit, "text": text, "source": "verbatim", "or": False}


M1, M2 = "MST-1 2 Sep 2026", "MST-2 15 Oct 2026"
Q = [
    q("m26-1", "MST-1 Q1", 4, "u1", "Draw the basic structure of computational fluid dynamics code using flow chart.", M1, "all compulsory"),
    q("m26-2", "MST-1 Q2", 6, "u1", "Consider two-dimensional velocity-potential equation for compressible fluid flow is described as: (1 - M_inf^2) d2phi/dx2 - 2 M_inf^2 d2phi/dxdy + (1 - M_inf^2) d2phi/dy2 = 0, where M_inf is free stream Mach number. Predict the mathematical behaviour of this equation for (i) Subsonic flow [M_inf (= 1/2) < 1], (ii) Sonic flow [M_inf = 1/sqrt(2)] and (iii) Supersonic flow [M_inf (= sqrt(2)) > 1].", M1, "all compulsory"),
    q("m26-3", "MST-1 Q3", 10, "u2", "Consider one dimensional steady-state heat conduction with uniform heat generation of (1273 - T) W/m^3 in plane slab, which is governed by the following governing differential equation: k d2T/dx2 + q_G = 0, 0 cm <= x <= 50 cm, and subjected to boundary conditions: T at x = 0 cm = 373 K and q at x = 50 cm = 1000 W/m^2. Determine the steady-state temperature distribution in plane slab using finite difference method considering 5 equally spaced node points. Take k = 1 W/mK.", M1, "Q3 OR Q4"),
    q("m26-4", "MST-1 Q4 (OR)", 10, "u2", "Consider one-dimensional transient heat conduction in a plane slab, which is governed by the following differential equation: dT/dt = alpha d2T/dx2, 0 mm <= x <= 5 mm; subjected to initial condition T(x, t=0) = 30 C and boundary conditions: dT/dx at x = 0 mm = 0 and T at x = 5 mm = 250 C. The thermophysical properties of plane slab is given by: k = 0.25 W/mK, rho = 1300 kg/m^3 and c = 2000 J/kg.K. Determine the transient temperature distribution in the plane slab using the finite difference method considering FTCS Scheme with fully implicit scheme. Take dx = 1.25 mm and dt = 16.25 s.", M1, "Q3 OR Q4"),
    q("m26b-1a", "MST-2 Q1(a)", 4, "u3", "State the general solution procedure of finite volume method for diffusion problem.", M2, "all compulsory"),
    q("m26b-1b", "MST-2 Q1(b)", 6, "u3", "Consider a one-dimensional steady-state heat transfer in a rectangular fin of length 2 cm, thickness 2 mm, and breadth 20 cm is attached to a plane wall at a base temperature of 225 C. The fin is exposed to an ambient whose heat transfer coefficient is 15 W/m^2 C and is at a temperature of 25 C. Take k = 45 W/m C. Determine temperature distribution and heat loss from the surface of fin using finite volume method considering 4 equally spaced control volumes.", M2, "Q1(b) OR Q1(c)"),
    q("m26b-1c", "MST-2 Q1(c) (OR)", 6, "u3", "Consider one-dimensional unsteady-state heat conduction in a plane slab of width 2a is initially at temperature of 120 C. At certain time t > 0, both the sides of the plane slab are exposed to ambient at a temperature of 20 C and convective heat transfer coefficient of 20 W/m^2 C. Take a = 0.1 m. The thermophysical properties of plane slab is given by: k = 2 W/mK, rho = 1000 kg/m^3, c = 20 J/kg.K. Calculate the transient temperature distribution of plane slab using the finite volume method considering FTCS scheme with fully explicit scheme considering 4 equally spaced control volumes.", M2, "Q1(b) OR Q1(c)"),
    q("m26b-2a", "MST-2 Q2(a)", 10, "u4", "Air stream flows over a thin-film electronic plate of length 0.5 m at a uniform velocity of 0.4 m/s as shown in figure. The leading edge (x = 0) is subjected to a fixed inlet temperature of 200 C while the trailing edge (x = 0.5 m) is kept at an insulated (dT/dx = 0 at x = 0.5 m). An electric current passing through the plate creates a constant internal volumetric heat generation of 40 W/m^3. Take thermophysical properties of air: rho = 1.0 kg/m^3 and Gamma = 0.08 kg/m.s. Calculate the steady-state temperature distribution in the domain using the finite volume method with the Central differencing scheme (CDS) considering 5 equally spaced control volume.", M2, "Q2(a) OR Q2(b)"),
    q("m26b-2b", "MST-2 Q2(b) (OR)", 10, "u4", "Air stream flows over a flat plate of length 0.5 m at a uniform velocity of 0.1 m/s as shown in figure. The leading edge (x = 0) is subjected to a constant heating of 200 W/m^2, while the trailing edge (x = 0.5 m) is cooled at a fixed temperature of 30 C. Take thermophysical properties of air: rho = 1.0 kg/m^3 and Gamma = 0.02 kg/m.s. Calculate the steady-state temperature distribution in the domain using the finite volume method with the upwind differencing scheme (UDS) considering 5 equally spaced control volume.", M2, "Q2(a) OR Q2(b)"),
]
json.dump(Q, open(os.path.join(PACK, "pyq-source.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(Q), "questions")
