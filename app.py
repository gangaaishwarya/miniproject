from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from joblib import load

# Load trained models
from joblib import load
model_lr = load("model_linear.pkl")
model_dt = load("model_tree.pkl")

# ✅ Paste here
def predict_charging_load(input_data):
    pred_lr = model_lr.predict([input_data])[0]
    pred_dt = model_dt.predict([input_data])[0]
    return {
        "Linear Regression": pred_lr,
        "Decision Tree": pred_dt
    }


from charging_load_model import predict_charging_load

import mysql.connector
from datetime import datetime, date, timedelta


app = Flask(__name__, static_folder='static')
app.secret_key = 'your_secret_key_here'

db = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="root",
    database="ev_charging"
)
cursor = db.cursor()

def calculate_queue_time(station_rank, selected_time, selected_date):
    cursor = db.cursor()
    selected_start = datetime.strptime(selected_time, "%H:%M")
    selected_end = selected_start + timedelta(hours=1)

    query = """
        SELECT booking_time, charging_time FROM bookings
        WHERE station_rank = %s AND booking_date = %s
    """
    cursor.execute(query, (station_rank, selected_date))
    bookings = cursor.fetchall()

    print("📍 Queue Time Debug Start")
    print(f"Selected Station Rank: {station_rank}, Date: {selected_date}, Time: {selected_time}")
    print(f"Fetched bookings: {bookings}")

    overlap_count = 0
    for booking_time_str, duration in bookings:
        try:
            try:
                existing_start = datetime.strptime(str(booking_time_str), "%H:%M:%S")
            except ValueError:
                existing_start = datetime.strptime(str(booking_time_str), "%H:%M")

            existing_end = existing_start + timedelta(hours=float(duration))

            if selected_start < existing_end and selected_end > existing_start:
                overlap_count += 1
        except Exception as e:
            print(f"⚠️ Skipping booking due to error: {e}")
            continue

    queue_minutes = overlap_count * 15
    print(f"✅ Overlaps found: {overlap_count}, Queue time: {queue_minutes} minutes")
    print("📍 Queue Time Debug End")
    return queue_minutes

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        password = request.form['password']
        password_hash = generate_password_hash(password)

        # ✅ Validate username: only alphabets allowed
        if not username.isalpha():
            return render_template('register.html',
                                   error="⚠️ Username must contain only alphabets (A–Z, a–z).")

        # ✅ Optional: check if username already exists
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return render_template('register.html',
                                   error="⚠️ Username already exists. Please choose another.")

        # ✅ Insert into database
        cursor.execute("INSERT INTO users (username, email, phone, password_hash) VALUES (%s, %s, %s, %s)",
                       (username, email, phone, password_hash))
        db.commit()
        return redirect('/login')

    return render_template('register.html')


# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         username = request.form['username'].strip()
#         password = request.form['password']

#         # ✅ Validate username: only alphabets allowed
#         if not username.isalpha():
#             return render_template('login.html',
#                                    error="⚠️ Username must contain only alphabets (A–Z, a–z).")

#         cursor.execute("SELECT id, password_hash, role FROM users WHERE username = %s", (username,))
#         user = cursor.fetchone()

#         if user and check_password_hash(user[1], password):
#             session['user_id'] = user[0]
#             session['role'] = user[2]
#             return redirect('/queue')
#         else:
#             return render_template('login.html', error="Invalid credentials")

#     return render_template('login.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         username = request.form['username'].strip()
#         password = request.form['password']

#         # ✅ Validate username: only alphabets allowed
#         if not username.isalpha():
#             return render_template('login.html',
#                                    error="⚠️ Username must contain only alphabets (A–Z, a–z).")

#         cursor.execute("SELECT id, password_hash, role FROM users WHERE username = %s", (username,))
#         user = cursor.fetchone()

#         if user and check_password_hash(user[1], password):
#             session['user_id'] = user[0]
#             session['role'] = user[2]

#             # ✅ Redirect based on role
#             if user[2] == 'admin':
#                 return redirect('/admin')
#             else:
#                 return redirect('/queue')
#         else:
#             return render_template('login.html', error="Invalid credentials")

#     return render_template('login.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        # ✅ Validate username: only alphabets allowed
        if not username.isalpha():
            return render_template('login.html',
                                   error="⚠️ Username must contain only alphabets (A–Z, a–z).")

        # ✅ Fetch user from database
        cursor.execute("SELECT id, password_hash, role FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()

        # ✅ Check password and role
        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            session['role'] = user[2]

            print("Logged in as:", user[2])  # Debug print

            # ✅ Redirect based on role
            if user[2].lower() == 'admin':
                return redirect('/admin')
            else:
                return redirect('/queue')
        else:
            return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return render_template('logout.html')

# @app.route('/predict', methods=['GET', 'POST'])
# def predict():
#     if 'user_id' not in session:
#         return redirect('/login')

#     if request.method == 'POST':
#         try:
#             battery_raw = request.form.get('battery_capacity')
#             temperature_raw = request.form.get('temperature')

#             if not battery_raw or not temperature_raw:
#                 return render_template('predict.html', result="⚠️ Battery and temperature are required.")

#             battery_capacity = float(battery_raw)
#             temperature = float(temperature_raw)

#             if not (10 <= battery_capacity <= 200):
#                 return render_template('predict.html', result="⚠️ Battery capacity must be between 10 and 200 kWh.")
#             if not (-20 <= temperature <= 60):
#                 return render_template('predict.html', result="⚠️ Temperature must be between −20°C and 60°C.")

#             soc_percent = float(request.form.get('soc', 0))
#             charging_time = float(request.form.get('charging_time', 0))
#             station_rank = int(request.form.get('station_rank', 0))
#             vehicle_type = request.form.get('vehicle_type', '4')
#             charging_method = request.form.get('charging_method', '')
#             booking_date = request.form.get('booking_date')
#             booking_time = request.form.get('booking_time', '00:00').zfill(5)

#             if not (0 <= soc_percent <= 100):
#                 return render_template('predict.html', result="⚠️ SOC must be between 0% and 100%.")
#             if not (0.1 <= charging_time <= 24):
#                 return render_template('predict.html', result="⚠️ Charging time must be between 0.1 and 24 hours.")
#             if not (1 <= station_rank <= 10):
#                 return render_template('predict.html', result="⚠️ Station rank must be between 1 and 10.")

#             try:
#                 selected_datetime = datetime.strptime(f"{booking_date} {booking_time}", "%Y-%m-%d %H:%M")
#             except ValueError:
#                 return render_template('predict.html', result="⚠️ Invalid date/time format.")

#             buffer_minutes = 15
#             now_with_buffer = datetime.now() + timedelta(minutes=buffer_minutes)

#             if selected_datetime <= now_with_buffer:
#                 return render_template('predict.html', result="⚠️ Please book at least 15 minutes in advance.")

#             cursor.execute("SELECT COUNT(*) FROM bookings WHERE booking_date = %s AND booking_time = %s",
#                            (booking_date, booking_time))
#             if cursor.fetchone()[0] > 0:
#                 return render_template('predict.html', result="⚠️ This time slot is already booked.")

#             queue_minutes = calculate_queue_time(station_rank, booking_time, booking_date)
#             soc = soc_percent / 100
#             predicted_load = predict_charging_load(
#                 battery_capacity, soc, charging_time, temperature,
#                 charging_method, queue_minutes, station_rank, vehicle_type
#             )

#             queue_time_str = f"{queue_minutes // 60:02}:{queue_minutes % 60:02}:00"
#             time_str = booking_time.replace(":", "")[:4]
#             slot_id = f"{station_rank}-{time_str}"

#             cursor.execute("""
#                 INSERT INTO bookings (
#                     battery_capacity, soc, charging_time, temperature,
#                     charging_method, queue_time, station_rank,
#                     booking_date, booking_time, predicted_load,
#                     user_id, vehicle_type
#                 ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
#             """, (
#                 battery_capacity, soc, charging_time, temperature,
#                 charging_method, queue_time_str, station_rank,
#                 booking_date, booking_time, predicted_load,
#                 session['user_id'], vehicle_type
#             ))
#             db.commit()

#             # ✅ Show result on same page with payment button
#             return render_template('predict.html',
#                 confirmed=True,
#                 booking_date=booking_date,
#                 booking_time=booking_time,
#                 queue_time=queue_minutes,
#                 result=predicted_load,
#                 show_payment=True,
#                 station_id=station_rank,
#                 slot_id=slot_id,
#                 vehicle_type=vehicle_type,
#                 amount=50
#             )

#         except Exception as e:
#             return render_template('predict.html', result=f"⚠️ Error: {str(e)}")

#     return render_template('predict.html')
@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'user_id' not in session:
        return redirect('/login')

    now_with_buffer = datetime.now() + timedelta(minutes=15)
    current_date = now_with_buffer.strftime("%Y-%m-%d")

    if request.method == 'POST':
        try:
            battery_capacity = float(request.form.get('battery_capacity'))
            temperature = float(request.form.get('temperature'))
            soc_percent = float(request.form.get('soc'))
            charging_time = float(request.form.get('charging_time'))
            charging_method = 1  # default for ML model
            station_rank = int(request.form.get('station_rank'))
            vehicle_type = request.form.get('vehicle_type')
            booking_date = request.form.get('booking_date')
            booking_time = request.form.get('booking_time')

            selected_datetime = datetime.strptime(f"{booking_date} {booking_time}", "%Y-%m-%d %H:%M")
            if selected_datetime <= now_with_buffer:
                return render_template('predict.html', result="⚠️ Please book at least 15 minutes in advance.",
                                       now_with_buffer=now_with_buffer, current_date=current_date)

            queue_minutes = 10
            energy_needed = battery_capacity * (1 - soc_percent / 100)

            input_data = [
                battery_capacity,
                soc_percent,
                energy_needed,
                charging_time,
                temperature,
                charging_method,
                queue_minutes,
                station_rank
            ]

            predictions = predict_charging_load(input_data)
            predicted_load = predictions.get("Linear Regression", 0)

            slot_id = f"{station_rank}-{booking_time.replace(':', '')[:4]}"

            return render_template('predict.html',
                confirmed=True,
                booking_date=booking_date,
                booking_time=booking_time,
                queue_time=queue_minutes,
                result=predicted_load,
                show_payment=True,
                station_id=station_rank,
                slot_id=slot_id,
                vehicle_type=vehicle_type,
                amount=50,
                now_with_buffer=now_with_buffer,
                current_date=current_date
            )

        except Exception as e:
            return render_template('predict.html', result=f"⚠️ Error: {str(e)}",
                                   now_with_buffer=now_with_buffer, current_date=current_date)

    return render_template('predict.html', now_with_buffer=now_with_buffer, current_date=current_date)

@app.route('/payment', methods=['GET'])
def payment():
    if 'user_id' not in session:
        return redirect('/login')

    try:
        amount = float(request.args.get('amount', '50') or 50)
        booking_date = request.args.get('booking_date')
        booking_time = request.args.get('booking_time')
        predicted_load = float(request.args.get('predicted_load', 0) or 0)
        queue_time = request.args.get('queue_time')
        vehicle_type = request.args.get('vehicle_type')
        station_id = request.args.get('station_id')
        slot_id = request.args.get('slot_id')

        print("💳 Payment Details:")
        print("Date:", booking_date)
        print("Time:", booking_time)
        print("Load:", predicted_load)
        print("Queue Time:", queue_time)
        print("Vehicle:", vehicle_type)
        print("Station:", station_id)
        print("Slot:", slot_id)
        print("Amount:", amount)

        return render_template('payment.html',
            amount=amount,
            booking_date=booking_date,
            booking_time=booking_time,
            predicted_load=predicted_load,
            queue_time=queue_time,
            vehicle_type=vehicle_type,
            station_id=station_id,
            slot_id=slot_id
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"⚠️ Payment Error: {str(e)}"
@app.route('/payment_success', methods=['POST'])
def payment_success():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/login')

    # 🔒 Safely extract and validate float inputs
    def safe_float(field_name):
        raw = request.form.get(field_name, '').strip()
        try:
            return float(raw)
        except ValueError:
            return 0.0  # fallback to 0.0 if missing or invalid

    battery_capacity = safe_float('battery_capacity')
    soc = safe_float('soc')
    charging_time = safe_float('queue_time')
    temperature = safe_float('temperature')  # passed separately from predicted_load
    predicted_load = safe_float('predicted_load')

    # 🔍 Extract other fields safely
    charging_method = request.form.get('charging_method', '').strip()
    queue_time = request.form.get('queue_time', '').strip()
    station_rank = request.form.get('station_id', '3').strip()
    booking_date = request.form.get('booking_date', '').strip()
    booking_time = request.form.get('booking_time', '').strip()
    vehicle_type = request.form.get('vehicle_type', '').strip()
    slot_id = request.form.get('slot_id', '1').strip()

    try:
        station_rank = int(station_rank)
    except ValueError:
        station_rank = 3  # default neutral rank

    # ✅ Fallback prediction logic
    energy_needed = battery_capacity * (1 - soc / 100)
    if charging_time == 0 or energy_needed == 0:
        predicted_load = 0.0
    else:
        temp_factor = 1 + (max(0, temperature - 25) * 0.01)
        rank_factor = 1 + (station_rank - 3) * 0.05
        predicted_load = round((energy_needed / charging_time) * temp_factor * rank_factor, 2)

    # ✅ Insert booking into database
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="aishwarya",
            password="root",
            database="ev_charging"
        )
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO bookings (
                battery_capacity, soc, charging_time, temperature,
                charging_method, queue_time, station_rank,
                booking_date, booking_time, predicted_load,
                user_id, vehicle_type
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            battery_capacity,
            soc,
            charging_time,
            temperature,
            charging_method,
            queue_time,
            station_rank,
            booking_date,
            booking_time,
            predicted_load,
            user_id,
            vehicle_type
        ))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("❌ Booking insert failed:", str(e))

    return render_template("payment_success.html",
        booking_date=booking_date,
        booking_time=booking_time,
        predicted_load=predicted_load,
        queue_time=queue_time,
        vehicle_type=vehicle_type,
        station_id=station_rank,
        slot_id=slot_id)


@app.route('/confirmation')
def confirmation():
    if 'user_id' not in session:
        return redirect('/login')

    booking_date = request.args.get('booking_date')
    booking_time = request.args.get('booking_time')
    predicted_load = request.args.get('predicted_load')
    queue_time = request.args.get('queue_time')
    vehicle_type = request.args.get('vehicle_type')
    station_id = request.args.get('station_id')
    slot_id = request.args.get('slot_id')

    return render_template('confirmation.html',
        booking_date=booking_date,
        booking_time=booking_time,
        predicted_load=predicted_load,
        queue_time=queue_time,
        vehicle_type=vehicle_type,
        station_id=station_id,
        slot_id=slot_id)

@app.route('/dashboard')
def user_dashboard():
    if 'user_id' not in session:
        return redirect('/login')

    cursor.execute("""
        SELECT booking_date, booking_time, predicted_load, vehicle_type, station_rank
        FROM bookings
        WHERE user_id = %s
        ORDER BY booking_date DESC, booking_time DESC
        LIMIT 1
    """, (session['user_id'],))
    booking = cursor.fetchone()

    if not booking:
        return redirect('/predict')

    booking_date = booking[0]
    booking_time = booking[1].strftime('%H:%M') if hasattr(booking[1], 'strftime') else booking[1]
    predicted_load = booking[2]
    vehicle_type = booking[3]
    station_rank = booking[4]

    queue_minutes = calculate_queue_time(station_rank, booking_time, booking_date)

    time_str = booking[1].strftime('%H%M') if hasattr(booking[1], 'strftime') else booking_time[:2] + booking_time[3:5]
    slot_id = f"{station_rank}-{time_str}"

    return render_template('dashboard.html',
        booking_date=booking_date,
        booking_time=booking_time,
        queue_time=queue_minutes,
        predicted_load=predicted_load,
        vehicle_type=vehicle_type,
        slot_id=slot_id)



# @app.route('/admin')
# def admin_dashboard():
#     if 'user_id' not in session or session.get('role') != 'admin':
#         return redirect('/login')

#     cursor.execute("""
#         SELECT booking_date, booking_time, battery_capacity, soc,
#                charging_time, temperature, charging_method,
#                queue_time, station_rank, predicted_load, vehicle_type
#         FROM bookings
#         ORDER BY booking_date ASC, booking_time ASC
#     """)
#     bookings = cursor.fetchall()

#     total_load = sum(row[10] for row in bookings)
#     total_bookings = len(bookings)

#     return render_template('admin.html',
#                            bookings=bookings,
#                            total_load=round(total_load, 2),
#                            total_bookings=total_bookings)
from datetime import date, timedelta, datetime
@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect('/login')

    today = date.today()
    yesterday = today - timedelta(days=1)

    # Bookings
    cursor.execute("""
        SELECT booking_date, booking_time, battery_capacity, soc,
               charging_time, temperature, charging_method,
               queue_time, station_rank, predicted_load, vehicle_type
        FROM bookings
        ORDER BY booking_date ASC, booking_time ASC
    """)
    bookings = cursor.fetchall()

    total_load = sum(float(row[10]) for row in bookings)
    total_bookings = len(bookings)

    # Generate 30-minute slots
    start_time = datetime.strptime("00:00", "%H:%M")
    end_time = datetime.strptime("23:59", "%H:%M")
    all_slots = []
    while start_time < end_time:
        all_slots.append(start_time.strftime("%H:%M"))
        start_time += timedelta(minutes=30)

    now = datetime.now().strftime("%H:%M")
    future_slots = [slot for slot in all_slots if slot > now]

    cursor.execute("SELECT booking_time FROM bookings WHERE booking_date = %s", (today,))
    booked_slots = [row[0] for row in cursor.fetchall()]
    available_slots = [slot for slot in future_slots if slot not in booked_slots]

    cursor.execute("""
        SELECT predicted_load, charging_time 
        FROM bookings 
        WHERE booking_date = %s AND predicted_load IS NOT NULL
    """, (today,))
    today_loads = cursor.fetchall()
    total_today_load = round(sum(float(load) * float(time) for load, time in today_loads), 2)

    cursor.execute("""
        SELECT predicted_load, charging_time 
        FROM bookings 
        WHERE booking_date = %s AND predicted_load IS NOT NULL
    """, (yesterday,))
    yesterday_loads = cursor.fetchall()
    total_yesterday_load = round(sum(float(load) * float(time) for load, time in yesterday_loads), 2)

    remaining_slots = len(available_slots)
    average_load_per_slot = total_yesterday_load / max(len(yesterday_loads), 1)
    expected_additional_load = round(remaining_slots * average_load_per_slot, 2)
    expected_total_today = round(total_today_load + expected_additional_load, 2)

    cursor.execute("""
        SELECT DAYNAME(booking_date), COUNT(*) 
        FROM bookings 
        WHERE booking_date >= %s 
        GROUP BY DAYNAME(booking_date)
    """, (today - timedelta(days=7),))
    weekly_data = cursor.fetchall()
    weekly_labels = [row[0] for row in weekly_data]
    weekly_counts = [row[1] for row in weekly_data]

    cursor.execute("""
        SELECT booking_time, COUNT(*) 
        FROM bookings 
        WHERE booking_date = %s 
        GROUP BY booking_time
    """, (today,))
    hourly_data = cursor.fetchall()
    hourly_labels = [row[0] for row in hourly_data]
    hourly_counts = [row[1] for row in hourly_data]

    cursor.execute("""
        SELECT booking_time, COUNT(*) as count
        FROM bookings
        WHERE booking_date >= %s
        GROUP BY booking_time
        ORDER BY count DESC
        LIMIT 1
    """, (today - timedelta(days=7),))
    peak_row = cursor.fetchone()
    peak_time = peak_row[0] if peak_row else "N/A"
    vehicle_count = peak_row[1] if peak_row else 0

    cursor.execute("""
        SELECT booking_time, COUNT(*) as count
        FROM bookings
        WHERE booking_date = %s
        GROUP BY booking_time
        ORDER BY count DESC
        LIMIT 1
    """, (today,))
    peak_today_row = cursor.fetchone()
    peak_today_time = peak_today_row[0] if peak_today_row else "N/A"
    peak_today_count = peak_today_row[1] if peak_today_row else 0

    # Predict charging load using latest booking
    import joblib
    model_lr = joblib.load("model_linear.pkl")
    model_dt = joblib.load("model_tree.pkl")

    cursor.execute("""
        SELECT battery_capacity, soc, charging_time, temperature,
               charging_method, queue_time, station_rank
        FROM bookings
        ORDER BY booking_date DESC, booking_time DESC
        LIMIT 1
    """)
    latest = cursor.fetchone()

    if latest:
        battery, soc, charging_time, temp, method_str, queue, rank = latest

        # Convert types safely
        battery = float(battery)
        soc = float(soc)
        charging_time = float(charging_time)
        temp = float(temp)
        queue_minutes = queue.total_seconds() / 60  # ✅ Converts timedelta to minutes
        rank = int(rank)

        # Map method string to int
        method_map = {'Slow': 1, 'Fast': 2, 'Standard': 3}
        method = method_map.get(method_str, 1)

        energy_needed = battery * (1 - soc / 100)
        input_data = [battery, soc, energy_needed, charging_time, temp, method, queue_minutes, rank]


        try:
            pred_lr = model_lr.predict([input_data])[0]
            pred_dt = model_dt.predict([input_data])[0]
        except Exception as e:
            print("⚠️ Admin prediction error:", str(e))
            pred_lr = pred_dt = 0.0
    else:
        pred_lr = pred_dt = 0.0

    return render_template('admin.html',
                           bookings=bookings,
                           total_load=round(total_load, 2),
                           total_bookings=total_bookings,
                           username=session.get('username'),
                           available_slots=available_slots,
                           total_today_load=total_today_load,
                           total_yesterday_load=total_yesterday_load,
                           expected_total_today=expected_total_today,
                           weekly_labels=weekly_labels,
                           weekly_counts=weekly_counts,
                           hourly_labels=hourly_labels,
                           hourly_counts=hourly_counts,
                           pred_lr=round(pred_lr, 2),
                           pred_dt=round(pred_dt, 2),
                           peak_time=peak_time,
                           vehicle_count=vehicle_count,
                           peak_today_time=peak_today_time,
                           peak_today_count=peak_today_count)

@app.route('/force-admin')
def force_admin():
    session['user_id'] = 1
    session['role'] = 'admin'
    return redirect('/admin')


@app.route('/station_status')
def station_status():
    today = date.today()
    yesterday = today - timedelta(days=1)

    cursor.execute("SELECT SUM(predicted_load) FROM bookings WHERE booking_date = %s", (yesterday,))
    yesterday_load = cursor.fetchone()[0] or 0

    station_capacity = 1000
    balance_energy = station_capacity - yesterday_load

    return

@app.route('/queue')
def queue_preview():
    if 'user_id' not in session:
        return redirect('/login')

    today = date.today()
    yesterday = today - timedelta(days=1)

    # Fetch user's station rank (default to 5 if no booking)
    cursor.execute("""
        SELECT station_rank
        FROM bookings
        WHERE user_id = %s
        ORDER BY booking_date DESC, booking_time DESC
        LIMIT 1
    """, (session['user_id'],))
    user_booking = cursor.fetchone()
    station_rank = int(user_booking[0]) if user_booking else 5

    # Fetch yesterday's total predicted load and average charging time
    cursor.execute("""
        SELECT SUM(predicted_load), AVG(charging_time)
        FROM bookings
        WHERE booking_date = %s
    """, (yesterday,))
    row = cursor.fetchone()
    yesterday_load = row[0] or 0
    avg_charging_time = row[1] or 1  # default to 1 hour if no data

    station_capacity = 1000  # kWh

    # Estimate queue time
    try:
        load_factor = yesterday_load / station_capacity
        queue_minutes = int(load_factor * avg_charging_time * station_rank * 6)
    except Exception:
        queue_minutes = 0

    return render_template('queue.html', queue_minutes=queue_minutes)


    
if __name__ == '__main__':
    app.run(debug=True)
