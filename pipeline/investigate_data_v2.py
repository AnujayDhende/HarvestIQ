from pathlib import Path
import pandas as pd

files = sorted(Path("data/raw").glob("*.csv"))
frames = []

for file in files:
    df = pd.read_csv(file, dtype={"TXN_NO": "string"})
    df["SOURCE_FILE"] = file.name
    frames.append(df)

data = pd.concat(frames, ignore_index=True)

print("\n========== 1. ORIGINAL DATE FORMATS ==========")

for file, group in data.groupby("SOURCE_FILE"):
    print("\nFILE:", file)
    print("Sample original dates:")
    print(group["TXN_DATE"].dropna().head(8).to_list())

    formats = group["TXN_DATE"].astype(str).str.extract(
        r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$"
    )
    iso_count = formats[0].notna().sum()

    other_formats = group["TXN_DATE"].astype(str).str.extract(
        r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})$"
    )
    other_count = other_formats[0].notna().sum()

    print("YYYY-MM-DD style:", iso_count)
    print("DD-MM-YYYY or MM-DD-YYYY style:", other_count)

print("\n========== 2. REPEATED TRANSACTION DETAILS ==========")

duplicates = data[
    data.duplicated("TXN_NO", keep=False)
].sort_values(["SOURCE_FILE", "TXN_NO"])

columns = [
    "TXN_NO", "TXN_DATE", "TYPE", "QTY",
    "UNIT", "RATE", "AMOUNT", "MARKET", "SOURCE_FILE"
]

print(duplicates[columns].head(30).to_string(index=False))

print("\n========== 3. AMOUNT TO QUANTITY-RATE RATIO ==========")

data["QTY_NUM"] = pd.to_numeric(data["QTY"], errors="coerce")
data["RATE_NUM"] = pd.to_numeric(data["RATE"], errors="coerce")
data["AMOUNT_NUM"] = pd.to_numeric(data["AMOUNT"], errors="coerce")

data["AMOUNT_RATIO"] = (
    data["AMOUNT_NUM"] / (data["QTY_NUM"] * data["RATE_NUM"])
)

print(
    data.groupby("UNIT")["AMOUNT_RATIO"]
    .describe()
    .to_string()
)

print("\n========== 4. TRANSACTION TYPES BY UNIT ==========")
print(pd.crosstab(data["TYPE"], data["UNIT"]).to_string())
