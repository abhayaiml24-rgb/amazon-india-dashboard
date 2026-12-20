"""Amazon India Dashboard - management view for non-technical readers.

Run:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import kpis
from src.cleaning import RAW_FILE, CLEAN_FILE, clean

NAVY, ORANGE, TEAL, GREY = "#232F3E", "#FF9900", "#146EB4", "#9AA5B1"
STATUS_COLORS = {"Delivered": "#2E9E6B", "Shipped": TEAL,
                 "Returned": ORANGE, "Cancelled": "#D64545"}

st.set_page_config(page_title="Amazon India Dashboard", page_icon="🛒", layout="wide")

st.markdown(f"""
<style>
.block-container {{padding-top: 3.2rem;}}
.kpi {{background:#fff; border:1px solid #E3E8EE; border-left:5px solid {ORANGE};
      border-radius:8px; padding:12px 14px;}}
.kpi .l {{font-size:0.78rem; color:#5B6778; text-transform:uppercase; letter-spacing:.04em;}}
.kpi .v {{font-size:1.25rem; white-space:nowrap; font-weight:700; color:{NAVY};}}
.kpi.red {{border-left-color:#D64545;}}
.banner {{background:{NAVY}; color:#fff; padding:14px 20px; border-radius:8px; margin-bottom:10px;}}
.banner h1 {{font-size:1.9rem !important; margin:0 0 4px 0; padding:0; color:#fff !important;}}
.banner span {{color:{ORANGE}; font-size:0.95rem; display:block;}}
.insight {{background:#FFF7E8; border:1px solid #FFD9A0; border-radius:8px; padding:10px 16px;}}
h3 {{color:{NAVY};}}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data() -> pd.DataFrame:
    if Path(CLEAN_FILE).exists():
        df = pd.read_csv(CLEAN_FILE, parse_dates=["Order_Date", "Month"])
        df["Lost_Order"] = df["Lost_Order"].astype(bool)
        return df
    return clean(pd.read_excel(RAW_FILE))


def kpi_card(label: str, value: str, red: bool = False) -> None:
    cls = "kpi red" if red else "kpi"
    st.markdown(f'<div class="{cls}"><div class="l">{label}</div><div class="v">{value}</div></div>',
                unsafe_allow_html=True)


def style(fig: go.Figure, height: int = 340) -> go.Figure:
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=80, b=10),
                      plot_bgcolor="white", paper_bgcolor="white",
                      font=dict(color=NAVY),
                      title=dict(x=0, xanchor="left", y=0.96, yanchor="top"),
                      legend=dict(orientation="h", yanchor="bottom", y=1.0,
                                  xanchor="left", x=0, title_text=""))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EEF1F5")
    return fig


df_all = load_data()

# ---------------------------------------------------------------- sidebar
st.sidebar.header("Filters")
dmin, dmax = df_all["Order_Date"].min().date(), df_all["Order_Date"].max().date()
date_range = st.sidebar.date_input("Order date", (dmin, dmax), min_value=dmin, max_value=dmax)
if isinstance(date_range, tuple) and len(date_range) == 2:
    d_from, d_to = date_range
else:
    d_from, d_to = dmin, dmax


def multi(label: str, col: str) -> list:
    opts = sorted(df_all[col].unique())
    return st.sidebar.multiselect(label, opts, default=opts)


sel_cat = multi("Category", "Category")
sel_state = multi("State", "Ship_State")
sel_ful = multi("Fulfilment", "Fulfillment")
sel_pay = multi("Payment method", "Payment_Method")
sel_status = multi("Order status", "Order_Status")

df = df_all[
    df_all["Order_Date"].between(pd.Timestamp(d_from), pd.Timestamp(d_to))
    & df_all["Category"].isin(sel_cat)
    & df_all["Ship_State"].isin(sel_state)
    & df_all["Fulfillment"].isin(sel_ful)
    & df_all["Payment_Method"].isin(sel_pay)
    & df_all["Order_Status"].isin(sel_status)
]

st.markdown(
    '<div class="banner"><h1>🛒 Amazon India Dashboard</h1>'
    '<span>Sales, profit, orders, payments, fulfilment and state performance in one place</span></div>',
    unsafe_allow_html=True)

if df.empty:
    st.warning("No orders match the selected filters. Please widen your selection in the sidebar.")
    st.stop()

k = kpis.headline_kpis(df)
s = kpis.status_counts(df)

# ------------------------------------------------- 1) overall performance
st.subheader("1. Overall Sales & Profit Performance")
cols = st.columns(7)
with cols[0]: kpi_card("Total Sales", kpis.inr(k["sales"]))
with cols[1]: kpi_card("Total Profit", kpis.inr(k["profit"]))
with cols[2]: kpi_card("Profit Margin", f'{k["margin"]:.1f}%')
with cols[3]: kpi_card("Total Orders", f'{k["orders"]:,}')
with cols[4]: kpi_card("Units Sold", f'{k["units"]:,}')
with cols[5]: kpi_card("Avg Order Value", kpis.inr(k["aov"]))
with cols[6]: kpi_card("Revenue Lost", kpis.inr(k["revenue_lost"]), red=True)
st.caption("Revenue Lost = value of Cancelled + Returned orders. These orders earn no profit.")

trend = kpis.monthly_trend(df)
fig = go.Figure()
fig.add_bar(x=trend["Month"], y=trend["Sales"], name="Sales", marker_color=NAVY)
fig.add_scatter(x=trend["Month"], y=trend["Profit"], name="Profit", mode="lines+markers",
                line=dict(color=ORANGE, width=3))
fig.update_layout(title="Monthly Sales & Profit (₹)", barmode="overlay")
st.plotly_chart(style(fig, 360), width="stretch")

# --------------------------------------------------- 2) category & product
st.subheader("2. Category & Product Performance")
cat = kpis.by_category(df)
c1, c2, c3 = st.columns(3)
for col, metric, color in [(c1, "Sales", NAVY), (c2, "Profit", ORANGE), (c3, "Units", TEAL)]:
    d = cat.sort_values(metric)
    f = px.bar(d, x=metric, y="Category", orientation="h", title=f"Category-wise {metric if metric != 'Units' else 'Units Sold'}",
               color_discrete_sequence=[color])
    f.update_yaxes(title=None)
    f.update_xaxes(title=None)
    col.plotly_chart(style(f, 300), width="stretch")

top = kpis.top_products(df).sort_values("Sales")
f = px.bar(top, x="Sales", y="Product", orientation="h", color="Category",
           title="Top 10 Products by Sales (₹)",
           color_discrete_sequence=[NAVY, ORANGE, TEAL, "#2E9E6B", GREY])
f.update_yaxes(title=None)
st.plotly_chart(style(f, 400), width="stretch")

# ------------------------------------------------------ 3) order status
st.subheader("3. Order Status & Revenue Loss")
cols = st.columns(6)
with cols[0]: kpi_card("Delivered", f'{s["Delivered"]:,}')
with cols[1]: kpi_card("Shipped", f'{s["Shipped"]:,}')
with cols[2]: kpi_card("Returned", f'{s["Returned"]:,}', red=True)
with cols[3]: kpi_card("Cancelled", f'{s["Cancelled"]:,}', red=True)
with cols[4]: kpi_card("Return Rate", f'{s["return_rate"]:.1f}%', red=True)
with cols[5]: kpi_card("Cancellation Rate", f'{s["cancel_rate"]:.1f}%', red=True)

c1, c2 = st.columns([1, 1.4])
stat = df["Order_Status"].value_counts().reset_index()
stat.columns = ["Status", "Orders"]
f = px.pie(stat, names="Status", values="Orders", hole=0.55, title="Orders by Status",
           color="Status", color_discrete_map=STATUS_COLORS)
c1.plotly_chart(style(f, 340), width="stretch")

loss = kpis.category_losses(df)
f = px.bar(loss, x="Category", y=["Returned", "Cancelled"], barmode="group",
           title="Category-wise Returns & Cancellations (orders)",
           color_discrete_map={"Returned": ORANGE, "Cancelled": "#D64545"})
f.update_xaxes(title=None)
f.update_yaxes(title=None)
c2.plotly_chart(style(f, 340), width="stretch")

# ---------------------------------- 4) payment, fulfilment, geography
st.subheader("4. Payment, Fulfilment & Geographic Performance")


def sales_profit_bars(frame: pd.DataFrame, col: str, title: str, height: int = 320):
    d = frame.sort_values("Sales", ascending=False)
    f = go.Figure()
    f.add_bar(x=d[col], y=d["Sales"], name="Sales", marker_color=NAVY)
    f.add_bar(x=d[col], y=d["Profit"], name="Profit", marker_color=ORANGE)
    f.update_layout(title=title, barmode="group")
    return style(f, height)


pay = kpis.group_summary(df, "Payment_Method")
ful = kpis.group_summary(df, "Fulfillment")
c1, c2 = st.columns(2)
c1.plotly_chart(sales_profit_bars(pay, "Payment_Method", "Sales & Profit by Payment Method (₹)"),
                width="stretch")
c2.plotly_chart(sales_profit_bars(ful, "Fulfillment", "Sales & Profit by Fulfilment Method (₹)"),
                width="stretch")

geo = kpis.group_summary(df, "Ship_State")
st.plotly_chart(sales_profit_bars(geo, "Ship_State", "State-wise Sales & Profit (₹)", 360),
                width="stretch")
g = geo.sort_values("Orders")
f = px.bar(g, x="Orders", y="Ship_State", orientation="h", title="State-wise Orders",
           color_discrete_sequence=[TEAL])
f.update_yaxes(title=None)
st.plotly_chart(style(f, 360), width="stretch")

# --------------------------------------------------------- key insights
st.subheader("Key Insights (update with filters)")
top_cat = cat.sort_values("Sales", ascending=False).iloc[0]
best_margin_cat = cat.assign(M=cat["Profit"] / cat["Sales"]).sort_values("M", ascending=False).iloc[0]
top_state = geo.sort_values("Sales", ascending=False).iloc[0]
top_pay = pay.sort_values("Sales", ascending=False).iloc[0]
top_ful = ful.sort_values("Sales", ascending=False).iloc[0]
worst_loss = (df.groupby("Category")["Lost_Order"].mean().sort_values(ascending=False))
first, last = trend.iloc[0], trend.iloc[-1]
insights = [
    f"**{top_cat['Category']}** is the biggest category: {kpis.inr(top_cat['Sales'])} "
    f"({top_cat['Sales'] / k['sales'] * 100:.0f}% of sales).",
    f"**{best_margin_cat['Category']}** has the best profit margin ({best_margin_cat['M'] * 100:.1f}%).",
    f"**{top_state['Ship_State']}** is the top state: {kpis.inr(top_state['Sales'])} "
    f"({top_state['Sales'] / k['sales'] * 100:.0f}% of sales).",
    f"**{top_pay['Payment_Method']}** is the most used payment method "
    f"({top_pay['Sales'] / k['sales'] * 100:.0f}% of sales); "
    f"**{top_ful['Fulfillment']}** handles {top_ful['Sales'] / k['sales'] * 100:.0f}% of sales.",
    f"**{s['return_rate'] + s['cancel_rate']:.1f}%** of orders are returned or cancelled, "
    f"worth {kpis.inr(k['revenue_lost'])}. Highest loss rate: **{worst_loss.index[0]}** "
    f"({worst_loss.iloc[0] * 100:.1f}% of its orders).",
]
st.markdown('<div class="insight">' + "".join(f"<p>• {i}</p>" for i in insights) + "</div>",
            unsafe_allow_html=True)

with st.expander("View filtered data"):
    st.dataframe(df.drop(columns=["Month", "Lost_Order"]), width="stretch", hide_index=True)
    st.download_button("Download filtered data (CSV)", df.to_csv(index=False).encode(),
                       "filtered_sales.csv", "text/csv")
