
import pandas as pd
import re
from pathlib import Path

file_path = Path("data/clean/date_mismatches.csv")
data = pd.read_csv(file_path)

def parse_transaction_date(value):
    if pd.isna(value):
        return pd.NaT

    value = str(value).strip()

    # ISO format: YYYY-MM-DD
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return pd.to_datetime(
            value,
            format="%Y-%m-%d",
            errors="coerce"
        )

    # Other formats: DD/MM/YYYY, DD-MM-YYYY, 25-Dec-25, etc.
    return pd.to_datetime(
        value,
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )


data["PARSED_DATE"] = data["TXN_DATE"].apply(parse_transaction_date)

source_parts = data["SOURCE_FILE"].str.extract(r"(\d{4})_(\d{2})")

data["SOURCE_YEAR"] = pd.to_numeric(source_parts[0], errors="coerce")
data["SOURCE_MONTH"] = pd.to_numeric(source_parts[1], errors="coerce")

data["ACTUAL_MISMATCH"] = (
    (data["PARSED_DATE"].dt.year != data["SOURCE_YEAR"]) |
    (data["PARSED_DATE"].dt.month != data["SOURCE_MONTH"])
)

print("\n========== CORRECTED DATE DIAGNOSTIC ==========")
print("Rows in report:", len(data))
print("Unparseable dates:", data["PARSED_DATE"].isna().sum())
print("Actual month mismatches:", data["ACTUAL_MISMATCH"].sum())
print("Rows matching source month:", (~data["ACTUAL_MISMATCH"]).sum())

print("\n========== FIRST 15 ACTUAL MISMATCHES ==========")

columns = ["TXN_NO", "TXN_DATE", "SOURCE_FILE", "PARSED_DATE"]

print(
    data.loc[data["ACTUAL_MISMATCH"], columns]
    .head(15)
    .to_string(index=False)
)

print("\n========== END ==========")
