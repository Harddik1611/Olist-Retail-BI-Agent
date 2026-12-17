import json
import re
from collections import Counter
from itertools import combinations

import pandas as pd

from src.llm import generate_response


CHURN_DAYS = 180          # no purchase for this long = churned
MIN_PAIR_ORDERS = 5       # ignore product pairs seen in fewer orders

DEFAULTS = {"churn_days": CHURN_DAYS, "min_pair_orders": MIN_PAIR_ORDERS,
            "pareto_pct": 80, "abc_a_pct": 80, "abc_b_pct": 95, "top_n": 10,
            "cohort_months": 6, "group_by": None, "start_date": None,
            "end_date": None, "filters": {}, "only": []}

# First matching column wins
ALIASES = {
    "customer": ["customer_unique_id"],   # Olist customer_id changes every order
    "order": ["order_id"],
    "date": ["order_purchase_timestamp", "order_date", "purchase_date"],
    "item": ["product_category_name_english", "product_category",
             "product_category_name", "category", "product_id", "seller_id"],
    "revenue": ["price", "revenue", "total_revenue", "total_sales", "sales",
                "total_spend", "total_value", "amount", "payment_value"],
    "quantity": ["quantity", "units_sold", "total_units"],
    "rating": ["review_score", "avg_review_score", "average_review_score"],
}


def find_columns(df):
    lookup = {str(c).lower(): c for c in df.columns}
    return {role: next((lookup[n] for n in names if n in lookup), None)
            for role, names in ALIASES.items()}


def item_revenue(df, c):
    totals = df.groupby(c["item"])[c["revenue"]].sum()
    return totals[totals > 0].sort_values(ascending=False)


# ---------- Analyses ----------

def pareto_analysis(df, c):
    totals = item_revenue(df, c)
    share = totals.cumsum() / totals.sum()
    target = c["settings"]["pareto_pct"]
    needed = min(int((share < target / 100 - 1e-9).sum()) + 1, len(totals))
    return pd.DataFrame([{
        "items_total": len(totals),
        "target_revenue_pct": target,
        "items_giving_target_revenue": needed,
        "pct_of_items": round(100 * needed / len(totals), 1),
    }])


def abc_analysis(df, c):
    totals = item_revenue(df, c)
    before = (totals.cumsum() - totals) / totals.sum()
    classes = pd.cut(before, [-1, c["settings"]["abc_a_pct"] / 100,
                              c["settings"]["abc_b_pct"] / 100, 1], labels=["A", "B", "C"], right=False)
    table = totals.groupby(classes, observed=False).agg(["count", "sum"])
    table["revenue_pct"] = (100 * table["sum"] / totals.sum()).round(1)
    table.columns = ["items", "revenue", "revenue_pct"]
    return table.rename_axis("class").reset_index()


def customer_lifetime_value(df, c):
    """Historical value per customer (not a forecast)."""
    groups = df.groupby(c["customer"])
    value = groups[c["revenue"]].sum()
    summary = {
        "customers": len(value),
        "average_value": round(value.mean(), 2),
        "median_value": round(value.median(), 2),
        "top_10pct_revenue_share": round(
            100 * value.nlargest(max(1, len(value) // 10)).sum() / value.sum(), 1),
    }
    if c["order"]:
        orders = groups[c["order"]].nunique()
        summary["orders_per_customer"] = round(orders.mean(), 2)
        summary["repeat_customer_pct"] = round(100 * (orders > 1).mean(), 1)
    return pd.DataFrame([summary])


def churn_analysis(df, c):
    dates = pd.to_datetime(df[c["date"]], errors="coerce")
    last = dates.groupby(df[c["customer"]]).max().dropna()
    # Measure from the latest date in the data, not from today
    inactive = (dates.max() - last).dt.days
    return pd.DataFrame([{
        "as_of": dates.max().date(),
        "history_days": (dates.max() - dates.min()).days,
        "churn_rule_days": c["settings"]["churn_days"],
        "customers": len(last),
        "churned": int((inactive > c["settings"]["churn_days"]).sum()),
        "churn_pct": round(100 * (inactive > c["settings"]["churn_days"]).mean(), 1),
    }])


def market_basket_analysis(df, c):
    baskets = df.dropna(subset=[c["order"], c["item"]]).groupby(c["order"])[c["item"]].unique()
    singles, pairs = Counter(), Counter()
    for basket in baskets:
        items = sorted(map(str, basket))
        singles.update(items)
        pairs.update(combinations(items, 2))

    total = len(baskets)
    rows = []
    for (a, b), n in pairs.items():
        if n < c["settings"]["min_pair_orders"]:
            continue
        for first, then in ((a, b), (b, a)):
            rows.append({
                "if_bought": first, "also_bought": then, "orders": n,
                "support_pct": round(100 * n / total, 2),
                "confidence_pct": round(100 * n / singles[first], 1),
                "lift": round(n * total / (singles[a] * singles[b]), 2),
            })
    if not rows:
        raise ValueError(f"no item pair appears in at least {c['settings']['min_pair_orders']} orders")
    return pd.DataFrame(rows).sort_values(["lift", "orders"], ascending=False).head(c["settings"]["top_n"])


def merchandising_analysis(df, c):
    """Revenue, units, price and rating for each category, product or seller."""
    groups = df.groupby(c["item"])
    table = groups[c["revenue"]].sum().to_frame("revenue")
    table["revenue_pct"] = (100 * table["revenue"] / table["revenue"].sum()).round(1)

    if c["quantity"]:
        table["units"] = groups[c["quantity"]].sum()
    elif c["order"] and c["revenue"].lower() == "price":
        table["units"] = groups.size()          # one row per order item
    if "units" in table:
        table["revenue_per_unit"] = (table["revenue"] / table["units"]).round(2)
    if c["rating"]:
        table["avg_rating"] = groups[c["rating"]].mean().round(2)

    table = table.sort_values("revenue", ascending=False)
    n = c["settings"]["top_n"]
    if len(table) > n:
        table = pd.concat([table.head((n + 1) // 2), table.tail(n // 2)])   # best and worst
    return table.reset_index()


def monthly_growth(df, c):
    month = pd.to_datetime(df[c["date"]], errors="coerce").dt.to_period("M")
    groups = df.groupby(month)
    table = groups[c["revenue"]].sum().to_frame("revenue")
    if c["order"]:
        table["orders"] = groups[c["order"]].nunique()
        table["aov"] = (table["revenue"] / table["orders"]).round(2)
    # Months with no data stay empty rather than counting as zero
    table = table.reindex(pd.period_range(table.index.min(), table.index.max(), freq="M"))
    table["mom_growth_pct"] = (100 * table["revenue"].pct_change(fill_method=None)).round(1)
    return table.rename_axis("month").reset_index().astype({"month": str})


def rfm_analysis(df, c):
    data = df.assign(_date=pd.to_datetime(df[c["date"]], errors="coerce"))
    rfm = data.groupby(c["customer"]).agg(
        last=("_date", "max"), frequency=(c["order"], "nunique"),
        monetary=(c["revenue"], "sum"))
    rfm["recency"] = (data["_date"].max() - rfm["last"]).dt.days
    recent = rfm["recency"] <= c["settings"]["churn_days"]
    repeat = rfm["frequency"] > 1
    high = rfm["monetary"] >= rfm["monetary"].quantile(0.8)
    rfm["segment"] = "Lapsed"
    rfm.loc[recent, "segment"] = "Recent"
    rfm.loc[recent & high, "segment"] = "Recent high value"
    rfm.loc[~recent & high, "segment"] = "Lapsed high value"
    rfm.loc[repeat, "segment"] = "Lapsed repeat"
    rfm.loc[repeat & recent, "segment"] = "Champions"
    return rfm.groupby("segment").agg(
        customers=("monetary", "size"), avg_recency_days=("recency", "mean"),
        avg_orders=("frequency", "mean"), revenue=("monetary", "sum")
    ).round(2).reset_index()


def cohort_analysis(df, c):
    """Share of each first-purchase month that bought again N months later."""
    data = pd.DataFrame({
        "customer": df[c["customer"]],
        "month": pd.to_datetime(df[c["date"]], errors="coerce").dt.to_period("M"),
    }).dropna()
    data["cohort"] = data.groupby("customer")["month"].transform("min")
    data["offset"] = [(m - f).n for m, f in zip(data["month"], data["cohort"])]
    counts = data.groupby(["cohort", "offset"])["customer"].nunique()
    last = data["month"].max()
    rows = []
    for cohort, size in counts.xs(0, level="offset").tail(12).items():
        row = {"cohort": str(cohort), "customers": int(size)}
        for n in range(1, c["settings"]["cohort_months"] + 1):
            seen = cohort + n <= last
            row[f"month_{n}_pct"] = (
                round(100 * counts.get((cohort, n), 0) / size, 2) if seen else None)
        rows.append(row)
    return pd.DataFrame(rows)


ANALYSES = {
    "Monthly growth": (monthly_growth, ["date", "revenue"]),
    "RFM segments": (rfm_analysis, ["customer", "order", "date", "revenue"]),
    "Cohort retention": (cohort_analysis, ["customer", "date"]),
    "Pareto analysis": (pareto_analysis, ["item", "revenue"]),
    "ABC analysis": (abc_analysis, ["item", "revenue"]),
    "Customer lifetime value": (customer_lifetime_value, ["customer", "revenue"]),
    "Churn analysis": (churn_analysis, ["customer", "date"]),
    "Market basket analysis": (market_basket_analysis, ["order", "item"]),
    "Merchandising analysis": (merchandising_analysis, ["item", "revenue"]),
}


def run_analyses(results, settings=None):
    """Return (tables, skipped) using default or user-chosen settings."""
    settings = {**DEFAULTS, **(settings or {})}
    columns = find_columns(results)

    # A requested filter is never ignored silently
    lookup = {str(c).lower(): c for c in results.columns}
    for name, value in settings["filters"].items():
        if name.lower() not in lookup:
            raise ValueError(f"the data has no column '{name}' to filter on")
        wanted = [str(v).lower() for v in (value if isinstance(value, list) else [value])]
        results = results[results[lookup[name.lower()]].astype(str).str.lower().isin(wanted)]

    start, end = settings["start_date"], settings["end_date"]
    if start or end:
        if not columns["date"]:
            raise ValueError("the data has no order date column to filter on")
        dates = pd.to_datetime(results[columns["date"]], errors="coerce")
        keep = dates.notna()
        if start:
            keep &= dates >= pd.Timestamp(start)
        if end:
            keep &= dates < pd.Timestamp(end) + pd.Timedelta(days=1)
        results = results[keep]

    if results.empty:
        raise ValueError("no rows match those filters")

    if settings["group_by"]:
        group = str(settings["group_by"]).lower()
        if group not in lookup:
            raise ValueError(f"the data has no column '{group}' to group by")
        columns["item"] = lookup[group]

    columns["settings"] = settings
    tables, skipped = {}, {}

    for name, (function, needed) in ANALYSES.items():
        if settings["only"] and name not in settings["only"]:
            continue
        missing = [ALIASES[role][0] for role in needed if not columns[role]]
        if missing:
            skipped[name] = "needs column(s): " + ", ".join(missing)
            continue
        try:
            tables[name] = function(results, columns)
        except Exception as error:
            skipped[name] = str(error)

    return tables, skipped


# ---------- Plain-English settings ----------

def interpret_request(request, current, data_columns):
    """Ask the LLM to turn a request into settings. It never runs code."""
    current = {**DEFAULTS, **(current or {})}
    prompt = f"""Turn the request into changes to analysis settings.
Current settings: {json.dumps(current)}
Data columns: {", ".join(map(str, data_columns))}
Analysis names for "only": {", ".join(ANALYSES)}
Rules: dates are YYYY-MM-DD; group_by and filters keys must be data columns;
filters look like {{"column": "value"}}.
If any part cannot be done with these settings, describe it in "unsupported".
Reply with one JSON object containing only the changed keys.
Request: {request}"""
    reply = generate_response(prompt=prompt, system_prompt="You reply with JSON only.")
    match = re.search(r"\{.*\}", reply, re.S)
    if not match:
        raise ValueError("the request could not be understood")
    changes = json.loads(match.group(0))
    unsupported = changes.pop("unsupported", None)
    changes = {k: v for k, v in changes.items() if k in DEFAULTS}

    limits = {"churn_days": (1, 1000), "min_pair_orders": (1, 100000),
              "pareto_pct": (1, 99), "abc_a_pct": (1, 99), "abc_b_pct": (1, 100),
              "top_n": (2, 100), "cohort_months": (1, 24)}
    for key, (low, high) in limits.items():
        if key in changes:
            changes[key] = int(changes[key])
            if not low <= changes[key] <= high:
                raise ValueError(f"{key} must be between {low} and {high}")

    settings = {**current, **changes}
    if settings["abc_a_pct"] >= settings["abc_b_pct"]:
        raise ValueError("the A cut-off must be below the B cut-off")
    return settings, changes, unsupported


# ---------- LLM explanation ----------

def prepare_results(results, max_rows=30):
    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a Pandas DataFrame.")
    if results.empty:
        return "The query returned no records."

    text = (f"Total rows: {len(results):,}\n"
            f"{results.head(max_rows).to_string(index=False, max_cols=20)}")
    if len(results) > max_rows:
        text += f"\nOnly the first {max_rows} rows are shown."
    return text


def build_insights_prompt(question, results_text, tables, skipped):
    analysis_text = "\n\n".join(
        f"### {name}\n{table.to_string(index=False)}" for name, table in tables.items()
    ) or "No analysis could be run on these columns."

    skipped_text = "\n".join(f"- {name}: {why}" for name, why in skipped.items()) or "None"

    return f"""
USER QUESTION:
{question}

QUERY RESULTS:
{results_text}

CALCULATED ANALYSES (computed over every returned row):
{analysis_text}

ANALYSES NOT RUN:
{skipped_text}

Write a concise business report in Markdown with:
1. Direct answer
2. One short section per calculated analysis: finding, meaning, action
3. Top 3 recommendations
4. Limitations, including analyses not run and why

Rules:
- Use only the numbers above. Never calculate or invent new ones.
- Do not assume a currency or claim causation.
- The analyses describe only the returned rows. If the query was filtered
  or limited (for example top 10), say they do not represent the whole business.
- Customer lifetime value here is historical spend, not a forecast.
"""


def generate_insights(question, results, settings=None):
    """Generate business insights from SQL query results."""
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")
    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a Pandas DataFrame.")
    if results.empty:
        return "The query returned no records."

    tables, skipped = run_analyses(results, settings)
    prompt = build_insights_prompt(question, prepare_results(results), tables, skipped)
    if settings:
        prompt += f"\nSettings applied to the analyses: {json.dumps(settings)}\n"

    return generate_response(
        prompt=prompt,
        system_prompt=("You are a senior retail and e-commerce business "
                       "intelligence analyst. Provide accurate, "
                       "evidence-based insights."),
    )