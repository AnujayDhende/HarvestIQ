
import pandas as pd
from pathlib import Path

# Load conflict report
file_path = Path("data/clean/conflicting_transactions.csv")

data = pd.read_csv(file_path)

# Convert numeric columns
for col in ["QTY", "RATE", "AMOUNT"]:
    data[col] = pd.to_numeric(data[col], errors="coerce")

# Group transactions by ID
results = []

for txn_id, group in data.groupby("TXN_NO"):

    group = group.copy()

    quantities = group["QTY"].tolist()
    amounts = group["AMOUNT"].tolist()
    rates = group["RATE"].tolist()

    first = group.iloc[0]

    results.append({
        "TXN_NO": txn_id,
        "TXN_DATE": first["TXN_DATE"],
        "TYPE": first["TYPE"],
        "UNIT": first["UNIT"],
        "MARKET": first["MARKET"],
        "ROW_COUNT": len(group),
        "QUANTITIES": " | ".join(map(str, quantities)),
        "RATES": " | ".join(map(str, rates)),
        "AMOUNTS": " | ".join(map(str, amounts)),
        "UNIQUE_QUANTITIES": group["QTY"].nunique(),
        "UNIQUE_AMOUNTS": group["AMOUNT"].nunique(),
        "UNIQUE_RATES": group["RATE"].nunique(),
        "SOURCE_FILES": " | ".join(group["SOURCE_FILE"].unique())
    })

report = pd.DataFrame(results)

output_path = Path("data/clean/transaction_conflict_analysis.csv")

report.to_csv(output_path, index=False)

print("\n========== TRANSACTION CONFLICT ANALYSIS ==========")

print("Conflicting transaction IDs:", len(report))

print("\nDetailed analysis:\n")

print(report.to_string(index=False))

print("\nReport saved to:", output_path)
