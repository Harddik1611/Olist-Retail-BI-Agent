
import duckdb
import pandas as pd

from src.database import get_olist_connection


# ============================================================
# 1. GET ALL DATABASE TABLES
# ============================================================

def get_table_names():

    """
    Retrieve all table names from Olist DuckDB database.
    """

    con = get_olist_connection(read_only=True)

    try:

        result = con.execute(
            "SHOW TABLES"
        ).fetchdf()

        return result["name"].tolist()

    finally:

        con.close()


# ============================================================
# 2. EXTRACT TABLE SCHEMA
# ============================================================

def get_table_schema():

    """
    Extract column names, data types and nullability
    for every table in the database.
    """

    con = get_olist_connection(read_only=True)

    schema_results = []

    try:

        tables = con.execute(
            "SHOW TABLES"
        ).fetchdf()

        for table_name in tables["name"]:

            result = con.execute(
                f'DESCRIBE "{table_name}"'
            ).fetchdf()

            for _, row in result.iterrows():

                schema_results.append({

                    "table_name": table_name,

                    "column_name": row["column_name"],

                    "data_type": row["column_type"],

                    "null": row["null"],

                    "key": row["key"]

                })

        return pd.DataFrame(schema_results)

    finally:

        con.close()


# ============================================================
# 3. PRIMARY KEY METADATA
# ============================================================

PRIMARY_KEYS = {

    "customers": ["customer_id"],

    "orders": ["order_id"],

    "order_items": [
        "order_id",
        "order_item_id"
    ],

    "products": ["product_id"],

    "sellers": ["seller_id"],

    "payments": [
        "order_id",
        "payment_sequential"
    ],

    "reviews": ["review_id"],

    "category_translation": [
        "product_category_name"
    ]

}


def get_primary_keys():

    """
    Return configured primary key metadata.

    These are logical keys from the Olist dataset.
    They are not necessarily physical constraints
    defined inside DuckDB.
    """

    results = []

    available_tables = get_table_names()

    for table_name, columns in PRIMARY_KEYS.items():

        if table_name not in available_tables:
            continue

        for column in columns:

            results.append({

                "table_name": table_name,

                "primary_key": column

            })

    return pd.DataFrame(results)


# ============================================================
# 4. FOREIGN KEY RELATIONSHIPS
# ============================================================

FOREIGN_KEYS = [

    {
        "table_name": "orders",
        "column_name": "customer_id",
        "reference_table": "customers",
        "reference_column": "customer_id"
    },

    {
        "table_name": "order_items",
        "column_name": "order_id",
        "reference_table": "orders",
        "reference_column": "order_id"
    },

    {
        "table_name": "order_items",
        "column_name": "product_id",
        "reference_table": "products",
        "reference_column": "product_id"
    },

    {
        "table_name": "order_items",
        "column_name": "seller_id",
        "reference_table": "sellers",
        "reference_column": "seller_id"
    },

    {
        "table_name": "payments",
        "column_name": "order_id",
        "reference_table": "orders",
        "reference_column": "order_id"
    },

    {
        "table_name": "reviews",
        "column_name": "order_id",
        "reference_table": "orders",
        "reference_column": "order_id"
    }

]


def get_foreign_keys():

    """
    Return configured foreign key relationships.
    """

    available_tables = get_table_names()

    results = []

    for relationship in FOREIGN_KEYS:

        if (
            relationship["table_name"] in available_tables
            and relationship["reference_table"] in available_tables
        ):

            results.append(relationship)

    return pd.DataFrame(results)


# ============================================================
# 5. GET TABLE RELATIONSHIPS
# ============================================================

def get_table_relationships():

    """
    Build a readable relationship mapping.
    """

    foreign_keys = get_foreign_keys()

    relationships = []

    for _, row in foreign_keys.iterrows():

        relationships.append({

            "relationship":

            f'{row["table_name"]}.{row["column_name"]} '
            f'-> '
            f'{row["reference_table"]}.{row["reference_column"]}'

        })

    return pd.DataFrame(relationships)


# ============================================================
# 6. COMPLETE DATABASE SCHEMA
# ============================================================

def get_database_schema():

    """
    Extract complete database schema metadata.
    """

    schema = get_table_schema()

    primary_keys = get_primary_keys()

    foreign_keys = get_foreign_keys()

    relationships = get_table_relationships()

    return {

        "tables": get_table_names(),

        "columns": schema,

        "primary_keys": primary_keys,

        "foreign_keys": foreign_keys,

        "relationships": relationships

    }


# ============================================================
# 7. GENERATE SCHEMA DESCRIPTION FOR LLM
# ============================================================

def generate_schema_description():

    """
    Convert database schema into readable text
    for the language model.
    """

    database_schema = get_database_schema()

    schema_text = ""

    schema_text += "DATABASE: OLIST E-COMMERCE\n\n"

    schema_text += "AVAILABLE TABLES:\n"

    for table_name in database_schema["tables"]:

        schema_text += f"\nTABLE: {table_name}\n"

        table_columns = database_schema["columns"]

        table_columns = table_columns[
            table_columns["table_name"] == table_name
        ]

        for _, row in table_columns.iterrows():

            schema_text += (
                f'  - {row["column_name"]} '
                f'({row["data_type"]})\n'
            )

        # Primary key information
        primary_keys = database_schema["primary_keys"]

        primary_keys = primary_keys[
            primary_keys["table_name"] == table_name
        ]

        if not primary_keys.empty:

            pk_columns = ", ".join(
                primary_keys["primary_key"].tolist()
            )

            schema_text += f"  PRIMARY KEY: {pk_columns}\n"

    schema_text += "\nFOREIGN KEY RELATIONSHIPS:\n"

    for _, row in database_schema["foreign_keys"].iterrows():

        schema_text += (
            f'  - {row["table_name"]}.{row["column_name"]} '
            f'-> '
            f'{row["reference_table"]}.{row["reference_column"]}\n'
        )

    return schema_text


# ============================================================
# 8. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    print("\n" + "=" * 65)
    print("OLIST DATABASE SCHEMA EXTRACTION")
    print("=" * 65)

    # Extract tables
    print("\n1. DATABASE TABLES")

    tables = get_table_names()

    for table in tables:

        print(f"- {table}")

    # Extract columns
    print("\n2. TABLE SCHEMA")

    schema = get_table_schema()

    print(
        schema.to_string(index=False)
    )

    # Primary keys
    print("\n3. PRIMARY KEYS")

    primary_keys = get_primary_keys()

    print(
        primary_keys.to_string(index=False)
    )

    # Foreign keys
    print("\n4. FOREIGN KEYS")

    foreign_keys = get_foreign_keys()

    print(
        foreign_keys.to_string(index=False)
    )

    # Relationships
    print("\n5. TABLE RELATIONSHIPS")

    relationships = get_table_relationships()

    print(
        relationships.to_string(index=False)
    )

    # LLM schema description
    print("\n6. SCHEMA DESCRIPTION FOR LLM")

    schema_description = generate_schema_description()

    print(schema_description)

    print("\n" + "=" * 65)
    print("SCHEMA EXTRACTION COMPLETED")
    print("=" * 65)
