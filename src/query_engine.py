
import duckdb
import pandas as pd

from src.config import OLIST_DB_PATH
from src.sql_generator import generate_sql
from src.sql_validator import validate_sql


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_query_connection():

    return duckdb.connect(
        database=str(OLIST_DB_PATH),
        read_only=True
    )


# ==========================================
# EXECUTE SQL QUERY
# ==========================================

def execute_sql(sql):

    if not sql or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    con = get_query_connection()

    try:

        print("\nExecuting SQL query...")

        result = con.execute(sql).fetchdf()

        print("Query executed successfully.")
        print(f"Rows returned: {len(result):,}")
        print(f"Columns returned: {len(result.columns)}")

        return result

    except Exception as error:

        raise RuntimeError(
            f"SQL execution failed: {error}"
        )

    finally:
        con.close()


# ==========================================
# COMPLETE DATABASE QUERY PIPELINE
# ==========================================

def ask_database(question):

    print("\n" + "=" * 60)
    print("RETAIL BI AGENT - QUERY ENGINE")
    print("=" * 60)

    # Step 1: Generate SQL
    print("\nStep 1: Generating SQL...")

    generated_sql = generate_sql(question)

    # Step 2: Validate SQL
    print("\nStep 2: Validating SQL...")

    validated_sql = validate_sql(generated_sql)

    # Step 3: Execute SQL
    print("\nStep 3: Executing SQL...")

    results = execute_sql(validated_sql)

    # Step 4: Return response
    return {
        "question": question,
        "sql": validated_sql,
        "results": results
    }


# ==========================================
# TEST QUERY ENGINE
# ==========================================

if __name__ == "__main__":

    question = (
        "Which are the top 10 product categories "
        "by total revenue?"
    )

    try:

        response = ask_database(question)

        print("\nUSER QUESTION:")
        print(response["question"])

        print("\nGENERATED SQL:")
        print(response["sql"])

        print("\nQUERY RESULTS:")
        print(response["results"].to_string(index=False))

    except Exception as error:

        print("\nERROR:")
        print(error)
