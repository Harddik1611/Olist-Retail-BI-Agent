
import duckdb

from src.config import OLIST_DB_PATH


# ============================================================
# 1. DATABASE CONNECTION
# ============================================================
def get_olist_connection(read_only=True):

    OLIST_DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not OLIST_DB_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {OLIST_DB_PATH}"
        )

    return duckdb.connect(
        database=str(OLIST_DB_PATH),
        read_only=read_only
    )

# ============================================================
# 2. LOAD DATAFRAMES INTO DUCKDB
# ============================================================


def load_olist_to_duckdb(data):
    """
    Load transformed Olist DataFrames into DuckDB.

    Each table uses a separate connection to avoid
    unfinished-result conflicts.
    """

    if not data:
        raise ValueError("No Olist data available to load.")

    load_summary = []

    print("\n" + "=" * 65)
    print("LOADING OLIST DATA INTO DUCKDB")
    print("=" * 65)

    for table_name, df in data.items():

        if df is None:
            raise ValueError(
                f"DataFrame is missing: {table_name}"
            )

        if not table_name.replace("_", "").isalnum():
            raise ValueError(
                f"Invalid table name: {table_name}"
            )

        print(f"\nLoading table: {table_name}")

        con = get_olist_connection(read_only=False)

        try:

            # Register DataFrame
            con.register("temp_olist_df", df)

            # Create or replace table
            con.execute(
                f'''
                CREATE OR REPLACE TABLE "{table_name}"
                AS
                SELECT *
                FROM temp_olist_df
                '''
            ).fetchall()

            # Verify row count
            row_count = con.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]

            column_count = len(df.columns)

            load_summary.append({
                "Table": table_name,
                "Rows Loaded": row_count,
                "Columns": column_count,
                "Status": "SUCCESS"
            })

            print(f"Rows loaded: {row_count:,}")
            print(f"Columns: {column_count}")
            print("Status: SUCCESS")

        except Exception as error:

            print(f"Failed to load {table_name}: {error}")

            raise

        finally:

            con.close()

    print("\n" + "=" * 65)
    print("OLIST DATA LOADING COMPLETED")
    print("=" * 65)

    return load_summary


# ============================================================
# 3. INSPECT DATABASE TABLES
# ============================================================

def inspect_olist_database():
    """
    Display all tables and their row counts.
    """

    con = get_olist_connection(read_only=True)

    try:

        tables = con.execute(
            "SHOW TABLES"
        ).fetchdf()

        print("\n" + "=" * 65)
        print("OLIST DATABASE INSPECTION")
        print("=" * 65)

        if tables.empty:

            print("No tables found in the database.")

            return tables

        print("\nDATABASE TABLES")

        print(
            tables.to_string(index=False)
        )

        print("\nTABLE ROW COUNTS")

        for table_name in tables["name"]:

            row_count = con.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]

            print(
                f"{table_name:<25} {row_count:>12,} rows"
            )

        print("\nDATABASE LOCATION:")
        print(OLIST_DB_PATH)

        return tables

    finally:

        con.close()


# ============================================================
# 4. COMPLETE OLIST ETL PIPELINE
# ============================================================

def run_olist_pipeline():
    """
    Execute the complete Olist ETL workflow.

    Extract -> Transform -> Validate -> Load -> Inspect
    """

    from src.extract import extract_all_olist_data
    from src.transform import transform_olist_data
    from src.validation import validate_olist_data

    # --------------------------------------------------------
    # STEP 1: EXTRACT
    # --------------------------------------------------------

    print("\nSTEP 1: EXTRACTING OLIST DATA")

    raw_data = extract_all_olist_data()

    if not raw_data:
        raise ValueError("No Olist datasets were extracted.")

    # --------------------------------------------------------
    # STEP 2: TRANSFORM
    # --------------------------------------------------------

    print("\nSTEP 2: TRANSFORMING OLIST DATA")

    cleaned_data, missing_report = transform_olist_data(
        raw_data
    )

    # --------------------------------------------------------
    # STEP 3: VALIDATE
    # --------------------------------------------------------

    print("\nSTEP 3: VALIDATING OLIST DATA")

    validation_reports = validate_olist_data(
        cleaned_data
    )

    # --------------------------------------------------------
    # STEP 4: LOAD INTO DUCKDB
    # --------------------------------------------------------

    print("\nSTEP 4: LOADING DATA INTO DUCKDB")

    load_summary = load_olist_to_duckdb(
        cleaned_data
    )

    # --------------------------------------------------------
    # STEP 5: INSPECT DATABASE
    # --------------------------------------------------------

    print("\nSTEP 5: VERIFYING DATABASE")

    inspect_olist_database()

    # --------------------------------------------------------
    # PIPELINE COMPLETED
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("OLIST ETL PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 65)

    return {
        "cleaned_data": cleaned_data,
        "missing_report": missing_report,
        "validation_reports": validation_reports,
        "load_summary": load_summary
    }

def initialize_olist_database():

    if OLIST_DB_PATH.exists():
        print("Existing Olist database found.")
        return True

    print("Database not found. Initializing Olist warehouse...")

    run_olist_pipeline()

    if not OLIST_DB_PATH.exists():
        raise RuntimeError(
            "Olist database initialization failed."
        )

    print("Olist database initialized successfully.")

    return True


# ============================================================
# 5. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    run_olist_pipeline()

