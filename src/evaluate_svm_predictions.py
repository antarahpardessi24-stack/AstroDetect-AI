
import pandas as pd

from pathlib import Path
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.svm import SVC

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "astrodetect_star_level_dataset.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "svm_oof_predictions.csv"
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

model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("classifier", SVC(
        class_weight="balanced",
        random_state=42
    ))
])

cv = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

predictions = []

for fold, (train_idx, test_idx) in enumerate(
    cv.split(X, y, groups),
    start=1
):
    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    for index, prediction in zip(test_idx, y_pred):
        predictions.append({
            "kepid": df.iloc[index]["kepid"],
            "actual_label": int(y.iloc[index]),
            "predicted_label": int(prediction),
            "correct": int(y.iloc[index]) == int(prediction),
            "fold": fold
        })

results = pd.DataFrame(predictions)

results.to_csv(OUTPUT_FILE, index=False)

print("\n===== SVM OUT-OF-FOLD PREDICTIONS =====")

print(results.to_string(index=False))

print("\nCorrect predictions:", results["correct"].sum())
print("Incorrect predictions:", (~results["correct"]).sum())

print("\nIncorrectly classified stars:")

print(
    results.loc[
        ~results["correct"]
    ].to_string(index=False)
)

print("\nSaved to:", OUTPUT_FILE)
