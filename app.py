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
# Login scene ke couple ke frames (transparent WebP): run, milna, kiss, haath pakadna
CP_BOY = "data:image/webp;base64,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"
CP_GIRL = "data:image/webp;base64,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"
CP_MEET = "data:image/webp;base64,UklGRoTWAABXRUJQVlA4WAoAAAAQAAAA9wIA1gEAQUxQSAlNAAAR/6WgbRtmHX/UfRuEiFDbtg0zOpV3DBaWOOd7hXEmYk4AqR/wiTkBnrrkgzyFT1tyAP/btv1S0v/fdc6sYWAE+aYoiqIoSmEoimJ+KcuizC+YZfl4WJZlUZZmmfawSArTTNIyUQxDURJBUXBkYIY1c15/3Awws9asxcj7yzOi/xMg/+f///P///n//66IeAEAwfiJMMFpaIAk9BiGYXhkggAgE8Z0MgAiIr78oqKiuZve3rv37c2lRYkL/BKfXViUON8QAZAA079E4Cutrt567Ifvv/+pe3h4ePh26/cJf/h2+4rq6uqaPd99n/CHIy9WzvRCRASQad4Q5BSv3fN9543eCElqQo5r9v9z48aNrodRJg7/e/lQQ4VfBPMqAhBM55JA1b5TncExVdW4yeq4HFeVoftn36zINl5u+e/ygEzXhiBQ9Z9Lg1GqkppkxusEqaqxgXN7t50cHvr99ULvdK1A1X8uDsaUpFqYpJrBwRA1duvwcz5Mx/It/8+lIaqdOXJ2lQ/TrjyFG84OxZS0BxmnDP+yyofpVUD5pzfCansy/Mtz3mlV8Cw8OkSl7VQZ+qxgmpQxK1cEnvKvHpOaFtn1emBalFG5pUTgLT86RGqajLZVYhqUp+rE3hx4yo8OkZo2B/cFBNOeZh4aeC/LW350iNS0yVhbFaY7wbOqPbQ/q+DQIKlpRAffnSHiL/JNY5L8j5+Mflyy4To1vcZ+WyQy96Xi6UuQxRcZ7fjuSjjNUK9XiSzYX4lpTFXXlIxR0yy199UsqWjeZUxbEn/jfVWlpt+xY/nGtu73s6Yv5ex9pGmZse8K8r4MTluCCKo7lOnpZEHVpdB7/mlK4vH7q9rTFH9v+HQo9N9pSt7C+v0ffN2vaXqkfzDatcGLaUjIX3u4MxSOMF2paqy1VKYhoeidzhA1nZND7+dNQ0Lxvp4xM5beon9Ue2T6ceC1tp+OHP1zLI3R7HglgGlI/prNC3ML9g0r01bs71cCkOnIAFD6TThtUUMf5EKmJ8NT+skANV1Tg7sNma40++MBprPw0TlIU4BTIP6plLG5m9Q0zv4PSpCenBGAJATw1Mm3ojWsaZ3au82XluD3I+1BRMTIzsnJyYKI4OkSFjePML2pmq1VRvpBoOqdfUu8SGcQQVZJ2aJXD33yySd7ls8vDcTh6VF244CmPR0+UixIMyh889Lg0Pfr8xNABGlIPMW123+4cOluOBKJPLx8oXXfhlVFHhE8JcLis6amf/7zvFfSKwr39lB19Mo6AxCB35+GvMXPH+kcGNMJxgZ7Ow/Xl86AQAAB8HQna9cDdcKRI8VIL8bL3aSqjpyqgKB09c6dq+civaBg/ZGuUVUlx6Gq6mhn63+rcn0+nwEREeCpDST/yzE6ATtXAWml9LuIxnPoQOms5Ue7Bx7c+rLck0aA2fu7RqikTpikkoMXP9q3b9+emtmzirNFBAI8lcFzf8WcINx1ZlOWpFFITZcyTqM3fz79e1BVdejoQqSRWe/3UanJpGosHAqFHre3nD61Z1VVgeERETyNeaFfnaB32/LqQHqp7R5HSVKppA7sMJAuMPtAH6kpJhkduNXetOelebkeEeApi/gbHzkA9XYtspBeqv6M6bikxlND+3ySJjH7/T5SU8h4JVWVo096Wj+tXxzwyNNVSGmLqemfenu1pNu8Q6PjjZtWCv7bR6o1qarKUPdv+7eU+UTwNKX8D6VDIL3AeL2fnITqgx0G0oO3toNUy5KkavTJ3eaG+VnA9BdUnJ8UY2crIOkQMuOjYbU6VdXsbW6syxPB05L5raa6Mik4GtaJM9b9Ro6kQwClp6O0miqpOjZ4ffd8nzwtzdk9oHSArlXpRsS3uZsTYqy7MR9pACKCzbdpg8S819ww34enI1JxNpr+dOzUPEm/JcfDyvEY7W7Mh+0Agbdo/sIDT9QuVB3rbX6lAIKnH5AZTWOa7qmhff70A+OFLmpiKrsbZ0JsDoGR98zLX/124ZaptjZv7V/ml6ch/v3DDvBol4G0Iyh498F4oeuNM2EzAP7y7U2X+0eVam9qbPDcxgLPUw8Rz+rrynTHS1VIQ4Ly1giVylDn53V5gNjcKN955n44pkq7xUc6P10MPO2AzP+N6a+5WNKR+J9vj1Fjtz5fW+ARuyNvdfN9U1Wp6ZDk428We/AURF0aJO/AYKjr/LZCj9gdmLf/r1ElNW2SwW8qDDz1uODWRLBo/8drFwREYDN45jUNUNPt4x+2FOIpR8mpMXVr4skJeEQgNgdKmx4y/Wike28hnmaIZG27r3Rr8RC7A6VNA6SmYf67J++pBrD+bvr7tRzpChDbA/OaBkhNS7xc7cFTjeW/xzTNad9rRrpKhyhtekhN0wweX+zB0wuR3EPhtBd6x+daUNo0wLSlfPzNYs/TDP+BUeWULXvPA2oaZ/DrhXh6gay9Q5reXY1vZZupaU0fNGbj6QWq/yLT3JO3XcvckyNMa6rmpXp/Jg7xFpA5Z9Le3+s87gQz3uihpnlGLtR4MnAWhRR+NarpjS0l4k48q9vN9KfDH83MvGUVFBcXBZAyEWNLrzK9NRe7lIKmkKY9VV5d5cmwIXvD8ebmH/aWAKmCrL7jbgAgPXnWXKc64ZNDMwUWATJCyN58eYwx9n9QYoE6NwNJjPQDKWgKqSPyWn2WWBISj4wPcjZfNhnff6AEKVuT5nT0iwIbCQqWVlVVzvKkIazuIJ0h/PNiwArekmVVC7Il42usv2xSVZXsf78gReJZ35PWqD2bDbEmEk/MU1DXdPn69favNswE0oz4dg2qQ2jP85CUAwWbv7l6/czuimxkZgDEASXHI9SE5JVlKcK8L55oOqf+s0JgDUkgE4XxTNP1EFV19EbjzLQz97uwOmXwUL4gRUDB2zfDqubA2Z3FyMjEAwLPhm6Oo9r7alZqst+8zzR3sxZiSd+CzVu3bt28wDcejOqWEFVJVXY35iPNVF9Xx+TVVR5JVeHeHqpSNXr33fwMjKdgwcKyAohI9t7HOoHIsXxB8oCKc1FN84P7AoKUAQUNp+8ODAzcbdlW5ktkPHs6RFLjGbv5Spb1kAJIzp4B59Dhj/OREkj29jsxqqqSvLbKk2lB3trDbZfamtYU+FHWaur45A/FqanvUaa52PfFVsjf021qvHnvdH0AIuJZfnqEOkGzuQyWG9fwIRnFJ6MOwvYVQEqwqDVGHffJoZmCBBBkRJDfeD1EZej60T3LN3TphDpWe1Igxtb+dEc2W6HgzdsxJtaxv/aWAMj7MKgTIXs2AxbzFwcEQN6W12dhcqi9SjoGtf9VQ1Lq33Wf45FXawEBJB6ZkNyd3TFVqnLs0eUrwxPSwV1G8iDF34Q1zZOnZ6cMxuYuUsePdb85F/6X/o7pRKnB/TPE2jmbj+9Z7JO87f/ced03OWPXkDqHavhESSogC1pNHZ86tMuAwJixvL4634fMh6f6coyakDpJsmONJxXzf9O0px11nlRJyTdhnYiad/aWVp81dZKx8wsFFoJR/1f4Ycvasl1dUfN0GSbXGHQUvb3FSEnVdZ1QsNGAf8Hrhy7ebT+8qwzIbEByDzzWZDP2fbGkiGkvuMeXsmc7qBOPdp1pe6STpLYvsdi2PtXwtXM9MUYvVgEOFz4UEKTib+V4qqEv61Zvb+kLx5ThgS8XeJDZwHOXyeT9rzA1FxwgdCAgKfbv7NfJksrJ/VVhKcGS30lVKjX8aZ5M2v/uE0dh9GyFJH9ysUe3bz8wVZWqHPxyoSez4dncnTyNfZea2d9FNO1Hf12ClEAKT5iTUuqkqVesBSk6FlbGsW+bgUlAFraa6qTU3k2AZRJT48nBD2YKMhko+zmWvEfvBlIg4nvtvjLd6cBbgRQVHE9CMtm2yFIiRs2ZMFVVg4dLIZN65hodZqDBsBKp45PtKz0ZDcn7JKRJpv5TA0khUH83/THaPFuQAhH/6/eUqaI++WimWBu+lb+MKhn76znI5IuPjCodRDX89WxBCq5r8qnBPb5MhoixtpNJUrYvE6RkWVtU0x7PlaVIqm9Y4d4Wj8UEvppfRjV6Y9uMZBi7gw6jf5SnYt4PY6kI7ctwSOHhkDIZ1JEviyW1Mw6FlWlO2b3FSAlkye8xTVn0bAVgMYFv5Y/3rm/Lg0weRqPDUDtqIMn37X6sTMG7GQ541l6NJYed9R6kBMarvZruqaH9WZLa3A+GlSnS8KczxHIiRnnDi3mSTOdRffzfnOTB88ZQKu5sMTIbIrkNnSaToNH/zZYUYX5zJN2phj/LSw08W+8xVby9xRA7IssPd0DzSK4geS/1Mnnhk3OQ6cCMhr9jyRj6TyBFIlkNvemPf1UDKUF5SzRV4RNzJJ3C2DnoNNGfFyJ5WNgaS5p5aa1PMp3AjIa/glROInrpGUiqUfbDWLqj9q5PjYi/oSuaEvLOi0Z6wcordBjt3eJJnuR+OqLJJQf2ZCPjIYIZNZ/3RXXC1OB7uZL6rIYepr279alC/vuPlal4+NFspBcp+i7mNI8akidibOhWJoMMfr0QkhHFnMazA1GlcrzeF4HUofiDQedD1blwKsyzFZA0U3DScQYbfZLC8gsxnTzJx18v9kqGBNkVu889MKnKODVbFkIsiGUXTDqciL/utwiTN9CYLekm9+CwOuxYc6kgeXnvPVZOSjn49WIPMiTx2RWNX115GFYlqfe2+cUSOS+2m6TDSVbd+TCTxNEfFyPNiHjqupTOolcrUwBU/8GJkeTjP94r90AypxD482u2HW/vN6OxcEsZLCGS82K7qU4H35rfwkxS+xoj7UCWX1NnpV5dmgKR3Pcf68RjZveB6lxIxhXe2ct3fvX1zz/VZ4lFkfPinyEq6WQivrrzETIJHHh/pqShuf+LOM31aqQC1X/GEpFUBv/4+vUCSOYVEBF/Xl7ZEr9YRnJqP+kYjjkcsurOh3XyfNg0zyNp2GgcUjqJ6sO3cwTJk7z3g0pVqjL2+PJ71fl+EWRe4iEiArEy8ms/brkTcTSRrDXnnpCToNm6CEhD8Lz6wGmi3+SnBBvvKqlqPvmn+b1ncyGZXAAWE09u6UunHjsbsqoP3opNjLF/GvySlrC8jc7C6PGZqVn47RPGBm/9uHd9SQACZHLs6X3mT9LJRJC/858IJ8BY1/Y8SDqGzDxmOs3JopSId+knp5v/U1uW5ZEMPCDFJ8fU4WTmC989pDIBo13b85Cu8hyH7auQEvHMnFUcEAiAzJsA/obedKSxP6osIyLGgg+uhTWesa7teZD0DMk7MqbOooNveFOTGJI5R/w4IihrNtNR+NNcsbJn5tqWh1Elo13b82ADQGABkazX7ymdJfhutqQWACRTDkhCGFnjerP2hZTphhran2UpEaNiz/lBxrq250Fs6RErQirbnUXVPFMuSEmmHICICAKzSkpKKnftT7zv+bKD6Yg3N3lhLSBnyaHua2/kwQ5GYUXtXMMSFVcchtr57FMAiIjHv2DlqjX/Pf3TTz9dHBhJHOr6pcvU9MszpWIxgaCkvjZXIJaHv/bYhY7/vTTXY4Gl7Y7Ts9mQDD9EMGPuxn0/3+y+PUSSOlFqOg5+kGe5eECsi/g4T1ljW5iM/PtFKVIlvlfuOoxq+It8QWZPshau+aDl5rCpqpqAE01H/Os5j9gRYl14vV6ICGTmh/dNJam9W30pAkpPjVGdlTy3CJk9T179z7eCpCpJdcLgB3mS3nPX7di57ZkAgKz6a6TGR74vFaTG98q/6jz9O/wZPZR/0B5RpVKdkbxSA6QzY97OjsePH17aN8/rqfg5TE387ytGaqT0VESd1/y5XDL5gf8+IqkOav6vWNLa7M97o6rKgWPbXmsa0MTU0Q/8ktKsV/6lA2n/juwMXta6yzGqk8a6Xs+WdD5j220lSdWRwUdPouOohj9MCST/qzF1YrO1HMjYlZ2OqJNSgx/mI41Bnv0zSk1qqrCsLUYnYv+OLMnUZ227p84aPlftSWtY16PjkRyPOrTXj1R4tw2oI6l5ttpARg4y43DEWdi9OUvSOVB3ewITpravgKTStyfoUBpqedZAZq74hEkn4eBnsyS9Y2GLqUk1fygRJA8y92RYHZqhlmcNZOJQ10knodla4UlzkvVGH5NAHdjplxRCqjuVDqUMtTxrIAPnaXikThLrft0vSHNY0GImgzdWAilZ0eVcypGWakOQaRPva05CfXygAJL2/Vs6YpPTgYPFkkqnY+inDcUQZNSAuV+GnCRy/lmIA+buf6ycBPnbYrgXVYZvHlzoF0GyM1HAnIP3qc4Z+b3e7wio/DE0GR05UiBwMao60PJG1SzDK0lGxgmY89F9OgfDbfVZ4ozGM5//Y5ITGfu1xpCUugE1+zu+2rV10cxk5ogAmaa5Hz0g1TlubMqCQ4in4JVrpk6Q/TuykKrKSzF1/vDjvrPHk/jN3upSn2SSITPWfHmfVMfk46ZCSTkEaUIk8EJzrzkOzZ/LkSKR3IMhpeOpKqPJfHj9+1fnGZmkGQ1XQ1QHNU9XeJMFYBxJH5CssoafnzBBtOvVbEk1jMagCyCpTKbq2N3vXy01kCFCbkNnTJ001v2KT1LuLVpTPxvpId63/PCNUSo1eGAmUufZcJPON/EJkarm3VMrDWSGjE3Xo3SUR+8VIVnGrLL5MwGIv/ZwZ/fBOUgXEE9R/eEbIYZ/qYIFZE5zTN0jSU2YSEly9JeVvowQ5p2IqKOOna+EJNmoOd52/kApJGvthVHy/ofF6SLeU7ju8NnjtVmSesiMA0EXoaoMh8P9v5+N/60nHFVy9OzKrExQ/nv9dBKy84XsZBk1raPKgU+Xlm5oi5BkVx2QNiDiLZhbbIglUduldAscutd7qemDD7dXzC0tLZ274OWPf+19Qo62VgIZH8/Kq1RHCTYVSHIgc74bVVIfXTrbGVEqtXdDGrE0ZHmHaxi+9J9NG6py/X6fJDYCSzYfujaig/vyMj6Y+fETdVDyycmlXkkupOKyUhNSVdMRAMtcdwnU6+sCAAQQjCtA/prmh+HOl/wZHqCmnXSSJyeXepG0xX9qYmqiu8+nGQs/4x66Xqsp9xsQAJIYEDEq3u4YbZ4PZHTEeH1AnYN8cnKpF5K0WcdGE40bPb/UobK29bkE1fC/N3/et6umKFsESJAQga3XehqyMjqQkuNhdUqqPjm51AtJvndDFzmhh2/niBMDC06bVPdohoaunGx8tsQrE0Jg61+n5gkyOov+VIckNfrw5FIvJJUF+/onFDu/FM6Uta2PLoKqyuiD68dfLDFEkEgEgYaTyySj61l5XekMGhs4v2eRV1K84Kcxjhfr3h4QRzaqfxlTV0mSquHb375QYsgEpHD7c54MDiTwflAdkaMD599akg1JtX/DH6YyAf99Mx9OBCk+EqK7GD98+9sXS4xxRLzVL+VmdHKPmnQAhq41vbE0WyyI7I3nBxOFT84RZwo03KS6UlLDt799PjCeFFT4MztHnID8vX6mAbEk/JXv9VDJSFudTxwZz16KqlulMtK+u9w7DiBPP2LfFwkASwhQuLczxPCFtX7YwR+A3VByaEhdLNUc+N9yAwkyu5Dco47AtmWAWBXIr/v2/oW1WZDUAskwKnY1FtvNv72XbiY+9H2VF5kMCASWmHFoRB1AB3YY1hERz6JdtVliRWASqGwe+GejYS+U/2SqyyVDPyw3kMnw+nw+b+pEjPVdyrSnOnpsuR8WEhgeSXH+ijVrqvIMCCYUeGdQR78qFtjJv6NfVelqlAz9sNyLTAX8i9/Yt+/dlwqBVEEWX3aE2OCvz/thoZQDqy7eufPnoW2L/ILxIAvPRcmLFbATyltNdcEM/VBlZCiQ9/ov90OhUPfbBVb4g+qIY5ee9yON1N9VZfj+mV2L/BNZckXJvjeyxMb+Hf1U8/bVR3Q5DB0rsQIw9UL+jq6oqip79hYiZcVfjToDxy4970f6qPg5TFKjD840zocgUcUVpYY/zxPYBuU/m2T/npWtpKtRZfcrORYQEUy1jM03Ykx8uyErRSLeDV2kEyjHLj3vTxcivtrm/qiSat4/siJvvMtKxv6ohtgV2HBXabaWF5yMuR7zUo0HKcpaULW8xJhioeR4RMc1m8uQKin+KqzOyLFLdUbaEKNs9/VRkqpP/vqgOksEkJLjYaU+fj/PPt6t95V9O/1uSIc/ypeUwl/f+nfHiS1FmFIZL9zmOGTva/6UGev+GHMG5ehXswTpQiRv/TcDVFIZPP/CLK9AjG0DSo39We2xCaT4SIi8XCkuSJUXK1ICf/3FMdXwrR3+KRAEAEQgxd+EdYJm81xBiiR7Y3vMGZQ9ewvtB0AQL575+y+PqlJ17NaxjbO8gpp2Uhk8VgbYpPyiUi+VuyLqnS1GKoy6i2OkMnpmMTDlEYyDOWfI8aiXylMneU1hOoPG7mzzC2wmAEREACC3tvl+VJXK8K1jG2d5Co6NUan9O/y2uaQ0f5rnilTDn+cJkoZZx8JUVfLBrmyIAJjCGLPrXnjhhQ2L/JB5Zyd2o94rqcbc70x1SEZbl3jE1shasOGFtSU5OX6PiIhRvrsjQlVVhm8dqSw+MkZVNS/W+2EX6qM3s90RY2crkDSgvotxqmZrmUCmtDnrv+7q7++/27pzadkb3Trh0MGAIDXA2m7SIZRDh2fbCZKz5XTP/ZsnDx3aXzt/tg+Q3A3fP1GqkhpsPdwRU1VlpK3eb5++TYhT96P9Wz3J8zQ80kT6T63Hk186vzQPU5TAlithjY/2/9F2x5wQxw6nTLL3PFLHUO1+0W+rwhNjVDUjkSfXfzvZUF8Z8M9ouB8XHx2LaUJGWsvtUXIyrH2bgdwDQTc0tN0awW9f2Pzpr7+d219qYAoCb/0Vkwl18hz7PGWoOGeqg0bOr/DARvlHw0yoysj9uxcOHThweliT+eCdAhuI+LYNJPDUdindz+Ab1tBQ370QyfvH1/imIJJ9IKTUxOQkNNKUsuw3B9RBqcGDBfYR8dW39JmqJJWqGguPjppMSuyfjR5YD9jUq30vALLsqrpeC8WT5OiJUkxBFraY1KT3vuaT1KLibNRJVGPd27JtJFkLtrf0BqnxpCad+mRfttih8rdY8GA+MOfb8BSCVFWl3n4emGoA9T2aNOofFYLU5Lw5oHQURs9WAPYR8Zdvfv/C1X5qQjI5qmZrOQBYTCRn7yOeLxMYW26TU4bE1IGXpyJru5mCiwtTNb81qg7Lwc9L7AQR5C5c/lU4UQq76yDxQAJYBJUXon9WAlLybfhpiMi8782kqf6eKk9tJ+kwqne2ZNnIW1pVVbX8uW9S9/jDmXlLlpUYEAEgIrCEBHbcvLcjCzBevK3uZ5s3edjQzcnxn3VTEf/+YWWyRo4WpyhwIKjOGz67wmsbo+r49et//905wJTx2t6P/ug4vmNlHkTECHhFBEgd8htvHM4TSMmxJ3Q57FiDFMz53pwMef8/hTIF9da2RTS51P6thqQSmHMqSufR4Y9nwh6Q0m+H1aqRxyFqeLD949olS5Zsfn99RWmWWBH5O4/X+wVG1dmou1HzRLEkTSRw4IlOZuynhTIl9b/Sq0xO7I9ngZR4nr9FJ+K1VbaZf2qUiVMXT1U+udHe3n47ePPK6W0LAoYIUiSYue2DUoH4d/XS3Tzam5MKT22ncgJU3ju13j81QenRIJkMjXyeJymR7LcfqxPpky/nwRYiRs2P902qqpJkikhVJXV8s6/l4w3FXgiAVIjkP5svIpj9fh/dTPTCMkjyIYv+0HGpytDf75b6ZIrqWfz1Y03qyAG/pLas1VRH5v092TYRo3zX92e7QqMRjWdKJkhSVakaHe06uvXZPJ+IIBUCEQEw96RJ10J9tDcgKSn5LqJUJVUZ+vuzunyZunoWf9VrKidD3tpspAa1/6hDR9tqfDYRyZ5VuuG/7x3rvHv3wZham1Qduf/H529UFBkQAZAkxAuQ/XFY3UvswnIgBSK+l3pIVWXkfsdndQVewdRFPKUNbSNUckLKc/MFKYAE3g86FUdOzrWNiHiz/MUr6+u3/e9K0FKJY5H+i8deXrco25DkAiICX351/eYfTfeij94JSGpRejIUHu1pO3+yoaYAMtX11x7uDJFKMhE1eHBmikp+iDqVsueNGbALIIAA8M9a36m0GlWV4f6eXw68MC8PIoAASACBiEhgdknlrsPtd3uDdC/RtkqkSLLWfvjRh1sWzpvlgwimOuIpXHf40t1ITFXJBD3PQ1IJz/NdpFOpef3VgF1E4sSbvXjV9lvWi6eqmqPdZz9alQcRr89nQCAiHmNGZW3dO6dbLw6EqW6Wt7YFJOWGP9tviIhApsSewsUNhy/cD1FVlTR/WQykQvx7g+pcGr1QCfuIJ2/ei++d7b4XVpuSVOWTqx/Xzirb+s47jZVewYyS9W9/2Hb7zmCMVFXSxYSaCsSiAGRqDBHx5S7b2vTHlfaeiGn2N/ollZAFLWPq4Bz8uAR28S9a93Hr7ZCptqZSOXz19Nm7odDgjxurV+8//c+TkZiqKpXqZql/13msAECm1IDAU7C4YsmWz499tbcUKXq2U+lk/PdVA/bwbzjb/YQTt8W4pKrqaE9X9xBVVUl1veT5+QILTMEBiIgYuXl52ZDUejfccTTVSOuzhh2AqgumkhrPWCwWo9qXpJKkxpOkumHy/LzMRDwAST0k//CIOjtDzZWAHZ45/zisHA0Gg/d+OXny5Kkrw1TSHhMl1TVnNuIBIFXFP5AOp4P7ZthAJHvl7hOdVw+/uXv31vKCgoKilQfbg1RV2spNZz5SDzxzyelUox0vB2ADgVFSXVVoGIZH4pFX81H744iqMuHUp21hhsfY9Ugdj+bVlwKwA0REAAjiRTx5K/cc7+x5PDVS7dnqk4xu1r6Q8ymjF5+xg4gAMkn4SmrWHfiptbW19Xw/pzrhQwHBJDyeDApk/g8RdYNDH8+GLSYNgQhyS0pK5pQsP0NObRj9dSlk4p5F5cikrOxSugHee68IaSAekrjw+ymPDuzJmUT+nhe9mZRV3S6BNzd4gbQggoTFzVMd1ej5JcAEgJpz2zyZE8l69Z47UB1tXuYVIC3EQ/I+faKc4vDhoTkQxAGChcd63vAiUwIpOh5Rl8jhU9UFfkmj3mWnhpXkVEZ5/+OFfhGBiOQsPfLoyipkUEpaSZegOnzp+OtVRUgb8C77+k5EVTmFUQ60vLGiMs9rzF3x5rlB80ShZE48tddchNLs6/hwDtKFiLdky4nbQVOntmZ/16WDu/ac7ByIaviLvMyJZO0Nqpug8sHBEiBdiBhzNr7zS1eQUxlVZSgYjKhS/93qk8xp1v4RN6GqZO/rPhEB0oMIsheuPjbEKQ01nqr8c4k8zdGxM2sr5hoQQVoARFB+7PGURpWkKnX404JMSsm3Y+o6R/7569T22kKPiMB+8UDlrxFOaRKSHWs8yJgAtV2k61DVyKO/D6+bP0MEsJR/hic5IoFN3w8ppzzDnxZI5hRSf1fdCFUZunF2X9UMQwSWMcp37q/LSxKMxYc6QlROYciRlme8GRSRtT2uRJVUxgbbPm0o80lCAEgNjKpTDx53vJolSIaIp6Cu6XqISk5RyJGWakMyqf4dAy5FVakaC/f+uG3t8tysLEPikQIYVT+GVM0jeckSQcGapuvDpiqnJDryU7WBDAqk5AdTXSxVdez+v5cO7d+/bfHskkJDkgsIxHimOUTSPJY8iKCg7v1TPWOqVE4lSGr0YXO1AcmolP5KuphxGR4Z6b/w089fv1yVj8lBRGAUP386RKqaR5MnAhFPdunLJ9sHTKpyKsB4VdWxjrcqDMmoQkrPuSBqPMlw75VDNf5JiZFfXN34VVeYqqr9O/0pSGyULH/zWPswlaTrS8jhh3dObg5AMi3zfnVBqkpSSVUOX1jnnxhmVm4+0nx5KExVVY61lkNSDBH4C2oP/dETVrfP/o729vb2S4caNpYaknH1rOt0R+NSdayt1ouEcVnVH/7REyY1Icf+2OAXa6KgYsuJ20FTlXRv4a+eWbp06dLF+R5IBtb/XkjdNXXk8yKPByIiQFbd+SBVqUww9scGP6wBETHmbHz37IMo1cUdzpeEEGRcINkfhV2WKm8ffO31lyryAh7JWnshohNk6OIGv1gXIshevPtk++OwqpJMCeNdCDvWeCGAZGIh2Qfdl/LJo8H+s0c/WL1484UwOR57mlb5xdKASHZhze7jnQ+iVFWmUN3q8KcFAsnMQgKHXFjCmDl846/uiE40cqTYA8BKiWGUrNh16q+hEVOTz3AoFBoZo/vgbwszNoKl56N0XySp1EmHD8/zQUQEgJUAiGQXr9izv6W7J+l/H923b99/W8POR3Ji5J2XDcnUBt56qC5sfE4i9u/JhucK/H6IiACwSjxEYPgX1NYl/bliny8r+82g0slohiPUSYcPZgsyM1h63tQpZPjB1S8P/reutLTAI/EQwBoiACTV8DY63OgvHx7p6H0UVU4ocignU5Pz9oBOLTkWDv197uzhzXVr1yz0+yDWRvLdAHWoMVBYs+GtXweimSCg8nx0akGqqpKh3p6e2z+9/1ZNSaEhgGVS7CxkMka/LvMAOUv2/DaSARLPln7llCKeSmq8Ofr4yk/HNpd4JdnG7FzXklw+/HweIPA/1zIygYE9WZKZzT80PAVJSJKqqgzfPr65xEiOUf3FznyBK4kGh0wlyTgmVmrfDj9ExKhuGWEC8s9lyMx4aq9Rp7CMVw13H6/1JQEy99sn3Y0zrWQ4yIOPd//UH1VVJXV8qvnTAoEIjOqfRhMofy0VZGAg+YeGdQrLCYaPFwuSUNmu0e7GfACpQkIRzy6noN5albVw+0/3hoKmqhkcGhoaCoZVqTeq4wTGhi4mCH1WkJnBqqvk1IWMxWIxqmoKyGh3YwEktRARgccTKK86NKzOSL37og9Z5Vt3vNXc2Xn6rR07duzYdexWmHpng1cSFh8dVary7zqPZGSNHYM6dYneaD516tSp013BJ7eO1xoyeUjlNSXZfaB6BgQpkKzc3PIXGxr2/9bRG3UI1dEjBQKBN2veM8/Mz/J6vV5j1sazoxw5PFMQZ7wZjAs1FSAzM+dEWKeu4U/nFhUWFZY8v2fPptmGJKX8vKlKBv88UJ2XPGNW5Y4vjrT2PnoUjKlzkm01AYhAEiJefKt+GWVzcQJ4X+0jGWmr9UpG1thyR6ewYz++XBkwRDyG4ZEkBxq6qKrK4OUDm8v9yQCKNn9zpd80YxpP51AOXdi7xBARASQxYGy4+fjD3EQoPxuj+We9XzKxkDknwpzCMHS/ralhUZFXACRJCj4LqSpVGez9eUe5fwJAoln7u8OqpJKkOmv0UUuNIZMtPtZRB4mHFJyM8uHbOZKZMbbc4VRGVWORu78fXlfokaR7q39+Qk0c7W/dnIsEEBGv3+/PW/FxL5Xq1KMn507KaDheLuMU/c8c/KYcmRmZcyKsU1tSlaHOw+sKPckS45mPbkTjSKrZ8X6lARGRnJKyLQc+/OCzy0FSHZvsecmYDBY/6x8HKy/9ua/cK5lZ35Y7OgWm6khnU4UnWeKZ2XCDOm4s+P1yr4h/yVst52+PhsMRqrNHTpZiEuLxyDie+q/qcyAZWcick2G6MiqZgKQVVKkMHiudHMbPPxzhOMrQ9ytyPStaH0apLpB6+3lgEhOeMcsnmVpjy22q+6bSjKkqSbUuqbdqgQkAgCSEYRglx8YmwtAf+9c2PVFS6QYGtgJIWiZ37omwumkmVI12Hm/te0JVDQ8+CprWUB27WpMIAki8v6CwsLDomR1v7fniLnXCHLw9EFN3SH3SVJYlgmQhY2NsuUM3xVg0frjr3MuF5VsOtF271v7tjoZ3zj2kMmWjN6/+sLVIEsPrLah89pnqxhOnTp069cejJ09GqZNQN8n+5oaqoqRlaiFzTobVRZsdJ4/Hf1RXni2C3EWVlUtLDE92xf7uiCrJyZHkON2vVpb6JB45xXXbdzRd7uy88SAai8Vi1KTSRaia965+WJaVURJjy226J+rIwVkz8/Pz82dABIAkhqBwy8meiKoqJ8EYVUmqUq9XiUBEjNLqd052DD4eocaTpJLk5NwlVQeaG+b7MklzT0bUTYdP1xf7ISKAJAQgCY05W07eeTJCVSU5zuPzp053PhlTVVI7nwFEYNScuv4oSlVVkuqaqWr2NjfMgSBD5Ntyh66KI53fvls9NwsQAWTCEGPOi299crn7QZSqjKPeWFdYsm7v9109ITLYulggYtS0jioTxsW7o4RjvU3LApkhSPHxsLpsmoMdzTvXFPshIgDGE4h4jJlVtY2nztwMmXGqd/eW+71Z82rWf9LScqA6IAIJ7B1Qjqtum6pDbe9W+jJBgspLpNui6tijG8ffrZ5fbEDigTgRCETEX1y6cf9P/aZS1bzfumM2RDx5s2flQuK9lcfvjY0zeq+np6fn/phrUqVGB8+sL/BkgHw7H6gLpyrNx+0Xjr38/JoSv98rIohLCBHx+st3toepVJp3988CZMKe+a/979zZ+HNHttStXbf2rX9dVHy489ACIMMDyf8i4sZUSarqaH9v14kDB7aUlQQgGEcEgEhg/bFbo1Qy1vvWDEH8OCJZs0oTFxoQeOpuKd0UlYNHKnOAzA5WXInRlSWkqupYePTO+dNvL8mSSXtnbTx2czSqGvtxtkCSDSNQueHbJ+qyqY9/25EvGZ5NferiVEmqqjL68Jfn8z2TETFmbfr457sPuvflTg7jZs3b+uGFu8PqwmPde+YYyOBI9u5H7i6eVFIjHe/mTwoQI7Bw00v1syFJhIgY819tvjsSU3ceu3uyzo+MDaS0xVT3zvFVlWTHag8mIQIRASDJhHjzyhp+6B1TVboz1XDbOj8yN3Ob3dxESVX2vmZMTgQAJKmewrVNrXfHVEl17Yy0rc3K1Ij4dwwonYNUkukjFgoGH8eHqBoL3ft8PsS6M9YevjFCdfuMtK3zI0MD2dTnHIzXdNrftCvxwUv/3Pj9g62lEMsa83a0j1BJt6eMtK3zI0ODDXed49G5778/1zccpiqV9qN21fk9Xq9hGHlLqquXzPBALGvU/K83qhYl3Y0y0lZrZGYE5T+b6ozU9pVFReUNe49c7zepSnJyJK2kOnhqS3kBAEhCiGWxqHmEpDVI0t0oR48UCzIy4t/RT6f4s1xEvEZx9baTrZ2hMVXlREhNyAkwdYzcuXjoxaUzcvwQAGJd/44HSrUiNXb7l7N3YhyHSheivPNmfmYGqLhIOsViAAKRrOI5a//zfXfvcCKSqkoO3f13wKQyoVqTHO4733RoT9XsLIiFAzv+HpkMk0FVBv/aXlq6458oSeq4VDKOdAsa7d6dj4yMFB8bVadYJBARgYh4suat2fjp2T8GwpGoqsYioRtn9q9ft6u5/bGp8aH2SwO0gKrGxiIPL//v9ZWFHuugaP2RW+YESFVGwmOcEFX5pP2jmhkieW90xVSVY+FQ5/k/H45RVUl1keSNDR5kYESMl/uUziICiIggv7Sy8eChX+729V749L360hkQf8mKd7650Xev7+7JmiUH+8lUqSo1fuzB9cOr/ZYR8c4+GGJCpZKh/t+bDn7TNw6VquH77R/V5EEA5G1r7+vru3rk4P61pct2H7naNxhVHRvoD8bcgo6eWAhkYCDr/nWehBAR8WUHFj+/aUPlDL9XBBBBVvHqTRs3Pb/Qi5IP+6IWSEhVjp5dCuvA+9IdTRgde3Sl7fMty/P8VVeUqkpVmv2Xv3llRR4kHsit2bRpU02B3+8R+PJrNu35+eLv3+/YfGRY6QpUOXhkgQeZFzFevOdQIgKIiAAQEYGICEREAEAEKGk8H1LSCqqkPtwbsI5g1v6bAwMDA7e//+ytqrICDyTwxr9KperowOUjO5fOMiCCuHgAEg+ICLJLFywoyfLvHnIPHDyy0JtxgRR+EVJHpF6umJyIYFyZcCIB/NXHe0y1KBn9YZbAMoKi+pdffvnl50sDfogAgVevm6qqY7eONVTPzIIIZKJxkIQQSMJ5zWPqGsnBD2YKMi6L2ugUd7YYYnlvScOfISppAR3r3Z9rJREkFBEBMOOV66YqGfzthVkGRCCpBQBZdk3dJNvX+STTajT0qlOGm2YIrCaSU/tJR4iqTNHIrWs/NMyBWDtOAIgg8GpHlKrs/rDaLwDEit76W0o3Ef5pkSCjAslrCjsFzS9z7SAoqP30WoiqTMmtVypLfWJbBF69bpIMd71ZAIg1IXmfhNRNUrtrMy7L26J0jP+VwBbiyV/9yZXeiCaXJFWjv5aLwD6BV66bpA6e3FwAiGUKTsb4VEe8W/rVMXjzeVvEo2D5yyd7xlQ5uXiG27fmQOzrf6nDpEYHjpR7IZYFKtvoKtQ8V5FpKfx8WJ2S+qjBYxOIiDHnpZM9EapyYqF/u7tvXz9SP0PsCyn+zmR04OybZR6Ihb3bBtRNUEMHApJhLf561AWJCESMOVuO/z4QU+V4jP3+Ym1tbXWxR2w189DAg7NvVvjF2gVNI+6CPVu8yLAYL9xWOsa/L9hIBBCjaMmb5waiCUgqexoDArG9p7xxR0U2YClI1V9UN0m2lkmmBbMOPlSnMJvLILb3V7zZ0hEMh03VSLjnnULE201gGCIQa/u29qq7HD6Ul3lB5SXSGbT3tSyBzQCRnDmr9n380fGuzmMHG4oASZMQa0MKjkXcBTtWeyXTCin91SEYbp4vaRL+7OzZdbWF2T6IQwOVbaSLoIY+LZDMCxb/7gwM/7o6K01AEkIcHMb2B+6CHXUeZFzEt61PHTF8frUPaUJEAIgAziW+d0PqJnS4qUAyLpC8prATMHx+tU+mkHO+jaibZMdqr2RcgapLMTpA5PwaH6YOkJobSvdADTUVSAbW+3K/pj9q/6tZMpVEfY+rYMcaDzIukOIvQ5r+qT11wNQBkvdhUF0kh5sKJBOzoE0dQqYUJS2kiwj/XOWVDCyebVc6wb0thkwhsPiCiyB7XjYkE+vf+0gdcfSrIsHUwXijX90jH340GxkYSODzMToCz86dQkjWe6NKt8Do+SWQjMy8ZtMZRo8UTin2j7gGRv9+JUcyMtjYo47Arg2GTCHdhPl3wwxkaLYOOEPk2CyZEtF5BvbMgDzFoIb2ZU15SKU6Lkd/XAzJ0ObsHXIC1fDhoimF/73RJKjGokPXuyPOMtpa48vQQMp+iaoj8vaOwFRi3ilTJ05q9MndlmP/WbGzX+kY5EjrCkMytJAlV5SOoLHfKjFlAOq6lRNTDrbt31KWl4O1PQ6io63PGcjcVDiGPtqbM4WovzuJ2GDbu8sCHhEJvPXIQUZanzMgT0Giv1UCU5Sxq/uWByAAMKclqk5J/llrQJ6CUO+un6Kwv3lTABIPKT1LOkb0ZKE8Jbnf4JMpCNm7f36WAA4UO1HwdEQ1/N3cKUnv/mIZHzK31UGi3xU9LWHP9lxMEaT2BjWeOnRwFjCeSO4790inYPsqPCXRaGdDYGogmPVVeJyedYBMFLPeu+cYOrjD+7REoxeWYmog3g1dTHRnjUwCsw8OOsaTd/3ytISPDpVgSgCZdWw0SQLU3VY6gqrZWi54WsJ/XzEwFRAxNtwkkyM5ewacgvpP9VMT1UjrM8bUAMUf3ieTASw5H1WHpN54msLQZwWCqYBg7kcPyCRI9p4BdY6btZAMzhKHUf6zNTA1EMz9+H4ysOTXqGOoDr03Q5CpEePFOw6jZtuyqQLmfPSAnFTOngF10Nj3xRkboOTbMNVhBw/OxpRAgDkf3dfJoOLXqIOQP2RyNnbTcXi3wTc1EGDOwb7O2ollvzWgGTcAdhDPtkF1HI38XOWdGghQ8vr2OTJRLP01mmmDxMMGeQdDDsQnh4sEUwIRGAYmlLNnQJlp8xbMLTYgsBhkySWq85I36r0yJcWSX0110kwAZizf/MW5b1+pLjBgteXXlc6jOnJkNqYkOXsG1GGaZ03xvJX7L/WGGO6/erixMgArCVb940zsfTt3KoIl56J0mGurYRNgSgBf1fePqUpVhh/+tqvYYx1I4L3H6sy89AymIDl7BtRhNLjHsAVEROD+UPJ667AqVZWqGutpWukXWKbgRMyhdGj/jKkHlpyPqrNSQ+/liPUhgtyAuH5Izp5/TZ0gydDvr8zxWgULz5AOFbv0zFQDkvPWgDqueXaxwHKSXV734d7nSg23563+LcaJxI/1HFvigTW8r/Q6FXXwQBGmGFj6a9RxqHfqIRZHTsWes7eCj26cemUW4OaMqh+GqZOlBk9UeABABKkRY3dQHUqVt1/3Ty0kZ8+A0mlUgwfzBJZCceO5gaiq6ljPgRLAvWHJqRA1iXxyYolHRDyGpLj4yKidSHup2bIQUwosOW+qA/PMPGvl1Hz6L1WpqmT/B7MBt4bAu4OaHAZPrly8ePG6TRUFSAGk6hqpTk32veHH1AGS89aAOjDZvdmwkLfklUvDVGpCsv9ACeDSsjZdjWqyhzsvX77c1f3nRwsMJE1Qe1NtZI6MRm2lOvb7GmMKgSW/RulEGjqQI1aFd/mxO6ZOlOw/UOLOIPN/GGPSElMf/vBSHpIECbz7SG3L4db9H/45Zi+GjxYLpgzZewbUiVTNM4sFFvEuOzWs5ESU7HsnV+DCxNdwl5pCJjY76pJX0hy1z0hzlT+w/mKEtmLXBu/UYcl5Ux2Z2rMWFjGWnQopdbL84zmvK5v/Q0RTT4a+mgcRASbnWfs3aRfe3GAI/PUXx2gj1dGvZslUMeetAbU17dT3kiGphgiAspMh6uQ5fHKBG8t+rVctyYEvVs70eUVEMAnfW0G1Cx8cKIIA/vqLY7QTb27KmhoAS3+N0k7mWMw2qqNfFQlSJF6vSPb2Pk1u/xt+92WsuTRmDeXw1aZ9W+YXByACYDwJHAjZxvxpISAi8NdfjNBGGj77LDAlMN54QPuQj5q/ukX78NfSlABizNr0UlnJS3+ZSTJbFgIuC4WHR9WyDId6zjbvXf1soQEZF7LkfFRtGuvY4peE8NdfHKN9qMH3c2VKOLNpVO3LwcMLSw4P24a8Ug1JNiCC4o1f3+o5+3OXqUlm3xtZ4rK96zppnXjGHnVfO7yjKgABEtR2K23yeH+ujAt//cUx2kY1dnkFpgKeVVdpG/LR4TJ4l/8wTJuoPn7HPykkFBEx8hd/0h1WJTX5Zmul4bKKDofUwiSpqhx92LZveUAS+rbes8vo6WWYAPz1FyO0jz4+kCdwe5D8Q0/UPg8PzwdgLG8O2SZyKEcwIYiIwOs1Sqqe3fzluUeqZEoY/HKWu/Ku66SVElNVOfj7vqoABCj+Jqz25D/rDZmwv/73MdqGvLwCrk88tVdpn+CRMkAE3rq/SXvQPL1Axgcg4pkxs6h2+47Gbzs6e8JUC97cYLgpFB0eUVuSGhts27c8IFh6kbQFBw4WYWLw118co11UgwfyxO0j/+MnaleyfaUHEl+wv5+0h/asB8YRIFC+7tDx7zoGHwcjqqqWGD02Cy7KW99JeyTk4O+vFRW8PUC1I80fF2ASAn/97xHaJna5Gi4PqG6nXRi7uSMPkhAlB/rs0v+yZxxvoOyF/56/FYrGqPFUS5I3NxhwT0WHQ2pfUqNdx79qN9WW0c6X/DJp+Ot/H7ONPm6aC3cnxiv9SnswdnPnTMi4KPlsWGkD1dDhIoFAvEXrP265G4ypMqFad/TYLHHN3vpO2iieUTOmdqQO/icPkxP46y9GSJuwb4ff1UFKToTVnozd3JkHmSBqL0ftoW0LBCIz67/8ZySqqlTL8+Zmv0uCFB4eUbuTag+2VSEZAn/9xYhd1Gwth5sTY0u32jR6c1ceJhbY2mHagdr+DJA1/63OESpJtSEj56sBd5S3s5u2sysH3g1IcuGvvzhGm2j/jmw3h7nfhu1BDR6YCZlk4M0BpfVUH+3LL3vtxz4q1abU4IcFbgjif7Urqo5MDX0135Mkgb/+4hhtYraWA64NWHuLtEfk7DOYFBY3j9gi1v5J8z1TbR3r3pYtcD2C8haTDhXrqIMkHf76i2O0h/bv9It7z97zSG3B8Pk6v0zeqG4J2UHNsKk2Z/RMBVxQ8aGHVIe625iXAoG//vcI7WG2LoJrw+KzptqR4fNrspAEMarPmXZQVdpMOXhkocf1+DZ0UR068n2ppBT++osR2oHav8Pv2vyND9SODP+2JgtJEf/OftIW9ufgB3kCVwNUtYbVmal3t/pSI/DXXxyjDVTN1nK4M0j+kTE7MHy+zidJxtyPH5COxPZ1WS4n7/2g0qGGvihFquCvvzhGO2j/Tr9LQ82VGG0QPr8mC8kSzD30wJGU4Z8r3I1/a2dUHTp2oRKS+qz63yO0g9m6CK5M8g8G1QbRS3U+ST4wt2nIkVQH9s6EewEW/mzSoWLdOwJiQfjrL0ZsQO19wePOFrVRLU8deDtbUgk8cylKR4p2vmC4F/Hv6Kc6dKipEFYQ8a+/HLVD8IM8V2Zsvk1ajRw8sgApEQm81hmlE2nkxFy4FaD8J1MdOnJhpUesicC7g0qrqfJCucB1ASVfh6kWJwePLvRIipH7eqfpROTNNYBLEaztVjoTe7b6xapY9E2QtBq1vdKNeZ6/RauRQ0cXAqkSzHi9i06kD/fkiDuF5L43pI5MjXxXKtb1Lj4eJC2meu8Nv8Btif+tIbUYOXi03ANJHQoOh5iWSDIFqubZCrgTQfWfMWdSdm/xWQiexceD1jO/zHNhZT+ZanEOHV3ogVjRWHFmlOko9QM7s9wJst4eUqaITFMD/y2EhQTeiuNB0lo0j7owrPpHrU0OHlnogVgSvpozo0wvJNUc6OsbiKSCkS/yBW5E/B+MqjOPna2AWBrexceDVou1lMFlQQLvPbba0JGFHohFYdT8MppOqKocbduxceO28yNMQezKCrgSLDhtpojhhwMjaYjs2OS3mMC7+HiQtJTefdHjugpOxCxFDh5Z6IFYFkbNmVGmD409Hug8UusHfDWHu6NMmvZtciXA2jvK1IROv/7qt4+VaSf40UyxmsCz+HjQYoOvu7CTUVpq6OhCD8TCMOqupY9w1/n/vlxX7BFAvIU7umJM2qPdfnGj3hfvpYQcPrXM8FRdjCkTpo/wD0u8Yn14Fh8PkpZq9InLwrOXaCFy6OhCD8Ta+R88JNMAqaOt9QtmAJIYedu7okyOqtlSKnAdkILDIU0lh08t8wKBHX8FqemU7H7BgA0E3sXHgxZSjZwqdVvG9kdqpaGjCz1ide/8zx+lA43eO1VjiEAwDvK2d8WYHOqlclcy7zxTEj693AsR5FYfuDwYDAZDsXTx4L0iiC3hqTgepIX07xVwWd7GoHXIoaMLPbAcMO+zh6TdOHpt53xDIBNG3vauaLIuLnArTB55Z4sBiUfuiu27du060GGmB/OXRRCbwlNxPEgLPdybI3BTEnhv2EJDRxd6INYH5n32kLQX73+1LlcmDeRt74oxOVdXQNynt65TU9H3/izIuPB6vd4ZL/74gLQfO17IFtvCs/hkyELR74pdFWRJW0wtSg4dWeiB2BGY/9kj0j7U0B/vlnokmcjb0RVNhurQvmzXAfG/P6xJpz5pKoGMi4SSVfZBH0m7BT/MExvDs66TliGvrfa4q+oupTXIoaMLPRB7wjP/s4ekfUKna2ZAkoO8Pf1J4djnAYHryDkUSYH5Zw0kiSXv/BlSe/PJqUqPnQQF79yzjg696RNXXWMVcujoQg/ErsD8zx6SNjFvHX3GK8lfeDo8JehuCCQDmPHcyX7TVuYvVQbshYXnSIuohk+WuihIYO9DtSQ5dHShB2JfYN5nD0k7MHjp1WIDKciqu0xOTl1X+HiJJNmz4I2f7tM+7N3hF3tDSlospD0vZ7mpwlMxiwweLQfEzsC8zx7ZgNHeQ9UBSSVkxoHHmsSBt/ziNlNCdr9gJEvgX7i/a1SV9nh8qAT2+8lKkWMFAvc0v5W0xOiJcg/E3sC8zx6SliJ1+OyO2QBSIeKp/jM2KeqVKrgpDR8vkeQJCjeceky1I6OXqiG2m91iIbKtEu7Ju+WOJcibG70Q22PeZ4+spWb3V1VZgKQ6t/EOJ6NsWyBwH/73hpPF7heM5MV7Kw5cDtJ6NDu2BtJA7ntDaqEHbxiuSXLeC6klzO9mIx1g3mcPSevwyaWts7xixeKjo5wYNfR5ofsQ8db9rUzOyPESQUoEeSsO3okqLRbt2BqA2B/PXorSKqqjTfnikiEV50y1Is0juZIGBJj/2SO1bOzfQzU5Yk1jdVuEE4tdr/OK+4TM/43JMc/XGJJyFL1x5rFamvp4/wxIOgi80mHSMvzrGYFbqu1WWiLcNCMtCDC/6d4YrRE8t6MYYlH417VFyHFI9u7OgyuZ/b+IJpP3G/1iQfiXftEdttTI6UpIWkTgletRWkV7XzbEJRsv91qCY3/WG5Iegbmvnxu1QuTO0WV+iGXhX9sWHk9j/cdKxZ1mvX5fOTlGz5QDFhDB7M3f9FBJazDUUm1ImkTgletRWiV8rFDghiCFx8JqQY79uTFb0mdWzZlwiqjsPbGlxCOWzlpzvDusqlQN33hrYZY7AWquc3KMdTVki1WNksb2INWaIy3PGkgbmPHq9ahFyLYlcEdY0kZawLy80Y80AqOmuT+aEg1de6vEEFhLjNmbv/n7vslw99ebZopbRdHhEeUkGOvakQfLiOTWHGx/QguQnWsNSBqd8d+g0hKq93f43JFvx31NPfXhrmxJr8aCxs6YMjlUjQ58sypPBGJ5b0n1zpPNRzbN9op79a6+ODYJRru258FCEOStPHgzqspUPfigQNIpPA2PLBNumimueGZT2BK9G4D0Ish97XIwKVSNDpzfs8AjEOsDIv7C4nxD4GLE//ylMXICjHZtz4NYHPmvnR2IairJ0F//LUV6QV0nrRK7/CzgfiDVf8Us0bcx7YgEVhy4HKQqJ0Kqxh6e37MkG2JXiPuF//lLY8pxNdq1PQ9Wg0j24t1nB6JKJofK0OnaPEh6keJvTYtQ+142xAWj/q4ydcquujQkyF1x4HKQqqokmSB499c9FTmA2BiAyxH41//Ya2o8IwPnt+WJPf0Vu88ORFU5OapGur9+1pA0C8k9YhXV0WPFAveTvWvAChw7USJpGXkrPjh3cyQ8pqpqhke7z3+8oSJbBDLF9ZW99mNPf39//9Uju5fkwB4Q8S/efXYgqsr4OJJKZbj7m80lXqSfGZ+MqkXJX+e5H0hJs6lWDH/oF6QhiCBv/sYPPv66s7+/68THH75YNhMQyBTYV7Z+8+bNm2vysyC2hcBfsfvn60GTqqqkqirNcPfxzSWGpGPj+ZtKq7SvgLhePNdOpo46esAvaRoiXn928erNm+tKsv2GiECmyIgXm0Mku3Tl/u9uDgwMmqp8MvDg8tFDL8w2RJCGIBWXraL6+B2/+/G/81ityNtbDKQpEUg8IPGATJWRCPYSgQiyS+q3bt19+kr7hfe3vlw9M2AIIOkYMq/FVIty7Phs9zP7+BgtQJ4vk/QlAiAOgGRgISIA/KUVFeW5gKR1f+Og0iL8Zw3gboA1/9AKGm0pSWuZXkAASYj49AVsuW8ZfbjLL25nc79agPro7YA89QQgaR5YcZkWUTWbSwWuRnL3P7bGv+vw9MMBIflfRtSi1Evl7gZS9ivVirz2HPD0TyRr533rdK03xNUa67uUVgh/USDTArHojGkR1dDBgMC9QAIHQ2pB6sNGA9MCxL/rvtIajLaUuZuyliitwEvLMU1AFp8x1SLaswluBpt61Ao69m2xTBfwN/Zb5mGDR1ysp+GhNXpf9cs0QaD8jGmV0OdFbqbo85AlIt/Pl+mD/l33raHKP5e4mSV/UlNP9jb4phFgUatpDerdV7Lci++Vu0oLjP0wTzB9QPy7+mkJ1ciXeQJ3Asn7MqJW7H01S6YTovTzoDUYa1thuBVUXojRAqGT8zCtQFD9V8wSqqHmKq87EW/DA00dY20rjGkGkncgqLSEhj4rELiSgqaQBfTROwGZbuB55pewWpK8sTXHnVRepqbevFAJmXbo23iLllA1218KuBHf1ruaev7zakCmH2JW0yNag+aVdV7XAZl5JGKBUFOBTEfwLP45Skuojn5Z7D6w9DcyZeEz1ca0BPE33Ixag7y+QuA2vK/fTxm152WfTE9E/oHHSkvondWuQ3x7gpqygUMlmK6AqnNhi9x2HZA534ZT9uSLUsi0Rf/Gf1ya4LlOTXW0fRVkGmPxkZA1umtTBMBxshsfpIo9O3KnNXjX/0Naoe+VLEk+IPFwFEjx/8xUjZ4okWkNKD4yqlaMXKjLQlIAEZGsmfkzIAInQU07mRrzwipDpjd61/9DKzD8W11WEiACf1ll1RvHvv2obmFAnNS3Z0hTw/uNfpnuWHwkZAXVyPlV3okBImKUPL/np2sd/WZs+OaveysDcI6S42FNbfDIfEx78L7Up7QCQ+9nC8YBRAQzyzd/c+uxqapK1dij396aCziEsekWUxNrr4FMdwSqLsXUEuYP85BYRMTIya852NYdVlVSVZWqsf4vVmY7g7GiNawpZc+u3GkQktcUtgbv1I9jzC4r33LoyF9BqpI6PpXDLYuB9ADEAUnCouYRpoTh47Nl+oOI/4BFdOjTjRs3xL92su3inbBJVeqkHx6amyZEfH6/V0SQlOzGB5pas221IdMh/R9YQzU6eC/xg4iqKpWaRN5/f2Y6QP7cyl0H3988vyRbRDAZyJwWMyXU+zv9mB7x/ojSEhMmNem8tspjv7zVn/5yaSA8cuv8j7tr53hFMJn5v5EpibaWY1oEjM3dalGOryl9sj/bZkB+Y8cwNaH5sOvbF0sMEUAwvsw7nxrt3+mX6REy/xxpDWvSPFkisNfMxm5qHJWqGrl94qWqfMOAjG/UtKfGbC2X6ZGQuWfTS2s5bIX8xu4YdXxSNdx7pemtN9fMKkpYWNbQMqwppPbv9E+fOENNo5HDeWIn5DV2x3SSVOXok2BH86nEZ+6amlKztRyYLjHz0JN0cm+bT+zsqe0gJ6NKjWcsIakp7t/pl2mTntqrTB9jLQtgI0j+J8OaVE5YmRrzzCJMn0Dern/CTA/Uvm1+sVXpL2RSrEt91OiX6ZQzN598lCaCx8tgs7O2638BmE4h3gVHgunh0rNesVfB4ZDaK3bluWkWQG2X0nZk71u5YnPvuhu019iX+TLNQqo61P7s/U8x7Iaiw6O20ge7smR6JaTkeNhuZO++YthOvHWXx2xD0jxbgWkWIkbjY6WtyN7/FEHSYM62Xtuoxq5vzZbplvC82m8vsvc/xUgLMv/EMGmL6OD9Kw0BTLsQKT8eJO1D9v6nGJB0CGPZqZAd+OjXPVtWBmQ6pqfi26DalrHefcWApElj2alh0mqMnanKBmRaJjwVR26HaQ+yd18RIOkS3mWnQtbjmQUCma7pKXnh5H17hG/vKwYkfcJbeWqYtNq9V73TNyDG4pYxGzDYvKUIkHQK77JTIavpkzeN6Rsi4nvjgdJa1LHrh5YYkm7hXXZq2GrB6R3A+rsWo0Yubcr3IO0IvMu/vWdOq9nQay2O/Xuq3i/p2Zi/7fIorTS0a5pH7Q2qZUkdbH6l1AekJ0hO3ZFeKq3CKysxnUNk9jdjVqHqyN+fLDYknXtmv3XpiVoldqpIpnf4D4xag8pQ5+d1hR5BOhPMqP6m31TSEt8VTO+Asb3fIqG/P68r8Ej695Rta+kz1YpPPsqb5oGKNjJVVIb+/qyuwCOC9CeSVbatpc9UMjXUm3UemdYJKTwW1pSHOz+rK/CIQBwya8G2lj5TlalQ7VgumNYhYrx0LzXU2GDLukKPCMRBs8q2tfSZmtLwd3One0CeucyU6ODv71YaAoiTQiRrwbaW/ljyqIONPpnuiZkHg6kYu3toWQDiyP6y3ddHmTR2rAamfWBlO5ksDrc2lECcGSJ5678eYJI01FQg0z+k+JSpSaVGuw5X+cTJPfP3Xx5VJoMda7wyDTRn90AyqBz8fWuRV5wdubU/9JuTow43Fci00IqzZhI0dGl/VY44v7Fwx88PqZwEO9Z4MB0E2bsHlBOhqpr9J6pnQOB4APzlB7vDVHICGmoqgEwLxYKvhiZA1Vi4r2VbmUfcIQTFG7++FVZVJqCGz1R7ZZqoZ9F3YSVJpSqHLjZtK/OLe4QYszd93fXQVKWS1J6XfTJt1LvhwhBVlWao69x/q3INiMv0ltQ1nr72eCyqNAc+KcH0Ecyo2n+pf6C/7YuD9WW5InAbEIF/7or/fNZy99qxPfMg00kxo2rLy1uW5+Z4RQTiPgER+AMLNq0q8EOmmwKAiEDcKkREINNPES+AuFkAEEw7+T///5///1+6AQBWUDggVIkAAFDZAZ0BKvgC1wE+VSiQRiOiIaElk+pgcAqJZ278f4/pmr4Z/qPoAUAIipIf+f3fMb+6P2v9+9OW5f6r8nc4fZnmz81foL2df7r9iPd/+of/B/gvgE/Vv9nvW89aP+C/4/qG/av9wPeK/5f7he87+7eoP/Zv+B1onoL/zL/q+r//6/Zi/q3/S/db4Ff2Z//Grwed/7l+IH7C/NLwE+4fj9/ef/d6//jv0n+O/xH7X/3f/1/7z5Bv9fxKdd/9D/J+sX8n+7v6f+9f5v/qf4H3a/4H+j8WfkF/Y/5f8g/kI/J/5p/nv7Z+6/+T+ST5P/n/5P/S+Alvv+o/5/+Y9gj1x+k/6D+//uN/lvgC+Y/3Xo/9mP95/j/3l/2X2A/zP+if5b++fuR/hv///5/iN/4/938sr8P/q/+x/rvgB/kH9P/0v9q/1X/X/w3///6f40f1v/V/0X5P+4D81/xn/L/yf+o/8v+F////z/Qb+O/z7/O/3L/Jf93/G////9feD/zPz/+k37o+xT+qH+o/Mv9///0VGT72A52JgJd/nlXWesn3sBzsTAS7/PKus9ZPvYDnYl+jj4NlU+zlsNhnrd//QVTXFkxO5VE83g5GqSxiYCXf55V1nrJ97Ac7EwEu/zyrrOgTC3RGf9lVJeFGnQR4x3C3Y55isLVUFf/iv65w3vFWoQHWIlj5RrEDgo3HalZ6yfewHOxMBLv88q6z1k+9gOdiVqRjMOO5lVngqGW0y7KRwULUMD4m9TmPVyzSWwq1nZjb0uHjO8UZ+2KPtTEG/xXhSRz61MXQag5teku3JXTpLZ4L3MDyEmdt21yM7akPc1y3tM+0+9gOdiYCXf55V1nQhVKYAlWu4qKe5GR7zM1KX8D2WOobScVEBEJQOiZ6Is6swhucmG/xUVykRVXf9eCzWi1bALGJU5NmvxlRdm/4IF//dyp/i9qTvTkDrRWtyO9CzO6prNlazd4h5B+4/ewHOxMBLv88q5sTiRDn030COMot3YEGLVC92h8bBgXM3pnJUJGmyyV5EfuMsSYhtzPkjOu84/lTVODJaOoo7XjJf/gxqK+lnzZSyRsxlw9+7Pvla7IECXIE7gKDSBAMGAHL0f6AkgAnUIy0NEEXWQmIiUShvLhGUhV0lwAMj+ZC/IFOu2/8MHgCPkzMaPvYDnYmAl3+KPD9DHWJ0EOOyBJ+lGNHK3qijCnmJ3evcLn8o1k1vwjeHp5B9rvtSqJB2QezJfHX/3XbSSQCc8kW+ASkh8lwXsOKfuneTNvzKi6yOE2emc2Syz6Kk+3FtISfz/5XwgPWO1/qvLy7o3uQ36OgMkskHTf6BkRr3nY9UAEyxRJKtS5q0k7jSRghs2oradxyutSHCYNsqBvMOsn3sBzsTAQdrZ4LlMvXY9QHanIHi4SIids0jMpjJCYDU5gBeeGR/KLND768yl2K85o5Xy0DgpWfqTfpSzofsk9PRD7amgDtD3Y5K8W+I/9Tug/4n5PtbNiOVJ+aQcad0jh6Ci4ZdsmnaorYiR63hxuft6ZLghjHywwrXKva2Q+52aTq67NqiDqUTIc3pFX/9vH+XL9UlHU9cTAS7/PKus9ZPoLhgXXLPIpACGSro2bANMhvBFN2z09g/sb/R4lDHX0HExnDIuQkJFoSo7GUIs7k3SIaiVTbN0pEiV91QqvqY8jBKK/FsiPqsQjGJvM15RFN3L8U9oSCOYwhZXTz+pWaDBPqQEgztErNWszkY5JuLdmnybkqdO/vPnFA1qBB3Io7YY1IXv5ZnsBzsTASvnyiNFOBgk6RBVchcEykV+4z+ZOSyug4b2pGItDiYIsyXZwVQlP3Kungj/Zk+HhQC5+YFnDJoqi51EyG7tPh8phD/2BDWgOOn7fO01o3cJpx8mBbTxZy7sPl8kMr9J8NTxtqefrZXQqk8nuuUGANIDAypHzSwQ+yBiKLdg1Ji3gHaYcwnCzgcEiAU+CIousl5hxwChp8PYDnYmAl2ppfiizObFmLLHkeLgtucke912trbA5Fc5s+BzZIrx78ktnCWbFsorfbZO/l8QFNM5wn17ZxKCjKPNw2WxgwCFHaEhuG7J4M6W3Qp2oLcFx/wgSrX79KTnUbW5dfu9PON86sVcgv0A3n1TC3GChyqIXZkCHRceisLC2bNfhwOhWMtPSLkEnlt25NWp7DlkbxB+SlWdRVjIMUaf3gJjOIvHKtot/dyE4CH3BDVeJgJd/nkchI+youlN5i4+Nr8e2CCDkKNzZbWPHFgMJoGvX+SZtcvrh+FfevQQ9bPH/WRH8FX9HEpN5icQtNHQNlisRGXeUP5I5pXsCk4ERZgYg3PQCB/k94Z9d+KJSBFJ3pNH4biFmz8lWq+blVZg57Pv6giRWRxcp6QL7ZtraY9H/ELg18gaGzEiL8TeuXJ9DMPA0guGblPmWmMMfvJ9R/i935aHz8MUHo2ZT6bN2cZjA7u/zyrrPWMx836VGy7lX8K73e5nKQWRFa+aPcqE70DltVJw42YqL2q4klEEGyZ/SV39m3Zy26WXDCZZXg6viEQIgdbwElk61lRlbewTcMMN8rkstLkqmTdUD4ABlWrBWvw1jCGTJ9UBBkbG2L8TnumPZnwncDV7VqLHIXTbsEce/xhUsA3LRuPBB8XfQiuEZJ7Ac7EwEu/x7JCg1uwHz0DUvHbAydwteAZdt+o3qdayvotxS9SdHFhQHJOblGmed6uVm4sSSki5CR+MyVVYWgOhKz7eT4H3SfyEU2vu/pu+mfVvByFNkR2fUyOdphrTEb7MdL83Kox7m3ChdFDXjiCp7gD1cOYtgjI3hI8qqSAk2aCfO8SJeARfGse2nLfl8z7LRJslVMhy0mMWZ7Ac7EwEu/x2w2Zp4c4XeDcpJaFuBxKrga33Js+llTvXfv+ZnDliI1jBJV8eQcHf/vjHW1HyIHeDLlZM3QvGmWBYmhLN1ImgEy1/phgmXS4dr9Y8UnQFnBefHNzA/NwCJrNG7ibb3QYnTaQNKN406x/WF2psT0jAFfY2k3azMWxEDf6CTcBjSoxFEt2z/PecGxv7jRVRlzPYDnYmAl359KopbxAvr+j9SU4frHg6fVO+0qYuAZIupvIeOvHEaHmY8eoVUE0x1771vbFAMuoMyQE9jf0OxN7UV+BCtjTMCdWkqGpN0LkzkEGO5crHG4AbtEPvctKmPmBcHrA6pYPwhvnodugUPfbpzCt0K6MLyWYg/RlWfyHmqhJvToRx66QXaZ6HM9gOdiYCXf52Kc3sZJ4SubLQPI3t+qHRzS55xrE/22F5JfxajhtyJJPZc30+cUIlolHm/zO+FI1U+lbgvXSFAlQMlIb4lGP9Oz3rvNieb/7n3Wi895YAfR/SqKo+tLOqssYnrE/f3ETx2aFbVKM39089vaApdtqs9GBXKaEpZGgcaWNQ67iuAm8IE3Am60u7ypRzj3xXGYCXf55V1nrFSlj6aXKrwaRI7bgp9p9xpiOslCVGqBj0ZfqCBrEvfeEMDBuqcwnfQyQwLaPZLZz4vXXrs8K+cJrqQWifeRrrMiADrMg0CVWVM4qbvAbd0+RsD4oMvUuJh7Ry2R+6lyA8ObGRsAxr1zdcqhjxBv2mOdiYCXf55V1gKuOrF4hI5u0G4wQ7T7ZDkhbZ5sHAtuEiso7xxPU/9RpIIb3zoRLrPWT7vXml7yn+Zpr8p0ZDWRjIFxa8NGur6dCEYNDD1XoL4/gumHar/bm30Cm/QmExTrH41tmznYmAl3+eSsfaKihiP1R/ORwaHSGugZTyeB7wLC/c7IGHI3587X2//7I+ud+S6h5KtxjXPjMBLv8lfT/XfdzxwILlEwoAklor7RVxZenZ8YDt6/FDbSxOwzzHI6jFL3Tftu9Vk7z77zHJshFzzT1k+9f7JZWjRPC1hseKRVLGLtlWxS3OLGCf4g+x9g0Z9LLId9PQ8L9EY1tJXGAbV4H4NtBYnU0E/o7LrIpUIsc2LIiDnYmAlftV4D6d7+1+fUHhKKWuDK4rqg7jyxNYfs/3QnEc64BQwEMcAUO5530UH/4/l/M/D61W44xh/jg/elJRexMBKz+tduO8XSgl0znUnuyV8jhhED+hValpIWbaF8k/WwDmIAwRa0KJe3DSDpPoP6K6WPiy5axge3WsMaGLPtPvYDTHNW4S6DePAh+qENtNxQD3Ps/qmIQHyRNDLJryeQqha77E16R8DHKSRnRcPpmXHYQy56vZ2o1wQD1m4pGK2ku6FOmesn3cN4RwsW2jnDHyg8VlsXCTvDsY2lDeipMNPig2dV3Ryst4RVXyw3y5zHmUvIK8YO5UNoUnOgLaB0qNAup1/3PFNLmGkuZ7Ac052sduyoXgcG2duljMl8r/6m6K81uKasoEvkOkI69W0Zl5UXyk7TXYpnbllkfnlxlEKleKZXZbil9fKSeywewHOpn025im9/z7Euu6H54Bs6qexnb3zWiAIRl41fZrYtnyfzzc/5j/6gDpDaM4eZjmrbhVo55VQNdgovYmAfcWH8gsd2wTzMWquodAM3Y3jOSXbsMo14lSrtop/vujr9fFXenT6lLniLEGtLxPYDnYeWCiC0vvGWVKFYN8zqFc7wK50ujhh1Mg/UpXWesU4M7kN2boJhXhViMjDE2FheOeSz1k+9gOdiYCXf55VzshhSZiiTPTD9cn7z1fT3DYTX2/0LvcL1j9AU7XuLetG3vwVOqa/AmHlJnJ9ImgF7MmaY3fgT67R2eVdZ6yfewHOxMBLv88q6z1DMbwcC60ldwuMJSxRBt8+ozJ5FZAIWMQG7QPRY1UICbakauaf7NjrXh6CMw2eE1v9lhMVe5Xqe6DnwPnTX/UM8wfBxeWZHTJ+IZRaiVdZ6yfewHOxMBLv88q6z1i2R2aGjJEYADzu6OhuVHe9KvCLqEoadpYmwOqRD/RHyXZFXl1RSIYIVIE96vboh+OuOGeVdZ6yfewHOxMBLv88q6z1iako79soPXD/fpAMTXxKgYewAXW1TBET9EFUV+rlB+Sv+V1Z5V1nrJ97Ac7EwEu/zyrrPWTjhjnYmAg109ZPvYDnYmAl2IAD+7heAAAAAALTxRoxs2VXwTQCoBZmt5nED3r6ngWU/3qfxPCkTg+ixP8jAB7/WoZ0mZaIcXfberN2TdcY0s859tbCcU3KPjQ2SirAlkzaqgb2PW+U0Jq/6m+0zDqNUJkk8YcGKmLM9EYHCGdlRrqZgZQ27wgM9h3mtoAJk5Uon/SEmlIFK3+O1/1z8AOishPBJITXxUlEL8mbuJ/KIQzRA0qAmHdYPT6xW+5Ccdf6nub76uEula8K2wVVc64X5uy6usyO/qYaz4BWXoypfZmDz0THMcSxvKheOFudZ//9i0Gts9SJLgW+BeC0VVqrYb/VmRPrW3otFByQcuW/UsU3Mfl/2lkJmKOEscnnCZMcfglzn7QU9bFladY5CmPM80YAFUoXut+o/9NCz8blk/T51bdgX8dDIyJExoFHNRpenvAqaYYAAAAPn9sEl316IM+xgLhBCQSUpScqt+17ZNzLUihKZ7jrl38rpkT1WmMVpMCLVe1/lhunMiem/EP1NO147uqIScoWDnIe/iaLCRjg2uPg2BmdNGU55NSJjM6xAtJi6PZvrRVs13crm9qaksijSJSOHTQbL4vkKgx2PAvG/MsDlHz6ZnhOt4G+yOrQLj+iB5nCENbKkICuSmuFcF00lr+Mn8pbdce8YkTOpm+GJYbC53oFnOTV64HeIihN7l0LXemmdO/RuTrXMcE4vHj1yl0mHqmOowTu0Cnh5IfQJ9EeYsV/qa6iomI0NnSTiRq2ijz72I9usdeQI1eqIwjHP5LTWJF8/ehH7/Bxq2PzJxWpRGm30qT+Vx4Ddle5SXPAxlFAqLogbMhvkgXkbO+dEwP5FdfGymoHr/2QaUm7HGThE4vnTl2udu2bZt1PY999WVtj2equHmyrI0DrgzWfqdDuq8wk7Cxc9kwivEXHaPm9wCls4PmSud8sgFIwAAAXPYhk9t9wgkHJ+A6JqeIZ71/ViWULYYnUkz4H3zVWRj5Z9HBUqkjiM337U99US6FWT6dD7OI3boZnUJFgksY8OPvSIy2l62XuJGcnZjFk34o1y+t7JmB1aaLBm4b49hjY61D5NMZ1nhnRXxx/FzEZgvwlVQUYmYs+Ml/xX7YbXB1TyW/FAXfmq4yoUfzRSy+0b6gUS7z8mUOOmS+Ls7roOh9VCtjZtgqEgjw7+SvAW/2GRqMpJVCe21I+lGKKGsc8Ux479/B3PMIzQJcb03wotBTFwfbTT1u24tx0vO4JHVT97ArfTyJnl11gkra70rDnHphW87TSmpO2P0qQIePDJp3QhzEOatZD8bBniz7dqz2EcyQYSooHoMd2yuA/6ZURLjgQ8Bu2AEdKIVz6warCzVUHo1RZ2fvKMHt8g/Lwbo+YXcHYfOLaCIhSE4DSeIKXqcmKoJE4Scl7T/Ve4J1lKIC5OQGN48C4XhnFhctFrLhcrmwOW9Ajfm1uuJLm6ZS6fax3ydlsu0d3yIvEVzV/j+HhfRUGX9TQ8Tmc95ZjpSu/Im4ZnOjKmgj3USb5NXsx5X7Vj8FFC8R1EjnRUtY66La1Vt/cZThtv6rf+qJB2NEkAs/eSqnbQiQP2OsbEVY2lcfYVg8uNzZyozJMR9Un7C3EEUo3LKwQV1vO9SJ04f5uPxwKqOnUf8YuPArvexcI0wKCi1BjhH2JCly6Wd5WnS+aAN+ct3/q6Iam1dfiK7O3fwAD1SW1ZA9eKiP4VJYW3Yh121au1P7ciq860b6rSXWl7BZTbvRziOfdYIlFbNO5oN4yU/KLbCpboC2xw6u7SJIvZmoJ3gByHcAom0D5lxtdj6Xzlm5YqVriT+wtj/iZLSxkm6uXIGidyHAz3Hu3a5Rs80/GZQL6op9x7AWjcKeGDcdhEV43XEUALZFMpbW+esBROJLjJ9HZSnztkH2wNkThTeYNCz9eURmd0RfpunfVGAE0m6QIrLaBVx/FRkc/iURCCSgs1633W1QR/cu8xNFVUfhQM6L2fkdvD3LOAugkwjjxAuu4qdI9J8y0yfrxHl350oJJbYIzNNP2MtRbIy4/lRg+A7xLRJzeDYOFYA1LnyMABPDk9duwADY7rcIdDi0uwbajeQKs2KMcO9H3Vsmf8PydJFfBfAFuT6401p4c2ODygoO/iNOca71Y4k+2i9musDsd3Fr/BkH8rvN7gEd6PCVlwhWgWYWztO+PFSTjX7Uf6fvUXytqy6pXlzkHsfG71ukLhuexTXC8P1pdBFdCWyyz3AustyrOfMDySu/owr3QIWkbUYc7Nbn4Iltns+L9/7JQI2ra3QKM5xGxOX5udGrQv6hcO/cucq6EfuhuhmOYa7Dd/nlnGRP3prV4HarK5Xg2uvl1kNpE3Gv9KVwreDpxdqvGK1yYnrNJeS414DDxfM5fllguAw2LsvA+IavDrqNuEaDw/u5w/e6wtG9dNYxrs3DhYo9nP+C9Z05G5RuJcyx5RsaBgJC8yzF/a1hddHCl2ZEZ7Qp58XQ6cVGEjUPvWx8pzZWYlnQ++UdEXogcMxWOrjyypa1T7Nm7OZm1JXasG6xxQbyAkjBPI44f01fJ76hSCLuqGpHfYmrxvWXJKyfxf4yD58BXOq4RQpo3+1YY7hOhvDHxvov3DWhvR0pU0bhV8sF0rdD7Ay0kBZdg8u5oxrOMX+px4GaDbUbB6yDQn2QZJiWu38vYBe3pVJ0T08keyYq4/9Ksxv63IJoKMxdm4Ud/TnSaq0ONjfssY/ztJy9sx/c9kmLXPwE5fr3+pNPRkF2h1Ui3bgsG5WIK42Z5RRxgxS71Hfxshx6pcRVeLZCZ/ewrEIv8bOGH7P0kdIDwIb2gQAXgeCepymtFuPgVqztAdfcfOi/wiJCF0nxluMZgL+RQHFY8qWs+3HkqGYt9S0DDq5jdgwPXdXHU0tfFoT0a5Y2c9POdKG81v8kMpJYUOQQwF1PrHCXnLIp4Wwwc4kgp/j8ywZisEPGxT1y0ul5gtbPQc1eG9QH08pVy/2DGXwja0PK2xWparB+yEJL7WIV7x9MDjviFHfJ44tGTjDgSch4zwxT6zChXhI8OVXFnXA6kpCLPjaEzIEOKy0bdEvcDOx7ar1rBidEat7DNF7E8OCmKryAa12SJGCnuVK0+ePoc4cG8jWsKWAhHH8D77fZMyKwigftXHDBxu/FIwHav1+jZGYyy8uZ3Tf2MX1UO2BXBjfjBnWTWn/OpIiWJER2AhttUyqMFQXWS6TCbk1JskWyuyJ7S5IZp40v7Lik1y/1B6pQsfQbpXpc27womAlQECMQCPs9RrcADDuqaE2cgeDh4Hg7X21umKo/R/Y+oK8E5/IYATsSUPKaCTmoHVyjESCGJTPXPV29qM6K/cTTpFUs/VNx7jqmxisvBE/14gARH6AFK4pF8w9BGKU4d3WrRnVFoU0m9MVvr68kl2fBUDPQT5SojYVgO3Ee65mTmWF8sj/IM/rezv1quUt7W67UBbwO4JNGWbKqlfuTEIErya4FuUPLNVj/HJkQ+UkEC0ZTaKupvyn9jaqRjnsEYeHFqbN6RpkUzEGEVawz/PuG3Qt9p6nb2qA2A04bvX3Bg4NS990UasE0tAzHwVZyzy8L9WDayNJHq59uf5OLu0mp/T74gIIq1jtkC+8kiXcaNlD5I5j+EoryMQuFVi57f6Vo/3C1eEKage8ONFdXpJoZ/9VULwHByF+O6hZiRoaDyc1jAtu6fdLO4d9UUYY8E1iw0i4a1Yh5oBw3eGdFDRPDXUn65WEKjsgUCFG9vuKFrg0n70tYi20TjxOFw9MClOOwRX6ErYdPVn/BMJuMQrJnDWa5gHNgSERivDTs9ELIqR7gJdNqWYxenEfK8otW6EtocVCEQbczBoRfysuJWSAIpCPRLRj9edrtNtWKnMIAtoqaWi2Y25F/o5Dy+4MuNq2YSJo/Ib+Wc8kpkDLjLpqI/xrzF3spEoAoGrPEetEnPcl00PDNshDYIlG4ea0+aFeddw1fP8dO4DimCSKVOqLj59ci/roAGzAK/Tbwqh1vqUYDiTPEsyBc5Pk5nq/nb7vhJ5kKoR6wnby3BDsw1FtPJHfv47jcP3ybdkd1h9BaipyUUMV7waTVhv+NBJACXH+LQ0apMtSK6ilPfRuPW+X+dINskg7DIJSopaa0QVloVMR/Wz17MIMQRQWoa2it4bt/pNj37xkPbBSlcHkzuitBQgXf0CFeyIsNWfbaR85yvNN5DqvaWaxp7sRtT8DsPGRDSGPHOsvvDKRbPVZfE0c6/jSwTLlD3hyvrd4M2LAEtkIm0lpz4D17vM1LyaITtSFIYqAKFwEc2D9+QfcWFK9iJZwPBIibJ3CrjNENMgHIcTmsXG5+7zJOWwCXW9aeRIFpOtbRNoFvBk8AOtrHqyxFQv3XiOmUzsFSIVyeU23nmq/BEVFYyZg9wzyenVIFgKEadE1Ix7ni1psGG4inwR9WhKt0258KYOqickJpjCSWMep+qFSIBzxVug0nAeRTOT53HqHdunIYy3l3SxW+JB+9vLboij+3/IXyWqP6RQia64ojPh1SqTNxbextOU7xwgkweODKZeROrCDz0CdvLttJcFziSPi/+KO4Co+G2fnldU7HqlGsSZO/hOmn+yz5eTrEtsJK7wPwQp6jDzrOsTXcFyT9boXqLsg932bSHV8uUQz5ZKH0XRq3V3X6jw9Uwj7c43GSqnvw2AURZKgeW70ptAWByELYWwHsvjxWDG3p30Fh8P/S+e3GqWIU9W2popEOy73fYbgf4lX9c3Rsh76ZCN9IPyZ+7Yr35kSAwvBRaLGgK/82aeASHzz1/zP19AvJhtqoKrr/qOCEzT1xNZyF6TdLXZMbgT74cvASl9FJMMgeW9RSmATMccSDGTZWD4k1idG8tNTA+/aAHUKaVWgSFMF5/l0zkYJJsibIS/pUpecz9hPnIBAkJ92gwxP50rrCqd7MJ10mALdrWOpBrtHl+tk/9CQJJEj8OAHUbXNiNPOYneBWtxX2qStXsG/d+/DK3uUnswcW+jpCO5NJqjaxIHpst1glsIR/Fo7jl7C/T+Fo4IFNliWsA7brcHxDyZnkF4diAfLh7cO9e7VggQmmKm5BEP1hqR3YYf8RUH7+OGh2vBdkPT0oPTsWthMYVcwZ/IsmYBo2zr8gESyOHTIkgIudLHS83e19viInlRTdnKEhfV7G62T+BOFugvqylsbCRsf9jkMXuYg2zNRJFdOqFoPdHDp/6zC/6KMmAN9sl4UKtBi2sTWTZP++YUwLlkBSGtZm1wNtNrS2/4D9RpvSBlCP6xAszScD6GBk/d+C5R393evrSACIL5KGL0fKh46Wevl04QhTWXmvrAPpGU/mlxxCYcyswVNrWGvZ/1iAqXptGdvaxhzk5rBJS2vTmibf5aiyxHIxtG5y5U1M0UdMdssQzyVy79Zhi2yfqeMBpr/nh4GF16tZhqZxy8ywNOrcujRtoeR2RBAVJXcoWRYXY47iajr7OuxI06uTmSZiJLTF/351hgSwu+djrYbx0QX1K7fMF8h/6fx5o2x9+rVSmKXMyv8QrpQWHG4pG8JmEY7pjqQ9ZU42RfSaN7rHALLezEQPvGHbAucbUxWt0RfScMGSuppC7Yr+tAm3vvh3uXc5Nqo5n9w4IBQShPa/cFk9xME6rXs8gJvQS/hWwo5P8P5rULjHA6UkMa7GKbnYWQkYq1tyIE6g/LurT21a9MBbbiIeO0b13WsUyIVTS6NYRFBHaD8QUhbwhXlTGTXhejRSulFS006ANzMTARw3f8B8HUKDO5jDt4OYNE6/fPGb0/NGdkUyJ6jlY8Q+iY2Uhr1lVrWL+uUDNVUL9/kCos+Ep+fPNhdg/rS1iff2TuXoXffO1hrTxklbvOvLs6kyKLSBkGEfkM25LqUFZWID8boQhHB7WAz9Dl9Pd4QPqoHs6zjS7037Wp0HsFdaoYmwCY1ax/fAzZQBYkWhTrywjE5DRyXf8nnml9rDU2jhHNUorzZhxR6cy90qFrWNpCGcqdLnEh8yA31FJmMQxuAytnotxw+wlpnpxRmLf53hg4u3L3GftTN4MEcBMd6pSAhSMPROiVwrpB8gXz7ou9hlJfQSy2b7zv2TV3Oe0OHggM4wqWkm8iIC5si2HmFjlrxo6HYbHxEypGyZq22VytL5sl+d1wS4ervp4UlV47bGq61olW5OqAfLAaJLMRv63+eA5E7NoVzLjnsfhFfNeZgXDd0EkVF1GE5jpoER92jticQehdOuWCJLUArX8QMoSgsGfQdjYy7yZaOVNA0HlR5iRuH9W1gahWR5fNQhpyRxN7dtNsu6Hiw0KdQl2HJLjkzVXUqIDiJ6AGeDHv8ujZhqm8aAP6PPTDsJoa8o1LwGhCQL/loBrhG+3f7dqBBk4WqZQB+BChnME4GrIGEOMECohkl4vxKJBj6e/tFp188fyZSsgbDSh+2iX5e8+h9MKuAEmH3fawr5iU+wZU96jrNzskKEUgvFS3z+IElyIu9erRF3gPCOZA0ZZ0neQ7IQPcw00mmb6VotY6Ny6wx62W4EQRTwu+FA+OKm0bGofL1JI+rz57/eqqavc2IWUl+D8xRbE7aIKt8IvpzjUHjGudmkkBWKg2xs4Cb0BPluBOUR9JTdrGyQLkFvTUvSIg/g3pttIO5ejJ2g1nwM2KcSxjbJX55+UvCweJR1kR6kcPemrdLvBjF8P6yTs6kB3qCvxG1AJGUD0XpUUTEynrKWtg98ynOfBA1bfQvjemo4vbmYbQcUb52Ftc3k9oibk3e0yy6dk6PtklGXUNxbVNPATixDV8ddDzfo7s4+7DXdBIf7ibxfIvgVfPLdm0hMldBFPQGG6StqY1IJDoWsjlL6sJSsfnQ1qauRPGyTolcfzlCFb35J8k+V7nh70HbXKgQP54O7fuCW3FIxeOavVBH8islml6ElwzSpkqPczqtT0Nzy7qRH0WuosWespVBn4AidTwvaKxczZGUkEe0WMXSKBwkJhDBnwjVUxYr0o2HvF0tsbzdjc106Y8VTrTWGR4RoiapJfSu2VUPDFhiaVAvKseaWm4uJxY2C63uAYY1XGfPYrsZ8v9uJUAgh7YJJho4qAZbiYj+P+XxgAhD2OOheNrhPAavm0DJYGAhXgEQB7X917p+QvqHvIMoAFaaDJTzUedH0PGs+oFVM+8FJc14Rq1dZA6u7k/oWQhooYGdfUZR4G/bOAMZXAr/8nyGWxMW9OlmaOI570hFxK85REhnuDnUisrJ1x5chwf8NCwEttFaJQI7XKbiOrj9eZ+9/UC2ZSFBxqf05JaKB5w10cLhYCVDGdD05hNVe9/VE6R+2kaDF5ETrzkZFxogEuNBVcIjjtnoHjiNoe24OU0NOy9VriaWNcXw2OjZmTSJ0KeorL62QGFKKW0Ddty4kQ8lJ+1XoHsXw35A1kA+Uv2i4HAQP1cURfb4ju59eGLdJqcO7lRIpwlsOt87FjLoW4xD/4an4aslbGKUWzXPcq2NmLfiH/2HZUbLrCC80y88vwXxziTGV4WNByE/6AAnzXtTM0tREXWzuK4F/ZTseFTCGvbih+EHV4Z/fAYQwWsiOpD6ObyBCf1v4ZNBozeZzwwXQtxwOHRAokfVd+dPS8zb9KRjT4aS9iP6Omz4cJo3sY4IW/hrUn2TWkBjuXLAZZVvAxXrKW1rGEGerriUsaOuAgJa6ysMuMEIBpa2n2jYe5vdXmiIFOkHrB7/cPigDlLgYGmrNc8+T0HKt41/RI1038RRPwslK4Na5w/2e2NhcrC39oarLQQQ3daPNuzAQCKtEL9yssFCEXiYIh2Fu78dQZB7bclc8VKRTiMBmP2h49yieyrGRJWcil5wjJsYuTwJ9lgOGIaO0kwntJoJ/M7/Ov2pGFt8b7hqBiX0XQj4GrYpUfhQJSnobBj9fxZ5KgPji1gajkwPnSa5hxQNO502BGZ4DmDX4MT//BZfvAzZ+bmFWcMBqd9dfafkzd9VohOGQ8OfHa5l4onUCgMisvmwI+KliGFQE2p212TPdccvj46GEUNo0PsQrlLgI+xvmr3SH3mlkTOnytRBijf70a6uibe2379XhV9icAYZJbh+DdTnh0p3lq1BsoDd73/4x1Y1GolT4pGMfMMR9c4pzldybtFYQ/8/cmZIPLqPx6LDPb5BhkAnk3Dvv6iXSH868WG3bKiITvJlt1wMVv1zb0wt0Ew2mYTWTQ9QNNoiAX71Z2GT1DkvKlmG07sBJY8Z1LN2k4gm0w+0WZcgv7+3dHuwwkNyptwg7P/nTlztcFo/PksetzVwnzR++Dt+53L2uLugmDiOca+a+5oFA7dexYGAB6xl/I2upxeDmnOeTCnNsbbOKacklwBbdVN42HSehiMMzGWZnrNV3dJ5hPu2HqweTyR5mo5L7kq4qNId3xBHax3f25cP5c5ka2DChRBBQeFImmbvLCxJr1Rg8UNCNrJXfV3QMHDATBh60zcg6d24IhUsuP5emyg7mr5hE+Ix7Bb3PII6oGSJEZLwjS+322CQkT+uT5Xo6w06mD0ozGXtHIJTpix0UK7OSVH+mnVaS5/Uj9qydPCLx29i+2ez6pi75NzSxKPoLlcDkIMXMa/VrBwcMLPfXgW6EdoAf2ELny4Yw8/e+uZIql7z+QWGXG4CX3JHR8xgrll9yaNWb6cbJHcjPm1AfUoiHKE3PKZ6OzJ0YChA6uDKMrGSa/7d/G4HBjaBI5w4wkYhE2R8ZKW4rgVmPx21O3DOcXdAJ6TodktlV+GvoQgmpuA1CjKGFyxFUUqVUBhI6I6FHPcH4MlNIio2bYIgGOSTyBDcioO6snAEgblCpGvvUdFA/KjBaD67QK6Akqh6liw0HYmzGtbe6jS0v/D4unK0UX4JQRXtvaCvtT9RpyQNzz4Hz9jpcuwjsPH831ZB51iLAjC9v1TKYI4Rb65v2VoOznZ/n/jP+1zSa0NH3aLeTXOiLz4zUmCeK9qFDJabB0NMok9bKFciH+xIlj8QqyA0AhveK6nip0kcPc5cHpY2nZuC32/kppRkvfTPQweAb/srvtjDAK3wlxCfQ5269Nz/iANCQRu5qzCI4vsDZs3Dz0VIGbD9AbsTmV2cfOLqabSK2tQKKdTf3JmeTKWErGodu/i6pIAEKpjqC8y2NMjhbiyxRngYnvzy8FgMJqh9wwA95SHRYXnF2PDL0yv5c2semT5wrqesvKy58hTqL5EkbpdImOmjT8GJlJESYQ2k7VEybQtsEC31BK0OyTNmCCNldfdgBnJW8OZODGPwLZFj16KkU1hn6JEuZrO/IimCTGHdFCAuDhwSvSr1cTPkA8z5EyTouEnsfwEZ+BeuHybLuzDmjr16SdZlg3r6xLGfkyJ5OStdPn2TPgGXQY/XnqidxO4tBoji4NIKfr6MUhCRtAlCj5+SGI89tfLChrdR/37A3ltJNiwoB88QqBbxg9M0vNUTdSn3CoVJWI3ldGO9+jJ+yVz7pv8WEuFUSsKrZe76nOa9hcojIplm2HGt3YJ2RAGvcE6x/JLXauuK6z05sv8FFQhKPdR7MTYKyALHRdkV65k0gtgNWb3i+CtzcTFxjhOjFjyltPpdsL248luOsbVH6M62GcUy+PFVSapCNCuU8bDFcRmXVj4cXJ51YWROSBGLhHYcuyq34R7+yYECTF0HekRqKs6VlBEuYmNzkWUQ944USm3xuXvkPzF/GI8RxAZ11QuEWyilyH9oHCYXZlUyUAbY53TbkYBBwItxi4jlg9a1x+NQvL7tjNuC0uAap0y4wii+ImVVdjXPsN+b5TP6rhBLx7NtDQEx6QmajXBTF2VApZ102ivjkNvYxgACJj0Vj+T1fljJrciKqqO5XmZpcSZH7s5g3B4j28bGIBpXyWMxRlXKysActrtjpV0a77jVeyiitlAS5MK4Swhs8oXOxQ+s6RuFZNM669kK/gBIKHFRh53AMNdxV6ZWjahsxJHzlbeb9SiyX0ELGYlz7cxDQLomidukCPv6tfYcPFf0NN0WXOedZHxrHLKwtBSPkhVBRlMiV4nv7p3CwVtcZMKYqbV0/12yO8hK0H3ovrPfCRfOmA3py05frSL6FAM5GxhcjamI29brireUOvEsIbJLnwacz08h7k9+Ul+iYmRnKtOccor3amW2WLSTKP+u7xeVBN3VMpCdF/hodwryFxXX80TuYvZGzwnQtrfa90Mflp93u+YSds4Dxo4h94YTXrfVGTGtfMhMSWRzJSCAUdVbObyD9g8/Keg9qxn2PHsIO1P21PEkL+v/B1qvxPCRm8dDMbNRS+twMytFz9MPdTAAo1X1cY+ucOLxJ3plMnrUZbsQdaI+k3t+9IwnmexP2f37IRZqMjCAQucIDIPkJkG4xGPYgoJ6Hpg6fw0zSt9V65BQSQF3vfXQNWrHujeeKX/obfjj7i2lk3qVbSl6n6FvHTrEFBAG8hCIczw9hCnEfWh8axXRoz1AbyoOAijwxLuIDu4ZtvQoGkaiZ4c8zhYojfGh9yxNRLR9SJRAWCTEIeQPMtGsr0oS86xFIR1pDRNMJ5Y2WuGzQjos3ZaAWRpo9uaVeZ/7HVLR+AHbxyJtJCQX5v2NsHexw1zYxHBIFOHlNGsVSxVNkZH5qjSdqzf5rOtvhsniGdcp6sPFSrYZAYtyrGPi9qAZxT5UQXe9mC4je27N6Oc2IzP0JQEIuERye76J+EWscNvYj+OZj9QdX1jM02gR34EUR+Vd8UIpntxgtWJSiI1vn8UYPtHenFu48kqWaSaj6tcXsVmCsYX2+QNwgwBFMZL2TikheUOM5E6QhfKt6W6cPvWSBWj0chuIQY7yRoVHPqjHr86MwFA+9uPhpv2kQJyBr2yP5ZVGFZ9Vo2JzMXEzZucHTbUWkpZ1EfuBYEcsqIAv5s4qeJf7Zk1BlordlEDBXzve55WCcwyxOJ9dt9Ox6ju0Yw0gbYycnjF9rcgF1mg2TZNhhcZVQjuqOP2dawO4+/BR3uHz47ZB3nB/nD6iFXldVtOpncvhaluXjn2NdcSf5uFna3kpdwWB+t0AuGw0uLj2h2lA4VTiHbttWrrcyRZ2/MCFD8o7YlOH//PcmS7lgibA+Nl3qPrTt/ckr50hue8Qh0EX28TPieAnv3aG1nOqNEfs4wRXnLZNohqIAiFqFUgBQ0GrqmzVupyYrFZU/gvmArAYKaAaTti/DV6zE7pT+v0FoDWsHuAf70yL4j8BxByV1+6lA7IzLjWv6Q41pBEYu5Mdw7nwvUzq52SqTb3ffhgms6KoWtF8eFx5PRCDgvT5Mrs3BwjOGPoBgdcsdkgQOJLSYVpALFZfcoBNwWN+k6vmCqAtSZ2pscAeqU4rsbOzR0cAvgnDF32WnXl8VT6XoTrdReMthoR1hd1yuA9KL7e3o2BeywmUrkofqNO30rPRZZmu5vaCY6pGvCEbdDLkNBzYCAAlBK1a4XVZfKiTTmWCdcsSXKV7RUwoqQ22STIHmiUKxAWr55hoVK7pDuKoQXkfYIdxIMzfnAVKEKoKeK6fTrTUnYjNZRWBNdpl9FkuT7EfgVEZuFQlkG2MvePA3hWiFrd2VVk/EB1RUDGqE/8iwm4J5zP47W2eLNa1RX9mj5jpFztzudIZObtPNEuf1OKeT0nNOTVIh9kk4VpJu1NdjWMVg5tkz4L2gHmxPhsd/cT8eiSYNsu4bytKTPSdko+rrSF5r7o3nfGhZ0y+4ANK36A5UeQsoD0eGkySmCTnF8vy1Tdw3Bq30nYDYX79BPPrq4AeMr+GNWvMAAkdWsn9fpA1OkDfkhrRRyIzGJQQX2V+/K+lyET4avz8sL+chSJPf3+wm4n1uRR+puoD0cwIen5M88QA1wW8288sUONsF50tIMDMZ+Mkn2XuY7CkYfPWshBkAZBL5xeZFM+UNHIgaAUroiwLlbxJgkqS5HEt21MvRh8J4ZAADMLh3JyFpxXOskdSrJgdKGehhPtkc3f4WjW1mO0iVnD/c4i56N0vWTWQFfH3/SXAIyvuTgszh6gUchX1B+SqebTc6znDwNsv6/dMogb8Br/1eLXmYHEfxZgFwrSHWNhLbC+6e7UhfdpSYgEuy/1SzrrjO/FXhpJbj72haOZvItOt8lzmty/Z2tGZ8KVGIZ5KxLswh6yvzlGpEI6KrUTuagQdq18T08zY6G2FQj4SACrIBM4x0pe3wJsu0GSKCWEoekTkgHkSUCdbBtWvAeo/YvePYnjKhcUCOGBckrpMRUBOWANvgBybi95vVfO0SmGy2Yya64n6NN98+TSCUQopNjD4/CNiUSsWwhz5XXZtZiJJbjR8dH6r0f/5E0ieteOqF9kt8x8uYbJTdPcl4C3x8m5F9ZstTnXDcmtEAq3mObuBRBNCwCZsUkaMC2il48hrZLL1cMAxVsk4/IRuzeercihZzP4Lxnbj/tOEvr8WiW9QDV0WB2Cin7hVUKEczjJkAtD+tzB4M2ycR9DmYcJMW6Zl90JwsdglAk7GzvrBeIm/NPxyxshUmgWKa6tOXcC8eMmlgLNtHfgNcHGt+Yx8l20pMIH/vS3xq0LfWxa1kBb4EUw2lbB+WaR5jBNlXm7mPFVxBdNHvGdFZ/gDvkU/4aHlCrcj+HRGAdmWdV89oiVx0GVc3NwjiqgOWtVqhzeCjmM2DOgP+d8AYqjvAA9dKxhEzUhzuUJfLX1m8x6XCPRVzNNxfaDtH91TfUwa4MoSufqrky95zT5406FOHY/fkF1Fb7R+d5V8n7kTBYZ4EbfIoymSRkhNjufnNwxWsuTmUpWM9ARhZWHRCd6SlJkTVXYtIejP2uLi5LmcV+wQlA4juckM51LDb7+Fb0Gw50QKoxkTT0J9K6CntY8QcQwe7uwol7/Z8RkkO4YRxvtw/7Fph5gkdlq8tX8w/A+SFWQ0G4nxuvW9PFmmRwPfFwFydk6DekC71vCPeHnP/dKw0VYY2a0zGH8QfsJkYfzZHEH35cxh+BFMK7zGzVz6nheU8xkxAXxAaz9/26rRO3B8o4B1mKtC8rLBVQ/9DXEgVVGhFdi2MUQ1JzuW55q6dpa4TR4deJt0YDReIsMLgQCRK4iOnadT/1EqMyAYmiy6fUxGBZ1O3FYdusAyKKV8ZbXmfKL8Xo2nGG2GXMSk0EHQWPy2m0xovVR5w/j9RDlSrUsHn10BhDu8IwhSbdM4VHLmEw9mpXBZPmfZqDDaqIaUv8VfNk//SekbIdWI7IF5ikMqsyMjAaVzY4L8Pjw7x8Q6G7/diuNb2ox1tuJHhPaHfs7n98oSe7SDmbNaaS3V3Ja18ex3aPphywzEWRI80JTVK+UIcSAg2OWI9WyURwV34ogAx2JEvcq1KQ/Zvb958+fnmJnVnzHV6QlzE8Tq4/JK21EtGQo5SwiVnq0ydcBpgbjbGPcW77cMxwXSIT2uQOkXr/lTtjEtn3KGgH72G7MWUzSPIewdADhLFZtfpI9BcxKPXmtKaU6MNVPZxcSgbh3OiIVL4FS6QZbsl/5hgdy7OVWFMkFmMRybidYxkO5fs2cg8it41FXfNuLBMJOAUwRFbeR8lUtNr249Nln/eO7SO2j8SGETlyFJgOoHqrflNms23P49SUVUCxiChPtxehqq4SOHWLSlORTPNZhHxG61rYetOnzo3WVZ+pFWI6leCLIxGnC4hLEk2nqSlpPZkdOPGS6JQa3w+GlF2B6BbP+zks5asVu3RxE/GSJRx20S5rnSRTxyVxfpen3oiRwVGtG+HbaPntWWU0TFy8I1ROs/LIW3i7GZ6paxn8B+o2Ie3VXEAEpOjW5spBOz2efN3mwpmSusrfOiYPtzIPI+tPKI5Uj74Js99mnT3QbhzppLJm/4XexoF0U5SBi1LSdvcYr6Xdl8TWaXSEbKVN9xPMqDzxijUybftAd3iuI7qZ0VyIZffxvezhh8gS85KQ14YNLIZA0fB5y/OefudN98oO+6aq6yyHg1+1FDuuVzovnLsCPZ/MxBfYAmwQwb9zP5G+vM8xE23M11JFdF6R5jCxVQzbxNHdKbrlR3IGKmU3GHrnpBYnH8PeuZURbWvF/gO7Yu0aMMs61EPTJI1WEeFKnMWfmbcdpxINxDyKkf+36bYGrQ07128hJJxjbsxa8I/fMuONyAcDqhGe7oQ0EZOt61T7IfpYfTW74GfPSgKJMnv3boYxCmURTi+E+OdywaZbu3fOhqBpgmcoDtimyhjCht0egZE0n3uTlPvEXTGWeBLGKvLldPS3zYjOtfpCsZ4MeiOHW8KV0p1ogvhSPBwYU8D8KFKNu+fuhofKHQEYtxizELFIwvt/pwQnZpLjDxx7C3/bKDt82XmaFjlqoV5bcJpQpHDq96bxsqom5j4KFBpm6hiklQjdhPg+N00a70i5ICK996Xo2Q51i2OK/M9QAoQyECqrUzMZJhwSOs1XDSh9O2/hkLb3LlTOm+GTRX2WuvB4bzqAIL/9e2dJzRUP/yd2E/0ZB6mBtWNMVqzl7rdeyTv0SwYCP6Chn2OKNwEZB7eytRdEVJFBJM6aRaOVHYSzK0Saie7d/3fTsZbq3ug6wXjeiHdA8Wq9e8/tTlLgXMGpufLr+7zrL0nI/NZ6eWBFS5dIwTyrBtuk7/bQQrwf5K6WlHZswNo5wPkbog1RemHNh+unwUtlAWB/Wa1GitD8yTXb//xFz2keWL7/wM/IKAmZ9YtLDNM/bMDpanjK2cwr9KpYM2oQiaOQDyJxUvIO1pmYOCDVZpNz5l6uw09bSkTOn4UAjlCr/yo8xPOnL+5c/vinRt38CtD6OZ66LkWCXJ2Rr04kYPwyQhwYijZBSIZTecLSjPV1foFru85FQwGgg3gL2PCsd8Vhh/gJ6b1w+qxvy06o7epQ/jGXOoZ9fAexlNqMLo9f8e4gx0CnrH99UcOUVmAB7fNPgx35ElF/51WmGd9lKj1CZXCjoj5Auwp+MZb+7mHusj5XhwlS1EAFXYC3eXRwzSfW8j2sxPc38KTh5AqWoI0TnZseumU24glNEBz6PDw4Gk4SHNS1XpNzgXGsZPd27AVPIdmSA5Q3XkKhGk1Lbqv2ndZIfBjxzn01OgGasJIgqda5Io4RByrxpJEEvTPkagiwbMUQoi2XmFagi8/T7f1cFVsPEMQYiDLqrAhj76eAV+y4NxgWnRZAHy9aVMmQUHVyCRH/nqL3OLCxyOVgR59uWB1OR+ZqtUW5RStGuGwdBTISmQ8SXlqtwg6hh2tn2G8Xx2rQfuJhV+jvM/Oc7iwlJlVlSMStPlW4MnTjvffObGtJ09T8R6IxyiYuWNHX08X9+BjW46Owjl/SWfMiwplytsqm+pkwYR8eUkipe74kC9agijrLXueHGmgXupa31FCWUk/+TEGotJqQs3TK9ln4AonphMmV5hH7RZPdX0bmp8j/+XDxNq/b4glBecOaU6fyEisyOHZTW9tHiCDS06OE65mTulr9kfpbZNW0Kf46D20Oytxt/aM4bjT8PkbSYM/5EAaQpBKbFo9DJmuAyvbe2CVUo0tEXPQO1iVYUvQvLk68mNWwbCU91PfQUTZTPRxXC8XaLr0fQ1RC8vxH9J3c7zJozWzzTq+abW1wLH7IyBUt7redO+fAncGWjXQ5ReV3+sBXkXStOicoeChzP/+g/siDmU7Yw2V5ZQ2WsEjNJKsLUQo4kW4gB2KEl68zWTJDX1bsipdSAwnE97wp7ZRXzVA56mbhB2n4sb4tQt1ikpccDWVb6Eh7x5JCU954SC2MbBKkuPdHydqavGci49WoKIwvZtucSJE+Y69wAvC0vOxCooCQ2EHqafEJHOwREiyD0e0TI2C7bO7X3pafbAXl9MdOcdEsCL+TKLRZeC2IpFWNDDm6e2KlSXmLOgqhj8qtd12zLUNSCYjVyD55NrxQ2Ky68/aBOiDPhJSs8+UInIuotLZ3LaWNaCSJO3XQGUo2eSiUVoI/6eDpITtkcaoRudCwKaKUnHQhDpUC8N46Nt6S16Kui9t/N0K4jTb/LFcd69DvwGXWwqW3KxTQ4qq0A6Ctd+zercGvMaFkPkZoPN+S2Tcw4TgX8251Rxbb0kqzpCU1DMpecES/BKABunSDxouJ+hy71vNclvkvAccnNn0jTiO3hSwjVbI9LwmTsQAh6yWhh0W6lG/9BJP+4igsmj9KD5c/n4s0RobI9qpmv9ddBfQgvhYfMYsOk5Z+f2l/LO3R6cqRMlyRC5DtLqhgtlvySNroiAQSdMBNjD6dv2Wl3l3rEWRmjK3Pa2DMZephXabmOycf5yhjZ9suoFnQ9XHUw4TkFZ+PbSa44RGOHynWnwPorVJ6iL3E6/v336TOPFV2Ws2E6p++pQRoymF6GFxAQBxyNrzm/A4R0+foWxh7HrhpOfpcICGj7y4oMxQqcnNx8MXGjbhHCtMhWf5HQxi/6bjW+7R7m8v/oCJBPmX+CN7feKEf9qPGJN7TkC8uRq5iUF7olzeE64SoRJ7nnRU6tFXQ4AHNUyV5/JoE9QgYJg9saoOu/z6w/cPgd3ZtH59PK10xCzBu0UwJJzPye61YFyjc+k+XiRQYJRHFf1xqGmZGshWeqvMBKHjqCa5l/jC9ZnlHD2wFHHtnDZ6Sr+zd/2UtMQ5/+XWc61a7cvpXutc2YuldQifVSNIWlVsH6K7JDkj1Rxv6TrKvXRXUFsmdNhg22DCsI3/r8c/aemXoCGflY2lAAO5L+sqFjeCxYkY9jr9agEub9g/wiaSxijYK2XJ0G+5p98Zlx5aRr8XRY8lkfnRiWo1bTaoLMSZYWcR/0dIZj8m6+VWkBcEbSyv0LCpnoKAOn89pBWyriIVFaWJrh2yykMVUVcWyH2iVbolbYiX5EvLvukRqjxwzjh2O1PDSM5R03JHk+MjL5cIuNhG0flsGwsfSUuS7Vtv+LWTW3jG7ZLj+rAmbujkELOuN8rrvqivwwLClfI4eIxTbk+FUlp7WVpbuETDCXP343VE+8r4ezhppcdkJyTI1p4VNy/e2Bph5cLg1O1jcaOlNZ7vqTemGM4boEpZvuB1MQxbSJfGq9JJkti373bKbzV2mIX6zkQzitXrHO1UaxhqKgAXfb3jXTPWQKUEVRYZ4OV9jfFelrIUGHiMfR22ThvdVjQzOweM6W6XgyX/FX5pcOZei2qo2ahoNrZjKTX0a/2jAuM97WW/EFSKzqIB7W7Up9/nEwevmFlLKRScYHWIQFPWt28flM9p3QI+G5LLAv7b6rBu2iVW9I33hkB6vyEMwCvSTN58xgMNrXwmU1DBknPd+h17GiHBwa1xf6FrlKEg9mp0SeJoP6NbeLxqbrZIYBPEL14kb7e9bKuOoaZ0B9e5oC5A+yRL6nX7/vCZ4hjTUUjtdfPim83X6UGxMJFzI5APdg1pZ23p9H7fVbzB0pyAEv4U+5DCIrgugBuRDKB27MMtJ0l7jz6Y+JybQ0NJsm13MJz9TvTQFoZKmcJz7uqzgIA6IiJ7K8Qf29oFoNz+8AoFOidfYXoCUbZAyf4ybtr3xHkNNi/fvpVYimO4RjuENDp5WoVjETJRoUaJBh8A3MNHymB6jY4t3/KhOWHF4m8eHAeDor3IWqo+lrSXRmLlD6WmFYpmShdD9E9sJ67EwrMeCvaT/8kAXvhP9xk6jzHd2eW0HdOg/Q4DW/xZ4qDCWexxeIK4nlKI538A6+wvNwuHoenexcewyfZ76/BskZM/CJxIHNGL/m/V0NrhKPVEaZh+VZUXXA48eUHY8rcGLA+yeRYYiszwNhHwRoXSPgXqw66E0LRc1upPypfo8XtOOmspsdmKqGAYCVD6Z64lWEWpq3U38IH4x5he0sIa4dfISeu+f7yCTLIYxLFueOXrqzbMmCA56jPiUqh37UKyBCKl5xXYAJ6Q/gWV5LDFDO72nOlmqQkaKHckmSgg5kcZnIwHStDAPfezHrX4C2qSVI70bHd689T+MBMVWhdaYWojcZW5ed5bFOinJGbSzni9xi/1XojpNVsFGl7vbUHPMBdjY92WqQ8c6qtdOsun6CZwZRqMIyslCJ2qsiXNOy3NxQfqjQM+pCRMVOzF3vdByD4rrZXd0Tmbp5mpBydTV39ZvpIZtxvKSgWk9C3t6ykdypLCNp/bXy/rLaUb4BrAY8wJGInvEpe/XRSeC+3/kLDLJtLKfJq115pSlEQrtqHcqtfAEwff05FoBfe1gs6As3BGMNeJ9Da6samtWT7VyR+zUJiL9q05iyibyTfY8ogyc41c2BON/veQ3YcmDFRix76RL9QX7mSGCQSV9ORsr7Aray/6vK49riZMYztTgHPZQ6cwBNt/jublK/HNZasWAYi+VefaoH5wDd6j4kVemTAv0/Bg0ZuzzORyGrDW6cpwu+0n8nBmCwqPaAzzEYqB8w7/6QDnqp6psGbvYL3Sam3t0OJWRJnucqPEyOpFBXMfFD30+RQljh3JOc2BDnyBr2Bkh4qi/x/p3ac7xpUEkRyFHopC6BKV218WWNQsYg1ncOwTDZ1Kfbq57yh2Qyw801pQj7bZqBSnpkfGgyudQ015ASWgLzG40C+7jpn5cQtCdNrz4TfAp8kSWVSc2u68taLqLcFH9xb89B5SKc4ARGHMhKr+IWdZ8UO/dkjftRGMt39ojWRGJbtGDUtSH3aoD51fD8d1ED0bdPlGZKbA3rjoX80E0oYbhLmBTfCSUdE0q8t9ErxrjGb4uvkaA4YvZ0UgW3UJBgwDf2ZUyVdB5I85HXdN5v4+TkftZHytsfU5gAEw11tmQXKeIUALPGpCU4wGgIOrx81xQFM9+o7nzTX9G+XKhG8crfwZk4/fohoUeaxdDvHNJNN1zlU6TNwcgPQijszNYWULrQsa7QvBRCm3kYcUdi43Bh1+YxBV1MQXMPBlyit7uQMrQGzkqPVguqQxqeRjR4jKk0WBjP8CXT8Ss9ozEQ/qVdMjc4euSbcN5qvdbVTB7GMPODelsIQGNt2Wn+W3Qyk4VR2Idmu+iPJ4LMTE+Ss9qJzQtP59i9uFeEuMtPJ5FbtNozWXYEl9uf703W8VL/IrQjxD5W19MzmfAzYdEubHPpB6ErKjRwz8DGat85DKGXmJH1ygvQik39A2smWscNMY3wcIYR40XlwIunYqU3S8zdH0UCyHL2ofzXDKVCIzziY9jhFJfpFoBvpC4u73/Xm1W2JAUnz8wyboT9cYMPLLfUYbWs4hZVm8FfOVYseJeBmiyiwKjG0/D3tJyItdCJj8tKJBzFkgUPh3+tthIbgno3sdT0oO8fGDUvKWrMZAs/ne8fZSYJGwDA+imYCa3b6ls4TzcAoPNa4uekvev9rQJY0xzmJrPWS8TE3vncFxsioFyMJ9ZcnGUa7rgmg9r4/Isfx+qHd+Ij6zwEHMY/bxyaSZn7h2wNc3mD/Mgqyb9GYX+mWtYT75lpbEbJhKs/HtR6aLrHZBUSu4We2oLtnbzxTtwlZnhrR7YxRQo+lF8/SOtpMO6gIg2g5zRZ+uxp6PEBxUrf4M4rjpMiz6t/HTLx6J3mUgh8nLndqur7pbHj4HVdiyHQg+JHUh/K4kcJMheIbTSDqdBWYZTKayCYPuD/VOF1Epb5nSDQMloQBIqb/nKi58kbyFUAEgB5ndqK4Zr/wUtvXfcR1OVg5J7viJ9A54d4AWHVVrhVV0yjAKn0DBW/WppNCMdHieJwXVakyQBGBcVFB+p8ocjLmXAeizGfjoPP/vdSryMEU8/EjCCpsgRtHlgZZQKlPO/jyvgCTIFry0azfTF+akZBKA9Fc5row9e2Ifu5BytXNu6Xc/abOByiJKqe+dzd8N5NmN2e16x85UvqokUaVOguqip6ZAUwJnSGn5G/NW2a8x4k+ioktvLuhTFz/tVK8BUCwHHM6LxOZyXp3hUXqqehJyAK01NQynW3Cqydb7h5uQleXD5GyvQyan5AvR1mL/UK3KrmwE8odoXUFs0Wnlge3KU6SL9NEpLUlCuFPO3ODHy4kdVw1Y9xnpQkrAJOlGA+NlbP7ze4kF9oSkoGb7+vSQjfoyeJN04RiYeizOakW8XacgGYaOIDu1T66z/+nObOg08jBRlKYazD/a+tQ6MbURH45ouA/5cHxnVdhv1ZflfBQxJhtcHcggRAXXqB/IEGxFrEM88xhg46hKNBWrT2xEW5OelvWNe0BvcMeRvGmRXLfKA/CaqlMUVkazBjx40wPkvh5T6CRaUhnTAHd3kagk+cO00cNke2yug+izUpONG7+tJuB2im+cs5gq+/V7McViw9/73paK6eDlLB6n/71QCXHmjy9IzGvr3Klv6Yo6CPs9O8DzdBOb565jGeocVuCVd4EgAkC7bA6oJs/yfmsolz8SgBdPU7tMX5KADEbOPNtQ8em0nEUOfgq7PXZhmMDazU08XrAWJ+VBQXXNhyOHFyATW1iDR9JIvygZuFu0F4T48qYvL29ZDwi11zwgNNNTgtrseo3pZZ3uz/ZjvM85p/rhux8RxXGsPVYLIHG+E/WQ5r5WOjwYYo7BNWvptJZGl2jbsNOrw39lBNkGp/cyQRe1jIDEwNmo1ua3etpvsOWgjVW4wA0qGYDsxti8P+5e3igrzT0oM8ccE4J0MXXgNfr7sw78gWlrBk5OXj7+5bG8YUbAewQfwarN217BF04UeWyj2rWeC0dwhVxBJJyRt6jmvwLf65qeepnM7FYm4arDgDBJkp1p5kq+MJFVX4MWskGgNf0836BarbxIL4k8Vv7AF7M60WWCLA3qEjW4iqPsHzw1aF4Vm7iqw4vxgi0HUzAQnsPZoFRo8Mn+6aU3INYBnkGAqLYpO77TRL5LQwJnyt7f6JeH/hLnixpoFRolWq2q35yy8T0w1OrPWj9ku+9noFrIn3QaeMa7ByCzGHhUU3Ssy7cbH4w4t+lSuiulaINO8rkW2lbXlv8X7haLIYh7TlkmxF3bAHOki6sDG95diWdX3dFlXMynpo8+OFnTHfQRWMVhjcdWpyz+3aTcrxXpSVY3PJjY0IdWInPcjcTGKzyztoVi6sjAzuYDyJd0ykUsSaPB7VjepzOg/W6EOaoUu6bSMd25lmsgNwYFYxYB2hI+YmFMqKjxWJQmjiUl3n2etn4yeE81E5VipCk32NbrMLMN+wU9bL1m11kxEs8VJbK7m+jmf9H7NwQJL99ijSOYak3LVf1JnXe4BZf8La8ifGuCXDMDn4fZh8wF6G/hbGQqBZQr90hKEhfghIGz16A68k9Q/IvGTiUM5YQErkixAe0Irl886ANYdQWcN+sz6vV9v5P3RGWcxo5bP/DNWPUHagcn7LcFesp+y4LWEDOo/CVWrIPysxOEvVapG+VtH21Ree17D/pu7Sajg7NT+InwY2ypKykk+XId+ys5yrH/BHr3YbVenzOPxk3n5JGkcEj4oSv2Wxl54FwAd7cWL9b3L7e+xF0byqN72/OgeWhbi1DbSU68cfptZU5EsuD6VKsnoRnhQJVy7ML5FN4l4kg5rxieTCQLy0hcb32Eb4yk7pXjloZOB59tPQnOGCGAfM9Lz2q78ySEMHZkdxinCUMxzi0quibO6b6BSC1y0+/WcFTEEm2nyKQura2/uLFOzrq0wOQvkFM+7nl27prBD30UfTn0bPJVnfuU9POP2dXPOSW+ZwYWJHK+mypvCPivt03BtuSneXuyjVZ7TeMysVbgRFuU3S9YV+aFKK8wa9FXOtWT24P84AeQFSRnBTSoXYP1eFpd/lmML9gh/TEKa+uP+4LSyL/fFr2JwwC8eMdxqoFexRHWUq47hcFDEPHwwr2fdGGZhDGuMpVBEq3chjC1mAn5FSGRilrJokm2qsSD6zU4ykc+/PgcgH5kFbuj5V4vNOAU8+MQL95Ni1uxyfxmU0gZDycgmRzQliG/ZKyKF7eEVujOhD0Gh31Q0NyVnk0M1uBZMV0/b3/vDOVEZCGqBg391VSZ2ZQmLRRgo4EQsiyg3soZRerxwOYCY5G0IxTmiBUFKNe42QMOAEVRHPl7NA+E1MfpHXK+7954U/N6ufzzgqKiLLXH8T915Ixwv0HkGoRE/hLcy7V2tInqu6yyxlIj5a7rljEpgIzADa54L0ih281zWzXKAs3MIWS8TrIE8qKcqnyEshIbeckgLwcBgHb+0d/khSiK9Z/Yca05afgzG8XmOedwHRoDsDuY/bMhLZsEpbYVkEGLx+W5CNaP7p4OZc2drIAv7FDOcUJw4YyESbAwVwQrM5FORed273gdvyieV1Ml3o6SQgAQo4OvjLsE2m7hgaFhmkML92oU628cB2gQOgi6GMkql7tOt0QwC6U1LvGLZ++27QRItsSUYDaqy82e5ILLGZpxlI3uE/Sznn4XzKb8pG3sTk6bVWCWX3QmohrvY7BamXRIlfVTX+RLPWkkSokx2GRs2dXgk16RT/+AEZ+f7BULGpWMRPQ4j+m/7Ojxdme6IyWTb2yB5uqbBT1ZpNs3cr3YYgHet1aZaHf2FvCA3r9yzToAD2Ua+LD+PewK2Kb9p9tMKuDzZtzVXUq2OyMFiGbwH4jobqEjOyiq+PtL6RjdTJpBUhQmscvXXxRQPXXZgWibcljtQonIAm0pFdxNRTrOO2xD7SlCeNBSGp9S0JmRVBAoYnNjNfa3fZ48JU8wtmVkX5NjL7En2mYTZaDzOaN3VfZak97WnEcxAVODYuITjBeK/e2zgY+ks4uldLPGD1GIF41pLnDqzERtYT/JNrSc5hiXl1dlbUI+Po696q7OI4uJnA8le7nF4sRr4XvIZbFiY91k79mIU5n2s0KETb2VzU57sO/bLuDSRJQw68outAZK1KD9GzzbUDzA2XHOzKolo0V/Q7JPsfH+dvG8pTTybsyic/j8DqLFC1Xz0x3Rmpkb+9H//kX+34UjVjPyd+P19t7lbPs+Vgy8uPcRqmhkKec4pnGMez/ZwtPSPuZC+5Al3mMiItmNI7pAtLVTCtSClwmh0JVtMHIe+AJ9jgTC1dGYjRZCoPuOXIjSfymandIgmXbSVLuLhHpbl9vvQjU2lkIgj20/NaT12ymDuvfZI4L+HSBZQDzqACmFGn3MvBjz79/mv+CHvUjRegxtwpeM553N/5E+o3ByccLVsXKnVaOoPptC8za4Rg9Lfq73PRTjPMzH1GTRIEWuFr0DzMh9T0ga4g1uMCVhaZWD9GF18x+7AZ8bJeZ/f51ekGKHlLQYOZvCW/6RpmPHECSsqp+pl6tKvrCXr37AbHbCzFd2wf9+2ykY+/HBUNuNnZkKXVuxLGTVvvEK/crsUKDJfJmAm45PiU3/RU9jU1gMIDDlLPEWylpvQMR/P9AA7aQ/Pxer74IPhZKF5S6qd2U7diTUCQgr3JS3YoaW4exTbrwpuLMtIpSt4gbtsxWBiRy73sCDGR7rHjmJAbXvzffvf+fPW9C+oIIL5CqmmcjqN0yPnvTSynXyCJD3168zlSLHLQs4+efRniQqYPuZoU1FYx6+qXIhEK8MgazSQovZU0IQn3Cy2m1qgJx7+PTn2F0CzVN4AYoB/2uU1hVBsvKNlQIQsDru4EWYFgbwiYnhQrcGFM8IoSY5gw3zoeG5JmPjZVQVch7/B3dzoZ52DtatoxXEp61RIPVOXwH6ezagQBeCWXJgHMXUcGGNGGAe8p4jiIDz433MUabXOVAMKUz6eisOOy/J0MVXwDL+sCZsUJVQ/3qd+1BSs0P8cp9AjMNz6rIrfGGmNOo+VbTA6Y17DsvbmHnStHkG3+AshBCwUMsKOMXoZSPTLCaG13kzwk3mBw+Kipvd9+nBdZKQRs0xKyQyFHLJjHAaANlAGZ2E8Z0Nzseq4MMhdAzZtY13CQo10IqhHbDDl8n/Y8Y8bjg5ph1RbUl7eVBmdPR0sOAz0+8wN8/Y71KfvnvbbkaBUQYjRp9t0e0TM03SKADW/tLZW5mqyZKXbtwBWj22JBpOp0s2jXpo4wyZGAIlxeBbIVEmcLYUpYcb2JcMszo2RZrmmrHQs1CWRqNnA0troLGcIJaltqeFTxUwkxTYVLpviET0nMwGU0bTwAAPG2ZnI9rNOAF+WZUC5ILD84Hjv3lM+v69RmMPTQssBwUwGvnFeogCXNqaDEr00pc3cOEx2YABAMGaXu5mmRa+Equq5abHAFZ4xiHr3U7vXrxFC/uLbhBsdl0A2ASJ3BLgnwpvUDNB0j7u9nbnqAHy14hJyan20M6sMNv+PWQUthKwFGYrRKuxAYjLw6MX4/ZsOowh8lDiakCcQ7d7MviJPCPa0ENvn94FM/sVX2rZREYNmylhyU8qmCszMAVjm2tHI4/BwKOpIR5w0S1nYmZjNM6WmnD/HWgwib7nCpbDbLupXC9Da9318V9EtXF3upLalGNK/9/3m5XApYN/WzWO0C26RCsAbdkDa1uIFwCt9fNpCsfcvZ5WHUbkfWIcLWpKx1UM49twebtODVNRIThNxCFgBP+1L3/Fxr1LyeGrX2qLS8uj/seExUJYZ47vpbtO806Jv0hpPZVglUlfc2gpAMH+yF321+GL2N6xtMCCAdjOYNI2RQpukjFP/mDJFRwTTlK4i3hqCpEN428bxo6OsPwk2gzrHylx4Hb/cF/bl9O7pJLZgfJxZPRzxupZJC/gzBhoNGjr9vCL2iOdhtfIGtA/fMNxFaUIB9MlQQrXgIBe3LyOw8GhpjaZFfYPa/anJAMTmeGLRO7mSmpraVXOiB9P47QQQJg3nOw2ovHGOwMmxGJB6tHXLNciOLLua1diSNGX85wdU+ANRgKArzAwKtPcZYJyrVtXAJqkOKxIBTfuUc0NUinr7qqEe7RIuT4yNsntrY8kKXThyiTE/TaNRYVQ+JkYLI2JQunfM8PSCfQleXwifUU3j7vEvDszpQbj0c6xtjvoa6VQWT5ZBTOuiLtxJW175LiFrw0+F8Josl9pQQS6DNZjUi3aBJdRrmzXOwHf3LNju2wum6+aJg0zH5gDoPEx98lvcvpiRv2bHkLSsxe7peraUd+xKhBmn22sKT3rhsoYJzSq+ZNHq8gYkuMM81EorUANXSZqGBga58mjm8vJWqSFhBPI8ey3kbwxA1VcQVDdxhCWTFsU+5wLv4jIdiXMVH8RCoYnuzimTs9JN1Ky/8MjCI839Ml0f5saaDnRTR5L5allUUYm9+nyMQQ0ozS2QJZCjqPV/2WNjeSjBlXf+dBa0rmKJ2lzvbRBHLK7SquaOUMZ+D/N9j3ELbd5YbTz4F2XAkLxZb6pB5TSDyN9rAPAwQK+n/ggAGf4BImisXLc+BDgXHY+bA3HFcO9LCAvbwzpVsThULqS3vLkeo5+z0WfAiEUWDKl2xTMgnh/CsBxhq6TU7cavr4ZcPH3AWe9HoAtUROD4vqOFQV2461Zp97yD8iFyWF0YekDPFQ/F4wzKFkO2NWaEdk9JK+Yi7I+2y4jVMPMbIOdrgJVweMp3H9sGkSlM/7LY20wvuYPR+8FIQ8VhUg+QeRoUwdevS7F+Gow7RZBXxKHObTsExG7up3S+c8nNgHXCCINv1T73gS+WG0e8R4sBuywWIz9l90BOJOh4TsYb8QTK12WpmxR8DoSVde7gEA1nEe+7LRIKgYx3eL6bnJc0xB2s5LLlxUKYnniwti02h2vrPiX31TuzeXTb400nkHKA3HjSN5CNoxEW9qArDUNTT7Bo28xeOQ692M5v/AqoJBS+rNVHQoGFeVH+lEr9mSrTqNMIKUwNmNDrwCa+Av1a/fjjPxg45+h6ihAJ3kJkxS8Vkgt9UbR3csFkq5uWQzA6Yt2caaOb0I8S933fQimA2mFzW/sTqqbOH8pa3f181as9YAWRFpn0puSQKiG868W37VQuzSV0XbmFpMj1gd2/oZXiJhN7HZwdrZTvq/tTzz3T7FRvWX56unHgGxuVUlintLk3ci18srbB8ENrpQZgD3e5sFuao5qqCX8lSzpfi1izERVJjkqxdXGRtb1reWXzVO2V5axMHy09lteF0GiANn4sKkKEIJH4Y28EmOmBULTgT/pJeHE+xoKS42dC/1Jmto6xuk7j+LZWFJ87CDK7M7XeatY6o7c1l7Mwk5Va1j8BIq/b7f5VyVTAN4q3SocDUpIm9UgeTjBnl9r6LBfKM8ZqeaQMsxFSPCLXFWkkUGJpmRTBOHKR/SLt6lVSnWnyuI58weOhRfUMHuf6qA2W8gfgVBeuAGMRkcuYUNK4u9cteDca6+zn9ytd1EGO/0M41TLWhq+fsxud/aJ8tXhF9WHUT5MuCJI4tNpmJ8Oez3aDuFCRHlGRjqSp2INAWvHCUBQwoDbrDaE6X7SvopjWkxtSkRqkgO2oAjFkLacF0yrGVhHFJh8PZhcHPvPi5WvETfT68zvxlEqRLwNn3DYEquEtLO6YJuHl85Tt4OxzjNfneQTT+m9arEjP59xsVrP0jMp7VlF8IoHDk8FNTm/Ld79XUFNRgZ80avVVxg3kccdEbqCQrq5J9hysMgqskR8E1oc5p/VmeKGZnRw8SFz7Iv8I28AMnIgRlPW9G4Sa5qakL5pPmjYInIfOvEKoK0hIJXbWuNWQsjxBVEIj/Wvuc1DnzMVjLqCjTVyU35A74kek4TjA+EJ0vRbTbobfUsYD1+aD7cogzpmo8eH9jiEqD6hYnvS5Q16c2g7qiascuddLZWcEaqzW66JKlqVxCZU9LQrgNFpiPCsfIfAR3PUvlJUiIbXn0/iHmjygu0ibt/poyquU6JW4f4ejBLSU48fZrv1eaE9p3jvNE9+WHu8rDSWvUTXTyOomdJqObsSkt4lElur0Ny11GOPHa7gl9odXDq9YGxWX1B0AlYTY8OGgRgwyzmtcRcHaHhqNqp5CpYrK0w0w/9bkH/bN3e0tZfbarIdWPZdcZmPqLVj9S2rimiXTn0AWGcrz/66wUEciOmwHB/fAxg7B1rD7QXWgzXjZ/iYGa2B702zyYCPOh80MB06nIFcJEVcN3aDyZQBMnSJZKinXfqQfWUlu7/1OqsSSTKD1v8vgMd1+VcrIH9E8ftQaG6p8AbslfK/1Es2Q6smV5U3zWNpZmOhdLY2WaVbC5fGxUEz7+P/Otfr3nhl0xD1VqQFar/8ZGhEanwxSow+0knHQ0vs2i4zoPr0HPBvhWmHAwmPPVjIyhbOEtd1r9Xy6vSKpXgOdMrWH0kMryU1ZYZqXObiIlBSixfxFDZLblDQH/Pm06bEWU2512duFIOfQVtQ74S5JafaZyd1illZkuE04IK2T8Hi+D7vKqu+l3kxL18k/VMdcqcvuidb3szzi78KCF3V1VbtX4rjc7YxwzukUUBqmGkXSZeDg2zJQcvG08ACxzTtKjlI6KPqXgt1Z6OytWL2PU+A7NZ2ldwHBRYSarR+MXAbYthzAo/WhHHSXDqAQAQyU9QhaWWUJg1oP4f3Yy/E/3KdQFqCKue0ZRd8CYghAbFbGC+02acQf5djuy9iW171VaWX7ALRW5RYuid3Yotx6PDosOJOCnzvvDCX4KzYCgIUxuHWK8lWN+m28JPLW7xsVOOCe7eqoiJFB8HXypYW2KvJxM2e5mwR34qWuuE4R6aK1AIUXDOwWqAKnS07Tt0siJGLIRCDyM+4c9mVbloC6d+K3navxc4QcUk3brfPIVqqdq3S4v+4bBkriZJfBOQQ7alELxlIgL0MwkxzM0i8WtyhKcFo9fi6ALt0LchVpwgJPITgeSnALVg790gsr39dHf9deetwYxu2OOTqNFKMMli+FSFoflSMPCqv1UCf/em3sd3UlXfnHbin8NzZpVJISF9U2wyO03o9m+SrPcVKLZdU6giFVdW1ymPAYFL+aJiDOqEcf0hIjDwPNQNVZd2Y8fS/waL6wqrrQb68ox+aFfSSjVVYgvRCak+C4T5lTIHCSEaj/lti6Ow6DmAFej9c/yhp90jKLmekSfud7dhYa+nuq4fHZbnS+c86QH4VCj9JnrHtZmEVQLz72xdNql/K+uYhvdbhEak8C8RvAc9kgAarsBDYU/NaVkSbkXlZ629SlsPOQIfh5izC2q1+XakyKXAqPPgpvVEZZ/nD3S06BnYr+Zu1+Q+2dpctZtggOEAMS2UQf8hp5uCjgJUl5+Wh87+f+8uTAyFLwJCcha0S9O+401JWu7i1Wu4kQP+Xdye9Ay2X2tnOzwKVO5ER3QKuQLw3aU0jLPK5wwtZS72XM8F6QPo6fJiL2javBdtdIbHHr2HLHV0smTMZAfvCXQcKR98uF7HFz9gvtPxrJoJ7rj8vHmt5DCyR2omgOnUeBRCT0/DJXiMYlO+C2MpxI1L4CdyXr+UwWgRyRw0A3iNN4fEr2qZYheP8N1EwAzlFT5nUH+eLuvTsq0QqryHoEI+HuNNcEB7TcC/cuMwpqj8LZfI+92ix0w8RndGO0bJhdcDQ1Ex8MJwGohKsP9iLVfzO9Q71hOk9BYN6AaonoaU6Se+nJYHaxDi2/eJFcV3kci1xLMMh8/cEQ8Z+t43fMr3xvgVcQ1Ok5PSWjkSeX6I0/h4VRlzMFV4apwcijXlG4zpBkqayIAlY0c7eTAYoj4xNOfVEWGUg8LktYcZV6co28KN2nlO8eynWdlDwwM0rUyXnYdrhyh8+Qll/WOUmXPR62363cEQ5oiCeHgEnTkGccR4G6PrXb6gd3MkgeAOOnucC8GXpMDdWKDygertssbpQVtyar5gBkdzbQAUE/dDwlyvrnuovrMelxjB8nM9tyHTp8qoHZcRRt/dNe3YF5z2dYg/lDazdSBKXZSz/FMcWTYF1HhjFA5zN4IHYSgn60sa+3qJLSquAy+Nvv3kmljHmmzpo1Izr0H87anu2qSWK5dhl9tTYJLsf+V2mjRi3obCFx/3rLYXEcItKrHD+r6ZS4NPbPCfcins9mc8WdZfHa3ujtH8FEn0loIKFFvyLG9cWUfD9/BNPRQdEu99JwDsLoDoDib8PvF01JsxpM8Dt827EepJimOu7ukvrfvoznNAcpn29KS81zcaBu0qlmvxm85Z9i794vA2H4Ea9lMu62uTmFXknWCESA8PSfiM30Ojxwag2yfCROyYh8BsOAyNAj8+ms3h3tNBNAnJoAbOO7R6T30t/eM+OECFuiuXuAUALRxs39FIHEOKMLWB1Tu3Wqqc/kwrMMcZjKcUo8yZnsOEM8BKEdgEk4Qkxc8cBrwtWyujLE1GhzJfUnSDeBFrZkaWaPdXQQoYxEbmLaSwo6nTuAHVmQAfZHm/2ySFPAPPQL7dxWqOH5YdZwHm1GAEDc8kn5hhLd7C9b5+kxo1v1mHUxBFVBKaaJm25cFNsyWCA+X0xjwQ+nVknHaSp96la1eDjFqfZNDp4fXHG4XsV5pJKSbse3fqDJ9gaXunxFbm0JRr2heKp6S67gxBzNABGj5mAeCXzGVr+DqKF98/PrcsJYjxHLG3uasXr2RRH+J4USNPIOVnFvTUi4uf6rTYqNx6acR/8Y6LNDeR/wy5h5DqorG0a06NWUhJQt3iacxTh3HS4s315AwWD10AJcb76sic6OxMq7hyWgoRRViXdmdxiHKaTLDgihOTAJkmH/EGG1XbWoN8y2Djm9pZVnDYtmyq6gv56wtBWc1FkrN8sXLWzcW53qLDCtfPoOtOfMxk8RRPbe3Zn9PZ14SEJpvXWVWZZ18i7u4AzGG6A8HTItIE7hz2GduvU6glbli5b+y8CNMgx5FLOsg+3rXH2pf8ICuLzlF4mEgidnQSETtgzHmkD05trTPAj1NwZs+2f1vSGcV30LObdsHycT/IlrL4salamjhN3AQfER0WoX3qUv0FrFKrx2F7Ks1E0sdHZjIBmtg14s4Ro05yjo5AnW7DHB0nv5uUY39psBluyDIv2aM+TxN3MWA+hyTiBj6QstOuS9ctqzWYCwg3N1d2ZZsA/MCHo7zy5TKQIEWtKdJG0ukut/IV0P71Wu7LBFwVff4RIfP0ppJciVw6ZOFN3E0cmBDM88ESOBE6Aggi0EtLIOEQKIZHyQeGa+XBDNkrzFkt7rFgExwuKj+kEVXaf3joqdoZ01FLqRM9Hx4IxWDHngUeokPNWU4cDCT52E8PA6PeEs4l97CnxT+Q37Z6b2Dt2BKVJJfNUQrFGfs1q2WL4qelH00a7PlymGmYB0Vdf+Zi38tumUo6qDtvCrJLRWNmhomzR6eOLusoKJePDZ5alx50LmfIlQD6sHx2vgUR5ah1fmHJvNvC7pM2j7LBxLKgf++sX5DGnGvtRpVC6Vnm2DVaaWNIEjHxqxL0ph4yPMJgY/gRYhkuMKTrURSICq6ScpCtkcNrvBS1aqctWx81hCTlniJef+uIaXMtjVT8sXnn4EmDYuGwDsEtXq5qBdL3bCOo51Kz9nSa1ZQMATVopA3h5e3f80dACdAieEy4cBwVyK1g4ZqphNbfIexDnlQ7LGffoPicEx5pPMFRZMp8Mr9Es2rd+jpX7xhiHM2Du6M46D1HHKo/PS8UNgrkYUHpRxnlB2iKmnStRtQc1iP8OLDXW7C67u6qR8PW2l4mWc2dO1hluRltNKvVYj0fNJTK/DitUQo69DiH0KNW71CeFF7jj1XbuPTLN1oV5NkdEeaDJtB/KIK9osTXcteoQyKGY+oQR6gPqCbXrpj+WvBy4Ji3iiof46pH5UlcBq6/IbtWodgn1n0e+cwbcNsiiXkXJE/0U3fXHBmZIwgV5f29uQTcyb1XBg4y7gcneq7ZK97kIUZ2rcYHEv7LJcRlnjKIYL2LCM8ifoWjEAKUelitTx0zgJ15iKkJMu22Rhry8+uJpftple3KitUQtXEXoZMryawFyFbPGxmT+TBLofJ97z5W750b8ga6tB7Xl7saxCv58YK5t762xA3nEnvb+7PCCfDJ2gJIf13ZkAcvOGCjO5DOuzJem8Pn5MP3eOBJXhiJspCb8DnJivoYN5YP1sko72xHsl6cCM/9V6Q8hKepzLiFGoO/1l+GTcSxAL70P+b9FiNVDT8BVCvgHBSnmI9MHkq6oCeQ6PAwpV6Cv9J26OIfCIiIvxz/vogtBq6Hub8vgFJYlnbFauhrXHRK32O9JzavyUBQhO7gvit/31F/y9/6NTd0K4ystbSK+Xj/r00YxcGH20uV0dVOSjanxmLWQxzikeiDInm8NVm6ftHypn6M14DRTQY9A3jg3YM1OsdJH4LuTf/ugJXMunTcXD6hMbMCDId4fa2O7xwsEYPq/41z+2z44NZmZ4/VPly3QTPEWk4YNvh0xKzpc73vzPmKndEynD3EmyuP/+CbR3Nr1HapORuCTsB+tXThjf3Vo5c6nuxPJITUEG09CAy81B6hKPWDhnIxV1rf6rDK3vRezQUar1sP192Hcf6fRPoaCBN0q+BkulYM27j2KIpCqKnPDeQ815luHo9iRHPZcos1fY1W6QELVL2S03kLeKLAjoRK6mioiTT9YlQ8G6p1oEBUwW9gAFVj3q7W/B0WQ5bW4phEeIVJ2eGGNsQAVjx31HEVtuHupU/FoLX8LH2cbzDyRccILjHB8HHL5DX9Qbonc1DklWgNZeGWh8+ndB+1NljEEykw3LPtBIarrQS2nfYE1EzgH9G4UhEPTuOCpCQPbNPobzA4liawsOKCUXlddwHFs4pFbuPlS5Ni83JDdi8soV1lT3iJQjCSrCOR1m0FCulzbSWvnw//nGqIapqoweESR5tBgcQx+tu233tCIFppL5Zd2wGXg23bZ0smAJjf6CHYLKmP3uysHn1o4JZn7X5rMmqWKxQaOz0YWL5XUs8aaQxpGSAwqtLuRGQp/Maac7BSDFFYkVwoRxx/Lbg3w4Wgmt808ErpNo2b3RRd8x9BACop1bDLyCxzxn1nNRy7qg/9h3w3ZLPiRn9clCYMwb+Z3PZD+mec76C74d/i9MZq1cbInWLhwf5baLgFyjlo5fEgxXXTllSUaDld9z3A1H4PPZJD/3nizvdjxuCpsY5I4snHqXXyLNthsFr3+WHzSYzJuJO775tJP0JSNka31lx5rZwIx+gtfmJVmuHXTTiYDGTD6wmcH5qHa8mXprQuq5JQvycZ1A6uAEOI2ZqOwa7NI2ol77XhciC/+Ugf5/ZjhDkS63yclDqKmj73qe3AEAVR3P2UCeZYhFoQdckeRz6j0yKX2pIuQTqAzdhpnNdRDrpdlU/4jYiE82njqq/TAHhAABbgKF009QOow9S2f+zD8B3tsn5kFVvfvN93+D1oMbJ6Dr2XrzTJTMvQw5Bp2Ed/FpINWcRY2UaRJ1J95uobSkXvketOeZQi2qO22BeDh77zdgudL0Ah9HI2aEgri8gpJF75s9MQedy9sMgV/FKczVFTetAVA4nJbVZrd7bTaF0HOoJqVy2yvmwe0lD4pYBW1hoCSEraVknl/6v/w97k3gYDXEHuAqVu+EJCEXe3PtRWK6Uoyb1Qawvj6vyQdTSma9vvcBAL4iVfQL7/+S9wKD6W3yGRpXmHOkzg0BoC1kZ6ygAfkP8dyfqFQQ/MRORVbJU576hf0v+ErCsk8XzuQY1QWWpeLbVSjW3AdqtM2D/e5plEbmyMRKpRbwG3RZ2bx7QGPehrRptnLH6c+NlZ6ucyUhAtCxTGZLUhMPHAGea5lvAi7LIoLIPByDFEqUqSYL6GBBm3OAFVmrZaElvSUrOMNJcuYx0vFq/YhnejccM69lm05GNWMTuSwUN6R8Epc0nlfcPsSYJ4bMjFr/YrxpZwefmH7Mg8TnSDGH4i/g8JpVGTVALVVL6MRLe+yrub46sGYunmLLJWuPRClJedI8EH4ArIcbu6N5Wlj3luP1ZWLGkV3tRho+06VLUesHj0Ki48uHlfBFXHbCzD0XJTxzFlWQn8XxOB456wjGPFTZypveeZA7UG4j2Nb64a8UP7FVIqvfRrXlL1zTJlErMdMzG9FRTJI0UFZ9OBqB6q9Li5BxZQzekUw0RD2pshIXlO9n/lX/pZT7ZEHu38B/z28htVVLDV7+469wwX5IrMw1dSKTbUgOMllP8dtrtmoWOQMVX3CLWoJwD6juQ9gYozOGwzZbpKiOTDb9HMFR7Y4ELyQPpkU1+5Dco91gVYWtzMGCVdRi3Fj1G67+x+/dBH5Nb2BvPgL8QsHqHBI7MXNP7FrA/+wCvzfyn1eRbTc8mlTjoOhLZvsCQd975zCsPZfopmx9Sr9Cze+17SZS/Q6Lq4QA3H3EC7FL7yQLZub+uDvTP2ftiD545hRoSpwezSQnqafaLgJidaHZTJTEao9csQtCk0ShtZ6dheq/3W61xQ4JGK/HGNIAIspASjvixi5elxLdkBpAXfg+UBK3QgDImgsvgR+xmnF6DRLn8CcNwyTZ1Ku9mq0DPCNppsGeBGG6nGEXcioKO8CJU5z03uWXo2iHeMfs/v6zHy0E01rwHHa30AEGsHXex2LxyXXTBum5/GpKJCrAM1zqgtclqX+hI5MFGJ2xR8gLZTKvJvXuywN7sp+vLzwq8iEvl/n1jg/PwHEZm2Ns8efSkguYv3oN9hMV6m17jINqZcfozBYwRL8LFO5ZLEUwEngm5I4GMVKCReFz7lMJX4WfsmL8my9kK1GfDRG/WZBP2tibzDFTlQCwPXDdFI2rAGfs+ajBU9/0AlO6/ROHpjkwNEqnEkoOmLsiMUjN5JA5vJEufMzOeDMsnENeJOLwWq1mFk1wg8pBWkM9fr0DS1BXnjfnnFKo58OseZi12BnHtDw795P+X3JwYoD6jcOv9NWbe4eRnAUIzt23g+gunvlOlBUkKi3JWHHEeEKwOentojqw8+zQAJlysokbQ24qRtH4X2U3sxrns2jeCoStVrX3tnibfrkA1wbhPqA5SFVrflwC75ZNMDzKzRROu+3IxDLJqojED5QJrWt7ugWz5OJ+2zwWB49f//jd//+Mtf//jRc/tPr88N/QQJ2ypeRgg/22JjOqEE3zFrGhKRk2nxhM6BAxuge6PkTJam2i2nFYeo1Bb7/zHDLxf7weM5vjoQ6L3HvBaiBVqCMzCiLjlop8o9p6bwfK7PEcQm7rYDkplKIJemcCoxtjK5m+tbsArSr3YJxOgfCli2+WbMtut4GstdQ3Re0XqKMLElHjJ8Gnmf3lWxB153ifku5dFCEAa9T+g3Avsor5UMd/hCJprcDw2U/AnnQ/OG2LANd4NVH6WNyEbvRrSq80LYne+1PgOG32DjhgfoWXC0W1HhPFXr7F7mjfPewVIYQSvPmMtWQXDToTALJ0kvw2rekb80VQchVDAFBWkC0bTMLw7sxZOQIgZ7HQYzTWKltB3DWWD1DaeDigPke/XToh3WLdtu3XlFCUdPZCsrwYzDIU/Hyrzo/A3/+5kGxpkJeKXI/dpuO6itmOBaMFaoaxFyd0ZN5MqrGNAx1sB9Z+R+JWoxUJraN2RKLAhiZiDwSx19xIef2qObqT8bb4bpGIx28NtubIO49HStlew9Llxti+6F2CnqoyUaLJwR8E/wJvAxxOqyNbnlkzyDY0KdXXSOcJ16kdGrpjus0pIQI1PqEP7zBqWmsTbWlU671mzdP4coEIdjQmxDeGonfKeJIuCLftAS99OvYAfbrf3TxsenzrN9Peyuq4K2EQzWZguuDs+1BZV3ICXdPWZadzqpo4EeF5kXCTZuuoFfR0lzB0NfIkDmJEzztxLvwiuvB/lkOLpQV2QXGTO+u/e5DiEtZdGbgoKo5V8SwSiA21d6lmJe9tIWkneic4ftq3bmmN/OejdCFarnTEEM91MB3Ys5Rnw3qJJw7e4MPhHUlOoDC5McMe3wl/CJEBOFTtEmlKEVzzBzW51MAO9Ckih/nNA+Cu3AQTttXZEsOVP9NjN1tWgmyBq2jpPhJtJK/VhIDBwtCMjyWZ9od8ZjVUdo9YjYjVuOWksQCnvmGzDAskpFSmFHB3iuS5Ka8tc8t1S+QUtJwsJMSgXXW6pfxt8zI+T27JRxiw/SGkE7zuJU4Vp7BygdkjaiZuBuGBZTU4Qe9/df/sEuvXgvx5OqFOqTJPd/tWl8iEiHkFVJl28ck7j8b4dEqgOf40AGmptL909h4mzZoCFk30glr2bwpljDJdfwQPMq5pu/AnuzC5xBnLwbv7gu81w9QJUTHOiatGmsTLBEUtxEbb9hS8WsvxH+70nOEYrbfONsQlFsLRbQig8HBctmGODLgqLPccpToD3FUoMphUuxuS0D9Qevsfe2ouQm2LsRSka2lmgeIkaMqAI0wl7/uQRZH9cKE1WvH3Rf+VRHV2BjrmwT40XIxqth0SxhOSMd/agh2eyfdgNgxh9xkzEmJ8PcvPsH2WFbzDucDi3hr36o10FNoRHU5Me73fJW7zxoFz1hwz6LV7M0sS1Gzt4/yf9aOeuhA4Cwqn2byf/jEtrvz/oSbBwh8VbyAez4UYabF429tQ8N2ge8a5go0e2aY+rCaY0VKeWpsd8piFTC2p5uaa4qDj4uCIU3qcNp7VSYOT9jBFXoVAiPaozjRlySVjrxfGhcDdqL/NoENMWYqxFryWat5uroaF4aXSkxlopRSodZ/bgG/kML65CB32z3DfNfDg3wcC62eTUKKXpBcxO3zHvQ1FdXaP4GucOQhxzqzAIy/OKB+fV9wjfDWIKhBZiNv3la4p+3dgco/JWOmQjIgnqVEagm4eVPGWNtAfw3Q5YAuzYc4rRd1RlmUbCJxtk19P2mQsqiz6S65rkNqoPZNW/NTDE2/S7344lqrKWpv5X18peR4xv59owtOY4UecKsuVrI/Pj2ZYf//NCKt/lwf9zW/J2HXiNQtYC8RcKNMBAOtmTQA6iKjB8TqkwmsLvyaDD9JWy3U9A6zwqjoXALGO19sfVdS75wjKJiT5pYB7UKlQuJwepFjGqu9i1y/ACeFQ85TDD3mVc+5GDXgfDH2AhfAs5hy/Q7q6l93yKfb/d3GSTQCTV9pBvVrpAQQGMuSEvUw9V4zqly/Kb/Wa+MN2jKsTf+xSTfokSFK3bp5IxOF8iXYnEZJaCUraQWTxpvhociBynPZxJi0cd1rUuWjdiwDPRAf0M91Lmckxt1jHYCtLFKahxSqZrlTpinvHG/wALGCvuK+3RcIEh2Xd2ImHLiDcgN8vf5RNPMWrgHn/5wdKOwVqMMLH7EL5wSUjjgaUgFcUTxy8FzaxgqgvFre4zY+BUnTStOR3QM8P0a3XGdKJgFkMcKairgSLUU4PtFZyvnZC6sVeUegf5sE+YiBd+DaY/SHrxLqQH9VJmceRb40pGGocjlzUb0nWAvL1vmtTakEh3Zf9EWR8mSV8TehaD9OcZP+jcM4OIBL+7eqKA7EhPdjLMJvVtKKi5drWSt+ArQmujYRgPSnE7V6DgdW3qd/u0sjBiX6Rx6wyAcexV7qCi4st5Qb4HHNE4t3+n4Pv8knAw56rIjvzV7QH5RYUJbIVPEQDXclbJCvJrBSmDd5hHVcFvZWcn4LCcD1QmthnYdSozScHBKVc2imiwEqsDoqraoPq1m9CUb4kWSMrAHdymp3biqx7Lyqpv0DtavZ3WVteJG5NezvUJLNG/K3+RnQA/Hg4wVkaxZRHXA8aj32PuRh7TcswxUcs3/VxA5lSW9oAmdl0u5VvJ3za1J0lU7ELD84WPYdpK8CZCeY4I2pnQ2/qOUqnjf3Pl6/azyPvQj/IglRzrxQprANN6E+uqXeVCSoS8oWfuR82/m8GiUf6Gwa/G1SHKBLCmu6eB1wE7aKaesVq1uMwLS4xxNVpjsMhdqgzvjNXOBYn/q0tbirBC1M3tA9XlgF2zoV3gPLpvamT04xfEQiFaHEPN/fqO+Uz0dYbbi1NBZpj7UnFt83SWR2HTpUQqKhi0DgaKDdn7h22G/XK7AH4S7K7aM8nDi8MxQPyIRne5G4huYB27HIMvHNcw3Jc8JwPXmPbLHZCLvBnamGZtgtYVAhfhfjS3gwFCYRjAsrKFMF8JWnzz9g8fxUgRm1l4j37pbRd1pTPST3yTJTyTHqUuBg4MaQXq/+LAQz7F/4BxwnpcSI74iS02ukxqrMkK1UfiWCSjdg8Q8QI2OmwagWy+4gxiywwZy3hcB5NkHfnuD1EVc5JlOZ7NgpT/ksKP28hlqpnIWTF1nz0+I2BpxoNfrLUArhkB3BOYsDDN8v75WmwDbgGDEQAP8pFW/6mxNDjg/5zF0AU1pg2jNQUEOvhfweYdDKX+D1/6JeRBAlTmYLBgRudr1PyIO22ITsmlj1GCRK1/VhrTE+e95UPsJyoJ8F+N/5WeLn8OMLQUqI1esY/TQU4jB9iNyicN6WciGMCN1xol9oZYT9LLp2to4rIggQ8OnNQ7axmwHLew4R4y1B7dHmVGHg5lcAgT0ZYVsNq4NyHbzfPVcQbKZhmA4LPd+Zqos/8jhNRBpsGv3iAw9T9G0UbWlq/mLkbNubH1XWsNXt2MagCO9XTpMgWkilmijT33JjOgbWo24UTpZ6fp1ZQ/YpJ4dngxcFcHSMUHwhXJt5quV/HU0XTul+qHxjGgSX3iR/4Mp6u2D7VUn9PDC9Pv+UiYK4kZ9SKr7CodprH9lwhXwM4cgQNG5sluN2OHHaguDRfTUuNE8l1wiT6h4Eruz3Yxg/HNClBl1BQu5jZFHzEMHtBEasKxybfIkfvyfkkNHZBkYFDKhGUdK8sUqfmhtVYaBkf57gc0ryCmrDHgK3h6GD10f2yvHt8gqy3aMgIi3V9vJpgeHp+F+y63G4TeiIvMyzVcH3IUUiQ4K8q3XfoNvYPMZR1eao0iqKAnLJdv4tK67FvSV0elnZA1UrSn1lkVDvIBfiuDU2io98GMyDAWBYLTJ6/nmGm1selULSV6wSvKBosKUKEUSFQUmy5euOKaXnB6OgkYLryotLmnB+QKlp8vxjquaAmqAaDi3u/TjNyTnQ+W0aolOMDFMLXeVdfXshAHtxfYdTlEl3nnTmgPKr8+d1u4UytPX6VhNEDQCOC/nNdYcbeZX2k4H2bffzpdAhz7P4F4l/4V2JZ1/PgAAAG8jLf3kY0DYO9NEKPI0m7oLb581+qXPcaBlGK3ba2GNn0VEDZ+MkOAN4QafxqL5a69oZNYO/aUS66JmsW2n6HHW1XsHwWtO72OCEMUK1z4d0YmCogujodqGbSTQJQ+ZdBcLrOiteqmUbA8PxALQg7f1Rtapd3wokuBtL2Utqr2lqZOfnLy3ANJtP9wEU/8CXMde4apbJkf+lUL5P1AFI96Q9I3GILuuGPc25aO2Jn7yXO/bSzFlcKqS8k3y+uo6+MJn4IcW31XfGwBr+jHCvKnQWOg/WNM+y7U4e6DBbdkEPCaCSD1RwxjEB1s5V1IO4jSOO3Vfwo/5+kthntDuI3jT+YNk2s/wtO03KM6hqVSDlVDXukRQn/baPSfES6LIpbqrXDdVZnVeJFFIBrqlH7R3YAAEGXXLEK7pQvPYSMwst8gbm91CnfPEtYI5LadrKQb+6rAg+B47dTfiwsBZLVdn7mZfAZyowvN++QIRzohbCz+OMCA7jdu7AO0Vq2kFz4E+OPNhC9zGKvfm4ivo8zDV0agcexCb5MWY3WlCYkbV2T/UHFMmx6f4yXBmTl+/WddexTPs7nJ/fK/WpFFNRfIeGnLemNjkgrpV94V6PN6G3Uy7YPWjtO64ceHrwzrH6GNLhtNyz++vQNSb2RbTvSRDTn8RY4bd5n+a1YkT4pyQD11Q0OEj+PBnUBT4Wn/0+/RD/V4Yc6tQ0pkFHY+bPeyQTFks8daimrOm+BXit18LI6ar/fL1CeFofukxnV+X2pnXwk8bM48RTyIlsW9kHQJ6xHO45tepEmvX00D3JXrRpBrxskaLRAzzVUrgApPWAcOAXRKyoKe5g3+18RO4++ha5L46cI4Ine3QN1RvF1dI7JZeKF39SOAp1mKTLotDNvQhtFlK69Q4EZQqXtHMFo7bW6HTSO/vubrKa5mVfCRLfCdZLMFrwaLAOBsONJjyBS7/Jg4dH7kTisvgfT86hMiCobbtMeYHEKgNqmpOcFaMwVPGvhM+DNPP/Uq2qpxdQtwy2uNNsfB/A31kp/72T7or1zaSoZh3+H3VybY56J8MXsiIrrF4Ync2oLUyOl3o9vS6aHuCuaAB/IerXK2YSFJMEYW6bM4UaHlbkvxmC9a7xgnzCijCVLvm8Gb/XUQ+wNgv/59xNPjI4LMgXqHuVnFwUvDutBij3OvZsN+2g8+xGWigqIVrBAoRhnuO1JGBhGQFrrmbChmRbuPApFLHpNTTXSnGuxjItuvbQhCNpyXSPlwp0GhhmDWJj3bian0DgaSJBg5/mqATk44g9xi0aki0e3jxJQAAApYBoIXCu8KHaK9iKl/TrfwsHKV/mt0Kh9FK/FxbL3Hja9ZI9IeSRYqB0bFI4OtaJmhwmqfR0aA7p3EzTyYS2LW5/Jiq3MSqtnO1RM+sMWVNQdi1d+mthTAnifrQAcyBxyPe/iepcafLZaWGeWUkjulO3fk1XqNc4uteLJuug73vLzY+dyPdzBEkEHvR1GvvKVaaYo7rMNFko0dcmJC2n9hkg+WU8DOT9ikEjEAak/PYgJl9G/y2DkUx63EBQ3/Nnl9tbkQ9UXi4vgtKPqRxVyu8zWCuKXh/bwyGs6wcm/3k3V0dLwMpGVwd72T/uJwaLQkiwjpfgp0csHBpxxwnjj3AtdBVpUsH3e5jkA9OU/tyUCW1OmeDFbIPDNylgbk7CrxMR3PMCACPATUBaNuQ7lBJ4pqFvpP9AaXHuP3lfGg1XNXxlIsor99KD84Bk7SICEaCPCN/o+90gDkFO5T5cHV0kO4mR/DPtatkxL+f7oQxaFaP6dP3bm4o4NOFNbQGGSvXh6MWxL+hIaPv65sZK0RvRA/TGtu7WoyJqZ+mHDiXwyBEsZwJBH3lCqP8TXD+SOVUdcuf73A4tiQbUR85uwBFTJoiPSNd2/cXqRjkpuMl/SXbDIs1k+WFtzGCNW4jgwWCK8mqtVOnZ2gHkC6RFIqvGg7VHtOc0FWmUdqSW50WcHlyuarVNd0SOXBvUqZRvfzbsZzAXNzDp0bmxlcHAEzdoEWXcjKkV0fRitMbdLe4Bq56L95riMCTtNkJGn7If+GQ5r2cF1nHOPsQQHwZcKzEisE1V4+BbFKf5wRjaEviCHmnF4zcz9B1Cqn70UdvtkYcwdmFOuLQRmLJxMe4FGB/ZUoQEbrulqIudvw+PSL0y8qnCm/Z3EET/b9g19nGf3ZpzkkyzPZf59D6C16/axaYMgj1lAvt8p+QfILnjH8iCmNtbcmonskmfjga+Hdsr3uba4L19aG15ka2apFfeZmsCrsF+pjQruEadrAARfiLQeLlYyqQuamUE0Ps5WjrieniPMDNY6+7J+CyDjVggOYNMjT5jln+WZPjICAREefTVpm8PqsoYsxzqivfH+DjzhMk72RXLFV1CbZrXbtjXje8yF/OuTeH7Nt9AICmJy9mM+arLkF+jh0RUW8wZm82Eb7RArfENBfXxcJXU+oLCy1puTtW0Ykki0SZvcoNkpMb+EBCujIJUx/uUTrXQfC40yOZ+JGfTE/72A0UhvNOKuOjLcNVy5993IYlRzrRgWTyx27uKzw0x9su/3b6WFjuIjvw7+aVrjgzZtwM0TIkgF/JnIAABOeM4WVPMCzz4WKVi8mjv5aOPbeu3zMwdTj2wYrRXMtBa/JkUBadLC81UVOkB53VofKhl//iIfQ/oKZ6ibvCP6GYDFmpCVqwMnGQ2vLP3uEZ+krIJ1haXfFkflOCHV2oPZ3r7kzpCHS3uM0c7OsZrdUWMArj9aRZ5dvNfPzEDFgbo/E6rCr0THK+Hx0c2FDF7O8RLDz4Q/peDa6ZdAosPT9H6SywOaqRfDhn43DzzWfPgdus7s7wi9o/Uj9ubJ+ru5D57k7HydI7n/2djDhSquBCvrpy6kRB3Pbvb87ydpQNO9prhuTnAhPE++9abSpscciqvI8uSKGw3ojLXjFa0jtGnhdcID/T4ZD+ywWwpv65Vf8NogI/eyIEzNUmsGaEUPp3evNNhWJE8SyBXBCzco9zgN4U59NjQgeDZtLUYXqH1uO0qL6XQvJiEL0hSMKK5Kjz85JOzht0GuJDmjOBONDkjgrtjJbWQ5hiOSZqVumRNv0clF8DnvRRs/9XyvuHktXRDBRLjdWVM5iUIMhR188I5hOwg001RwPIlEKvIDN6aotwZt/ax6wJ7UWlchrFBB2r0AK7v1dqVTA1IUS64lgQyhERutfootTr+WBtjCs9WOm9D49Pns7C5ltSmH9E+xoxY+xyRCeOFLKLmxiTdU0tBD2ipzIwsKJxCf0ASndgWjm3jRhubDbOHmiUTluQxNuMbJJWs+kIWziZNxdimF6o52IH1jkdoD1JW2/h3VyDh46i+C2iuWuxzj2Jm0kp4R4Vn9xDk45ivoNVfhoFZ224b3Nlc9RNaj5/7RGHi/zIf3wOV50DrAaw7rsCKVI7KpaogRLdjMbC1o+GSCyHxBmWvCmxIpGKbMrgR+AOu7nWeaSHnHtBXCY1CXKFgd/NgmdQq+jXRuLpnKdR5WQ0ImLX+yHWJeacmeJPO9tNZuc7BJAAAAyqvNqXA5CZShhPEUBRdPZY1MI9e4dfIbIaqyWs37Hzb6NEVzPCKARYXh+9Q+eY9WOQdnMVvx0Hv4ovcXc4+Ayl4JkjejmDD5f8VPMgoO9XgQcXPESHW3ZDW/QKojeG/iQbO9Cx5fglY43rTA4lZuYd+JiBCtPa9H2CE3fV3cR/rKoc4KbO81dDulxE1bOI3q4AS2qRth+ZNg1Mega+vPkzeLAEsDcFLhJuiQngyx0cTcs8WJcnmgeI3kg5yCxj/iOqnodGupEM9AlfJykonP0Feneh3kVBQMnsqlGp1WU3oCbt5w+oF47zjSA+iThP1mhENkLylSi2A7vRVomK/r/jr2XCKCpAV5j3t+l1kgDMqpfcTo2jvK3DgIlazvhvxzi5r09IWydZM2x8+YAAAAAAAAAAAAA"
CP_KISS = "data:image/webp;base64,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"
CP_HAND = "data:image/webp;base64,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"

LOGIN_SCENE = """<style>
html, body {margin: 0; background: transparent; overflow: hidden;}
.wrap {width: 440px; max-width: calc(100% - 20px); margin: 6px auto 12px; container-type: inline-size;}
.scene {--p: calc(100cqw / 440); position: relative; width: 100%; aspect-ratio: 440 / 260; border-radius: 22px; overflow: hidden;
         border: 3px solid #fff; box-shadow: 0 3px 8px rgba(255,95,143,.30), 0 0 0 2px rgba(255,95,143,.35); background: #bfe6ff;}
.bg {position: absolute; inset: 0; width: 100%; height: 100%;}
.cl1 {animation: drift 26s linear infinite;} .cl2 {animation: drift 34s linear infinite reverse;}
.lay {position: absolute; left: calc(40 * var(--p)); bottom: calc(14 * var(--p)); width: calc(360 * var(--p)); opacity: 0;}
.lay img {display: block; width: 100%; height: auto; filter: drop-shadow(0 calc(3 * var(--p)) calc(4 * var(--p)) rgba(60,40,20,.30));}
.rb {animation: runb 12s infinite backwards;} .rg {animation: rung 12s infinite backwards;}
.rb img, .rg img {animation: bob 12s infinite backwards;}
.rg img {animation-delay: -.25s;}
.meet {animation: meet 12s infinite backwards;} .kiss {animation: kissf 12s infinite backwards;} .hand {animation: handf 12s infinite backwards;}
.shadow {position: absolute; left: calc(95 * var(--p)); width: calc(250 * var(--p)); bottom: calc(8 * var(--p)); height: calc(12 * var(--p)); border-radius: 50%;
         background: rgba(60,90,30,.28); filter: blur(calc(2 * var(--p))); opacity: 0; animation: shad 12s infinite backwards;}
.fx {position: absolute; top: calc(110 * var(--p)); font-size: calc(18 * var(--p)); line-height: 1; opacity: 0; animation: rise 12s infinite backwards;}
.x1 {left: calc(78 * var(--p)); animation-delay: 5.8s;} .x2 {left: calc(108 * var(--p)); animation-delay: 6.5s;} .x3 {left: calc(335 * var(--p)); animation-delay: 6.1s;}
.x4 {left: calc(362 * var(--p)); animation-delay: 6.9s;} .x5 {left: calc(60 * var(--p)); animation-delay: 7.3s;} .x6 {left: calc(310 * var(--p)); animation-delay: 7.6s;}
.sp {position: absolute; font-size: calc(16 * var(--p)); line-height: 1; opacity: 0; animation: twinkle 12s infinite backwards;}
.p1 {left: calc(95 * var(--p)); top: calc(60 * var(--p)); animation-delay: 5.7s;} .p2 {left: calc(335 * var(--p)); top: calc(70 * var(--p)); animation-delay: 6.2s;} .p3 {left: calc(75 * var(--p)); top: calc(120 * var(--p)); animation-delay: 6.6s;}
@keyframes runb {
  0% {opacity: 0; transform: translateX(calc(-235 * var(--p)));}
  2% {opacity: 1; animation-timing-function: cubic-bezier(.35,.25,.55,1);}
  34% {opacity: 1; transform: translateX(calc(0 * var(--p)));}
  38% {opacity: 1; transform: translateX(calc(11 * var(--p)));}
  41%, 100% {opacity: 0; transform: translateX(calc(11 * var(--p)));}
}
@keyframes rung {
  0% {opacity: 0; transform: translateX(calc(235 * var(--p)));}
  2% {opacity: 1; animation-timing-function: cubic-bezier(.35,.25,.55,1);}
  34% {opacity: 1; transform: translateX(calc(0 * var(--p)));}
  38% {opacity: 1; transform: translateX(calc(-19 * var(--p)));}
  41%, 100% {opacity: 0; transform: translateX(calc(-19 * var(--p)));}
}
@keyframes bob {
  0.0% {transform: translateY(calc(0 * var(--p)));}
  1.13% {transform: translateY(calc(-9 * var(--p)));}
  2.27% {transform: translateY(calc(0 * var(--p)));}
  3.4% {transform: translateY(calc(-9 * var(--p)));}
  4.53% {transform: translateY(calc(0 * var(--p)));}
  5.67% {transform: translateY(calc(-9 * var(--p)));}
  6.8% {transform: translateY(calc(0 * var(--p)));}
  7.93% {transform: translateY(calc(-9 * var(--p)));}
  9.07% {transform: translateY(calc(0 * var(--p)));}
  10.2% {transform: translateY(calc(-9 * var(--p)));}
  11.33% {transform: translateY(calc(0 * var(--p)));}
  12.47% {transform: translateY(calc(-9 * var(--p)));}
  13.6% {transform: translateY(calc(0 * var(--p)));}
  14.73% {transform: translateY(calc(-9 * var(--p)));}
  15.87% {transform: translateY(calc(0 * var(--p)));}
  17.0% {transform: translateY(calc(-9 * var(--p)));}
  18.13% {transform: translateY(calc(0 * var(--p)));}
  19.27% {transform: translateY(calc(-9 * var(--p)));}
  20.4% {transform: translateY(calc(0 * var(--p)));}
  21.53% {transform: translateY(calc(-9 * var(--p)));}
  22.67% {transform: translateY(calc(0 * var(--p)));}
  23.8% {transform: translateY(calc(-9 * var(--p)));}
  24.93% {transform: translateY(calc(0 * var(--p)));}
  26.07% {transform: translateY(calc(-9 * var(--p)));}
  27.2% {transform: translateY(calc(0 * var(--p)));}
  28.33% {transform: translateY(calc(-9 * var(--p)));}
  29.47% {transform: translateY(calc(0 * var(--p)));}
  30.6% {transform: translateY(calc(-9 * var(--p)));}
  31.73% {transform: translateY(calc(0 * var(--p)));}
  32.87% {transform: translateY(calc(-9 * var(--p)));}
  34.0% {transform: translateY(calc(0 * var(--p)));}
  100% {transform: translateY(0);}
}
@keyframes meet {0%, 36% {opacity: 0;} 40%, 47% {opacity: 1;} 50%, 100% {opacity: 0;}}
@keyframes kissf {0%, 46% {opacity: 0; transform: scale(.96);} 50% {opacity: 1; transform: scale(1);} 54%, 68% {opacity: 1; transform: scale(1.02);} 72%, 100% {opacity: 0;}}
@keyframes handf {0%, 70% {opacity: 0;} 74%, 91% {opacity: 1;} 96%, 100% {opacity: 0;}}
@keyframes shad {0% {opacity: 0;} 6% {opacity: .9;} 92% {opacity: .9;} 96%, 100% {opacity: 0;}}
@keyframes rise {0% {opacity: 0; transform: translateY(0) scale(.6);} 6% {opacity: 1;} 25%, 100% {opacity: 0; transform: translateY(calc(-70 * var(--p))) scale(1.2);}}
@keyframes twinkle {0%, 100% {opacity: 0; transform: scale(.2) rotate(0);} 4% {opacity: 1; transform: scale(1.2) rotate(30deg);} 9% {opacity: 0; transform: scale(.4) rotate(60deg);}}
@keyframes drift {from {transform: translateX(-40px);} to {transform: translateX(40px);}}
@media (prefers-reduced-motion: reduce) {
  .rb, .rg, .rb img, .rg img, .meet, .kiss, .hand, .fx, .sp, .shadow, .cl1, .cl2 {animation: none;}
  .hand, .shadow {opacity: 1;} .fx, .sp {display: none;}}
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
<div class="shadow"></div>
<div class="lay rb"><img src="@@BOY@@" alt=""></div>
<div class="lay rg"><img src="@@GIRL@@" alt=""></div>
<div class="lay meet"><img src="@@MEET@@" alt=""></div>
<div class="lay kiss"><img src="@@KISS@@" alt=""></div>
<div class="lay hand"><img src="@@HAND@@" alt=""></div>
<i class="fx x1">💖</i><i class="fx x2">💗</i><i class="fx x3">💕</i><i class="fx x4">💖</i><i class="fx x5">💗</i><i class="fx x6">💕</i>
<i class="sp p1">✨</i><i class="sp p2">✨</i><i class="sp p3">✨</i>
</div></div>""".replace("@@BOY@@", CP_BOY).replace("@@GIRL@@", CP_GIRL).replace("@@MEET@@", CP_MEET).replace("@@KISS@@", CP_KISS).replace("@@HAND@@", CP_HAND)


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
