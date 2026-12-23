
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
    confusion_matrix,
    classification_report
)

# ==================================================
# ASTRODETECT AI - REVISED BASELINE MODEL
# ==================================================

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = (
    DATA_DIR / "astrodetect_star_level_dataset.csv"
)

RESULTS_FILE = (
    DATA_DIR / "baseline_model_results_v2.csv"
)

PREDICTIONS_FILE = (
    DATA_DIR / "baseline_oof_predictions_v2.csv"
)

# --------------------------------------------------
# 2. SELECTED FEATURES
# --------------------------------------------------

FEATURES = [
    "observations",
    "time_span_days",
    "mean_flux",
    "std_flux",
    "min_flux",
    "max_flux",
    "skewness",
    "kurtosis"
]

TARGET = "target_label"
GROUP = "kepid"

# --------------------------------------------------
# 3. LOAD DATA
# --------------------------------------------------

print("\n" + "=" * 65)
print("ASTRODETECT AI - REVISED BASELINE MODEL")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

required_columns = FEATURES + [TARGET, GROUP]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

# --------------------------------------------------
# 4. DATA VALIDATION
# --------------------------------------------------

df = df.dropna(
    subset=FEATURES + [TARGET, GROUP]
).copy()

df[TARGET] = df[TARGET].astype(int)
df[GROUP] = df[GROUP].astype(int)

if not set(df[TARGET].unique()).issubset({0, 1}):
    raise ValueError("Target must contain only 0 and 1.")

if df[GROUP].nunique() != len(df):
    raise ValueError(
        "Expected one row per star in the star-level dataset."
    )

X = df[FEATURES].copy()
y = df[TARGET].copy()
groups = df[GROUP].copy()

print("\nDataset shape:", df.shape)
print("Number of stars:", groups.nunique())
print("Number of features:", len(FEATURES))

print("\nSelected features:")
for feature in FEATURES:
    print("-", feature)

print("\nTarget distribution:")
print(y.value_counts().sort_index())

# --------------------------------------------------
# 5. CHECK FEATURE QUALITY
# --------------------------------------------------

constant_features = [
    col for col in FEATURES
    if X[col].nunique() <= 1
]

if constant_features:
    raise ValueError(
        f"Constant features detected: {constant_features}"
    )

if not np.isfinite(X.to_numpy(dtype=float)).all():
    raise ValueError(
        "Non-finite values found in feature matrix."
    )

print("\nFeature validation passed.")

# --------------------------------------------------
# 6. DEFINE BASELINE MODELS
# --------------------------------------------------

models = {

    "Logistic Regression": Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            LogisticRegression(
                class_weight="balanced",
                max_iter=2000,
                random_state=42
            )
        )
    ]),

    "Random Forest": Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "model",
            RandomForestClassifier(
                n_estimators=200,
                class_weight="balanced",
                random_state=42
            )
        )
    ]),

    "SVM": Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            SVC(
                class_weight="balanced",
                random_state=42
            )
        )
    ])
}

# --------------------------------------------------
# 7. GROUPED CROSS-VALIDATION
# --------------------------------------------------

N_SPLITS = 5

cv = StratifiedGroupKFold(
    n_splits=N_SPLITS,
    shuffle=True,
    random_state=42
)

results = []
all_predictions = []

print("\n" + "=" * 65)
print("STARTING GROUPED CROSS-VALIDATION")
print("=" * 65)

for model_name, model in models.items():

    print(f"\nTraining: {model_name}")

    y_true_all = []
    y_pred_all = []

    for fold, (train_idx, test_idx) in enumerate(
        cv.split(X, y, groups),
        start=1
    ):

        X_train = X.iloc[train_idx]
        X_test = X.iloc[test_idx]

        y_train = y.iloc[train_idx]
        y_test = y.iloc[test_idx]

        train_groups = set(groups.iloc[train_idx])
        test_groups = set(groups.iloc[test_idx])

        if train_groups.intersection(test_groups):
            raise RuntimeError(
                "Group leakage detected."
            )

        if y_train.nunique() < 2:
            raise ValueError(
                f"Fold {fold} has only one training class."
            )

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        y_true_all.extend(y_test.tolist())
        y_pred_all.extend(predictions.tolist())

        for index, actual, predicted in zip(
            test_idx,
            y_test.tolist(),
            predictions.tolist()
        ):

            all_predictions.append({
                "model": model_name,
                "fold": fold,
                "kepid": int(groups.iloc[index]),
                "actual_label": actual,
                "predicted_label": predicted,
                "correct": int(actual == predicted)
            })

        print(
            f"Fold {fold}: "
            f"Train stars={len(train_groups)}, "
            f"Test stars={len(test_groups)}"
        )

    # --------------------------------------------------
    # 8. CALCULATE METRICS
    # --------------------------------------------------

    accuracy = accuracy_score(
        y_true_all,
        y_pred_all
    )

    precision = precision_score(
        y_true_all,
        y_pred_all,
        zero_division=0
    )

    recall = recall_score(
        y_true_all,
        y_pred_all,
        zero_division=0
    )

    f1 = f1_score(
        y_true_all,
        y_pred_all,
        zero_division=0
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
        "correct_predictions": int(
            sum(
                actual == predicted
                for actual, predicted
                in zip(y_true_all, y_pred_all)
            )
        ),
        "total_predictions": len(y_true_all),
        "confusion_matrix": str(cm.tolist())
    })

    # --------------------------------------------------
    # 9. DISPLAY RESULTS
    # --------------------------------------------------

    print("\nResults:", model_name)

    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1 Score:  {f1:.4f}")

    print("\nConfusion Matrix:")
    print(cm)

    print("\nClassification Report:")
    print(
        classification_report(
            y_true_all,
            y_pred_all,
            labels=[0, 1],
            target_names=[
                "False Positive",
                "Confirmed"
            ],
            zero_division=0
        )
    )

# --------------------------------------------------
# 10. SAVE MODEL COMPARISON
# --------------------------------------------------

results_df = pd.DataFrame(results)

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

results_df.to_csv(
    RESULTS_FILE,
    index=False
)

# --------------------------------------------------
# 11. SAVE OUT-OF-FOLD PREDICTIONS
# --------------------------------------------------

predictions_df = pd.DataFrame(
    all_predictions
)

predictions_df.to_csv(
    PREDICTIONS_FILE,
    index=False
)

# --------------------------------------------------
# 12. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("FINAL MODEL COMPARISON")
print("=" * 65)

print(
    results_df[
        [
            "model",
            "accuracy",
            "precision",
            "recall",
            "f1_score"
        ]
    ].to_string(index=False)
)

print("\nResults saved:")
print(RESULTS_FILE)

print("\nOut-of-fold predictions saved:")
print(PREDICTIONS_FILE)

print("\n" + "=" * 65)
print("BASELINE EXPERIMENT COMPLETED")
print("=" * 65)

print(
    "\nIMPORTANT: Results are exploratory because "
    "the dataset contains only 20 unique stars."
)
