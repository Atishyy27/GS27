---
id: m26b-1or
year: '2026'
exam: MST-II October 2026
label: MST-II Q1 OR
marks: 8
or: false
slotUnit: u3
source: verbatim
code: null
marksNote: null
order: 75
fig: qfig/m26b-1or.png
figW: 515
figH: 201
unit: u3
sol_order: 9
topic: u3-t2
kind: numerical
repeat:
  type: concept
  of: 25-3c
  note: Same method as Q3(c) 2025 (different data or wording)
  tier: different
solution:
  asks: 'Two Euler-Bernoulli beam elements: assemble the 6x6 stiffness and the work-equivalent load vector, apply
    the supports, solve for the slope at node 2 and the deflection at node 3.'
  terms:
  - t: Work-equivalent load
    d: UDL on an element of length $L$ becomes $wL/2$ at each node and moments $\pm wL^2/12$.
  given:
  - $L_1=L_2=4$ m
  - $w=8$ kN/m on element 2-3 only
  - $E=70$ GPa, $I=3\times10^{-4}$ m$^4$, $EI=2.1\times10^{7}$ N m$^2$
  - $v_1=\theta_1=0$ (fixed), $v_2=0$ (roller)
  find:
  - (i) global [K] and {F}
  - (ii) $v_3$ and $\theta_2$
  formulas:
  - name: Beam element stiffness
    latex: $$[k]=\frac{EI}{L^3}\begin{bmatrix}12&6L&-12&6L\\6L&4L^2&-6L&2L^2\\-12&-6L&12&-6L\\6L&2L^2&-6L&4L^2\end{bmatrix}$$
    where: DOF order $v_i,\theta_i,v_j,\theta_j$; $E$ in Pa, $I$ in m$^4$, $L$ in m
  - name: UDL load vector
    latex: $${f}=\left\{-\frac{wL}{2},-\frac{wL^2}{12},-\frac{wL}{2},+\frac{wL^2}{12}\right\}$$
    where: v up and theta counter-clockwise positive; w downward (N/m)
  why: Each element is a Hermite beam element. Only element 2 carries the load, so only its nodes get load terms.
    Fixed node 1 and the roller at node 2 remove three DOFs, leaving theta2, v3, theta3.
  steps:
  - say: 'Element stiffness, both elements identical: $EI/L^3 = 2.1\times10^7/64 = 3.281\times10^5$ N/m.'
    latex: $$[k_1]=[k_2]=3.281\times10^{5}\begin{bmatrix}12&24&-12&24\\24&64&-24&32\\-12&-24&12&-24\\24&32&-24&64\end{bmatrix}$$
  - say: (i) Assemble into the 6x6 global matrix (DOF v1, theta1, v2, theta2, v3, theta3); node 2 entries add.
    latex: $$[K]=3.281\times10^{5}\begin{bmatrix}12&24&-12&24&0&0\\24&64&-24&32&0&0\\-12&-24&24&0&-12&24\\24&32&0&128&-24&32\\0&0&-12&-24&12&-24\\0&0&24&32&-24&64\end{bmatrix}$$
  - say: 'Load vector: element 2 only, $wL/2=16$ kN, $wL^2/12=10.667$ kN m.'
    latex: $${F}=\{R_1,\;M_1,\;R_2-16000,\;-10667,\;-16000,\;+10667\}^T$$
  - say: '(ii) Apply $v_1=\theta_1=v_2=0$: keep rows and columns of $\theta_2, v_3, \theta_3$.'
    latex: $$3.281\times10^{5}\begin{bmatrix}128&-24&32\\-24&12&-24\\32&-24&64\end{bmatrix}\begin{Bmatrix}\theta_2\\v_3\\\theta_3\end{Bmatrix}=\begin{Bmatrix}-10667\\-16000\\10667\end{Bmatrix}$$
  - say: Solve.
    latex: $$\theta_2=-\frac{wL^3}{8EI}=-3.048\times10^{-3}\ \mathrm{rad},\quad v_3=-\frac{wL^4}{4EI}=-0.02438\
      \mathrm{m},\quad \theta_3=-\frac{7wL^3}{24EI}=-7.111\times10^{-3}\ \mathrm{rad}$$
  - say: 'Check by beam theory: the overhang moment at the roller is wL^2/2 = 64 kN m; span 1-2 (propped) gives
      theta2 = ML/(4EI) = 3.048e-3 rad; v3 = cantilever wL^4/(8EI) + theta2 L = 0.01219 + 0.01219 = 0.02438 m. Reactions:
      R1 = -24 kN (down), M1 = 32 kN m, R2 = 56 kN; R1 + R2 = 32 kN = total load.'
  answer: (i) [K] and {F} as above. (ii) $v_3=-24.38$ mm (downward), $\theta_2=-3.048\times10^{-3}$ rad (clockwise).
  checklist:
  - element [k] with EI/L^3 value
  - 6x6 assembly with node-2 overlap
  - load vector on element 2 only
  - BCs v1, theta1, v2 = 0 applied
  - 3x3 solve
  - v3 and theta2 with units and sense
  assumptions:
  - v positive up, theta counter-clockwise positive; the UDL acts downward on element 2-3 only, as drawn.
  explain:
  - Only the overhang carries load, so it bends down and tips node 2 clockwise.
  - The fixed end at node 1 resists that rotation, which is why its reaction pulls down (R1 = -24 kN).
  examTip: Write [k] once with numbers, show the 6x6 assembly, strike rows 1, 2, 3, then solve the 3x3. State the
    sign convention before the answer.
  figureHint: Beam 1-2-3, wall at 1, roller at 2, UDL drawn on 2-3 only.
check:
- name: EI
  py: 70e9*3e-4
  expect: 21000000.0
  tol: 1
- name: theta2
  py: -8000*4**3/(8*2.1e7)
  expect: -0.0030476
  tol: 1.0e-06
- name: v3 m
  py: -8000*4**4/(4*2.1e7)
  expect: -0.024381
  tol: 1.0e-06
- name: theta3
  py: -7*8000*4**3/(24*2.1e7)
  expect: -0.0071111
  tol: 1.0e-06
- name: v3 by superposition
  py: 8000*4**4/(8*2.1e7) + (8000*4**2/2)*4/(4*2.1e7)*4
  expect: 0.024381
  tol: 1.0e-06
- name: R1 N
  py: -3*(8000*4**2/2)/(2*4)
  expect: -24000
  tol: 1
---
For the beam shown in Figure 2, find (i) Global stiffness and load vector, (ii) deflection at node 3 and slope at node 2. [Figure 2: node 1 fixed at the wall; roller support at node 2, 4 m from node 1; node 3 free, 4 m beyond node 2; UDL 8 kN/m on element 2-3 only; E = 70 GPa, I = 3 x 10^-4 m^4.]
