# Olist Retail BI Agent

Olist Retail BI Agent is an interactive Streamlit application for exploring a Brazilian e-commerce dataset with natural-language questions. It converts a question into DuckDB SQL, validates and executes the query, then presents a business answer, charts, data, and the generated SQL.

The project combines a DuckDB data warehouse, a LangGraph-based query workflow, Groq-hosted LLM models, and a multi-page Streamlit interface.

## Live application

[Open the deployed app](https://olist-retail-bi-agent-gheztcbs675qscqdsadahf.streamlit.app/)

## Features

- Ask retail and operational questions in plain English.
- Generate, validate, and execute read-only DuckDB SQL.
- Retry SQL generation or execution failures through a LangGraph workflow.
- View business explanations, interactive charts, result tables, and generated SQL.
- Download query results as CSV.
- Explore sales, customers, products, sellers, delivery, payments, and reviews.
- Run built-in analyses including Pareto, ABC, customer lifetime value, churn, market basket, merchandising, monthly growth, RFM, and cohorts.
- Customize supported analyses through plain-English settings.

## Architecture

```text
Streamlit UI (src/chat.py)
        |
        v
LangGraph agent (src/agent.py)
        |
        +--> Groq LLM / SQL generation (src/sql_generator.py)
        +--> SQL validation (src/sql_validator.py)
        +--> DuckDB query execution (src/database.py)
        +--> Business answer generation
        |
        v
Charts, tables, CSV export, and SQL
```

The repository also includes an ETL pipeline:

```text
CSV extraction -> cleaning and type conversion -> validation -> DuckDB load -> inspection
```

## Project structure

```text
.
├── app.py                 # Alternate/root Streamlit entry point
├── src/
│   ├── chat.py            # Primary Streamlit application
│   ├── agent.py           # LangGraph SQL-and-answer workflow
│   ├── llm.py             # Groq client configuration
│   ├── sql_generator.py   # Natural-language-to-SQL generation
│   ├── sql_validator.py   # Defensive SQL validation
│   ├── query_engine.py    # Direct SQL/query helpers
│   ├── schema.py          # Warehouse schema discovery for prompts
│   ├── database.py        # DuckDB connections and ETL loading
│   ├── extract.py         # CSV extraction
│   ├── transform.py       # Cleaning and type transformation
│   ├── validation.py      # Data-quality checks
│   ├── insights.py        # Retail analyses and insight generation
│   ├── config.py          # Paths and project configuration
│   └── theme.py           # Streamlit theme support
├── data/
│   ├── olist/             # Olist source CSV files
│   └── olist_warehouse.duckdb
├── notebooks/
│   └── data_cleaning.ipynb
├── requirements.txt
└── .env                   # Local environment variables (not committed)
```

## Dataset

This project uses the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), covering approximately 100,000 orders from 2016–2018.

The warehouse contains nine tables:

- `customers`
- `orders`
- `order_items`
- `payments`
- `reviews`
- `products`
- `sellers`
- `geolocation`
- `category_translation`

Data includes customer and seller locations, order lifecycle timestamps, products and categories, payment details, freight, and reviews. The source data is anonymized.

## Requirements

- Python 3.10 or later recommended
- A Groq API key
- Internet access for Groq requests

The Python dependencies are listed in `requirements.txt`.

## Local setup

1. Clone the repository and enter it:

   ```bash
   git clone https://github.com/Harddik1611/Olist-Retail-BI-Agent.git
   cd Olist-Retail-BI-Agent
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create or update `.env` in the project root:

   ```dotenv
   GROQ_API_KEY=your_groq_api_key
   GROQ_MODEL=openai/gpt-oss-120b
   GROQ_TEMPERATURE=0
   ```

   `GROQ_MODEL` and `GROQ_TEMPERATURE` are optional; the application has defaults for both.

5. Ensure `data/olist_warehouse.duckdb` exists. It is included in the repository, but it can be rebuilt from the source CSV files through:

   ```bash
   python -m src.database
   ```

6. Start the primary application:

   ```bash
   streamlit run src/chat.py
   ```

You can also start the root alternate entry point with `streamlit run app.py`, though `src/chat.py` is the fuller application described in this README.

## Example questions

- What are the top 10 product categories by revenue?
- Show the monthly sales trend.
- Which states have the most customers?
- How many orders were delivered after the estimated delivery date?
- What is the average review score by product category?
- Which sellers generate the highest revenue?

## Deployment

For Streamlit Community Cloud:

1. Connect the GitHub repository.
2. Set the entry point to `src/chat.py`.
3. Add `GROQ_API_KEY` and, if needed, `GROQ_MODEL` and `GROQ_TEMPERATURE` to the app secrets/environment configuration.
4. Confirm that the DuckDB warehouse and source data are available in the deployed repository.

If deploying outside Streamlit, supply Groq environment variables through the hosting platform's secret mechanism.

## Data and AI limitations

- LLM-generated SQL and summaries can be incorrect; inspect the displayed SQL and result data before making decisions.
- Query result data and prompts may be sent to the configured Groq model.
- SQL validation is a defensive layer, not a complete security boundary.
- Descriptive analyses do not establish causation.
- Past spend or historical behavior should not be interpreted as a forecast.
- The included dataset lacks stock and cost data, so the app cannot provide complete inventory or profitability analysis.

## Dataset licence

The Olist dataset is subject to its source licence. Review the dataset's licence terms before commercial use.
