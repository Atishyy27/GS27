window.COURSE = {
  "code": "ME46220",
  "title": "Computational Fluid Dynamics",
  "college": "SGSITS Indore, B.Tech Mechanical, 7th semester",
  "exam": {
    "date": "2026-12-09T14:00:00+05:30",
    "durationH": 3,
    "marks": 70,
    "label": "End-semester paper (Wed 9 Dec 2026, 2 to 5 PM)"
  },
  "paperShape": "5 questions, one per unit. Each has (a) a 7-mark theory part and then (b) a 7-mark numerical OR (c) a 7-mark numerical, so 14 marks per unit and 70 in total (April 2025 end-sem, the only past end-sem available; the 2026 MSTs are 20 marks each). Every numerical is the type of an assignment problem; Unit 5 (SIMPLE) never appeared in an MST.",
  "facultyHints": [
    "Dr. Mangal Singh Lodhi. His method (nodes on the boundaries, N divisions give N+1 nodes, half-CV boundary nodes, one-sided flux and insulated ends, Steps I to V with Gauss elimination) is in the MST solution slides and the handwritten April 2025 solution.",
    "His message in the CFD group: practise the detailed solutions for the April 2025 end-sem paper (ME46707) and for MST-1 and MST-2 (2026), and refer to the class notes."
  ],
  "units": [
    {
      "id": "u1",
      "no": 1,
      "title": "Governing equations and boundary conditions",
      "short": "Continuity, momentum, energy, BCs, turbulence averaging, PDE types (elliptic, parabolic, hyperbolic)"
    },
    {
      "id": "u2",
      "no": 2,
      "title": "Finite difference method",
      "short": "FD derivation, accuracy, elliptic and parabolic problems, explicit and implicit"
    },
    {
      "id": "u3",
      "no": 3,
      "title": "FVM for diffusion",
      "short": "1D/2D/3D steady diffusion, fins, unsteady: explicit, Crank-Nicolson, implicit"
    },
    {
      "id": "u4",
      "no": 4,
      "title": "FVM for convection-diffusion",
      "short": "Central, upwind, hybrid, power-law, QUICK; conservativeness, boundedness, transportiveness"
    },
    {
      "id": "u5",
      "no": 5,
      "title": "Flow field by FVM",
      "short": "Staggered grid, pressure correction, SIMPLE and variants, turbulence models (mixing length, k-epsilon)"
    }
  ],
  "storagePrefix": "me46220:",
  "asmtInPyq": true,
  "mergeRevision": true,
  "mocksUrl": "mock.html",
  "pyqOrder": [
    "End-sem",
    "MST",
    "Assignment"
  ],
  "extraData": [
    "data/mocks.js"
  ]
};
