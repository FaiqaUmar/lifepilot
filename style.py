"""Look and feel of the app."""
from html import escape

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
.stApp, .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp input, .stApp label {font-family:'Plus Jakarta Sans',sans-serif}
.stApp {background:radial-gradient(circle at 92% 4%,#ffd9ef 0,transparent 30%),radial-gradient(circle at 18% 0%,#dcd7ff 0,transparent 38%),radial-gradient(circle at 70% 95%,#d3f1ff 0,transparent 35%),#f7f6fd}
header[data-testid="stHeader"] {background:transparent}
.block-container {padding-top:1.6rem;max-width:1240px}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#1e1848,#2c1f63)}
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] label p, section[data-testid="stSidebar"] summary p {color:#f1efff}
section[data-testid="stSidebar"] div[data-testid="stExpander"] details {border-color:#ffffff30}
.hero {position:relative;overflow:hidden;background:linear-gradient(120deg,#2b1d7e,#6c5ce7 55%,#e056a0);border-radius:28px;padding:30px 38px;color:#fff;box-shadow:0 24px 50px #4834d438;display:flex;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap;margin-bottom:18px}
.hero:after {content:"";position:absolute;right:-70px;top:-90px;width:280px;height:280px;border-radius:50%;background:#ffffff1c}
.hero span.tag {background:#ffffff26;border-radius:99px;padding:5px 13px;font-size:12.5px;font-weight:600}
.hero h1 {color:#fff;font-size:42px;font-weight:800;margin:10px 0 0;padding:0;letter-spacing:-1px}
.hero p {color:#fff;opacity:.9;margin:6px 0 0}
.ring {width:128px;height:128px;border-radius:50%;display:grid;place-items:center;position:relative;z-index:1}
.ring div {width:100px;height:100px;border-radius:50%;background:#33248a;display:grid;place-items:center;align-content:center}
.ring b {font-size:26px}.ring small {font-size:11px;opacity:.8}
.cards {display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-bottom:16px}
.card {background:#ffffffd9;border-radius:20px;padding:16px 20px;border:1px solid #fff;box-shadow:0 10px 28px #4834d414;transition:transform .2s}
.card:hover {transform:translateY(-3px)}
.card small {color:#6f6893;font-weight:600}
.card b {display:block;font-size:29px;font-weight:800;color:#251b5c}
.card em {font-style:normal;font-size:12px;color:#8b85ab}
.week {display:grid;grid-template-columns:repeat(7,minmax(120px,1fr));gap:10px;overflow-x:auto;padding:8px 2px 14px}
.day {background:#ffffffd9;border-radius:20px;padding:12px;border:1px solid #fff;min-height:190px;box-shadow:0 8px 22px #4834d410}
.day.now {border:2px solid #6c5ce7}
.day h4 {margin:0;padding:0;font-size:14px;color:#251b5c}
.day .sub {font-size:11px;color:#8b85ab;margin:2px 0 10px}
.block {border-radius:12px;padding:9px 10px;margin-bottom:7px;font-size:12.5px;font-weight:700;overflow-wrap:anywhere;border-left:4px solid currentColor}
.block span {display:block;font-weight:500;font-size:11px;opacity:.8}
.free {color:#a7a2c2;font-size:12px}
.task {margin-bottom:6px;background:#ffffffe6;border-radius:18px;padding:14px 18px;border:1px solid #fff;box-shadow:0 8px 22px #4834d410}
.task b {color:#251b5c;font-size:15.5px}
.chip {display:inline-block;border-radius:99px;padding:2px 10px;font-size:11.5px;font-weight:700;margin-left:6px;background:#eceaff;color:#4834d4}
.meta {color:#7a749c;font-size:12.5px;margin:4px 0 8px}
.bar {height:7px;background:#ebe8fb;border-radius:9px;overflow:hidden}
.bar i {display:block;height:100%;background:linear-gradient(90deg,#6c5ce7,#e056a0)}
div[data-testid="stForm"] {background:#ffffffe6;border-radius:22px;border:1px solid #fff;box-shadow:0 10px 28px #4834d414}
.stButton button, .stFormSubmitButton button {border-radius:999px;font-weight:700}
button[data-testid="stBaseButton-primaryFormSubmit"] {background:linear-gradient(90deg,#5b46e0,#d9519f);border:0;padding:.55rem 1.8rem}
</style>"""

# Colours only tell tasks apart. Red is not used, so nothing looks like a warning.
COLOURS = [("#eceaff", "#4834d4"), ("#e2f1ff", "#1464a5"), ("#e0f7ef", "#0b7a57"),
           ("#f3e8ff", "#7b2cbf"), ("#e0f6f8", "#0b6b75"), ("#e9eefb", "#34477d")]


def hero(today, percent):
    return (f'<div class="hero"><div><span class="tag">{today:%A, %d %B}</span><h1>🧭 LifePilot</h1>'
            '<p>Type your task. Get a smart study plan for your week.</p></div>'
            f'<div class="ring" style="background:conic-gradient(#7dffd0 {percent}%,#ffffff33 0)">'
            f'<div><b>{percent}%</b><small>completed</small></div></div></div>')


def cards(items):
    inner = "".join(f'<div class="card"><small>{k}</small><b>{v}</b><em>{n}</em></div>' for k, v, n in items)
    return f'<div class="cards">{inner}</div>'


def task_card(t, late):
    left = (t["hours"] - t["done"])
    status = "✅ Done" if not left else ("⚠️ At risk" if t["name"] in late else "🟢 On track")
    return (f'<div class="task"><b>{escape(t["name"])}</b><span class="chip">{escape(t["type"])}</span>'
            f'<span class="chip">{t["priority"]} priority</span>'
            f'<div class="meta">Due {t["due"]:%a %d %b} · {t["done"]}/{t["hours"]} h done · {status}</div>'
            f'<div class="bar"><i style="width:{100 * t["done"] // t["hours"]}%"></i></div></div>')


def week(days, slots, plan, names):
    columns = ""
    for n, day in enumerate(days):
        todays = [task for task, slot in zip(plan, slots) if slot == day]
        blocks = ""
        for task in dict.fromkeys(todays):  # one card per task per day
            bg, fg = COLOURS[names.index(task) % len(COLOURS)]
            blocks += (f'<div class="block" style="background:{bg};color:{fg}">{escape(task)}'
                       f'<span>{todays.count(task)} hour(s)</span></div>')
        columns += (f'<div class="day{" now" if n == 0 else ""}"><h4>{"Today" if n == 0 else f"{day:%a %d}"}</h4>'
                    f'<div class="sub">{len(todays)} of {slots.count(day)} h used</div>'
                    f'{blocks or "<span class=free>Free</span>"}</div>')
    return f'<div class="week">{columns}</div>'
