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


# Login ka animation: ladka-ladki khud daudkar aate hain, gale milte hain, kiss karte hain (images base64 me)
BOY_IMG = "data:image/webp;base64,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"
GIRL_IMG = "data:image/webp;base64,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"

LOGIN_SCENE = """<style>
html, body {margin: 0; background: transparent; overflow: hidden;}
.wrap {width: 440px; max-width: calc(100% - 20px); margin: 6px auto 12px; container-type: inline-size;}
.scene {--p: calc(100cqw / 440); position: relative; width: 100%; aspect-ratio: 440 / 260; border-radius: 22px; overflow: hidden;
         border: 3px solid #fff; box-shadow: 0 3px 8px rgba(255,95,143,.30), 0 0 0 2px rgba(255,95,143,.35); background: #bfe6ff;}
.bg {position: absolute; inset: 0; width: 100%; height: 100%;}
.cl1 {animation: drift 26s linear infinite;} .cl2 {animation: drift 34s linear infinite reverse;}
.who {position: absolute; bottom: calc(22 * var(--p)); opacity: 0;}
.who img {display: block; width: 100%; height: auto; filter: drop-shadow(0 calc(4 * var(--p)) calc(5 * var(--p)) rgba(60,40,20,.35)); transform-origin: 50% 100%;}
.bw {left: calc(111.5 * var(--p)); width: calc(104.5 * var(--p)); animation: boy 12s infinite backwards;}
.gw {left: calc(224.0 * var(--p)); width: calc(104.5 * var(--p)); animation: girl 12s infinite backwards;}
.bw img {animation: bob 12s infinite backwards;}
.gw img {animation: bob 12s infinite backwards; animation-delay: -.25s;}
.shadow {position: absolute; bottom: calc(17 * var(--p)); height: calc(10 * var(--p)); border-radius: 50%; background: rgba(60,90,30,.28); filter: blur(calc(2 * var(--p))); opacity: 0;}
.sb {left: calc(119.5 * var(--p)); width: calc(88.5 * var(--p)); animation: shad 12s infinite backwards;}
.sg {left: calc(232.0 * var(--p)); width: calc(88.5 * var(--p)); animation: shad 12s infinite backwards;}
.kiss {position: absolute; left: calc(209 * var(--p)); top: calc(98 * var(--p)); font-size: calc(22 * var(--p)); line-height: 1; opacity: 0; animation: kiss 12s infinite backwards;}
.heart {position: absolute; left: calc(208 * var(--p)); top: calc(20 * var(--p)); width: calc(24 * var(--p)); height: calc(24 * var(--p)); background: #ff3d7f; opacity: 0;
         transform: rotate(-45deg) scale(0); animation: heart 12s infinite backwards; box-shadow: 0 0 calc(18 * var(--p)) rgba(255,61,127,.55);}
.heart::before, .heart::after {content: ""; position: absolute; width: calc(24 * var(--p)); height: calc(24 * var(--p)); background: #ff3d7f; border-radius: 50%;}
.heart::before {top: calc(-12 * var(--p)); left: 0;} .heart::after {left: calc(12 * var(--p)); top: 0;}
.fx {position: absolute; top: calc(88 * var(--p)); font-size: calc(18 * var(--p)); line-height: 1; opacity: 0; animation: rise 12s infinite backwards;}
.x1 {left: calc(170 * var(--p)); animation-delay: 5.6s;} .x2 {left: calc(205 * var(--p)); animation-delay: 6.1s;} .x3 {left: calc(245 * var(--p)); animation-delay: 6.6s;}
.x4 {left: calc(280 * var(--p)); animation-delay: 5.9s;} .x5 {left: calc(190 * var(--p)); animation-delay: 7.0s;} .x6 {left: calc(262 * var(--p)); animation-delay: 7.4s;}
.sp {position: absolute; font-size: calc(16 * var(--p)); line-height: 1; opacity: 0; animation: twinkle 12s infinite backwards;}
.p1 {left: calc(150 * var(--p)); top: calc(60 * var(--p)); animation-delay: 5.5s;} .p2 {left: calc(292 * var(--p)); top: calc(70 * var(--p)); animation-delay: 6s;} .p3 {left: calc(250 * var(--p)); top: calc(38 * var(--p)); animation-delay: 6.4s;}
@keyframes boy {
  0% {opacity: 0; transform: translateX(calc(-215 * var(--p))) rotate(6deg);}
  2% {opacity: 1; animation-timing-function: cubic-bezier(.35,.25,.55,1);}
  34% {opacity: 1; transform: translateX(calc(0 * var(--p))) rotate(6deg);}
  38%, 42% {transform: translateX(calc(0 * var(--p))) rotate(0deg);}
  48%, 70% {transform: translateX(calc(5 * var(--p))) rotate(15deg);}
  76%, 92% {opacity: 1; transform: translateX(calc(0 * var(--p))) rotate(0deg);}
  96%, 100% {opacity: 0; transform: translateX(calc(0 * var(--p))) rotate(0deg);}
}
@keyframes girl {
  0% {opacity: 0; transform: translateX(calc(215 * var(--p))) rotate(-6deg);}
  2% {opacity: 1; animation-timing-function: cubic-bezier(.35,.25,.55,1);}
  34% {opacity: 1; transform: translateX(calc(0 * var(--p))) rotate(-6deg);}
  38%, 42% {transform: translateX(calc(0 * var(--p))) rotate(0deg);}
  48%, 70% {transform: translateX(calc(-5 * var(--p))) rotate(-15deg);}
  76%, 92% {opacity: 1; transform: translateX(calc(0 * var(--p))) rotate(0deg);}
  96%, 100% {opacity: 0; transform: translateX(calc(0 * var(--p))) rotate(0deg);}
}
@keyframes bob {
  0% {transform: translateY(calc(0 * var(--p)));}
  1.1% {transform: translateY(calc(-11 * var(--p)));}
  2.2% {transform: translateY(calc(0 * var(--p)));}
  3.3% {transform: translateY(calc(-11 * var(--p)));}
  4.4% {transform: translateY(calc(0 * var(--p)));}
  5.5% {transform: translateY(calc(-11 * var(--p)));}
  6.6% {transform: translateY(calc(0 * var(--p)));}
  7.7% {transform: translateY(calc(-11 * var(--p)));}
  8.8% {transform: translateY(calc(0 * var(--p)));}
  9.9% {transform: translateY(calc(-11 * var(--p)));}
  11% {transform: translateY(calc(0 * var(--p)));}
  12.1% {transform: translateY(calc(-11 * var(--p)));}
  13.2% {transform: translateY(calc(0 * var(--p)));}
  14.3% {transform: translateY(calc(-11 * var(--p)));}
  15.4% {transform: translateY(calc(0 * var(--p)));}
  16.5% {transform: translateY(calc(-11 * var(--p)));}
  17.6% {transform: translateY(calc(0 * var(--p)));}
  18.7% {transform: translateY(calc(-11 * var(--p)));}
  19.8% {transform: translateY(calc(0 * var(--p)));}
  20.9% {transform: translateY(calc(-11 * var(--p)));}
  22% {transform: translateY(calc(0 * var(--p)));}
  23.1% {transform: translateY(calc(-11 * var(--p)));}
  24.2% {transform: translateY(calc(0 * var(--p)));}
  25.3% {transform: translateY(calc(-11 * var(--p)));}
  26.4% {transform: translateY(calc(0 * var(--p)));}
  27.5% {transform: translateY(calc(-11 * var(--p)));}
  28.6% {transform: translateY(calc(0 * var(--p)));}
  29.7% {transform: translateY(calc(-11 * var(--p)));}
  30.8% {transform: translateY(calc(0 * var(--p)));}
  31.9% {transform: translateY(calc(-11 * var(--p)));}
  34% {transform: translateY(calc(0 * var(--p)));}
  38% {transform: translateY(calc(0 * var(--p)));}
  48% {transform: translateY(calc(-2 * var(--p)));}
  56% {transform: translateY(calc(0 * var(--p)));}
  64% {transform: translateY(calc(-2 * var(--p)));}
  72% {transform: translateY(calc(0 * var(--p)));}
  76% {transform: translateY(calc(0 * var(--p)));}
  79% {transform: translateY(calc(-16 * var(--p)));}
  82% {transform: translateY(calc(0 * var(--p)));}
  85% {transform: translateY(calc(-16 * var(--p)));}
  88% {transform: translateY(calc(0 * var(--p)));}
  91% {transform: translateY(calc(-10 * var(--p)));}
  93% {transform: translateY(calc(0 * var(--p)));}
  100% {transform: translateY(calc(0 * var(--p)));}
}
@keyframes shad {0% {opacity: 0;} 6% {opacity: 1;} 92% {opacity: 1;} 96%, 100% {opacity: 0;}}
@keyframes kiss {0%, 46% {opacity: 0; transform: scale(.3);} 52% {opacity: 1; transform: scale(1.35);} 58%, 70% {opacity: 1; transform: scale(1);} 74%, 100% {opacity: 0;}}
@keyframes heart {
  0%, 46% {transform: rotate(-45deg) scale(0); opacity: 0; top: calc(50 * var(--p));}
  54% {transform: rotate(-45deg) scale(1.15); opacity: 1; top: calc(20 * var(--p));}
  60% {transform: rotate(-45deg) scale(1); opacity: 1;}
  64% {transform: rotate(-45deg) scale(1.15);} 68% {transform: rotate(-45deg) scale(1);}
  72% {transform: rotate(-45deg) scale(1.1); opacity: 1; top: calc(20 * var(--p));}
  80%, 100% {transform: rotate(-45deg) scale(1.1); opacity: 0; top: calc(-20 * var(--p));}}
@keyframes rise {0% {opacity: 0; transform: translateY(0) scale(.6);} 6% {opacity: 1;} 25%, 100% {opacity: 0; transform: translateY(calc(-70 * var(--p))) scale(1.2);}}
@keyframes twinkle {0%, 100% {opacity: 0; transform: scale(.2) rotate(0);} 4% {opacity: 1; transform: scale(1.2) rotate(30deg);} 9% {opacity: 0; transform: scale(.4) rotate(60deg);}}
@keyframes drift {from {transform: translateX(-40px);} to {transform: translateX(40px);}}
@media (prefers-reduced-motion: reduce) {
  .bw, .gw, .bw img, .gw img, .kiss, .heart, .fx, .sp, .shadow, .cl1, .cl2 {animation: none;}
  .who, .shadow {opacity: 1;}
  .bw {transform: translateX(calc(5 * var(--p))) rotate(15deg);} .gw {transform: translateX(calc(-5 * var(--p))) rotate(-15deg);}
  .kiss {opacity: 1;} .heart {opacity: 1; transform: rotate(-45deg) scale(1);} .fx, .sp {display: none;}}
</style>
<div class="wrap"><div class="scene">
<svg class="bg" viewBox="0 0 440 260" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd3ff"/><stop offset="1" stop-color="#eaf8ff"/></linearGradient>
<linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fdc7c"/><stop offset="1" stop-color="#5fc25a"/></linearGradient></defs>
<rect width="440" height="260" fill="url(#sky)"/>
<g class="cl1" fill="#fff" opacity=".95"><ellipse cx="80" cy="46" rx="30" ry="11"/><ellipse cx="100" cy="40" rx="22" ry="12"/><ellipse cx="62" cy="42" rx="18" ry="9"/></g>
<g class="cl2" fill="#fff" opacity=".9"><ellipse cx="350" cy="60" rx="32" ry="11"/><ellipse cx="372" cy="53" rx="20" ry="11"/><ellipse cx="330" cy="56" rx="18" ry="8"/></g>
<path d="M0 160 Q70 128 150 150 T300 146 T440 150 V260 H0Z" fill="#b6ebb0"/>
<path d="M0 172 Q90 148 190 166 T440 160 V260 H0Z" fill="#9fe39a"/>
<ellipse cx="60" cy="150" rx="22" ry="20" fill="#7cd486"/><ellipse cx="395" cy="148" rx="24" ry="22" fill="#7cd486"/>
<rect y="178" width="440" height="82" fill="url(#gr)"/>
<path d="M120 260 Q205 196 220 190 Q235 196 330 260Z" fill="#f4dfa6"/>
<rect x="33.0" y="118.0" width="10.0" height="70.0" rx="3" fill="#8a5a36"/><circle cx="38" cy="96.0" r="34.0" fill="#5cbf68"/><circle cx="14.0" cy="114.0" r="24.0" fill="#6fcf78"/><circle cx="62.0" cy="112.0" r="25.0" fill="#68c872"/><circle cx="24.0" cy="88.0" r="3.2" fill="#ffb3c9"/><circle cx="48.0" cy="80.0" r="3.2" fill="#ffb3c9"/><circle cx="64.0" cy="106.0" r="3.2" fill="#ffb3c9"/><circle cx="8.0" cy="112.0" r="3.2" fill="#ffb3c9"/><circle cx="38.0" cy="104.0" r="3.2" fill="#ffb3c9"/><circle cx="32.0" cy="64.0" r="3.2" fill="#ffb3c9"/><rect x="402.75" y="112.5" width="10.5" height="73.5" rx="3" fill="#8a5a36"/><circle cx="408" cy="89.39999999999999" r="35.7" fill="#5cbf68"/><circle cx="382.8" cy="108.3" r="25.200000000000003" fill="#6fcf78"/><circle cx="433.2" cy="106.2" r="26.25" fill="#68c872"/><circle cx="393.3" cy="81.0" r="3.3600000000000003" fill="#ffb3c9"/><circle cx="418.5" cy="72.6" r="3.3600000000000003" fill="#ffb3c9"/><circle cx="435.3" cy="99.89999999999999" r="3.3600000000000003" fill="#ffb3c9"/><circle cx="376.5" cy="106.2" r="3.3600000000000003" fill="#ffb3c9"/><circle cx="408.0" cy="97.8" r="3.3600000000000003" fill="#ffb3c9"/><circle cx="401.7" cy="55.79999999999998" r="3.3600000000000003" fill="#ffb3c9"/>
<g transform="translate(300 176)"><rect x="0" y="0" width="34" height="5" rx="2" fill="#a56b3f"/><rect x="2" y="5" width="3" height="10" fill="#7a4a2a"/><rect x="29" y="5" width="3" height="10" fill="#7a4a2a"/><rect x="0" y="-12" width="34" height="3.5" rx="2" fill="#a56b3f"/></g>
<circle cx="22" cy="232.5" r="2.6" fill="#ff7aa8"/><circle cx="25.5" cy="236" r="2.6" fill="#ff7aa8"/><circle cx="22" cy="239.5" r="2.6" fill="#ff7aa8"/><circle cx="18.5" cy="236" r="2.6" fill="#ff7aa8"/><circle cx="22" cy="236" r="2" fill="#ffe27a"/><circle cx="48" cy="244.5" r="2.6" fill="#ffffff"/><circle cx="51.5" cy="248" r="2.6" fill="#ffffff"/><circle cx="48" cy="251.5" r="2.6" fill="#ffffff"/><circle cx="44.5" cy="248" r="2.6" fill="#ffffff"/><circle cx="48" cy="248" r="2" fill="#ffe27a"/><circle cx="78" cy="236.5" r="2.6" fill="#ffb347"/><circle cx="81.5" cy="240" r="2.6" fill="#ffb347"/><circle cx="78" cy="243.5" r="2.6" fill="#ffb347"/><circle cx="74.5" cy="240" r="2.6" fill="#ffb347"/><circle cx="78" cy="240" r="2" fill="#ffe27a"/><circle cx="398" cy="234.5" r="2.6" fill="#ff7aa8"/><circle cx="401.5" cy="238" r="2.6" fill="#ff7aa8"/><circle cx="398" cy="241.5" r="2.6" fill="#ff7aa8"/><circle cx="394.5" cy="238" r="2.6" fill="#ff7aa8"/><circle cx="398" cy="238" r="2" fill="#ffe27a"/><circle cx="372" cy="246.5" r="2.6" fill="#ffffff"/><circle cx="375.5" cy="250" r="2.6" fill="#ffffff"/><circle cx="372" cy="253.5" r="2.6" fill="#ffffff"/><circle cx="368.5" cy="250" r="2.6" fill="#ffffff"/><circle cx="372" cy="250" r="2" fill="#ffe27a"/><circle cx="346" cy="238.5" r="2.6" fill="#c58bff"/><circle cx="349.5" cy="242" r="2.6" fill="#c58bff"/><circle cx="346" cy="245.5" r="2.6" fill="#c58bff"/><circle cx="342.5" cy="242" r="2.6" fill="#c58bff"/><circle cx="346" cy="242" r="2" fill="#ffe27a"/><circle cx="100" cy="248.5" r="2.6" fill="#ffffff"/><circle cx="103.5" cy="252" r="2.6" fill="#ffffff"/><circle cx="100" cy="255.5" r="2.6" fill="#ffffff"/><circle cx="96.5" cy="252" r="2.6" fill="#ffffff"/><circle cx="100" cy="252" r="2" fill="#ffe27a"/><circle cx="425" cy="246.5" r="2.6" fill="#ffb347"/><circle cx="428.5" cy="250" r="2.6" fill="#ffb347"/><circle cx="425" cy="253.5" r="2.6" fill="#ffb347"/><circle cx="421.5" cy="250" r="2.6" fill="#ffb347"/><circle cx="425" cy="250" r="2" fill="#ffe27a"/>
</svg>
<div class="shadow sb"></div><div class="shadow sg"></div>
<div class="who bw"><img src="@@BOY@@" alt=""></div>
<div class="who gw"><img src="@@GIRL@@" alt=""></div>
<div class="kiss">💋</div><div class="heart"></div>
<i class="fx x1">💖</i><i class="fx x2">💗</i><i class="fx x3">💕</i><i class="fx x4">💖</i><i class="fx x5">💗</i><i class="fx x6">💕</i>
<i class="sp p1">✨</i><i class="sp p2">✨</i><i class="sp p3">✨</i>
</div></div>""".replace("@@BOY@@", BOY_IMG).replace("@@GIRL@@", GIRL_IMG)


def render_login():
    ensure_admin()
    st.markdown(
        "<style>section[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'], "
        "[data-testid='collapsedControl'] {display: none;}</style>"
        + '<div class="login-hero"><h1>Meri Daily App</h1>'
        "<p>Kaam, kharcha, aadatein aur pyaar, sab ek jagah.</p></div>",
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([0.8, 2, 0.8])
    with mid:
        if hasattr(st, "iframe"):
            st.iframe(LOGIN_SCENE.strip(), height="content")
        else:  # purana Streamlit
            components.html(LOGIN_SCENE, height=300)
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
