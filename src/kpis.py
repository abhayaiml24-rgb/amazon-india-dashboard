"""KPI and aggregation helpers (kept separate from the UI so they are easy to test)."""
import pandas as pd


def safe_div(a: float, b: float) -> float:
    return a / b if b else 0.0


def headline_kpis(df: pd.DataFrame) -> dict:
    orders = len(df)
    sales = df["Total_Sales_INR"].sum()
    profit = df["Profit_INR"].sum()
    return {
        "sales": sales,
        "profit": profit,
        "orders": orders,
        "units": int(df["Quantity"].sum()),
        "aov": safe_div(sales, orders),
        "margin": safe_div(profit, sales) * 100,
        "revenue_lost": df["Revenue_Lost_INR"].sum(),
    }


def status_counts(df: pd.DataFrame) -> dict:
    counts = df["Order_Status"].value_counts().to_dict()
    total = len(df)
    out = {s: int(counts.get(s, 0)) for s in ["Delivered", "Shipped", "Returned", "Cancelled"]}
    out["return_rate"] = safe_div(out["Returned"], total) * 100
    out["cancel_rate"] = safe_div(out["Cancelled"], total) * 100
    return out


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("Month", as_index=False)
              .agg(Sales=("Total_Sales_INR", "sum"), Profit=("Profit_INR", "sum")))


def by_category(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("Category", as_index=False)
              .agg(Sales=("Total_Sales_INR", "sum"),
                   Profit=("Profit_INR", "sum"),
                   Units=("Quantity", "sum"),
                   Orders=("Order_ID", "count")))


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (df.groupby(["Product", "Category"], as_index=False)
              .agg(Sales=("Total_Sales_INR", "sum"),
                   Profit=("Profit_INR", "sum"),
                   Units=("Quantity", "sum"))
              .nlargest(n, "Sales"))


def category_losses(df: pd.DataFrame) -> pd.DataFrame:
    lost = df[df["Order_Status"].isin(["Returned", "Cancelled"])]
    pivot = (lost.pivot_table(index="Category", columns="Order_Status",
                              values="Order_ID", aggfunc="count", fill_value=0)
                 .reindex(columns=["Returned", "Cancelled"], fill_value=0)
                 .reset_index())
    return pivot


def group_summary(df: pd.DataFrame, col: str) -> pd.DataFrame:
    return (df.groupby(col, as_index=False)
              .agg(Sales=("Total_Sales_INR", "sum"),
                   Profit=("Profit_INR", "sum"),
                   Orders=("Order_ID", "count")))


def inr(x: float) -> str:
    """Format rupees in Indian style: ₹12.58 Cr / ₹4.20 L / ₹8,500."""
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e7:
        return f"{sign}₹{x / 1e7:.2f} Cr"
    if x >= 1e5:
        return f"{sign}₹{x / 1e5:.2f} L"
    return f"{sign}₹{x:,.0f}"
