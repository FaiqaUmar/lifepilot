"""Build data/late_risk.csv.gz from three OULAD files placed in raw/.

One row per submitted tutor-marked assignment (TMA), banked results removed.
Computer-marked items (CMA) are excluded: many show every submission a few days
after the recorded due day, so their late label is not trustworthy.
late = submitted after the due day. History features use only submissions
made at least LEAD days before the current due day, so nothing leaks.
Work that was never submitted has no row and is NOT covered.
"""
from pathlib import Path

import pandas as pd

LEAD = 7
here = Path(__file__).parent
read = lambda n: pd.read_csv(here / "raw" / n, na_values="?")

a, s, info = read("assessments.csv"), read("studentAssessment.csv"), read("studentInfo.csv")
keys = ["code_module", "code_presentation", "id_student"]
m = s.merge(a, on="id_assessment")
m = m[(m.assessment_type == "TMA") & (m.is_banked == 0)].dropna(subset=["date", "date_submitted"])
m["late"] = (m.date_submitted > m.date).astype(int)
m["early"] = (m.date - m.date_submitted).clip(-30, 30)

rows = []
for _, g in m.groupby(keys, sort=False):
    items = list(zip(g.date, g.date_submitted, g.late, g.early))
    for due, _, _, _ in items:
        past = [x for x in items if x[0] < due and x[1] <= due - LEAD]
        n = len(past)
        rows.append((n, sum(x[2] for x in past) / n if n else 0.0,
                     sum(x[3] for x in past) / n if n else 0.0))
order = [i for _, g in m.groupby(keys, sort=False) for i in g.index]
history = pd.DataFrame(rows, columns=["n_prior", "late_rate", "mean_early"], index=order)
m = m.join(history).merge(info, on=keys, how="left")

columns = ["id_student", "late", "n_prior", "late_rate", "mean_early", "weight",  # used by the app
           "date", "num_of_prev_attempts", "studied_credits",          # extra experiment
           "gender", "age_band", "disability"]                                   # fairness experiment
(here / "data").mkdir(exist_ok=True)
m[columns].round(3).to_csv(here / "data" / "late_risk.csv.gz", index=False)
print(len(m), "rows,", m.id_student.nunique(), "students, late share", round(m.late.mean(), 3))
