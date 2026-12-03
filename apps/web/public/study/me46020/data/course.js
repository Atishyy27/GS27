window.COURSE = {
  "code": "ME46020",
  "title": "Finite Element Analysis",
  "college": "SGSITS Indore, B.Tech Mechanical, 7th semester",
  "exam": {
    "date": "2026-11-23T14:00:00+05:30",
    "durationH": 3,
    "marks": 70,
    "label": "End-semester paper"
  },
  "paperShape": "5 questions, one per unit. Each question has parts (a), (b), (c) of 7 marks each; attempt any two, so 14 marks per question. Total 70 marks.",
  "facultyHints": [],
  "units": [
    {
      "id": "u1",
      "no": 1,
      "title": "Approximate methods and energy principles",
      "short": "Weighted residuals, weak form, Rayleigh-Ritz"
    },
    {
      "id": "u2",
      "no": 2,
      "title": "1-D elements",
      "short": "Bar shape functions, stiffness, heat and torsion"
    },
    {
      "id": "u3",
      "no": 3,
      "title": "Beams, trusses, frames",
      "short": "Truss and Euler-Bernoulli beam elements"
    },
    {
      "id": "u4",
      "no": 4,
      "title": "2-D elements",
      "short": "CST, quadrilaterals, natural coordinates, Gauss quadrature"
    },
    {
      "id": "u5",
      "no": 5,
      "title": "Dynamic analysis",
      "short": "Consistent mass, eigenvalues, modal analysis, damping"
    }
  ],
  "storagePrefix": "me46020:",
  "oneshot": {
    "plan": [
      [
        "Unit 1: Approximate methods",
        [
          [
            "Galerkin method",
            "weighted residual: 5 of 9 Unit-1 parts",
            "25-1b",
            "Galerkin method example solved"
          ],
          [
            "Point collocation",
            "part of the 5 of 9",
            "25-1a",
            "point collocation method example"
          ],
          [
            "Weighted residual + weak form (theory)",
            "part of the 5 of 9",
            "23-1b",
            "weighted residual method weak form"
          ],
          [
            "Weak form of the heat equation",
            "1 of 9 + assignment",
            "25-1c",
            "weak form 1D heat conduction"
          ],
          [
            "Spring assembly by minimum potential energy",
            "2 of 9 + MST",
            "m26-1",
            "spring assembly minimum potential energy"
          ],
          [
            "Rayleigh-Ritz: bar under own weight",
            "3 papers across slots",
            "m26-1or",
            "Rayleigh Ritz bar self weight"
          ]
        ]
      ],
      [
        "Unit 2: 1-D bar elements",
        [
          [
            "Stepped bar (one end fixed)",
            "bar numericals: 4 of 9",
            "25-2c",
            "stepped bar problem"
          ],
          [
            "Stepped bar (both ends fixed)",
            "part of the 4 of 9",
            "24-2a",
            "stepped bar both ends fixed"
          ],
          [
            "Bar element stiffness matrix derivation",
            "2 of 9",
            "25-2b",
            "bar element stiffness matrix derivation"
          ],
          [
            "Shape functions: linear and quadratic bar",
            "2 of 9",
            "23-2c",
            "shape functions linear quadratic bar element"
          ]
        ]
      ],
      [
        "Unit 3: Beams and trusses",
        [
          [
            "Beam with UDL, two elements",
            "3 of 9",
            "25-3c",
            "beam element UDL problem"
          ],
          [
            "Hermite beam shape functions",
            "2 of 9",
            "23-3c",
            "Hermite shape functions beam element"
          ],
          [
            "Truss element stiffness in global coordinates",
            "2 of 9 (with the numerical)",
            "25-3a",
            "truss element stiffness matrix global coordinates"
          ],
          [
            "Truss numerical",
            "part of the 2 of 9",
            "25-3b",
            "plane truss problem"
          ]
        ]
      ],
      [
        "Unit 4: 2-D elements",
        [
          [
            "CST triangle: u, v at a point",
            "3 of 9",
            "25-4b",
            "CST element shape functions problem"
          ],
          [
            "Quadrilateral: natural coordinates and shape functions",
            "3 of 9",
            "25-4c",
            "natural coordinates quadrilateral element shape functions"
          ],
          [
            "Gauss quadrature",
            "2 of 9, same integral twice",
            "23-4c",
            "Gauss quadrature one point two point"
          ],
          [
            "Plane stress vs plane strain",
            "1 of 9",
            "24-4a",
            "plane stress plane strain"
          ]
        ]
      ],
      [
        "Unit 5: Dynamics",
        [
          [
            "Consistent mass matrix, 2-node bar",
            "3 of 9, word for word",
            "25-5a",
            "consistent mass matrix bar element"
          ],
          [
            "Natural frequency, 2 m bar fixed both ends",
            "3 of 9",
            "25-5b",
            "natural frequency bar fixed fixed two elements"
          ],
          [
            "Hamilton's principle",
            "2 of 9",
            "24-5b",
            "Hamilton principle"
          ],
          [
            "Eigenvalues, eigenvectors, modal analysis",
            "1 of 9",
            "25-5c",
            "eigenvalue eigenvector modal analysis"
          ]
        ]
      ]
    ],
    "booklet": {
      "sheet": [
        42,
        43,
        44
      ],
      "diagrams": [
        45,
        46,
        47,
        48,
        49
      ],
      "quickrev": [
        50,
        51
      ]
    },
    "correction": "The booklet prints Gauss 2-point as 8.785; the correct value is 8.786 (exact 8.816)."
  }
};
