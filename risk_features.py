"""Which late-risk features matter? Writes results/risk_feature_check.txt."""
from pathlib import Path
from sklearn.metrics import average_precision_score
import risk

train, test = risk.split()
lines = [f"Late share in test data: {test.late.mean():.3f} (a model with no skill scores about this average precision)",
         "Decision Tree trained on ONE feature only (average precision on test students):"]
for c in risk.BASE:
    m = risk.pipeline("Decision Tree", [c]).fit(train[[c]], train.late)
    lines.append(f"  {c}: {average_precision_score(test.late, m.predict_proba(test[[c]])[:, 1]):.3f}")
full = risk.train_risk("Decision Tree")
imp = dict(zip(risk.BASE, full[-1].feature_importances_.round(3)))
lines.append(f"Feature importance in the full tree: {imp}")
Path(__file__).parent.joinpath("results", "risk_feature_check.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
