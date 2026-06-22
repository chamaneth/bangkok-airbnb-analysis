import os
import pandas as pd
from scipy.stats import mannwhitneyu, kruskal

PROCESSED_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "processed"
)

master = pd.read_csv(
    os.path.join(PROCESSED_DIR, "master_listings.csv"),
    low_memory=False
)

calendar = pd.read_csv(
    os.path.join(PROCESSED_DIR, "calendar_clean.csv"),
    low_memory=False
)

print("Statistical Analysis")
print("=" * 50)

# H1
print("\nH1: Entire Home vs Private Room Prices")

entire = master[
    master["room_type"] == "Entire Home/Apt"
]["price"].dropna()

private = master[
    master["room_type"] == "Private Room"
]["price"].dropna()

stat, p = mannwhitneyu(entire, private)

print("P-value:", round(p, 5))

if p < 0.05:
    print("Significant difference")
else:
    print("No significant difference")


# H2
print("\nH2: Superhost vs Non-Superhost Review Scores")

master["host_is_superhost"] = master["host_is_superhost"].replace({
    "t": True,
    "f": False
})

superhost = master[
    master["host_is_superhost"] == True
]["review_scores_rating"].dropna()

non_superhost = master[
    master["host_is_superhost"] == False
]["review_scores_rating"].dropna()

stat, p = mannwhitneyu(superhost, non_superhost)

print("P-value:", round(p, 5))

if p < 0.05:
    print("Significant difference")
else:
    print("No significant difference")


# H3
print("\nH3: More Than 10 Reviews vs 10 Or Less")

many_reviews = master[
    master["number_of_reviews"] > 10
]["price"].dropna()

few_reviews = master[
    master["number_of_reviews"] <= 10
]["price"].dropna()

stat, p = mannwhitneyu(many_reviews, few_reviews)

print("P-value:", round(p, 5))

if p < 0.05:
    print("Significant difference")
else:
    print("No significant difference")


# H4
print("\nH4: Neighbourhood Price Differences")

top_neighbourhoods = (
    master["neighbourhood_cleansed"]
    .value_counts()
    .head(5)
    .index
)

groups = []

for area in top_neighbourhoods:
    prices = master[
        master["neighbourhood_cleansed"] == area
    ]["price"].dropna()

    groups.append(prices)

stat, p = kruskal(*groups)

print("P-value:", round(p, 5))

if p < 0.05:
    print("Neighbourhood prices are different")
else:
    print("No significant difference")


# H5
print("\nH5: Weekend vs Weekday Prices")

calendar["available"] = calendar["available"].replace({
    "t": True,
    "f": False
})

calendar["is_weekend"] = calendar["is_weekend"].replace({
    "True": True,
    "False": False
})

available_data = calendar[
    calendar["available"] == True
]

weekend = available_data[
    available_data["is_weekend"] == True
]["price"].dropna()

weekday = available_data[
    available_data["is_weekend"] == False
]["price"].dropna()

stat, p = mannwhitneyu(weekend, weekday)

print("P-value:", round(p, 5))

if p < 0.05:
    print("Significant difference")
else:
    print("No significant difference")

print("\nDone")