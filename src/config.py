from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = BASE_DIR / "data"

# =======================================
# OLIST REAL-WORLD DATASET
# =======================================

OLIST_DIR = DATA_DIR / "olist"

OLIST_FILES = {
    "customers": OLIST_DIR / "olist_customers_dataset.csv",

    "orders": OLIST_DIR / "olist_orders_dataset.csv",

    "order_items": OLIST_DIR / "olist_order_items_dataset.csv",

    "payments": OLIST_DIR / "olist_order_payments_dataset.csv",

    "reviews": OLIST_DIR / "olist_order_reviews_dataset.csv",

    "products": OLIST_DIR / "olist_products_dataset.csv",

    "sellers": OLIST_DIR / "olist_sellers_dataset.csv",

    "geolocation": OLIST_DIR / "olist_geolocation_dataset.csv",

    "category_translation": OLIST_DIR / "product_category_name_translation.csv"
}


# New Olist-specific warehouse
OLIST_DB_PATH = DATA_DIR / "olist_warehouse.duckdb"