import os
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine
from src.pipeline import transform

st.set_page_config(page_title="Smart Finance Tracker", page_icon="💷", layout="wide")
st.title("💷 Smart Personal Finance & Bill Tracker")
st.caption("Private spending analytics, bill tracking and anomaly detection")

engine = create_engine(os.environ["DATABASE_URL"])
uploaded = st.sidebar.file_uploader("Import bank CSV", type="csv")
if uploaded:
    preview = transform(pd.read_csv(uploaded))
    st.sidebar.success(f"Validated {len(preview)} rows")
    if st.sidebar.button("Load transactions"):
        preview.to_sql("transactions", engine, if_exists="append", index=False, method="multi")
        st.sidebar.success("Transactions loaded")

df = pd.read_sql("SELECT * FROM transactions ORDER BY transaction_date DESC", engine)
if df.empty:
    st.info("No transactions yet. Run the sample-data loader or import a CSV.")
    st.stop()

income = float(df.loc[df.amount > 0, "amount"].sum())
spend = float(-df.loc[df.amount < 0, "amount"].sum())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Income", f"£{income:,.2f}")
c2.metric("Spending", f"£{spend:,.2f}")
c3.metric("Net cash flow", f"£{income-spend:,.2f}")
c4.metric("Unusual payments", int(df.is_unusual.sum()))

expenses = df[df.amount < 0].copy()
expenses["spend"] = -expenses["amount"]
left, right = st.columns(2)
with left:
    grouped = expenses.groupby("category", as_index=False)["spend"].sum()
    st.plotly_chart(px.pie(grouped, values="spend", names="category", title="Spending by category"), use_container_width=True)
with right:
    monthly = expenses.assign(month=pd.to_datetime(expenses.transaction_date).dt.to_period("M").astype(str)).groupby("month", as_index=False)["spend"].sum()
    st.plotly_chart(px.bar(monthly, x="month", y="spend", title="Monthly spending"), use_container_width=True)

st.subheader("Payment alerts")
st.dataframe(df[df.is_duplicate | df.is_unusual], use_container_width=True, hide_index=True)
st.subheader("Recent transactions")
st.dataframe(df.head(50), use_container_width=True, hide_index=True)

