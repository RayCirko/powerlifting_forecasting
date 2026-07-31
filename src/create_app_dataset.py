from pathlib import Path

import pandas as pd


SOURCE_PATH = Path("data/processed/modeling_dataset_zstd.parquet")
OUTPUT_PATH = Path("data/processed/app_dataset.parquet")


# These are the columns the deployed application is most likely to need.
# We exclude dozens of raw OpenPowerlifting columns that the app never uses.
COLUMNS_TO_KEEP = [
    "Name",
    "Sex",
    "Equipment",
    "Age",
    "BodyweightKg",
    "WeightClassKg",
    "Squat1Kg",
    "Bench1Kg",
    "Deadlift1Kg",
    "Best3SquatKg",
    "Best3BenchKg",
    "Best3DeadliftKg",
    "TotalKg",
    "Place",
    "Dots",
    "Wilks",
    "Tested",
    "Country",
    "Federation",
    "Date",
    "MeetName",
    "MeetCountry",
    "athlete_id",
    "Event",
    "prev_total",
    "prev_bodyweight",
    "competition_number",
    "best_previous_total",
    "days_since_previous_competition",
    "total_change",
    "years_active",
    "prev_squat",
    "prev_bench",
    "prev_deadlift",
]


print("Loading required columns...")

data = pd.read_parquet(
    SOURCE_PATH,
    columns=COLUMNS_TO_KEEP,
)

# Both app pages focus on athletes with competition history.
athlete_counts = data["Name"].value_counts()
eligible_athletes = athlete_counts[athlete_counts >= 2].index
data = data[data["Name"].isin(eligible_athletes)].copy()

# Categories use much less memory than repeated Python strings.
category_columns = [
    "Name",
    "Sex",
    "Equipment",
    "WeightClassKg",
    "Place",
    "Tested",
    "Country",
    "Federation",
    "MeetName",
    "athlete_id",
]

for column in category_columns:
    if column in data.columns:
        data[column] = data[column].astype("category")

# Reduce 64-bit numeric columns to 32-bit where practical.
for column in data.select_dtypes(include=["float64"]).columns:
    data[column] = pd.to_numeric(data[column], downcast="float")

for column in data.select_dtypes(include=["int64"]).columns:
    data[column] = pd.to_numeric(data[column], downcast="integer")

data = data.sort_values(["Name", "Date"])

data.to_parquet(
    OUTPUT_PATH,
    index=False,
    compression="zstd",
)

memory_mb = data.memory_usage(deep=True).sum() / 1024**2
file_mb = OUTPUT_PATH.stat().st_size / 1024**2

print(f"Rows and columns: {data.shape}")
print(f"In-memory size: {memory_mb:.1f} MB")
print(f"Saved file size: {file_mb:.1f} MB")
print(f"Created: {OUTPUT_PATH}")