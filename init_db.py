import sqlite3

connection = sqlite3.connect("atlas.db")

print("Atlas database created successfully!")

connection.close()

import sqlite3

connection = sqlite3.connect("atlas.db")
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS room_types (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        inventory INTEGER NOT NULL,
        base_rate REAL NOT NULL
    )
""")

connection.commit()
connection.close()

print("Room types table created successfully!")
