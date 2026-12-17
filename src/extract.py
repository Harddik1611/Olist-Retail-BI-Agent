
import pandas as pd

from src.config import OLIST_FILES


# ==========================================
# 1. EXTRACT INDIVIDUAL OLIST DATASETS
# ==========================================

def extract_olist_data():

    data = {}

    print("\n" + "=" * 60)
    print("OLIST DATA EXTRACTION")
    print("=" * 60)

    for table_name, file_path in OLIST_FILES.items():

        if not file_path.exists():

            print(f"File not found: {file_path}")
            continue

        try:

            print(f"\nExtracting {table_name}...")

            df = pd.read_csv(
                file_path,
                low_memory=False
            )

            data[table_name] = df

            print(f"Successfully extracted: {table_name}")
            print(f"Rows: {df.shape[0]:,}")
            print(f"Columns: {df.shape[1]}")

        except Exception as error:

            print(f"Error extracting {table_name}: {error}")

    return data


# ==========================================
# 2. EXTRACT ALL OLIST DATASETS
# ==========================================

def extract_all_olist_data():

    data = extract_olist_data()

    print("\n" + "=" * 60)
    print("OLIST EXTRACTION SUMMARY")
    print("=" * 60)

    total_rows = 0

    for table_name, df in data.items():

        rows, columns = df.shape

        total_rows += rows

        print(
            f"{table_name:<25} "
            f"Rows: {rows:>10,} | "
            f"Columns: {columns:>3}"
        )

    print("-" * 60)

    print(f"Total tables extracted: {len(data)}")
    print(f"Total rows extracted: {total_rows:,}")

    return data


# ==========================================
# 3. TEST EXTRACTION
# ==========================================

if __name__ == "__main__":

    olist_data = extract_all_olist_data()
