from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from datetime import datetime
from config import DB_CONFIG, SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY


# DB connection
def get_db():
    return mysql.connector.connect(**DB_CONFIG)


# Home
@app.route('/')
def index():
    return render_template('index.html')


# USER REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        username = request.form['username']
        password = request.form['password']
        house_no = request.form['house_no']
        location_id = request.form['location_id']

        conn = get_db()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO users(full_name, username, password, house_no, location_id) VALUES (%s,%s,%s,%s,%s)",
                           (full_name, username, password, house_no, location_id))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except:
            flash("Username already exists!", "danger")

        cursor.close()
        conn.close()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM locations")
    locations = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('register.html', locations=locations)


# USER LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user['id']
            session['is_worker'] = 0
            return redirect(url_for('dashboard'))

        flash("Invalid user credentials!", "danger")
        cursor.close()
        conn.close()

    return render_template('login.html')


# WORKER REGISTER
@app.route('/worker_register', methods=['GET', 'POST'])
def worker_register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO workers(full_name, username, password) VALUES (%s,%s,%s)",
                (full_name, username, password)
            )
            conn.commit()
            flash("Worker registered successfully!", "success")
            return redirect(url_for('worker_login'))
        except:
            flash("Worker username already exists!", "danger")

        cursor.close()
        conn.close()

    return render_template('worker_register.html')


# WORKER LOGIN
@app.route('/worker_login', methods=['GET', 'POST'])
def worker_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM workers WHERE username=%s AND password=%s", (username, password))
        worker = cursor.fetchone()

        if worker:
            session['user_id'] = worker['id']
            session['is_worker'] = 1
            return redirect(url_for('dashboard'))

        flash("Invalid worker credentials!", "danger")

        cursor.close()
        conn.close()

    return render_template('worker_login.html')


# DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    if session['is_worker'] == 1:
        cursor.execute("""
        SELECT pr.*, u.full_name, u.house_no, l.name AS location_name 
        FROM pickup_requests pr
        JOIN users u ON pr.user_id=u.id
        JOIN locations l ON u.location_id=l.id
        WHERE pr.status='pending'
        ORDER BY pr.priority DESC
        """)
        pending = cursor.fetchall()

        cursor.execute("""
        SELECT pr.*, u.house_no, l.name AS location_name 
        FROM pickup_requests pr
        JOIN users u ON pr.user_id=u.id
        JOIN locations l ON u.location_id=l.id
        WHERE pr.worker_id=%s AND pr.status='completed'
        """, (session['user_id'],))
        completed = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template('worker_dashboard.html', pending_requests=pending, completed_requests=completed)

    else:
        cursor.execute("SELECT * FROM users WHERE id=%s", (session['user_id'],))
        user = cursor.fetchone()

        cursor.execute("""
        SELECT * FROM pickup_requests WHERE user_id=%s ORDER BY requested_at DESC LIMIT 10
        """, (session['user_id'],))
        requests_data = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template('user_dashboard.html', user=user, requests=requests_data)


# REQUEST PICKUP
@app.route('/request_pickup', methods=['GET', 'POST'])
def request_pickup():
    if 'user_id' not in session or session['is_worker'] == 1:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        priority = request.form['priority']
        preferred_time = request.form['preferred_time']
        instructions = request.form['instructions']

        full_time = f"{datetime.now().strftime('%Y-%m-%d')} {preferred_time}:00"

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO pickup_requests(user_id,priority,instructions,preferred_time) VALUES (%s,%s,%s,%s)",
                       (session['user_id'], priority, instructions, full_time))
        conn.commit()
        cursor.close()
        conn.close()

        flash("Pickup request submitted!", "success")
        return redirect(url_for('dashboard'))

    return render_template('request_pickup.html')


# COMPLETE PICKUP (Worker)
@app.route('/complete/<int:req_id>')
def complete(req_id):
    if 'user_id' not in session or session['is_worker'] == 0:
        return redirect(url_for('dashboard'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE pickup_requests SET status='completed', worker_id=%s, completed_at=NOW() WHERE id=%s",
                   (session['user_id'], req_id))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Request marked as completed!", "success")
    return redirect(url_for('dashboard'))


# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
