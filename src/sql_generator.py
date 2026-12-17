
import os
import re

from src.llm import get_llm
from src.schema import generate_schema_description


# ==========================================
# CONFIGURATION
# ==========================================

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


# ==========================================
# SQL PROMPT
# ==========================================

def build_sql_prompt(question, schema_text):

    prompt = f"""
You are an expert Data Analyst and DuckDB SQL Developer.

Your task is to convert the user's natural language question
into an accurate SQL query using the provided database schema.

DATABASE SCHEMA:
{schema_text}

USER QUESTION:
{question}

INSTRUCTIONS:

1. Generate SQL compatible with DuckDB.
2. Use only tables and columns available in the schema.
3. Use correct JOIN conditions based on table relationships.
4. Use meaningful column aliases.
5. Use aggregation functions when required.
6. Use GROUP BY correctly.
7. Use ORDER BY when ranking or sorting is requested.
8. Use LIMIT when the user requests top N records.
9. Do not invent table names or column names.
10. Do not generate INSERT, UPDATE, DELETE, DROP,
    ALTER, CREATE or other data-modification statements.
11. Generate only SELECT or WITH queries.
12. Return only the SQL query.
13. Do not include explanations or Markdown code fences.

IMPORTANT BUSINESS RULES:

- order_items.price represents the item price.
- payments.payment_value represents payment amounts.
- Avoid directly joining raw order_items and payments
  when aggregating revenue, because this can inflate totals.
- Use category_translation to obtain English product
  category names when required.

OUTPUT:
Return only executable DuckDB SQL.
"""

    return prompt


# ==========================================
# CLEAN GENERATED SQL
# ==========================================

def clean_sql(sql):

    # Remove Markdown SQL code fences
    sql = re.sub(
        r"```(?:sql)?",
        "",
        sql,
        flags=re.IGNORECASE
    )

    sql = sql.replace("```", "").strip()

    return sql


# ==========================================
# GENERATE SQL
# ==========================================

def generate_sql(question):

    if not question or not question.strip():
        raise ValueError("Please provide a valid question.")

    print("\nGenerating SQL...")

    # Step 1: Extract database schema
    schema_text = generate_schema_description()

    if not schema_text:
        raise ValueError(
            "Database schema could not be extracted."
        )

    # Step 2: Build prompt
    prompt = build_sql_prompt(
        question=question,
        schema_text=schema_text
    )

    # Step 3: Initialize LLM
    llm = get_llm()

    # Step 4: Generate SQL
    try:

        # OpenAI-compatible client (e.g. Groq client)
        if hasattr(llm, "chat"):

            response = llm.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert DuckDB SQL generator. "
                            "Return only SQL."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0
            )

            generated_sql = response.choices[0].message.content

        # LangChain-compatible chat model
        elif hasattr(llm, "invoke"):

            response = llm.invoke(prompt)

            generated_sql = (
                response.content
                if hasattr(response, "content")
                else str(response)
            )

        else:
            raise TypeError(
                "Unsupported LLM object. Check src/llm.py "
                "and the return value of get_llm()."
            )

        # Step 5: Clean SQL
        sql_query = clean_sql(generated_sql)

        if not sql_query:
            raise ValueError("The LLM returned an empty SQL query.")

        print("\nGenerated SQL:")
        print(sql_query)

        return sql_query

    except Exception as error:

        print(f"\nSQL generation failed: {error}")

        raise


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    question = (
        "Which are the top 10 product categories "
        "by total revenue?"
    )

    sql_query = generate_sql(question)
