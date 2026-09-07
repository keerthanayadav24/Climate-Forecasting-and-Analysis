import pandas as pd

# ======================================================
# LOAD DATASET
# ======================================================

df = pd.read_csv("India_weather.csv")

print("Original Shape:")
print(df.shape)

# ======================================================
# REMOVE DUPLICATES
# ======================================================

df = df.drop_duplicates()

# ======================================================
# CONVERT DATE COLUMN
# ======================================================

df["Date"] = pd.to_datetime(df["Date"])

# ======================================================
# NUMERIC CONVERSION
# ======================================================

cols = [
    "Temp_Max",
    "Temp_Min",
    "Rainfall",
    "WindSpeed"
]

df[cols] = df[cols].apply(
    pd.to_numeric,
    errors="coerce"
)

# ======================================================
# REMOVE MISSING VALUES
# ======================================================

df = df.dropna()

# ======================================================
# FIX NEGATIVE RAINFALL
# ======================================================

df["Rainfall"] = df["Rainfall"].clip(lower=0)

# ======================================================
# SAVE CLEANED DATASET
# ======================================================

df.to_csv(
    "cleaned_india_weather.csv",
    index=False
)

# ======================================================
# OUTPUT
# ======================================================

print("\nCleaned Dataset Shape:")
print(df.shape)

print("\nData Cleaning Completed!")

print("\nSaved as:")
print("cleaned_india_weather.csv")