import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "atlas.db"

connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()

# Create room types table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS room_types (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        inventory INTEGER NOT NULL,
        base_rate REAL NOT NULL
    )
""")

# Insert hotel inventory
cursor.executemany("""
    INSERT OR IGNORE INTO room_types
        (id, name, inventory, base_rate)
    VALUES (?, ?, ?, ?)
""", [
    (1, "Standard", 100, 120),
    (2, "Superior", 50, 150),
    (3, "Deluxe", 20, 190),
    (4, "Suite", 10, 250)
])

# Create reservations table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS reservations (
        id INTEGER PRIMARY KEY,
        room_type_id INTEGER NOT NULL,
        booking_date TEXT NOT NULL,
        check_in TEXT NOT NULL,
        check_out TEXT NOT NULL,
        nightly_rate REAL NOT NULL,
        channel TEXT NOT NULL,
        segment TEXT NOT NULL,
        status TEXT NOT NULL,
        guests INTEGER NOT NULL,

        FOREIGN KEY (room_type_id)
            REFERENCES room_types(id),

        CHECK (check_out > check_in),
        CHECK (nightly_rate >= 0),
        CHECK (guests > 0),
        CHECK (booking_date <= check_in)
    )
""")

connection.commit()
connection.close()

print("Atlas database initialized successfully!")