"""Turns the app's task list and free hours into a search problem."""
from datetime import timedelta

from scheduler import Task, schedule

WEIGHTS = {"High": 3, "Medium": 2, "Low": 1}


def make_plan(tasks, days, free):
    """tasks: dicts with name, due, hours, done, priority. Returns a dict.

    Hours that do not fit into the 7 days go to extra "overflow" slots, so the
    student still gets a plan and sees what does not fit.
    """
    slots = [d for d, h in zip(days, free) for _ in range(h)]
    open_tasks = [t for t in tasks if t["done"] < t["hours"]]
    needed = sum(t["hours"] - t["done"] for t in open_tasks)
    total = max(needed, len(slots))
    end = days[-1] + timedelta(1)
    items = []
    for t in open_tasks:
        if t["due"] <= end:
            limit = sum(s < t["due"] for s in slots)
        else:  # due after this week: assume the same daily average continues
            limit = len(slots) + round(sum(free) / len(days) * (t["due"] - end).days)
        items.append(Task(t["name"], t["hours"] - t["done"], limit, WEIGHTS[t["priority"]]))
    results = {m: schedule(items, total, m, max_nodes=60_000) for m in ("astar", "ucs", "gbfs")}
    method = next((m for m in ("astar", "gbfs") if results[m]["status"] == "ok"), None)
    if method:
        plan = results[method]["plan"]
        late = results[method]["late"]
    else:  # too big to search: earliest limit first, higher priority first
        method = "rule"
        ordered = sorted(items, key=lambda t: (t.deadline, -t.weight))
        plan = [t.name for t in ordered for _ in range(t.hours)]
        late = {}
        for t in items:
            over = max(i for i, n in enumerate(plan) if n == t.name) + 1 - t.deadline
            if over > 0:
                late[t.name] = over
    return {"slots": slots, "plan": plan, "late": late, "method": method, "results": results,
            "overflow": plan[len(slots):]}
