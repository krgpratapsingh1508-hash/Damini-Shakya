import base64
import calendar
import hashlib
import hmac
import html
import json
import math
import os
import random
import re
import secrets
import tempfile
import time
import unicodedata
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Meri Daily App", page_icon="💖", layout="wide", initial_sidebar_state="expanded")

IST = timezone(timedelta(hours=5, minutes=30))


def now():
    return datetime.now(IST)


def today():
    return now().date()


# ----------------------------------------------------------------------------
# Style
# ----------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
:root {--pink:#ff5f8f; --violet:#b388eb; --ink:#3b1d33; --line:rgba(255,95,143,.24);}
.stApp {font-family: 'Poppins', sans-serif;}
/* ---- Theme (config.toml ki zaroorat nahi) ---- */
:root, .stApp {color-scheme: light;}
.stApp {background: #fff7fb; color: var(--ink); accent-color: #ff5f8f;}
.stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"], [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {color: var(--ink);}
input, textarea, [data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="base-input"] {
    background: #fff !important; color: var(--ink) !important;}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="calendar"] {background: #fff !important; color: var(--ink) !important;}
[data-testid="stProgress"] [role="progressbar"] > div > div {background: linear-gradient(90deg,#ff5f8f,#b388eb) !important;}
input, textarea, button {font-family: inherit !important;}
.block-container {padding-top: 1rem; max-width: 1180px;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer {visibility: hidden;}
section[data-testid="stSidebar"] {background: linear-gradient(180deg,#fff0f6 0%,#f4eaff 100%); border-right: 1px solid var(--line);}

/* ---- Hero ---- */
.hero {position: relative; overflow: hidden;
       background: linear-gradient(120deg,#ff5f8f 0%,#ff8fb1 40%,#b388eb 100%);
       background-size: 200% 200%; animation: flow 10s ease infinite;
       padding: 1.5rem 2rem 1.6rem; border-radius: 26px; color: #fff; margin-bottom: 1rem;
       box-shadow: 0 12px 30px rgba(255,95,143,.30);}
.hero h1 {margin: .55rem 0 0 0; font-size: 2rem; color: #fff; font-weight: 700; line-height: 1.2;}
.hero p {margin: .35rem 0 0 0; opacity: .96; font-size: 1rem;}
.hero .chip {display: inline-block; background: rgba(255,255,255,.22); padding: .2rem .8rem; border-radius: 999px;
             font-size: .82rem; font-weight: 500; backdrop-filter: blur(4px);}
.hero, .hero h1, .hero p, .hero .chip {color: #fff;}
.hero::after {content: "💖 💕 ✨ 💗"; position: absolute; right: 22px; top: 16px; font-size: 1.5rem;
              letter-spacing: 8px; opacity: .5; animation: floaty 4s ease-in-out infinite;}
@keyframes flow {0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes floaty {0%,100%{transform: translateY(0)}50%{transform: translateY(-8px)}}

/* ---- Navigation pills ---- */
[data-testid="stPills"] button {border-radius: 999px !important; font-weight: 500; padding: .35rem .95rem;
                                border: 1px solid var(--line) !important; background: rgba(255,255,255,.75);
                                transition: all .15s ease;}
[data-testid="stPills"] button:hover {border-color: var(--pink) !important; transform: translateY(-1px);}
[data-testid="stPills"] button[aria-checked="true"], [data-testid="stPills"] button[aria-pressed="true"] {
    background: linear-gradient(90deg,#ff5f8f,#b388eb) !important; color: #fff !important; border-color: transparent !important;
    box-shadow: 0 6px 14px rgba(255,95,143,.28);}

/* ---- Buttons (ek hi system) ---- */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button, .stLinkButton > a {
    border-radius: 14px; font-weight: 600; min-height: 2.75rem; border: 1.5px solid var(--line);
    background: #fff; color: var(--ink); transition: all .15s ease;}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover, .stLinkButton > a:hover {
    transform: translateY(-1px); border-color: var(--pink); color: var(--pink); box-shadow: 0 8px 18px rgba(255,95,143,.25);}
.stButton > button:active, .stFormSubmitButton > button:active {transform: translateY(0); box-shadow: none;}
.stButton > button:focus-visible, .stFormSubmitButton > button:focus-visible {outline: 3px solid rgba(255,95,143,.4); outline-offset: 2px;}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primaryFormSubmit"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
    background: linear-gradient(90deg,#ff5f8f,#b388eb); border: 0; color: #fff;}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primaryFormSubmit"]:hover,
button[data-testid="stBaseButton-primary"]:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover {color: #fff; filter: brightness(1.06);}
.stButton > button[kind="primary"] p, .stFormSubmitButton > button[kind="primaryFormSubmit"] p,
button[data-testid="stBaseButton-primary"] p, button[data-testid="stBaseButton-primaryFormSubmit"] p {color: #fff;}
[data-testid="stPills"] button[aria-checked="true"] p, [data-testid="stPills"] button[aria-pressed="true"] p {color: #fff !important;}
.stButton > button:disabled, .stFormSubmitButton > button:disabled {opacity: .45; transform: none; box-shadow: none;}

/* ---- Inputs / cards ---- */
input, textarea, [data-baseweb="select"] > div {border-radius: 12px !important;}
div[data-testid="stMetric"] {background: rgba(255,126,179,.09); padding: .7rem 1rem; border-radius: 16px;
                             border: 1px solid rgba(255,126,179,.22);}
.msgcard {background: linear-gradient(135deg,#fff0f5,#f3e8ff); color: #4a2040;
          border-radius: 22px; padding: 1.4rem 1.6rem; font-size: 1.1rem; line-height: 1.7;
          border: 1px solid #f5c2d8; box-shadow: 0 6px 18px rgba(200,100,150,.20); margin: .6rem 0 1rem 0;}
.quote {border-left: 5px solid #ff7eb3; padding: .6rem 1rem; border-radius: 8px;
        background: rgba(255,126,179,.10); font-style: italic;}
.pill {display:inline-block; padding: .25rem .8rem; border-radius: 999px; font-weight:600; font-size:.9rem;
       background: linear-gradient(90deg,#ff5f8f,#b388eb); color:#fff; margin-right:.4rem;}
.countcard {border-radius: 18px; padding: .9rem 1.1rem; margin-bottom: .6rem;
            background: rgba(255,126,179,.10); border: 1px solid rgba(255,126,179,.30);}
.countcard b {font-size: 1.05rem;}
.stTabs [data-baseweb="tab-list"] {gap: 6px; flex-wrap: wrap;}
.stTabs [data-baseweb="tab"] {border-radius: 14px; padding: 8px 14px; font-weight: 500;}
.stTabs [aria-selected="true"] {background: rgba(255,126,179,.22);}

/* ---- Sidebar user card ---- */
.ucard {display: flex; gap: .8rem; align-items: center; padding: .8rem 1rem; border-radius: 18px; background: #fff;
        border: 1px solid var(--line); box-shadow: 0 6px 16px rgba(200,100,150,.12); margin-bottom: .4rem; color: var(--ink);}
.ucard .avatar {width: 46px; height: 46px; border-radius: 50%; flex: none; display: grid; place-items: center;
                background: linear-gradient(135deg,#ff5f8f,#b388eb); color: #fff; font-weight: 700; font-size: 1.2rem;}
.ucard .muted {opacity: .6; font-size: .82rem;}

/* ---- Login ---- */
.login-hero {text-align: center; margin: 1.2rem 0 1.2rem;}
.login-logo {font-size: 3.4rem; animation: floaty 3s ease-in-out infinite;}
.login-hero h1 {margin: .2rem 0 0; font-size: 2.3rem; font-weight: 700;
                background: linear-gradient(90deg,#ff5f8f,#b388eb); -webkit-background-clip: text; -webkit-text-fill-color: transparent;}
.login-hero p {margin: .3rem 0 0; opacity: .75;}

/* ---- Calendar ---- */
table.cal {border-collapse: separate; border-spacing: 3px; width: 100%; text-align: center; font-size: .85rem;}
table.cal th {opacity: .7; font-weight: 600; padding: 2px;}
table.cal td {padding: 6px 0; border-radius: 10px; color: inherit; background: rgba(128,128,128,.12);}
table.cal td.e {background: transparent;}
table.cal td.p {background: #ff5f8f; color: #fff; font-weight: 700;}
table.cal td.pp {background: #ffc2d6; color: #4a2040; font-weight: 600;}
table.cal td.pms {background: #e1d3f7; color: #3a2060;}
table.cal td.ov {background: #c9efd8; color: #1f4a35;}
table.cal td.t {outline: 2px solid #ff5f8f; outline-offset: 1px; font-weight: 700;}
.timer {font-size: 4.2rem; font-weight: 700; text-align: center; margin: .2rem 0;
        background: linear-gradient(90deg,#ff5f8f,#b388eb); -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;}
@media (max-width: 640px) {
  .block-container {padding-left: .8rem; padding-right: .8rem;}
  .hero {padding: 1.1rem 1.2rem;}
  .hero h1 {font-size: 1.45rem;}
  .hero::after {display: none;}
  .timer {font-size: 3rem;}
  .login-hero h1 {font-size: 1.8rem;}
}
</style>
""",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Data helpers
# ----------------------------------------------------------------------------
PRIORITIES = ["High", "Medium", "Low"]
CATEGORIES = ["Khana", "Travel", "Padhai", "Bill", "Shopping", "Gift/Date", "Other"]


def empty_todos():
    return pd.DataFrame(
        {
            "Done": pd.Series([], dtype="bool"),
            "Task": pd.Series([], dtype="str"),
            "Priority": pd.Series([], dtype="str"),
            "Due": pd.Series([], dtype="object"),
        }
    )


def empty_expenses():
    return pd.DataFrame(
        {
            "Date": pd.Series([], dtype="object"),
            "Category": pd.Series([], dtype="str"),
            "Note": pd.Series([], dtype="str"),
            "Amount": pd.Series([], dtype="float"),
        }
    )


def to_records(df, date_cols):
    out = df.copy()
    for c in date_cols:
        out[c] = out[c].apply(lambda v: v.isoformat() if hasattr(v, "isoformat") else None)
    out = out.astype(object).where(pd.notna(out), None)
    return out.to_dict("records")


def from_records(records, base, date_cols):
    if not records:
        return base
    df = pd.DataFrame(records)
    for c in base.columns:
        if c not in df.columns:
            df[c] = None
    df = df[list(base.columns)]
    for c in date_cols:
        parsed = pd.to_datetime(df[c], errors="coerce")
        df[c] = parsed.apply(lambda v: None if pd.isna(v) else v.date())
    return df


DEFAULTS = {
    "todos_base": empty_todos(),
    "exp_base": empty_expenses(),
    "habits": ["Paani peena 💧", "Exercise 🏃", "Padhai 📚"],
    "habit_log": {},
    "notes": "",
    "budget": 0.0,
    "my_name": "",
    "partner_name": "",
    "my_gender": "Ladka",
    "partner_gender": "Ladki",
    "since": None,
    "editor_ver": 0,
    "cycle_starts": [],
    "cycle_len": 28,
    "period_len": 5,
    "imp_dates": [],
    "timer_mode": "Focus",
    "timer_running": False,
    "timer_end": None,
    "timer_left": 25 * 60,
    "sessions": 0,
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)
ss = st.session_state
for _k in ("steno_in", "steno_sys", "steno_vow", "mode_pick"):  # page badalne par bhi yaad rahe
    if _k in ss:
        ss[_k] = ss[_k]


def commit_tables():
    """Editor me kiye gaye badlav ko base me save karo (jab table ke bahar se row jodni ho)."""
    if "todos_cur" in ss:
        ss.todos_base = ss.todos_cur.reset_index(drop=True)
    if "exp_cur" in ss:
        ss.exp_base = ss.exp_cur.reset_index(drop=True)


def snapshot():
    todos = ss.get("todos_cur", ss.todos_base)
    exp = ss.get("exp_cur", ss.exp_base)
    return {
        "todos": to_records(todos, ["Due"]),
        "expenses": to_records(exp, ["Date"]),
        "habits": ss.habits,
        "habit_log": ss.habit_log,
        "notes": ss.notes,
        "budget": ss.budget,
        "my_name": ss.my_name,
        "partner_name": ss.partner_name,
        "my_gender": ss.my_gender,
        "partner_gender": ss.partner_gender,
        "since": ss.since.isoformat() if ss.since else None,
        "cycle_starts": ss.cycle_starts,
        "cycle_len": ss.cycle_len,
        "period_len": ss.period_len,
        "imp_dates": ss.imp_dates,
    }


def restore(data):
    ss.todos_base = from_records(data.get("todos"), empty_todos(), ["Due"])
    ss.exp_base = from_records(data.get("expenses"), empty_expenses(), ["Date"])
    for k in ["habits", "habit_log", "notes", "budget", "my_name", "partner_name", "my_gender", "partner_gender", "cycle_starts", "cycle_len", "period_len", "imp_dates"]:
        if k in data:
            ss[k] = data[k]
    ss.since = date.fromisoformat(data["since"]) if data.get("since") else None
    ss.pop("todos_cur", None)
    ss.pop("exp_cur", None)
    ss.editor_ver += 1


# ----------------------------------------------------------------------------
# Accounts (login / signup) + auto-save
# ----------------------------------------------------------------------------
USER_RE = re.compile(r"^[a-z0-9_]{3,20}$")
PBKDF2_ITERS = 200_000


def data_dir():
    """Data folder. Likhna na ho sake to temp folder."""
    for base in (Path(__file__).resolve().parent / "app_data", Path(tempfile.gettempdir()) / "meri_app_data"):
        try:
            base.mkdir(parents=True, exist_ok=True)
            probe = base / ".w"
            probe.write_text("1")
            return base
        except OSError:
            continue
    raise OSError("Data folder nahi ban paya")


def _write_json(path, obj):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def _read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def load_users():
    return _read_json(data_dir() / "users.json", {})


def save_users(users):
    _write_json(data_dir() / "users.json", users)


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, PBKDF2_ITERS)
    return {"salt": salt.hex(), "hash": dk.hex(), "iters": PBKDF2_ITERS}


def check_pw(pw, rec):
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(rec["salt"]), int(rec["iters"]))
    return hmac.compare_digest(dk.hex(), rec["hash"])


def signup(username, pw, pw2, name=""):
    u = username.strip().lower()
    if not USER_RE.match(u):
        return False, "Username 3-20 akshar ka ho: sirf a-z, 0-9 aur _ (underscore)."
    if len(pw) < 6:
        return False, "Password kam se kam 6 akshar ka rakho."
    if pw != pw2:
        return False, "Dono password alag hain."
    users = load_users()
    if u in users:
        return False, "Ye username pehle se hai, doosra chuno."
    users[u] = {**hash_pw(pw), "name": name.strip(), "created": today().isoformat(), "fails": 0, "locked_until": 0}
    save_users(users)
    return True, u


def login(username, pw):
    u = username.strip().lower()
    users = load_users()
    rec = users.get(u)
    bad = "Username ya password galat hai."
    if not rec:
        time.sleep(0.6)
        return False, bad
    wait = int(rec.get("locked_until", 0) - time.time())
    if wait > 0:
        return False, f"Bahut galat koshish. {wait} second baad dobara try karo."
    if check_pw(pw, rec):
        if rec.get("fails"):
            rec["fails"] = 0
            save_users(users)
        return True, u
    rec["fails"] = int(rec.get("fails", 0)) + 1
    if rec["fails"] >= 5:
        rec["fails"], rec["locked_until"] = 0, time.time() + 120
    save_users(users)
    time.sleep(0.6)
    return False, bad


def change_password(username, old, new, new2):
    users = load_users()
    rec = users.get(username)
    if not rec or not check_pw(old, rec):
        return False, "Purana password galat hai."
    if len(new) < 6:
        return False, "Naya password kam se kam 6 akshar ka rakho."
    if new != new2:
        return False, "Naye password dono jagah same likho."
    rec.update(hash_pw(new))
    save_users(users)
    return True, "Password badal gaya."


def user_file(username):
    return data_dir() / f"u_{username}.json"


def start_session(username):
    ss.user = username
    data = _read_json(user_file(username), None)
    if data:
        restore(data)
    elif not ss.my_name.strip():
        ss.my_name = load_users().get(username, {}).get("name", "")
    ss._saved_hash = None
    st.rerun()


def logout():
    for k in list(ss.keys()):
        del ss[k]
    st.rerun()


def autosave():
    """Har run ke ant me data badla ho to account ki file me save."""
    if not ss.get("user"):
        return
    try:
        blob = json.dumps(snapshot(), ensure_ascii=False, sort_keys=True)
        h = hashlib.md5(blob.encode("utf-8")).hexdigest()
        if ss.get("_saved_hash") != h:
            _write_json(user_file(ss.user), json.loads(blob))
            ss._saved_hash = h
        ss._save_err = False
    except Exception:  # noqa: BLE001
        ss._save_err = True


ADMIN_USER = "admin"
# Admin ka starting password. Behtar hai ki server par ADMIN_PASSWORD environment variable set karo.
ADMIN_DEFAULT_PW = os.environ.get("ADMIN_PASSWORD", "admin15master")


def ensure_admin():
    """Admin account pehli baar apne aap ban jata hai (password hash ho kar save hota hai)."""
    users = load_users()
    if ADMIN_USER not in users:
        users[ADMIN_USER] = {**hash_pw(ADMIN_DEFAULT_PW), "name": "Admin", "created": today().isoformat(), "fails": 0, "locked_until": 0}
        save_users(users)
    elif check_pw("admin15mater", users[ADMIN_USER]):  # purana galat default password ho to naye default par le aao
        users[ADMIN_USER].update(hash_pw(ADMIN_DEFAULT_PW))
        save_users(users)


def is_admin():
    return ss.get("user") == ADMIN_USER


# Login ke ladka-ladki (cutout images, base64 me, alag file ki zaroorat nahi)
BOY_IMG = "data:image/webp;base64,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"
GIRL_IMG = "data:image/webp;base64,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"

LOGIN_SCENE = """
<style>
html, body {margin: 0; background: transparent; overflow: hidden;}
.sc {position: relative; width: 440px; max-width: 100%; height: 290px; margin: 0 auto; overflow: hidden;}
.ground {position: absolute; left: 22%; right: 22%; bottom: 3px; height: 12px; border-radius: 50%; background: rgba(255,95,143,.20); filter: blur(3px);}
.pair {position: absolute; left: 50%; bottom: 10px; height: 240px; display: flex; align-items: flex-end; transform: translateX(-50%);}
.pair img {height: 240px; width: auto; display: block; transform-origin: 50% 100%; filter: drop-shadow(0 8px 10px rgba(120,50,80,.28));}
.boy {animation: boy 9s ease-in-out infinite;}
.girl {animation: girl 9s ease-in-out infinite;}
.bob {animation: bob .6s ease-in-out infinite;}
.kiss {position: absolute; left: 50%; top: 52px; margin-left: -13px; font-size: 26px; opacity: 0; animation: kiss 9s ease-in-out infinite;}
.heart {position: absolute; left: 50%; top: 6px; width: 34px; height: 34px; margin-left: -17px; background: #ff3d7f;
        transform: rotate(-45deg) scale(0); opacity: 0; animation: heart 9s ease-in-out infinite; box-shadow: 0 0 22px rgba(255,61,127,.55);}
.heart::before, .heart::after {content: ""; position: absolute; width: 34px; height: 34px; background: #ff3d7f; border-radius: 50%;}
.heart::before {top: -17px; left: 0;} .heart::after {left: 17px; top: 0;}
.mini {position: absolute; top: 70px; font-size: 18px; opacity: 0; animation: mini 9s ease-out infinite;}
.m1 {left: 40%; animation-delay: .1s;} .m2 {left: 50%; animation-delay: .4s;} .m3 {left: 58%; animation-delay: .25s;}
@keyframes bob {0%, 100% {transform: translateY(0);} 50% {transform: translateY(-4px);}}
@keyframes boy {0% {transform: translateX(-230px) rotate(0);} 38% {transform: translateX(0) rotate(0);}
  46%, 74% {transform: translateX(6px) rotate(6deg);} 84%, 100% {transform: translateX(-230px) rotate(0);}}
@keyframes girl {0% {transform: translateX(230px) rotate(0);} 38% {transform: translateX(0) rotate(0);}
  46%, 74% {transform: translateX(-6px) rotate(-6deg);} 84%, 100% {transform: translateX(230px) rotate(0);}}
@keyframes kiss {0%, 44% {opacity: 0; transform: scale(.3);} 50% {opacity: 1; transform: scale(1.3);} 58%, 72% {opacity: 1; transform: scale(1);} 80%, 100% {opacity: 0;}}
@keyframes heart {0%, 46% {transform: rotate(-45deg) scale(0); opacity: 0; top: 40px;}
  58% {transform: rotate(-45deg) scale(1.25); opacity: 1; top: 10px;} 66% {transform: rotate(-45deg) scale(1); opacity: 1; top: 8px;}
  72% {transform: rotate(-45deg) scale(1.15); opacity: 1;} 78% {transform: rotate(-45deg) scale(1); opacity: 1;}
  88%, 100% {transform: rotate(-45deg) scale(1.1); opacity: 0; top: -20px;}}
@keyframes mini {0%, 50% {opacity: 0; transform: translateY(0);} 60% {opacity: 1;} 85%, 100% {opacity: 0; transform: translateY(-60px);}}
@media (max-width: 400px) {.sc {height: 250px;} .pair, .pair img {height: 205px;}}
@media (prefers-reduced-motion: reduce) {
  .boy, .girl, .kiss, .heart, .mini, .bob {animation: none;}
  .boy {transform: translateX(6px) rotate(6deg);} .girl {transform: translateX(-6px) rotate(-6deg);}
  .heart {transform: rotate(-45deg) scale(1); opacity: 1;} .kiss {opacity: 1;}}
</style>
<div class="sc">
  <div class="ground"></div>
  <div class="heart"></div>
  <div class="mini m1">💖</div><div class="mini m2">💗</div><div class="mini m3">💕</div>
  <div class="pair">
    <div class="boy"><img class="bob" src="@@BOY@@" alt=""></div>
    <div class="girl"><img class="bob" style="animation-delay:.3s" src="@@GIRL@@" alt=""></div>
    <div class="kiss">💋</div>
  </div>
</div>
""".replace("@@BOY@@", BOY_IMG).replace("@@GIRL@@", GIRL_IMG)


def render_login():
    ensure_admin()
    st.markdown(
        "<style>section[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'], "
        "[data-testid='collapsedControl'] {display: none;}</style>"
        + '<div class="login-hero"><h1>Meri Daily App</h1>'
        "<p>Kaam, kharcha, aadatein aur pyaar, sab ek jagah.</p></div>",
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        if hasattr(st, "iframe"):
            st.iframe(LOGIN_SCENE.strip(), height=296)
        else:  # purana Streamlit
            components.html(LOGIN_SCENE, height=296)
        with st.container(border=True):
            st.markdown("#### 🔐 Login")
            with st.form("login_form"):
                u = st.text_input("Username", placeholder="jaise: rahul_01")
                p = st.text_input("Password", type="password")
                go = st.form_submit_button("Login", type="primary", width="stretch")
            if go:
                if not u.strip() or not p:
                    st.warning("Username aur password dono bharo.")
                else:
                    ok, res = login(u, p)
                    if ok:
                        start_session(res)
                    else:
                        st.error(res)
        st.caption(
            "🔒 Naya account sirf admin bana sakta hai. Account chahiye to admin se kaho. "
            "Password seedha save nahi hota, sirf uska hash."
        )


if not ss.get("user"):
    render_login()
    st.stop()

# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    shown = ss.my_name.strip() or ss.user
    st.markdown(
        f'<div class="ucard"><div class="avatar">{html.escape(shown[:1].upper())}</div>'
        f'<div><b>{html.escape(shown)}</b><br><span class="muted">@{html.escape(ss.user)}</span></div></div>',
        unsafe_allow_html=True,
    )
    st.caption("⚠️ Auto-save nahi ho paya, backup download kar lo." if ss.get("_save_err") else "✅ Auto-save chalu hai")

    with st.expander("⚙️ Settings", expanded=not ss.my_name.strip()):
        ss.my_name = st.text_input("Tumhara naam", value=ss.my_name)
        ss.my_gender = st.radio("Main hoon", ["Ladka", "Ladki"], index=0 if ss.my_gender == "Ladka" else 1, horizontal=True)
        ss.partner_name = st.text_input("Partner ka naam / nickname", value=ss.partner_name, placeholder="Jaan, Babu, Priya...")
        ss.partner_gender = st.radio("Partner hai", ["Ladki", "Ladka"], index=0 if ss.partner_gender == "Ladki" else 1, horizontal=True)
        ss.since = st.date_input("Kab se saath ho?", value=ss.since or today(), max_value=today())

    with st.expander("💾 Backup / Restore"):
        st.caption("Data apne aap save hota hai. Phir bhi server restart par ud sakta hai, isliye kabhi-kabhi backup download kar lo.")
        st.download_button(
            "⬇️ Backup download",
            data=json.dumps(snapshot(), ensure_ascii=False, indent=2),
            file_name=f"meri_app_backup_{today()}.json",
            mime="application/json",
            width="stretch",
        )
        up = st.file_uploader("Purana backup (.json)", type="json")
        if up is not None and st.button("♻️ Restore", width="stretch"):
            try:
                restore(json.load(up))
                st.success("Restore ho gaya!")
                st.rerun()
            except Exception as e:  # noqa: BLE001
                st.error(f"File sahi nahi hai: {e}")

    with st.expander("🔑 Password badlo"):
        with st.form("pw_form", clear_on_submit=True):
            old_pw = st.text_input("Purana password", type="password")
            new_pw = st.text_input("Naya password (6+ akshar)", type="password")
            new_pw2 = st.text_input("Naya password dobara", type="password")
            pw_go = st.form_submit_button("Badlo", width="stretch")
        if pw_go:
            ok_pw, msg_pw = change_password(ss.user, old_pw, new_pw, new_pw2)
            (st.success if ok_pw else st.error)(msg_pw)

    if st.button("🚪 Logout", width="stretch"):
        logout()

# ----------------------------------------------------------------------------
# Hero
# ----------------------------------------------------------------------------
hour = now().hour
greet = "Good morning ☀️" if hour < 12 else "Good afternoon 🌤️" if hour < 17 else "Good evening 🌇" if hour < 21 else "Good night 🌙"
who = ss.my_name.strip() or ss.user
st.markdown(
    f"""<div class="hero"><span class="chip">📅 {now().strftime('%A, %d %B %Y')}</span>
<h1>{greet}, {html.escape(who)}!</h1>
<p>Aaj ka din shaandaar banao 💖</p></div>""",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Navigation (sirf chuna hua page chalta hai, isliye app tez rehta hai)
# ----------------------------------------------------------------------------
PAGES = {
    "🏠 Home": "home", "✅ To-Do": "todo", "💰 Kharcha": "exp", "🔥 Habits": "habit", "⏱️ Focus": "focus",
    "🖋️ Hindi Steno": "steno", "📅 Khaas Dates": "dates", "🌸 Cycle": "cycle", "📝 Notes": "notes",
    "💌 Romantic": "love", "🗣️ Baat-Cheet": "talk",
}
if is_admin():
    PAGES["🛡️ Admin"] = "admin"
ss.setdefault("page", "🏠 Home")
if hasattr(st, "pills"):
    _pick = st.pills("Menu", list(PAGES), selection_mode="single", default=list(PAGES)[0], key="nav", label_visibility="collapsed")
else:  # purana Streamlit
    _pick = st.radio("Menu", list(PAGES), index=list(PAGES).index(ss.page), horizontal=True, key="nav_r", label_visibility="collapsed")
ss.page = _pick or ss.page
cur = PAGES[ss.page]
if ss.get("_last_page") not in (None, cur):  # page badalte hi table ke badlav pakke karo
    commit_tables()
    ss.editor_ver += 1
ss._last_page = cur

# ----------------------------------------------------------------------------
# To-Do
# ----------------------------------------------------------------------------
if cur == "todo":
    st.subheader("✅ Aaj ke kaam")
    with st.form("quick_todo", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns([5, 2, 2, 1.3], vertical_alignment="bottom")
        task = c1.text_input("Naya kaam", placeholder="Kya karna hai?")
        pr = c2.selectbox("Priority", PRIORITIES, index=1)
        due = c3.date_input("Last date", value=None)
        add = c4.form_submit_button("➕ Add", width="stretch")
    if add and task.strip():
        commit_tables()
        row = pd.DataFrame([{"Done": False, "Task": task.strip(), "Priority": pr, "Due": due}])
        ss.todos_base = pd.concat([ss.todos_base, row], ignore_index=True)
        ss.todos_cur = ss.todos_base
        ss.editor_ver += 1
        st.rerun()

    st.caption("Table me seedha edit karo. Row delete: select karke Delete dabao.")
    todos = st.data_editor(
        ss.todos_base,
        num_rows="dynamic",
        width="stretch",
        key=f"todo_editor_{ss.editor_ver}",
        column_config={
            "Done": st.column_config.CheckboxColumn("Ho gaya?", default=False),
            "Task": st.column_config.TextColumn("Kaam", required=True, width="large"),
            "Priority": st.column_config.SelectboxColumn("Priority", options=PRIORITIES, default="Medium"),
            "Due": st.column_config.DateColumn("Last date"),
        },
    )
    ss.todos_cur = todos
    total = len(todos)
    done = int(todos["Done"].fillna(False).sum()) if total else 0
    st.progress(done / total if total else 0.0, text=f"{done}/{total} kaam complete")
    pending = todos[~todos["Done"].fillna(False)]
    overdue = pending[pending["Due"].apply(lambda d: isinstance(d, date) and d < today())]
    if len(overdue):
        st.warning("⚠️ Date nikal chuki: " + ", ".join(overdue["Task"].astype(str)))
    if st.button("🧹 Complete kaam hatao"):
        ss.todos_base = todos[~todos["Done"].fillna(False)].reset_index(drop=True)
        ss.todos_cur = ss.todos_base
        ss.editor_ver += 1
        st.rerun()

# ----------------------------------------------------------------------------
# Kharcha
# ----------------------------------------------------------------------------
if cur == "exp":
    st.subheader("💰 Kharcha tracker")
    with st.form("quick_exp", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns([2, 2, 3, 1.3], vertical_alignment="bottom")
        amt = c1.number_input("Amount (₹)", min_value=0.0, step=10.0)
        cat = c2.selectbox("Category", CATEGORIES)
        note = c3.text_input("Note", placeholder="Kis cheez par?")
        addx = c4.form_submit_button("➕ Add", width="stretch")
    if addx and amt > 0:
        commit_tables()
        row = pd.DataFrame([{"Date": today(), "Category": cat, "Note": note.strip(), "Amount": float(amt)}])
        ss.exp_base = pd.concat([ss.exp_base, row], ignore_index=True)
        ss.exp_cur = ss.exp_base
        ss.editor_ver += 1
        st.rerun()

    exp = st.data_editor(
        ss.exp_base,
        num_rows="dynamic",
        width="stretch",
        key=f"exp_editor_{ss.editor_ver}",
        column_config={
            "Date": st.column_config.DateColumn("Date", default=today()),
            "Category": st.column_config.SelectboxColumn("Category", options=CATEGORIES, default="Other"),
            "Note": st.column_config.TextColumn("Note"),
            "Amount": st.column_config.NumberColumn("Amount (₹)", min_value=0.0, format="₹%.2f"),
        },
    )
    ss.exp_cur = exp
    clean = exp.dropna(subset=["Amount"])
    month_mask = clean["Date"].apply(lambda d: isinstance(d, date) and (d.year, d.month) == (today().year, today().month))
    month_sum = float(clean[month_mask]["Amount"].sum()) if len(clean) else 0.0
    today_sum = float(clean[clean["Date"] == today()]["Amount"].sum()) if len(clean) else 0.0

    ss.budget = st.number_input("Is mahine ka budget (₹)", min_value=0.0, step=500.0, value=float(ss.budget))
    c1, c2, c3 = st.columns(3)
    c1.metric("Aaj", f"₹{today_sum:,.0f}")
    c2.metric("Is mahine", f"₹{month_sum:,.0f}")
    c3.metric("Bacha hua", f"₹{ss.budget - month_sum:,.0f}" if ss.budget else "—")
    if ss.budget:
        st.progress(min(month_sum / ss.budget, 1.0), text=f"Budget ka {month_sum / ss.budget * 100:.0f}% use ho gaya")
        if month_sum > ss.budget:
            st.error("Budget cross ho gaya! 😬")
    if len(clean):
        st.markdown("**Category ke hisaab se**")
        st.bar_chart(clean.groupby(clean["Category"].fillna("Other"))["Amount"].sum())
        st.download_button("⬇️ CSV download", clean.to_csv(index=False).encode("utf-8"), "kharcha.csv", "text/csv")

# ----------------------------------------------------------------------------
# Habits
# ----------------------------------------------------------------------------
if cur == "habit":
    st.subheader("🔥 Roz ki aadatein")
    tk = today().isoformat()
    done_today = set(ss.habit_log.get(tk, []))

    with st.form("add_habit", clear_on_submit=True):
        c1, c2 = st.columns([6, 1.3], vertical_alignment="bottom")
        new_h = c1.text_input("Nayi aadat", placeholder="jaise: 10 min walk 🚶")
        if c2.form_submit_button("➕ Add", width="stretch") and new_h.strip():
            if new_h.strip() not in ss.habits:
                ss.habits.append(new_h.strip())
            st.rerun()

    def streak(habit):
        n, d = 0, today()
        if habit not in ss.habit_log.get(d.isoformat(), []):
            d -= timedelta(days=1)
        while habit in ss.habit_log.get(d.isoformat(), []):
            n += 1
            d -= timedelta(days=1)
        return n

    for h in list(ss.habits):
        with st.container(border=True):
            c1, c2, c3 = st.columns([6, 2, 1], vertical_alignment="center")
            if c1.checkbox(h, value=h in done_today, key=f"hab_{tk}_{h}"):
                done_today.add(h)
            else:
                done_today.discard(h)
            c2.write(f"🔥 {streak(h)} din")
            if c3.button("🗑️", key=f"del_{h}"):
                ss.habits.remove(h)
                st.rerun()
    ss.habit_log[tk] = sorted(done_today)

    if ss.habits:
        st.markdown("**Pichle 7 din**")
        days = [today() - timedelta(days=i) for i in range(6, -1, -1)]
        grid = pd.DataFrame(
            {d.strftime("%d %b"): ["✅" if h in ss.habit_log.get(d.isoformat(), []) else "⬜" for h in ss.habits] for d in days},
            index=ss.habits,
        )
        st.dataframe(grid, width="stretch")

# ----------------------------------------------------------------------------
# Notes
# ----------------------------------------------------------------------------
if cur == "notes":
    st.subheader("📝 Quick notes")
    ss.notes = st.text_area("Kuch bhi likho (idea, list, yaad rakhne wali baat)", value=ss.notes, height=300)
    st.download_button("⬇️ Notes download", ss.notes.encode("utf-8"), "notes.txt")

# ----------------------------------------------------------------------------
# Romantic content
# ----------------------------------------------------------------------------
# {kare|kari} = tumhare gender ke hisaab se, [pyaara|pyaari] = partner ke gender ke hisaab se
MSGS = {
    "🌅 Good Morning": {
        "Hinglish": [
            "Good morning {n}! ☀️ Teri ek smile se mera poora din ban jaata hai. Aaj ka din bhi tere jaisa khoobsurat ho. 💖",
            "Subah subah sabse pehle tera hi khayal aaya, {n}. Chai se pehle tu zaroori hai mere liye ☕❤️",
            "Uth jao {n}, aaj ka din tumhara hai! Main hamesha tumhare saath hoon. Good morning 🌸",
            "Aankh khuli aur pehla thought tera tha. Aaj ka din tere naam, {n}. Apna khayal rakhna! 🥰",
        ],
        "English": [
            "Good morning, {n}! ☀️ You are the first thing on my mind and the best part of my day.",
            "Waking up is easier when I know you exist in this world. Have a beautiful day, {n}! 💖",
            "Rise and shine, {n}! Go win the day, I'm cheering for you every step of the way. 🌸",
        ],
        "Hindi": [
            "सुप्रभात {n}! ☀️ तेरी एक मुस्कान से मेरा पूरा दिन सँवर जाता है। आज का दिन तेरे जैसा खूबसूरत हो। 💖",
            "हर सुबह की पहली दुआ तू है, {n}। अपना ख़याल रखना। 🌸",
        ],
    },
    "🌙 Good Night": {
        "Hinglish": [
            "Good night {n} 🌙 Aaj ki saari thakaan chhod do, kal naya din hai. Sapno me milte hain! 💫",
            "Din kaisa bhi gaya ho, tera naam sunke sab theek lagta hai. So jao {n}, main yahin hoon. 😴❤️",
            "Chaand se bola ki mere {n} ko achhi neend dena. Good night, sweet dreams! 🌛",
        ],
        "English": [
            "Good night, {n}. Rest well, you deserve it. I'll be right here when you wake up. 🌙",
            "Whatever today was, you handled it beautifully. Sleep tight and dream of something sweet. 💫",
        ],
        "Hindi": [
            "शुभ रात्रि {n} 🌙 आज की सारी थकान भूल जाओ, मैं हमेशा तुम्हारे साथ हूँ। मीठे सपने! 💫",
            "तुम्हारी यादें ही मेरी लोरी हैं, {n}। सो जाओ, कल फिर बात करेंगे। 😴",
        ],
    },
    "🥺 Miss You": {
        "Hinglish": [
            "{n}, aaj bahut yaad aa rahi hai teri. Kaam me bhi dil nahi lag raha 🥺",
            "Sab kuch theek hai bas ek cheez kam hai, tu paas nahi hai. Miss you {n} 💞",
            "Tujhse milne ka countdown shuru ho gaya hai. Jaldi milte hain, {n}! 🤗",
        ],
        "English": [
            "I miss you more than I can put into words, {n}. Can't wait to see you. 🥺",
            "Everything is fine, just missing one thing: you. Counting the hours, {n}. 💞",
        ],
        "Hindi": [
            "आज तुम्हारी बहुत याद आ रही है, {n}। जल्दी मिलते हैं। 🥺",
            "दूरी बस जगह की है, दिल तो हमेशा तुम्हारे पास है {n}। 💞",
        ],
    },
    "❤️ I Love You": {
        "Hinglish": [
            "{n}, tu mere liye sirf ek insaan nahi, ek sukoon hai. I love you, hamesha. ❤️",
            "Mujhe nahi pata future me kya hoga, bas itna pata hai ki har plan me tu hai. Love you {n} 💍",
            "Tere saath chhoti chhoti baatein bhi special lagti hain. Thank you for being mine, {n} 💖",
        ],
        "English": [
            "{n}, you're my calm, my favorite person, and my home. I love you. ❤️",
            "I don't know what the future holds, but I know I want you in every part of it. 💍",
        ],
        "Hindi": [
            "{n}, तुम मेरे लिए सिर्फ़ एक इंसान नहीं, सुकून हो। मैं तुमसे बहुत प्यार {करता|करती} हूँ। ❤️",
            "तुम्हारे साथ हर छोटा पल भी ख़ास लगता है। शुक्रिया कि तुम मेरे हो। 💖",
        ],
    },
    "🙏 Sorry / Manana": {
        "Hinglish": [
            "{n}, mujhse galti hui, aur mujhe uska sach me afsos hai. Bahaane nahi {dunga|dungi}, bas ek mauka do sudharne ka. 🙏",
            "Tujhse naraazgi mujhe sabse zyada chubhti hai. Please baat kar lo, main sunna {chahta|chahti} hoon. 🥺",
            "Sorry {n}. Tumhari feelings meri ego se bade hain. Chalo baat karte hain? ❤️",
        ],
        "English": [
            "{n}, I'm sorry. I'd rather fix this with you than be right. Can we talk? 🙏",
            "I hurt you and I hate that. No excuses, just a sincere apology and a promise to do better. ❤️",
        ],
        "Hindi": [
            "{n}, मुझसे ग़लती हुई और मुझे सच में अफ़सोस है। एक मौका दो सुधारने का। 🙏",
            "तुम्हारी नाराज़गी मुझे सबसे ज़्यादा चुभती है। प्लीज़ बात कर लो। 🥺",
        ],
    },
    "🌹 Compliment": {
        "Hinglish": [
            "{n}, tu jab [hasta|hasti] hai na, sab kuch slow motion me chalta hai. Bahut [pyaara|pyaari] hai tu! 😍",
            "Tere andar jo kindness hai wo tere looks se bhi zyada sundar hai, {n}. Proud of you! 🌹",
            "Aaj tu kaafi smart [lag raha|lag rahi] [tha|thi]. Nazar mat lagwana! 🧿",
        ],
        "English": [
            "{n}, your smile could fix a bad day. And your kindness? Even better. 🌹",
            "I'm so proud of the person you are. You inspire me every day. ✨",
        ],
        "Hindi": [
            "{n}, तुम्हारी मुस्कान हर बुरे दिन को अच्छा बना देती है। 🌹",
            "तुम्हारी सादगी ही तुम्हारी सबसे बड़ी ख़ूबसूरती है। ✨",
        ],
    },
    "🍿 Date Invite": {
        "Hinglish": [
            "{n}, is weekend ka kya plan hai? Mere saath chai aur lambi baatein? ☕😄",
            "Ek date chahiye tujhse: movie, momos aur bahut saari hansi. Bolo kab? 🍿",
            "Chalo kahin ghoomne chalte hain, bina plan ke. Bas tu aur main. 🚗",
        ],
        "English": [
            "{n}, are you free this weekend? I'm thinking coffee, a long walk, and your company. ☕",
            "I'd love to take you out. Dinner, movie or just a walk, your pick! 🍿",
        ],
        "Hindi": [
            "{n}, इस वीकेंड का क्या प्लान है? मेरे साथ चाय और ढेर सारी बातें? ☕",
            "चलो कहीं घूमने चलते हैं, बिना प्लान के, बस तुम और मैं। 🚗",
        ],
    },
    "😜 Funny / Chhed-chhad": {
        "Hinglish": [
            "{n}, tu WiFi jaisa hai: paas ho to sab fast, door ho to dil buffering me. 📶😂",
            "Mujhe tujhse pyaar hai, aur khaane se bhi. Bas khaane ko share nahi {karta|karti}. 🍕😜",
            "Tu mera favourite notification hai. Baaki sab mute pe hain. 🔔",
        ],
        "English": [
            "You're like WiFi: when you're near, everything's fast, when you're away, my heart is buffering. 📶",
            "I love you more than pizza, and I don't say that lightly. 🍕",
        ],
        "Hindi": [
            "तुम WiFi जैसे हो, पास हो तो सब फ़ास्ट, दूर हो तो दिल बफ़रिंग में। 📶😂",
            "तुम मेरी पसंदीदा नोटिफ़िकेशन हो, बाकी सब म्यूट हैं। 🔔",
        ],
    },
    "💪 Hausla / Support": {
        "Hinglish": [
            "{n}, mujhe pata hai aaj ka din bhaari tha. Par tu strong hai, aur main tere saath hoon. Bas ek lambi saans le. 🤗",
            "Jo bhi ho raha hai, ye guzar jayega. Tu [akela|akeli] nahi hai, main hoon na. 💪❤️",
            "Tu jitna [sochta|sochti] hai usse kahin zyada capable hai. Mujhe tujh par poora bharosa hai, {n}. ✨",
        ],
        "English": [
            "{n}, I know today was heavy. You're stronger than you think and I'm right here with you. 🤗",
            "This will pass. You're not alone, I've got you. 💪❤️",
        ],
        "Hindi": [
            "{n}, मुझे पता है आज का दिन भारी था। तुम मज़बूत हो और मैं तुम्हारे साथ हूँ। 🤗",
            "जो भी हो रहा है, ये गुज़र जाएगा। मैं हूँ ना। 💪",
        ],
    },
    "🎂 Birthday / Anniversary": {
        "Hinglish": [
            "Happy Birthday {n}! 🎂 Tere bina meri life adhoori hai. Ye saal tere liye bahut saari khushiyan laaye! 🎉",
            "Happy Anniversary {n}! 💍 Har din tere saath pichle din se behtar hota hai. Thank you for everything. ❤️",
            "Aaj ka din sirf tera hai {n}. Cake tera, wish meri, aur dil to hamesha tera hai. 🎁",
        ],
        "English": [
            "Happy Birthday, {n}! 🎂 May this year give you everything you deserve and more.",
            "Happy Anniversary, {n}! Every day with you beats the last one. Here's to many more. 💍",
        ],
        "Hindi": [
            "जन्मदिन मुबारक {n}! 🎂 तुम्हारा हर सपना पूरा हो। 🎉",
            "सालगिरह मुबारक {n}! 💍 तुम्हारे साथ हर दिन ख़ास है। ❤️",
        ],
    },
}
SHAYARI = [
    "Tere saath jo chhoti si chai hai,\nwahi meri sabse badi khushi hai. ☕",
    "Duniya ki bheed me bhi,\nnazar tujhe hi dhoondhti hai. 💫",
    "Tu ho to har mushkil aasan lagti hai,\nteri hansi meri thakaan utaar deti hai. 🌸",
    "Na gift chahiye na koi tohfa,\nbas tera saath ho, wahi kaafi hai. ❤️",
    "Tere naam se shuru hota hai din mera,\nteri yaad par khatam hoti hai raat. 🌙",
    "Dil ne jab bhi sukoon maanga,\nzubaan par bas tera naam aaya. 💖",
    "Waqt kitna bhi badle,\nmera haath tere haath me rahe. 🤝",
]

DATE_IDEAS = [
    "☕ Cafe me bina phone ke 1 ghanta baat karo",
    "🌇 Sunset dekhne jao, saath me chai ya cold coffee",
    "🍜 Ek-doosre ke liye khana banao (ya try karo!)",
    "🎬 Ghar par movie night: popcorn + blanket",
    "📸 Photo walk: dono ek-doosre ki achhi photos kheencho",
    "🚲 Cycle ya bike par bina destination ghoomo",
    "📝 Ek-doosre ko chhoti si handwritten chitthi do",
    "🎲 Ludo / Uno / Carrom jo harega wo treat dega",
    "🌌 Raat ko chhat par baithkar taare dekho",
    "📚 Bookstore me jao, ek-doosre ke liye ek book chuno",
]

QUESTIONS = [
    "Hamare saath bitaye hue din me se tumhara sabse favourite din kaun sa tha?",
    "Agar kal chutti ho, to tum kya karna chahoge aur kiske saath?",
    "Aisi kaunsi cheez hai jo tumhe bahut khush karti hai par tum kam [batate|batati] ho?",
    "5 saal baad hum dono ko kahan dekhte ho?",
    "Bachpan ki sabse pyaari yaad kya hai?",
    "Meri koi ek aadat jo tumhe pasand hai?",
    "Aaj tumhara din kaisa gaya, aur kya cheez sabse achhi lagi?",
    "Koi dar ya chinta hai jisme main tumhari madad kar {sakta|sakti} hoon?",
    "Ek cheez jo tum mere saath zaroor try karna [chahte|chahti] ho?",
]

DAILY_QUOTES = [
    "Chhote kadam bhi aapko manzil tak le jaate hain. 🚶",
    "Aaj ka kaam kal par mat taalo, kal ka khud ke liye chhodo. ⏳",
    "Mushkil din bhi guzar jaate hain, bas hausla rakho. 🌈",
    "Jo roz thoda sa karta hai, wahi bade kaam kar jaata hai. 💪",
    "Apne aap par yakeen rakho, aap soch se zyada kar sakte ho. ✨",
    "Pyaar bade tohfon se nahi, roz ki chhoti parwaah se badhta hai. 💞",
    "Kaam ke saath thoda aaram bhi zaroori hai. ☕",
]
LOVE_TIPS = [
    "Aaj ek specific tareef karo, jaise: 'Aaj tumhari baat sunkar mujhe achha laga.'",
    "Aaj 10 minute phone side me rakh kar baat karo. 📵",
    "Aaj poochho: 'Tumhe aaj sabse zyada kya achha laga?'",
    "Chhota sa surprise: ek sweet note ya uski pasand ki chocolate. 🍫",
    "Aaj 'thank you' bolo kisi aisi cheez ke liye jo wo roz [karta|karti] hai.",
    "Jhagda ho to pehle samjho, phir samjhao. 🤝",
]

TOKEN_SELF = re.compile(r"\{([^{}|]+)\|([^{}|]+)\}")
TOKEN_PARTNER = re.compile(r"\[([^\[\]|]+)\|([^\[\]|]+)\]")


def fill(text):
    name = ss.partner_name.strip() or "jaan"
    me_m = ss.my_gender == "Ladka"
    pa_m = ss.partner_gender == "Ladka"
    text = TOKEN_SELF.sub(lambda m: m.group(1 if me_m else 2), text)
    text = TOKEN_PARTNER.sub(lambda m: m.group(1 if pa_m else 2), text)
    return text.replace("{n}", name)


def day_pick(items):
    """Din ke hisaab se ek fixed item (roz badalta hai)."""
    return items[today().toordinal() % len(items)]


def msg_card(text):
    safe = html.escape(text).replace("\n", "<br>")
    st.markdown(f'<div class="msgcard">{safe}</div>', unsafe_allow_html=True)


def wa_button(text, label="📲 WhatsApp par bhejo"):
    st.link_button(label, "https://wa.me/?text=" + urllib.parse.quote(text))


# ----------------------------------------------------------------------------
# Cycle helpers
# ----------------------------------------------------------------------------
PHASES = {
    "period": {
        "label": "🩸 Period ke din",
        "desc": "Body ko aaram aur pyaar chahiye.",
        "tips": [
            "Garam paani ki bottle ya garam chai/doodh 🫖",
            "Uski favourite chocolate ya comfort food 🍫",
            "Ghar ke kaam me madad, ya bas bol do 'aaj tum aaram karo' 🛋️",
            "Taane nahi, sirf saath aur patience 🤍",
            "Dard bahut zyada ho to doctor se milne ko pyaar se kaho",
        ],
        "msgs": [
            "{n}, aaj tabiyat kaisi hai? Tu bas aaram kar, baaki sab main sambhal {lunga|lungi}. Kuch chahiye to bol dena 🫶",
            "Aaj tera din slow rakhna, {n}. Garam chai, comfy blanket aur mera saath. Dard ho to bata dena, main hoon na 🤗",
            "{n}, tu jitna [sambhalta|sambhalti] hai usse zyada kisi ko nahi pata. Aaj bas khud ka khayal rakh, main yahin hoon 💖",
        ],
    },
    "follicular": {
        "label": "🌱 Fresh energy ke din",
        "desc": "Aam taur par energy aur mood achha rehta hai.",
        "tips": ["Date ya outing plan karne ka achha time 🎬", "Saath me walk ya workout 🚶", "Nayi cheezein try karo 🍜"],
        "msgs": [
            "{n}, aaj kaafi fresh feel ho raha hai na? Chalo is weekend kahin ghoomne chalte hain 🌿",
            "Tere saath ka har din achha hota hai, par aaj to energy bhi full hai! Kya plan hai? 😄",
        ],
    },
    "ovulation": {
        "label": "🌿 Mid-cycle (andaza)",
        "desc": "Cycle ka beech ka hissa, aam taur par mood achha hota hai.",
        "tips": ["Quality time ke liye achha waqt 💞", "Compliment aur chhoti si date 🌹"],
        "msgs": [
            "{n}, aaj tu aur bhi khush dikh [raha|rahi] hai. Chalo aaj thodi si date ho jaye? 🌹",
            "Tere saath ek chhota sa plan banana hai, coffee ya long drive? ☕🚗",
        ],
    },
    "luteal": {
        "label": "🍂 Slow-down ke din",
        "desc": "Energy thodi kam ho sakti hai.",
        "tips": ["Halka kaam, zyada aaram 😴", "Healthy snacks aur paani 💧", "Ghar par movie night 🍿"],
        "msgs": [
            "{n}, aaj ghar par chill karte hain? Movie, snacks aur tu. Bas itna kaafi hai 🍿",
            "Kaam ka stress mat le, thoda aaram kar. Main aaj tere liye kuch special {banata|banati} hoon 🍲",
        ],
    },
    "pms": {
        "label": "🌙 PMS ke din (period se pehle)",
        "desc": "Mood swings, thakaan ya chidchidapan ho sakta hai, ye normal hai.",
        "tips": [
            "Bahas me mat ulajho, pehle suno 👂",
            "Pasandida khana ya mithai 🍰",
            "Zyada soft bano, 'main hoon na' bolo 🤍",
            "Mood ko personally mat lo",
        ],
        "msgs": [
            "{n}, agar aaj mood upar-neeche ho to bhi koi baat nahi. Main sun{ta|ti} hoon, bina judge kiye 🤍",
            "Aaj tere liye kuch meetha {laaunga|laungi}? Bas bol de, {n} 🍫",
            "{n}, jo bhi feel ho raha hai wo valid hai. Main tere saath hoon, hamesha 💞",
        ],
    },
    "late": {
        "label": "⏳ Period abhi nahi aaya",
        "desc": "Cycle kabhi kabhi aage-peeche ho jata hai, stress ya routine ki wajah se bhi.",
        "tips": ["Pressure ya andaze mat lagao, pyaar se pucho 🤍", "Stress kam karne me madad karo", "Zarurat ho to doctor ki salah lo"],
        "msgs": [
            "{n}, koi tension mat lena, cycle kabhi kabhi upar-neeche hota hai. Main hoon na saath 🫶",
            "Aaj thoda relax karte hain, {n}. Chai pe baat karein? ☕",
        ],
    },
}


def cycle_data():
    starts = sorted({date.fromisoformat(x) for x in ss.cycle_starts})
    avg = int(ss.cycle_len)
    if len(starts) >= 2:
        gaps = [(b - a).days for a, b in zip(starts[:-1], starts[1:])][-6:]
        gaps = [g for g in gaps if 18 <= g <= 60]
        if gaps:
            avg = round(sum(gaps) / len(gaps))
    return starts, avg


def cycle_sets(starts, avg, plen):
    period, pred, pms, ov = set(), set(), set(), set()
    for st_ in starts:
        period.update(st_ + timedelta(days=i) for i in range(plen))
        ov.add(st_ + timedelta(days=avg - 14))
    if starts:
        last = starts[-1]
        for k in range(1, 7):
            p = last + timedelta(days=avg * k)
            pred.update(p + timedelta(days=i) for i in range(plen))
            pms.update(p - timedelta(days=i) for i in range(1, 6))
            ov.add(p + timedelta(days=avg - 14))
    return period, pred, pms, ov


def current_phase(starts, avg, plen):
    if not starts:
        return None
    d = (today() - starts[-1]).days
    ovd = avg - 14
    if d < 0:
        return None
    if d < plen:
        return "period", d + 1
    if d >= avg:
        return "late", d - avg + 1
    if d >= avg - 5:
        return "pms", d
    if ovd - 2 <= d <= ovd + 1:
        return "ovulation", d
    if d < ovd - 2:
        return "follicular", d
    return "luteal", d


def next_period(starts, avg):
    if not starts:
        return None
    nxt = starts[-1] + timedelta(days=avg)
    return nxt


def month_html(y, m, sets):
    period, pred, pms, ov = sets
    head = "<tr>" + "".join(f"<th>{d}</th>" for d in ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]) + "</tr>"
    rows = [head]
    for week in calendar.Calendar(firstweekday=0).monthdays2calendar(y, m):
        tds = []
        for day, _ in week:
            if day == 0:
                tds.append('<td class="e"></td>')
                continue
            dt = date(y, m, day)
            cls = "p" if dt in period else "pp" if dt in pred else "pms" if dt in pms else "ov" if dt in ov else ""
            if dt == today():
                cls += " t"
            tds.append(f'<td class="{cls}">{day}</td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    return f"<b>{calendar.month_name[m]} {y}</b><table class='cal'>{''.join(rows)}</table>"


# ----------------------------------------------------------------------------
# Khaas dates helpers
# ----------------------------------------------------------------------------
def next_occurrence(d, yearly):
    if not yearly:
        return d
    day = d.day
    for yr in (today().year, today().year + 1):
        try:
            cand = date(yr, d.month, day)
        except ValueError:  # 29 Feb
            cand = date(yr, d.month, 28)
        if cand >= today():
            return cand
    return d


def upcoming_dates():
    out = []
    for i, it in enumerate(ss.imp_dates):
        d = next_occurrence(date.fromisoformat(it["date"]), it.get("yearly", True))
        out.append(((d - today()).days, it["name"], d, i, it.get("yearly", True)))
    return sorted(out, key=lambda x: x[0])


# ----------------------------------------------------------------------------
# Focus timer
# ----------------------------------------------------------------------------
PRESETS = {"Focus": 25, "Short break": 5, "Long break": 15}


def set_timer(mode):
    ss.timer_mode = mode
    ss.timer_left = PRESETS[mode] * 60
    ss.timer_running = False
    ss.timer_end = None


def timer_remaining():
    if ss.timer_running and ss.timer_end:
        return max(0, int((ss.timer_end - now()).total_seconds()))
    return int(ss.timer_left)


def timer_body():
    rem = timer_remaining()
    if ss.timer_running and rem <= 0:
        ss.timer_running = False
        ss.timer_left = 0
        if ss.timer_mode == "Focus":
            ss.sessions += 1
        st.toast("⏰ Time ho gaya! Thoda break lo 🎉" if ss.timer_mode == "Focus" else "⏰ Break khatam, wapas kaam par!")
        st.rerun(scope="app")
    mm, sc = divmod(rem, 60)
    st.markdown(f'<div class="timer">{mm:02d}:{sc:02d}</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Tab: Focus
# ----------------------------------------------------------------------------
if cur == "focus":
    st.subheader("⏱️ Focus timer (Pomodoro)")
    st.caption("25 minute pura dhyaan, phir 5 minute break. Isse kaam jaldi aur kam thakaan me hota hai.")
    ss.setdefault("mode_pick", ss.timer_mode)
    st.radio("Mode", list(PRESETS), horizontal=True, key="mode_pick", on_change=lambda: set_timer(ss.mode_pick))
    st.fragment(run_every="1s" if ss.timer_running else None)(timer_body)()
    c1, c2, c3 = st.columns(3)
    if c1.button("▶️ Start", type="primary", width="stretch", disabled=ss.timer_running):
        if ss.timer_left <= 0:
            ss.timer_left = PRESETS[ss.timer_mode] * 60
        ss.timer_end = now() + timedelta(seconds=ss.timer_left)
        ss.timer_running = True
        st.rerun()
    if c2.button("⏸️ Pause", width="stretch", disabled=not ss.timer_running):
        ss.timer_left = timer_remaining()
        ss.timer_running = False
        st.rerun()
    if c3.button("🔄 Reset", width="stretch"):
        set_timer(ss.timer_mode)
        st.rerun()
    st.metric("Pure kiye hue focus sessions (is visit me)", ss.sessions)

# ----------------------------------------------------------------------------
# Tab: Khaas dates
# ----------------------------------------------------------------------------
if cur == "dates":
    st.subheader("📅 Khaas dates yaad rakho")
    st.caption("Birthday, anniversary, exam, bill, trip, kuch bhi. Countdown apne aap dikhega.")
    with st.form("imp_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns([4, 3, 2, 1.3], vertical_alignment="bottom")
        nm = c1.text_input("Kis cheez ki date?", placeholder="Jaan ka birthday 🎂")
        dd = c2.date_input("Date", value=today())
        yr = c3.checkbox("Har saal", value=True)
        okb = c4.form_submit_button("➕ Add", width="stretch")
    if okb and nm.strip():
        ss.imp_dates.append({"name": nm.strip(), "date": dd.isoformat(), "yearly": yr})
        st.rerun()
    ups = upcoming_dates()
    if not ups:
        st.info("Abhi koi date nahi jodi.")
    for left, name, d, idx, yearly in ups:
        c1, c2 = st.columns([10, 1], vertical_alignment="center")
        tag = "Aaj hai! 🎉" if left == 0 else f"{left} din baad" if left > 0 else f"{-left} din pehle beet gaya"
        c1.markdown(
            f'<div class="countcard"><b>{html.escape(name)}</b><br>{d.strftime("%d %B %Y")} &nbsp;<span class="pill">{tag}</span></div>',
            unsafe_allow_html=True,
        )
        if c2.button("🗑️", key=f"imp_del_{idx}"):
            ss.imp_dates.pop(idx)
            st.rerun()

# ----------------------------------------------------------------------------
# Tab: Cycle
# ----------------------------------------------------------------------------
if cur == "cycle":
    st.subheader("🌸 Partner ka cycle tracker")
    st.caption(
        "Ye partner ki permission se hi use karo. Data sirf is session me rehta hai, "
        "aur backup file sirf tumhare paas. Ye sirf ek andaza hai, medical advice nahi."
    )
    starts, avg = cycle_data()
    plen = int(ss.period_len)

    with st.expander("⚙️ Cycle settings"):
        c1, c2 = st.columns(2)
        ss.cycle_len = c1.number_input("Normal cycle kitne din ka? (jab tak data kam ho)", 21, 45, int(ss.cycle_len))
        ss.period_len = c2.number_input("Period kitne din chalta hai?", 2, 10, int(ss.period_len))

    with st.form("cycle_form", clear_on_submit=False):
        c1, c2 = st.columns([4, 1.5], vertical_alignment="bottom")
        newd = c1.date_input("Period kis din shuru hua?", value=today(), max_value=today())
        addc = c2.form_submit_button("➕ Save karo", width="stretch", type="primary")
    if addc:
        if newd.isoformat() not in ss.cycle_starts:
            ss.cycle_starts.append(newd.isoformat())
        st.rerun()

    if not starts:
        st.info("Pehli period start date save karo, phir prediction aur calendar dikhega. 2-3 cycle ke baad andaza aur sahi hota hai.")
    else:
        ph = current_phase(starts, avg, plen)
        nxt = next_period(starts, avg)
        c1, c2, c3 = st.columns(3)
        if nxt >= today():
            c1.metric("Agla period (andaza)", nxt.strftime("%d %b"), f"{(nxt - today()).days} din baad", delta_color="off")
        else:
            c1.metric("Agla period (andaza)", nxt.strftime("%d %b"), f"{(today() - nxt).days} din late", delta_color="inverse")
        c2.metric("Average cycle", f"{avg} din")
        c3.metric("Pichli start", starts[-1].strftime("%d %b"))

        if ph:
            key, dayn = ph
            info = PHASES[key]
            with st.container(border=True):
                extra = f" • Day {dayn}" if key in ("period", "late") else ""
                st.markdown(f'<span class="pill">{info["label"]}{extra}</span> {info["desc"]}', unsafe_allow_html=True)
                st.markdown("**💝 Aaj kaise care karein**")
                for t in info["tips"]:
                    st.markdown(f"- {t}")
                if st.button("💌 Iske liye ek caring message", key="care_msg"):
                    ss.care_text = fill(random.choice(info["msgs"]))
                if ss.get("care_text"):
                    msg_card(ss.care_text)
                    wa_button(ss.care_text)

        st.markdown("**📆 Calendar (agle 3 mahine)**")
        sets_ = cycle_sets(starts, avg, plen)
        cols = st.columns(3)
        for i in range(3):
            m0 = today().month - 1 + i
            y, m = today().year + m0 // 12, m0 % 12 + 1
            cols[i].markdown(month_html(y, m, sets_), unsafe_allow_html=True)
        st.markdown(
            '<span class="pill" style="background:#ff5f8f">Period</span>'
            '<span class="pill" style="background:#ffc2d6;color:#4a2040">Andaza</span>'
            '<span class="pill" style="background:#e1d3f7;color:#4a2040">PMS</span>'
            '<span class="pill" style="background:#c9efd8;color:#2c4a3a">Mid-cycle</span>',
            unsafe_allow_html=True,
        )
        with st.expander("🗂️ Pichli dates (galat entry hatao)"):
            for iso in sorted(ss.cycle_starts, reverse=True)[:12]:
                c1, c2 = st.columns([8, 1], vertical_alignment="center")
                c1.write(date.fromisoformat(iso).strftime("%d %B %Y"))
                if c2.button("🗑️", key=f"cyc_del_{iso}"):
                    ss.cycle_starts.remove(iso)
                    st.rerun()
    st.caption("⚠️ Ye calendar-method ka andaza hai. Ise family planning ya medical faisle ke liye use mat karo. Bahut dard, bahut irregular cycle ho to doctor se milo.")

# ----------------------------------------------------------------------------
# Hindi Steno helpers: Kruti Dev, Roman, Shorthand chinh
# ----------------------------------------------------------------------------
CONS = set("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह")
MATRAS = "ािीुूृेैोौॉॅ"
INDEP = set("अआइईउऊऋएऐओऔऑऍ")
SIGNS = "ंँः"


def parse_aksaras(text):
    """Hindi shabd ko akshar (cons cluster + vowel + signs) me todta hai."""
    text = unicodedata.normalize("NFD", text).replace("\u200d", "").replace("\u200c", "")
    out, cur, i, n = [], None, 0, len(text)
    while i < n:
        ch = text[i]
        if ch in CONS:
            j = i + 1
            c = ch
            if j < n and text[j] == "़":
                c += "़"
                j += 1
            if cur is None or cur["closed"]:
                cur = {"cons": [], "vowel": None, "signs": "", "closed": False}
                out.append(cur)
            cur["cons"].append(c)
            if j < n and text[j] == "्":
                i = j + 1
                if i >= n or text[i] not in CONS:  # halant shabd ke ant me ya vowel se pehle
                    cur["vowel"], cur["closed"] = "", True
                continue
            if j < n and text[j] in MATRAS:
                cur["vowel"], i = text[j], j + 1
            else:
                cur["vowel"], i = "a", j
            cur["closed"] = True
        elif ch in INDEP:
            cur = {"cons": [], "vowel": ch, "signs": "", "closed": True}
            out.append(cur)
            i += 1
        elif ch in SIGNS:
            if out and "raw" not in out[-1]:
                out[-1]["signs"] += ch
            else:
                out.append({"raw": ch})
            i += 1
        elif ch == "़":
            i += 1
        else:
            out.append({"raw": ch})
            cur = None
            i += 1
    return out


# ---- Kruti Dev 010 ----
K_FULL = {
    "क": "d", "ख": "[k", "ग": "x", "घ": "?k", "ङ": "³", "च": "p", "छ": "N", "ज": "t", "झ": ">", "ञ": "¥",
    "ट": "V", "ठ": "B", "ड": "M", "ढ": "<", "ण": ".k", "त": "r", "थ": "Fk", "द": "n", "ध": "/k", "न": "u",
    "प": "i", "फ": "Q", "ब": "c", "भ": "Hk", "म": "e", "य": ";", "र": "j", "ल": "y", "व": "o", "श": "'k",
    "ष": '"k', "स": "l", "ह": "g",
}
K_HALF = {
    "क": "D", "ख": "[", "ग": "X", "घ": "?", "च": "P", "ज": "T", "ण": ".", "त": "R", "थ": "F", "ध": "/",
    "न": "U", "प": "I", "फ": "¶", "ब": "C", "भ": "H", "म": "E", "य": "¸", "ल": "Y", "व": "O", "श": "'",
    "ष": '"', "स": "L",
}
K_STEMK = set("खघणथधभशष")
K_SPECIAL = {
    ("क", "ष"): ("{", "{k"), ("त", "र"): ("=~", "="), ("ज", "ञ"): ("K~", "K"), ("श", "र"): ("J~", "J"),
    ("द", "व"): ("}~", "}"), ("द", "य"): ("|~", "|"), ("द", "ध"): ("¼~", "¼"), ("द", "द"): (")~", ")"),
    ("क", "र"): ("Ø~", "Ø"),
}
K_MATRA = {"ा": "k", "ी": "h", "ु": "q", "ू": "w", "ृ": "`", "े": "s", "ै": "S", "ो": "ks", "ौ": "kS", "ॉ": "kW", "ॅ": "W"}
K_INDEP = {"अ": "v", "आ": "vk", "इ": "b", "ई": "bZ", "उ": "m", "ऊ": "Å", "ऋ": "_", "ए": ",", "ऐ": ",s", "ओ": "vks", "औ": "vkS", "ऑ": "vkW", "ऍ": ",W"}
K_SIGN = {"ं": "a", "ँ": "¡", "ः": "%"}


def _k_one(c):
    base, nuk = c[0], c.endswith("़")
    full = K_FULL[base] + ("+" if nuk else "")
    half = (K_HALF[base] + ("+" if nuk else "")) if base in K_HALF else full + "~"
    return half, full


def _k_cluster(cons):
    units, i = [], 0
    while i < len(cons):
        c = cons[i]
        nxt = cons[i + 1] if i + 1 < len(cons) else None
        if nxt and (c, nxt) in K_SPECIAL:
            units.append(K_SPECIAL[(c, nxt)])
            i += 2
            continue
        if nxt == "र" and c[0] in K_FULL and c != "र":
            if c[0] in "टड":
                g = K_FULL[c[0]] + "ª"
            elif c[0] in K_STEMK:
                g = K_HALF[c[0]] + "z"
            else:
                g = K_FULL[c[0]] + "z"
            units.append((g + "~", g))
            i += 2
            continue
        units.append(_k_one(c))
        i += 1
    return units


def to_kruti(text):
    out = []
    for a in parse_aksaras(text):
        if "raw" in a:
            ch = a["raw"]
            out.append("A" if ch == "।" else "AA" if ch == "॥" else chr(ord("0") + ord(ch) - 0x966) if "०" <= ch <= "९" else ch)
            continue
        cons, v = a["cons"], a["vowel"]
        sign = "".join(K_SIGN[s] for s in a["signs"])
        if not cons:
            out.append(K_INDEP.get(v, "") + sign)
            continue
        reph = len(cons) >= 2 and cons[0] == "र"
        if reph:
            cons = cons[1:]
        units = _k_cluster(cons)
        if v == "":
            body = "".join(u[0] for u in units)
        elif len(units) == 1 and cons == ["र"] and v in "ुू":
            body = "#" if v == "ु" else "$"
        else:
            body = "".join(u[0] for u in units[:-1]) + units[-1][1]
            if v == "ि":
                body = "f" + body
            elif v in K_MATRA:
                body += K_MATRA[v]
        out.append(body + ("Z" if reph else "") + sign)
    return "".join(out)


# ---- Roman ----
R_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ng", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "ny",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h",
}
R_NUKTA = {"ड": "r", "ढ": "rh", "क": "q", "ख": "kh", "ग": "g", "ज": "z", "फ": "f"}
R_MATRA = {"ा": "aa", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "o", "ॅ": "e"}
R_INDEP = {"अ": "a", "आ": "aa", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o", "ऍ": "e"}
R_SIGN = {"ं": "n", "ँ": "n", "ः": "h"}


def to_roman(text):
    words = re.split(r"(\s+)", unicodedata.normalize("NFD", text))
    res = []
    for w in words:
        if not w or w.isspace():
            res.append(w)
            continue
        aks = parse_aksaras(w)
        items = []
        for a in aks:
            if "raw" in a:
                ch = a["raw"]
                items.append({"txt": "." if ch == "।" else ch, "inh": False, "single": False, "has_v": False, "sign": True})
                continue
            cons = "".join((R_NUKTA.get(c[0], R_CONS[c[0]]) if c.endswith("़") else R_CONS[c[0]]) for c in a["cons"])
            if "".join(a["cons"][:2]) == "ज" + "ञ":
                cons = "gy" + cons[3:]
            v = a["vowel"]
            inh = v == "a"
            vtxt = "a" if inh else R_MATRA.get(v, R_INDEP.get(v, ""))
            sg = "".join(R_SIGN[s] for s in a["signs"])
            items.append({"cons": cons, "v": vtxt, "inh": inh, "single": len(a["cons"]) <= 1, "has_v": vtxt != "", "sign": bool(sg), "sg": sg,
                          "keep": len(a["cons"]) > 1 and a["cons"][-1][0] in "यर"})
        n = len(items)
        # schwa deletion (andaza)
        if n > 1 and items[-1].get("inh") and not items[-1]["sign"] and not items[-1].get("keep"):
            items[-1]["v"], items[-1]["has_v"] = "", False
        for i in range(n - 2, 0, -1):
            it = items[i]
            if it.get("inh") and not it["sign"] and items[i + 1].get("has_v") and items[i + 1].get("single") and items[i - 1].get("has_v"):
                it["v"], it["has_v"] = "", False
        res.append("".join(it["txt"] if "txt" in it else it["cons"] + it["v"] + it["sg"] for it in items))
    return "".join(res)


# ---- Shorthand chinh (practice ke liye saral, phonetic) ----
# Niyam: shabd left se right judta chalta hai; har akshar pichhle ke ant se shuru hota hai.
STENO_INK = "#3b1d33"
STENO = {}
for _chars, _ang in (("कखगघङ", 0), ("पफबभम", 30), ("चछजझञ", 60), ("टठडढण", -90), ("तथदधन", -60)):
    for _i, _c in enumerate(_chars):
        if _i == 4:  # nasal: chhoti lakeer + shuru me chhota gola
            STENO[_c] = {"kind": "nasal", "ang": _ang, "len": 30, "w": 1.8}
        else:  # 0 ak, 1 mahaprann (lamba), 2 ghosh (mota), 3 ghosh mahaprann (mota + lamba)
            STENO[_c] = {"kind": "line", "ang": _ang, "len": 42 if _i in (0, 2) else 64, "w": 4.4 if _i >= 2 else 1.8}
STENO.update({
    "य": {"kind": "arc", "ang": 0, "len": 32, "bulge": -1, "w": 1.8},
    "र": {"kind": "arc", "ang": 0, "len": 32, "bulge": 1, "w": 1.8},
    "ल": {"kind": "arc", "ang": -90, "len": 42, "bulge": -1, "w": 1.8},
    "व": {"kind": "arc", "ang": -90, "len": 42, "bulge": 1, "w": 1.8},
    "स": {"kind": "circle", "r": 5.5, "w": 1.8},
    "श": {"kind": "circle", "r": 9.5, "w": 1.8},
    "ष": {"kind": "circle", "r": 9.5, "w": 4.2},
    "ह": {"kind": "line", "ang": 90, "len": 20, "w": 1.8},
})

# ऋषि प्रणाली (हिन्दी संकेत लिपि), वर्णमाला पृष्ठ 13 ke hisaab se. Har varg ka teer = likhne ki disha.
# patla = aghosh, mota = ghosh, beech me aadi lakeer (cross) = mahaprann. Jo akshar photo me saaf nahi padhe gaye
# (नीचे RISHI_FALLBACK), unke liye apni saral prannali ka roop liya gaya hai.
RISHI = dict(STENO)
for _chars, _ang, _kind in (("कखगघ", 0, "line"), ("चछजझ", 240, "line"), ("टठडढ", -90, "line"), ("तथदध", -90, "arc"), ("पफबभ", -60, "line")):
    for _i, _c in enumerate(_chars):
        RISHI[_c] = {"kind": _kind, "ang": _ang, "len": 46, "w": 4.4 if _i >= 2 else 1.8, "cross": _i in (1, 3)}
        if _kind == "arc":
            RISHI[_c]["bulge"] = -1
RISHI_FALLBACK = "ङञणनमयरलवशषसह"
STENO_SYSTEMS = {
    "Meri saral prannali": {"table": STENO, "fallback": ""},
    "ऋषि प्रणाली (हिन्दी संकेत लिपि)": {"table": RISHI, "fallback": RISHI_FALLBACK},
}

# Swar nishaan: (stroke par jagah, nishaan ka prakar). dot=chhota, DOT=bada, dash=chhota tick, DASH=lamba tick
V_MARK = {}
for _vs, _pos, _kind in (
    ("अ", .2, "dot"), ("आा", .2, "DOT"),
    ("इि", .5, "dot"), ("ईी", .5, "DOT"), ("एेऍॅ", .5, "dash"), ("ऐै", .5, "DASH"), ("ऋृ", .5, "dot2"),
    ("उु", .8, "dot"), ("ऊू", .8, "DOT"), ("ओोऑॉ", .8, "dash"), ("औौ", .8, "DASH"),
):
    for _v in _vs:
        V_MARK[_v] = (_pos, _kind)


def _dir(deg):
    r = math.radians(deg)
    return math.cos(r), math.sin(r)


def _arc_ctrl(s):
    mx, my = (s["x0"] + s["x1"]) / 2, (s["y0"] + s["y1"]) / 2
    ln = math.hypot(s["x1"] - s["x0"], s["y1"] - s["y0"])
    nx, ny = _dir(s["ang"] + 90)
    k = s["bulge"] * ln * 0.55
    return mx + nx * k, my + ny * k


def _stroke_pt(s, t):
    """Stroke par t (0..1) wala bindu, aur uska bahar/baayi taraf wala normal."""
    if s["k"] == "circle":
        a = math.atan2(s["y0"] - s["cy"], s["x0"] - s["cx"]) + 2 * math.pi * t
        return s["cx"] + s["r"] * math.cos(a), s["cy"] + s["r"] * math.sin(a), math.cos(a), math.sin(a)
    x0, y0, x1, y1 = s["x0"], s["y0"], s["x1"], s["y1"]
    if s["k"] == "arc":
        cx, cy = _arc_ctrl(s)
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        tx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx)
        ty = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
    else:
        px, py, tx, ty = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, x1 - x0, y1 - y0
    ln = math.hypot(tx, ty) or 1.0
    return px, py, -ty / ln, tx / ln


def steno_word(word, show_vowels=True, system=None):
    """Ek Hindi shabd ko shorthand ke SVG tukdon me badalta hai. Shuruaat (0,0) par, y neeche ki taraf."""
    strokes, marks, pending = [], [], []
    cur = {"x": 0.0, "y": 0.0, "ang": 0.0}
    table = STENO_SYSTEMS[system or next(iter(STENO_SYSTEMS))]["table"]

    def add_cons(ch):
        spec = table.get(ch[0])
        if not spec:
            return None
        x, y = cur["x"], cur["y"]
        if spec["kind"] == "circle":
            nx, ny = _dir(cur["ang"] + 90)
            r = spec["r"]
            strokes.append({"k": "circle", "cx": x + nx * r, "cy": y + ny * r, "r": r, "w": spec["w"], "x0": x, "y0": y, "x1": x, "y1": y})
            return len(strokes) - 1
        ang, ln = spec["ang"], spec["len"]
        ux, uy = _dir(ang)
        s = {"k": "arc" if spec["kind"] == "arc" else "line", "x0": x, "y0": y, "x1": x + ux * ln, "y1": y + uy * ln, "w": spec["w"], "ang": ang}
        if spec["kind"] == "arc":
            s["bulge"] = spec["bulge"]
        s["cross"] = spec.get("cross", False)
        if spec["kind"] == "nasal":
            nx, ny = _dir(ang + 90)
            s["loop"] = (x + nx * 3.6, y + ny * 3.6, 3.6)
        strokes.append(s)
        cur.update(x=s["x1"], y=s["y1"], ang=ang)
        return len(strokes) - 1

    for a in parse_aksaras(word):
        if "raw" in a:
            continue
        last = None
        for c in a["cons"]:
            r = add_cons(c)
            if r is not None:
                last = r
        v = a["vowel"]
        if show_vowels and v in V_MARK:
            pos, kind = V_MARK[v]
            if a["cons"]:
                if last is not None:
                    marks.append((last, pos, kind, 1))
            elif strokes:
                marks.append((len(strokes) - 1, pos, kind, -1))
            else:
                pending.append((0, pos, kind, -1))
        for sg in a["signs"]:
            kind = "ring" if sg in "ंँ" else "colon"
            idx = last if last is not None else (len(strokes) - 1 if strokes else 0)
            (marks if strokes else pending).append((idx, 1.0, kind, 1))

    if not strokes:
        if not pending:
            return None
        strokes.append({"k": "line", "x0": 0.0, "y0": 0.0, "x1": 28.0, "y1": 0.0, "w": 1.2, "ang": 0, "ghost": True})
    marks += pending

    els, pts = [], []

    def P(x, y):  # math (y upar) -> svg (y neeche)
        pts.append((x, -y))
        return f"{x:.1f} {-y:.1f}"

    for s in strokes:
        w = s["w"]
        if s["k"] == "circle":
            els.append(f'<circle cx="{s["cx"]:.1f}" cy="{-s["cy"]:.1f}" r="{s["r"]}" stroke-width="{w}"/>')
            P(s["cx"] - s["r"], s["cy"] - s["r"])
            P(s["cx"] + s["r"], s["cy"] + s["r"])
            continue
        extra = ' stroke-opacity=".35" stroke-dasharray="3 3"' if s.get("ghost") else ""
        if s["k"] == "arc":
            cx, cy = _arc_ctrl(s)
            els.append(f'<path d="M{P(s["x0"], s["y0"])} Q{cx:.1f} {-cy:.1f} {P(s["x1"], s["y1"])}" stroke-width="{w}"/>')
            for t in (0.25, 0.5, 0.75):
                px, py, _, _ = _stroke_pt(s, t)
                P(px, py)
        else:
            els.append(f'<path d="M{P(s["x0"], s["y0"])} L{P(s["x1"], s["y1"])}" stroke-width="{w}"{extra}/>')
        if s.get("cross"):  # mahaprann: stroke ke beech aadi lakeer
            cx_, cy_, cnx, cny = _stroke_pt(s, 0.5)
            els.append(f'<path d="M{P(cx_ - cnx * 6.5, cy_ - cny * 6.5)} L{P(cx_ + cnx * 6.5, cy_ + cny * 6.5)}" stroke-width="1.8"/>')
        if "loop" in s:
            lx, ly, lr = s["loop"]
            els.append(f'<circle cx="{lx:.1f}" cy="{-ly:.1f}" r="{lr}" stroke-width="1.6"/>')
            P(lx - lr, ly - lr)
            P(lx + lr, ly + lr)

    for idx, pos, kind, side in marks:
        s = strokes[idx]
        px, py, nx, ny = _stroke_pt(s, pos)
        sd = 1 if s["k"] == "circle" else side
        tx, ty = ny, -nx
        if kind in ("dot", "DOT"):
            r = 2.3 if kind == "dot" else 4.0
            mx, my = px + nx * sd * (6 + r), py + ny * sd * (6 + r)
            els.append(f'<circle cx="{mx:.1f}" cy="{-my:.1f}" r="{r}" fill="currentColor" stroke="none"/>')
            P(mx - r, my - r)
            P(mx + r, my + r)
        elif kind == "dot2":
            for k in (-1, 1):
                mx, my = px + nx * sd * 8 + tx * 3.6 * k, py + ny * sd * 8 + ty * 3.6 * k
                els.append(f'<circle cx="{mx:.1f}" cy="{-my:.1f}" r="2" fill="currentColor" stroke="none"/>')
                P(mx - 2, my - 2)
                P(mx + 2, my + 2)
        elif kind in ("dash", "DASH"):
            ln = 8 if kind == "dash" else 15
            ax, ay = px + nx * sd * 3.5, py + ny * sd * 3.5
            els.append(f'<path d="M{P(ax, ay)} L{P(ax + nx * sd * ln, ay + ny * sd * ln)}" stroke-width="2.2"/>')
        elif kind == "ring":
            mx, my = px + nx * sd * 9, py + ny * sd * 9
            els.append(f'<circle cx="{mx:.1f}" cy="{-my:.1f}" r="2.8" stroke-width="1.5"/>')
            P(mx - 3, my - 3)
            P(mx + 3, my + 3)
        elif kind == "colon":
            for d in (7, 13):
                mx, my = px + nx * sd * d, py + ny * sd * d
                els.append(f'<circle cx="{mx:.1f}" cy="{-my:.1f}" r="1.9" fill="currentColor" stroke="none"/>')
                P(mx - 2, my - 2)
                P(mx + 2, my + 2)

    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return {"els": els, "bbox": (min(xs), min(ys), max(xs), max(ys))}


def steno_cards_svg(items, maxw=880, fixed=None, pad=16, gap=12, label_h=28, ink=STENO_INK):
    """items: [(label, steno_word(...))] -> (svg_string, width, height). Card seedhe, saaf, light/dark dono me dikhte hain."""
    cards, x, y, row_h, tot_w = [], 0.0, 0.0, 0.0, 0.0
    for label, d in items:
        bx0, by0, bx1, by1 = d["bbox"]
        bw, bh = bx1 - bx0, by1 - by0
        cw, ch = fixed if fixed else (max(84.0, bw + 2 * pad), max(84.0, bh + 2 * pad + label_h))
        if x > 0 and x + cw > maxw:
            x, y, row_h = 0.0, y + row_h + gap, 0.0
        ox = x + (cw - bw) / 2 - bx0
        oy = y + (ch - label_h - bh) / 2 - by0
        guide_y = oy  # shabd ki shuruaat wali rekha (likhne ki line)
        cards.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="14" fill="#ffffff" stroke="#f1b8d0" stroke-width="1.2"/>'
            f'<line x1="{x + 8:.1f}" y1="{guide_y:.1f}" x2="{x + cw - 8:.1f}" y2="{guide_y:.1f}" stroke="#f6cfe0" stroke-width="1" stroke-dasharray="3 4"/>'
            f'<g transform="translate({ox:.1f} {oy:.1f})" stroke="{ink}" color="{ink}" fill="none" stroke-linecap="round" stroke-linejoin="round">{"".join(d["els"])}</g>'
            f'<text x="{x + cw / 2:.1f}" y="{y + ch - 9:.1f}" text-anchor="middle" font-size="15" fill="#7a4f6d" '
            f'font-family="\'Noto Sans Devanagari\',\'Nirmala UI\',Mangal,\'Kohinoor Devanagari\',Arial,sans-serif">{html.escape(label)}</text>'
        )
        x += cw + gap
        row_h = max(row_h, ch)
        tot_w = max(tot_w, x - gap)
    W, H = max(tot_w, 1.0), y + row_h
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.1f} {H:.1f}">'
        f'{"".join(cards)}</svg>'
    )
    return svg, W, H


def steno_page(text, show_vowels=True, system=None):
    items = []
    for w in text.split():
        d = steno_word(w, show_vowels, system)
        if d:
            items.append((w, d))
    return steno_cards_svg(items) if items else None


def steno_chart(kind, system=None):
    if kind == "cons":
        labels, cols = list("कखगघङपफबभमचछजझञटठडढणतथदधनयरलवशषसह"), 5
    else:
        labels, cols = ["का", "कि", "की", "कु", "कू", "के", "कै", "को", "कौ", "कं", "कः"], 6
    fb = STENO_SYSTEMS[system or next(iter(STENO_SYSTEMS))]["fallback"]
    items = [(c + ("*" if c in fb else ""), steno_word(c, True, system)) for c in labels]
    cw, ch = 112, 122
    return steno_cards_svg(items, maxw=cols * cw + (cols - 1) * 12, fixed=(cw, ch))


def show_svg(svg, w):
    """SVG ko pakka dikhao: pehle st.image, na chale to <img> data-URI."""
    try:
        st.image(svg, width=int(min(w, 1100)))
    except Exception:  # noqa: BLE001
        b64 = base64.b64encode(svg.encode("utf-8")).decode()
        st.markdown(f'<img src="data:image/svg+xml;base64,{b64}" style="max-width:100%">', unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Tab: Hindi Steno
# ----------------------------------------------------------------------------
if cur == "steno":
    st.subheader("🖋️ Hindi Steno")
    st.caption("Hindi (Unicode) me kuch bhi likho ya paste karo. Neeche teen roop me output milega.")
    ss.setdefault("steno_in", "भारत एक महान देश है")
    steno_in = st.text_area("Hindi likho", height=120, key="steno_in")
    k_tab, s_tab, r_tab = st.tabs(["🔤 Kruti Dev", "✍️ Shorthand chinh", "🔡 Roman"])
    with k_tab:
        kd = to_kruti(steno_in)
        st.code(kd, language=None, wrap_lines=True)
        st.download_button("⬇️ Kruti Dev text (.txt)", kd.encode("utf-8"), "kruti_dev.txt")
        st.caption(
            "Ye text Word/Notepad me paste karke font **Kruti Dev 010** lagao tabhi Hindi dikhega. "
            "Kruti Dev me ',' aur '?' ki keys alag hoti hain, isliye comma/prashn-chinh Word me alag se daalo. "
            "Mushkil jodakshar me kabhi kabhi font ke hisaab se thoda farak ho sakta hai."
        )
    with s_tab:
        ss.setdefault("steno_sys", list(STENO_SYSTEMS)[0])
        sys_name = st.selectbox("Prannali chuno", list(STENO_SYSTEMS), key="steno_sys")
        is_rishi = sys_name != "Meri saral prannali"
        ss.setdefault("steno_vow", True)
        show_v = st.toggle(
            "Swar / matra ke nishaan dikhao",
            key="steno_vow",
            help="Band karoge to sirf vyanjan ki lakeerein banengi. Tez likhne ke liye yahi 'skeleton' roop chalta hai.",
        )
        page = steno_page(steno_in, show_v, sys_name)
        if page:
            svg_s, w_s, _ = page
            show_svg(svg_s, w_s)
            st.download_button("⬇️ Shorthand image (.svg)", svg_s.encode("utf-8"), "shorthand.svg", "image/svg+xml")
        else:
            st.info("Upar Hindi shabd likho, yahan unke chinh bann jayenge.")
        if is_rishi:
            st.info(
                "**ऋषि प्रणाली:** क/च/ट/त/प वर्ग ke chinh aapki book (वर्णमाला, पृष्ठ 13) ke hisaab se hain. "
                "**\\*** wale akshar book ki photo me saaf nahi padhe gaye, unke liye apni saral prannali ka roop laga hai. "
                "Swar (matra) ke chinh bhi abhi apne hain."
            )
        else:
            st.warning(
                "Ye **practice ke liye banaya gaya saral (illustrative) shorthand** hai, kisi board/exam ki official Hindi aashulipi "
                "ke chinh nahi. Exam ke liye apni steno book ke chinh hi use karo."
            )
        with st.expander("📖 Chinh chart: har akshar kaise likhna hai"):
            st.markdown("**Vyanjan** (har akshar pichhle akshar ke ant se shuru hota hai)")
            c_svg, c_w, _ = steno_chart("cons", sys_name)
            show_svg(c_svg, c_w)
            st.markdown("**Matra / chinh** (yahan 'क' par lagakar dikhaye hain)")
            v_svg, v_w, _ = steno_chart("vowel", sys_name)
            show_svg(v_svg, v_w)
            if is_rishi:
                st.markdown(
                    "- **Disha (teer):** क-वर्ग → (baayen se daayen), च-वर्ग ↙ (upar se neeche-baayen), ट-वर्ग ↓ (seedhi neeche), "
                    "त-वर्ग khada chaap \"(\" (upar se neeche), प-वर्ग ↘ (upar se neeche-daayen).\n"
                    "- **Varg ke 4 roop:** 1) patli lakeer 2) patli + **beech me aadi lakeer** (mahaprann) 3) **moti** lakeer (ghosh) 4) moti + aadi lakeer.\n"
                    "- **Jodna:** har akshar pichhle ke ant se shuru hota hai.\n"
                    "- **\\*** wale akshar: photo me saaf nahi the, abhi apni saral prannali ka roop."
                )
            else:
                st.markdown(
                    "- **Disha (varg ke hisaab se):** क-वर्ग seedhi (—), प-वर्ग halki upar dhalan, च-वर्ग tez upar dhalan (/), "
                    "ट-वर्ग seedhi neeche (|), त-वर्ग tirchhi neeche (\\).\n"
                    "- **Varg me 5 akshar:** 1) patli chhoti 2) patli **lambi** (mahaprann) 3) **moti** chhoti (ghosh) 4) **moti lambi** 5) nasal: chhoti lakeer, shuru me chhota gola.\n"
                    "- **य:** neeche jhuka chhota chaap, **र:** upar ubhra chaap, **ल:** khada chaap jo baayin taraf jhuka hai, **व:** khada chaap jo daayin taraf jhuka hai.\n"
                    "- **स:** chhota gola, **श:** bada gola, **ष:** bada **mota** gola. **ह:** chhoti upar ki tick.\n"
                    "- **Swar:** lakeer ke paas nishaan. Jagah: अ/आ shuruaat, इ/ई/ए/ऐ beech, उ/ऊ/ओ/औ ant ke paas. "
                    "Chhota bindu = chhota swar, bada bindu = lamba swar, chhoti tick = ए/ओ, lambi tick = ऐ/औ.\n"
                    "- **ं / ँ:** lakeer ke ant par chhota khali gola. **ः:** ant par do bindu. **ऋ/ृ:** do chhote bindu.\n"
                    "- **Sirf swar wale shabd** (jaise आ) ek halki dotted aadhar-lakeer par likhe jaate hain. Nukta alag se nahi dikhaya jata."
                )
    with r_tab:
        rm = to_roman(steno_in)
        st.code(rm, language=None, wrap_lines=True)
        st.caption("Roman me kuch shabd (jaise naam) ka uchcharan thoda alag ho sakta hai. Isse apne hisaab se edit kar lo.")

# ----------------------------------------------------------------------------
# Home
# ----------------------------------------------------------------------------
if cur == "home":
    todos_now = ss.get("todos_cur", ss.todos_base)
    exp_now = ss.get("exp_cur", ss.exp_base).dropna(subset=["Amount"])
    pend = int((~todos_now["Done"].fillna(False)).sum()) if len(todos_now) else 0
    hab_done = len(ss.habit_log.get(today().isoformat(), []))
    spent = float(exp_now[exp_now["Date"] == today()]["Amount"].sum()) if len(exp_now) else 0.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Baaki kaam", pend)
    c2.metric("Habits aaj", f"{hab_done}/{len(ss.habits)}")
    c3.metric("Aaj ka kharcha", f"₹{spent:,.0f}")
    c4.metric("Saath me", f"{(today() - ss.since).days} din" if ss.since and ss.since != today() else "—")

    st.markdown(f'<div class="quote">{day_pick(DAILY_QUOTES)}</div>', unsafe_allow_html=True)
    st.write("")
    h1, h2 = st.columns(2)
    with h1, st.container(border=True):
        st.markdown("**📅 Aane wali khaas dates**")
        ups_h = [u for u in upcoming_dates() if u[0] >= 0][:3]
        if ups_h:
            for left, name, d, _, _ in ups_h:
                st.markdown(f"- {html.escape(name)}: **{'Aaj!' if left == 0 else str(left) + ' din baad'}**")
        else:
            st.caption("'Khaas Dates' tab me birthday/anniversary jodo.")
    with h2, st.container(border=True):
        st.markdown("**🌸 Partner care**")
        st_h, avg_h = cycle_data()
        ph_h = current_phase(st_h, avg_h, int(ss.period_len))
        if ph_h:
            nx = next_period(st_h, avg_h)
            st.markdown(f"{PHASES[ph_h[0]]['label']}")
            st.caption(f"Agla period andaza: {nx.strftime('%d %b')}" + (f" ({(nx - today()).days} din baad)" if nx >= today() else " (late)"))
        else:
            st.caption("'Cycle' tab me pehli date save karo.")
    st.write("")
    with st.container(border=True):
        st.markdown("**💡 Aaj ka love tip**")
        st.write(fill(day_pick(LOVE_TIPS)))
        if st.button("💌 Ek sweet message chahiye?"):
            st.session_state.home_msg = fill(random.choice(MSGS["🌅 Good Morning" if hour < 17 else "🌙 Good Night"]["Hinglish"]))
        if ss.get("home_msg"):
            msg_card(ss.home_msg)
            wa_button(ss.home_msg)

# ----------------------------------------------------------------------------
# Romantic
# ----------------------------------------------------------------------------
if cur == "love":
    st.subheader("💌 Romantic messages")
    if not ss.partner_name.strip():
        st.info("👈 Sidebar me partner ka naam / nickname daalo, message usi ke naam se banenge.")
    s1, s2, s3, s4, s5 = st.tabs(["✉️ Message", "✍️ Love letter", "🎶 Shayari", "📅 Anniversary", "🎲 Date & Sawal"])

    with s1:
        a, b = st.columns(2)
        occasion = a.selectbox("Kab / kis mood me?", list(MSGS.keys()))
        lang = b.radio("Language", ["Hinglish", "English", "Hindi"], horizontal=True)
        key = f"msg_{occasion}_{lang}"
        if st.button("✨ Naya message", type="primary") or key not in ss:
            ss[key] = random.choice(MSGS[occasion][lang])
        final = fill(ss[key])
        if ss.my_name.strip():
            final += f"\n\n- {ss.my_name.strip()}"
        msg_card(final)
        edit = st.text_area("Apne words jodna chaho to yahan edit karo ✏️", value=final, height=130, key=f"ed_{key}_{hash(final) % 10**6}")
        c1, c2 = st.columns(2)
        with c1:
            wa_button(edit)
        c2.download_button("⬇️ Text file", edit.encode("utf-8"), "message.txt")
        st.caption("Apne dil ke 1-2 words jodo, asli pyaar wahi se dikhta hai. 💖")

    with s2:
        st.write("Teen baatein likho, chitthi bann jayegi.")
        how = st.text_input("Hum kaise mile / kab laga ki tum special ho?")
        fav = st.text_input("Uski sabse pyaari baat kya hai?")
        prom = st.text_input("Tum usse kya promise karte ho?")
        if st.button("💌 Letter banao"):
            nm = ss.partner_name.strip() or "meri jaan"
            me = ss.my_name.strip() or "Tumhara apna"
            parts = [f"Dear {nm},", ""]
            parts.append((f"Yaad hai, {how.strip()}? " if how.strip() else "") + "Us din se mere liye sab kuch badal gaya.")
            parts.append("")
            parts.append((f"Mujhe tumhari sabse pyaari baat ye lagti hai: {fav.strip()}. " if fav.strip() else "") + "Tum mere din ko behtar aur meri life ko khoobsurat banate ho.")
            parts.append("")
            parts.append((f"Mera promise hai: {prom.strip()}. " if prom.strip() else "") + fill("Main hamesha tumhare saath {rahunga|rahungi}, achhe aur mushkil dono waqt me."))
            parts += ["", fill("Hamesha {tumhara|tumhari},"), f"{me} ❤️"]
            ss.letter = "\n".join(parts)
        if ss.get("letter"):
            msg_card(ss.letter)
            wa_button(ss.letter)
            st.download_button("⬇️ Letter download", ss.letter.encode("utf-8"), "love_letter.txt")

    with s3:
        if st.button("🎶 Naya shayari") or "shayari" not in ss:
            ss.shayari = random.choice(SHAYARI)
        msg_card(ss.shayari)
        wa_button(ss.shayari)

    with s4:
        if ss.since and ss.since < today():
            days = (today() - ss.since).days
            c1, c2, c3 = st.columns(3)
            c1.metric("Saath me", f"{days} din")
            c2.metric("Lagbhag", f"{days // 30} mahine")
            d = min(ss.since.day, 28)
            nxt = date(today().year, ss.since.month, d)
            if nxt < today():
                nxt = date(today().year + 1, ss.since.month, d)
            c3.metric("Agli anniversary", f"{(nxt - today()).days} din baad")
            nxt_m = today().replace(day=d)
            if nxt_m < today():
                nxt_m = (today().replace(day=1) + timedelta(days=32)).replace(day=d)
            st.info(f"🎉 Agli monthly anniversary: {nxt_m.strftime('%d %B')} ({(nxt_m - today()).days} din baad). Chhota sa surprise plan karo!")
        else:
            st.info("👈 Sidebar me 'Kab se saath ho?' me purani date chuno.")

    with s5:
        c1, c2 = st.columns(2)
        with c1, st.container(border=True):
            st.markdown("**📅 Date idea**")
            if st.button("Idea do"):
                ss.date_idea = random.choice(DATE_IDEAS)
            st.success(ss.get("date_idea", "Button dabao 👆"))
        with c2, st.container(border=True):
            st.markdown("**🎲 Baat shuru karne ka sawal**")
            if st.button("Sawal do"):
                ss.question = random.choice(QUESTIONS)
            st.info(fill(ss["question"]) if "question" in ss else "Button dabao 👆")

# ----------------------------------------------------------------------------
# Baat-cheet tips
# ----------------------------------------------------------------------------
if cur == "talk":
    st.subheader("🗣️ GF/BF se achhe aur romantic tareeke se baat kaise karein")
    tips = [
        ("👂 Dhyaan se suno", "Phone side me rakho, aankhon me dekho, beech me mat toko. Aakhir me bolo: *\"Matlab tumhe aisa laga ki... sahi?\"*"),
        ("🌼 Chhoti baatein roz", "Din me ek baar sach me poochho: *\"Aaj sabse achhi cheez kya hui?\"* Ye lambe messages se zyada kaam karta hai."),
        ("🌹 Tareef specific rakho", "\"Tum sundar ho\" ke bajay: *\"Aaj tumhari hansi ne meri meeting ki tension bhula di.\"* Specific baat dil tak jaati hai."),
        ("🙋 'Tum' ke bajay 'main' se baat karo", "❌ *\"Tum hamesha late aati ho!\"*\n\n✅ *\"Jab intezaar karna padta hai to mujhe thoda anxious lagta hai.\"*"),
        ("🕊️ Jhagde me", "- Gussa chadha ho to 20 minute ka break lo, phir baat karo.\n- Jeetne ke liye nahi, samajhne ke liye baat karo.\n- Sorry bolo, aur uske baad \"lekin...\" mat lagao."),
        ("🎁 Surprise chhote rakho", "Uski pasand ki chocolate, ek handwritten note, ya achanak \"Tujhe yaad kiya\" wala call."),
        ("🤍 Sach bolo, narmi se", "Jo dil me ho wo bolo, par tareeka pyaar bhara rakho. Jhoot aur chhupana rishta kamzor karte hain."),
        ("🚧 Boundaries ka respect", "Dono ka personal space aur \"na\" bolne ka haq zaroori hai. Pressure se nahi, bharose se rishta mazboot hota hai."),
    ]
    for title, body in tips:
        with st.expander(title):
            st.markdown(body)
    st.caption("Ye general tips hain. Har rishta alag hota hai, apni jodi ke hisaab se badlo. 💖")

# ----------------------------------------------------------------------------
# Admin panel (sirf admin ko dikhta hai)
# ----------------------------------------------------------------------------
if cur == "admin" and is_admin():
    st.subheader("🛡️ Admin panel")
    t_new, t_all = st.tabs(["➕ Naya account banao", "👥 Saare accounts"])
    with t_new:
        with st.form("admin_new", clear_on_submit=True):
            a_nm = st.text_input("Naam (optional)", placeholder="Rahul")
            a_u = st.text_input("Username", placeholder="a-z, 0-9, _ (3 se 20)")
            a_p1 = st.text_input("Password (6+ akshar)", type="password")
            a_p2 = st.text_input("Password dobara", type="password")
            a_go = st.form_submit_button("Account banao", type="primary", width="stretch")
        if a_go:
            ok_a, res_a = signup(a_u, a_p1, a_p2, a_nm)
            if ok_a:
                st.success(f"Account ban gaya: @{res_a}. Ye username aur password us vyakti ko de do.")
            else:
                st.error(res_a)
    with t_all:
        all_users = load_users()
        st.dataframe(
            pd.DataFrame([{"Username": k, "Naam": v.get("name", ""), "Banaya": v.get("created", "")} for k, v in all_users.items()]),
            width="stretch", hide_index=True,
        )
        others = [k for k in all_users if k != ADMIN_USER]
        if not others:
            st.info("Abhi koi aur account nahi hai.")
        else:
            pick_u = st.selectbox("Account chuno", others)
            with st.form("admin_reset", clear_on_submit=True):
                new_p = st.text_input("Naya password (6+ akshar)", type="password")
                reset_go = st.form_submit_button("🔑 Password reset karo", width="stretch")
            if reset_go:
                if len(new_p) < 6:
                    st.error("Password kam se kam 6 akshar ka rakho.")
                else:
                    all_users[pick_u].update(hash_pw(new_p))
                    all_users[pick_u].update({"fails": 0, "locked_until": 0})
                    save_users(all_users)
                    st.success(f"@{pick_u} ka password badal gaya.")
            sure = st.checkbox(f"Pakka @{pick_u} ka account aur uska saara data delete karna hai?")
            if st.button("🗑️ Account delete karo", disabled=not sure):
                all_users.pop(pick_u, None)
                save_users(all_users)
                try:
                    user_file(pick_u).unlink(missing_ok=True)
                except OSError:
                    pass
                st.success(f"@{pick_u} delete ho gaya.")
                st.rerun()

# Auto-save (sabse ant me)
autosave()
