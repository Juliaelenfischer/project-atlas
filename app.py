
import sqlite3
import pandas as pd
import streamlit as st
import subprocess
import sys
from datetime import date
from pathlib import Path


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Atlas Revenue Intelligence",
    page_icon="🏨",
    layout="wide"
)


# ==========================================
# DATABASE
# ==========================================

DB_PATH = Path(__file__).resolve().parent / "atlas.db"


@st.cache_resource
def initialize_database():

    if not DB_PATH.is_file():

        project_dir = DB_PATH.parent

        try:
            subprocess.run(
                [sys.executable, str(project_dir / "init_db.py")],
                cwd=project_dir,
                check=True
            )

            subprocess.run(
                [sys.executable, str(project_dir / "generate_data.py")],
                cwd=project_dir,
                check=True
            )

        except (OSError, subprocess.CalledProcessError):
            DB_PATH.unlink(missing_ok=True)
            raise

    return True


try:
    with st.spinner("Initializing Atlas database..."):
        initialize_database()

except (OSError, subprocess.CalledProcessError):
    st.error("Unable to initialize the Atlas database.")
    st.stop()

connection = sqlite3.connect(DB_PATH)

df = pd.read_sql_query("""
    SELECT * FROM reservations
    WHERE status = 'Completed'
""", connection)

room_types = pd.read_sql_query(
    "SELECT * FROM room_types",
    connection
)

connection.close()

total_rooms = int(room_types["inventory"].sum())

if total_rooms <= 0:
    st.error("No room inventory is configured.")
    st.stop()


# ==========================================
# MERGE DATA
# ==========================================

df = df.merge(
    room_types[["id", "name"]].rename(
        columns={
            "id": "room_type_id",
            "name": "room_type"
        }
    ),
    on="room_type_id",
    how="left"
)


# ==========================================
# PREPARE DATA
# ==========================================

df["check_in"] = pd.to_datetime(df["check_in"])
df["check_out"] = pd.to_datetime(df["check_out"])

df["stay_date"] = [
    pd.date_range(start, end, inclusive="left")
    for start, end in zip(
        df["check_in"],
        df["check_out"]
    )
]

daily = df.explode("stay_date").copy()

daily["stay_date"] = pd.to_datetime(
    daily["stay_date"]
)


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("ATLAS")
st.sidebar.caption("HOSPITALITY INTELLIGENCE")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Revenue Performance",
        "Room Type Analysis",
        "Distribution Channels",
        "Market Segmentation",
        "Budget vs. Actual",
        "Reservations"
    ]
)

st.sidebar.divider()

st.sidebar.header("Filters")

period = st.sidebar.date_input(
    "Select date range",
    value=(date(2026, 1, 1), date(2026, 11, 30)),
    min_value=date(2026, 1, 1),
    max_value=date(2026, 11, 30)
)

st.sidebar.divider()

st.sidebar.caption("The Atlas Hotel | Lisbon")
st.sidebar.caption("Version 0.2")

if len(period) != 2:
    st.info("Select a start and end date.")
    st.stop()

start, end = period

filtered = daily[
    (daily["stay_date"] >= pd.Timestamp(start)) &
    (daily["stay_date"] <= pd.Timestamp(end))
].copy()


# ==========================================
# REVENUE KPIs
# ==========================================

days = (end - start).days + 1

available = total_rooms * days
sold = len(filtered)

revenue = filtered["nightly_rate"].sum()

occupancy = sold / available * 100

adr = revenue / sold if sold else 0

revpar = revenue / available


# ==========================================
# CURRENCY FORMATTING
# ==========================================

def format_currency(value):

    if abs(value) >= 1000000:
        return f"€{value / 1000000:.2f}M"

    elif abs(value) >= 1000:
        return f"€{value / 1000:.2f}K"

    return f"€{value:,.2f}"


# ==========================================
# HEADER
# ==========================================

st.title("ATLAS | Revenue Intelligence")

st.caption(
    f"Lisbon · 4-star hotel · "
    f"{total_rooms} rooms · Synthetic data"
)

grid = st.grid(4, min_column_width=250)

grid.metric(
    "Occupancy",
    f"{occupancy:.2f}%",
    border=True
)

grid.metric(
    "ADR",
    f"€{adr:,.2f}",
    border=True
)

grid.metric(
    "RevPAR",
    f"€{revpar:,.2f}",
    border=True
)

grid.metric(
    "Room Revenue",
    format_currency(revenue),
    help=f"Total revenue: €{revenue:,.2f}",
    border=True
)

st.divider()


# ==========================================
# 1. OVERVIEW
# ==========================================

if page == "Overview":

    st.subheader("Executive Overview")

    daily_revenue = filtered.groupby(
        "stay_date"
    )["nightly_rate"].sum()

    st.line_chart(daily_revenue)

    st.subheader("Hotel Performance Summary")

    grid = st.grid(3, min_column_width=200)

    grid.metric(
        "Total Rooms",
        total_rooms,
        border=True
    )

    grid.metric(
        "Sold Room Nights",
        f"{sold:,}",
        border=True
    )

    grid.metric(
        "Available Room Nights",
        f"{available:,}",
        border=True
    )


# ==========================================
# 2. REVENUE PERFORMANCE
# ==========================================

elif page == "Revenue Performance":

    st.subheader("Daily Revenue Performance")

    daily_revenue = filtered.groupby(
        "stay_date"
    )["nightly_rate"].sum()

    st.line_chart(daily_revenue)

    st.subheader("Monthly Revenue Performance")

    monthly_revenue = filtered.groupby(
        pd.Grouper(
            key="stay_date",
            freq="MS"
        )
    )["nightly_rate"].sum()

    monthly_revenue.index = (
        monthly_revenue.index.strftime("%Y-%m")
    )

    monthly_revenue.index.name = "Month"

    st.bar_chart(monthly_revenue)


# ==========================================
# 3. ROOM TYPE ANALYSIS
# ==========================================

elif page == "Room Type Analysis":

    st.subheader("Room Type Performance")

    summary = filtered.groupby("room_type").agg(
        sold_nights=("nightly_rate", "size"),
        revenue=("nightly_rate", "sum")
    ).reset_index()

    summary = room_types.merge(
        summary,
        left_on="name",
        right_on="room_type",
        how="left"
    )

    summary[["sold_nights", "revenue"]] = (
        summary[["sold_nights", "revenue"]].fillna(0)
    )

    summary["available_nights"] = (
        summary["inventory"] * days
    )

    summary["occupancy"] = (
        summary["sold_nights"] /
        summary["available_nights"] * 100
    )

    summary["adr"] = (
        summary["revenue"] /
        summary["sold_nights"].replace(
            0, float("nan")
        )
    ).fillna(0)

    summary["revpar"] = (
        summary["revenue"] /
        summary["available_nights"]
    )

    st.dataframe(
        summary[[
            "name",
            "inventory",
            "available_nights",
            "sold_nights",
            "occupancy",
            "adr",
            "revpar",
            "revenue"
        ]].round(2),
        hide_index=True
    )

    st.subheader("Occupancy by Room Type")

    st.bar_chart(
        summary.set_index("name")["occupancy"]
    )

    st.subheader("Revenue by Room Type")

    st.bar_chart(
        summary.set_index("name")["revenue"]
    )


# ==========================================
# 4. DISTRIBUTION CHANNELS
# ==========================================

elif page == "Distribution Channels":

    st.subheader("Channel Profitability")

    st.caption(
        "Simulated distribution commissions; "
        "other acquisition costs excluded"
    )

    commissions = {
        "Direct": 0.00,
        "Booking.com": 0.18,
        "Expedia": 0.22,
        "Agency": 0.15
    }

    channels = filtered.groupby("channel").agg(
        sold_nights=("nightly_rate", "size"),
        gross_revenue=("nightly_rate", "sum")
    ).reset_index()

    channels["commission_rate"] = (
        channels["channel"].map(commissions)
    )

    channels["commission_cost"] = (
        channels["gross_revenue"] *
        channels["commission_rate"]
    )

    channels["net_revenue"] = (
        channels["gross_revenue"] -
        channels["commission_cost"]
    )

    channels["net_adr"] = (
        channels["net_revenue"] /
        channels["sold_nights"]
    )

    total_commissions = (
        channels["commission_cost"].sum()
    )

    st.metric(
        "Total Commission Costs",
        f"€{total_commissions:,.2f}",
        border=True
    )

    st.dataframe(
        channels.round(2),
        hide_index=True
    )

    st.subheader("Gross vs Net Revenue")

    st.bar_chart(
        channels.set_index("channel")[
            ["gross_revenue", "net_revenue"]
        ],
        stack=False
    )


# ==========================================
# 5. MARKET SEGMENTATION
# ==========================================

elif page == "Market Segmentation":

    st.subheader("Market Segment Performance")

    segments = filtered.groupby("segment").agg(
        reservations=("id", "nunique"),
        sold_nights=("nightly_rate", "size"),
        revenue=("nightly_rate", "sum")
    ).reset_index()

    segments["adr"] = (
        segments["revenue"] /
        segments["sold_nights"]
    )

    segments["revenue_share"] = (
        segments["revenue"] / revenue * 100
        if revenue > 0 else 0
    )

    st.dataframe(
        segments.round(2),
        hide_index=True
    )

    st.subheader("Revenue by Segment")

    st.bar_chart(
        segments.set_index("segment")["revenue"]
    )

    st.subheader("ADR by Segment")

    st.bar_chart(
        segments.set_index("segment")["adr"]
    )


# ==========================================
# 6. BUDGET VS ACTUAL
# ==========================================

elif page == "Budget vs. Actual":

    st.subheader("Budget Performance")

    st.caption("Simulated monthly budget targets")

    targets = {
        1: (0.65, 120),
        2: (0.65, 125),
        3: (0.70, 130),
        4: (0.75, 135),
        5: (0.80, 145),
        6: (0.85, 165),
        7: (0.90, 180),
        8: (0.95, 185),
        9: (0.85, 170),
        10: (0.75, 140),
        11: (0.65, 120)
    }

    budget = pd.DataFrame({
        "stay_date": pd.date_range(start, end)
    })

    budget["budget"] = [
        total_rooms *
        targets[d.month][0] *
        targets[d.month][1]
        for d in budget["stay_date"]
    ]

    actual = filtered.groupby(
        "stay_date"
    )["nightly_rate"].sum().rename("actual")

    budget = budget.merge(
        actual,
        left_on="stay_date",
        right_index=True,
        how="left"
    )

    budget["actual"] = budget["actual"].fillna(0)

    total_budget = budget["budget"].sum()

    total_actual = budget["actual"].sum()

    variance = total_actual - total_budget

    achievement = (
        total_actual / total_budget * 100
        if total_budget > 0 else 0
    )

    grid = st.grid(4, min_column_width=250)

    grid.metric(
        "Budget",
        format_currency(total_budget),
        help=f"Total budget: €{total_budget:,.2f}",
        border=True
    )

    grid.metric(
        "Actual Revenue",
        format_currency(total_actual),
        help=f"Actual revenue: €{total_actual:,.2f}",
        border=True
    )

    grid.metric(
        "Budget Variance",
        format_currency(variance),
        delta=f"{achievement - 100:.2f}%",
        help=f"Variance: €{variance:,.2f}",
        border=True
    )

    grid.metric(
        "Budget Achievement",
        f"{achievement:.2f}%",
        border=True
    )

    monthly = budget.groupby(
        pd.Grouper(
            key="stay_date",
            freq="MS"
        )
    )[["budget", "actual"]].sum()

    st.subheader("Monthly Budget vs. Actual")

    chart_data = monthly[
        ["budget", "actual"]
    ].copy()

    chart_data.index = (
        chart_data.index.strftime("%Y-%m")
    )

    chart_data.index.name = "Month"

    chart_data = chart_data.rename(
        columns={
            "budget": "Budget",
            "actual": "Actual Revenue"
        }
    )

    st.bar_chart(
        chart_data,
        stack=False
    )

    monthly["variance"] = (
        monthly["actual"] - monthly["budget"]
    )

    monthly["achievement"] = (
        monthly["actual"] /
        monthly["budget"] * 100
    )

    monthly.index = (
        monthly.index.strftime("%Y-%m")
    )

    monthly.index.name = "Month"

    st.subheader("Monthly Budget Report")

    st.dataframe(monthly.round(2))

    # ======================================
    # EXPORT BUDGET REPORT
    # ======================================

    csv_data = monthly.round(2).to_csv(
        sep=";",
        decimal=","
    ).encode("utf-8-sig")

    st.download_button(
        label="Download Budget Report",
        data=csv_data,
        file_name="atlas_budget_report.csv",
        mime="text/csv"
    )


# ==========================================
# 7. RESERVATIONS
# ==========================================

elif page == "Reservations":

    st.subheader("Reservation Details")

    st.dataframe(
        filtered.drop_duplicates(
            subset="id"
        ).drop(
            columns="stay_date"
        ),
        hide_index=True
    )


# ==========================================
# END OF APPLICATION
# ==========================================
