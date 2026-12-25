
import pandas as pd
from pathlib import Path

# Load all original CSV files
raw_dir = Path("data/raw")
output_dir = Path("data/clean")

files = sorted(raw_dir.glob("*.csv"))

if not files:
    raise FileNotFoundError("No CSV files found in data/raw")

frames = []

for file in files:
    df = pd.read_csv(file)
    df["SOURCE_FILE"] = file.name
    frames.append(df)

data = pd.concat(frames, ignore_index=True)

# Exclude source filename because duplicate comparison
# should focus on original transaction fields.
comparison_columns = [
    col for col in data.columns
    if col != "SOURCE_FILE"
]

# Identify exact duplicate groups
duplicate_groups = (
    data.groupby(comparison_columns, dropna=False)
    .size()
    .reset_index(name="OCCURRENCE_COUNT")
)

duplicate_groups = duplicate_groups[
    duplicate_groups["OCCURRENCE_COUNT"] > 1
].copy()

# Save duplicate summary
output_file = output_dir / "duplicate_summary.csv"

duplicate_groups.to_csv(output_file, index=False)

print("\n========== DUPLICATE SUMMARY ==========")

print("Total source records:", len(data))

print("Unique duplicate groups:", len(duplicate_groups))

print(
    "Rows involved in duplicate groups:",
    duplicate_groups["OCCURRENCE_COUNT"].sum()
)

print(
    "Extra repeated rows:",
    (
        duplicate_groups["OCCURRENCE_COUNT"] - 1
    ).sum()
)

print("\nDuplicate transaction summary:")

print(
    duplicate_groups[
        ["TXN_NO", "TXN_DATE", "QTY", "UNIT",
         "AMOUNT", "OCCURRENCE_COUNT"]
    ].to_string(index=False)
)

print("\nSaved report:", output_file)
