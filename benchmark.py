"""Compare A*, UCS and GBFS on example weeks. Writes results/search_benchmark.txt."""
from pathlib import Path
import pandas as pd
from scheduler import Task, schedule

CASES = {}
for n in (3, 4, 5, 6):
    CASES[f"{n} tasks x 4 h, loose deadlines"] = [Task(f"t{i}", 4, 40 + i, 1 + i % 3) for i in range(n)]
    CASES[f"{n} tasks x 4 h, tight deadlines"] = [Task(f"t{i}", 4, 5 + i, 1 + i % 3) for i in range(n)]
CASES["Exam week (4 tasks, mixed weights)"] = [Task("AI quiz", 3, 6, 3), Task("OS assignment", 4, 12, 2),
                                               Task("Presentation", 2, 5, 2), Task("Reading", 3, 14, 1)]
rows = []
for name, tasks in CASES.items():
    free = sum(t.hours for t in tasks)
    best = None
    for m in ("astar", "ucs", "gbfs"):
        r = schedule(tasks, free, m, max_nodes=200_000)
        if m == "astar" and r["status"] == "ok":
            best = r["cost"]
        rows.append({"case": name, "method": m.upper(), "status": r["status"], "cost": r.get("cost"),
                     "optimal": None if best is None or r.get("cost") is None else abs(r["cost"] - best) < 0.01,
                     "nodes": r.get("nodes_expanded"), "ms": r.get("ms")})
extra = [("Not enough free hours (10 h needed, 6 free)", schedule([Task("a", 10, 8, 2)], 6)),
         ("No tasks", schedule([], 5)),
         ("Deadline already passed (limit 0)", schedule([Task("a", 2, 0, 3)], 2)),
         ("8 tight tasks, node limit 60000", schedule([Task(f"t{i}", 4, 5 + i, 1 + i % 3) for i in range(8)], 32, max_nodes=60_000))]
text = pd.DataFrame(rows).to_string(index=False) + "\n\nEdge cases (A*)\n"
for n, r in extra:
    text += f"{n}: {({k: v for k, v in r.items() if k != 'plan'})}\n"
Path(__file__).parent.joinpath("results", "search_benchmark.txt").write_text(text)
print(text)
