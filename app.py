import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Superstore Dashboard", layout="wide")
st.markdown("<h1 style='text-align: center;'>📊 Superstore Business Dashboard</h1>", unsafe_allow_html=True)


@st.cache_data
def load_data():
    return pd.read_excel("global_superstore_2016.xlsx", sheet_name="Orders", parse_dates=["Order Date"])


def money(value):
    sign = "-" if value < 0 else ""
    value = abs(value)
    if value >= 1_000_000:
        return f"{sign}${value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{sign}${value / 1_000:.1f}K"
    return f"{sign}${value:,.0f}"


df = load_data()

st.sidebar.header("🔎 Filter Data")
filtered_df = df
for column in ["Region", "Category", "Sub-Category"]:
    options = sorted(df[column].unique())
    selected = st.sidebar.multiselect(f"Select {column}", options, default=options)
    filtered_df = filtered_df[filtered_df[column].isin(selected)]

if filtered_df.empty:
    st.warning("No data for these filters. Select at least one option in each filter.")
    st.stop()

st.markdown("## 📊 Key Performance Indicators")
col1, col2, col3 = st.columns(3)
col1.metric("💰 Total Sales", money(filtered_df["Sales"].sum()))
col2.metric("📈 Total Profit", money(filtered_df["Profit"].sum()))
col3.metric("📦 Total Orders", f"{filtered_df['Order ID'].nunique():,}")

st.markdown("## 📊 Data Visualizations")
col4, col5 = st.columns(2)

sales_by_category = filtered_df.groupby("Category", as_index=False)["Sales"].sum()
col4.plotly_chart(
    px.bar(sales_by_category, x="Category", y="Sales", color="Category", title="Sales by Category"),
    use_container_width=True,
)

profit_by_region = filtered_df.groupby("Region", as_index=False)["Profit"].sum()
col5.plotly_chart(
    px.bar(profit_by_region, x="Region", y="Profit", color="Region", title="Profit by Region"),
    use_container_width=True,
)

monthly = (
    filtered_df.groupby(filtered_df["Order Date"].dt.to_period("M"))["Sales"]
    .sum()
    .reset_index()
)
monthly["Order Date"] = monthly["Order Date"].dt.to_timestamp()
st.plotly_chart(
    px.line(monthly, x="Order Date", y="Sales", title="Monthly Sales Trend", markers=True),
    use_container_width=True,
)

discounts = filtered_df.assign(
    Band=pd.cut(
        filtered_df["Discount"],
        bins=[-0.001, 0, 0.1, 0.2, 0.3, 0.5, 1],
        labels=["0%", "1-10%", "11-20%", "21-30%", "31-50%", "Over 50%"],
    )
)
profit_by_discount = discounts.groupby("Band", observed=True, as_index=False)["Profit"].mean()
st.plotly_chart(
    px.bar(profit_by_discount, x="Band", y="Profit", title="Average Profit per Order Line by Discount",
           labels={"Band": "Discount", "Profit": "Average Profit"}),
    use_container_width=True,
)

st.markdown("## 🏆 Top 5 Customers by Sales")
top_customers = (
    filtered_df.groupby("Customer Name")["Sales"]
    .sum()
    .nlargest(5)
    .reset_index()
)
st.dataframe(top_customers, use_container_width=True, hide_index=True)
