from datetime import date, timedelta
from streamlit.testing.v1 import AppTest
from parser import parse_task

today = date(2026, 12, 4)  # a Friday
assert parse_task("AI quiz on Monday 3 hours", today) == ("AI quiz", date(2026, 12, 7), 3)
assert parse_task("OS assignment due in 5 days", today) == ("OS assignment", date(2026, 12, 9), None)
assert parse_task("Slides tomorrow", today)[1] == date(2026, 12, 5)
assert parse_task("", today) == ("", None, None)

at = AppTest.from_file("app.py", default_timeout=30).run()
at.text_input[0].set_value("AI quiz tomorrow 2 hours").run()
at.button[0].click().run()
assert not at.exception and at.success, "plan should be on time"

at.button(key="p0").click().run()
assert at.session_state["tasks"][0]["done"] == 1
at.button(key="d0").click().run()
assert not at.exception and at.session_state["tasks"] == []

# overload: a partial plan is still shown
at.session_state["tasks"] = [{"name": f"Big {i}", "due": date.today() + timedelta(9), "hours": 12,
                              "done": 0, "priority": "Low", "type": "other"} for i in range(8)]
at.run()
assert not at.exception and "more free hours" in at.error[0].value
for s in at.slider[:7]:
    s.set_value(0)
at.run()
assert not at.exception

assert parse_task("AI quiz 12 December", today) == ("AI quiz", date(2026, 12, 12), None)
assert parse_task("kal AI quiz", today)[1] == date(2026, 12, 5)
assert parse_task("OS lab in 2 weeks", today)[1] == date(2026, 12, 18)
assert parse_task("quiz 31 November", today)[1] is None
from parser import fix_spelling
assert fix_spelling("AI quzi on Mondy 3 huors")[0] == "AI quiz on Monday 3 hours"
assert fix_spelling("OS assignmnet tommorow")[0] == "OS assignment tomorrow"
for ok in ["buy money bank", "quit the club", "two exams on Friday", "clean house"]:
    assert fix_spelling(ok) == (ok, []), fix_spelling(ok)
print("app tests passed")
