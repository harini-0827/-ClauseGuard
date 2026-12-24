import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
)

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "processed" / "indian_manual_review.csv"
OUTPUT_DIR = BASE_DIR / "processed"
METRICS_FILE = OUTPUT_DIR / "indian_manual_review_metrics.json"
CONFUSION_FILE = OUTPUT_DIR / "indian_manual_review_confusion_matrix.csv"


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Review CSV not found: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE)
    required = {
        "independent_manual_label",
        "model_predicted_category",
        "included_in_taxonomy_metrics",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

    included = (
        df["included_in_taxonomy_metrics"]
        .astype(str).str.strip().str.lower().eq("yes")
    )
    evaluated = df.loc[included].dropna(
        subset=["independent_manual_label", "model_predicted_category"]
    )

    if evaluated.empty:
        raise ValueError("No rows marked Yes for taxonomy metrics.")

    y_true = evaluated["independent_manual_label"].astype(str)
    y_pred = evaluated["model_predicted_category"].astype(str)

    labels = sorted(set(y_true) | set(y_pred))
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, zero_division=0
    )

    results = {
        "total_reviewed_clauses": int(len(df)),
        "clauses_in_taxonomy_metrics": int(len(evaluated)),
        "excluded_as_other_or_not_represented": int(len(df) - len(evaluated)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(precision.mean()),
        "macro_recall": float(recall.mean()),
        "macro_f1": float(f1.mean()),
        "note": (
            "Small preliminary manual sample; not a representative benchmark "
            "or legal validation. Model scores are raw classifier scores, "
            "not calibrated probabilities."
        ),
        "per_category": [
            {
                "category": label,
                "precision": float(p),
                "recall": float(r),
                "f1": float(score),
                "support": int(n),
            }
            for label, p, r, score, n in zip(labels, precision, recall, f1, support)
        ],
    }

    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    pd.DataFrame(matrix, index=labels, columns=labels).to_csv(CONFUSION_FILE)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_FILE.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print("Indian clause evaluation completed.")
    print(f"Reviewed clauses: {len(df)}")
    print(f"Included in metrics: {len(evaluated)}")
    print(f"Accuracy: {results['accuracy']:.4f}")
    print(f"Macro precision: {results['macro_precision']:.4f}")
    print(f"Macro recall: {results['macro_recall']:.4f}")
    print(f"Macro F1: {results['macro_f1']:.4f}")
    print(f"Saved: {METRICS_FILE}")
    print(f"Saved: {CONFUSION_FILE}")


if __name__ == "__main__":
    main()
