"""LifePilot web app.  Run:  streamlit run app.py"""
import math
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

import models
from planner import WEIGHTS, make_plan
import risk
import style
import tasktype
from parser import fix_spelling, parse_task

st.set_page_config(page_title="LifePilot", page_icon="🧭", layout="wide")
st.markdown(style.CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner="Training models...")
def trained():
    d = models.load()
    effort, effort_name, effort_table = models.train_effort(d)
    priority, priority_name, priority_table, _ = models.train_priority(d)
    return effort, priority, (effort_name, effort_table), (priority_name, priority_table)


effort_model, priority_model, effort_info, priority_info = trained()


@st.cache_resource(show_spinner="Training risk model...")
def risk_model():
    chosen = (Path(__file__).parent / "results" / "risk_choice.txt").read_text().strip()
    return risk.train_risk(chosen), chosen


late_model, late_name = risk_model()


@st.cache_resource
def type_model():
    return tasktype.train()[0]


kind_model = type_model()
st.session_state.setdefault("tasks", [])
today = date.today()

top = st.container()

with st.sidebar:
    st.header("🕒 Free study hours")
    days = [today + timedelta(i) for i in range(7)]
    free = [st.slider(d.strftime("%a %d %b"), 0, 6, 2, key=f"free{i}") for i, d in enumerate(days)]

    with st.expander("📈 My submission history"):
        done = st.number_input("Past assignments submitted", 0, 20, 5)
        late_count = st.number_input("How many were late", 0, int(done), 0) if done else 0
        days_early = st.slider("Usual days early (negative = late)", -10, 10, 1)
        weight = st.slider("Course marks for one assignment (%)", 0, 40, 10)

planner_tab, lab = st.tabs(["✨ Planner", "🔬 AI Lab"])

with lab:
    with st.expander("Effort and priority results on unseen test data"):
        for title, (chosen, table) in (("Effort (hours)", effort_info), ("Priority", priority_info)):
            st.markdown(f"**{title}**: using {chosen}, chosen by cross-validation")
            st.dataframe(table, hide_index=True, width="stretch")

    with st.expander("Late-risk results"):
        st.text((Path(__file__).parent / "results" / "risk_metrics.txt").read_text())


def add_progress(i, step):
    t = st.session_state.tasks[i]
    t["done"] = min(t["hours"], max(0, t["done"] + step))


def delete_task(i):
    st.session_state.tasks.pop(i)


def smart_add():
    st.subheader("✍️ Smart add")
    text = st.text_input("Type a task", placeholder="AI quiz on Friday 3 hours")
    text, changes = fix_spelling(text)
    if changes:
        st.info("Spelling corrected: " + ", ".join(changes))
    name, due, hours = parse_task(text, today)

    kind, guess_hours, guess_priority = "other", None, "Medium"
    if name:
        kind = kind_model.predict([text])[0]
        guess_hours, guess_priority = models.predict(
            effort_model, priority_model, name, ((due or today + timedelta(3)) - today).days)
        st.caption(f"🤖 Looks like: **{kind}** · about {guess_hours:.1f} h · {guess_priority} priority. "
                   "These are estimates, so change them if they look wrong.")

    with st.form("add"):
        c1, c2, c3, c4, c5 = st.columns([3, 2, 1.3, 1.5, 1.7])
        f_name = c1.text_input("Task", value=name, max_chars=60)
        f_due = c2.date_input("Due date", value=max(due or today + timedelta(3), today))
        f_hours = c3.number_input("Hours", 1, 12, min(max(hours or math.ceil(guess_hours or 2), 1), 12))
        f_priority = c4.selectbox("Priority", list(WEIGHTS), index=list(WEIGHTS).index(guess_priority))
        f_type = c5.selectbox("Type", tasktype.TYPES, index=tasktype.TYPES.index(kind))
        if text and due is None:
            st.info("No date found in the sentence. Please check the due date.")
        if st.form_submit_button("➕ Add task", type="primary"):
            if not f_name.strip():
                st.error("Please enter a task name.")
            elif f_name.strip().lower() in [t["name"].lower() for t in st.session_state.tasks]:
                st.error("A task with this name already exists.")
            elif f_due < today:
                st.error("The due date is in the past.")
            else:
                st.session_state.tasks.append(
                    {"name": f_name.strip(), "due": f_due, "hours": int(f_hours), "done": 0,
                     "priority": f_priority, "type": f_type})


def show_planner():
    smart_add()
    tasks = st.session_state.tasks
    total = sum(t["hours"] for t in tasks)
    finished = sum(t["done"] for t in tasks)
    chance = risk.predict_risk(late_model, done, late_count, days_early, weight)
    result = make_plan(tasks, days, free)
    with top:
        st.markdown(style.hero(today, 100 * finished // total if total else 0), unsafe_allow_html=True)
        st.markdown(style.cards([
            ("📚 Open tasks", sum(t["done"] < t["hours"] for t in tasks), f"{len(tasks)} added"),
            ("⏱️ Hours left", total - finished, f"{finished} h completed"),
            ("🗓️ Free this week", f"{sum(free)} h", "change in the sidebar"),
            ("📉 Late-submission risk", f"{chance:.0%}", "from your history, rough guide")]),
            unsafe_allow_html=True)

    if not tasks:
        st.info("👋 Add your first task to build a plan.")
        return

    st.subheader("🗓️ Your week")
    if result["overflow"]:
        st.error(f"You need {len(result['overflow'])} more free hours this week. The plan below shows what fits.")
        counts = {n: result["overflow"].count(n) for n in result["overflow"]}
        st.caption("Does not fit: " + ", ".join(f"{n} ({h} h)" for n, h in counts.items()))
    if result["late"]:
        for task, n in result["late"].items():
            st.warning(f"{task} is likely to run late: it finishes {n} study hour(s) after its limit.")
    elif not result["overflow"]:
        st.success("Every task is planned before its due date.")
    st.markdown(style.week(days, result["slots"], result["plan"], [t["name"] for t in tasks]),
                unsafe_allow_html=True)
    if result["method"] != "astar":
        st.caption("This week is too large for A* within its limit, so the plan comes from "
                   + ("Greedy Best-First Search." if result["method"] == "gbfs" else "a simple deadline rule.")
                   + " It may not be the best possible plan.")

    st.subheader("📋 Tasks and progress")
    for i, t in enumerate(tasks):
        info, plus, minus, remove = st.columns([8, 1.2, 1.2, 1.2], vertical_alignment="center")
        info.markdown(style.task_card(t, result["late"]), unsafe_allow_html=True)
        plus.button("＋1 h", key=f"p{i}", on_click=add_progress, args=(i, 1), width="stretch",
                    disabled=t["done"] >= t["hours"])
        minus.button("－1 h", key=f"m{i}", on_click=add_progress, args=(i, -1), width="stretch",
                     disabled=t["done"] == 0)
        remove.button("🗑️", key=f"d{i}", on_click=delete_task, args=(i,), width="stretch", help="Delete task")

    with lab:
        st.markdown("#### Search algorithms on your week")
        st.dataframe(pd.DataFrame([
            {"Algorithm": m.upper(), "Status": r["status"], "Plan cost": r.get("cost"),
             "Nodes expanded": r.get("nodes_expanded"), "Time (ms)": r.get("ms")}
            for m, r in result["results"].items()]), hide_index=True, width="stretch")


with planner_tab:
    show_planner()
