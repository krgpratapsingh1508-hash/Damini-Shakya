import html
import json
import random
import re
import urllib.parse
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Meri Daily App", page_icon="💖", layout="wide")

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
.block-container {padding-top: 1.6rem; max-width: 1100px;}
.hero {background: linear-gradient(135deg,#ff758c 0%,#ff7eb3 45%,#a18cd1 100%);
       padding: 1.5rem 1.8rem; border-radius: 22px; color: #fff; margin-bottom: 1.1rem;
       box-shadow: 0 8px 24px rgba(255,117,140,.30);}
.hero h1 {margin: 0; font-size: 2rem; color: #fff;}
.hero p {margin: .35rem 0 0 0; opacity: .95; font-size: 1.02rem;}
.msgcard {background: linear-gradient(135deg,#fff0f5,#f3e8ff); color: #4a2040;
          border-radius: 20px; padding: 1.3rem 1.5rem; font-size: 1.12rem; line-height: 1.65;
          border: 1px solid #f5c2d8; box-shadow: 0 4px 14px rgba(200,100,150,.18); margin: .6rem 0 1rem 0;}
.quote {border-left: 5px solid #ff7eb3; padding: .5rem 1rem; border-radius: 6px;
        background: rgba(255,126,179,.10); font-style: italic;}
.stTabs [data-baseweb="tab-list"] {gap: 6px; flex-wrap: wrap;}
.stTabs [data-baseweb="tab"] {border-radius: 12px; padding: 8px 14px;}
.stTabs [aria-selected="true"] {background: rgba(255,126,179,.18);}
div[data-testid="stMetric"] {background: rgba(255,126,179,.08); padding: .6rem .9rem; border-radius: 14px;}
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
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)
ss = st.session_state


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
    }


def restore(data):
    ss.todos_base = from_records(data.get("todos"), empty_todos(), ["Due"])
    ss.exp_base = from_records(data.get("expenses"), empty_expenses(), ["Date"])
    for k in ["habits", "habit_log", "notes", "budget", "my_name", "partner_name", "my_gender", "partner_gender"]:
        if k in data:
            ss[k] = data[k]
    ss.since = date.fromisoformat(data["since"]) if data.get("since") else None
    ss.pop("todos_cur", None)
    ss.pop("exp_cur", None)
    ss.editor_ver += 1


# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    ss.my_name = st.text_input("Tumhara naam", value=ss.my_name)
    ss.my_gender = st.radio("Main hoon", ["Ladka", "Ladki"], index=0 if ss.my_gender == "Ladka" else 1, horizontal=True)
    ss.partner_name = st.text_input("Partner ka naam / nickname", value=ss.partner_name, placeholder="Jaan, Babu, Priya...")
    ss.partner_gender = st.radio("Partner hai", ["Ladki", "Ladka"], index=0 if ss.partner_gender == "Ladki" else 1, horizontal=True)
    ss.since = st.date_input("Kab se saath ho?", value=ss.since or today(), max_value=today())
    st.divider()
    st.header("💾 Backup")
    st.caption("Cloud restart par data ud jata hai. Kaam ke baad backup download karo, agli baar upload karke restore karo.")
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

# ----------------------------------------------------------------------------
# Hero
# ----------------------------------------------------------------------------
hour = now().hour
greet = "Good morning ☀️" if hour < 12 else "Good afternoon 🌤️" if hour < 17 else "Good evening 🌇" if hour < 21 else "Good night 🌙"
who = ss.my_name.strip()
st.markdown(
    f"""<div class="hero"><h1>{greet}{', ' + html.escape(who) if who else ''}!</h1>
<p>{now().strftime('%A, %d %B %Y')} &nbsp;•&nbsp; Aaj ka din shaandaar banao 💖</p></div>""",
    unsafe_allow_html=True,
)

tabs = st.tabs(["🏠 Home", "✅ To-Do", "💰 Kharcha", "🔥 Habits", "📝 Notes", "💌 Romantic", "🗣️ Baat-Cheet"])
t_home, t_todo, t_exp, t_habit, t_notes, t_love, t_talk = tabs

# ----------------------------------------------------------------------------
# To-Do
# ----------------------------------------------------------------------------
with t_todo:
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
with t_exp:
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
with t_habit:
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
            if c1.checkbox(h, value=h in done_today, key=f"hab_{h}"):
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
with t_notes:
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
# Home
# ----------------------------------------------------------------------------
with t_home:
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
with t_love:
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
with t_talk:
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
