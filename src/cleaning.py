"""Data cleaning for the Amazon India Dashboard.

Run from the project root:
    python -m src.cleaning
Reads  data/raw/Amazon_Sales_Data_India.xlsx
Writes data/processed/cleaned_sales.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT / "data" / "raw" / "Amazon_Sales_Data_India.xlsx"
CLEAN_FILE = ROOT / "data" / "processed" / "cleaned_sales.csv"

TEXT_COLS = ["Category", "Product", "Payment_Method", "Fulfillment",
             "Order_Status", "Ship_State"]
NUM_COLS = ["Quantity", "Unit_Price_INR", "Discount_Pct",
            "Total_Sales_INR", "Profit_INR"]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Fix data types
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    for col in NUM_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 2. Trim stray spaces in text columns
    for col in TEXT_COLS:
        df[col] = df[col].astype("string").str.strip()

    # 3. Drop duplicates and rows with missing key fields
    df = df.drop_duplicates(subset="Order_ID")
    df = df.dropna(subset=["Order_ID", "Order_Date", "Total_Sales_INR",
                           "Profit_INR", "Order_Status"])

    # 4. Drop impossible values
    df = df[(df["Quantity"] > 0) & (df["Total_Sales_INR"] > 0)]

    # 5. Helper columns used by the dashboard
    df["Year"] = df["Order_Date"].dt.year
    df["Month"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()
    df["Month_Label"] = df["Order_Date"].dt.strftime("%b %Y")
    df["Quarter"] = "Q" + df["Order_Date"].dt.quarter.astype(str) + " " + df["Year"].astype(str)
    df["Lost_Order"] = df["Order_Status"].isin(["Cancelled", "Returned"])
    df["Revenue_Lost_INR"] = df["Total_Sales_INR"].where(df["Lost_Order"], 0.0)

    return df.sort_values("Order_Date").reset_index(drop=True)


def main() -> None:
    raw = pd.read_excel(RAW_FILE)
    cleaned = clean(raw)
    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(CLEAN_FILE, index=False)
    print(f"Raw rows    : {len(raw):,}")
    print(f"Cleaned rows: {len(cleaned):,}")
    print(f"Saved to    : {CLEAN_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
