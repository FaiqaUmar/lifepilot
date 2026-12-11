"""LifePilot study scheduler: A*, Uniform-Cost Search and Greedy Best-First Search.

Time is a list of free one-hour study slots, numbered 0, 1, 2, ...
Each task needs `hours` slots, must ideally finish within the first
`deadline` slots, and has a `weight` (3 = high, 2 = medium, 1 = low priority).

Cost of a plan = weight * hours late (counted when a task finishes)
                 + SWITCH_COST each time the student changes task.
"""
import heapq
import time
from dataclasses import dataclass
from itertools import count

SWITCH_COST = 0.1


@dataclass(frozen=True)
class Task:
    name: str
    hours: int
    deadline: int  # number of free slots available before the due time
    weight: int


def heuristic(tasks, slot, remaining, last=-1):
    """Lower bound on the remaining cost, so it never overestimates:
    lateness each unfinished task would have even if worked on from now without
    a break, plus the switches needed to reach every other unfinished task."""
    late = sum(t.weight * max(0, slot + r - t.deadline)
               for t, r in zip(tasks, remaining) if r > 0)
    others = sum(1 for i, r in enumerate(remaining) if r > 0 and i != last)
    if last == -1:
        others = max(0, others - 1)  # the first task costs no switch
    return late + SWITCH_COST * others


def successors(tasks, state):
    slot, remaining, last = state
    for i, left in enumerate(remaining):
        if left == 0:
            continue
        new_remaining = remaining[:i] + (left - 1,) + remaining[i + 1:]
        cost = SWITCH_COST if last not in (-1, i) else 0.0
        if left == 1:  # this slot finishes the task
            cost += tasks[i].weight * max(0, slot + 1 - tasks[i].deadline)
        yield i, (slot + 1, new_remaining, i), cost


def schedule(tasks, free_slots, method="astar", max_nodes=500_000):
    """Return a dict with the plan (task name per slot) and search statistics."""
    if method not in ("astar", "ucs", "gbfs"):
        raise ValueError("method must be 'astar', 'ucs' or 'gbfs'")
    if free_slots < 0 or any(t.hours < 1 or t.weight < 1 for t in tasks):
        raise ValueError("free_slots >= 0, and every task needs hours >= 1 and weight >= 1")

    needed = sum(t.hours for t in tasks)
    if needed > free_slots:
        return {"status": "not_enough_time", "short_by": needed - free_slots}

    def priority(g, h):
        return {"astar": g + h, "ucs": g, "gbfs": h}[method]

    started = time.perf_counter()
    start = (0, tuple(t.hours for t in tasks), -1)
    tie = count()
    frontier = [(priority(0, heuristic(tasks, 0, start[1])), 0, next(tie), 0.0, start, [])]
    best_g = {start: 0.0}
    expanded = 0

    while frontier:
        _, _, _, g, state, plan = heapq.heappop(frontier)
        if g > best_g[state] + 1e-9:
            continue  # an outdated, more expensive copy
        if not any(state[1]):
            return {
                "status": "ok",
                "plan": [tasks[i].name for i in plan],
                "cost": round(g, 2),
                "late": late_tasks(tasks, plan),
                "nodes_expanded": expanded,
                "ms": round((time.perf_counter() - started) * 1000, 2),
            }
        expanded += 1
        if expanded > max_nodes:
            return {"status": "search_limit", "nodes_expanded": expanded}
        for i, nxt, step in successors(tasks, state):
            new_g = g + step
            if new_g < best_g.get(nxt, float("inf")) - 1e-9:
                best_g[nxt] = new_g
                h = heuristic(tasks, *nxt)
                # equal scores: expand the deeper state first
                heapq.heappush(frontier, (round(priority(new_g, h), 6), -nxt[0], next(tie),
                                          new_g, nxt, plan + [i]))

    return {"status": "no_plan"}


def late_tasks(tasks, plan):
    finish = {i: slot + 1 for slot, i in enumerate(plan)}
    return {tasks[i].name: f - tasks[i].deadline
            for i, f in finish.items() if f > tasks[i].deadline}


if __name__ == "__main__":
    week = [
        Task("AI quiz", hours=3, deadline=6, weight=3),
        Task("OS assignment", hours=4, deadline=12, weight=2),
        Task("Presentation", hours=2, deadline=5, weight=2),
        Task("Reading", hours=3, deadline=14, weight=1),
    ]
    for method in ("astar", "ucs", "gbfs"):
        print(method.upper(), schedule(week, free_slots=14, method=method))
