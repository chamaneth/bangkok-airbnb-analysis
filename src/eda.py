"""
eda.py

Exploratory Data Analysis for Airbnb data.

Run:
python src/eda.py
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

PROCESSED_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "processed"
)

FIGURES_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "reports",
    "figures"
)

os.makedirs(FIGURES_DIR, exist_ok=True)

plt.rcParams["figure.dpi"] = 120


def load():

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

    master = pd.read_csv(
        os.path.join(PROCESSED_DIR, "master_listings.csv"),
        low_memory=False
    )

    if "date" in calendar.columns:
        calendar["date"] = pd.to_datetime(
            calendar["date"],
            errors="coerce"
        )

    if "date" in reviews.columns:
        reviews["date"] = pd.to_datetime(
            reviews["date"],
            errors="coerce"
        )

    return listings, calendar, reviews, master


def save_fig(name):

    path = os.path.join(
        FIGURES_DIR,
        f"{name}.png"
    )

    plt.savefig(path, bbox_inches="tight")
    plt.close()

    print(f"Saved: {name}.png")


def chart_price_distribution(df):

    if "price" not in df.columns:
        return

    data = df["price"].dropna()

    plt.figure(figsize=(8, 5))

    plt.hist(data, bins=50)

    plt.title("Price Distribution")
    plt.xlabel("Price")
    plt.ylabel("Number of Listings")

    save_fig("01_price_distribution")


def chart_neighbourhoods(df):

    if "neighbourhood_cleansed" not in df.columns:
        return

    top = (
        df["neighbourhood_cleansed"]
        .value_counts()
        .head(10)
    )

    plt.figure(figsize=(10, 5))

    top.plot(kind="bar")

    plt.title("Top 10 Neighbourhoods by Listings")
    plt.xlabel("Neighbourhood")
    plt.ylabel("Listings")

    save_fig("02_neighbourhoods")


def chart_room_types(df):

    if "room_type" not in df.columns:
        return

    counts = df["room_type"].value_counts()

    plt.figure(figsize=(6, 6))

    plt.pie(
        counts,
        labels=counts.index,
        autopct="%1.1f%%"
    )

    plt.title("Room Type Distribution")

    save_fig("03_room_types")


def chart_host_distribution(df):

    if "host_id" not in df.columns:
        return

    host_counts = (
        df.groupby("host_id")["id"]
        .count()
    )

    plt.figure(figsize=(8, 5))

    plt.hist(host_counts, bins=20)

    plt.title("Listings per Host")
    plt.xlabel("Number of Listings")
    plt.ylabel("Hosts")

    save_fig("04_host_distribution")


def chart_seasonal_pricing(calendar):

    if "month_name" not in calendar.columns:
        return

    if "price" not in calendar.columns:
        return

    monthly = (
        calendar.groupby("month_name")["price"]
        .median()
    )

    plt.figure(figsize=(10, 5))

    monthly.plot()

    plt.title("Median Price by Month")
    plt.xlabel("Month")
    plt.ylabel("Price")

    save_fig("05_seasonal_pricing")


def chart_review_scores(df):

    if "review_scores_rating" not in df.columns:
        return

    scores = df["review_scores_rating"].dropna()

    plt.figure(figsize=(8, 5))

    plt.hist(scores, bins=30)

    plt.title("Review Score Distribution")
    plt.xlabel("Score")
    plt.ylabel("Listings")

    save_fig("06_review_scores")


def main():

    print("Airbnb EDA")

    try:
        listings, calendar, reviews, master = load()

    except FileNotFoundError:
        print("Run clean.py first")
        return

    print(f"Listings: {len(listings)}")
    print(f"Calendar: {len(calendar)}")
    print(f"Reviews: {len(reviews)}")
    print(f"Master: {len(master)}")
    chart_price_distribution(master)
    chart_neighbourhoods(master)
    chart_room_types(master)
    chart_host_distribution(master)
    chart_seasonal_pricing(calendar)
    chart_review_scores(master)

    print("EDA complete")


if __name__ == "__main__":
    main()