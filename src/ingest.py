"""
ingest.py

Load and inspect Airbnb data files.

Run:
python src/ingest.py
"""

import os
import pandas as pd

RAW_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "raw"
)

FILES = {
    "listings": "listings.csv.gz",
    "calendar": "calendar.csv.gz",
    "reviews": "reviews.csv.gz",
    "listings_summary": "listings.csv",
    "reviews_summary": "reviews.csv",
    "neighbourhoods": "neighbourhoods.csv"
}


def load_all():

    data = {}

    print("Loading files")

    for name, filename in FILES.items():

        path = os.path.join(RAW_DIR, filename)

        if not os.path.exists(path):
            print(f"Missing: {filename}")
            continue

        try:
            df = pd.read_csv(path, low_memory=False)

            data[name] = df

            print(
                f"{name}: "
                f"{df.shape[0]} rows, "
                f"{df.shape[1]} columns"
            )

        except Exception as e:
            print(f"Error loading {filename}: {e}")

    return data


def profile(name, df):

    print(f"\n{name}")
    print("-" * 40)

    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumn Summary")

    for col in df.columns:

        null_count = df[col].isna().sum()

        print(
            f"{col} | "
            f"{df[col].dtype} | "
            f"Nulls: {null_count}"
        )


def main():

    print("Airbnb Data Ingestion")

    data = load_all()

    if not data:
        print("No files found")
        return

    for name, df in data.items():
        profile(name, df)

    print("\nIngestion complete")
    print("Next step: run clean.py")


if __name__ == "__main__":
    main()