from pathlib import Path
import pandas as pd

files = sorted(Path("data/raw").glob("*.csv"))

if not files:
    print("No CSV files found in data/raw")
    raise SystemExit

frames = []

for file in files:
    df = pd.read_csv(file)
    df["SOURCE_FILE"] = file.name
    frames.append(df)
    print(f"{file.name}: {len(df):,} rows")

data = pd.concat(frames, ignore_index=True)

print("\nTOTAL RECORDS:", f"{len(data):,}")
print("TOTAL COLUMNS:", len(data.columns))

print("\n--- COLUMN DATA TYPES ---")
print(data.dtypes.to_string())

print("\n--- MISSING VALUES ---")
print(data.isnull().sum().to_string())

print("\n--- DATE RANGE ---")
dates = pd.to_datetime(data["TXN_DATE"], errors="coerce", dayfirst=True)
print("Earliest transaction:", dates.min())
print("Latest transaction:", dates.max())
print("Invalid transaction dates:", dates.isna().sum())

print("\n--- DUPLICATE TRANSACTION NUMBERS ---")
print(data["TXN_NO"].duplicated().sum())

print("\n--- BUSINESS CATEGORY VALUES ---")
for column in ["TYPE", "UNIT", "MARKET", "VARIETY", "GRADE"]:
    print(f"\n{column}:")
    print(data[column].value_counts(dropna=False).head(20).to_string())

print("\n--- NUMERIC COLUMN SUMMARY ---")
for column in ["QTY", "RATE", "AMOUNT", "OIL_PCT", "MOISTURE"]:
    values = pd.to_numeric(data[column], errors="coerce")
    print(f"\n{column}:")
    print(values.describe().to_string())
