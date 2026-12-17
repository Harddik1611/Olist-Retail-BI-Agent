
import re
import duckdb

from src.config import OLIST_DB_PATH


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_validation_connection():

    return duckdb.connect(
        database=str(OLIST_DB_PATH),
        read_only=True
    )


# ==========================================
# REMOVE SQL COMMENTS
# ==========================================

def remove_sql_comments(sql):

    # Remove multiline comments
    sql = re.sub(
        r"/\*.*?\*/",
        "",
        sql,
        flags=re.DOTALL
    )

    # Remove single-line comments
    sql = re.sub(
        r"--.*?$",
        "",
        sql,
        flags=re.MULTILINE
    )

    return sql.strip()


# ==========================================
# CHECK EMPTY SQL
# ==========================================

def check_empty_sql(sql):

    if not sql or not sql.strip():
        raise ValueError("Generated SQL query is empty.")

    return True


# ==========================================
# CHECK ALLOWED SQL STATEMENTS
# ==========================================

def check_allowed_statement(sql):

    cleaned_sql = sql.strip()

    # Only SELECT and WITH statements are allowed
    if not re.match(
        r"^(SELECT|WITH)\b",
        cleaned_sql,
        flags=re.IGNORECASE
    ):
        raise ValueError(
            "Only SELECT or WITH queries are allowed."
        )

    return True


# ==========================================
# CHECK BLOCKED SQL KEYWORDS
# ==========================================

def check_blocked_keywords(sql):

    blocked_keywords = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "CREATE",
        "TRUNCATE",
        "ATTACH",
        "DETACH",
        "COPY",
        "EXPORT",
        "IMPORT",
        "INSTALL",
        "LOAD",
        "CALL",
        "PRAGMA",
        "SET",
        "RESET"
    ]

    # Remove quoted strings and identifiers before checking
    # This reduces false positives from words inside literals.
    sql_to_check = re.sub(
        r"'(?:''|[^'])*'",
        "''",
        sql
    )

    sql_to_check = re.sub(
        r'"(?:""|[^"])*"',
        '""',
        sql_to_check
    )

    for keyword in blocked_keywords:

        pattern = rf"\b{keyword}\b"

        if re.search(
            pattern,
            sql_to_check,
            flags=re.IGNORECASE
        ):
            raise ValueError(
                f"Blocked SQL keyword detected: {keyword}"
            )

    return True


# ==========================================
# CHECK MULTIPLE SQL STATEMENTS
# ==========================================

def check_multiple_statements(sql):

    con = get_validation_connection()

    try:
        statements = con.extract_statements(sql)

        if len(statements) != 1:
            raise ValueError(
                "Multiple SQL statements are not allowed."
            )

    finally:
        con.close()

    return True


# ==========================================
# CHECK SQL SYNTAX AND SCHEMA
# ==========================================

def check_sql_syntax(sql):

    con = get_validation_connection()

    try:

        # EXPLAIN checks SQL syntax and table/column references
        # without executing the actual SELECT query.
        con.execute(
            f"EXPLAIN {sql}"
        ).fetchall()

        return True

    except Exception as error:

        raise ValueError(
            f"Invalid SQL query: {error}"
        )

    finally:
        con.close()


# ==========================================
# COMPLETE SQL VALIDATION
# ==========================================

def validate_sql(sql):

    print("\n" + "=" * 60)
    print("SQL VALIDATION")
    print("=" * 60)

    # Step 1: Check empty query
    check_empty_sql(sql)

    # Step 2: Remove comments
    cleaned_sql = remove_sql_comments(sql)

    # Step 3: Check unsupported response
    if cleaned_sql.upper().startswith("CANNOT_ANSWER:"):
        raise ValueError(cleaned_sql)

    # Step 4: Check allowed statement
    check_allowed_statement(cleaned_sql)

    # Step 5: Check blocked keywords
    check_blocked_keywords(cleaned_sql)

    # Step 6: Check multiple statements
    check_multiple_statements(cleaned_sql)

    # Step 7: Check syntax and schema references
    check_sql_syntax(cleaned_sql)

    print("1. Empty query check       : PASSED")
    print("2. Statement type check    : PASSED")
    print("3. Blocked keyword check   : PASSED")
    print("4. Multiple query check    : PASSED")
    print("5. SQL syntax check        : PASSED")

    print("\nSQL validation successful!")

    return cleaned_sql.strip().rstrip(";")


# ==========================================
# TEST SQL VALIDATOR
# ==========================================

if __name__ == "__main__":

    test_queries = [

        """
        SELECT
            product_id,
            price
        FROM order_items
        LIMIT 10
        """,

        """
        SELECT
            COUNT(*) AS total_orders
        FROM orders
        """,

        """
        DROP TABLE orders
        """
    ]

    for query in test_queries:

        print("\n" + "=" * 60)
        print("TEST QUERY:")
        print(query)

        try:

            validated_sql = validate_sql(query)

            print("\nVALIDATED SQL:")
            print(validated_sql)

        except Exception as error:

            print("\nVALIDATION FAILED:")
            print(error)
