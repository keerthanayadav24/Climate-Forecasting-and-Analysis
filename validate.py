
import pandas as pd

df = pd.read_csv("new_fetch.csv")
df["Date"] = pd.to_datetime(df["Date"])

print("\n===== HIGHEST RAINFALL OBSERVATIONS =====")
print(
    df.nlargest(10, "Rainfall")[
        ["Date", "City", "State_UT", "Rainfall",
         "Temp_Max", "Temp_Min", "WindSpeed"]
    ].to_string(index=False)
)

print("\n===== HIGHEST TEMPERATURE OBSERVATIONS =====")
print(
    df.nlargest(10, "Temp_Max")[
        ["Date", "City", "Temp_Max", "Temp_Min", "Rainfall"]
    ].to_string(index=False)
)

print("\n===== LOWEST TEMPERATURE OBSERVATIONS =====")
print(
    df.nsmallest(10, "Temp_Min")[
        ["Date", "City", "Temp_Max", "Temp_Min", "Rainfall"]
    ].to_string(index=False)
)
