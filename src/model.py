"""
model.py

Build a simple Airbnb data model using DuckDB.

Run:
python src/model.py
"""

import os
import pandas as pd
import duckdb

PROCESSED_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "processed"
)

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "bangkok_airbnb.duckdb"
)


def build_model():

    print("Building Airbnb Data Model")

    try:
        listings = pd.read_csv(
            os.path.join(PROCESSED_DIR, "listings_clean.csv"),
            low_memory=False
        )

        calendar = pd.read_csv(
            os.path.join(PROCESSED_DIR, "calendar_clean.csv"),
            low_memory=False
        )

        reviews = pd.read_csv(
            os.path.join(PROCESSED_DIR, "reviews_clean.csv"),
            low_memory=False
        )

    except FileNotFoundError:
        print("Run clean.py first")
        return

    con = duckdb.connect(DB_PATH)

    print("Connected to DuckDB")

    # Dimension: Host

    host_cols = [
        "host_id",
        "host_name",
        "host_since",
        "host_response_rate",
        "host_is_superhost",
        "host_listings_count",
        "host_tenure_years"
    ]

    host_cols = [
        col for col in host_cols
        if col in listings.columns
    ]

    dim_host = listings[host_cols].drop_duplicates("host_id")

    con.execute("DROP TABLE IF EXISTS dim_host")
    con.execute(
        "CREATE TABLE dim_host AS SELECT * FROM dim_host"
    )

    print(f"dim_host: {len(dim_host)} rows")

    # Dimension: Property

    property_cols = [
        "id",
        "name",
        "neighbourhood_cleansed",
        "latitude",
        "longitude",
        "room_type",
        "property_type",
        "accommodates",
        "bedrooms",
        "bathrooms",
        "amenities"
    ]

    property_cols = [
        col for col in property_cols
        if col in listings.columns
    ]

    dim_property = listings[property_cols].rename(
        columns={"id": "listing_id"}
    )

    con.execute("DROP TABLE IF EXISTS dim_property")
    con.execute(
        "CREATE TABLE dim_property AS SELECT * FROM dim_property"
    )

    print(f"dim_property: {len(dim_property)} rows")

    # Fact: Listings

    fact_cols = [
        "id",
        "host_id",
        "price",
        "minimum_nights",
        "maximum_nights",
        "number_of_reviews",
        "review_scores_rating",
        "availability_365",
        "calculated_host_listings_count",
        "price_per_bedroom"
    ]

    fact_cols = [
        col for col in fact_cols
        if col in listings.columns
    ]

    fact_listings = listings[fact_cols].rename(
        columns={"id": "listing_id"}
    )

    con.execute("DROP TABLE IF EXISTS fact_listings")
    con.execute(
        "CREATE TABLE fact_listings AS SELECT * FROM fact_listings"
    )

    print(f"fact_listings: {len(fact_listings)} rows")

    # Fact: Calendar

    calendar_cols = [
        "listing_id",
        "date",
        "available",
        "price",
        "is_weekend",
        "month",
        "month_name"
    ]

    calendar_cols = [
        col for col in calendar_cols
        if col in calendar.columns
    ]

    fact_calendar = calendar[calendar_cols]

    con.execute("DROP TABLE IF EXISTS fact_calendar")
    con.execute(
        "CREATE TABLE fact_calendar AS SELECT * FROM fact_calendar"
    )

    print(f"fact_calendar: {len(fact_calendar)} rows")

    print("\nAverage Price by Room Type")

    query1 = """
    SELECT
        room_type,
        COUNT(*) AS listings,
        ROUND(AVG(price), 0) AS avg_price
    FROM fact_listings f
    JOIN dim_property p
        ON f.listing_id = p.listing_id
    GROUP BY room_type
    ORDER BY avg_price DESC
    """

    print(
        con.execute(query1)
        .df()
        .to_string(index=False)
    )

    print("\nTop 10 Neighbourhoods")

    query2 = """
    SELECT
        neighbourhood_cleansed,
        COUNT(*) AS listings,
        ROUND(MEDIAN(price), 0) AS median_price
    FROM fact_listings f
    JOIN dim_property p
        ON f.listing_id = p.listing_id
    GROUP BY neighbourhood_cleansed
    ORDER BY listings DESC
    LIMIT 10
    """

    print(
        con.execute(query2)
        .df()
        .to_string(index=False)
    )

    print("\nWeekend vs Weekday Pricing")

    query3 = """
    SELECT
        is_weekend,
        ROUND(AVG(price), 0) AS avg_price,
        COUNT(*) AS observations
    FROM fact_calendar
    WHERE available = TRUE
    AND price IS NOT NULL
    GROUP BY is_weekend
    """

    print(
        con.execute(query3)
        .df()
        .to_string(index=False)
    )

    con.close()

    print(f"\nDatabase saved: {DB_PATH}")


if __name__ == "__main__":
    build_model()