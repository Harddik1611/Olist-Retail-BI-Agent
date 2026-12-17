import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;800&display=swap');

.stApp, .stApp :is(h1,h2,h3,h4,p,li,input,textarea) {font-family: 'Manrope', sans-serif !important;}
.stApp {background: #F7F5F2;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stToolbarActions"] {display: none;}
.block-container {max-width: 1240px; padding-top: 3.5rem;}

/* Navigation bar */
.topbar {background: #111827; border-radius: 16px; padding: 1.1rem 1.8rem; border-bottom: 4px solid #FF5A36;}
.topbar h1 {font-size: 1.3rem !important; font-weight: 800; letter-spacing: -.02em;}
.topbar p {color: #A7B0C0; font-size: .85rem;}
.pill {background: #FF5A36; color: #fff; font-size: .8rem;}

/* Search bar */
[data-testid="stTextInput"] [data-baseweb="input"] {background: #fff; border: 2px solid #111827; border-radius: 99px; padding: .3rem .8rem;}
[data-testid="stTextInput"] :is([data-baseweb="base-input"], input) {background: #fff;}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within {border-color: #FF5A36;}

/* Department menu */
[data-testid="stPopover"] button {background: transparent; border: 0; border-bottom: 3px solid transparent; border-radius: 0; font-weight: 700;}
[data-testid="stPopover"] button:hover {border-bottom-color: #FF5A36; color: #FF5A36;}

/* Hero */
.banner {background: radial-gradient(circle at 85% 20%, #FF5A36 0, transparent 45%), linear-gradient(120deg, #111827, #263553); border-radius: 24px; padding: 4.5rem 3rem;}
.banner h2 {color: #fff !important; font-size: clamp(2rem, 4.5vw, 3.4rem) !important; line-height: 1.1; letter-spacing: -.03em; max-width: 16ch;}
.banner p {color: #D5DBE7; max-width: 50ch;}

/* Cards */
[data-testid="stVerticalBlockBorderWrapper"]:has(.stButton) {background: #fff; border-radius: 18px; box-shadow: 0 6px 24px rgba(17,24,39,.07); transition: transform .2s, box-shadow .2s;}
[data-testid="stVerticalBlockBorderWrapper"]:has(.stButton):hover {transform: translateY(-4px); box-shadow: 0 14px 32px rgba(17,24,39,.14);}
[data-testid="stMetric"], [data-testid="stChatMessage"] {background: #fff; box-shadow: 0 4px 18px rgba(17,24,39,.06);}
[data-testid="stMetric"] {border-top: 4px solid #FF5A36;}

/* Buttons */
.stButton > button {background: #111827; border-color: #111827; color: #fff; border-radius: 10px;}
.stButton > button p {color: inherit;}
.stButton > button:hover {background: #FF5A36; border-color: #FF5A36; color: #fff;}

/* Sidebar */
[data-testid="stSidebar"] {background: #fff; border-right: 1px solid #E7E2DB;}

@media (prefers-reduced-motion: reduce) {* {transition: none !important;}}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
