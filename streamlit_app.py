
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Lulu UAE Sales Dashboard", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("lulu_uae_synthetic_sales.csv", parse_dates=["transaction_datetime"])  # Ensure CSV is in repo root
    df["date"] = df["transaction_datetime"].dt.date
    df["month"] = df["transaction_datetime"].dt.to_period("M").astype(str)
    return df


df = load_data()

st.title("Lulu UAE Sales Dashboard")

# Sidebar filters
with st.sidebar:
    st.header("Filters")
    date_min, date_max = df["transaction_datetime"].min(), df["transaction_datetime"].max()
    date_range = st.date_input("Date range", (date_min.date(), date_max.date()))

    emirate = st.multiselect("Emirate", sorted(df["emirate"].unique()), default=sorted(df["emirate"].unique()))
    store = st.multiselect("Store", sorted(df["store"].unique()), default=sorted(df["store"].unique()))
    gender = st.multiselect("Gender", sorted(df["gender"].unique()), default=sorted(df["gender"].unique()))
    age_group = st.multiselect("Age group", list(df["age_group"].unique()), default=list(df["age_group"].unique()))
    marital = st.multiselect("Marital status", list(df["marital_status"].unique()), default=list(df["marital_status"].unique()))
    tier = st.multiselect("Loyalty tier", list(df["loyalty_tier"].unique()), default=list(df["loyalty_tier"].unique()))
    nationality = st.multiselect("Nationality", list(df["nationality"].unique()), default=list(df["nationality"].unique()))
    channel = st.multiselect("Channel", list(df["channel"].unique()), default=list(df["channel"].unique()))
    payment = st.multiselect("Payment method", list(df["payment_method"].unique()), default=list(df["payment_method"].unique()))

# Apply filters
mask = (
    (df["transaction_datetime"].dt.date >= date_range[0]) &
    (df["transaction_datetime"].dt.date <= date_range[1]) &
    (df["emirate"].isin(emirate)) &
    (df["store"].isin(store)) &
    (df["gender"].isin(gender)) &
    (df["age_group"].isin(age_group)) &
    (df["marital_status"].isin(marital)) &
    (df["loyalty_tier"].isin(tier)) &
    (df["nationality"].isin(nationality)) &
    (df["channel"].isin(channel)) &
    (df["payment_method"].isin(payment))
)

df_f = df.loc[mask].copy()

# KPIs
total_sales = df_f["net_amount"].sum()
transactions = df_f.shape[0]
unique_customers_est = int(np.ceil(transactions * 0.85))  # proxy
avg_basket = df_f["net_amount"].mean() if transactions else 0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("Total Sales (AED)", f"{total_sales:,.0f}")
with kpi2:
    st.metric("Transactions", f"{transactions:,}")
with kpi3:
    st.metric("Est. Unique Customers", f"{unique_customers_est:,}")
with kpi4:
    st.metric("Avg Basket (AED)", f"{avg_basket:,.2f}")

# Charts
c1, c2 = st.columns(2)
with c1:
    st.subheader("Sales by Emirate")
    by_emirate = df_f.groupby("emirate")["net_amount"].sum().sort_values(ascending=False).reset_index()
    st.bar_chart(by_emirate.set_index("emirate"))

with c2:
    st.subheader("Sales by Category")
    by_cat = df_f.groupby("product_category")["net_amount"].sum().sort_values(ascending=False).reset_index()
    st.bar_chart(by_cat.set_index("product_category"))

c3, c4 = st.columns(2)
with c3:
    st.subheader("Sales by Gender & Age")
    pivot = df_f.pivot_table(index="age_group", columns="gender", values="net_amount", aggfunc="sum", fill_value=0)
    st.dataframe(pivot.style.format("{:.0f}"))

with c4:
    st.subheader("Monthly Sales Trend")
    by_month = df_f.groupby("month")["net_amount"].sum().reset_index().sort_values("month")
    st.line_chart(by_month.set_index("month"))

# Detail table
st.subheader("Filtered Transactions")
show_cols = [
    "transaction_datetime","receipt_id","emirate","store","channel","payment_method",
    "product_category","quantity","unit_price","gross_amount","discount_amount","net_amount",
    "gender","age_group","marital_status","loyalty_tier","nationality"
]
st.dataframe(df_f[show_cols].sort_values("transaction_datetime", ascending=False), use_container_width=True)

# Download
st.download_button(
    label="Download filtered CSV",
    data=df_f.to_csv(index=False).encode('utf-8'),
    file_name="lulu_uae_filtered_sales.csv",
    mime="text/csv"
)
