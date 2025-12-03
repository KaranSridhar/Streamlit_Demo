import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(page_title="Power BI Style Dashboard", layout="wide")

# ---- Create Sample Data ----
@st.cache_data
def load_data():
    np.random.seed(42)
    dates = pd.date_range(datetime.today() - timedelta(days=180), periods=180)
    regions = ["North", "South", "East", "West"]
    products = ["Laptop", "Tablet", "Phone", "Monitor", "Keyboard", "Mouse"]

    data = []
    cid = 1000
    for d in dates:
        for r in regions:
            for p in products:
                qty = np.random.randint(1, 6)
                price = np.random.randint(50, 500)
                sales = qty * price
                data.append([d, r, p, qty, sales, cid])
                cid += 1

    df = pd.DataFrame(data, columns=["date", "region", "product", "quantity", "sales", "customer_id"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df

df = load_data()

# ---- Sidebar Filters ----
st.sidebar.header("Filters")
date_range = st.sidebar.date_input("Select Date Range",
                                   value=[df["date"].min(), df["date"].max()])

regions = st.sidebar.multiselect("Select Regions", df["region"].unique(), default=df["region"].unique())
products = st.sidebar.multiselect("Select Products", df["product"].unique(), default=df["product"].unique())

start_date, end_date = date_range
filtered_df = df[
    (df["date"] >= pd.to_datetime(start_date)) &
    (df["date"] <= pd.to_datetime(end_date)) &
    (df["region"].isin(regions)) &
    (df["product"].isin(products))
]

# ---- KPI Cards ----
total_sales = filtered_df["sales"].sum()
total_orders = filtered_df.shape[0]
avg_order_value = filtered_df["sales"].mean()
unique_customers = filtered_df["customer_id"].nunique()

st.title("Power BI Style Dashboard – Streamlit")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"${total_sales:,.0f}")
k2.metric("Total Orders", f"{total_orders:,}")
k3.metric("Avg Order Value", f"${avg_order_value:,.2f}")
k4.metric("Unique Customers", f"{unique_customers:,}")

# ---- Charts ----
col1, col2 = st.columns(2)

with col1:
    st.subheader("Sales Over Time")
    df_time = filtered_df.groupby("date")["sales"].sum().reset_index()
    fig = px.line(df_time, x="date", y="sales", title="Daily Sales Trend")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sales by Product")
    df_prod = filtered_df.groupby("product")["sales"].sum().reset_index()
    fig2 = px.bar(df_prod, x="product", y="sales", title="Product Performance")
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    st.subheader("Sales by Region")
    df_region = filtered_df.groupby("region")["sales"].sum().reset_index()
    fig3 = px.pie(df_region, names="region", values="sales", title="Region Share")
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Top 10 Orders")
    top_orders = filtered_df.nlargest(10, "sales")
    st.dataframe(top_orders)

# ---- Bottom Section ----
st.markdown("---")
st.subheader("Monthly Aggregations")
df_month = filtered_df.groupby("month")[["sales", "quantity"]].sum().reset_index()
st.dataframe(df_month)

