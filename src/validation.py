
import pandas as pd


# ============================================================
# 1. PRIMARY KEY CONFIGURATION
# ============================================================

PRIMARY_KEYS = {
    "customers": ["customer_id"],
    "orders": ["order_id"],
    "order_items": ["order_id", "order_item_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "payments": ["order_id", "payment_sequential"],
    "reviews": ["review_id"],
    "category_translation": ["product_category_name"]
}


# ============================================================
# 2. FOREIGN KEY CONFIGURATION
# ============================================================

FOREIGN_KEYS = [
    ("orders", "customer_id", "customers", "customer_id"),

    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id"),
    ("order_items", "seller_id", "sellers", "seller_id"),

    ("payments", "order_id", "orders", "order_id"),

    ("reviews", "order_id", "orders", "order_id")
]


# ============================================================
# 3. MISSING VALUE VALIDATION
# ============================================================

def check_missing_values(data):

    results = []

    for table_name, df in data.items():

        for column in df.columns:

            missing_count = int(df[column].isna().sum())

            if missing_count > 0:

                missing_percentage = (
                    missing_count / len(df) * 100
                    if len(df) > 0 else 0
                )

                results.append({
                    "Table": table_name,
                    "Column": column,
                    "Missing Count": missing_count,
                    "Missing Percentage": round(
                        missing_percentage, 2
                    )
                })

    return pd.DataFrame(results)


# ============================================================
# 4. FULL ROW DUPLICATE VALIDATION
# ============================================================

def check_duplicate_records(data):

    results = []

    for table_name, df in data.items():

        duplicate_count = int(
            df.duplicated().sum()
        )

        results.append({
            "Table": table_name,
            "Total Rows": len(df),
            "Duplicate Rows": duplicate_count
        })

    return pd.DataFrame(results)


# ============================================================
# 5. PRIMARY KEY VALIDATION
# ============================================================

def check_primary_keys(data):

    results = []

    for table_name, primary_columns in PRIMARY_KEYS.items():

        if table_name not in data:
            continue

        df = data[table_name]

        missing_columns = [
            col for col in primary_columns
            if col not in df.columns
        ]

        if missing_columns:

            results.append({
                "Table": table_name,
                "Primary Key": ", ".join(primary_columns),
                "Missing Key Values": "N/A",
                "Duplicate Key Records": "N/A",
                "Status": "MISSING COLUMNS"
            })

            continue

        missing_keys = int(
            df[primary_columns].isna().any(axis=1).sum()
        )

        duplicate_keys = int(
            df.duplicated(
                subset=primary_columns,
                keep="first"
            ).sum()
        )

        status = (
            "PASS"
            if missing_keys == 0 and duplicate_keys == 0
            else "FAIL"
        )

        results.append({
            "Table": table_name,
            "Primary Key": ", ".join(primary_columns),
            "Missing Key Values": missing_keys,
            "Duplicate Key Records": duplicate_keys,
            "Status": status
        })

    return pd.DataFrame(results)


# ============================================================
# 6. FOREIGN KEY VALIDATION
# ============================================================

def check_foreign_keys(data):

    results = []

    for (
        child_table,
        child_column,
        parent_table,
        parent_column
    ) in FOREIGN_KEYS:

        if child_table not in data or parent_table not in data:
            continue

        child_df = data[child_table]
        parent_df = data[parent_table]

        if (
            child_column not in child_df.columns
            or parent_column not in parent_df.columns
        ):
            continue

        child_values = child_df[child_column]

        parent_values = parent_df[parent_column].dropna()

        missing_values = int(child_values.isna().sum())

        unmatched_records = int(
            (
                child_values.notna()
                & ~child_values.isin(parent_values)
            ).sum()
        )

        status = (
            "PASS"
            if missing_values == 0 and unmatched_records == 0
            else "FAIL"
        )

        results.append({
            "Table": child_table,
            "Foreign Key": child_column,
            "Reference Table": parent_table,
            "Reference Column": parent_column,
            "Missing Values": missing_values,
            "Unmatched Records": unmatched_records,
            "Status": status
        })

    return pd.DataFrame(results)


# ============================================================
# 7. INVALID VALUE VALIDATION
# ============================================================

def check_invalid_values(data):

    # Column rules:
    # >= 0 means non-negative values are valid.
    # > 0 means strictly positive values are valid.

    validation_rules = {

        "order_items": {
            "price": ">=0",
            "freight_value": ">=0"
        },

        "payments": {
            "payment_value": ">=0",
            "payment_installments": ">0"
        },

        "reviews": {
            "review_score": "1_to_5"
        },

        "products": {
            "product_weight_g": ">0",
            "product_length_cm": ">0",
            "product_height_cm": ">0",
            "product_width_cm": ">0"
        }
    }

    results = []

    for table_name, rules in validation_rules.items():

        if table_name not in data:
            continue

        df = data[table_name]

        for column, rule in rules.items():

            if column not in df.columns:
                continue

            original = df[column]

            numeric = pd.to_numeric(
                original,
                errors="coerce"
            )

            # Null values are reported separately.
            # Non-null values that cannot be converted are invalid.
            invalid_mask = (
                original.notna() & numeric.isna()
            )

            if rule == ">=0":
                invalid_mask |= (
                    numeric.notna() & (numeric < 0)
                )

            elif rule == ">0":
                invalid_mask |= (
                    numeric.notna() & (numeric <= 0)
                )

            elif rule == "1_to_5":
                invalid_mask |= (
                    numeric.notna()
                    & ~numeric.between(1, 5)
                )

            invalid_count = int(invalid_mask.sum())

            results.append({
                "Table": table_name,
                "Column": column,
                "Invalid Records": invalid_count,
                "Status": (
                    "PASS" if invalid_count == 0 else "FAIL"
                )
            })

    return pd.DataFrame(results)


# ============================================================
# 8. INSPECT DUPLICATE PRIMARY KEY RECORDS
# ============================================================

def inspect_duplicate_primary_keys(data):

    print("\n" + "=" * 70)
    print("DUPLICATE PRIMARY KEY INVESTIGATION")
    print("=" * 70)

    found_duplicates = False

    for table_name, primary_columns in PRIMARY_KEYS.items():

        if table_name not in data:
            continue

        df = data[table_name]

        if not all(col in df.columns for col in primary_columns):
            continue

        duplicate_mask = df.duplicated(
            subset=primary_columns,
            keep=False
        )

        duplicates = df[duplicate_mask]

        if not duplicates.empty:

            found_duplicates = True

            print(f"\nTable: {table_name}")
            print(f"Duplicate records: {len(duplicates)}")
            print(
                "Duplicate key columns:",
                ", ".join(primary_columns)
            )

            print("\nSample duplicate records:")

            print(
                duplicates
                .sort_values(primary_columns)
                .head(10)
                .to_string(index=False)
            )

    if not found_duplicates:
        print("No duplicate primary keys found.")

    print("\nNote: No records have been deleted.")


# ============================================================
# 9. INSPECT INVALID PAYMENT INSTALLMENTS
# ============================================================

def inspect_invalid_installments(data):

    print("\n" + "=" * 70)
    print("INVALID PAYMENT INSTALLMENT INVESTIGATION")
    print("=" * 70)

    if "payments" not in data:
        print("Payments table not found.")
        return

    df = data["payments"]

    if "payment_installments" not in df.columns:
        print("payment_installments column not found.")
        return

    numeric = pd.to_numeric(
        df["payment_installments"],
        errors="coerce"
    )

    invalid_mask = (
        df["payment_installments"].notna()
        & numeric.isna()
    ) | (
        numeric.notna() & (numeric <= 0)
    )

    invalid_records = df[invalid_mask]

    print(
        f"Invalid installment records: {len(invalid_records)}"
    )

    if invalid_records.empty:
        print("No invalid installment records found.")

    else:
        print("\nInvalid records:")

        print(
            invalid_records.to_string(index=False)
        )

    print("\nNote: No values have been modified.")


# ============================================================
# 10. COMPLETE DATA QUALITY VALIDATION
# ============================================================

def validate_olist_data(data):

    print("\n" + "=" * 70)
    print("OLIST DATA QUALITY VALIDATION")
    print("=" * 70)

    # Missing values
    missing_report = check_missing_values(data)

    print("\n1. MISSING VALUE REPORT")

    if missing_report.empty:
        print("No missing values found.")

    else:
        print(
            missing_report.to_string(index=False)
        )

    # Duplicate records
    duplicate_report = check_duplicate_records(data)

    print("\n2. DUPLICATE RECORD REPORT")

    print(
        duplicate_report.to_string(index=False)
    )

    # Primary keys
    primary_key_report = check_primary_keys(data)

    print("\n3. PRIMARY KEY VALIDATION")

    print(
        primary_key_report.to_string(index=False)
    )

    # Foreign keys
    foreign_key_report = check_foreign_keys(data)

    print("\n4. FOREIGN KEY VALIDATION")

    print(
        foreign_key_report.to_string(index=False)
    )

    # Invalid values
    invalid_report = check_invalid_values(data)

    print("\n5. INVALID VALUE REPORT")

    print(
        invalid_report.to_string(index=False)
    )

    print("\n" + "=" * 70)
    print("DATA QUALITY VALIDATION COMPLETED")
    print("=" * 70)

    return {
        "missing_values": missing_report,
        "duplicate_records": duplicate_report,
        "primary_keys": primary_key_report,
        "foreign_keys": foreign_key_report,
        "invalid_values": invalid_report
    }


# ============================================================
# 11. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    from src.extract import extract_all_olist_data
    from src.transform import transform_olist_data

    # Step 1: Extract raw Olist datasets
    raw_data = extract_all_olist_data()

    # Step 2: Transform datasets
    cleaned_data, missing_report = transform_olist_data(
        raw_data
    )

    # Step 3: Run complete validation
    validation_reports = validate_olist_data(
        cleaned_data
    )

    # Step 4: Investigate duplicate primary keys
    inspect_duplicate_primary_keys(
        cleaned_data
    )

    # Step 5: Investigate invalid payment installments
    inspect_invalid_installments(
        cleaned_data
    )
