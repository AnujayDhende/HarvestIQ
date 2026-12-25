from pathlib import Path
import pandas as pd

frames = []

for file in sorted(Path("data/raw").glob("*.csv")):
    df = pd.read_csv(file, dtype={"TXN_NO": "string"})
    df["SOURCE_FILE"] = file.name
    frames.append(df)

data = pd.concat(frames, ignore_index=True)

# 1. Parse mixed date formats
data["PARSED_DATE"] = pd.to_datetime(
    data["TXN_DATE"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

print("\n========== DATE VALIDATION ==========")
print("Invalid dates:", data["PARSED_DATE"].isna().sum())

for file, group in data.groupby("SOURCE_FILE"):
    parts = file.replace(".csv", "").split("_")
    expected_year = int(parts[2])
    expected_month = int(parts[3])

    wrong_month = group[
        (group["PARSED_DATE"].dt.year != expected_year) |
        (group["PARSED_DATE"].dt.month != expected_month)
    ]

    print(
        file,
        "| Parsed dates:", group["PARSED_DATE"].notna().sum(),
        "| Outside filename month:", len(wrong_month)
    )

print("\n========== DUPLICATE VALIDATION ==========")

original_columns = [
    c for c in data.columns
    if c not in ["SOURCE_FILE", "PARSED_DATE"]
]

exact_duplicate_rows = data.duplicated(
    subset=original_columns,
    keep=False
)

print("Rows belonging to exact duplicate groups:", exact_duplicate_rows.sum())

repeated = data[data.duplicated("TXN_NO", keep=False)]

print("Repeated transaction numbers:", repeated["TXN_NO"].nunique())
print("Rows with repeated transaction numbers:", len(repeated))

conflicting_ids = []

for txn, group in repeated.groupby("TXN_NO"):
    if len(group[original_columns].drop_duplicates()) > 1:
        conflicting_ids.append(txn)

print("Repeated transaction numbers with differing records:", len(conflicting_ids))

print("\n========== QUANTITY-RATE ANALYSIS ==========")

data["QTY_NUM"] = pd.to_numeric(data["QTY"], errors="coerce")
data["RATE_NUM"] = pd.to_numeric(data["RATE"], errors="coerce")
data["AMOUNT_NUM"] = pd.to_numeric(data["AMOUNT"], errors="coerce")

data["RATIO"] = data["AMOUNT_NUM"] / (
    data["QTY_NUM"] * data["RATE_NUM"]
)

print(
    data.groupby("UNIT")["RATIO"]
    .quantile([0.10, 0.25, 0.50, 0.75, 0.90])
    .to_string()
)

print("\nAudit completed. No source records were modified.")
