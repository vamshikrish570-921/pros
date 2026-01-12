import streamlit as st
import random
import pandas as pd
import sqlite3
import os
from datetime import datetime
import hashlib

# ⚡ PERFORMANCE: Optimized config
st.set_page_config(page_title="💕 Love Calculator", layout="wide", initial_sidebar_state="collapsed")

# Custom CSS - FIXED input display issues
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#ff9a9e 0%,#fecfef 50%,#fecfef 100%)}
h1,h2,h3,h4,h5,h6,label{color:#ff4d6d!important;font-family:'Comic Sans MS',cursive,sans-serif}
.main-header{text-align:center;font-size:3rem;text-shadow:2px 2px 4px rgba(0,0,0,.3);margin-bottom:2rem}

/* FIXED: Input field visibility */
input, textarea, .stTextInput > div > div > input {
    color: black !important;
    background: rgba(255,255,255,0.95) !important;
    border-radius: 20px !important;
    border: 2px solid #ff69b4 !important;
    padding: 12px 15px !important;
    font-size: 1.1rem !important;
}

div.stButton > button {
    background: linear-gradient(45deg,#ff6b9d,#ff8fb2) !important;
    color: white !important;
    border-radius: 25px !important;
    padding: 12px 35px !important;
    font-size: 1.2rem !important;
    font-weight: bold !important;
    border: none !important;
    box-shadow: 0 4px 15px rgba(255,107,157,.4) !important;
    transition: all .3s ease !important;
}
div.stButton > button:hover {
    transform: scale(1.05) !important;
    box-shadow: 0 6px 20px rgba(255,107,157,.6) !important;
}

.result-box, .analysis-box {
    background: rgba(255,255,255,.95);
    padding: 2rem;
    border-radius: 30px;
    box-shadow: 0 10px 30px rgba(255,77,109,.3);
    border: 3px solid #ff69b4;
    margin: 1rem 0;
}
.pro {color: #28a745; font-weight: bold;}
.con {color: #dc3545; font-weight: bold;}
.secret {color: #ffd700; font-weight: bold;}
</style>
""", unsafe_allow_html=True)

# === FIXED DATABASE - NO MORE DELETION ===
DB_FILE = "love_data.db"


def init_db():
    """Initialize database safely - NO DELETION"""
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.execute('''CREATE TABLE IF NOT EXISTS love_data 
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                     timestamp TEXT, 
                     user_id TEXT,
                     name1 TEXT, name2 TEXT, percentage INTEGER)''')
    conn.commit()
    return conn


def save_love_data(name1, name2, percentage, user_id):
    """Safe save with error handling"""
    try:
        conn = init_db()
        conn.execute(
            "INSERT INTO love_data (timestamp, user_id, name1, name2, percentage) VALUES (?, ?, ?, ?, ?)",
            (datetime.now().isoformat(), user_id, name1.strip(), name2.strip(), percentage)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"💾 Save error: {str(e)[:100]}")
        return False


@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_love_data():
    """Load love data with proper connection handling"""
    try:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql_query("SELECT * FROM love_data ORDER BY id DESC LIMIT 1000", conn)
        conn.close()
        return df
    except Exception as e:
        st.warning(f"📊 Data load issue: {str(e)[:50]}")
        return pd.DataFrame()


# === ADMIN ===
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


ADMIN_HASH = hash_password("VamJyoRam")
if "admin" not in st.session_state:
    st.session_state.admin = False

# === USER ID ===
if "user_id" not in st.session_state:
    st.session_state.user_id = f"user_{random.randint(10000, 99999)}"

# Sidebar - Admin Login
with st.sidebar:
    st.markdown("🔐 **Admin Panel**")
    if not st.session_state.admin:
        st.markdown("### Enter Password")
        pwd = st.text_input("🔑 Password", type="password", key="admin_pwd")
        if st.button("🚀 Login", key="admin_login"):
            if hash_password(pwd) == ADMIN_HASH:
                st.session_state.admin = True
                st.success("✅ Admin Access Granted!")
                st.rerun()
            else:
                st.error("❌ Wrong Password!")
    else:
        st.success("👑 **Admin Mode Active**")
        st.info(f"**User ID:** `{st.session_state.user_id}`")
        if st.button("🚪 Logout"):
            st.session_state.admin = False
            st.rerun()

# === LOVE LOGIC ===
NAME_TRAITS = {
    "a": "Adventurous", "b": "Bold", "c": "Charming", "d": "Dreamy", "e": "Elegant",
    "f": "Fun-loving", "g": "Gentle", "h": "Happy", "i": "Intelligent", "j": "Joyful",
    "k": "Kind", "l": "Loyal", "m": "Mature", "n": "Nice", "o": "Optimistic",
    "p": "Passionate", "q": "Quiet", "r": "Romantic", "s": "Sweet", "t": "Trustworthy",
    "u": "Unique", "v": "Vivacious", "w": "Warm", "x": "Xtraordinary", "y": "Youthful", "z": "Zestful"
}


def get_traits(name):
    """Get personality traits from name letters"""
    if not name:
        return ["Mysterious"]
    return [NAME_TRAITS.get(c.lower(), "Loving") for c in name[:4] if c.isalpha()]


def get_pros_cons(perc):
    """Generate pros and cons based on percentage"""
    if perc >= 95:
        return ["🔥 Perfect soulmates!", "💍 Marriage material!", "⭐ Forever together"], ["😇 Too perfect to be true"]
    elif perc >= 85:
        return ["💖 Amazing chemistry!", "🌈 Long-term potential!", "🎉 Endless fun!"], ["⚠️ Occasional arguments"]
    elif perc >= 75:
        return ["❤️ Great match!", "🤝 Strong foundation!", "✨ Good compatibility"], ["⏳ Needs more time"]
    elif perc >= 65:
        return ["💕 Growing love!", "🌱 Great potential!", "💪 Will improve"], ["💡 More effort needed"]
    else:
        return ["🌈 Friendship first!", "💖 Hidden sparks!", "🎯 Work in progress"], ["😅 More dates needed!"]


# === MAIN APP ===
st.markdown('<h1 class="main-header">💕 Ultimate Love Calculator 💕</h1>', unsafe_allow_html=True)

# Input columns - Fixed layout
col1, col2 = st.columns([1, 1], gap="large")
with col1:
    st.markdown("### 👩‍❤️‍💋‍👨 **Your Name**")
    name1 = st.text_input("", placeholder="Enter your name 💝", label_visibility="collapsed", key="name1_input")
with col2:
    st.markdown("### 💕 **Partner's Name**")
    name2 = st.text_input("", placeholder="Enter partner name 🌹", label_visibility="collapsed", key="name2_input")

# Calculate button
if st.button("💖 **Calculate Love Percentage** 💖", type="primary", use_container_width=True):
    if name1.strip() and name2.strip():
        # Deterministic random based on names
        random.seed((name1.lower() + name2.lower()).encode())
        percentage = random.randint(50, 100)

        # Get traits and analysis
        traits1 = get_traits(name1)
        traits2 = get_traits(name2)
        pros, cons = get_pros_cons(percentage)

        # Save to database
        if save_love_data(name1, name2, percentage, st.session_state.user_id):
            st.balloons()
            st.success("🎉 Saved to Love Database!")
        else:
            st.warning("⚠️ Calculation saved locally")

        # Results - Main Display
        st.markdown(f"""
        <div class="result-box">
            <h2 style='text-align:center'>{name1} 💕 {name2}</h2>
            <div style='text-align:center'>
                <h1 style='font-size:6rem;color:#ff4d6d;margin:0'>{percentage}%</h1>
                <p style='font-size:1.3rem;color:#666;margin:10px 0 0 0'>
                    Love Compatibility Score
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Traits Analysis
        st.markdown(f"""
        <div class="analysis-box">
            <h3 style='text-align:center'>✨ Personality Traits</h3>
            <div style='display:flex;justify-content:space-around;flex-wrap:wrap;gap:20px'>
                <div style='text-align:center;flex:1'>
                    <h4>{name1}</h4>
                    <p style='font-size:1.1rem'>{', '.join(traits1[:3])}</p>
                </div>
                <div style='text-align:center;flex:1'>
                    <h4>{name2}</h4>
                    <p style='font-size:1.1rem'>{', '.join(traits2[:3])}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Pros & Cons
        col_pros, col_cons = st.columns(2, gap="large")
        with col_pros:
            st.markdown("### ✅ **Strengths**")
            for pro in pros:
                st.markdown(f"• <span class='pro'>{pro}</span>", unsafe_allow_html=True)
        with col_cons:
            st.markdown("### ⚠️ **Challenges**")
            for con in cons:
                st.markdown(f"• <span class='con'>{con}</span>", unsafe_allow_html=True)

    else:
        st.warning("😅 **Please enter both names to calculate love!**")

# === ADMIN PANEL ===
if st.session_state.admin:
    st.markdown("---")
    st.markdown('<h2 class="secret">🔐 **Complete Love Database** 🔐</h2>', unsafe_allow_html=True)

    df = load_love_data()
    if not df.empty:
        # Stats
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💕 Total Calculations", len(df))
        with col2:
            st.metric("👥 Unique Users", df['user_id'].nunique())
        with col3:
            avg_love = df['percentage'].mean()
            st.metric("❤️ Avg Love Score", f"{avg_love:.1f}%")

        # Data table
        st.markdown("### 📊 Recent Love Stories")
        st.dataframe(
            df[["timestamp", "user_id", "name1", "name2", "percentage"]].rename(columns={
                "timestamp": "Date", "user_id": "UserID", "name1": "Name1",
                "name2": "Name2", "percentage": "Love %"
            }),
            use_container_width=True,
            hide_index=True
        )

        # Download & Clear
        col_dl, col_clear = st.columns(2)
        with col_dl:
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                "💾 Download CSV",
                csv,
                "love_calculator_data.csv",
                "text/csv"
            )
        with col_clear:
            if st.button("🗑️ **Clear All Data**", type="secondary"):
                if os.path.exists(DB_FILE):
                    os.remove(DB_FILE)
                    st.success("🗑️ Database cleared!")
                    st.rerun()
    else:
        st.info("📭 **No love stories yet!** 🎉")

# Footer
st.markdown("---")
st.markdown("*💕 Fixed & Fully Deployable - Ready for Streamlit Cloud! 🚀*")
