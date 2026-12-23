
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "astrodetect_star_level_dataset.csv"
)

df = pd.read_csv(INPUT_FILE)

FEATURES = [
    "observations",
    "time_span_days",
    "mean_flux",
    "median_flux",
    "std_flux",
    "min_flux",
    "max_flux",
    "flux_range",
    "median_absolute_deviation",
    "variability_ppm",
    "skewness",
    "kurtosis"
]

X = df[FEATURES]
y = df["target_label"]
groups = df["kepid"]

models = {
    "Logistic Regression": Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            class_weight="balanced",
            max_iter=2000,
            random_state=42
        ))
    ]),

    "Random Forest": Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", RandomForestClassifier(
            n_estimators=200,
            class_weight="balanced",
            random_state=42
        ))
    ]),

    "SVM": Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", SVC(
            class_weight="balanced",
            random_state=42
        ))
    ])
}

cv = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

results = []

print("\n===== ASTRODETECT BASELINE MODEL EVALUATION =====")

for model_name, model in models.items():

    y_true_all = []
    y_pred_all = []

    for train_index, test_index in cv.split(
        X, y, groups
    ):

        X_train = X.iloc[train_index]
        X_test = X.iloc[test_index]

        y_train = y.iloc[train_index]
        y_test = y.iloc[test_index]

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        y_true_all.extend(y_test.tolist())
        y_pred_all.extend(predictions.tolist())

    accuracy = accuracy_score(
        y_true_all, y_pred_all
    )

    precision = precision_score(
        y_true_all, y_pred_all, zero_division=0
    )

    recall = recall_score(
        y_true_all, y_pred_all, zero_division=0
    )

    f1 = f1_score(
        y_true_all, y_pred_all, zero_division=0
    )

    cm = confusion_matrix(
        y_true_all,
        y_pred_all,
        labels=[0, 1]
    )

    results.append({
        "model": model_name,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "confusion_matrix": str(cm.tolist())
    })

    print(f"\nModel: {model_name}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    print("Confusion Matrix:")
    print(cm)

results_df = pd.DataFrame(results)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "baseline_model_results.csv"
)

results_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n===== MODEL COMPARISON =====")
print(results_df.to_string(index=False))

print("\nResults saved to:", OUTPUT_FILE)
print("\nBaseline evaluation completed!")
