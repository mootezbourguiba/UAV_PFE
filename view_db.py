import sqlite3

conn = sqlite3.connect('uav_platform.db')
c = conn.cursor()

# Show all users
c.execute("SELECT id, email, role, is_active FROM users")
users = c.fetchall()
print("USERS TABLE:")
for user in users:
    print(f"  ID: {user[0]}, Email: {user[1]}, Role: {user[2]}, Active: {user[3]}")

# Show all telemetry (first 10 rows)
c.execute("SELECT id, flight_id, time_seconds, current_a, temperature_c FROM telemetry LIMIT 10")
telemetry = c.fetchall()
print("\nTELEMETRY TABLE (first 10 rows):")
for t in telemetry:
    print(f"  {t}")

conn.close()