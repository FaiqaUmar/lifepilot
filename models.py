"""Effort (hours) and priority models trained on the samder03 task dataset (MIT).

Models are compared by 5-fold cross-validation on the training split only.
The chosen model and a simple baseline are then reported on the unseen test split.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score, mean_absolute_error, mean_squared_error)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

DATA = Path(__file__).parent / "data" / "tasks.parquet"
LABELS = ["Low", "Medium", "High"]


def load():
    d = pd.read_parquet(DATA)
    d.columns = ["task", "days", "hours", "importance", "notes"]
    d["task"] = d.task.str.strip().str.lower()
    d = d.drop_duplicates("task").reset_index(drop=True)  # no task in both splits
    d["priority"] = pd.cut(d.importance, [0, 4, 7, 10], labels=LABELS).astype(str)
    return d


def pipeline(model, numeric):
    features = ColumnTransformer(
        [("text", TfidfVectorizer(min_df=2, ngram_range=(1, 2)), "task"),
         ("num", StandardScaler(), numeric)], sparse_threshold=0)
    return Pipeline([("features", features), ("model", model)])


# The ANN and linear models learn log(hours), because hours are very skewed.
EFFORT = {
    "Linear Regression": LinearRegression(),
    "KNN": KNeighborsRegressor(n_neighbors=7, metric="cosine"),
    "ANN": MLPRegressor(hidden_layer_sizes=(32,), alpha=1.0, max_iter=3000, random_state=0),
}
PRIORITY = {
    "Decision Tree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=5, random_state=0),
    "ANN": MLPClassifier(hidden_layer_sizes=(32,), alpha=1.0, max_iter=3000, random_state=0),
}


def train_effort(d):
    train, test = train_test_split(d, test_size=0.2, random_state=42)
    y_train = np.log1p(train.hours)
    cv = {n: -cross_val_score(pipeline(m, ["days"]), train, y_train, cv=5,
                              scoring="neg_mean_absolute_error").mean()
          for n, m in EFFORT.items()}
    chosen = min(cv, key=cv.get)
    rows = []
    for name, model in [*EFFORT.items(), ("Baseline (median)", DummyRegressor(strategy="median"))]:
        fitted = pipeline(model, ["days"]).fit(train, y_train)
        pred = np.expm1(fitted.predict(test)).clip(0, 25)
        rows.append({"model": name, "cv_log_mae": cv.get(name),
                     "test_mae_hours": mean_absolute_error(test.hours, pred),
                     "test_rmse_hours": mean_squared_error(test.hours, pred) ** 0.5})
    final = pipeline(EFFORT[chosen], ["days"]).fit(train, y_train)
    return final, chosen, pd.DataFrame(rows).round(3)


def train_priority(d):
    train, test = train_test_split(d, test_size=0.2, random_state=42, stratify=d.priority)
    num = ["days", "hours"]
    cv = {n: cross_val_score(pipeline(m, num), train, train.priority, cv=5, scoring="f1_macro").mean()
          for n, m in PRIORITY.items()}
    chosen = max(cv, key=cv.get)
    rows, details = [], ""
    for name, model in [*PRIORITY.items(), ("Baseline (most common)", DummyClassifier())]:
        fitted = pipeline(model, num).fit(train, train.priority)
        pred = fitted.predict(test)
        rows.append({"model": name, "cv_f1": cv.get(name),
                     "test_accuracy": accuracy_score(test.priority, pred),
                     "test_macro_f1": f1_score(test.priority, pred, average="macro")})
        if name == chosen:
            details = (classification_report(test.priority, pred, labels=LABELS, zero_division=0)
                       + f"\nConfusion matrix (rows true, columns predicted: {LABELS})\n"
                       + str(confusion_matrix(test.priority, pred, labels=LABELS)))
    final = pipeline(PRIORITY[chosen], num).fit(train, train.priority)
    return final, chosen, pd.DataFrame(rows).round(3), details


def predict(effort, priority, name, days):
    """Suggest (hours, priority label) for a new task."""
    row = pd.DataFrame({"task": [name.lower()], "days": [float(days)]})
    row["hours"] = np.expm1(effort.predict(row)).clip(0, 25)
    return float(row.hours[0]), str(priority.predict(row)[0])


if __name__ == "__main__":
    d = load()
    out = Path(__file__).parent / "results"
    out.mkdir(exist_ok=True)
    _, e_name, e_table = train_effort(d)
    _, p_name, p_table, details = train_priority(d)
    report = (f"Rows used: {len(d)}\n\nEFFORT (chosen by CV: {e_name})\n{e_table.to_string(index=False)}"
              f"\n\nPRIORITY (chosen by CV: {p_name})\n{p_table.to_string(index=False)}\n\n{details}\n")
    (out / "metrics.txt").write_text(report)
    print(report)
