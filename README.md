# 🛍️ Olist Retail BI Agent

Ask questions about Brazilian e-commerce data in plain English. The app generates SQL with an LLM, validates it, runs it on a DuckDB warehouse and returns answers, charts and business insights in Streamlit.

**Built with:** Python · Pandas · DuckDB · LangGraph · Groq · Streamlit

## Streamlit app

**[🚀 Open the live app](https://olist-retail-bi-agent-gheztcbs675qscqdsadahf.streamlit.app/)**

![Home page](assets/home.png)

| Page | What you can do |
|---|---|
| **Home** | Start asking or open a featured report |
| **Roadmap** | Explore each analytics area and ask your own question |
| **Analytics** | Run retail analyses and change their settings in plain English |
| **Explore** | Pick ready-made questions by department |
| **Ask** | Chat with your data and view highlights, charts, tables and SQL |
| **About** | Read about the dataset |

![Ask page with an answer and chart](assets/ask.png)

## Features

- **Natural language to SQL** with a LangGraph workflow and limited retries
- **SQL validation** before execution, with read-only database connections
- **Answers you can check:** highlights, charts, data tables, CSV download and the generated SQL
- **Analytics roadmap** covering sales, customers, products, sellers, logistics, payments and customer experience
- **Retail analyses:** Pareto, ABC, historical customer lifetime value, churn, market basket, merchandising, monthly growth, RFM and cohort retention
- **Plain-English settings**, such as "use 90 days for churn" or "only 2017"

## How it works

```mermaid
flowchart LR
    Q[Question] --> G[Generate SQL]
    G --> V{Valid?}
    V -- No --> G
    V -- Yes --> E[Run on DuckDB]
    E -- Error --> G
    E --> I[Insights and charts]
```

The data is prepared by a separate ETL pipeline: **extract → transform → validate → load → inspect**.

## Dataset

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce): about 100k orders placed from 2016 to 2018.

Tables: `customers`, `orders`, `order_items`, `payments`, `reviews`, `products`, `sellers`, `geolocation`, `category_translation`.

The data is anonymised. The dataset has its own licence (CC BY-NC-SA 4.0), which does not allow commercial use.

## Project structure

```
├── .streamlit/config.toml
├── assets/                # README screenshots
├── data/olist_warehouse.duckdb
├── src/
│   ├── chat.py            # Streamlit app (entry point)
│   ├── agent.py           # LangGraph workflow and query execution
│   ├── llm.py             # Groq client
│   ├── schema.py          # Database schema for the LLM
│   ├── sql_generator.py
│   ├── sql_validator.py
│   ├── query_engine.py
│   ├── insights.py        # Business analyses
│   ├── extract.py         # ETL: read CSV files
│   ├── transform.py       # ETL: clean data
│   ├── validation.py      # ETL: data quality checks
│   └── database.py        # ETL: load into DuckDB
└── requirements.txt
```

## Getting started

You need Python and a [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "your-key-here"
```

Add `.streamlit/secrets.toml` to `.gitignore` so the key is never committed.

Run the app:

```bash
streamlit run src/chat.py
```

## Example questions

- What are the top 10 product categories by revenue?
- Show monthly revenue, order count and average order value.
- What percentage of orders were delivered after the estimated date?
- Compare the average review score of on-time and late deliveries.

## Deployment

1. Connect this repository in Streamlit Community Cloud.
2. Select the `main` branch and set the entry point to `src/chat.py`.
3. Add `GROQ_API_KEY` under the app's Secrets.
4. Deploy.

## Limitations

- AI-generated SQL and summaries can be wrong, so check the SQL and data before acting.
- Query result rows are sent to Groq to write insights.
- SQL validation is a defensive layer, not a complete security boundary.
- Analyses cover only the rows a query returns.
- Lifetime value is past spend, not a forecast.
- Inventory and profitability analytics are not included, as the dataset lacks stock and cost data.