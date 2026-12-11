"""Write data/task_sentences_synthetic.csv. These are SYNTHETIC sentences from
templates written with an AI assistant, not collected from students."""
import itertools, random
from pathlib import Path
import pandas as pd

SUBJECTS = ["AI", "OS", "DAA", "management", "database", "web development", "physics", "english"]
WHEN = ["tomorrow", "on Monday", "next Friday", "in 3 days", "today", ""]
TEMPLATES = {
    "quiz": ["{s} quiz {w}", "short test of {s} {w}", "prepare for {s} quiz {w}", "{s} MCQs test {w}",
             "revise 2 chapters for {s} quiz {w}", "surprise quiz in {s} {w}"],
    "assignment": ["{s} assignment due {w}", "submit {s} homework {w}", "solve {s} question sheet {w}",
                   "finish {s} lab report {w}", "write {s} case study answers {w}", "upload {s} lab task {w}"],
    "exam": ["{s} final exam {w}", "{s} midterm {w}", "study for {s} paper {w}", "{s} finals preparation {w}",
             "mid term of {s} {w}", "revise full course for {s} exam {w}"],
    "presentation": ["{s} presentation {w}", "make slides for {s} {w}", "rehearse {s} talk {w}",
                     "present {s} project to class {w}", "prepare ppt for {s} {w}", "{s} viva and demo slides {w}"],
    "other": ["buy notebook for {s} {w}", "email {s} teacher {w}", "print {s} notes {w}",
              "join {s} society meeting {w}", "pay semester fee {w}", "return {s} library book {w}"],
}

random.seed(0)
rows = []
for kind, templates in TEMPLATES.items():
    for number, t in enumerate(templates):
        combos = random.sample(list(itertools.product(SUBJECTS, WHEN)), 12)
        rows += [{"sentence": t.format(s=s, w=w).strip(), "type": kind, "template": f"{kind}{number}"}
                 for s, w in combos]
d = pd.DataFrame(rows).drop_duplicates("sentence")
d.to_csv(Path(__file__).parent / "data" / "task_sentences_synthetic.csv", index=False)
print(len(d), "synthetic sentences")
