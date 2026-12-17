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
from src.insights import generate_insights, interpret_request, run_analyses
from src.database import initialize_olist_database
@st.cache_resource
def initialize_database():

    return initialize_olist_database()

try:
    initialize_database()

except Exception as error:

    st.error(f"Database initialization failed: {error}")

    st.stop()

st.set_page_config(page_title="Olist Store Insights", page_icon="🛍️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap');
.stApp, .stApp :is(p,li,input,textarea) {font-family: 'Inter', sans-serif;}
.stApp :is(h1,h2,h3), .stat b {font-family: 'Space Grotesk', sans-serif;}
.stApp {background: radial-gradient(circle at 10% 5%, rgba(124,58,237,.14), transparent 35%), radial-gradient(circle at 90% 15%, rgba(34,211,238,.16), transparent 35%), radial-gradient(circle at 50% 100%, rgba(219,39,119,.10), transparent 45%), #FAFBFF; background-attachment: fixed;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stToolbarActions"] {display: none;}
.block-container {max-width: 1200px; padding-top: 3.5rem;}
.brand {font: 700 1.5rem 'Space Grotesk', sans-serif; color: #111827;}
.brand span {color: #7C3AED;}
[data-testid="stRadio"] [role="radiogroup"] {justify-content: flex-end; gap: .4rem;}
[data-testid="stRadio"] label {background: rgba(17,24,39,.06); border-radius: 99px; padding: .4rem 1rem; margin: 0;}
[data-testid="stRadio"] label > div:first-child {display: none;}
[data-testid="stRadio"] label:has(input:checked) {background: linear-gradient(100deg, #7C3AED, #0891B2);}
[data-testid="stRadio"] label:has(input:checked) p {color: #fff;}
.hero {text-align: center; padding: 5rem 1rem 2.5rem;}
.hero h1 {font-size: clamp(2.4rem, 6vw, 4.4rem); line-height: 1.05; background: linear-gradient(90deg, #111827, #0E7490, #7C3AED); -webkit-background-clip: text; color: transparent;}
.hero p {color: #475569; font-size: 1.15rem; max-width: 55ch; margin: 1rem auto;}
.stats {display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 2rem 0;}
.stat, [data-testid="stVerticalBlockBorderWrapper"]:has(.stButton), [data-testid="stMetric"], [data-testid="stChatMessage"] {background: rgba(255,255,255,.85); box-shadow: 0 8px 28px rgba(17,24,39,.08); border-radius: 18px; backdrop-filter: blur(12px);}
.stat {border: 1px solid rgba(17,24,39,.08); padding: 1.4rem; text-align: center;}
.stat b {display: block; font-size: 2rem; color: #6D28D9;}
.stButton > button {background: linear-gradient(100deg, #7C3AED, #0891B2); border: 0; color: #fff; border-radius: 99px; min-height: 2.9rem; transition: transform .15s, box-shadow .15s;}
.stButton > button:hover {color: #fff; transform: translateY(-2px); box-shadow: 0 8px 24px rgba(34,211,238,.35);}
.footer {border-top: 1px solid rgba(17,24,39,.12); margin-top: 3rem; padding: 1.5rem 0; color: #64748B; font-size: .85rem; text-align: center;}
.footer a {color: #6D28D9;}
[data-testid="stSidebar"] {background: #FFFFFF;}
@media (prefers-reduced-motion: reduce) {.stButton > button {transition: none;}}
[data-testid="stMetric"] {height: 100%; padding: 1rem 1.2rem; border-top: 4px solid #7C3AED;}
[data-testid="stMetricValue"] {font-size: clamp(1.4rem, 2.2vw, 2rem); font-weight: 700; color: #111827; line-height: 1.3;}
[data-testid="stMetricLabel"] p {font-size: .9rem; font-weight: 600; color: #475569;}
[data-testid="stMetricValue"] *, [data-testid="stMetricLabel"] * {white-space: normal !important; overflow: visible !important; text-overflow: clip !important;}
</style>
<style>
.stApp {background: #F1F3F6;}
.block-container {max-width: 1280px; padding-top: 3rem;}
.storebar {background: #1458D4; color: #fff; border-radius: 10px; padding: .9rem 1.4rem; display: flex; flex-wrap: wrap; justify-content: space-between; gap: .5rem;}
.storebar b {font: 700 1.6rem 'Space Grotesk', sans-serif;}
.storebar b span {color: #FFD814;}
[data-testid="stTextInput"] [data-baseweb="input"] {background: #fff; border: 2px solid #FFD814; border-radius: 8px;}
[data-testid="stTextInput"] input {background: #fff;}
[data-testid="stPopover"] button {background: #fff; border: 1px solid #E3E6EB; border-radius: 10px; min-height: 3.2rem; font-weight: 600;}
[data-testid="stPopover"] button:hover {border-color: #1458D4; color: #1458D4;}
[data-testid="stRadio"] [role="radiogroup"] {justify-content: flex-start;}
[data-testid="stRadio"] label:has(input:checked) {background: #1458D4;}
.promo {background: linear-gradient(100deg, #0B3C95, #1458D4 60%, #2A8BF2); border-radius: 12px; padding: 3rem; color: #fff; margin: .5rem 0 1rem;}
.promo h1 {color: #fff; font-size: clamp(1.9rem, 4vw, 3rem); padding: 0;}
.promo p {color: #E1ECFF; font-size: 1.1rem;}
.promo em {background: #FFD814; color: #111827; font-style: normal; font-weight: 700; border-radius: 4px; padding: .2rem .6rem;}
.stat, [data-testid="stVerticalBlockBorderWrapper"]:has(.stButton), [data-testid="stMetric"] {background: #fff; border-radius: 10px;}
.stButton > button {background: #FFD814; color: #111827; border-radius: 8px; font-weight: 600;}
.stButton > button:hover {background: #F7A600; color: #111827; box-shadow: 0 6px 16px rgba(17,24,39,.15);}
.footer {background: #172337; color: #C3CBDA; border-radius: 10px; border: 0; padding: 2rem; text-align: left; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1.5rem;}
.footer b {display: block; color: #fff; margin-bottom: .4rem;}
.footer a {color: #FFD814;}
</style>
<style>
/* Use the full screen width for answers, tables and charts */
.block-container, [data-testid="stMainBlockContainer"] {max-width: 100% !important; padding-left: 2rem; padding-right: 2rem;}
[data-testid="stBottomBlockContainer"] {max-width: 100% !important;}
[data-testid="stChatMessage"] {width: 100%;}
[data-testid="stChatMessageContent"] {min-width: 0; width: 100%;}
[data-testid="stChatMessageContent"] table {display: block; width: 100%; overflow-x: auto;}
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


# One card per analysis in insights.py: description and the data it needs
ITEMS = "for every order item, without any limit."
ANALYTICS = {
    "Monthly growth": ("Revenue, AOV and month-on-month growth.",
        "List order_id, order_purchase_timestamp and price for every order item, without any limit."),
    "RFM segments": ("Customers grouped by recency, frequency and spend.",
        "List customer_unique_id, order_id, order_purchase_timestamp and price for every order item, without any limit."),
    "Cohort retention": ("Repeat buying by first-purchase month.",
        "List customer_unique_id and order_purchase_timestamp for every order, without any limit."),
    "Pareto analysis": ("Which few categories bring in 80% of revenue?",
        f"List order_id, product_category_name_english and price {ITEMS}"),
    "ABC analysis": ("Rank categories into A, B and C by revenue.",
        f"List order_id, product_category_name_english and price {ITEMS}"),
    "Customer lifetime value": ("Historical spend and repeat purchases.",
        f"List customer_unique_id, order_id and price {ITEMS}"),
    "Churn analysis": ("Customers with no purchase in 180 days.",
        "List customer_unique_id, order_id and order_purchase_timestamp "
        "for every order, without any limit."),
    "Market basket analysis": ("Categories bought in the same order.",
        f"List order_id and product_category_name_english {ITEMS}"),
    "Merchandising analysis": ("Revenue, units, price and rating by category.",
        "List order_id, product_category_name_english, price and the average "
        f"review_score of each order {ITEMS}"),
}


# Priority order: name, metrics, questions
ROADMAP = [
    ("Sales performance", "Revenue, AOV, MoM growth, category contribution",
     ["Show monthly revenue, order count and average order value.",
      "Show each product category's revenue and percentage of total revenue."]),
    ("Customer analytics", "RFM, repeat purchase, cohort analysis, CLV proxies",
     ["What percentage of unique customers placed more than one order?"]),
    ("Product analytics", "Category ranking, product performance, freight ratios",
     ["Rank product categories by revenue and units sold.",
      "What is the ratio of freight value to price by product category?"]),
    ("Seller analytics", "Seller revenue, rankings, delivery performance",
     ["Rank the top 20 sellers by revenue.",
      "What is the late delivery rate by seller, for sellers with at least 30 orders?"]),
    ("Logistics analytics", "Delivery delays, fulfilment, cancellation rates",
     ["What percentage of orders were delivered after the estimated date, by month?",
      "What percentage of orders are in each order status, including canceled?",
      "What is the average number of days from purchase to delivery by state?"]),
    ("Payment analytics", "Payment mix, instalments, payment value",
     ["Show order count and total payment value by payment type.",
      "How are payments distributed by number of installments?"]),
    ("Customer experience", "Review scores, ratings, delivery impact",
     ["How many reviews were received for each score?",
      "Compare the average review score of on-time and late deliveries."]),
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


KPI_LABELS = {
    "items_total": "Total categories",
    "items_giving_target_revenue": "Categories needed",
    "target_revenue_pct": "Target share of revenue",
    "pct_of_items": "Share of categories",
    "top_10pct_revenue_share": "Revenue from top 10% of customers",
    "repeat_customer_pct": "Repeat customers",
    "churn_pct": "Churn rate",
    "churn_rule_days": "Churn rule (days)",
    "history_days": "History (days)",
    "as_of": "Data as of",
}


def format_kpi(name, value):
    """Return (card value, exact value)."""
    if pd.isna(value):
        return "—", "—"
    if isinstance(value, bool) or not pd.api.types.is_number(value):
        return str(value), str(value)

    name = str(name).lower()
    if name.endswith("year"):
        return f"{value:.0f}", f"{value:.0f}"

    exact = f"{value:,.0f}" if value == int(value) else f"{value:,.2f}"
    if re.search(r"(_pct$|^pct_|percent|share|_rate$)", name):
        return f"{exact}%", f"{exact}%"

    # Shorten only very large numbers; the exact figure stays in the tooltip
    for size, suffix in ((1e9, "B"), (1e6, "M")):
        if abs(value) >= size:
            return f"{value / size:,.2f}{suffix}", exact
    return exact, exact


def show_kpis(row, per_row=3):
    items = list(row.items())
    for start in range(0, len(items), per_row):
        for box, (name, value) in zip(st.columns(per_row), items[start:start + per_row]):
            shown, exact = format_kpi(name, value)
            box.metric(KPI_LABELS.get(name, pretty(name)), shown,
                       help=f"Exact value: {exact}" if shown != exact else None)


def show_metrics(result):
    """A single-row answer reads better as headline numbers."""
    row = result.to_dict("records")[0]
    show_kpis({name: value for name, value in row.items() if not is_id(name)})


def question_box(label, key, area=None):
    """Send a free-text question to the agent when Enter is pressed."""
    def submit():
        text = st.session_state[key].strip()
        st.session_state[key] = ""
        if text:
            queue_question(f"{text} (Analytics area: {area})" if area else text)

    st.text_input(label, key=key, on_change=submit,
                  placeholder="Type your question and press Enter")


def ask_about_table(name, table, key):
    """Let the LLM answer follow-up questions about a calculated table."""
    slot = f"{name}_{key}"
    answers = st.session_state.setdefault("table_answers", {}).setdefault(slot, [])
    text = st.text_input("Ask about this table", key=f"tq_{slot}")

    if st.button("Ask", key=f"tb_{slot}") and text.strip():
        prompt = (f"Answer the question using only this {name} table. If the table "
                  "cannot answer it, say so and name the data needed. Do not invent "
                  "figures or assume a currency.\n\n"
                  f"TABLE (first {min(len(table), 50)} of {len(table)} rows):\n"
                  f"{table.head(50).to_string(index=False)}\n\nQUESTION: {text}")
        try:
            with st.spinner("Thinking..."):
                answers.append((text, get_llm().invoke(prompt).content))
        except Exception as error:
            st.error(f"Couldn't answer: {error}")

    for asked, answer in reversed(answers):
        st.markdown(f"**You asked:** {asked}")
        st.markdown(answer)


def customise_analyses(message, key):
    """Recalculate the analyses from a plain-English request."""
    with st.expander("⚙️ Customise these analyses with AI"):
        request = st.text_input(
            "What should change?", key=f"custom_{key}",
            placeholder="e.g. use 90 days for churn, only 2017, group by seller_id")
        apply, reset = st.columns(2)
        apply = apply.button("Apply", key=f"apply_{key}", use_container_width=True)
        reset = reset.button("Reset to defaults", key=f"reset_{key}", use_container_width=True)

        if (apply and request.strip()) or reset:
            try:
                with st.spinner("Recalculating..."):
                    result = message["result"]
                    settings, changes, unsupported = {}, {}, None
                    if not reset:
                        settings, changes, unsupported = interpret_request(
                            request, message.get("settings"), result.columns)
                    if reset or changes:
                        analyses = run_analyses(result, settings)
                        message.update(analyses=analyses, settings=settings, report=None)
                        st.session_state.table_answers = {}
                        if analyses[0]:
                            message["report"] = generate_insights(
                                request or "Full analysis", result, settings)
                if unsupported:
                    st.warning(f"Not applied: {unsupported}")
            except Exception as error:
                st.error(f"Couldn't apply that: {error}")

        changed = message.get("settings")
        if changed:
            st.caption("Active settings: " + ", ".join(
                f"{pretty(k)} = {v}" for k, v in changed.items() if v not in (None, [], {})))


def show_analysis(name, table, key):
    """Headline numbers for one-row summaries, chart and table for the rest."""
    st.caption(ANALYTICS[name][0])

    if len(table) == 1:
        show_kpis(table.to_dict("records")[0])
    else:
        if name == "Monthly growth":
            st.line_chart(table, x="month", y="revenue", color="#7C3AED")
        elif name == "RFM segments":
            st.bar_chart(table, x="segment", y="customers", color="#7C3AED")
        elif name == "ABC analysis":
            st.bar_chart(table, x="class", y="revenue", color="#7C3AED")
        elif name == "Merchandising analysis":
            st.bar_chart(table, x=table.columns[0], y="revenue", color="#7C3AED")
        elif name == "Market basket analysis":
            pairs = table.assign(pair=table["if_bought"] + " → " + table["also_bought"])
            st.bar_chart(pairs, x="pair", y="lift", color="#0891B2")
        st.dataframe(table, use_container_width=True, hide_index=True)

    st.download_button("Download CSV", table.to_csv(index=False),
                       file_name=f"{name.lower().replace(' ', '_')}.csv",
                       mime="text/csv", key=f"{name}_{key}")

    ask_about_table(name, table, key)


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
    chart(data.sort_values(x), x=x, y=y, color="#7C3AED")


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

    if has_data:
        customise_analyses(message, key)

    tables, skipped = message.get("analyses", ({}, {}))

    names = []
    if tables or skipped:
        names.append("🔬 Analysis")
    if highlights:
        names.append("💡 Highlights")
    if has_data:
        names += ["📈 Chart", "🗂️ Data"]
    if message.get("sql"):
        names.append("🧾 SQL")

    if not names:
        return

    tabs = dict(zip(names, st.tabs(names)))

    if tables or skipped:
        with tabs["🔬 Analysis"]:
            if tables:
                labels = list(tables)
                if message.get("report"):
                    labels.append("Full report")
                for label, tab in zip(labels, st.tabs(labels)):
                    with tab:
                        if label == "Full report":
                            st.markdown(message["report"])
                        else:
                            show_analysis(label, tables[label], key)
            if skipped:
                with st.expander(f"Analyses not run ({len(skipped)})"):
                    for name, reason in skipped.items():
                        st.write(f"**{name}:** {reason}")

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
    if text:
        st.session_state.pending = text
        st.session_state.page = "Ask"


def clear_chat():
    st.session_state.messages = []
    st.session_state.table_answers = {}


with st.sidebar:
    st.header("🛍️ Olist Store Insights")
    st.write("Connected data warehouse:")
    st.markdown("\n".join(f"- {table}" for table in TABLES))
    st.divider()
    st.button("Clear chat", on_click=clear_chat, use_container_width=True,
              disabled=not st.session_state.messages)


# ---------- Website layout ----------

def open_page(name):
    st.session_state.page = name


def submit_chat():
    queue_question(st.session_state.chat)


def report_cards():
    for box, (title, description, query) in zip(st.columns(len(REPORTS)), REPORTS):
        with box.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(description)
            st.button("View report", key=f"report_{title}", on_click=queue_question,
                      args=(query,), use_container_width=True)


def run_search():
    queue_question(st.session_state.search.strip())
    st.session_state.search = ""


st.markdown('<div class="storebar"><b>🛍️ Olist<span>Insights</span></b>'
            '<div>Brazil marketplace analytics · 2016–2018</div></div>',
            unsafe_allow_html=True)
st.text_input("Search", key="search", on_change=run_search,
              placeholder="🔍 Search for sales, products, sellers, deliveries...",
              label_visibility="collapsed")
page = st.radio("Menu", ["Home", "Roadmap", "Analytics", "Explore", "Ask", "About"],
                key="page", horizontal=True, label_visibility="collapsed")

for box, (name, (icon, queries)) in zip(st.columns(len(DEPARTMENTS)), DEPARTMENTS.items()):
    with box.popover(f"{icon} {name}", use_container_width=True):
        for number, query in enumerate(queries):
            st.button(query, key=f"menu_{name}_{number}", on_click=queue_question,
                      args=(query,), use_container_width=True)

st.chat_input("Ask a question about Olist orders...", key="chat", on_submit=submit_chat)
question = st.session_state.pop("pending", None)

if page == "Home":
    st.markdown(
        '<div class="promo"><em>INSIGHT DEALS</em>'
        '<h1>Big insights on 100k orders</h1>'
        '<p>See what sells, who buys and how fast it arrives.</p></div>',
        unsafe_allow_html=True)
    _, first, second, _ = st.columns([2, 2, 2, 2])
    first.button("Start asking", on_click=open_page, args=("Ask",), use_container_width=True)
    second.button("Browse analytics", on_click=open_page, args=("Analytics",), use_container_width=True)
    st.markdown(
        '<div class="stats"><div class="stat"><b>100k</b>orders</div>'
        '<div class="stat"><b>2016–2018</b>order history</div>'
        '<div class="stat"><b>Brazil</b>multiple marketplaces</div></div>',
        unsafe_allow_html=True)
    st.subheader("Top picks for you")
    report_cards()

elif page == "Roadmap":
    st.header("Olist analytics roadmap")
    st.write("Priority is based on business value and availability of source data.")
    for priority, (name, metrics, queries) in enumerate(ROADMAP, 1):
        with st.expander(f"{priority}. {name}", expanded=priority == 1):
            st.caption(metrics)
            question_box(f"Ask anything about {name.lower()}", f"road_q_{priority}", name)
            for number, query in enumerate(queries):
                st.button(query, key=f"road_{priority}_{number}", on_click=queue_question,
                          args=(query,), use_container_width=True)
            if name in ("Sales performance", "Customer analytics"):
                st.button("Open calculated analyses", key=f"road_open_{priority}",
                          on_click=open_page, args=("Analytics",))

elif page == "Analytics":
    st.header("Retail analytics")
    st.write("Pick an analysis. The agent fetches the data it needs and "
             "Python calculates the results.")
    question_box("Ask any analytics question", "analytics_q")
    cards = list(ANALYTICS.items())
    for start in range(0, len(cards), 3):
        for box, (name, (description, query)) in zip(st.columns(3), cards[start:start + 3]):
            with box.container(border=True):
                st.markdown(f"**{name}**")
                st.caption(description)
                st.button("Run analysis", key=f"run_{name}", on_click=queue_question,
                          args=(query,), use_container_width=True)

elif page == "Explore":
    st.header("Explore by department")
    tabs = st.tabs([f"{icon} {name}" for name, (icon, _) in DEPARTMENTS.items()])
    for tab, (name, (_, queries)) in zip(tabs, DEPARTMENTS.items()):
        with tab:
            for number, query in enumerate(queries):
                st.button(query, key=f"dept_{name}_{number}", on_click=queue_question,
                          args=(query,), use_container_width=True)

elif page == "Ask":
    st.header("Ask your data")
    if not st.session_state.messages and not question:
        st.info("Type a question in the box at the bottom, or pick one from Explore.")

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

                            status.update(label="Running analyses...")
                            try:
                                reply["analyses"] = run_analyses(reply["result"])
                                if reply["analyses"][0]:
                                    reply["report"] = generate_insights(
                                        question, reply["result"])
                            except Exception as error:
                                st.warning(f"Analysis is unavailable: {error}")

                except Exception as error:
                    reply["error"] = True
                    reply["content"] = f"Something went wrong: {error}"

                status.update(label="Failed" if reply.get("error") else "Done",
                              state="error" if reply.get("error") else "complete")

            display_analysis(reply, len(st.session_state.messages))
            st.session_state.messages.append(reply)

else:
    st.header("About the data")
    st.subheader("Brazilian E-Commerce Public Dataset by Olist")
    st.write("Welcome! This is a Brazilian ecommerce public dataset of orders made at "
             "[Olist Store](http://www.olist.com/). The dataset has information of 100k "
             "orders from 2016 to 2018 made at multiple marketplaces in Brazil. Its "
             "features allows viewing an order from multiple dimensions: from order "
             "status, price, payment and freight performance to customer location, "
             "product attributes and finally reviews written by customers. We also "
             "released a geolocation dataset that relates Brazilian zip codes to "
             "lat/lng coordinates.")
    st.write("This is real commercial data, it has been anonymised, and references to "
             "the companies and partners in the review text have been replaced with "
             "the names of Game of Thrones great houses.")

st.markdown(
    '<div class="footer">'
    '<div><b>About</b>Independent analytics project, not an official Olist website.</div>'
    '<div><b>Data</b>Public dataset from <a href="http://www.olist.com/" target="_blank">Olist Store</a>.</div>'
    '<div><b>Please note</b>Check AI-generated answers against the SQL and data.</div>'
    '</div>', unsafe_allow_html=True)