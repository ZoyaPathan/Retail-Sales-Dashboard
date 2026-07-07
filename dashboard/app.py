import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Retail Sales Dashboard",
    layout="wide",
)

# -------------------------------
# Paths
# -------------------------------

BASE = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
        "viz",
    )
)

# -------------------------------
# Load Data
# -------------------------------

@st.cache_data
def load_data():

    daily = pd.read_csv(
        os.path.join(BASE, "daily_sales.csv"),
        parse_dates=["date"],
    )

    monthly = pd.read_csv(
        os.path.join(BASE, "monthly_sales.csv")
    )

    product = pd.read_csv(
        os.path.join(BASE, "product_summary.csv")
    )

    category = pd.read_csv(
        os.path.join(BASE, "category_summary.csv")
    )

    store = pd.read_csv(
        os.path.join(BASE, "store_summary.csv")
    )

    raw = pd.read_csv(
        os.path.join(
            BASE,
            "..",
            "raw",
            "transactions.csv",
        ),
        parse_dates=["transaction_ts"],
    )

    return daily, monthly, product, category, store, raw


daily, monthly, product, category, store, raw = load_data()

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

st.sidebar.image(
    "https://img.icons8.com/color/96/dashboard-layout.png",
    width=80,
)

st.sidebar.title("Retail Analytics")

st.sidebar.markdown("---")

stores = st.sidebar.multiselect(
    "Store",
    sorted(raw["store"].unique()),
    default=sorted(raw["store"].unique()),
)

categories = st.sidebar.multiselect(
    "Category",
    sorted(raw["category"].unique()),
    default=sorted(raw["category"].unique()),
)

products = st.sidebar.multiselect(
    "Product",
    sorted(raw["product_name"].unique()),
    default=sorted(raw["product_name"].unique()),
)

dates = st.sidebar.date_input(
    "Date Range",
    (
        raw["transaction_ts"].min().date(),
        raw["transaction_ts"].max().date(),
    ),
)

filtered = raw[
    (raw["store"].isin(stores))
    & (raw["category"].isin(categories))
    & (raw["product_name"].isin(products))
]

if len(dates) == 2:
    filtered = filtered[
        (
            filtered["transaction_ts"].dt.date >= dates[0]
        )
        &
        (
            filtered["transaction_ts"].dt.date <= dates[1]
        )
    ]

# --------------------------------------------------
# KPIs
# --------------------------------------------------

total_revenue = filtered["total_amount"].sum()

orders = filtered["transaction_id"].nunique()

avg_order = filtered["total_amount"].mean()

units = filtered["quantity"].sum()

st.title("Retail Sales Analytics Dashboard")

st.caption(
    "Mini Data Engineering Project | Python • Pandas • Parquet • Streamlit"
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Revenue", f"₹{total_revenue:,.0f}")
c2.metric("Orders", f"{orders:,}")
c3.metric("Units Sold", f"{units:,}")
c4.metric("Avg Order", f"₹{avg_order:,.0f}")

st.divider()

left, middle, right = st.columns(3)

best_store = (
    filtered.groupby("store")["total_amount"]
    .sum()
    .idxmax()
)

best_category = (
    filtered.groupby("category")["total_amount"]
    .sum()
    .idxmax()
)

best_product = (
    filtered.groupby("product_name")["total_amount"]
    .sum()
    .idxmax()
)

left.info(f"Best Store\n\n{best_store}")
middle.info(f"Best Category\n\n{best_category}")
right.info(f"Best Product\n\n{best_product}")

peak = (
    filtered.groupby(
        filtered["transaction_ts"].dt.date
    )["total_amount"]
    .sum()
)

peak_day = peak.idxmax()
peak_sales = peak.max()

st.success(
    f"📅 Peak Sales Day: {peak_day} (₹{peak_sales:,.0f})"
)

st.divider()

# --------------------------------------------------
# Daily Revenue
# --------------------------------------------------

daily_chart = (
    filtered.groupby(
        filtered["transaction_ts"].dt.date
    )["total_amount"]
    .sum()
    .reset_index()
)

daily_chart.columns = [
    "date",
    "Revenue",
]

fig = px.line(
    daily_chart,
    x="date",
    y="Revenue",
    markers=True,
    title="Daily Revenue Trend",
)

st.plotly_chart(
    fig,
    use_container_width=True,
)

# --------------------------------------------------
# Monthly Revenue
# --------------------------------------------------

monthly_chart = filtered.copy()

monthly_chart["month"] = (
    monthly_chart["transaction_ts"]
    .dt.to_period("M")
    .astype(str)
)

monthly_chart = (
    monthly_chart.groupby("month")
    ["total_amount"]
    .sum()
    .reset_index()
)

monthly_chart.columns = [
    "Month",
    "Revenue",
]

fig2 = px.bar(
    monthly_chart,
    x="Month",
    y="Revenue",
    title="Monthly Revenue",
)

st.plotly_chart(
    fig2,
    use_container_width=True,
)

# --------------------------------------------------
# Charts
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:

    top = (
        filtered.groupby("product_name")
        ["total_amount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig3 = px.bar(
        top,
        x="total_amount",
        y="product_name",
        orientation="h",
        title="Top 10 Products",
    )

    st.plotly_chart(
        fig3,
        use_container_width=True,
    )

with col2:

    store_chart = (
        filtered.groupby("store")
        ["total_amount"]
        .sum()
        .reset_index()
    )

    fig4 = px.bar(
        store_chart,
        x="store",
        y="total_amount",
        title="Store Performance",
    )

    st.plotly_chart(
        fig4,
        use_container_width=True,
    )

# --------------------------------------------------
# Category
# --------------------------------------------------

category_chart = (
    filtered.groupby("category")
    ["total_amount"]
    .sum()
    .reset_index()
)

fig5 = px.pie(
    category_chart,
    names="category",
    values="total_amount",
    title="Revenue by Category",
)

st.plotly_chart(
    fig5,
    use_container_width=True,
)

# --------------------------------------------------
# Table
# --------------------------------------------------

st.subheader("Search Transactions")

search = st.text_input(
    "Search Product / Store / SKU"
)

if search:
    filtered = filtered[
        filtered["product_name"].str.contains(search, case=False)
        |
        filtered["store"].str.contains(search, case=False)
        |
        filtered["sku"].str.contains(search, case=False)
    ]

st.subheader("Filtered Transactions")

st.dataframe(
    filtered.sort_values(
        "transaction_ts",
        ascending=False,
    ),
    use_container_width=True,
)

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="filtered_transactions.csv",
    mime="text/csv",
)

st.success("Dashboard Updated Successfully")

st.markdown("---")

st.markdown(
"""
<center>

### Retail Sales Analytics Dashboard

Developed using

Python • Pandas • Plotly • Streamlit

Data Engineering Mini Project

</center>
""",
unsafe_allow_html=True,
)