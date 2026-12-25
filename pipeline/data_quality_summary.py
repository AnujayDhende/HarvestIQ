
import pandas as pd
from pathlib import Path

clean_dir = Path("data/clean")

# Load exception reports
date_mismatches = pd.read_csv(
    clean_dir / "date_mismatches.csv"
)

invalid_dates = pd.read_csv(
    clean_dir / "invalid_dates.csv"
)

conflicts = pd.read_csv(
    clean_dir / "conflicting_transactions.csv"
)

duplicates = pd.read_csv(
    clean_dir / "duplicate_summary.csv"
)

# Count distinct conflicting transaction IDs
conflict_ids = conflicts["TXN_NO"].nunique()

# Calculate duplicate statistics
duplicate_groups = len(duplicates)

duplicate_rows = duplicates["OCCURRENCE_COUNT"].sum()

extra_duplicate_rows = (
    duplicates["OCCURRENCE_COUNT"] - 1
).sum()

# Create summary
summary = pd.DataFrame([
    {
        "VALIDATION_CHECK": "Total source records",
        "COUNT": 4468,
        "STATUS": "INFORMATION"
    },
    {
        "VALIDATION_CHECK": "Invalid dates",
        "COUNT": len(invalid_dates),
        "STATUS": "PASSED" if len(invalid_dates) == 0 else "REVIEW"
    },
    {
        "VALIDATION_CHECK": "Date mismatches",
        "COUNT": len(date_mismatches),
        "STATUS": "PASSED" if len(date_mismatches) == 0 else "REVIEW"
    },
    {
        "VALIDATION_CHECK": "Conflicting transaction IDs",
        "COUNT": conflict_ids,
        "STATUS": "REVIEW"
    },
    {
        "VALIDATION_CHECK": "Conflicting transaction rows",
        "COUNT": len(conflicts),
        "STATUS": "REVIEW"
    },
    {
        "VALIDATION_CHECK": "Exact duplicate groups",
        "COUNT": duplicate_groups,
        "STATUS": "REVIEW"
    },
    {
        "VALIDATION_CHECK": "Rows in duplicate groups",
        "COUNT": duplicate_rows,
        "STATUS": "REVIEW"
    },
    {
        "VALIDATION_CHECK": "Extra duplicate occurrences",
        "COUNT": extra_duplicate_rows,
        "STATUS": "REVIEW"
    }
])

output_file = clean_dir / "data_quality_summary.csv"

summary.to_csv(output_file, index=False)

print("\n========== HARVESTIQ DATA QUALITY SUMMARY ==========")

print(summary.to_string(index=False))

print("\nSaved report:", output_file)
