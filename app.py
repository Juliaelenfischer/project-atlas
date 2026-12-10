import sqlite3
import pandas as pd
import streamlit as st
from datetime import date

st.set_page_config(
    page_title="Atlas Revenue Intelligence",
    page_icon="🏨",
    layout="wide"
)

# Load hotel data
connection = sqlite3.connect("atlas.db")

df = pd.read_sql_query("""
    SELECT * FROM reservations
    WHERE status = 'Completed'
""", connection)

total_rooms = connection.execute(
    "SELECT SUM(inventory) FROM room_types"
).fetchone()[0]

connection.close()

# Convert reservations into individual room nights
df["check_in"] = pd.to_datetime(df["check_in"])
df["check_out"] = pd.to_datetime(df["check_out"])

df["stay_date"] = [
    pd.date_range(start, end, inclusive="left")
    for start, end in zip(df["check_in"], df["check_out"])
]

daily = df.explode("stay_date")

# Dashboard header
st.title("ATLAS | Revenue Intelligence")
st.caption("Lisbon · 4-star hotel · 180 rooms · Synthetic data")

# Date filter
st.sidebar.header("Filters")

period = st.sidebar.date_input(
    "Select date range",
    value=(date(2026, 1, 1), date(2026, 11, 30)),
    min_value=date(2026, 1, 1),
    max_value=date(2026, 11, 30)
)

if len(period) != 2:
    st.stop()

start, end = period

filtered = daily[
    (daily["stay_date"] >= pd.Timestamp(start)) &
    (daily["stay_date"] <= pd.Timestamp(end))
]

# Calculate KPIs
days = (end - start).days + 1
available = total_rooms * days
sold = len(filtered)
revenue = filtered["nightly_rate"].sum()

occupancy = sold / available * 100
adr = revenue / sold if sold else 0
revpar = revenue / available

# Display KPIs
col1, col2, col3, col4 = st.columns(4)

col1.metric("Occupancy", f"{occupancy:.2f}%")
col2.metric("ADR", f"€{adr:,.2f}")
col3.metric("RevPAR", f"€{revpar:,.2f}")
col4.metric("Room Revenue", f"€{revenue:,.2f}")

st.divider()

# Revenue chart
st.subheader("Daily Revenue Performance")

daily_revenue = filtered.groupby(
    "stay_date"
)["nightly_rate"].sum()

st.line_chart(daily_revenue)

# Channel analysis
st.subheader("Revenue by Distribution Channel")

channel_revenue = filtered.groupby(
    "channel"
)["nightly_rate"].sum()

st.bar_chart(channel_revenue)

# Reservations
st.subheader("Reservation Details")

st.dataframe(
    filtered.drop_duplicates(subset="id").drop(
        columns="stay_date"
    ),
    hide_index=True
)

