
import pandas as pd
import re
from pathlib import Path


# ============================================================
# 1. PROJECT PATHS
# ============================================================

RAW_DATA_DIR = Path("data/raw")
CLEAN_DATA_DIR = Path("data/clean")

CLEAN_DATA_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. DATE PARSING FUNCTION
# ============================================================

def parse_transaction_date(value):
    """
    Parse mixed transaction date formats safely.

    ISO dates (YYYY-MM-DD) are handled separately so that
    dayfirst=True does not incorrectly reverse their meaning.
    """

    if pd.isna(value):
        return pd.NaT

    value = str(value).strip()

    # Handle ISO format: YYYY-MM-DD
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return pd.to_datetime(
            value,
            format="%Y-%m-%d",
            errors="coerce"
        )

    # Handle other formats:
    # DD/MM/YY, DD-MM-YYYY, 25-Dec-25, etc.
    return pd.to_datetime(
        value,
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )


# ============================================================
# 3. LOAD ALL RAW CSV FILES
# ============================================================

csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))

if not csv_files:
    raise FileNotFoundError(
        "No CSV files found in data/raw/. "
        "Please check the dataset folder."
    )

dataframes = []

for file in csv_files:
    df = pd.read_csv(file)

    df["SOURCE_FILE"] = file.name

    dataframes.append(df)

data = pd.concat(dataframes, ignore_index=True)

print("\nTotal records loaded:", len(data))
print("Total source files:", len(csv_files))


# ============================================================
# 4. DATE MISMATCH VALIDATION
# ============================================================

data["PARSED_DATE"] = data["TXN_DATE"].apply(
    parse_transaction_date
)

# Extract year and month from source filename
source_parts = data["SOURCE_FILE"].str.extract(
    r"(\d{4})_(\d{2})"
)

data["SOURCE_YEAR"] = pd.to_numeric(
    source_parts[0],
    errors="coerce"
)

data["SOURCE_MONTH"] = pd.to_numeric(
    source_parts[1],
    errors="coerce"
)

# Identify invalid dates
invalid_dates = data[
    data["PARSED_DATE"].isna()
].copy()

# Identify records whose transaction month differs
# from the month mentioned in the source filename
date_mismatches = data[
    data["PARSED_DATE"].notna()
    & (
        (data["PARSED_DATE"].dt.year != data["SOURCE_YEAR"])
        | (data["PARSED_DATE"].dt.month != data["SOURCE_MONTH"])
    )
].copy()

date_mismatches.to_csv(
    CLEAN_DATA_DIR / "date_mismatches.csv",
    index=False
)

invalid_dates.to_csv(
    CLEAN_DATA_DIR / "invalid_dates.csv",
    index=False
)


# ============================================================
# 5. CONFLICTING TRANSACTION VALIDATION
# ============================================================

# Repeated transaction IDs
transaction_counts = data["TXN_NO"].value_counts(dropna=True)

repeated_ids = transaction_counts[
    transaction_counts > 1
].index

repeated_transactions = data[
    data["TXN_NO"].isin(repeated_ids)
].copy()

# Find repeated transaction IDs having different records.
# Exact duplicates are not considered conflicting here.
comparison_columns = [
    col for col in data.columns
    if col not in [
        "SOURCE_FILE",
        "PARSED_DATE",
        "SOURCE_YEAR",
        "SOURCE_MONTH"
    ]
]

conflicting_ids = []

for txn_id, group in repeated_transactions.groupby("TXN_NO"):
    if len(group[comparison_columns].drop_duplicates()) > 1:
        conflicting_ids.append(txn_id)

conflicting_transactions = repeated_transactions[
    repeated_transactions["TXN_NO"].isin(conflicting_ids)
].copy()

conflicting_transactions.to_csv(
    CLEAN_DATA_DIR / "conflicting_transactions.csv",
    index=False
)


# ============================================================
# 6. EXACT DUPLICATE CANDIDATE VALIDATION
# ============================================================

# Compare original transaction fields, excluding source filename
# and calculated validation columns.
duplicate_columns = [
    col for col in data.columns
    if col not in [
        "SOURCE_FILE",
        "PARSED_DATE",
        "SOURCE_YEAR",
        "SOURCE_MONTH"
    ]
]

exact_duplicates = data[
    data.duplicated(
        subset=duplicate_columns,
        keep=False
    )
].copy()

exact_duplicates.to_csv(
    CLEAN_DATA_DIR / "exact_duplicate_candidates.csv",
    index=False
)


# ============================================================
# 7. AMOUNT-RATIO INVESTIGATION
# ============================================================

# Calculate amount / (quantity * rate) for investigation.
# IMPORTANT:
# This is an exploratory ratio, NOT a confirmed error rule.
# Different units and rate conventions can produce different
# valid ratios. No records are automatically rejected.

data["QTY_NUMERIC"] = pd.to_numeric(
    data["QTY"],
    errors="coerce"
)

data["RATE_NUMERIC"] = pd.to_numeric(
    data["RATE"],
    errors="coerce"
)

data["AMOUNT_NUMERIC"] = pd.to_numeric(
    data["AMOUNT"],
    errors="coerce"
)

valid_ratio_rows = data[
    (data["QTY_NUMERIC"] > 0)
    & (data["RATE_NUMERIC"] > 0)
    & (data["AMOUNT_NUMERIC"] > 0)
].copy()

valid_ratio_rows["AMOUNT_RATIO"] = (
    valid_ratio_rows["AMOUNT_NUMERIC"]
    / (
        valid_ratio_rows["QTY_NUMERIC"]
        * valid_ratio_rows["RATE_NUMERIC"]
    )
)

# Save all ratios for business-rule investigation.
# Do not label them as confirmed errors.
valid_ratio_rows.to_csv(
    CLEAN_DATA_DIR / "amount_ratio_investigation.csv",
    index=False
)


# ============================================================
# 8. FINAL EXCEPTION REPORT SUMMARY
# ============================================================

repeated_transaction_rows = len(repeated_transactions)

print("\n========== EXCEPTION REPORT ==========")

print("Total records:", len(data))

print("Invalid dates:", len(invalid_dates))

print("Date mismatches:", len(date_mismatches))

print("Conflicting transaction rows:",
      len(conflicting_transactions))

print("Conflicting transaction IDs:",
      len(conflicting_ids))

print("Repeated transaction IDs:",
      len(repeated_ids))

print("Repeated transaction rows:",
      repeated_transaction_rows)

print("Exact duplicate candidate rows:",
      len(exact_duplicates))

print("Amount ratio investigation rows:",
      len(valid_ratio_rows))

print("\nReports saved in data/clean/")

print("\n========== REPORT COMPLETED ==========")
