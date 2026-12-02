
import pandas as pd
import numpy as np
import os

# ======================================================
# LOAD DATASET
# ======================================================

INPUT_FILE = "new_fetch.csv"
OUTPUT_FILE = "cleaned_new_fetch.csv"

df = pd.read_csv(INPUT_FILE)

print("=" * 50)
print("CLIMATEWISE DATA CLEANING AND VALIDATION")
print("=" * 50)

print("\nOriginal Shape:", df.shape)

# ======================================================
# CHECK REQUIRED COLUMNS
# ======================================================

required_columns = [
    "Date", "State_UT", "City",
    "Temp_Max", "Temp_Min",
    "Rainfall", "WindSpeed"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

df = df[required_columns].copy()

# ======================================================
# CONVERT DATE COLUMN
# ======================================================

df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

invalid_dates = df["Date"].isna().sum()

print("\nInvalid dates:", invalid_dates)

df = df.dropna(subset=["Date"])

# ======================================================
# NUMERIC CONVERSION
# ======================================================

numeric_columns = [
    "Temp_Max",
    "Temp_Min",
    "Rainfall",
    "WindSpeed"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# ======================================================
# REMOVE INVALID IDENTIFIERS
# ======================================================

df = df.dropna(
    subset=["State_UT", "City"]
)

# ======================================================
# CHECK MISSING VALUES
# ======================================================

print("\nMissing values before removal:")
print(df.isnull().sum())

missing_before = df.isnull().sum().sum()

# ======================================================
# REMOVE MISSING VALUES
# ======================================================

df = df.dropna()

print("\nMissing values removed:", missing_before)

# ======================================================
# REMOVE DUPLICATES
# ======================================================

exact_duplicates = df.duplicated().sum()

df = df.drop_duplicates()

city_date_duplicates = df.duplicated(
    subset=["Date", "State_UT", "City"]
).sum()

print("\nExact duplicates removed:", exact_duplicates)
print("Remaining duplicate city-date records:", city_date_duplicates)

# Keep the latest row if conflicting city-date records exist
df = df.drop_duplicates(
    subset=["Date", "State_UT", "City"],
    keep="last"
)

# ======================================================
# DATA QUALITY CHECKS
# ======================================================

negative_rainfall = (df["Rainfall"] < 0).sum()

df["Rainfall"] = df["Rainfall"].clip(lower=0)

invalid_temperature = (
    df["Temp_Max"] < df["Temp_Min"]
).sum()

negative_wind = (df["WindSpeed"] < 0).sum()

print("\nData quality checks:")
print("Negative rainfall values corrected:", negative_rainfall)
print("Maximum temperature below minimum:", invalid_temperature)
print("Negative wind speed values:", negative_wind)

# ======================================================
# SORT DATA
# ======================================================

df = df.sort_values(
    by=["State_UT", "City", "Date"]
).reset_index(drop=True)

# ======================================================
# SAVE CLEANED DATASET
# ======================================================

df.to_csv(OUTPUT_FILE, index=False)

# ======================================================
# FINAL VALIDATION REPORT
# ======================================================

print("\n" + "=" * 50)
print("FINAL VALIDATION REPORT")
print("=" * 50)

print("\nCleaned Shape:", df.shape)

print("Total Cities:", df["City"].nunique())

print("Total States/UT labels:", df["State_UT"].nunique())

print("Date Range:")
print(df["Date"].min(), "to", df["Date"].max())

print("\nRecords per city:")
print(df.groupby("City").size())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nRemaining Duplicate City-Date Records:")
print(
    df.duplicated(
        subset=["Date", "State_UT", "City"]
    ).sum()
)

print("\nSaved as:", OUTPUT_FILE)

print("\nDATA CLEANING COMPLETED!")



import pandas as pd

df = pd.read_csv("new_fetch.csv")

df["Date"] = pd.to_datetime(df["Date"])

print("=" * 50)
print("CLIMATEWISE DATASET VALIDATION")
print("=" * 50)

print("\nDataset Shape:", df.shape)

print("\nUnique Cities:")
print(sorted(df["City"].unique()))

print("\nCity-wise Record Count:")
print(df.groupby("City").size())

print("\nDate Coverage by City:")
print(
    df.groupby("City")["Date"]
    .agg(["min", "max", "count"])
)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nExact Duplicate Rows:")
print(df.duplicated().sum())

print("\nDuplicate City-Date Records:")
print(
    df.duplicated(
        subset=["Date", "State_UT", "City"]
    ).sum()
)

print("\nInvalid Temperature Records:")
print((df["Temp_Max"] < df["Temp_Min"]).sum())

print("\nNegative Rainfall:")
print((df["Rainfall"] < 0).sum())

print("\nNegative Wind Speed:")
print((df["WindSpeed"] < 0).sum())

print("\nValidation Completed!")
