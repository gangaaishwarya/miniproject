import mysql.connector
import matplotlib.pyplot as plt
from datetime import date, timedelta, datetime

# Connect to your database
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="ev_charging"
)
cursor = db.cursor()

today = date.today()

# 🔹 Weekly Booking Trends
cursor.execute("""
    SELECT DAYNAME(booking_date), COUNT(*) 
    FROM bookings 
    WHERE booking_date >= %s 
    GROUP BY DAYNAME(booking_date)
""", (today - timedelta(days=7),))
weekly_data = cursor.fetchall()
days = [row[0] for row in weekly_data]
counts = [row[1] for row in weekly_data]

plt.figure(figsize=(8, 4))
plt.bar(days, counts, color='skyblue')
plt.title("Weekly Booking Trends")
plt.xlabel("Day")
plt.ylabel("Bookings")
plt.tight_layout()
plt.savefig("static/images/weekly_chart.png")
plt.close()

# 🔹 Hourly Usage Pattern (Robust)
cursor.execute("""
    SELECT booking_time 
    FROM bookings 
    WHERE booking_date = %s
""", (today,))
rows = cursor.fetchall()

hourly_counts = {}
for row in rows:
    try:
        time_str = str(row[0])  # e.g., '16:30:00'
        hour = datetime.strptime(time_str, "%H:%M:%S").hour
        hourly_counts[hour] = hourly_counts.get(hour, 0) + 1
    except Exception as e:
        print(f"⚠️ Error parsing time: {row[0]} → {e}")

if hourly_counts:
    hours = sorted(hourly_counts.keys())
    counts = [hourly_counts[h] for h in hours]

    plt.figure(figsize=(10, 4))
    plt.bar(hours, counts, color='green')
    plt.title("Hourly Booking Count")
    plt.xlabel("Hour of Day")
    plt.ylabel("Number of Bookings")
    plt.xticks(hours)
    plt.tight_layout()
    plt.savefig("static/images/hourly_chart.png")
    plt.close()
    print("✅ Hourly chart saved.")
else:
    print("⚠️ No hourly data to plot. Chart not generated.")
