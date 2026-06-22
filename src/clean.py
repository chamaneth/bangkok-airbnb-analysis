"""
clean.py

Clean and standardize Airbnb data.

Run:
python src/clean.py
"""

import os
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

os.makedirs(PROCESSED_DIR, exist_ok=True)


def load_raw(filename):
    path = os.path.join(RAW_DIR, filename)

    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing file: {path}")

    return pd.read_csv(path, low_memory=False)


def save(df, filename):
    path = os.path.join(PROCESSED_DIR, filename)
    df.to_csv(path, index=False)

    print(f"Saved: {filename}")


def clean_listings(df):
    print("\nCleaning listings")

    original_rows = len(df)

    if "price" in df.columns:
        df["price"] = (
            df["price"]
            .astype(str)
            .str.replace(r"[\$,]", "", regex=True)
            .str.strip()
        )

        df["price"] = pd.to_numeric(df["price"], errors="coerce")

    df = df[df["price"].notna()]
    df = df[df["price"] > 0]

    print(f"Dropped {original_rows - len(df)} rows with invalid prices")

    date_columns = [
        "last_review",
        "host_since",
        "first_review",
        "calendar_last_scraped"
    ]

    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    for col in df.columns:

        values = (
            df[col]
            .dropna()
            .astype(str)
            .str.lower()
            .unique()
        )

        if len(values) > 0 and set(values).issubset({"t", "f"}):
            df[col] = df[col].map({
                "t": True,
                "f": False
            })

    if "room_type" in df.columns:
        df["room_type"] = (
            df["room_type"]
            .astype(str)
            .str.strip()
            .str.title()
        )

    if "latitude" in df.columns and "longitude" in df.columns:

        valid_coords = (
            (df["latitude"] >= -90)
            & (df["latitude"] <= 90)
            & (df["longitude"] >= -180)
            & (df["longitude"] <= 180)
        )

        removed = len(df) - valid_coords.sum()

        df = df[valid_coords]

        print(f"Removed {removed} rows with invalid coordinates")

    if "host_since" in df.columns:

        df["host_tenure_years"] = (
            (pd.Timestamp.now() - df["host_since"]).dt.days / 365
        ).round(1)

    if "price" in df.columns and "bedrooms" in df.columns:

        df["bedrooms"] = pd.to_numeric(
            df["bedrooms"],
            errors="coerce"
        )

        df["price_per_bedroom"] = None

        valid_bedrooms = df["bedrooms"] > 0

        df.loc[valid_bedrooms, "price_per_bedroom"] = (
            df.loc[valid_bedrooms, "price"]
            / df.loc[valid_bedrooms, "bedrooms"]
        ).round(2)

    print(f"Rows after cleaning: {len(df)}")

    return df


def clean_calendar(df):
    print("\nCleaning calendar")

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    if "price" in df.columns:
        df["price"] = (
            df["price"]
            .astype(str)
            .str.replace(r"[\$,]", "", regex=True)
        )

        df["price"] = pd.to_numeric(df["price"], errors="coerce")

    if "adjusted_price" in df.columns:
        df["adjusted_price"] = (
            df["adjusted_price"]
            .astype(str)
            .str.replace(r"[\$,]", "", regex=True)
        )

        df["adjusted_price"] = pd.to_numeric(
            df["adjusted_price"],
            errors="coerce"
        )

    if "available" in df.columns:
        df["available"] = df["available"].map({
            "t": True,
            "f": False
        })

    if "date" in df.columns:
        df["day_of_week"] = df["date"].dt.day_name()
        df["is_weekend"] = df["day_of_week"].isin(
            ["Saturday", "Sunday"]
        )

        df["month"] = df["date"].dt.month
        df["month_name"] = df["date"].dt.strftime("%B")

    print(f"Rows after cleaning: {len(df)}")

    return df


def clean_reviews(df):
    print("\nCleaning reviews")

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    if "comments" in df.columns:

        before = len(df)

        df = df[
            df["comments"].notna()
            & (df["comments"].str.strip() != "")
        ]

        print(f"Dropped {before - len(df)} empty reviews")

    print(f"Rows after cleaning: {len(df)}")

    return df


def build_master_table(listings_df, reviews_df):
    print("\nBuilding master table")

    if reviews_df is None:
        return listings_df

    review_counts = (
        reviews_df
        .groupby("listing_id")
        .agg(
            review_count_summary=("listing_id", "size"),
            latest_review=("date", "max")
        )
        .reset_index()
    )

    master = listings_df.merge(
        review_counts,
        left_on="id",
        right_on="listing_id",
        how="left"
    )

    print(f"Master table rows: {len(master)}")

    return master


def main():
    print("Bangkok Airbnb Cleaning Pipeline")

    try:
        listings_raw = load_raw("listings.csv.gz")
        calendar_raw = load_raw("calendar.csv.gz")
        reviews_raw = load_raw("reviews.csv.gz")
        reviews_sum = load_raw("reviews.csv")

    except FileNotFoundError as e:
        print(e)
        return

    listings_clean = clean_listings(listings_raw)
    calendar_clean = clean_calendar(calendar_raw)
    reviews_clean = clean_reviews(reviews_raw)

    master = build_master_table(
        listings_clean,
        reviews_sum
    )

    print("\nSaving files")

    save(listings_clean, "listings_clean.csv")
    save(calendar_clean, "calendar_clean.csv")
    save(reviews_clean, "reviews_clean.csv")
    save(master, "master_listings.csv")

    print("\nCleaning complete")


if __name__ == "__main__":
    main()