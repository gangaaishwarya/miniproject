import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        port=3307,  # ✅ Use 3307 as per your XAMPP setup
        user="root",
        password="",
        database="ev_charging"
    )
    print("✅ Connected successfully to MySQL!")
except mysql.connector.Error as err:
    print("❌ Connection failed:", err)
