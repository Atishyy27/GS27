window.COURSE = {
  "code": "ME46327",
  "title": "Data Science and Machine Learning",
  "college": "SGSITS Indore, B.Tech Mechanical, 7th semester",
  "exam": {
    "date": "2026-12-03T14:00:00+05:30",
    "durationH": 3,
    "marks": 70,
    "label": "End-semester paper"
  },
  "paperShape": "5 questions, one per unit. Q1, Q2, Q3 and Q5: part (a) OR part (b), 14 marks each. Q4: (a) OR (b) for 14 marks in 2022-2024; in 2025 attempt any two of (a), (b), (c) at 7 marks each. Total 70, pass 22.",
  "facultyHints": [
    "Board list from sir (photo in Downloads): Unit I matrix rank, null space, Ax = b, eigenvalue decomposition, SVD; Unit II probability distributions, hypothesis testing, types of errors, different tests, exploratory data analysis; Unit III optimisation: single and two variable classical problems, gradient descent; Unit IV linear regression, KNN regression, regularisation, kernel regression; Unit V logistic regression, confusion matrix, classification performance measures, KNN; plus PCA, LDA and some theory."
  ],
  "units": [
    {
      "id": "u1",
      "no": 1,
      "title": "Linear algebra for data science",
      "short": "Least squares, projection, eigen decomposition, SVD"
    },
    {
      "id": "u2",
      "no": 2,
      "title": "Statistics, hypothesis tests and data handling",
      "short": "z and chi-square tests, descriptive stats, missing values, scaling, PCA, LDA"
    },
    {
      "id": "u3",
      "no": 3,
      "title": "Optimisation",
      "short": "Steepest descent, gradient descent and learning rate, Lagrange multipliers"
    },
    {
      "id": "u4",
      "no": 4,
      "title": "Regression",
      "short": "Least-squares line, R squared, polynomial fit, regularisation, kernel regression"
    },
    {
      "id": "u5",
      "no": 5,
      "title": "Classification and clustering",
      "short": "KNN, confusion matrix and ROC, artificial neuron, K-means"
    }
  ],
  "storagePrefix": "me46327:",
  "oneshot": {
    "plan": [
      [
        "Unit 1: Linear algebra",
        [
          [
            "Least-squares solution of Ax = b",
            "every end-sem 2022-2025 + MST-I 2026 (5 times; 2023 = 2025 word for word)",
            "25-1a",
            "least squares solution inconsistent system normal equations example"
          ],
          [
            "SVD: construct + applications",
            "2024, 2025",
            "25-1b",
            "singular value decomposition example step by step"
          ],
          [
            "Eigenvalues, eigenvectors, eigen decomposition",
            "2022 + MST-I 2026",
            "22-1b",
            "eigenvalues eigenvectors 2x2 matrix diagonalization"
          ],
          [
            "Projection onto a subspace",
            "2023",
            "23-1b",
            "projection of vector onto subspace spanned by two vectors"
          ]
        ]
      ],
      [
        "Unit 2: Statistics and data handling",
        [
          [
            "z test (one sample, one or two tailed)",
            "2023, 2025, MST-II 2026; 2022 two-sample (4 times)",
            "25-2a",
            "z test hypothesis testing example one tailed"
          ],
          [
            "Missing values",
            "2023, 2024, 2025, MST-II 2025 (4 times, word for word)",
            "25-3b",
            "handling missing values in data imputation techniques"
          ],
          [
            "Feature scaling",
            "2023, 2024 (word for word)",
            "24-4a",
            "feature scaling normalization standardization"
          ],
          [
            "Chi-square test for variance",
            "2024",
            "24-2a",
            "chi square test for variance example"
          ],
          [
            "PCA numerical (2-D to 1-D)",
            "2025",
            "25-2b",
            "PCA numerical example 2D to 1D"
          ],
          [
            "LDA numerical (two classes)",
            "MST-I 2026",
            "m26-2",
            "LDA numerical example two classes"
          ],
          [
            "Central tendency, spread and plots",
            "2022",
            "22-2b",
            "measures of central tendency and dispersion"
          ]
        ]
      ],
      [
        "Unit 3: Optimisation",
        [
          [
            "Cauchy steepest descent",
            "2022, 2023, 2025 (2023 = 2025 word for word)",
            "25-3a",
            "steepest descent method example Cauchy"
          ],
          [
            "Gradient descent with a learning rate",
            "2024, MST-II 2026",
            "24-3a",
            "gradient descent learning rate example"
          ],
          [
            "Gradient descent principle + variants",
            "2024",
            "24-3b",
            "gradient descent variants batch stochastic mini batch"
          ],
          [
            "Lagrange multipliers (constrained)",
            "2022",
            "22-3b",
            "Lagrange multiplier method example"
          ]
        ]
      ],
      [
        "Unit 4: Regression",
        [
          [
            "Linear regression line + R squared",
            "2022, 2024, 2025, MST-II 2026 (4 times)",
            "25-4c",
            "simple linear regression least squares example coefficient of determination"
          ],
          [
            "Regularised regression (ridge, lasso, elastic net)",
            "2023, 2025",
            "25-4a",
            "ridge lasso elastic net regression"
          ],
          [
            "Kernel regression",
            "2023, 2025",
            "25-4b",
            "kernel regression Nadaraya Watson"
          ],
          [
            "Second-degree polynomial fit",
            "2023",
            "23-4b",
            "fitting second degree parabola least squares"
          ],
          [
            "Multiple regression methods",
            "2022",
            "22-4a",
            "multiple linear regression"
          ]
        ]
      ],
      [
        "Unit 5: Classification and clustering",
        [
          [
            "Confusion matrix, metrics, ROC",
            "every end-sem 2022-2025 + MST-II 2025 (5 times)",
            "25-5a",
            "confusion matrix precision recall F1 example"
          ],
          [
            "Three-class confusion matrix",
            "2024",
            "24-5b",
            "multiclass confusion matrix precision recall"
          ],
          [
            "KNN numerical",
            "2022, 2024",
            "24-5a",
            "KNN classification numerical example"
          ],
          [
            "Artificial neuron (AND/OR) + binary cross-entropy",
            "2025 + MST-II 2025",
            "25-5b",
            "perceptron AND gate implementation"
          ],
          [
            "K-means clustering",
            "2023",
            "23-5b",
            "k means clustering numerical example"
          ]
        ]
      ]
    ],
    "vqSuffix": "",
    "booklet": {},
    "correction": ""
  },
  "revisionUrl": "scroll.html"
};
