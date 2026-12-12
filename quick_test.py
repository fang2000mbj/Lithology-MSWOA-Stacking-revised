"""Quick test: build the six-learner ensemble with the manuscript's optimal
hyperparameters and evaluate it on a synthetic while-drilling dataset.

This runs in seconds and needs no external data file. For the full MSWOA search
see examples/reproduce_full.py.

Run from the repository root:
    python examples/quick_test.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sklearn.model_selection import train_test_split

from lithology_woa import data, metrics
from lithology_woa.stacking import StackingClassifier, StackParams


def main():
    X, y = data.generate_synthetic_well_logs(random_state=42)
    print(f"Samples: {len(X)}   features: {len(data.FEATURE_COLUMNS)}   "
          f"classes: {len(data.LITHOLOGY_CLASSES)}")

    Xtr, Xte, ytr, yte = train_test_split(
        X.values.astype(float), y.values, test_size=0.30,
        random_state=42, stratify=y,
    )

    # Hyperparameters reported in Table 3 of the manuscript.
    params = StackParams(rf_n_estimators=84, rf_max_depth=4,
                         xgb_n_estimators=90, xgb_max_depth=3,
                         svm_C=3.328, svm_gamma=0.0226, meta_C=2.238)
    model = StackingClassifier(params=params, random_state=42)
    model.fit(Xtr, ytr)

    pred = model.predict(Xte)
    res = metrics.evaluate(yte, pred, y_score=model.predict_proba(Xte),
                           labels=data.LITHOLOGY_CLASSES)
    print("\nTest-set performance:")
    for key in ("accuracy", "precision_macro", "recall_macro", "f1_macro",
                "kappa", "auc_macro"):
        print(f"  {key:16s} = {res[key]:.4f}")
    print("\nConfusion matrix (rows=true, cols=pred; class order =",
          data.LITHOLOGY_CLASSES, "):")
    print(res["confusion_matrix"])


if __name__ == "__main__":
    main()
