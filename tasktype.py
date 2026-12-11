"""Task-type model: Logistic Regression and KNN on TF-IDF features.

Training data is synthetic. Cross-validation holds out whole templates. The real
test is data/task_sentences_real.csv: sentences written by people, never trained on.
"""
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline

HERE = Path(__file__).parent
TYPES = ["quiz", "assignment", "exam", "presentation", "other"]
MODELS = {"Logistic Regression": lambda: LogisticRegression(C=10, max_iter=1000),
          "KNN": lambda: KNeighborsClassifier(n_neighbors=5, metric="cosine")}


def pipeline(name):
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), MODELS[name]())


def train():
    d = pd.read_csv(HERE / "data" / "task_sentences_synthetic.csv")
    cv = {n: f1_score(d.type, cross_val_predict(pipeline(n), d.sentence, d.type, groups=d.template,
                                                  cv=GroupKFold(6)), average="macro") for n in MODELS}
    chosen = max(cv, key=cv.get)
    return pipeline(chosen).fit(d.sentence, d.type), chosen, cv, d


if __name__ == "__main__":
    _, chosen, cv, d = train()
    report = f"Synthetic training sentences: {len(d)}\nChosen by cross-validation: {chosen}\n"
    report += "".join(f"{n}: held-out-template macro F1 {v:.3f}\n" for n, v in cv.items())
    real = HERE / "data" / "task_sentences_real.csv"
    r = pd.read_csv(real).dropna() if real.exists() else pd.DataFrame()
    if len(r):
        for n in MODELS:
            p = pipeline(n).fit(d.sentence, d.type).predict(r.sentence)
            report += (f"\n{n} on {len(r)} real sentences: accuracy {accuracy_score(r.type, p):.3f}, "
                       f"macro F1 {f1_score(r.type, p, average='macro'):.3f}\n"
                       f"{TYPES}\n{confusion_matrix(r.type, p, labels=TYPES)}\n")
    else:
        report += "No real test sentences yet.\n"
    a = pd.read_csv(HERE / "data" / "task_sentences_ai_test.csv")
    for n in MODELS:
        p = pipeline(n).fit(d.sentence, d.type).predict(a.sentence)
        report += (f"\n{n} on {len(a)} AI-WRITTEN test sentences (not real student data): "
                   f"accuracy {accuracy_score(a.type, p):.3f}, macro F1 {f1_score(a.type, p, average='macro'):.3f}\n"
                   f"{TYPES}\n{confusion_matrix(a.type, p, labels=TYPES)}\n")
    (HERE / "results" / "tasktype_metrics.txt").write_text(report)
    print(report)
