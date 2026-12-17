import re
import sys
import textwrap
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.agent import ask_agent
from src.llm import get_llm


st.set_page_config(page_title="Olist Store Insights", page_icon="🛍️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;700;900&display=swap');
.stApp, .stApp :is(h1,h2,h3,h4,p,li,input,textarea) {font-family: 'Nunito Sans', sans-serif;}
.block-container {max-width: 1200px; padding-top: 4rem;}
.topbar {background: #0B4FC4; border-radius: 14px; padding: 1rem 1.5rem; display: flex; flex-wrap: wrap; gap: .8rem; justify-content: space-between; align-items: center; margin-bottom: .8rem;}
.topbar h1 {color: #fff; font-size: 1.5rem; font-weight: 900; padding: 0; margin: 0;}
.topbar p {color: #DCE8FF; margin: 0;}
.pill {background: #FFC72C; color: #10203F; border-radius: 99px; padding: .35rem 1rem; font-weight: 900;}
.banner {background: linear-gradient(105deg, #FFC72C 55%, #FFDF80); color: #10203F; border-radius: 20px; padding: 2.5rem; margin: 1rem 0 1.5rem;}
.banner h2 {color: #10203F; font-size: clamp(1.8rem, 4vw, 2.8rem); font-weight: 900; padding: 0;}
.banner p {font-size: 1.1rem; margin: .6rem 0 0;}
.stButton > button {border-radius: 99px; min-height: 3rem; border: 2px solid #0B4FC4; font-weight: 700; transition: transform .15s, background .15s;}
.stButton > button:hover {background: #0B4FC4; border-color: #0B4FC4; color: #fff; transform: translateY(-2px);}
.stButton > button:hover p {color: #fff;}
[data-testid="stMetric"], [data-testid="stChatMessage"] {border: 1px solid rgba(128,128,128,.25); border-radius: 16px; padding: 1rem;}
[data-testid="stMetric"] {border-top: 4px solid #FFC72C;}
@media (prefers-reduced-motion: reduce) {.stButton > button {transition: none;}}
</style>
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
<style>
.banner {margin-bottom: 1rem;}
.stats {display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 1.5rem;}
.stat {background: #fff; border-radius: 18px; padding: 1.3rem; box-shadow: 0 6px 24px rgba(17,24,39,.07);}
.stat b {display: block; font-size: 1.7rem; color: #FF5A36;}
.footer {background: #111827; color: #A7B0C0; border-radius: 16px; padding: 1.8rem; margin-top: 2rem; font-size: .9rem;}
.footer a {color: #FF8A70;}
</style>
""", unsafe_allow_html=True)


TABLES = ["Customers", "Orders", "Order Items", "Payments", "Reviews",
          "Products", "Sellers", "Geolocation", "Category Translation"]

# Department menus shown under the search bar
DEPARTMENTS = {
    "Sales": ("🛒", ["Show the monthly sales trend",
                    "What is the total revenue and number of orders?",
                    "What is the average order value?"]),
    "Products": ("📦", ["What are the top 10 product categories by revenue?",
                       "Which product categories sell the most units?"]),
    "Customers": ("👥", ["Which states have the most customers?",
                        "Which cities have the most customers?"]),
    "Sellers": ("🏬", ["Which sellers generate the highest revenue?",
                      "How many sellers are there in each state?"]),
    "Delivery": ("🚚", ["What is the average delivery time?",
                       "How many orders were delivered late?",
                       "What is the average freight value by state?"]),
    "Payments": ("💳", ["What is the total payment value by payment type?",
                       "What is the average number of payment installments?"]),
    "Reviews": ("⭐", ["How many reviews were received for each score?",
                      "Which product categories have the lowest review scores?"]),
}

# Cards on the home screen: title, description, question
REPORTS = [
    ("🏆 Top categories", "Categories bringing in the most revenue.",
     "What are the top 10 product categories by revenue?"),
    ("📅 Sales trend", "How sales moved month by month.",
     "Show the monthly sales trend"),
    ("🚚 Delivery health", "Orders that arrived after the estimate.",
     "How many orders were delivered late?"),
    ("⭐ Satisfaction", "Review scores across categories.",
     "What is the average review score by product category?"),
]


# ---------- Business highlights ----------

def generate_business_highlights(question, result):
    if result is None or result.empty:
        return []

    prompt = f"""
You are an experienced Retail Business Intelligence Analyst.
Analyze the query results and return exactly 5 concise business highlights.

USER QUESTION:
{question}

QUERY RESULTS (first 30 of {len(result)} rows):
{result.head(30).to_string(index=False)}

STRICT OUTPUT FORMAT:

1. **Short insight heading**
   - Finding: Explain the insight using actual numbers.
   - Business impact: Explain why it matters.
   - Action: Give one practical recommendation.

RULES:
- Use only facts supported by the query results.
- Do not invent facts or figures.
- Never assume a currency symbol.
- Avoid repeating the same insight.
- Do not use tables.
- Return valid Markdown only.
"""
    text = get_llm().invoke(prompt).content.strip()

    # Split at each numbered heading, so a heading stays with its bullets
    parts = re.split(r"(?m)^(?=\d+\.\s)", text)
    highlights = []

    for part in parts:
        if not re.match(r"\d+\.\s", part):
            continue  # skip any introduction text
        title, _, body = re.sub(r"^\d+\.\s*", "", part).partition("\n")
        highlights.append(f"{title.strip()}\n\n{textwrap.dedent(body).strip()}")

    return highlights[:5] or [text]


# ---------- Display helpers ----------

def pretty(name):
    return str(name).replace("_", " ").capitalize()


def is_id(name):
    return bool(re.search(r"(^(id|ID)$|_(id|ID)$|[a-z]I[dD]$)", str(name)))


def show_metrics(result):
    """A single-row answer reads better as headline numbers."""
    row = result.iloc[0]
    columns = [c for c in result.columns if not is_id(c)][:4]

    if not columns:
        return

    for box, col in zip(st.columns(len(columns)), columns):
        value = row[col]
        if pd.isna(value):
            value = "—"
        elif pd.api.types.is_integer(value):
            value = f"{value:,}"
        elif pd.api.types.is_float(value):
            value = f"{value:,.2f}"
        box.metric(pretty(col), str(value))


def display_chart(result, key):
    data = result.copy()
    numbers = [c for c in data.select_dtypes("number").columns if not is_id(c)]
    labels = [c for c in data.columns if c not in numbers and not is_id(c)]

    if len(data) < 2 or not numbers or not labels:
        st.info("This result has nothing to chart. See the Data tab.")
        return

    # SQL often returns dates as text, so convert date-like columns
    dates = []
    for col in labels:
        if re.search(r"date|month|day|week|_at$", str(col), re.I):
            converted = pd.to_datetime(data[col].astype(str), errors="coerce")
            if converted.notna().all():
                data[col] = converted
                dates.append(col)

    left, middle, right = st.columns(3)
    x = left.selectbox("Group by", labels, format_func=pretty,
                       index=labels.index(dates[0]) if dates else 0,
                       key=f"x_{key}")
    y = middle.selectbox("Measure", numbers, format_func=pretty, key=f"y_{key}")
    kind = right.selectbox("Chart type", ["Bar", "Line", "Area"],
                           index=1 if x in dates else 0, key=f"kind_{key}")

    chart = {"Bar": st.bar_chart, "Line": st.line_chart, "Area": st.area_chart}[kind]
    chart(data.sort_values(x), x=x, y=y, color="#FF5A36")


def display_analysis(message, key):
    if message.get("error"):
        st.error(message["content"])
        return

    st.markdown(message["content"])

    result = message.get("result")
    highlights = message.get("highlights", [])
    has_data = isinstance(result, pd.DataFrame) and not result.empty

    if has_data and len(result) == 1:
        show_metrics(result)

    names = []
    if highlights:
        names.append("💡 Highlights")
    if has_data:
        names += ["📈 Chart", "🗂️ Data"]
    if message.get("sql"):
        names.append("🧾 SQL")

    if not names:
        return

    tabs = dict(zip(names, st.tabs(names)))

    if highlights:
        with tabs["💡 Highlights"]:
            st.subheader("Top 5 Business Highlights")
            for number, highlight in enumerate(highlights, 1):
                with st.container(border=True):
                    st.markdown(f"**Highlight {number}**")
                    st.markdown(highlight)

    if has_data:
        with tabs["📈 Chart"]:
            display_chart(result, key)
        with tabs["🗂️ Data"]:
            st.caption(f"{len(result):,} rows")
            st.dataframe(result, use_container_width=True, hide_index=True)
            st.download_button("Download CSV", result.to_csv(index=False),
                               file_name="query_results.csv", mime="text/csv",
                               key=f"csv_{key}")

    if message.get("sql"):
        with tabs["🧾 SQL"]:
            st.code(message["sql"], language="sql")


# ---------- State and sidebar ----------

st.session_state.setdefault("messages", [])


def queue_question(text):
    st.session_state.pending = text


def clear_chat():
    st.session_state.messages = []


with st.sidebar:
    st.header("🛍️ Olist Store Insights")
    st.write("Connected data warehouse:")
    st.markdown("\n".join(f"- {table}" for table in TABLES))
    st.divider()
    st.button("Clear chat", on_click=clear_chat, use_container_width=True,
              disabled=not st.session_state.messages)


# ---------- Chat ----------

typed = st.chat_input("Ask a question about Olist orders...")
question = st.session_state.pop("pending", None) or typed

st.markdown(
    '<div class="topbar"><div><h1>🛍️ Olist Store Insights</h1>'
    '<p>Brazilian e-commerce, 2016 to 2018</p></div>'
    f'<span class="pill">{len(TABLES)} tables connected</span></div>',
    unsafe_allow_html=True)

def run_search():
    queue_question(st.session_state.search.strip())
    st.session_state.search = ""


st.text_input("Search Olist data", key="search", on_change=run_search,
              placeholder="🔍 Search sales, products, customers, deliveries...",
              label_visibility="collapsed")

for box, (name, (icon, queries)) in zip(st.columns(len(DEPARTMENTS)), DEPARTMENTS.items()):
    with box.popover(f"{icon} {name}", use_container_width=True):
        for number, query in enumerate(queries):
            st.button(query, key=f"dept_{name}_{number}", on_click=queue_question,
                      args=(query,), use_container_width=True)

if not st.session_state.messages and not question:
    st.markdown(
        '<div class="banner"><h2>Welcome to Olist Store Insights</h2>'
        '<p>Explore real, anonymised orders from multiple marketplaces in Brazil, '
        'from checkout to customer review.</p></div>'
        '<div class="stats">'
        '<div class="stat"><b>100k</b>orders</div>'
        '<div class="stat"><b>2016–2018</b>order history</div>'
        '<div class="stat"><b>Brazil</b>multiple marketplaces</div>'
        '</div>', unsafe_allow_html=True)

    st.subheader("Featured reports")
    for box, (title, description, query) in zip(st.columns(len(REPORTS)), REPORTS):
        with box.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(description)
            st.button("View report", key=f"report_{title}", on_click=queue_question,
                      args=(query,), use_container_width=True)

    st.subheader("About the data")
    st.write("Each order can be explored by status, price, payment, freight, "
             "customer location, product attributes and written reviews. A "
             "geolocation table links Brazilian zip codes to map coordinates.")
    st.caption("The data is anonymised. Company and partner names in review text "
               "are replaced with Game of Thrones great houses.")

    st.markdown(
        '<div class="footer">Built on the public dataset from '
        '<a href="http://www.olist.com/" target="_blank">Olist Store</a>. '
        'This is an independent analytics project, not an official Olist website. '
        'Check AI-generated answers against the SQL and data.</div>',
        unsafe_allow_html=True)

for index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            display_analysis(message, index)
        else:
            st.markdown(message["content"])

if question:
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        reply = {"role": "assistant", "content": ""}

        with st.status("Querying your data...") as status:
            try:
                response = ask_agent(question)

                if response.get("error"):
                    reply["error"] = True
                    reply["content"] = f"I couldn't complete your request.\n\n{response['error']}"
                else:
                    reply.update(content=response.get("answer", ""),
                                 sql=response.get("sql"),
                                 result=response.get("result"))

                    if isinstance(reply["result"], pd.DataFrame) and not reply["result"].empty:
                        status.update(label="Writing highlights...")
                        try:
                            reply["highlights"] = generate_business_highlights(
                                question, reply["result"])
                        except Exception as error:
                            st.warning(f"Highlights are unavailable: {error}")

            except Exception as error:
                reply["error"] = True
                reply["content"] = f"Something went wrong: {error}"

            status.update(label="Failed" if reply.get("error") else "Done",
                          state="error" if reply.get("error") else "complete")

        display_analysis(reply, len(st.session_state.messages))
        st.session_state.messages.append(reply)
