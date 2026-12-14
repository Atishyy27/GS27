---
id: m25b-1or
year: '2025'
exam: MST-2 Oct 2025
label: Q1 (OR)
marks: 10
or: true
slotUnit: u3
figure: ''
source: verbatim
unclear: ''
code: ME46051
marksNote: ''
order: 117
unit: u3
sol_order: 14
topic: u3-t4
kind: theory
repeat:
  type: none
  of: null
  note: 'First appearance (MST-2 Oct 2025): five short definitions.'
solution:
  asks: 'Define five terms of experimental modal testing: FRF, cross FRF, accelerometer sensitivity (with unit),
    impact hammer sensitivity (with unit) and modal analysis. Two marks each.'
  terms:
  - t: Modal parameters
    d: Natural frequency, damping ratio and mode shape.
  why: These are the basic words used when a structure is tested with a hammer and an accelerometer.
  steps:
  - say: '(i) Frequency response function (FRF): ratio of the response (displacement, velocity or acceleration)
      to the applied force in the frequency domain, $H(\omega)=X(\omega)/F(\omega)$; complex, with magnitude and
      phase.'
  - say: '(ii) Cross FRF: FRF $H_{ij}$ with the response measured at point $i$ and the force applied at a different
      point $j$ ($i\neq j$); $H_{ij}=H_{ji}$.'
  - say: '(iii) Accelerometer sensitivity: electrical output per unit acceleration. Unit: mV per m/s$^2$ (or mV/g;
      for a charge type, pC per m/s$^2$). WHY: it converts the voltage on the analyser back to acceleration.'
    latex: $$S_a=\frac{\text{output voltage (mV)}}{\text{acceleration (m/s}^2)}\ \ \mathrm{mV/(m/s^2)}$$
  - say: '(iv) Impact hammer sensitivity: electrical output of its force sensor per unit force. Unit: mV per N (mV/N,
      or mV/lbf). WHY: it converts the voltage into the force that excited the structure.'
    latex: $$S_h=\frac{\text{output voltage (mV)}}{\text{force (N)}}\ \ \mathrm{mV/N}$$
  - say: '(v) Modal analysis: the process of determining the modal parameters of a structure (natural frequencies,
      damping ratios and mode shapes), either analytically from $[M]$ and $[K]$ or experimentally by measuring FRFs
      and curve fitting.'
  - say: 'CHECK: five definitions, two units: mV/(m/s$^2$) for the accelerometer and mV/N for the hammer.'
  answer: FRF = X/F; cross FRF = response and force at different points; accelerometer sensitivity mV/($\mathrm{m/s}^2$)
    (or mV/g); hammer sensitivity mV/N; modal analysis = finding natural frequencies, damping and mode shapes.
  checklist:
  - five definitions
  - units mV/(m/s^2) and mV/N
  - modal parameters named
  assumptions:
  - Standard textbook treatment (Rao, Thomson, Grover); no faculty notes exist for this course on file.
  explain: []
  examTip: 'Two lines per part; write the unit in brackets at once. Accelerometer: per acceleration. Hammer: per
    force.'
---
Define (i) Frequency Response Function (FRF), (ii) Cross FRF, (iii) Accelerometer Sensitivity and write its unit; (iv) Impact hammer sensitivity and write its unit, (v) Modal analysis.
