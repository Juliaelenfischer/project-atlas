import sqlite3
import pandas as pd

# Connect to the database
connection = sqlite3.connect("atlas.db")

# Load completed reservations
df = pd.read_sql_query("""
    SELECT * FROM reservations
    WHERE status = 'Completed'
""", connection)

inventory = pd.read_sql_query("""
    SELECT SUM(inventory) AS total_rooms
    FROM room_types
""", connection)

connection.close()

# Convert dates
df["check_in"] = pd.to_datetime(df["check_in"])
df["check_out"] = pd.to_datetime(df["check_out"])

# Calculate nights and revenue
df["nights"] = (df["check_out"] - df["check_in"]).dt.days
df["revenue"] = df["nights"] * df["nightly_rate"]

# Hotel capacity
total_rooms = int(inventory["total_rooms"].iloc[0])
days = 334
available_nights = total_rooms * days

# Revenue KPIs
sold_nights = df["nights"].sum()
total_revenue = df["revenue"].sum()

occupancy = sold_nights / available_nights * 100
adr = total_revenue / sold_nights
revpar = total_revenue / available_nights

# Display results
print("===== ATLAS HOTEL =====")
print(f"Reservations: {len(df):,}")
print(f"Available room nights: {available_nights:,}")
print(f"Sold room nights: {sold_nights:,}")
print(f"Total room revenue: EUR {total_revenue:,.2f}")
print(f"Occupancy: {occupancy:.2f}%")
print(f"ADR: EUR {adr:.2f}")
print(f"RevPAR: EUR {revpar:.2f}")
