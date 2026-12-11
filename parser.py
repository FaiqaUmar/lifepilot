"""Rule-based extraction of a due date and hours from a typed task."""
import re
from datetime import date, timedelta

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


KEYWORDS = DAYS + ["tomorrow", "today", "hours", "quiz", "assignment", "presentation", "exam"]
REAL_WORDS = {"quit", "exams", "hour", "days", "sundae", "toady"}  # correct words that look like keywords


def distance(a, b):
    """Edit distance where swapping two neighbouring letters counts as one step."""
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[-1][-1]


def fix_spelling(text):
    """Correct small mistakes in the keywords only. Returns (text, list of changes)."""
    changes = []

    def fix(m):
        word = m[0]
        low = word.lower()
        if len(low) < 4 or low in KEYWORDS or low in REAL_WORDS or low.rstrip("s") in KEYWORDS:
            return word
        for key in KEYWORDS:
            if low[0] == key[0] and distance(low, key) <= (2 if len(key) >= 8 else 1):
                new = key.capitalize() if key in DAYS else key
                changes.append(f"{word} → {new}")
                return new
        return word

    return re.sub(r"[A-Za-z]+", fix, text), changes


def parse_task(text, today):
    """Return (name, due_date or None, hours or None)."""
    name, due, hours = text.strip(), None, None
    m = re.search(r"\b(\d+)\s*(?:hours?|hrs?)\b", name, re.I)
    if m:
        hours, name = int(m[1]), name[:m.start()] + name[m.end():]
    months = "jan feb mar apr may jun jul aug sep oct nov dec".split()

    def calendar_date(m):
        try:
            d = date(today.year, months.index(m[2][:3].lower()) + 1, int(m[1]))
        except ValueError:
            return None  # for example 31 November
        return d if d >= today else d.replace(year=today.year + 1)

    rules = [
        (r"\b(?:(?:due\s+)?(?:on|by)\s+)?(\d{1,2})(?:st|nd|rd|th)?\s+(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b", calendar_date),
        (r"\b(?:due\s+)?in\s+(\d)\s+weeks?\b", lambda m: today + timedelta(7 * int(m[1]))),
        (r"\bkal\b", lambda m: today + timedelta(1)),
        (r"\b(?:due\s+)?today\b", lambda m: today),
        (r"\b(?:due\s+)?tomorrow\b", lambda m: today + timedelta(1)),
        (r"\b(?:due\s+)?in\s+(\d{1,3})\s+days?\b", lambda m: today + timedelta(int(m[1]))),
        (r"\b(?:(?:due\s+)?(?:on|by|next)\s+)?(" + "|".join(DAYS) + r")\b",
         lambda m: today + timedelta((DAYS.index(m[1].lower()) - today.weekday()) % 7 or 7)),
    ]
    for pattern, to_date in rules:
        m = re.search(pattern, name, re.I)
        if m:
            due, name = to_date(m), name[:m.start()] + name[m.end():]
            break
    name = re.sub(r"\s+", " ", name)
    name = re.sub(r"\s+,", ",", name).strip(" ,.-")
    return name, due, hours
