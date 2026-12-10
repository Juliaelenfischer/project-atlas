import sqlite3
import random
from datetime import date, timedelta

random.seed(42)

connection = sqlite3.connect("atlas.db")
connection.execute("PRAGMA foreign_keys = ON")
cursor = connection.cursor()

# Avoid generating duplicate data
cursor.execute("SELECT COUNT(*) FROM reservations")

if cursor.fetchone()[0] > 0:
    connection.close()
    print("Reservations already exist.")
    raise SystemExit

# Hotel inventory
cursor.execute("""
    SELECT id, inventory, base_rate
    FROM room_types
""")

room_types = cursor.fetchall()

start_date = date(2026, 1, 1)
end_date = date(2026, 12, 1)

channels = ["Direct", "Booking.com", "Expedia", "Agency"]
segments = ["Leisure", "Corporate", "Group"]

reservations = []

# Generate reservations
for room_type_id, inventory, base_rate in room_types:

    for room in range(inventory):

        current_date = start_date

        while current_date < end_date:

            high_season = current_date.month in [6, 7, 8, 9]
            booking_probability = 0.85 if high_season else 0.45

            if random.random() < booking_probability:

                nights = random.randint(1, 5)

                check_out = min(
                    current_date + timedelta(days=nights),
                    end_date
                )

                booking_date = current_date - timedelta(
                    days=random.randint(1, 90)
                )

                season_factor = 1.25 if high_season else 0.85

                nightly_rate = round(
                    base_rate * season_factor
                    * random.uniform(0.85, 1.15), 2
                )

                reservations.append((
                    room_type_id,
                    booking_date.isoformat(),
                    current_date.isoformat(),
                    check_out.isoformat(),
                    nightly_rate,
                    random.choices(
                        channels,
                        weights=[35, 40, 15, 10]
                    )[0],
                    random.choices(
                        segments,
                        weights=[70, 20, 10]
                    )[0],
                    "Completed",
                    random.randint(1, 2)
                ))

                current_date = check_out

            else:
                current_date += timedelta(days=1)

cursor.executemany("""
    INSERT INTO reservations (
        room_type_id,
        booking_date,
        check_in,
        check_out,
        nightly_rate,
        channel,
        segment,
        status,
        guests
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", reservations)

connection.commit()
connection.close()

print(f"{len(reservations)} reservations generated!")

