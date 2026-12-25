from pathlib import Path
import pandas as pd

files = sorted(Path("data/raw").glob("*.csv"))
frames = []

for file in files:
    df = pd.read_csv(file, dtype={"TXN_NO": "string"})
    df["SOURCE_FILE"] = file.name
    df["PARSED_DATE"] = pd.to_datetime(
        df["TXN_DATE"], errors="coerce", dayfirst=True
    )
    frames.append(df)

data = pd.concat(frames, ignore_index=True)

print("\n--- DATE RANGE BY FILE ---")
for file, group in data.groupby("SOURCE_FILE"):
    print(
        file,
        "| Earliest:", group["PARSED_DATE"].min(),
        "| Latest:", group["PARSED_DATE"].max(),
        "| Invalid dates:", group["PARSED_DATE"].isna().sum()
    )

print("\n--- TRANSACTION TYPES BY FILE ---")
print(pd.crosstab(data["SOURCE_FILE"], data["TYPE"]).to_string())

print("\n--- TRANSACTION TYPE COUNTS ---")
print(data["TYPE"].value_counts(dropna=False).to_string())

print("\n--- QUANTITY UNITS ---")
print(data.groupby("UNIT", dropna=False)["QTY"].agg(
    ["count", "min", "max", "sum"]
).to_string())

print("\n--- REPEATED TRANSACTION NUMBERS ---")
duplicates = data[data.duplicated("TXN_NO", keep=False)]

print("Rows with repeated transaction numbers:", len(duplicates))
print("Distinct repeated transaction numbers:", duplicates["TXN_NO"].nunique())

if not duplicates.empty:
    print("\nRepeated transaction numbers by source file:")
    print(pd.crosstab(
        duplicates["TXN_NO"],
        duplicates["SOURCE_FILE"]
    ).head(15).to_string())

print("\n--- RATE AND AMOUNT RELATIONSHIP ---")
data["CALCULATED_AMOUNT"] = (
    pd.to_numeric(data["QTY"], errors="coerce")
    * pd.to_numeric(data["RATE"], errors="coerce")
)
data["AMOUNT_DIFFERENCE"] = (
    pd.to_numeric(data["AMOUNT"], errors="coerce")
    - data["CALCULATED_AMOUNT"]
)

print(data["AMOUNT_DIFFERENCE"].describe().to_string())
