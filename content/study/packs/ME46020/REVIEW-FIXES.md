# Review fixes, 21 Nov 2026 (3 independent Opus examiners; 59/59 checked, final answers all correct)

Edit only units/uN/pyq-solutions.json text fields. Never change a final answer number unless listed. Keep every check[] passing.

## WRONG (must fix)
1. 23-3a (u3): sign note says moments positive counterclockwise with v downward. Correct: "With v and q positive downward and theta = dv/dx, positive theta and nodal moments are clockwise." Also the explain line claiming cubic shape functions are "exactly right for a UDL": replace with "FE nodal values are exact (work-equivalent loads, cubic is the exact homogeneous solution); between nodes the FE curve is not exact, since the true UDL deflection is quartic."
2. 25-3b (u3): det written as 2.5086e10. Correct: 481611 x 89605 - 134408^2 = 2.5089e10 (25089243191). Fix every place it appears (text and check[] if any).
   Also expand to sir's method (handout raw/png/TrussProblemSolu_p1..p16): the two numeric 4x4 element stiffness matrices in global coordinates, the 6x6 global assembly with the support rows/columns struck out, the 2x2 reduced solve, the full displacement vector {U}, then stresses; optionally reactions R = KU - F as a last step. Add check[] items for any new numbers.

## WEAK (fix wording)
3. 25-3c: explain line "overhang ... lifts node 1's side" is wrong (node 1 is fixed). Use: "the overhang's hogging moment at the roller bends span 1-2 upward and reduces its sag." Add assumption: "node 1 read as a fixed wall from the hatched support in the figure."
4. 25-4c: add the Jacobian written out: [J] = [[dx/dxi, dy/dxi],[dx/deta, dy/deta]], dx/dxi = sum(dNi/dxi xi) etc., {d/dx, d/dy} = [J]^-1 {d/dxi, d/deta}, dA = det J dxi deta; figureHint: real quadrilateral mapped from the parent square.
5. 25-3a: "Forces transform the same way" -> "displacements transform as u' = T U; forces transform with the transpose, f = T^T f'."
6. 25-5c: "all nodes oscillate in phase" -> "all points move synchronously (in phase or 180 degrees out of phase)".
7. 23-2c, 25-2a, a1-18 (u2): explain "each shape function is a hat ..." -> "Each N_i is 1 at its own node and 0 at the others; the quadratic end functions N1 and N3 dip below zero (to -1/8) inside the element."
8. a1-23: rename element heat flows to q(1) = 54.55 W, q(2) = 54.55 W; add nodal Q1 = +54.55 W (in), Q3 = -54.55 W (out).
9. a1-24: explain line -> "Internal torque GJ phi' falls linearly from +500 N.m at x=0 to 0 at the centre to -500 N.m at x=L; the element values 375, 125, -125, -375 N.m are that line at each element mid-point."
10. a1-20: units in "where": Q1, Q2 are heat fluxes in W/m^2 (multiply by A for W). Remove any "Also asked as Q1(c) 2025" step (see 15).
11. a1-09 (u1): "needs only first derivatives ... C0 is enough" -> "Pi needs derivatives of only half the order of the differential equation (first for bars, second for beams), so lower continuity is needed (C0 bars, C1 beams)." "converge monotonically" -> add "for compatible, complete elements with nested mesh refinement". examTip: "Write one line: taken as variational (energy) approach."
12. a1-06: method of moments weights W_i = x^(i-1), i = 1..n (1, x, x^2, ...).
13. a1-11: add an assumption/remark to part 2: "a two-term trial ax + bx^2 is more accurate (exact y(1) = 0.1815 vs 0.1667 one-term)". Verify 0.1815 in Python before writing.
14. 25-1b: "within 2 percent" -> "about 2 percent (2.06%)".
15. Repeat metadata: 25-1c should NOT be folded under a1-20 (2025 asks weak form only with variable q(x)). Set 25-1c repeat to {"type":"concept","of":"a1-20","note":"Same method as A1 Q20 2026 (weak form only, variable source q(x))"}. 23-5a keeps folding under 25-5b but its repeat type "concept" with note "Same answer..." is fine.
