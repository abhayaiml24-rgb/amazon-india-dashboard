# 🛒 Amazon India Dashboard

An interactive management dashboard built with **Python, Streamlit and Plotly**. It turns 10,000 Amazon India orders (Jan 2024 – Aug 2026) into clear KPIs, charts and plain-English insights, so a non-technical manager can see how the business is doing at a glance.

**Live demo:** https://amazon-india-dashboard-khn9kjdd4kzekkmmscqs4k.streamlit.app/

![Overview](screenshots/01_overview_kpis.png)

## Business problem
Manoj needs a simple one-page dashboard to hand to his manager, Ravi, who has no technical background. It answers four questions:

| # | Business question | What the dashboard shows |
|---|---|---|
| 1 | How is the business performing overall? | Total Sales, Profit, Profit Margin, Orders, Units, Average Order Value, monthly sales & profit trend |
| 2 | Which products and categories drive the business? | Category-wise sales, profit and units; Top 10 products by sales |
| 3 | How many orders are completed vs lost? | Delivered / Shipped / Returned / Cancelled counts, Return Rate %, Cancellation Rate %, category-wise returns & cancellations |
| 4 | Which payment, fulfilment and state channels generate business? | Sales & profit by payment method and fulfilment method; state-wise sales, profit and orders |

Every chart responds to the sidebar filters: **date range, category, state, fulfilment, payment method and order status**. A **Key Insights** box at the bottom rewrites itself as filters change.

## Dataset
`data/raw/Amazon_Sales_Data_India.xlsx` has 10,000 orders and 13 columns:
`Order_ID, Order_Date, Category, Product, Quantity, Unit_Price_INR, Discount_Pct, Total_Sales_INR, Profit_INR, Payment_Method, Fulfillment, Order_Status, Ship_State`.

The file contains no duplicates, nulls or negative values. `Total_Sales_INR` equals `Quantity × Unit_Price × (1 − Discount)` for every row.

### Definitions used
- **Total Sales** = sum of `Total_Sales_INR` over all orders in the selection (gross, including cancelled and returned).
- **Profit Margin %** = Total Profit ÷ Total Sales.
- **Revenue Lost** = sales value of Cancelled + Returned orders. In this dataset these orders carry ₹0 profit.
- **Return Rate / Cancellation Rate** = Returned (or Cancelled) orders ÷ total orders.

## Data cleaning (`src/cleaning.py`)
1. Converted dates and numeric columns to proper types.
2. Trimmed stray spaces in text columns.
3. Removed duplicate Order IDs, rows with missing key fields, and non-positive quantity or sales.
4. Added helper columns: `Year`, `Month`, `Quarter`, `Lost_Order`, `Revenue_Lost_INR`.

## Project structure
```
amazon-india-dashboard/
├── app.py                      # Streamlit dashboard
├── src/
│   ├── cleaning.py             # raw Excel -> cleaned CSV
│   └── kpis.py                 # KPI and aggregation functions
├── data/
│   ├── raw/Amazon_Sales_Data_India.xlsx
│   └── processed/cleaned_sales.csv
├── screenshots/
├── report/insights_report.md   # findings and recommendations for management
├── .streamlit/config.toml      # Amazon-style theme
├── requirements.txt
└── README.md
```

## Run locally
```bash
git clone https://github.com/<your-username>/amazon-india-dashboard.git
cd amazon-india-dashboard
python -m venv .venv
.venv\Scripts\activate          # Windows PowerShell (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m src.cleaning          # optional: rebuilds data/processed/cleaned_sales.csv
streamlit run app.py
```

## Key findings
See [`report/insights_report.md`](report/insights_report.md) for the full write-up. In short:
- Sales and profit are **flat to slightly up**: Jan–Aug 2026 sales are +7.5% vs the same months of 2025.
- **Electronics & Mobiles drives 79%** of sales, so the business depends heavily on one category.
- **About 10% of orders** (₹1.56 Cr) are cancelled or returned and earn no profit.
- **UPI is half of sales**, **Amazon FBA handles 69%**, and **Maharashtra, Karnataka and Delhi** together contribute about 49%.

## Tech stack
Python · Pandas · Streamlit · Plotly

## Author
Abhay Sharma · BE AI & ML, CMR Institute of Technology, Bengaluru
