import itertools, random
from scheduler import Task, schedule, SWITCH_COST

def brute(tasks, free):
    ids = [i for i, t in enumerate(tasks) for _ in range(t.hours)]
    best = float("inf")
    for p in set(itertools.permutations(ids)):
        c = sum(SWITCH_COST for a, b in zip(p, p[1:]) if a != b)
        for i, t in enumerate(tasks):
            finish = max(s for s, x in enumerate(p) if x == i) + 1
            c += t.weight * max(0, finish - t.deadline)
        best = min(best, c)
    return best

def test_astar_and_ucs_are_optimal():
    random.seed(1)
    for _ in range(200):
        tasks = [Task(f"t{i}", random.randint(1, 3), random.randint(0, 8), random.randint(1, 3))
                 for i in range(random.randint(1, 3))]
        free = sum(t.hours for t in tasks)
        best = brute(tasks, free)
        for m in ("astar", "ucs"):
            assert abs(schedule(tasks, free, m)["cost"] - best) < 0.01
        assert schedule(tasks, free, "gbfs")["cost"] >= best - 0.01

def test_not_enough_time():
    r = schedule([Task("a", 5, 5, 1)], 3)
    assert r == {"status": "not_enough_time", "short_by": 2}

def test_no_tasks_and_past_deadline():
    assert schedule([], 4)["plan"] == []
    assert schedule([Task("a", 2, 0, 3)], 2)["late"] == {"a": 2}

if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(); print("passed", name)
