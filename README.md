# MSWOA-Stacking: Intelligent Lithology Prediction While Drilling

Reference implementation for the manuscript **"Intelligent lithology prediction while
drilling using a stacking ensemble optimized by a multi-strategy whale optimization
algorithm"** (corresponding author: Dr Xinxin Fang), submitted to *Computers &
Geosciences*.

This repository contains the code used to (i) construct a stacking ensemble of six base
learners for lithology classification from while-drilling measurements, and (ii) tune the
ensemble's hyperparameters with a multi-strategy Whale Optimization Algorithm (MSWOA).
All code is written in Python and released under the MIT License (see `LICENSE`).

---

## 1. Repository contents

```
lithology-mswoa-stacking/
├── README.md                  # this file
├── LICENSE                    # MIT License
├── requirements.txt           # Python dependencies
├── .gitignore
├── src/
│   └── lithology_woa/
│       ├── __init__.py        # public API
│       ├── data.py            # 16 features, derived indices, synthetic data generator
│       ├── stacking.py        # six-learner stacking ensemble + meta-learner
│       ├── woa.py             # multi-strategy whale optimization algorithm
│       ├── metrics.py         # accuracy, macro-P/R/F1, Cohen's kappa, macro-AUC
│       └── model.py           # four-stage framework and evaluation helpers
├── examples/
│   ├── quick_test.py          # FAST example — builds and evaluates the ensemble
│   ├── reproduce_full.py      # FULL example — runs the MSWOA search end to end
│   └── output/
│       └── predictions.csv    # sample output produced by quick_test.py
└── docs/
    └── USER_GUIDE.md          # detailed usage notes
```

The repository stores every file as an individual source file (no `.zip`/`.rar`/`.7z`
archives), so it can be cloned and inspected anonymously.

---

## 2. Algorithm overview

### 2.1 Stacking ensemble (Stage I–II)

Six heterogeneous base learners are combined:

| Base learner | Role |
| --- | --- |
| K-Nearest Neighbors (KNN) | distance-based classifier |
| Support Vector Machine (SVM, RBF kernel) | margin-based classifier |
| Decision Tree (DT) | single tree |
| Random Forest (RF) | bagged trees |
| XGBoost | gradient-boosted trees |
| LightGBM | gradient-boosted trees |

A 5-fold out-of-fold (OOF) procedure produces class-probability meta-features from every
base learner (6 learners × 5 classes = 30 meta-features). A logistic-regression
meta-learner is then trained on these meta-features to produce the final prediction.

### 2.2 Multi-strategy Whale Optimization Algorithm (Stage III)

Seven hyperparameters are optimized jointly: `rf_n_estimators`, `rf_max_depth`,
`xgb_n_estimators`, `xgb_max_depth`, `svm_C`, `svm_gamma`, and `meta_C`.
MSWOA enhances the standard WOA with four strategies:

1. **Tent chaotic initialization** for a more uniform starting population;
2. **Nonlinear convergence factor** `a = 2 − 2(t/T)^1.8`;
3. **Adaptive inertia weight** `w = 0.4 + 0.5(1 − t/T)`;
4. **Lévy-flight perturbation** to escape local optima.

The fitness function is the mean 3-fold cross-validated macro-F1 score.

### 2.3 Four-stage framework (Stage IV)

Feature construction → stacking ensemble → MSWOA hyperparameter tuning → independent
test-set evaluation with accuracy, macro-precision, macro-recall, macro-F1, Cohen's
kappa and macro-AUC.

---

## 3. Features

The model uses **16 input features**: 11 measured while-drilling parameters and 5 derived
engineering indices.

- **Measured parameters** — see `FEATURE_COLUMNS` in `src/lithology_woa/data.py` for the
  exact names (examples include bit size, mud density, pump pressure, flow rate, rate of
  penetration, torque and weight on bit).
- **Derived indices** — d-exponent, dc-exponent (corrected d-exponent), `ROP_per_WOB`,
  hydraulic power, and `torque_per_WOB`. These are computed with standard drilling-
  engineering relations in `data.py::add_derived_features`.

The target has five lithology classes; see `LITHOLOGY_CLASSES` in `data.py`.

---

## 4. Installation

```bash
# Python 3.9+ is recommended
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Dependencies: `numpy`, `pandas`, `scipy`, `scikit-learn`, `xgboost`, `lightgbm`,
`matplotlib`. Exact versions used for the manuscript should be pinned before archiving
(see the note in `requirements.txt`).

---

## 5. Quick start

Run all commands from the repository root.

### 5.1 Quick test (fast, no external data needed)

```bash
python examples/quick_test.py
```

This builds the six-learner ensemble with the hyperparameters reported in Table 3 of
the manuscript, trains on a self-contained synthetic while-drilling dataset, and prints
test-set accuracy, macro-P/R/F1, Cohen's kappa, macro-AUC and the confusion matrix.
It completes in a few seconds. A sample output is stored in `examples/output/predictions.csv`.

### 5.2 Full reproduction (MSWOA search)

```bash
python examples/reproduce_full.py
```

This runs the complete MSWOA hyperparameter search (fitness = 3-fold CV macro-F1),
prints the convergence behaviour and the best 7-dimensional hyperparameter vector,
then retrains and evaluates on an independent test set. It is computationally heavier;
reduce `n_whales` and `max_iter` inside the script for a quick smoke test, and set them
to `20–30` / `40–60` for a paper-scale search.

See `docs/USER_GUIDE.md` for the complete API description, including
`StackingClassifier`, `StackParams`, `optimize()` and `run_pipeline()`.

---

## 6. Using your own data

`examples/` uses `data.generate_synthetic_well_logs()` so the repository is runnable
without distributing field data. To reproduce the manuscript on real data:

1. Load your measurements into a `pandas.DataFrame` with the columns listed in
   `FEATURE_COLUMNS`;
2. call `data.add_derived_features(df)` to add the five derived indices;
3. pass the resulting feature matrix and lithology labels to `StackingClassifier` or to
   `run_pipeline()`.

If the field data cannot be made public, describe this in the manuscript's *Data
availability* statement; the **code** remains fully open and reproducible with the
included synthetic generator.

---

## 7. Evaluation metrics

Implemented in `src/lithology_woa/metrics.py::evaluate`:

| Metric | Description |
| --- | --- |
| Accuracy | overall correct-prediction rate |
| Macro-precision / recall / F1 | unweighted mean over all five classes |
| Cohen's kappa | agreement corrected for chance |
| Macro-AUC | unweighted mean one-vs-rest ROC-AUC |

---

## 8. Citation

If you use this code, please cite the associated manuscript:

> Fang, X. et al. Intelligent lithology prediction while drilling using a stacking
> ensemble optimized by a multi-strategy whale optimization algorithm. *Computers &
> Geosciences* (submitted).

A stable archived DOI (e.g. Zenodo) should be added here once the repository is
publicly released.

---

## 9. License

Released under the **MIT License** — see `LICENSE`. You are free to use, modify and
redistribute the code with attribution.

---

## 10. Contact

Corresponding author: **Dr Xinxin Fang**.
For questions about the code or the manuscript, please contact the corresponding author
through the journal's submission system.
