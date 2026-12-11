"""Late-submission risk: Logistic Regression, Decision Tree and ANN on OULAD (CC BY 4.0).

Students are never shared between training and test data. The model and its
decision threshold are chosen using the training students only.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
                             f1_score, precision_recall_curve, precision_score, recall_score)
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, cross_val_predict
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

DATA = Path(__file__).parent / "data" / "late_risk.csv.gz"
BASE = ["n_prior", "late_rate", "mean_early", "weight"]
EXTRA = ["date", "num_of_prev_attempts", "studied_credits"]
DEMOGRAPHIC = ["gender", "age_band", "disability"]
MODELS = {
    "Logistic Regression": lambda: LogisticRegression(max_iter=1000),
    "Decision Tree": lambda: DecisionTreeClassifier(max_depth=6, min_samples_leaf=100, random_state=0),
    "ANN": lambda: MLPClassifier(hidden_layer_sizes=(16,), early_stopping=True, batch_size=512,
                                 max_iter=100, random_state=0),
}


def split():
    d = pd.read_csv(DATA)
    tr, te = next(GroupShuffleSplit(1, test_size=0.2, random_state=42).split(d, groups=d.id_student))
    return d.iloc[tr], d.iloc[te]


def pipeline(name, columns):
    cats = [c for c in columns if c in DEMOGRAPHIC]
    features = ColumnTransformer(
        [("num", StandardScaler(), [c for c in columns if c not in cats]),
         ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cats)])
    return Pipeline([("features", features), ("model", MODELS[name]())])


def cross_validate(name, train, columns):
    """Out-of-fold average precision and the threshold with the best F1."""
    p = cross_val_predict(pipeline(name, columns), train[columns], train.late, groups=train.id_student,
                          cv=GroupKFold(5), method="predict_proba")[:, 1]
    precision, recall, thresholds = precision_recall_curve(train.late, p)
    f1 = 2 * precision[:-1] * recall[:-1] / np.maximum(precision[:-1] + recall[:-1], 1e-9)
    return average_precision_score(train.late, p), float(thresholds[f1.argmax()])


def score(name, model, test, columns, threshold):
    p = model.predict_proba(test[columns])[:, 1]
    y = (p >= threshold).astype(int)
    return {"model": name, "accuracy": accuracy_score(test.late, y),
            "precision": precision_score(test.late, y, zero_division=0),
            "recall": recall_score(test.late, y), "f1": f1_score(test.late, y),
            "avg_precision": average_precision_score(test.late, p)}, confusion_matrix(test.late, y)


def train_risk(chosen):
    """Fit the chosen model for the app."""
    train, _ = split()
    return pipeline(chosen, BASE).fit(train[BASE], train.late)


def predict_risk(model, done, late, days_early, weight):
    row = pd.DataFrame([{"n_prior": done, "late_rate": late / done if done else 0.0,
                         "mean_early": days_early if done else 0.0, "weight": weight}])
    return float(model.predict_proba(row)[0, 1])


if __name__ == "__main__":
    train, test = split()
    cv = {n: cross_validate(n, train, BASE) for n in MODELS}
    chosen = max(cv, key=lambda n: cv[n][0])
    rows, matrices = [], {}
    for name in MODELS:
        model = pipeline(name, BASE).fit(train[BASE], train.late)
        row, matrices[name] = score(name, model, test, BASE, cv[name][1])
        rows.append({**row, "cv_avg_precision": cv[name][0], "threshold": cv[name][1]})
    dummy = DummyClassifier(strategy="prior").fit(train[BASE], train.late)
    rows.append(score("Baseline (never late)", dummy, test, BASE, 0.5)[0])

    experiment = []
    for label, columns in (("app features", BASE), ("+ course features", BASE + EXTRA),
                           ("+ course and demographic features", BASE + EXTRA + DEMOGRAPHIC)):
        t = cross_validate(chosen, train, columns)[1]
        model = pipeline(chosen, columns).fit(train[columns], train.late)
        experiment.append(score(label, model, test, columns, t)[0])

    table = lambda r: pd.DataFrame(r).round(3).to_string(index=False)
    report = (f"Train rows {len(train)}, test rows {len(test)}, late share in test {test.late.mean():.3f}\n"
              f"Chosen by cross-validation: {chosen}\n\n{table(rows)}\n\n"
              f"Confusion matrix of {chosen} (rows true: on time, late)\n{matrices[chosen]}\n\n"
              f"Feature experiment with {chosen}\n{table(experiment)}\n")
    out = Path(__file__).parent / "results"
    out.mkdir(exist_ok=True)
    (out / "risk_metrics.txt").write_text(report)
    (out / "risk_choice.txt").write_text(chosen)
    print(report)
