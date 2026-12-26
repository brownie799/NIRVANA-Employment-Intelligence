import pandas as pd
import numpy as np
import os

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

DATA_PATH = "data/Unemployment in India.csv"

OUTPUT_DIR = "outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("\nNIRVANA | EMPLOYMENT DATA ANALYSIS")
print("=" * 55)


# --------------------------------------------------
# 1. LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

# Remove unwanted spaces from column names
df.columns = df.columns.str.strip()

# Remove spaces from text values
for column in df.select_dtypes(include="object").columns:
    df[column] = df[column].str.strip()

print("\nDATASET LOADED SUCCESSFULLY")

print("Dataset shape:", df.shape)

print("\nAvailable columns:")
print(df.columns.tolist())


# --------------------------------------------------
# 2. DATA CLEANING
# --------------------------------------------------

print("\nDATA QUALITY REPORT")

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate records:")
print(df.duplicated().sum())

df = df.drop_duplicates()

# Convert date column
df["Date"] = pd.to_datetime(
    df["Date"],
    dayfirst=True,
    errors="coerce"
)

# Convert numerical columns
numeric_columns = [
    "Estimated Unemployment Rate (%)",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)"
]

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Remove records without essential information
df = df.dropna(
    subset=[
        "Region",
        "Date",
        "Estimated Unemployment Rate (%)",
        "Estimated Employed",
        "Estimated Labour Participation Rate (%)"
    ]
)

# Remove impossible percentage values
df = df[
    df["Estimated Unemployment Rate (%)"].between(0, 100)
]

df = df[
    df["Estimated Labour Participation Rate (%)"].between(0, 100)
]

print("\nCleaning completed.")
print("Clean dataset shape:", df.shape)


# --------------------------------------------------
# 3. FEATURE ENGINEERING
# --------------------------------------------------

df["Year"] = df["Date"].dt.year

df["Month"] = df["Date"].dt.month_name()

df["Month_Number"] = df["Date"].dt.month

df["Year_Month"] = df["Date"].dt.to_period("M").astype(str)

df["COVID_Period"] = np.where(
    df["Date"] < pd.Timestamp("2020-03-01"),
    "Pre-COVID",
    "COVID Period"
)


# --------------------------------------------------
# 4. DESCRIPTIVE STATISTICS
# --------------------------------------------------

print("\nDESCRIPTIVE STATISTICS")

print(
    df[
        numeric_columns
    ].describe()
)


# --------------------------------------------------
# 5. REGION-WISE ANALYSIS
# --------------------------------------------------

region_analysis = (
    df.groupby("Region")
    .agg(
        Average_Unemployment=(
            "Estimated Unemployment Rate (%)",
            "mean"
        ),
        Average_Employment=(
            "Estimated Employed",
            "mean"
        ),
        Average_Labour_Participation=(
            "Estimated Labour Participation Rate (%)",
            "mean"
        )
    )
    .sort_values(
        "Average_Unemployment",
        ascending=False
    )
)

print("\nREGION-WISE ANALYSIS")

print(region_analysis)

region_analysis.to_csv(
    f"{OUTPUT_DIR}/region_analysis.csv"
)


# --------------------------------------------------
# 6. MONTH-WISE ANALYSIS
# --------------------------------------------------

monthly_analysis = (
    df.groupby("Month_Number")
    ["Estimated Unemployment Rate (%)"]
    .mean()
    .reset_index()
)

print("\nMONTHLY UNEMPLOYMENT ANALYSIS")

print(monthly_analysis)

monthly_analysis.to_csv(
    f"{OUTPUT_DIR}/monthly_analysis.csv",
    index=False
)


# --------------------------------------------------
# 7. COVID-19 IMPACT ANALYSIS
# --------------------------------------------------

covid_analysis = (
    df.groupby("COVID_Period")
    ["Estimated Unemployment Rate (%)"]
    .agg(["mean", "median", "max", "min", "count"])
)

print("\nCOVID-19 IMPACT")

print(covid_analysis)

covid_analysis.to_csv(
    f"{OUTPUT_DIR}/covid_analysis.csv"
)


# --------------------------------------------------
# 8. CORRELATION ANALYSIS
# --------------------------------------------------

correlation = df[
    numeric_columns
].corr()

print("\nCORRELATION MATRIX")

print(correlation)

correlation.to_csv(
    f"{OUTPUT_DIR}/correlation_matrix.csv"
)


# --------------------------------------------------
# 9. STATE-WISE TIME SERIES
# --------------------------------------------------

time_series = (
    df.groupby(
        ["Region", "Year_Month"]
    )["Estimated Unemployment Rate (%)"]
    .mean()
    .reset_index()
)

time_series.to_csv(
    f"{OUTPUT_DIR}/time_series.csv",
    index=False
)


# --------------------------------------------------
# 10. EXPORT CLEANED DATA
# --------------------------------------------------

df.to_csv(
    f"{OUTPUT_DIR}/cleaned_unemployment_data.csv",
    index=False
)


# --------------------------------------------------
# 11. FINAL SUMMARY
# --------------------------------------------------

print("\nFINAL PROJECT SUMMARY")
print("=" * 55)

print("Total records:", len(df))

print("Unique regions:", df["Region"].nunique())

print(
    "Average unemployment rate:",
    round(
        df["Estimated Unemployment Rate (%)"].mean(),
        2
    ),
    "%"
)

print(
    "Highest recorded unemployment:",
    round(
        df["Estimated Unemployment Rate (%)"].max(),
        2
    ),
    "%"
)

print(
    "Highest unemployment region:",
    region_analysis.index[0]
)

print("\nAll analysis files exported successfully.")

print("NIRVANA analysis completed.")