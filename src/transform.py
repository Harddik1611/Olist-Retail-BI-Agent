
import pandas as pd


# ==========================================
# 1. EXPECTED DATA TYPES
# ==========================================

OLIST_DTYPES = {

    "orders": {
        "order_id": "string",
        "customer_id": "string",
        "order_status": "string",
        "order_purchase_timestamp": "datetime",
        "order_approved_at": "datetime",
        "order_delivered_carrier_date": "datetime",
        "order_delivered_customer_date": "datetime",
        "order_estimated_delivery_date": "datetime"
    },

    "customers": {
        "customer_id": "string",
        "customer_unique_id": "string",
        "customer_zip_code_prefix": "string",
        "customer_city": "string",
        "customer_state": "string"
    },

    "order_items": {
        "order_id": "string",
        "order_item_id": "Int64",
        "product_id": "string",
        "seller_id": "string",
        "shipping_limit_date": "datetime",
        "price": "float64",
        "freight_value": "float64"
    },

    "payments": {
        "order_id": "string",
        "payment_sequential": "Int64",
        "payment_type": "string",
        "payment_installments": "Int64",
        "payment_value": "float64"
    },

    "reviews": {
        "review_id": "string",
        "order_id": "string",
        "review_score": "Int64",
        "review_comment_title": "string",
        "review_comment_message": "string",
        "review_creation_date": "datetime",
        "review_answer_timestamp": "datetime"
    },

    "products": {
        "product_id": "string",
        "product_category_name": "string",
        "product_name_lenght": "Int64",
        "product_description_lenght": "Int64",
        "product_photos_qty": "Int64",
        "product_weight_g": "Int64",
        "product_length_cm": "Int64",
        "product_height_cm": "Int64",
        "product_width_cm": "Int64"
    },

    "sellers": {
        "seller_id": "string",
        "seller_zip_code_prefix": "string",
        "seller_city": "string",
        "seller_state": "string"
    },

    "geolocation": {
        "geolocation_zip_code_prefix": "string",
        "geolocation_lat": "float64",
        "geolocation_lng": "float64",
        "geolocation_city": "string",
        "geolocation_state": "string"
    },

    "category_translation": {
        "product_category_name": "string",
        "product_category_name_english": "string"
    }
}


# ==========================================
# 2. STANDARDIZE MISSING VALUES
# ==========================================

def standardize_missing_values(data):

    standardized_data = {}

    for table_name, df in data.items():

        clean_df = df.copy()

        # Convert blank strings into missing values
        clean_df = clean_df.replace(
            r"^\s*$",
            pd.NA,
            regex=True
        )

        standardized_data[table_name] = clean_df

    return standardized_data


# ==========================================
# 3. APPLY CORRECT DATA TYPES
# ==========================================

def apply_olist_data_types(data):

    for table_name, df in data.items():

        type_config = OLIST_DTYPES.get(table_name, {})

        for column, dtype in type_config.items():

            if column not in df.columns:
                continue

            try:

                if dtype == "datetime":

                    df[column] = pd.to_datetime(
                        df[column],
                        errors="coerce"
                    )

                elif dtype in ["float64", "Int64"]:

                    df[column] = pd.to_numeric(
                        df[column],
                        errors="coerce"
                    ).astype(dtype)

                else:

                    df[column] = df[column].astype(dtype)

            except (ValueError, TypeError) as error:

                print(
                    f"Conversion error: "
                    f"{table_name}.{column}: {error}"
                )

    return data


# ==========================================
# 4. HANDLE MISSING VALUES
# ==========================================

def handle_olist_missing_values(data):

    cleaned_data = {}

    for table_name, df in data.items():

        clean_df = df.copy()

        print(f"\nProcessing: {table_name}")

        # ----------------------------------
        # CUSTOMERS
        # ----------------------------------

        if table_name == "customers":

            for col in [
                "customer_city",
                "customer_state"
            ]:

                if col in clean_df.columns:

                    missing = clean_df[col].isna().sum()

                    clean_df[col] = clean_df[col].fillna(
                        "Unknown"
                    )

                    print(
                        f"{col}: {missing} replaced with Unknown"
                    )

            # Preserve missing customer IDs

        # ----------------------------------
        # PRODUCTS
        # ----------------------------------

        elif table_name == "products":

            col = "product_category_name"

            if col in clean_df.columns:

                missing = clean_df[col].isna().sum()

                clean_df[col] = clean_df[col].fillna(
                    "Unknown"
                )

                print(
                    f"{col}: {missing} replaced with Unknown"
                )

            # Preserve missing product dimensions,
            # weight and other numeric attributes.

        # ----------------------------------
        # ORDERS
        # ----------------------------------

        elif table_name == "orders":

            print("Preserving missing order timestamps.")

        # ----------------------------------
        # REVIEWS
        # ----------------------------------

        elif table_name == "reviews":

            print("Preserving missing review comments.")

        # ----------------------------------
        # ORDER ITEMS
        # ----------------------------------

        elif table_name == "order_items":

            print("Preserving missing order item values.")

        # ----------------------------------
        # GEOLOCATION
        # ----------------------------------

        elif table_name == "geolocation":

            if {
                "geolocation_lat",
                "geolocation_lng"
            }.issubset(clean_df.columns):

                clean_df["valid_coordinates"] = (
                    clean_df["geolocation_lat"].between(-90, 90)
                    & clean_df["geolocation_lng"].between(-180, 180)
                )

        # ----------------------------------
        # SAVE CLEANED DATA
        # ----------------------------------

        cleaned_data[table_name] = clean_df

    return cleaned_data


# ==========================================
# 5. GENERATE MISSING VALUE REPORT
# ==========================================

def generate_missing_value_report(data):

    report = []

    for table_name, df in data.items():

        for column in df.columns:

            missing_count = df[column].isna().sum()

            if missing_count > 0:

                report.append({

                    "Table": table_name,

                    "Column": column,

                    "Data Type": str(df[column].dtype),

                    "Missing Count": missing_count,

                    "Missing Percentage": round(
                        df[column].isna().mean() * 100,
                        2
                    )

                })

    return pd.DataFrame(
        report,
        columns=[
            "Table",
            "Column",
            "Data Type",
            "Missing Count",
            "Missing Percentage"
        ]
    )


# ==========================================
# 6. COMPLETE OLIST TRANSFORMATION
# ==========================================

def transform_olist_data(data):

    print("\n" + "=" * 60)
    print("OLIST DATA TRANSFORMATION")
    print("=" * 60)

    # Step 1: Preserve original data
    data = {
        table_name: df.copy()
        for table_name, df in data.items()
    }

    # Step 2: Standardize missing values
    data = standardize_missing_values(data)

    # Step 3: Apply correct data types
    data = apply_olist_data_types(data)

    # Step 4: Handle missing values
    cleaned_data = handle_olist_missing_values(data)

    # Step 5: Generate missing value report
    missing_report = generate_missing_value_report(
        cleaned_data
    )

    print("\nTransformation completed.")

    return cleaned_data, missing_report
