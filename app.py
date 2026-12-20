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


# Login ki 4-frame love story (images base64 me, alag file ki zaroorat nahi)
LOGIN_FRAMES = [
    "data:image/webp;base64,UklGRuxlAABXRUJQVlA4IOBlAACQTgGdASoIAhYBPm0ukkakIqGhKtU8sIANiU3PdQKYdW1jBYAk5worruw/5vnccg9+f0vTE/r943xP/d857qfze/8/1c/0//Z+wx+yfTu81nmzepH+vei51VfpSebv61f71ZRb6j/wvpP8lPzX5a+f/459W/k/8H/lP9//d/bu/yvJ91J/3f9X6nfzH8A/qP71+6/tL/u/9L9GftD8Z/8r/HewR+S/0D/Qf3j9v/8j+6H1T/gf8X9d/CL2H/j/s77BHsr9W/23+C/yv/o/yHwffTf8X0a+zX/X/xXwA/z/+wf777mfpH/a+EX+Q/4P7J/AF/N/7n/1f8f/rvhp/rP/V/pP+D+7nuM/Pf8t/6f838Bf8x/tH/Q/wn+f9/D2X/vh7OP7l//9Aui2yH3V0N87z5RIoPpeHiO3yuEKZvLqK6S9RP2N8FQp/F9gvUQ0rMspvM3KB6PlXGnjoqSJTBLW/S5ZTt/aJX5BDJHAdzuwpg0mPEbyrcl4de6YS4Fu3OigsRzkDApmxQFb8uZqiHKmFHmoKNWOSRGw4F/QAr+k0EpURnNooeGVPdKGnS8WhDRfFft9fzCdITSzmlt9i/iZ5d4KCRokyvgy9FGEQviSBZMjyTm3V62R+tDs4uDOpLLAaVEW91Df9SMBRtQePThRVJxs+MtdqCfRvgrcJdX+npUyA4so2ZYDzd789mqIx2gXpVSnoJ0Fjv9IOQ+Grpzr3f0AuDZ2EIikqYqK51DfqxWFa+6L9ZY6QCTBvgHGjnk5LvAo7rg5YfrJSxQEgHV135vioNvF7rSWIMmmStjIPm7udJTfpJyzheEW5cZr1nv1mdo78SVLrfZpwz9KfpcqPScExG4IVSFyReQCqAbHDfgW0Zqj7vTORO0AyhWEvtnCJ1fyFrB8NjrHYG7UZHM+LPzXlsI3cTWpeq99G94nw54Em5WOlagcrOsDRsrZknZdvzO/p7BQhHICLhSAeEHOpFcyH+dpHGqO+vbymbBc25rDaA+dCkgxjhvrCt+pX1r0RfiJDZdtZqOLs4M/WIak8SiNWLE7AZbP9zK37cqs4nnmLD8ReSM5klvt8SxUpxbKmrU/6/gfLhNBLh/i2/mMDtSTukrgwAPym0AXGe/tqeGVwUwQevl0XOv2I//wvtbdoF8CMMCnFw3kcXIBgaHWRTN3yOPDyP3NBXKjrErO0Gx5oRy2PMn6WkmvhD+PMT1HmvIlf0rmYNX4985lXcxgUnPGaTkS5LkjpsPpI7crmN7dKqN4JwwXiFfuCiGRxlf3MQFuTV5Xt6lLzm92C9ECw5XF9m5ls5sHIfRvxrAeVfBBcaGOeNrkN/R/7scD7cDVEs15Vhs1GgYMRp+K4t8azHn+pr0sv+x6w+oebU6lU+5+ADznF/LkUrQAEA3z2nxwAlp4g3Z1S1WbPIIyoNvAlq4sJJvzFq9nm+tLut06UDdPjIK1rxRK9jgHEnbkR5ti+NAqnSEp3OmDWJyrmsndiMaxdVY7N2TcdISB4iw3BRbmKklrB3yXizrTdWmZSytFoaZsJky9vMTnnaghuOUqqwU6MZpTAoxe2cUCkSjT2PqS7fasH90dc2Tm59kxcBjpbbS2sJim1yl8GKHDMYj6gFc/sUQ3XUk53rCyTBJgwYXl/L/7212R5jqFKrGqhcSf0vAVJz7EGzHFvyR8YFr+c3CwrdQ6FojEfXYf/ywqdwltwczZ/vt6/Y52jusuqWD6ObSIejHFfLFCq3edQBR4fyEd4smdzSj5na4c9FcWMHHeSzGmpeV9HuPpIvSKm0IRlXMPjxLMdJKXKU3l2hvcFPtblBozPxC/LkgLEkWQo7RGTj2ri1DogrNf6Mqvt+Ntt7xBRoAABMrfnpkne9i8XWY7RJDVwKnd4S6e7rdkOw0Qxtd9Aalev6Svs/L2ab5+/g6NRqsKA+lga/m6/P/OociK3unzXJsJxOBm/txOapHESb8jJ8LkGJDs82cEhokoF+7xssXSSbzUlaXrCpmjmlrjhmbD7QcsQlHctIgirelUWhW44hfb/QA9T/SSu/QpWHHU60pu8X860GBWon4rdz7potqfdlgKYnsfGidQF9QqDdk1JtdEw9D5ZAT6NWnS9CRdILViKeLfPgMG36lXWJET2EbeEtlV/k/DPPczDX7Nihrva4PJLx43BNFk36G41wK6vWlW85T/9Vsh9Zmo1vyr7xv6Y+TrFGqadyoMmxirYgqsRCJbcPcEo7tgDad0A+iuyuKUjwK1qfvHbh449hOYvBJynZgdG0jUM9k7IQ3gQEGbkumYCcrdGsFZ0tSZ5togJpvaItTQtZjh0+P1tTY5dT/OmBa5ezY5fb5LahWO635RLr6bgcvLu2vsUS19wFCxK1Rw8AnPorD6pVVb1pF0OhTuAlC4p7rC4ha/XCUWcNeL68z24SITsSagqi6rP2tff1FxvVdOwJ8S/BrCldE3RbcYynuKDuLp0ILnFncD770tQz+ViUYHCDbdC+kiCiSjPTPYIfZU8d89slVaoCKoHJ23dW4OfdI2wWiMfbQvokv1dN9ny+08oo3FpnV6T0Rqke7UcnRVL+2O3dtnXIHC03Ll3v7xQ+J6q6CtLx62EooSeWHYyti/yBLhL2C+YPl81Jf71frAES1lPK129qu4vMvlLZCVnsWoc9e/bmoUlO7QsDZWfZvm4guec7yL4AK6QyV10Zugnxgxxlv8j5ZvUxMIKJHl7+PNDJKQWC1YvJRHfYT5gp5IawoL4Uc4QI5jMz50o2/bWLFLrU71dTqSNxLy0sFyxm8f/QKtQO5cbyrN8rChRZ1uBftpF2btwGeS0UjaGzsQveLSPsNpHdNbwo2uo4kE5IdJE1pG605eG1KBg/1suGst+0VB2fuI1+/YNB82hFVLlulAXPpTwxIuh6YRoFrAdyKjWpypdzB/O4eABxVP62Czv4bgo0TDwEqKnm1zJJyeCx7lWG2frC1C5/+tNsiNuFRIQXs+/FBTHILKAl4ow/hBh638BMtdP37SEBZ8HyTybxqdH4yH5/7IvJhmHKCWAST4Ks6QGbadp8McJ9vTPyaVzwzKEabCOP/RZeCcnMzSy6QJzrsPngzoTcmk8Qv3a4uZYFVyiun2Pc7VhGwpaSWt++2xOzsDJRkT+3QTvIMqCRgT0Aasa664JmlVkGgM6vyoS+dlq6QAz8cLVRYXJB0C6/b/FOkuV6JBvpv+wLwbUYsxWhy6uvaXWok0yl1BNbYRkjHp4st8bdr7eczyN1Ht1CXVv32wL9GCuSatEURbbTnBAvT+5ZFgDV5Bhbs0EeW24+k0NDx4OFEqKAc7m4iNKabhTJUm1Rax+3ues08EQ5G/LNwmX4eX7FBWQcRSJu2wvKDjpYIgkDi+eJYV7LJc1W+lkHRT8hWVFz0WB5ZZXw8MNl/UZj2+YDCU69tlFw4Myj78auPAqpc8KvEM1wAGOBz6HoXwLqP97k2Skqk9UFLnd4vEeHdGvnsPeBm8yqUFAK/Uym82Yg9H/NwhS92cVe4OPXt9D7crG6zZ6l3iqNs23OvcWqj9fJhkg9QqsNTdQKEeT5DDprmIbP7osuYwLAAA/us67g/cXgVKfyFf7C5laZI+wUoccm+veGjhQUbxFyc/4wEWoXqR39rH338FrU51nM7bNhGwyZIu1uCJsteQyEPqf7w2lgZrilXbc/4R5gMy/2X2/Ww/5UwjXj1G/j2yOwTSit801OsMh7uThqwp5CMTwjloRWr4lSwvVONpABNWF2FVqbm8pFLdfqOHyiGkQ2iLLv9RbNsC/Z1RNma/e24TFRzIMJfeGUFHBOSK/4wkVo8Ekyb030wPrW+KMbY0wRFv+QMdonWFqMHFCR5LK7V7u6/dqo1SO4lr5ueR+Pf4smVMIzYZX/u2uFfhtERRwB2/uJ3BzMpARUpA1asyTpyQX/hBXY/8Ly0Ufu8hYGlcc73NdFRNzrwzwUb49pSaCklOci4Qn9+7qK2y9Dflcnk6jRsymK1bKQmodD0VBsu7sX2LU+u+oXB4IJACpv3qzJ/WW510ZqlaBcoMscsKnSmBzCLGRajg7Xjmf/y8jzx8MhWf7Fge09JCAMqFI7YFpvMg1FORYFwvu/+sEnQvu6MdK1A7zc1DXwWTNM/18zRVcDdNFn5u2A4YvK/eIzP/DR3IWQNFNZfelWpbFb8CnwAbLhJy+yFgkn20XT+hIx8YRaGcV9yhTEEBdWFUFVYgguVCa2E5F+xL6KpH3zlmkPHRjlMuBLnuJyv4qJidz95FIEwGVf9moE6CUSUedBc5EOtBKfy3/ZwF1MXsNAk5g2ums204FJ7NsBH0zrk1j8g1A8B19u1Ej0RdMWnDEZgYnk/OovtiJwt4Ue9fzI4u94Fb3df9o+elfEQM1R+EBvb4pOfF3C04LWqfrpxLLR7I3E2p9kurtb/f5ugyo+rCQrQ4ssiveXxhCh0QXjaEEr9YEz31fpeuuzR/yIvPC3s7+JNNNvBcGb6YvV9jqjJXrOpHCIGUEH2E8/Gkw8iSrTTGYmJhvcAoadVCpAxtVtcik/s7JvW0fUfBTxjyvTpOGzpDeVj5w5T+139fjHyfnGtxflVW7n9CStsKpw6kPW2ljXIf98+rOMdn76M8p25FYOrjv7OKfnpn5m+OmRY2u5SrkGJMT3m7C0CsNjdtvLCdPU9n3eIpPVdrchkA4yKxUJWvvMft85CcjW31l0/TCX4uFHMbmX0mLdBjZ+JDS/IGL1vxZ6TyEYCqsGjiMqnJgZhkFaQjhiCh8Ug42WxgZmDgCryIfLmjCmUC1v0urCpMBU3tXN4HQLb5BDsVLxn9s1Ier8gkaexabjxJAgqAEmSznYaz3SO/aT2k2l1GI+c4KXi1I/JCEQ3kDuAjLh3+XvoSnkR1Fp5GE35FdImzF4u2LH7lxDFKptN/l5xPvQZknEBoJcl7+TT5ArD6onCzrsvkm/bRxWxbk7yjBEvKhDLjMBGqGI4+gWjzyu10+QbT6gOGDSOGneePNpJTipTbEwB/kUVzPxzwsfVBn/B5ieFp0JyPkfdc6MlWH03RH87fxLZHB8WGnFI+qWnHAt3JVAe9GC8eUOlpo1AglWI0AvNkaRjsZSr7vnsB89dD9GXOCTQ+YZ6Ypmi0w3iG2j/N+nSy7qvV817xX3mE+7qYPQb/nF3jvhOONbOVAjFk4D5aUKVOR9AajpKOLNunkDGiq69paH565yRUoVAUNdPxjISxhnlJxKSv8fyKxrbVIohoewXS50i+VZQDUTEqDNnwULKSVXA3xTGd1PNoHDx7QdiyUKPp9xSu0q9h5dTCzxz27Qo6adoTz93xDGEWAM7wRjcv/ncaGpIxevH6wwNXMjYeJ5Y97IPbIz25s6dSAn97LJtZy/JkLJbOZKLGwn3GnOBKflV3joX41QTkcq8T/ApK5MLql0mD6R5GvtnEvDAOzdwnN/cTv5oAMN+P+Uz9LndFjxJxtlWw7a/DLz0UEq1TLN9bxz1134ZE9nbgJJH47DT7aDJ0/MwAGmCVh4fixsJwVX3FaPZoUUi6V/0SLe3bfv1IBQUOt/oF4DH7/epYxLXSrVSwVoPRsJyQ0SiuLOMo/d2lLKEimQWDuwCgPex/cJwDY242cGNSUhwH8BJcf/jv3YuzaQRAJJr51QyE5oJcy5vx4L6yS43rzjyIm/O1NzOY623DoaJIenK1q30EDmeTXN0LriAAKB4y7gEEjKYZZa81XODOXCjd40PCQDpyu+7off2mBG7yNHj3q6x+gufG+G/cBC6wJz6bpH80a3LmVL+DwevltT6cKP+9XwQYPknBRjBTFxeIEF/dSGcFiIfYfsWLBmQdtBW46p/dQYYFxXezen9wpA4AxHxxLbeS8fKVhaa66iQhBbYLeubCwLBrp1IMRIBuvwnz/AWfYV9uYYK/Hz+nrmt3sWg1ReVeubWEk2Cy3+FCAnkNnASttlFmtb57FdCnYDjzWhCBMNFyy5qiHPUHFGxrAHOT2G9xURYlvgqGbAZyyl8eiGqnaAqKQ62AgXHHqdJd1LQXx4XrqhKxqvxHPtCNT8Y2hxj8cLjqb9V+pclco0Si0LYmvzOOpWy9QJ67yDZnFGqSGQPIrFreJy7JtNzOzC5fir6a9QmrqQ/GSJ9o2iHw4Ufa6srxTROnQWsEKoJACBV/rvvOd+d2GIdsotsw+W3n4PdYp6Fkhtzis1/Ke2aq1Pnak4UYJo9UhX42KlUjnfXYDEgkcW4ce2zz0/yeGjmb8EAnC34rZaygfO/vGYY2wtLxMJpvZqPVMQZtciXAcNOYfQwMpULAJj8QhDxlKhAiAzvmCQAtEeu92UkGT+o6p4qL7Xi6epOFArgLAAVoGMSxXO/kitio6B2Y9sz/bUurOPlCnOzW9PdiThdCR3J7BScZXHFk7q5n+BON0FEaJIIsRD1gI6C5Uvw34N2rmrNvLsmzCjHrg43zjkpYd7o2ZpGcKHs2gTrIZsCim86UcIK2kN8vfNvdRt8SMV6FGzr4cn/vfcsetD4EbdJMZRgZQerSWFNp1lEdmcb4z9sL6ulPXUN2FD2j70HJo9qmxjNzw3cDraw9gQi+RXDV9h/1BsTrTGvhk3yNz6hFbO92Vr2MkDJt6LzjzqjpbG16a8YYgVBbV+9QY3j9NNxbVsIV6p9TTlhqT8hNHizkdQM4qkTHcJvDCFlpGTV2BGhFGTHrDf+T8aQXstLGna4rra39I6bWi2YFdv+uEx6qWtCKJBQ6U0VqVpBvftLr5C6dbieI18SFs6pIzcwd3QG/vF3OpuXvm+2JTjyABnSuopI1fYLUjGi8E0P1LXOXRKEZ8bRIo89ypxIa3aEZtB+BgSiqGkQVywaEvut9PlCbaH/P5dcRGPn1+50un869qrR7Ook9AHNgoXFYFGGfkhGgTU8BOBfQChHTwDGHiW6K2wgrCO553oJR7CFzjv13vzUQK2Fq9eujz5qaZnvzodEP+GIIL15oH7PPKCHmbzOnvC4cGygLpmrXT4k23dWabTNsJJcRLnxNP6uj/vk8c7DkbcCe8OtS+H5bq7gfSblL/U5AisqIfhRp5hSzAL+mFfJY5B8ZkLZenH4zoQjZmyTIfdru0AZTuqTXA02J5+/TBK+V1/h0FhxEs3iisxfk1z9cMattp3TL/k+9ur/8EQvfmqC/uKjIUMKoFX7VuFolOCjTr6PJ2IfLyG9dMGWRPOul3eE+e1LYrmu1n7ygBAtRMFNnCknqxz//L4QMSij1GS+/HBAt4f440nFLhAIwVM3j0I4LWjXvmJM7anrAEUZmEuz3AOclVaTZg+mc/hH3ZfbwSMRcZyNnbZznJgtlPmVbqdhPvrZ0lxjmvtXeheLmgJ+FCrvx19guM4OyO17r/G9NFgsBTYYJ3H49IaS/yPRan/fuHCkOOGoP24BHrBy00wUoqLtXn5Y5Ka/gjx/GoG8lgYdq5tLDNdEfklKyXshDUrOFQbGf+QfWE8Ffc7i+ICrxj4I9GbiI+9S+jnrzpAjA16jAw3u5nzpXU8YoPyMme8aWtnLFDtq89yaggvT7ynWHkVrWCTxRnCNNU05mjS89cGCRRDeKzzQ1kvqkGawn963rLj6FohBiCR4urr8UzC8LXZ899lfElwB+QCBJPNW1fI0hbqp7moSFdpjXuwrUQkaBXbTwEw47eAUW6fZmJW7r6F2Vowjz6UHDog0U5y6z4S1m0m1GU5Om+uVhpqlrIHopaAJ4MLNlwdaYBfw8k5d3pIH8BACV8SdEqMgGMWa/5on/pdlxncsfRIb66gEC/96R/gSRyDTRCyrPzjV102K1c25Pg1m00gG1VFqHxnHDIA4nHV475i+G57KC/Qz5HuXqzOyoTrt23U4WtQ9VGKqQH25vnuS+QZW90XnqlGZ3JzA7yrMkYawY3iqwwkfbqPju7o+sX8NF4p7dFrp2VVAXFy3KMtD/wW96oNP5iP6gebW5xZkVZwIJv1bi1HSiYgC6U/0SSxNLO3M6HxzLL7DP//YWKL4SiVQMrdwbum/niL90TiZJ2KOb5ONOVH4xiFuQKX1zJ0f4tqjfF/jeOnyIpUYsktFHyeW6/NJZvZS2qWPjgMPkUAsi7KcXMzjGGCMWKnxE3nUJTn/Xxc44eStplQCE/czlKTjSwEeIAcqoMQKLcDisLQPd8SAlhBq1ocnJMCBBAcv/eZfAhGPdHWnWF57F77PJZWrB2QYDhetq1V4jRrRBLraMwxPqyIGDW1zTzmlDZIPo3Hi8ZQyUtplyRyNMtgJ47oPjiwVwB8V7nJ0hizRr1rTI/JzrkCawsC3vmrJxylRqYTJeIgns1bldMcwqSiC0/JhWeDQBNxlwezn8yqZo8P/hdIeEphmxXEyg2Ln0ZBo9ehqz11FMQoEfoNOo/E7dc+ljJQE4FpynH0jJllaDrvfyel31NLRt4COuJ4gae/WTpVQ3ss+XZoT/EPWvTWldmcAQELof/86NYL/eMJEFeBLpwCv4/f3qWkfW85bf0C5rT0mrTBBuZyrNUi1GqoANb3oEsZfOeYr9aVSVAeJk1Pn/BGXek8IlT7YG3ToTwCgkSKy4xwymi+cCi/iG5fO/xnyuAS/hMUvkalE3/Yu/lnlNs+rBcSzzOSszHWNnLW0QoIoTQL4GJEie9E+O0GIu7wf6LxtAnft7xn2lE92MlJrm+nbmTIXxl5TLUrBJrtsGpzwFyXLlQP3ZsjmK9d/7HszeDqVJ37L4bZzxux2emjz24K8CkMnygvjqVBbsAHbIhNF0eUgLAw16KHNZ6ntdRd8Vdk792cQA7HzLY5f4kTPH5ixWwgO3HnwU0vrmCPXdX7WOinsGqiz10Kounk439TigdtznsGRLcYnSCS0ZdtlmY/WKo0mYTCADak5ErPIbPttxhhPwFmaABoJHW/us1XC5c4JanolSkef/7KgTwoODhShUq8nG4AAIy8d3XAdC3QWU4aV5jF3QV+PxNb3SVPukyphxev8CJKWf0hsv7XFUg9FnRZkTw3UZa4GRic40Y8XjOwj9NQg1CoodThVXFlA+Uywx0IRAVX9+O9oTdm2oRd3k8NWNggiHVSeERInVEXeE38iIqB7+/5gizWLDj1EKAPyABi5n5V1KcpCmssjxCVCiLkcHIDiapXqHO14A3Ppi3BeyqFqIvN2ACBxl9Z1dHcwDx7dn1kT43tRlH9FwNwRFwl43OjdN5eH8eIQ/T5r8wJiLXG4oSEoUFxwQexDog0Edb6uSCdWb8nSsuLc8fAhCweSWXCEMAOCs7ozZ97tJ6FLQgkx2AABGgyjVv84cFTgAADa9KwmMQfCcRxHh5CHX7H1zifjJkiEfr3Jzfca8dRABV8D/xT/jWLZ3g3dmhApUshKiDw3n9FdMolqMJvfv8FLlr/l115i1vdDPTt6RoF1fE7zOVHQ5XiyBs2a8pUMN4JE4B8UnetbrCT6kcKmyEHxrkOyOL2oVcKU02+SSP4cBoVupF+Kizr813fGkRru2nTTp0My90tqFc/zsy7riSIv4iQfAEw4Ewv7tfC7iiHop7P66jyaqr804l52qSH5Ixy7i88/UnuBOWUr7wtVYdJxv+4cdAnYT1KXoVNuwYCBzai2yJXs6204tONnKLoXFRTZiphxuEcMQzgNix44pDDCxvvejMhP6MeUygBeTD/KkyYuy2XV9onpno3Pl+J9PuFiGVG8nh1tcbXMugM0lBtgDC8o+/HSs/5dv9z9RvhmEWNdrtZdcP3fVGNiE3z9ThsQwP4C7ytznxYnoxlV9F96H0LjT5G/7D/HZ45XiI43T4LzqI0YWCS/UtmFjCwotVDR33lGYWFxRhBfJ26wcAvVAAcwOmA95y5I4D9jMmWzOcS8ca2GG5iq6Kc1X6aBgFmHlmKbd7+FT1DnWz/SN/4LBErqJnaM6pjigd9z1shnGq5Ip7kzAVkbeulA++wWMLAQ5S/+6jitNr8pdzrAFYO2v46p5WEb+XUOQMtjfNplqfml1J+wKRTnET73mRYoJq6rnvZuAKuXuRoldJvynSFvh3tgAQ7/eeYdtGnLeNJgxSi1c/hU3N2ou6VmTuk83nj5ekH5oR92Df4rU7f8rrK9vA0LsDf9drGuKLmcZQlSW4HvPD8DVWKt8aykD457UAzL4W57Cp57ux5OaVPctKf3oJMzGvRurt9YtM3tFISjwRM8SB/guQ8jqrB4G3be2A2lo/F0/Sk75ln5b0PKVqib4TjECO0+/KIegQSICZIA581Bsm4DyDE1m3X59YRKecL6Ea8TGwHSyPvR6DT6MxNlSMk+BcDEnIT7aWHzmuHgzOnGTXzRivl0wcrELZ1DX2FvX16PsS1P63vQi+YVc/HmCxNTBSATyF+E8TkLBhDy3oBM1KRBPoeMLhR+DPBAzhjlz83oJX6HD7p+X+932KyU6jjSod/octwX+OEseRA04j7pPfYkTmohWmVOEeYLIzHd4Xb5P7oJeCmRPanbfXpKLFMWfl66dz9fgqBPmBnu3wREoeNzqJOiLbxs5AU0b7Auj32lqSji9oi73Crqg3Pae65ht1+O3amWNAuEr17ZtRBOg5KvlpxgnrfP74db542IRy40zj9Tpbcs/rAQdSC1rswDccoQ8334ClkKE8mJ2aqkbi5/HpnDZbP+AcgyePEEQmv52mWawRbOE6P/x7SWa0Tv041Ow3Bxf5J7/O9RvcTF/UvTBK/VA1pAYqkhMVe79mQzWBYRxwESsJmt/5uIOkjHg1Ptr/rZpIpbktKPNLUeYviHYcHWiZ06i9zvRK/+PNRpOe0btgZ5kkoeBLF7pr3Auk/TqvEDEh+JUFtDgWJuz/MWaSVOMostoiwKQS6JoL3PWU6AvEpqCWqKBR1WhLA2Gc4vsxbAnSjtozIzWUyuMmis7WU+3Ld9oL2k+KlmZ6rUbjbY2kp5LxcNYvclNCMKNdp3PoZXGHWfP48fTjPXPXqbU3is7usiKuBZUNRJ3XLbBJlqngiiYPas6byjjLyNKiVY0Yy047Laq5obKhGn3/Oaiw8exGcZogPDRO1mn0YPP1D5jemFwrgAgApIyg7FV0JaNbrOnJqs2pp9xJQsR7dCQ0oAUzaP0Befe2A8wztkR3RRIlZZCbx7CbIWor5Sy02NuHgJqM0KftZhX7i3Cg0AW+SflitfXfXqAtKVAsI1BfZOAK9wYqmU5UXf9lHfl0QSbeixOKdc3b7RSQZJfvuTnXereuUVGaKGjXdrIyVMJjeVxxcLeRgVtSLGPa4je9ANhgn149NhifP4AWRlIc3RcU6aYfDzcVgN1PxdiETx1UB5siUEK8I5kGV6dqzg46z0+781u0bDnStuW89ymdDOn53ACe33U7qMM92tpbLmqQHP9fKWC/Q9kLqiJ/yBA8OWcFTNurc8clnjHtJAKLib4XtfG4Dnt+Y+hE3lP9/WY/IuIS3W9OIvP/3sEf8EfYKf43cSJhi0YuCh/m6utKkRxkFxxEdVHgnFkoE5O1xbGTubEMYUPbXcpsr8LTfrSkSew+NC0HWFCZrH3/VFqEp8/l0RfpfidJWYleyuiCaMxjSxV70TRJkILDn9jrZIKPcp2EBww4Pa1KNK6Crxa8TQ12OolNLWEWYxE4HojbW0zaz6k1BeLtxB9psJ0Ni5fQXyrRS6vaecnCUktzjbJ0c/TkgkC3RQfKdVbJBryn6FR9HQeg22BHGTKMncZg9P1/NdGmuvUfboXKGVRlVvFG7Y1BnNioFXHqhN8rnyKZxA7gK/y0Br6UW5Tx8CpQ5jPS+ry8U9bNUhbzIL/W+EFbykufmHLgGeePjhCnz+Y5QFjy+YUq0YhCL1Mx+652tCNbTrWZsAAi+RE4isTTbySSuISvyZWv+vAsgOVpwvEsJtb04CUOCuwAuO7qj36WMhlybqaqdtjbZ+6CoGPPgUDDHZeg0ltzO4pF/WuKY4ZTD3fjGtbtDXdS3D5qDobueqimR487oEeoIZMSW3IJ5Vrav3FQlbX+H17e7Y1ovkE9yc29N0iAldjP4zNolfnNt5TaP/yU1XY0S4Z0lsjm22jiw5ntgIxP3t/wnlszhd6pjWbv5CVCWmdj4enksB4ZmWvcup3GDB6QwMEwYbW+ijKRXomQw1F4WsX0k9zpjXq5j7X2fkpuZbv6l4Dt/VJcR/+0IeT/6GDNx/2TZtD57u1l9Hk/R+RfthlBxlRPcU0vPxTuv7+mOSzQbVgd/iLbD2XJIYDH+Cuff+R6t8TuMOcZsv3fS+JKXsv85j8y3ERhB75ZrNm7uKsMOyk1dh1CX01VCqmGplLTY0d5K7xkvfJV2zLzPj/P5gInlxqdEnqqf9ZJXZVENParP3260GVangoWdbColXtFU9HRQErICv47pB35uqWXkCQmYye9FMIl5+XGxaqLzg0h2yHXtYU3uL2nKSuEABywb1UUc8N+JJEYYkrr7IsdBfEfr2FmlHGBeQkcqrom9QN/8M6F6NgB+e9Jr0kIQ10YiU5/fxDyIVt1WqK6z8WxhtlbtUJImyDefybRb6gvC1co9tnR3/sYKVYyy0SXMj6MkKEmRTrHBQOH838H98b+U6BJjPDURYU840FTMXG6SJf2a1EI+ru7HtezIExzszZMH7m3UQVPlynDgNCyfvr8eBIwzrJ0yIOiJlx2d+AUukVyvYssMJiyAvKAr9uLiGPHeBabS5sEiRfFg/YxQi8LOhf+186apgBjbsNpaMyvvcIkSaVgX1/1pAF36SgaFTCsqb38HEWBeU+E1T8JRLmUlXY2Qus51G6dxyizek6Ybxh/Ga6q1Ov47dQR0MsIL3t7fvfaduKghqdsJg6lQP/xAi3kd3MtvBtJzCIs+iKdxRjTMf3Gtm6SFFMDcE/DzXxd9fas4cGJt4H4n2RtimJbgfQM6EVH/YoZdrC9Z2FbR/O+Ut4O6crpPbz7L8TyjK6vy3vmT7lA4gsUewXdV66D/U6RX+qfvdr89Hfl6kY5JZNno3nvq15SFlAo3inNsdCOtA+xNhbjQAmQlAZs8ngerpTSzEkwx15NEXG6A/rXczc9MaHJ9g3Kw1zTjBqHgnHTqRy7aGYcunyS2auVon3dlb5qjsKPTYnlrLfpEiW+3uB77v7rojB8t0G3SKbKbhOikpsO6QqExUNo2wM6iWdCYbwFbW8GM3WSQpKT1brMd4UV+wXmRTe3ma8kzGGjCJNgnZKHVp+J/RrINyOidXSiZX7IYon/RFAKnCyU0F8uTg6zpXGo0zaA0/tRyE26cS54NHtHZ9Ky7ultfsy033YrprOu9DhwL+WThcGFSOv/E1OEJCKkfnvvgEKdpSuqpni/2O+TrrPjW5FNvhsXA5SYjwGZ5aZGFB/x1cCfL9qRCEgGBtpXbQdYlBis0i32BOTlZ/d1UokzIkoszRSgD5FHAErK1YWH24sYYNLxgRdTYUX4x8DkkyyAYE8Y38KYKDx2jgcKXEgn0pJEHWFk6yRb4fbJm4Ek1yavSBZ5NvhIbOT0kRAWFzw0YcDl4KU4Y3PJMJa0a5xCa4Tlza56oNcE8V5q9rz0xu0MDsNZB5DmzSzMOYARtPrizUD6vAS6jE3giClUnTDZQ8h2sc/4Rs6cjNpX2LI5oOL//hY6+bXgKvw7AWd8BTAfXv81HBSbO4Txl89DzlNDalUQH3sCp9VT310ekI8EpOc8pJllPWTYBvcDzzn9wcXhwXWn3pOV2Yr9pYxOcGbD/+LOI1HIxm3HdHKErFxBiRHq9tYullqVHsCoeVckjBNAacUVs/p1NppnwB+Ai5nMyZ2WvNTQy8zytTI3mu+G+q1sEn8vNlVJDbu7Kc315X0cW23lOqHrpecS9+mf50gbCXJngIMhKXhfgsDF31162Y2QKrEskveXHWVthAsQpRkkM+bnns9SIOaaDIo7b8ahFX2hO0QBnN+033itZl4bMzkJmfJRBayFH3JSLVdc0VnKqYfGtIXIbxv3FMD8pRHmdPJrxW9UHmUqNvPh1EB228jO3hw/ARVdpa03YZd30cc/2xM6H8YivHblwghBE2o63VEAcH968i1dbTZqDsg8qiGSgXZWhTOE+CqLC7Nd3fM0YQ1PbBx8KtGMeTpbWw8rUnFw0EzpTGsnZpzRHldNTDvG3KnNMPmVpQF7SLyT/hmzkyk1kTfHrI1kelJ4/td8UhXcuEj1WSp8TkbpHR1FotO7TcEddkW6kR2NAeOK5n3fsD6Q5MPROLLCNCxM6p5SSwOn9rvpELG/t0fBaIH2HimQ3/Psb9kn+TL/H9u4njae6jTp4YVVQ4xNIrHmJ4lHDUWzw7o1erahvvY5nUuF2FTsEaYKQ9zp2brMSCs56khwoxYUWvN9s4DCiuj90b2dFDPWQY7yfc00uDaL7p6GwVGHGDy6hWlPdmwPUYJPf2Gk9Q6jPJhG0/yPGrgIAAv82HsMePISLqWrpM+BIf3bBax8uvag4/dI4LHxGH5sFLjPM7/AXr/ACqYnzyfp0xXibPcxQ/cOp9w1OxZnILBieY0hjM+7J3DPG/i/Ikz1S8TFB6/D5g9MXMqGDE78ITJbAIvSBj/0u8idjp/jyC4Gl3+Q7fYIUW4TgTiqwHM+udDsND6iugj6t7eKEpOyMqXbadEzqf9KljjcLgGULYtL9xhY63BF66Kxj6qBwpBa4yvI6bNbqFnqcVipoWiO0D2QHz3viki/cl0kLA9jbjsqD3MP0NL91teYf/6qiBDs00Fcvjz1m+vdRXYYslTzvFOjVkgig0oUpaUhJ0pBBWTcSvTC949FfLUfOeHf8B11AQhWXFj+a9vIkfOAr4rFdf5UHrdOwT2wTzeLjekTK6CjikySSU8ZBwbx7JIDw3KPaopxTymlhYgnLRj4PEJRNjBCH/iJwPe7piSh+Zo4EKV61RfaUU1zrL/xUWROZNyY6JuosdCwIO3UyHh/7h+n6QfPXf7U4WulGiBIq0rn+569IHQah8ISaJLg5+aeazE8i3RNt+Nz7qyfNmy89ScHDsN7YEp55CZSWc8ePl7JXE6KrAJwr1cgIm/zz1VR/OfHfrv/3N4UeHdLAbmlCrfQE19NthHOWOGj7Xqkdmc/G9TGc1d4lYw4+6kxDRxqgVyZydCNYrx7OI0ayV7C1WueIoc8wJ/mBS2XJAtlypijqYBIlTXofqOFZ9pC8K8l9EWDDBCVxpRpfW6lFFGTnqK8SvelJd+6auNpTRlsylH8KcNmr7p/K2texqtZGsgA+RcVBqlvMBl4v2n6LX48mlwZtFwwT7UvZ2YXiSTGp1YDwT/G8g932OPabWfe901epj1QWdUjaoD0UeRMb71fNF9lohD7ijD86osE+ic4VP3pT1JPK6dfkp3RVgQYNQcVokIVPTniAh//MTguCJoeeyn9iZaMhy27d/uDN8uLLNeQEzhUIW7Nl7kSJDX8ngIxW2ZcmmJV6Xcyp+/gtkRrAcLJpdzwj3ZVw+ZJIiP/cuN9E28DsgwaLUmDtwYNU9RMBNuevTbt9k9/cg69Fir1gLrFjQRPyWF7BD0aktU1ItVgAxMECWICZ96DT7g70RpznCPkmseVNcf69F8IozXV3ZW3XsBvYVAYsIanT+yTAy2k5OpbidG4+QobcOf1NVc+Zxe0QOKgXI9yB/nr9LZKk+MZ91ot/hjSQV8E4hhU9mIJ9EDaUs3JQ/ot5oQdFqtpT/LtNvQu10gfvYkZujRmYEF7nHKzsdhenMELdDYg0L8rH0F7pqqyVywK3uUkWd2kW7zZN+SMEHTYciCCxbrFMo2Ic+9L8hqlHc9v6xwWbQB/ayuJ3JKNxA3YgfK+0mTyxUEabvsanHku2cINkjGz/mrTSR4M3W7GvXNaKu4Bar+xmb7SFMxu6Jqq1AYklQYkeEJIxM48Z/pHfOb/F7GU7GFGg88miHdDEPcZo8Z1UVVvIXvTQ4VBuSlk9N+7saL7+EUA0r99mjoBQp3oKF+doTrVIwTOt5lS0ydZ52Gc7fah59Kn6tnsBwgBQ2Jb1ixdMN/2AmYHpCCOjwk9e+zl3vPOCvgaCKrivxQxiUYBwoqaNw8bcp+jBbMZaqlPajYkA0/8yPnPfWr1OTXav8vdbLD8mBSASDpv4IkZOwpk8FJA/+oFdbR2s0aV5n0bGvOBrWtgr3Wn+plSpAceByQ/HdI+GYbd5mBzNUU1zi55HML7E83Yr2HKZpHArY7LC7qNWAwz9tU5QNjAwg9tdvHEijAVnDclQXLSHBfiHsaqOhDBnVNbsLDeFtQvwW2v9E6MZ/vPlGCgUJc1AmsAurG5N1eHceM5ncYxE7/JV5OTA0HYvNqpJ154+XanRauIjr2F4mE7AFY0YhehmbeU6KWb0H80dr0VC9boPfR73vNPylBAWeCZ7gowUFpdtBvYMiWnGyKdmAgTdfBNjMRhHO2H8x0fWHZqF8OBep0eZJpqc3ky4wNxYYGqn1zA2ZvQvoxt/0NPCOI+F2WEBx7dnfChrTwyFTpIDQJWEiIYeGDOnow8hn+eMvhch1Y7rRSX7dU+gkuKKRNbWxCuvpvvr2ZT3GQvKqNuVZHKaLqvkoVAt/5C+/Krnre8NC9S4iGic80M8uIyYkeKUXRshkj8IDmbh6Bxc7FUrojU0VHSmsHfl/fIqByQFx54+g/THRmaGsrBbJmZWNhuWSDK9WARf8x/tc87FDR3AkKdEF0VK6jikbfIy3solfjtNq71bHbAa5LqxyaV/oAv23qYGYeXLa8EVgL9X/CUBeqsJL1YuUZLxiULq2ODaBBLMYKhRO2WczwWB1C8Iggt73nfmypRQBzAxkzwIxIBay/ZkQLT++j1a690dO9cgA2TEEU3V+zLXlfRsLYMuN3KJS/dJrNwyXBoGB6JUArqK+9XEi4bFr/+IGuGK8I0XpPrOcJtNQDShDHRqZwIZP8jo/6K0KHFX8Dv76qirRjg2QAtWBtM2hAwZRnVQDFaKQsQWh3zOSR3R6Y+kCfZrGSSoCgOrmJAXBAX3aThxW8OsHYlYVtD7vNuZ7gDeybSx9sbi0LydEQkTfH/0te4jMQx5TWK6eOXO6wWfFCYzW/w1QFvIFiXWWjYqCWoe3IQbQ7wxpfIHg2FSBOJ+qtaAwdzpAnquhqcLsOotv/ORptwVahCYcKUuCsObrlQVL4u1C2ju1gOWUi5laSxUqwnCjXcfvsafrB3VZOiSKiPzhEvb40CdWFo+Bv7ldIyf03Tz37j9ycrEUmyAXU6F1YGSuIHIz7MJSKROYARz9Apu5ltHDbOo5Bf402xGu/41dNTle4WTzifYAtEhhrSDl+qdHAm7wa/hToQb/Ej1NgrQrI8BVcWl8VAbQ/5LZQf16MsVdbcVX+HhxTBl3tOPxDkCAchJx8I6pVwZKXN2ExBcninhCdaQy7VLY2kO+8lr6TWOLKWO7Metv0YzdXSbpWH1xB3lMulJ96SD2alC57rUYapMmAQRBf+ymNvjypHmMuLUInkzXTGUCxkbQdIWbprtC27oJxfVJ2KAYd851gVIiwqq6t6YmXERsy4XxuYk4ceSMdMoSc3sdamaI9WTLYRi5K+ltfC0zB8zDZGKvQDxcN63aYXO9QKSUypLUIKdtC0mSVvHr2/u+lqJAfzOztqOmtvQXU2NBckPyRSHOfF/ai+ZivucYEJvb6dbbV/xDqFaoJ99i5gQfMkCmFYGsplmelXgc8Nu22QqhT2p3gcl0wT0diZQI1QOsfQPShU8XJWgT2H8eQLIOgKZFdTFFT3ZLQZr+vYGwU+tzQuY4llzBT0wQ1Tp109YrggsiB72L9FgFKdgkBkQBRIYK5VUcLFVeWxAQe4KLrbN9iJtIojH8Bi/vmVynm1HbqoiJgMm3ZLSXPa2xda+NniEt5StVLARkiX9rGNzUK2T2xVL+SrgGfU0PKV2JFXxl7AzH/uH/+izA3JUs/sSICsrbwfWsHZjaevRyJt0fu7XJ0+tTmatQv0N8yORhLsbnZUWdKOCFfThQwx/J4jo6Fwnt2rVq/2Fs6kyYYbBOlp+1CykNGPEr3ToUR0iR2yG3l4rP4mcxPTOCGyOk42ztu997bO2Ga9Crmt/19ccw8WgfVyIIZsbFNF49vBuWLCN9jDrwNpNc7sy0Y8zHlkfrGAugp7Wrj6wDklQ/and4tea77KvYwVPdpGvl7OZUmaRr6nFXWFrADhUu7LRJ2FDkL55hYt17+cyPneM0IldC3+LPSQvbOp+HZRdb1vIwLSbzpcGJDroJB0LczgFVsoKllBKueqytgTacOg1WT4TjODdcdPjefMpL+9AnY/Km1ojYLFb2dU68GLHO8gE67JfU7Q5cg/Kfga4O/yXx1gIIEpXtzFTMYaogSqF/xrWpaYNP/wijhT+8FMRJwA2Krr8DijxoayAp0Vi6DslMsE2zu8nAcwCRJImby4bcDXCiIPaf1GsRsLiQ1VCZe/hEa9D/M213KRloljIa/7mCE9sTF5AYe2NFraOyauk1RAKHYUtZ+A6hDMBF3LarX4lWJEd5gvGl468/+/2ZNfWlku7dfBHnO6W22qySBl2aaqpzstKzmLn8As77Q8HuXeHdaC8cjj3IDSLNZsRjflqyRH1YqqQ+MfEWy/lMfDFTfQU3WsZqMsBBKWTIaYcT3Agp0hWTV+D4+hGpyDHEx6KjIg+mTBOHDORd1Zs9sjvS+5qE0G5HnyzGEWU1QOT33rZzQJ27al9yG5Ml9akRxf8ZAGZU+ZwptLG7DyMMPHz+fuv9l5gcMlAVmE+PYnnoA9aDf3zZj8U50Zp8GzeY+tHHu4nxaCvlzGxHMmiVXFLtbra9zY7Achp0Tz3Y4TImfXKTXQCqVapDZqduKwfuybjRIlHTOX89yeeoG6+XQ/eqgBwTjfhJRp+Odnhk61h1TpDDbjKOWSSqjwryESlPFHj/pNvZLZnoMfAVkDoALplulVjS3x9isjufCxSYUyr1RpNnMC2lwl5y1kIeBgvrRV5BUfyOzRjfnf8LbxsnVLrKf1BlEnuEMJNRgnm2AjixjsQJglfpEtNy+FA+S+3KFsLf+VncYA1WzDgipQepzTAHKegDA1m+kL9117hgIwiob0GJUAnhFSCXrTyrf6uQ9UNFHI0C+0wRBOB/02oYKa471jKzFUgK0aAATdggpmRjcszKVeiR4E/VBn3WK/Xdz5nA8oC1pvC20IkJIvhOJgSKekpGeO+cCBlqRKi4Jb7tsKFbpoXmzJHfGIwIqw1T5QUlDMQSa7OywfFqHWTNGVk5Rv1fl4rE9ZVE7dbqpkTKMaSYLD+/E0y1Fu36GfEi5Mj9C4IrWzWgdqGLnUUxmp8m+k62YAedpgS6sHkKOrsV/QLModpziqbRu9Y9zPUDi/yHkhJZI/R6FxmFhm3caitq0n6Of9vuf/CEZH163lXHT+29odA1ybUybL03WJFWnVvJUZHSEKWY+NzWmtXghg4k1aiFLJRt0P8/ZA7npeC6l2kfg+ddS6FNS3nVYgKbfkwUgXd4wbTOEkJfiI/Zrye9TWwdR+qGMhK/FenwqxmY3fPSZ3hC/geQvvP7af4JZChnv0QFYPEk+TkthV+Fp8SW22mXgEUZH+abYYle0X/mO7KyQvK5kka/yYoS7oLI2Wzf/mBYxVJwPhxi8F4ferttml8vOV78kcxa7GmOPhXRD9VCGP8mvyw5UHeBO+SoBx/4V/TgBK2rkLt87S8g5oqMEuakQJOYKkmMYy3jJEPcn7nD7aAoP3S5nw4zgJO9enPcRVDDZaaFgOku5Unf9F++sofmqHD0aHNlM2mFPTEk9oF5KwmlG5p1mEhP/BrZ0psh4C3rjBMQAQw4CEIEupr2aq6JYQDMSFv7SyvzyH33wlIbVsNEhVk9qjeqlsTR2aLa/xie/GRPKJnLQkYudXxCE/tjZAzFGVpWBk5E39eZnVHe857D2HQkn/p1aNNN7tzhBzWpAYfAHo4fDdg6rVsm3EdcAWWeOVLy3Dqts0Y7FmXls13O3yJK3/yG6NHBnXliFBuob4d4jlXWdYgh5WIw0X3+Yz6AY5S5FtQLRZm+4QKyjqOs1L/Vf7Uc4d8j4CrNwPf5c0SPz+QrRa6F9vI6UHhu5g90G+/5MfajPMGf3weFha/gMHYA2NitbvpLOpHgsOUvpLZddhYpb8Q1qv7U904I8FbVJSbSLGkIbB8Q7oN1SWq2cL3Ng9AZjjBuuot4tL73yyXJyQW0JK4CHBOp8pySNQXhB4ZkBctea0EpL2CMexEjq49MEy75ngbELVUmtAomeLtv6z4YL/ecTyWoc+WzRwzvo/CiGOSq9U8egf8HB9XmWnQ/M8i9A4Iy6n+5xd66IQJIKsQ8520/9EHsvtB+qFw3H4eKt8m0+seVPtIFAYt/k/LyXb2gfwhvlSh76cZz1unVyezkifsrrBWcJBLkNqfI1Nel1GvvcqFyPoruXAZn1EjceqpxM5ImRC1dsLjSTuEHNqeO6yjvCxXCjxNFSqPdHJ/s3R1dYQLfqh2tP3m/0Gy3OMAosy4w/sknKi7CUgQHVtAuyeL3L8Hi5NauXSSXRh20tqwdkEDMxaNZeuo7Xcu01u1SBIjCbOo461w56tiYRIJ2dXaRgeIwYWYEChGNUbwMGyMFB4iCekF/S+PtIYlunIb3TqKplHac6G3OFau/0HyQgv4NHcuzOE+4R47WbSyTFMQ9YD5dgaDv5QMAtzO7RKkmcY5mvJq18Quod0nQOP+B7jby8xzmW9i096ppPZj+kEF7i8dCK+XFFu30G2/VKcn2N15Ke9wb5PLdQ94BK87uePIqpLj/77aWFOdzZvSXXsl8U/e1gLrCMfBDUU1ESrFogNBj2VYi6wWod0bOaQt/QNEN+ljIQM6lqFG9sA56sWzyNr2udEwC5cJbm9J2JyyY5owWfCuGqv8RHh77RACx/S6zvma3uCFWVOLYhlcEVDPcitXOgz/pLsRt/wLG4hfMhCineqFKtvsENmWjlncev5yYLdNNpHJq+Eyynt6UfjX2jCRFfMv+URopebsnrT2ZihTdgs6Tap3O8GJMRjpm8va2/GPNzcPe55gqB0E7ApmRXqvY4WODDkOQMJRFCMf0LZFbXpk5pbEWPZmLQIuTnQDMwkwRWCg336CEQuAAJeoAQ43CzhnmzIc0+j+ncPPbxi7ZioVLclcyD0fIbtNGQatwcfUNXwI6KAdVLyYCbDLWOOM0Bv29w7Y40h+a9iAAyEi2yYkYS7U9mc1AjpNEaoN6x2fX6iMGwc3rTjMNoT2PMy/lNmxWoyyM253e3HRx1KRd2pa7EBzwYiJJlWZvMiZa/k/pNPLIG2YIDpYpXFs1FyrPTGoLYBKVTiRTXvTcg3AEwPjlPHz0lLG80gikOwWi99IBJhslwDlpLq25HYy4N5WVtiP+Bi0dwLK59g9HaxjBrdRqKme10s4JZqdfYaCMrfwBq79fAxfmYZUeU/gRl0jN4QybYJs+uS/9pQ7Umf46o0i7j2E6UgaEN21IWbOWddhMIkuaRMQvKCxUjV0ghW6Zz+nnVd0+cWb8SDMy/LVcAx2yA3s67/LfCbZljA0/auG4Siv5UP/P6B7iZbC+p/CoJfS7R2DFUQLTkucI2mpMnUlLg1ybqjIqkHOaWW728+ivsC+BaHazHPeR+478AIEKzwymjgPOlJ0u6kO4tFkdKtd5CaJpQ6ZtyMxhAZjyfvZcJzzaIVBZbmtOn/r8Qxq4Fizso6Os9UgIWJuzrWDkZ4MnOzlZ9xpGRBcDkPShMmZuzMD2YMi1fhDtsT+HV/UchmxhkPyx3L5kgkwpqR6jnEqDqlSP7RhWLceeOz7Qfu0//mf8RqaRYZKetYHH4TBJRyLtI/R3IcGlpCYe+fbGluae8eHazpeQZ15bO91hET/8NP0ZUPFSSsiDy/tGAJYCvvLYz5UNg9UgqWLC5KjYYk9V9P6uk+VfaeMr9R/5/gLc3xxSbk9Lipn9g1G9wOXjKcdpq5+tX4ulxg4SOWogCi+tzYa1M4ccIi/q5c0/PFqcifWsXPKX0husaIX10YcLeshjE4mNCFl0lt0XW9NrCdNkTFqW9/PS+bzhgu9E+ugJJc9pujvx/DsXVr+bzVzXxNYY/csov37YW0xQykZLN5/l/KH9XaSLUzxOs6L5R9r9oR4Zz2Yb9gxaPB38vGJ266UjNRuImgLKLBu/e24csCwuL2fbN/8pS43oPZV1IqZGymin8Y6ZoZrYAQquCi0TKDXWQ3ebtcYd/9wmeiGAXA/7+mPRa+bXn2e/0HEzKbqKwH0aaVwysQw7/0OYiqnGBhTPxVRQfgzC1Q6hAM4mSwIIZqYVtYEbHjB2+7Zxns4gljWYBlf89lAyZ+fpu4zc20UprVUEMnPGXuqlHsrKzRCcVVEuMBgeaQyxYFotffRfXZ4pTrRiGLGBF5fz/hKXvDvESsyiWKlU4qvpuMekGZncOil/Jq/IN6d6C6QsPexD9suH61WbHYxOGi6vksm1LDase4gTZu92nrd6BrM+Fj5jf7qncb07K1Xqwtp+K0g9jnfFc5wzlSeFC5uPZ4RPOlEVwM488cF6GIaiuUGNrWPtyeEBMNoA06EFiK7zOa5c6MenrpwvCoSH0GPfhg89VTN3/MXm5uWJIX29EMx2NYDflYZm26rrxfBmsq3o9XLbPsCte3skdQfqe/HPV5J+OLREjtITsLWPmDzKmRx+7hUBMf4vzAilmUPSCTxOMz+YUlOG69XXD42JTGBfmiuMVHq+V3w0eK3KMZBXIjG1Cy+7FH/cag7uxv12FuaAiWDfsZiQ7WuKWfautN/NeK+zKrNRcKYPiN105BuZON+E80MPGRguUR/a0FRtdIlWtbVkC3lz4UQJ8relpnBbC2mK6VbC0x1s3UnqrLTWjNYr0Ihd6Q5GG87I054D7hYodU2TPG5AmBFlcf2K8cfKLVlumxhxLeS31tPigFDH3o7WNWK+DATO+D/WV1nUxzGhP1oxeMTW/pJwTkPf8nIbhjf6cSitaqwxgjZps897NZHMljrdB6dcsvehMsjVlojK14i/gEQ+PT4ijLMTBi8JWq3UqQHJFt10Sk/za8tiNU8C9uXzp+hgDk3yrFdIfosZUCmeJ143QkLkC/N0cJepPajIqQTv462RSul0tKYgpROgyP2ASQ58Dk59Pzv5S0LbN/TiGVxG7lZkCLl1kT2oXfpPfVeLB4S175jbEiITv0k43H0wVSoxI3ZozhLoUKRGGmBsD3ZgeQl0n9mIagOUvDJt/3VdhEAHmLrN0L+YhbHBljHSsqecsaHs+I/aSCXvywToKvolnOEpaOe4XioiFWzFsLS/l37vQSZZPB6RB7e7AWYPncYR3oRZndoI1M7HBAWAOd//37Q8BPPmPbP4alxmL77FtIymSXR/tcEV3glRAeksVjFI+FnaxqRjrIuUap/AG9TmcWt+f3PWez3vvT6c1G/IYVqQtA0jJOvUg0O/TQe9x4xbRBP25XMar8eWN8NxVl1f84DOcditRAW/vBdw4KSTvjNL5BMXTisEYmv0O3aSg430Ta0Np6/it+GfbARROu8ZdrJkRnlxSkpMDwG1O6WjE5uzQb8i/R34HSdTV5G+I908w+83XVOhxzFtekzXH+COfiNqydjIgubC+pBZMDhmegkGTAQ8J5pyqtaBU+KLzKARaXlRYiGetKNNU1udu6bTAzYntU6Kt9N23U9Ns+PjhAU4p0jFlhiySOwIcj0VhoHpxrHuNPFEPYpQGyLnnTdprpFCD1xaAlYkiko9whOn3J2tbcvmcGCDTzBqAhqqYEMQmjMhhxC6lt6Hqj7QHAH1fh2Kgn8GdqEnsJILOWif0QTTR9BKxST+YN0ea/hSN+OhqUpsJ4kQSEs5LpfhN3hGY5MSVhi2sKdD/spXhFPbll8IybDl2GARcfml7gsoxeVQIkIfFzlkiB7XKSgQaoFl560bi65/ZqeH4VRHiyVHVz4F9bXULqi41vzImclS4yDTvPzbQXVw9eKfuvspUtfQxClTW26bYusMLSPoIGUqa/zxmoo09F+7bUNGH8r294Q7SQ17nSLRIiBgqwhaxWFUpWsK9GiyExgKpTdDCEb/aK4P3JrVXdP9OZUBTCXl8ETsJkuzqocmxScSKJTqMOHyVyaaW9/2LjX2oTbWYRXbTM15L4TF44loKO/zeUEvbpHMhRjNq48pi1UtmzOvk9fg2G7/cdYyI3++p0ZjSmmbaKNOCMuCrP/C9oF9rXuYcBJWBZw2aofNK1y4JoETbORTIWfEEytBijnlmcMPvb/SVAyGXfTS8u792uYbjqk6HHIHjtA6mgJJc+pjPlgkwt6P9zMiGVKOjuAJYZTAIqC/J4L7L+X2+Rk6ewjDVmkunr6CMJTsE4WyF4uE7xAZQEpCLFZmVWowKz6/cYJcObaY30w5gKp7U1U3CJX3A+rhcWXQXO/ih45AjO1oNoMQiUGglzxziqfBxtq7Mg72a8fOdyoD+CTugP0A0ZxTCQ2QbEo4mFonnbQKXgyD8bnU/2e6NiNNxzKHlU85doOE4qmNtjyP0DNa+2L0+CbKFzdDQylh9tadP1FdrNG1MwnUj45YGYLxIvRGJOskK0+1WHpz056ASPG1XPEBf/BjF6NHmZzkvjR/pluakjgN/nhQT9i1VfiEYYS1VJ9ql4WwUHG3Ns0FftBe/z+iqc+Nw6GeOW7+rxcyXFMcy+VcuVe7I5o1SnSweHiHJWAEV8E5ZDy8MEJJy1msBkkKVTylZ5W137r379B3fACf0NTg43UxCymiwBhpoLViZdjEFQ2OpKsDhdIM/lmVSwAHlUVOQjDx0EpNKV2QdayOYyPTiVPLAwPAnne/2q+4W+RI3RfJMJSZtrIzzol9ZSB/bTxDIeHAEJP6lxVtfz9D+NN4GF6/5u+S5opmZvRKbzrFs6M+600KAKlFiBiQ3lXMD5i6r6wZyytvrriY1OTAhBpPoJ0/i0wnRQZwt1Rfp/DJI2cpZwtUc6yzB9V7mUeRxKXeNNq5XgIgYMd0v49aPO7zdnrFQ0TB3BiwIAF7Ja8BFQwlaPsChHNAkp5eLj2f1IG81sBrQEUEVDhVZ5Zhb0b7GWEybuWRbjo7UXUgXTcspru1A/jT8YkvfGL7an03KNXuWHFJxILt+wMYDT8/Y0/S+copqfJaPPJWEcQNyvQXwyBaH2pe2zkLGndhnEttR9Cm0S4olIG18VAWV0f/QYFTB7Oiw64MTyE94wMB5Z51zWSwwmN1YumW+ibCzEU36nKhb10VtuLkPheG0Ywvt0Z0e1av1syFrYCnOC4/CR2FN69tpNFg8xgZUYcfU9v96fD4yNvYKKJxhnQFRpMgJ+AuK2UPz7TEPBReOmqBJ23T4u73LC5ZgnWPXAJvck5fYWvof54PUY4ObB1drnqM2JLYq6mn9v6Pv2t9h5kkr3k+hn6Zfpgbe0f4a61ST4WWvtz/4Cuf0inKwhDqP4nxxK+jN7AMeDBeuRE/LbXDXhlg0iWiZsgosMYQxmclhEeFgI741zlFyx4fasE2wJFfMbEPeH9e30O0XQ+BJV8HgEZZIAaAU62HhfXmJBv74hMjjiLnUTv31UJYzaV77LYTmQX7gvIrMx6+kzlj3GNE3JfACupZb+z+Vq3WJEg9L7VmXA9scp3p78QOpQ8psenx92TuBQZASz/bqWcPoGcDItDuBcnaA5BtA9Kk7p7SbUUBiqzg3VQ77WVOixJyfoPgdWsQgA8XyTH7iF6s7J2Rw1cKdToLJ5RjrQ8/6M3lnvJw2Giz87ZELY7YhvmL1Y/I86jQaT2jDyHYV094S9/pVVggzHEoBWE+EUcifFpYRwQFWE2UMy5/6+yqdio6aeTK4XrV1d65ADUoMusFVTzmjAkbVQ0sGYXmw5Selz/5R88wHn5DM7xbK7GZLzQIlcW5ULQK6r/14bSmJz6t3pwbmgSffM9ozl6CPXwAakDci71N5NPKshG7olkqSXZ1iRpSH9PK7JXNI8DgtwFtriiz4bazHTKLoM0ISzbD6U7jFbAZOvj279sO26+iK+yJ1Xz2bJgXurYGals3GHu32hUNWwwUJ/fC5LFWFpxulIh8J9raXzjd1BGbgN7FvQLvy+DqOqRJZQz+gMJ9Lztw+ftWQvvGI1T2sSxNBQwfrs9CaIAMrb3yBoJRiHfx5Z5TQ0sHLvUqhRSR2hdzbodWhPQ7P14Az6blbA/hLl7PkMxI0VRJxt+PzIp/pT6vFxN79qQjunZ7K3sv+vs5fwVdOxLmHB7SKeb7RyhJXTGtmg8NS8V1T9X9C+OMklsh5czk6oHQ3lzBAWQtzrk7cBCSXj3vwpywm9fayeutfFUKPa+GTu2SEdo+lV30Xx/WlcDkiYWQLEbK4wdUEeFpUChgXCCsVTwbj8Tsa4pPOw2qYP6XXew+aYuQp+aoM+pkSvjc0RvLRuS31T9wp7ViIvB+m0HfUdW08Qy3LsCcGyjhFd4yffcoOb7+Zx5mvYowCTmNoH2ZJbit5KwKw558vTdDAiQitNdTpirsna2LbwLj4xoCLT1JL3OkeCt15AHsHwVqKHRE4YgcA5JQFanwBqI7Fd7Wq31wF8mYmLleRbsgEx2ms462cONymUbxE6zgHCrkuw/bNOqt8Qm8ZXSJqMeIJtcf8vUshLMiUlZK8YSmceV7QLJ6V+Ds2sveMDmfPvLhdKNjQKCRbGu5E/3M9yDq3BpcjFiM59cJFW5VMoerpNqge5R0xQHwWOgaiS0LXBKVw3vebRpUjcZ8xCes6M9HYxWpDHUBpKHs/wj58kI5aK83zTQF+Hc6qm0rTzTE8yL/ZwCz9PAp4zQsX5vLaYHqupVN44e6UqkMISedMQeBOJr1aXnUMAkXVdggiBSDw8zBkthqr+4EbeSvtMuAFyqVaaGk9H4YsqfnN3nFpS/UY5dvfXDS8x79Nsyq9vNvRrx9M+Z0xGlE4sUrAFNVcee0CnC1g2c3Px8ucaULnLSleBT10MA47R8qc4T9Vl7WTUBbaUPej34yX5DayCQIeGZ2hqCIbmkhopr+rC9tCVVDagARsqNvFaUhB4biMfdRmi9WQNDc8dLiwW9Sa9md0wxesk5DhqFt3bGVf0HFOCZLAJuhSXY7+aDLo72pcvgv7CVgRKoIHXAGixCfk1jIgHb653j6vtbJKSeyMfg1HhHj2cIPe8h6ivb2UWUMAPt9v5zqLaC3sgVgEBAlsOWyen2S8R37qBAOWe/wP9YjszHNiFIo3vsrrIBEl4s/rNgEAdpc18ZeetFSTMqvBm3EpqOA+J1rNYKyehnjdGp9HW4VQdGFe6mvdm0yp+hiq+/S1hMsggmME4fvoBqlR1GJNdxOxmJLHo9/irvU8mali5wPODZkQUL5ofbeA+q9uYMDs9hYULfAuUlHLBu8DzvGgcc2+1WnpWCYI+AJi/37Ajds2I1fNdIJD2Dpk8R0zpjCnmKZfm3pe+ZZZtY/tERDjMSJBQ8jUJzz9c77ugUtHFFkkzN/jGwib+O32/pkJ98f5v3mkiyohQubTNgQn28/1hxlIn89bfb8/rmq+DoZy6dYPeIUhAN6DDWfISAWGInaCeFxZ60JU5pF1kwHATJND+JiLdv1mz1o13G67RgX28q9gJXPdhDZLgQ/v493j4fs9LmD6gE9jAMPu2YKG9O77Wj7FYw+IVLEcuZTtG9QKh+z6csyE2KmdFpnWmu1Xa//D56ZTQ2jB3e/m4YcvzTBA1rJnoEA57VZYAQKJkVn6RWxfYLJOsN5ExBv0zzyNQaPndYfPq4s8HJ896F6Nnwlmr5fUhtSYhhm0ZGPicVF9aFDb6Tfg0Lp01rinefKMySk8Er0YCWNpoYm8tZmMSt3KJle2Ghdj/ZlxVSiByg5b+MiGgWKpempCo79sTBS7mmJ0sicOLdvR8aAFYTMFYauIhgZp8xlTOXNgYP0fJXYHF/aG7zh36DOvgEO0lCt8j4gvL+0GSVvcQJ5JfHMFwuHfxwc29cqh5heeKhX49ucWK1EgZLOQz1i78C8HMYfnWANLTdf9Mw1TWS/sF3Rr2vzS0t1xc21jbtVh/nTkDcm4yq+xd/Y7KrJIH36uXALwH4flRMNq3hAoxZYv68HerzR4qvboud+8Rf9qvHqQ9PkHtxBH3JoMZl30LE+1YTpAM5P4FrlHlc7n+/sRBYj1ZsDWkm3k3jVxwMNnwo4KmJe6ei2NFLN6d0V5uvXg6sdVwLyIPdYgglL++CUPYh+SK+TL7cT39yBEBFU921E93k/POTqTnGS7Nimmmg04aFLiF34JTAuWRW93hcdYTLq/qWvH0XYYBt/HwWZsEUiwGepLGI7awOu9Bkod2f8tPdZDcEetciW+SXJvF28tudEwNE9V5DpdDSmU6tOyvSqPSZEIHPvYFLle6A2cSwMAR/y3MMPA9qImidrQ+PEMNCxV6CpdYdyFWV5WiEJ/VQX3/ZQhstYmJJSrrWkTt8aS3KBzDtHEbTlFdmhmbvoCiQ8bU/Zh88mVQ1b/Q6D4X7kNBCB0niuCROymlcN3/6hlCBN6Ar42mGVy4Fi9wnrkqovAJQHHHRQp09m/EVJoVw2FzRlxoUW80YZ05KLTXfWC/2VlROt1HJnINgfQ97jYmraehmhoGl8BR1GilOqqR5HO2phdIGGBuh8ZQJuUaiLH8cm21SKWPuJxqir9v8dxGwBl8pXUpuqXRcK58m+7a4rhiGMrs/RmgS1wiRSTFxBJYxDrhRCeIa1w5ohKipBDBd8mVJFhdYBnKK5CeERR+GFrn87z28AKydUTfHajqdSm6oBdEsEM3maF9bTho3DKeXZinhq+ArVlFPKGVqJ4izJPNV/AjKNMja/4QofABQOLrlK+h5sTjRZlSOIWCHo5AVVO62Kt51wthkozmKCJXGKNtTCnqyJb+7SUbp94GKKeDO8Ppj8DtTx7CV2plx/P7R5hHYd8bmxoh95xhSS9Gnd5t1aa8jM/TjLDdkqX7Tz9btsRuV72PFSDIli6NjKVZf5dtDJlw6qRXmr2z0MYPc+ao3Gfti7FWOMFssDF4wp3u5Tem/PMLIzybZGB+3LDXFtlCtKg09aS4TbOL9vr5UFrDIhF2jbaAUoMStuBVMn8quSrKNihxRtsQo4k9P45N+e8Rok8kFSpmPJOAwHK/aBQBS3NO7mkXqFIBPnwTr2b28r+51wU8HJbPeZoNBrsVNCCZ589zymEGOyIQKQ5ru/Y/ZORDn8HakhKkgfknJWyl6llyBuHmzaFfE1O/QBfCuk/KbL0I4NMmT8DYLRa4O7BWNt/56pZTz+uVh0ROEel386xs+1FxsAiUS0+qL/EeMfm0zjJ3qtD2WIcFO25sjZTXdQAi/VEIS/cPslZ7n9U/kd8P++krvq7hqARrCpqfbrdkGEju1opn7nQlL9ASiYm8wWY4Du8OXaDn3RZiRzihlBk5f29gEhkqJg62D2CAxySN5Qn2y3fMFnnROwKSQt9Xsa6NskHB8BANX/12rbbYZFeK9OOjkOJnWDvVdNjp7iu2XiZz6aZXhTou3m3lGo20NdyxFK0gAJYiVuF5cYu6URudSxra+VEp7dm3+Jcm86u5XCQQ9/hOSrdxIvtCf5vaigB7d4KnbiezcLUoVUSj8HV3uka/U9ZwEsdoXd3ut9tw3aaQCJONBt7KFcej2EHRFKVT2JmgVfsKTJDHSV8NZ2WdceTo0441tjLrNQsJmBf7FfmLSQnIcDOm7pRNmROHTxMCbXnR5kFAmgvsUFo2XjKfsvsaCEvh2newLx3UNC86uPt1qySYZuvNlIHyiLt+xzR5lrLhCO14PLeZQIQssrEoPDGAOiEbQTgab0oKwBKbGHiVQFwmCe16GrLEXEnynRuHpjZKJJ3IywIouqZkD3LdpaSeLfLCLO3wz04UVpOPPTmATFI4s1fxZl2qFSYKJGpSzijXwShkuq+DbZko8qwwaDbb68zb4jAuJOY6dHD7qCQUxgpuDUGegW2id09Sj6CHoH2BD29tnulyGl8Co7nnYaCbiFpY7vaiCP+1QJgvOIc5cCix2y9M9TWRUHry5C5xeC6vz2QyKJAyiZYEHdh9u/qAO2gfgt8VlUnLy7OrnpY15mqHnIwVvwQEHm33IJP2K79DxGWY5UpuQZ7XU+d370xteM1ZUYeUJik4Eq8yiQqJyHTCba71+jj3YlVKhs1swRzUpgklD/biXqZVXZHARoR0dTg9ypxZ2p77A3trQmkXOH510jACovu7CIgphj9GBMSSSxzuVB3SmeamoG5LOm/vafoEFMt+7mY+PLfS0ISdm+4Yg0p3efqmGBFbcm9i3K5WOdSR9rRN13Ud6GFTxglPYbhh159bVILGbhWDW50OxYIIO3iSgC5H8Gl9teS+uDTp7xSHoldtDIFPI0AW8s9Fs/jdiJ30lPJ6YNoH8gBQ+PyTnJqouTT4+8S1g4yMtD8plm3tSPvCUQhVs9ag/84hIiEWv3dPuJBqvJ9nERAo5PL1WLvFviPg9xoRrDqne1p97JFRXoNqXPJjKPfAYt0TCh8QGEFIG3Xf0KXQ+jCznBb+xhvjwEscw2gKnJVHTJSO5eQoV2Kcr164OB8LGSWRnGXLIk5v57lzDIDjs/2/8fvgVIDjrKg4aXqhPW0XNgC2rrCDKDVwvpts/eLUNpwCUOCnTuOuh5V+1kstyV+vNSn2eAu/UG1E3udW0HBwtcjjt8iG3e95pwQ9Hh9pbWuYFww5skaqsRNtjuHJIvAHRsOzdEjouCtIUWB6wG8QziVRcknHLmDoVrheluOLiVee9OECkrzV40v4dz1ZucAo0NgcysW2SjRI8sc/qpctlQv9bHg5+RUEaP1VhjaagXamwyJwc5GhxJ9lBnkL4IUJdZpp+wvQuTBe/G4uQE4oS6b/XxSojOdZXNXSWLWMuZ0eUEmUm5ti2eql3xTt2oP9AuepYZ49AY8GcRarCibuNwWQIG3bQypnEd/xLdQejNum2VhDLqWEcKO9MSuMEIxn9ecVmFWhAyWcF9OCozpQH+9B4nldlzzUjDTftlR3bB3sZysxwMAyiA4qQjtrHYe6w90mF0CMwaT94465PRHOOaPfuJS726C6+ifasdsPCkKy2HNRx7BzAo3HyI9u+d8mTixrvCTrLN1dEnyMBQty+qfK3LMd6+2tGQigu/CwM4zTFjEfB3/5t8vD+7GvChKpyuSQ/hb3+y+w3zGBX0zBV1JvUTLFsw2kYiGfGumTKoHvZ+ghd8QhLDo5VPfOdF6YBz07Q585ym0FMNoi1YxuRTeOt4IDXQP+D+lUO9RekSbHUuEWG4+Kh2HS/oVmMWm7vJMbFzNyYlKoWrtT9Pc7UiEi6eJkNVZC7QaI8LAq0aT/5Dt4ZxaTsekQ2XyaZx0mt5t0q7QIoVdhd0X+dHM5MKSfy1x2Tk9jqk2UBG1tBE94G3VE2aMg3Q04AYbhRukhST06NGhV2OO7dg4D5Bs962SuVCVQhicACsVZTcF5j4axQiAW/E0i7s5FPwSwzEOh4ePHA9UpY3ciBw73AGTf65FRmT6w4COyyRCaLAfIX6SJBpXkKbFLIyddxgsHT4o2verstZ10QYfXazPYJuTnPeMe66vRH4ZVz/Qrey2puwZDXsUkinzOckySrpK8lpqvb4Cd+byKQBEPSIpseImc9sayTPmwir32GiuO6X9/fWck4MJtMlasbhP9P/HtDau7WPERfqtR9y0gzMErBAmtEw5NU9xY15vHf5ehmsu4Pby8FPeeTxzgjevsH79rS7KgXZFERZvqe85718i7unGTQfzFS4Q8LSEBOeG2U+64sDO6LG/IwY8/GI74D2o9UukUV+/Jm5UN5n+o9R54gA3h4LMI1KogDJvaMUDCruJifcqVDVQ/LMxQ8SWPJJZR1Ct9F2hZtfkmD1DuGVQwT4LDl8Uwo9PZKq/IRMTl/BjuhlwZcUpG16USWHLqgE56I5WUuOPlTXeNjN9N4M+RPFqQ1yMtFW7Z76HF0vk7uCUVJhlEn5Oo3N9c4wJRnQrtTin4x78NuzbRJl9iAhlza3Jr6CkukbiBhAoJokpPhNVYE8O/FgQgzaawx0wpKXyPl/z9wgra9Byl6Mxp3EaKsWaPFzvwoOIC5LN0Xh+FzdRXLqbYtaGs7UORpu0ghKHf+2wCDDnW11U5+obnnSGM0XVnBjmvGk1n6HnQQsv4i13vN+EL7hqknMBNzvJnuw9pq1N/zG6gCAks1lNjuPxkrD+EFpYcQIdiuvBbUuZSMDHtdlwQivSkZUnCFJ1AK3BELfTyYdHmgRQcESw+7+P4p1SraRGMVr0cQfpGdyty1rbXyxn80WtSnzrPJtmEd3stwbWcUCkWf9LaEbmSmzIRVMbTtlP1Ttf1TVdeMDno6DX3g0A1wxYt149ftsbzgxl7oJXjgCYQQ5zUf8P7NkBzwqmwj6n0VV37ZnuB+05ohkRMy4aSc5NVsefedh5fDDpE5b+4Qc9FvsUkvyLSORStnUd5c+gNf8yYrKjtE0BnQTjxJwgbv4CNSRF5qQu/JKIOtcYixLMm3gYE5u0yMB8KnjXzn4IvG9qaAKmnzHCmomh684MC3/yBOoYo4ggUc3m9XAoAVR1+alxBHCv5lZ9yG+YFzpKcpjWyYyiN9hSS4EbYhf306G5u48HM914dzsmPtH7bYT0z83Oexh/ylzC46crfmpP2YpWH4g0UnsDc7jVirmPHqm0jGq+6B6IDajVEuHXScIlLJxoHEwedMM6IMoRJ9u7GVbBMR/PlCs4FfVQMdSVLoPfKP1xvNtGMsmThCvT3BbVJkrxvzEal4j/EnMefTC6GNA8cc4Su6DX6Jr9evNQotxfDC80PCmIndn3Ar3FGlsNfwovJhzmsWRQG6IvxP9/2TgRu4U7zMjLyUA12MI3kOKrTV+GylxULHnn3f1y04nfCtFwiVmRFUcdqz+WijPA1CLA+u8Kv7bnOc4xBcHyXMUaqQBkGAq9YvRcQp3nWfO/EsAyP7nvaGXeSexgQ5S5spsK+sfWnLlbCJnoa7xCDniEo+QmQZdtRtNlOWsOPoHn2Zi/LXY8+Yp0jsNprxcibs8Wb27PCXGKy96Y8DGu76Wi8BUSrH2+pdrSr4PVnA5k92c/uCqB5OV9uTjRVHV0G6caFNcW7YUf2/O64mr4htP7iEEtYueBZR+zEfy5xYTgXG+r9MPzyFo8HBY/A7myNRjVHkaKio3v3yzDTbLRbeI4V6DMVXU82DANhknP/OLV72BXgc2Yg8aL4lQjBKEfaGZG9+xsHFDff0IWfcflgqcP7/eYVgFLNGYV85HE5GViSKY5lkGGw8KPGseqXDAb8Qwsa16CXzoYPFUo6RKrfKHgBFAsCz2QZ1hdjqlFBKnn/ePLFiLODYuE9xjykLQVuE4XJM8TJKSklwWN/aZiLFLyEMjaa8cKjYSy22zjXI6iIuz0AnoKYY8wkX0c1z92Jzi0iVJ52JGTng3BMe/AcuP/EXusmJxCkt2UIcSvKwuLc9s/CIqtOncdhwnEzujmtT8PwcxNJuIR+T8egUVyZKk3SvgIdC6g/9U3qMfnuqRAhyt8bAIi4Z5BDaNUAbmE7OH53TcDfb6dNcIFZ40kcJIqOhbwRfpt7xgt28H3pkyT3eLIBT/SY0LLv15YoQOmuV3fXEG+hJOkC4qOoWakYzFLmLhpMbgK3mgUhktvIanSsU3BMuZitE/1mm/dM8L8esYtg9mdgwZdqAK1qVlxqEwAOs9IwNY6QSx/nqKCDLZUvRddwIJeQv4e5nWOZFXYrlDb5PGpjDP0qJSd2IIgWIA4fhHFpGxvzIvXSE4PFh27afpPcmcx8/P5c04LQNelELmJGNRHX42k/qt4uCp/a/ZY8ykJ9BX2nwhIvE1yPvCbC5rGwhX3nKQOjMgqM5AMipIhYD4oe9oz49WAda0CJs9LqAT2kG5j7OlgzzQjnQ9U2lJ0pMl2hs75bIKn7DOpE+ePKtw6AaEGADbWk6U+aFENJgaw48vbZ09Pb361fVolfIXefeC5OZV5IgF/kTUO5L5fBVwlOR7Gseh89H0SoKQjxbi8zVObs8HzMJ9H8uVO1VpQX217sOWOqTkQKCv8rPys6WGSXdxu/6zLaqZg2bP5VEEEjsTsKLmKgTqNPa8wp9gxEBrzo8mkjKJseWBXv3iThl15ibtMVXOXIFP8PYVZI/+nK/vx5/hmrwl6sF4zoQ6DqfJipxXyt8ZZCWilIeNqwMAjTPupsmq6I6fQuNkFbrGD+q6HUFB7Yt7sY5iRXDioCb8Wdx9kQJfjH9R51yDPAqzagCm1AfwCwcDczErhQ+uMiQlb940QvYc3QP47SHNpyN/4rfaWV9r+lTpK8jnhhlQ+k2exEg4HH9Br9+IEzM3ImWpJSYUc3Vw2dQIdXWCUF/EAM6wKZ1A1bIaqMSF4X+Uexu7BU2CIo8XMKrB6aaPOsMem5EUJ1ckGROfaPpA2KchLPAWcxEwJtSK6gyd8giyTf9QJXdp7xyTap7+2d1Fv1/Jm1zlwjAkcv2y0HUTXj00uBRLoJsj1fBtQtBEcQFY96TRrmgerqpa07bUkZab5p2LGcWqq7vTnEAOPveQ+T1hA5Xs4hZds7Jytr6soNkjPTdkDOMFT3jB12dZhZeRkhUcllmnxByh4tlfc2bXg3SUYEkpNmUdy5rEthUUlS+v8cZ6CqsVXIKTy6LKdI3VEa1TpzGpUz8lR5ay2IKm9YYQCIMoMNsGDG5t7RhausAG4IaQ8btfKFkxcHZPPO4r/w8FqfkWv2ePXoofnAVCz8+d+sQiISYN9RZuh4h3nXtw63/6dXwD0/0yR3DZdEHtTj8gn5shiYj3rWs80Y0zEph656+XQJKUnAAAA",
    "data:image/webp;base64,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",
    "data:image/webp;base64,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",
    "data:image/webp;base64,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",
]

LOGIN_SCENE = """
<style>
html, body {margin: 0; background: transparent; overflow: hidden;}
.wrap {width: 440px; max-width: calc(100% - 16px); margin: 8px auto 0;}
.stage {position: relative; width: 100%; aspect-ratio: 520 / 278; border-radius: 22px; overflow: hidden; background: #cfe9ff;
        border: 3px solid #fff; box-shadow: 0 10px 26px rgba(255,95,143,.32), 0 0 0 2px rgba(255,95,143,.35);}
.fr {position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0;
     animation: show 12s ease-in-out infinite backwards; transform-origin: 50% 60%;}
.f2 {animation-delay: 3s;} .f3 {animation-delay: 6s;} .f4 {animation-delay: 9s;}
.hearts {position: absolute; inset: 0; pointer-events: none;}
.hearts i {position: absolute; bottom: -24px; font-style: normal; font-size: 20px; opacity: 0; animation: rise 12s ease-out infinite;}
.h1 {left: 18%; animation-delay: 6.2s !important;} .h2 {left: 38%; animation-delay: 6.8s !important;} .h3 {left: 62%; animation-delay: 6.5s !important;}
.h4 {left: 80%; animation-delay: 7.2s !important;} .h5 {left: 50%; animation-delay: 8.4s !important;} .h6 {left: 28%; animation-delay: 9.3s !important;}
.h7 {left: 72%; animation-delay: 9.8s !important;}
.dots {display: flex; justify-content: center; gap: 8px; margin-top: 10px;}
.dots b {width: 9px; height: 9px; border-radius: 50%; background: rgba(255,95,143,.25); animation: dot 12s ease-in-out infinite backwards;}
.dots b:nth-child(2) {animation-delay: 3s;} .dots b:nth-child(3) {animation-delay: 6s;} .dots b:nth-child(4) {animation-delay: 9s;}
@keyframes show {0% {opacity: 0; transform: scale(1);} 4% {opacity: 1;} 25% {opacity: 1;} 30% {opacity: 0; transform: scale(1.07);} 100% {opacity: 0; transform: scale(1.07);}}
@keyframes rise {0% {opacity: 0; transform: translateY(0) scale(.6);} 10% {opacity: 1;} 100% {opacity: 0; transform: translateY(-190px) scale(1.2);}}
@keyframes dot {0%, 100% {background: rgba(255,95,143,.25); transform: scale(1);} 3%, 24% {background: #ff5f8f; transform: scale(1.35);} 28% {background: rgba(255,95,143,.25); transform: scale(1);}}
@media (prefers-reduced-motion: reduce) {
  .fr, .hearts i, .dots b {animation: none;} .f3 {opacity: 1;} .hearts {display: none;}}
</style>
<div class="wrap">
  <div class="stage">
    <img class="fr f1" src="@@F1@@" alt="">
    <img class="fr f2" src="@@F2@@" alt="">
    <img class="fr f3" src="@@F3@@" alt="">
    <img class="fr f4" src="@@F4@@" alt="">
    <div class="hearts"><i class="h1">💖</i><i class="h2">💗</i><i class="h3">💕</i><i class="h4">💖</i><i class="h5">💗</i><i class="h6">💕</i><i class="h7">💖</i></div>
  </div>
  <div class="dots"><b></b><b></b><b></b><b></b></div>
</div>
"""
for _i, _img in enumerate(LOGIN_FRAMES, 1):
    LOGIN_SCENE = LOGIN_SCENE.replace(f"@@F{_i}@@", _img)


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
            st.iframe(LOGIN_SCENE.strip(), height=268)
        else:  # purana Streamlit
            components.html(LOGIN_SCENE, height=268)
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
