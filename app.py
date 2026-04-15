from flask import Flask, render_template, request, redirect, session, flash, jsonify
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# DATABASE
def get_db():
    return sqlite3.connect("database.db")

# CREATE TABLES
def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    cur.execute('''
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        activity TEXT,
        date TEXT,
        participants INTEGER DEFAULT 1,
        notes TEXT,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    conn.commit()
    conn.close()

def create_admin_user():
    conn = get_db()
    cur = conn.cursor()
    
    # Check if admin user already exists
    cur.execute("SELECT * FROM users WHERE username='admin'")
    admin = cur.fetchone()
    
    if not admin:
        # Create admin user with hashed password
        hashed_password = generate_password_hash("admin123")
        cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                   ("admin", hashed_password, "admin"))
        conn.commit()
        print("Admin user created successfully!")
        print("Username: admin")
        print("Password: admin123")
    else:
        print("Admin user already exists!")
    
    conn.close()

init_db()
create_admin_user()

# HOME
@app.route('/')
def home():
    return redirect('/login')

# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return render_template('register.html')

        conn = get_db()
        cur = conn.cursor()
        
        try:
            hashed_password = generate_password_hash(password)
            cur.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)",
                        (username, hashed_password, 'tourist'))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
        except sqlite3.IntegrityError:
            flash('Username already exists!', 'error')
        finally:
            conn.close()

        return redirect('/login')

    return render_template('register.html')

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[3]
            
            flash('Login successful!', 'success')
            
            if user[3] == 'admin':
                return redirect('/admin')
            return redirect('/dashboard')
        else:
            flash('Invalid username or password!', 'error')

    return render_template('login.html')

# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out!', 'info')
    return redirect('/login')

# DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    return render_template('dashboard.html')

# BOOKING HISTORY
@app.route('/history')
def booking_history():
    if 'user_id' not in session:
        return redirect('/login')
    
    conn = get_db()
    cur = conn.cursor()
    
    # Get user's bookings with details
    cur.execute("""
        SELECT b.id, b.activity, b.date, b.participants, b.notes, b.status, b.created_at
        FROM bookings b
        WHERE b.user_id = ?
        ORDER BY b.created_at DESC
    """, (session['user_id'],))
    
    bookings = cur.fetchall()
    conn.close()
    
    return render_template('history.html', bookings=bookings)

# BOOKING
@app.route('/book', methods=['GET', 'POST'])
def book():
    if 'user_id' not in session:
        return redirect('/login')
        
    if request.method == 'POST':
        activity = request.form['activity']
        date = request.form['date']
        participants = request.form.get('participants', 1)
        notes = request.form.get('notes', '')

        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO bookings (user_id,activity,date,participants,notes) VALUES (?,?,?,?,?)",
                    (session['user_id'], activity, date, participants, notes))
        conn.commit()
        conn.close()
        
        flash('Booking successful! We will contact you soon.', 'success')
        return redirect('/dashboard')

    return render_template('book.html')

# ADMIN DASHBOARD
@app.route('/admin')
def admin():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Access denied! Admin privileges required.', 'error')
        return redirect('/login')
        
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT b.id, u.username, b.activity, b.date, b.participants, b.status, b.created_at
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        ORDER BY b.created_at DESC
    """)
    bookings = cur.fetchall()
    conn.close()

    return render_template('admin_dashboard.html', bookings=bookings)

# ADMIN BOOKING HISTORY
@app.route('/admin/bookings')
def admin_bookings():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Access denied! Admin privileges required.', 'error')
        return redirect('/login')
    
    conn = get_db()
    cur = conn.cursor()
    
    # Get all bookings with user details
    cur.execute("""
        SELECT b.id, u.username, b.activity, b.date, b.participants, b.notes, b.status, b.created_at
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        ORDER BY b.created_at DESC
    """)
    bookings = cur.fetchall()
    conn.close()
    
    return render_template('admin_bookings.html', bookings=bookings)

# BOOKING CONFIRMATION & CANCELLATION MANAGEMENT
@app.route('/admin/booking-management')
def admin_booking_management():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Access denied! Admin privileges required.', 'error')
        return redirect('/login')
    
    conn = get_db()
    cur = conn.cursor()
    
    # Get all bookings with user details for management
    cur.execute("""
        SELECT b.id, u.username, b.activity, b.date, b.participants, b.notes, b.status, b.created_at
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        ORDER BY b.created_at DESC
    """)
    bookings = cur.fetchall()
    conn.close()
    
    return render_template('admin_booking_management.html', bookings=bookings)

# CONFIRM BOOKING
@app.route('/admin/confirm/<int:booking_id>', methods=['POST'])
def confirm_booking(booking_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'})
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE bookings SET status='confirmed' WHERE id=?", (booking_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Booking confirmed'})

# CANCEL BOOKING
@app.route('/admin/cancel/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'})
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE bookings SET status='cancelled' WHERE id=?", (booking_id,))
    return jsonify({'success': True, 'message': 'Booking cancelled'})

# ANALYTICS ENDPOINTS
@app.route('/admin/analytics')
def analytics():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'error': 'Access denied'})
    
    conn = get_db()
    cur = conn.cursor()
    
    # Total bookings
    cur.execute("SELECT COUNT(*) FROM bookings")
    total_bookings = cur.fetchone()[0]
    
    # Bookings by status
    cur.execute("SELECT status, COUNT(*) FROM bookings GROUP BY status")
    status_data = dict(cur.fetchall())
    
    # Bookings by activity
    cur.execute("SELECT activity, COUNT(*) FROM bookings GROUP BY activity")
    activity_data = dict(cur.fetchall())
    
    # Monthly bookings (last 6 months)
    cur.execute("""
        SELECT strftime('%Y-%m', created_at) as month, COUNT(*) as count
        FROM bookings 
        WHERE created_at >= date('now', '-6 months')
        GROUP BY month
        ORDER BY month
    """)
    monthly_data = dict(cur.fetchall())
    
    # Recent bookings trend (last 30 days)
    cur.execute("""
        SELECT date(created_at) as day, COUNT(*) as count
        FROM bookings 
        WHERE created_at >= date('now', '-30 days')
        GROUP BY day
        ORDER BY day
    """)
    daily_trend = dict(cur.fetchall())
    
    # User statistics
    cur.execute("SELECT COUNT(*) FROM users")
    total_users = cur.fetchone()[0]
    
    cur.execute("SELECT role, COUNT(*) FROM users GROUP BY role")
    user_roles = dict(cur.fetchall())
    
    # Popular activities
    cur.execute("""
        SELECT activity, COUNT(*) as count
        FROM bookings 
        WHERE status = 'confirmed'
        GROUP BY activity
        ORDER BY count DESC
        LIMIT 5
    """)
    popular_activities = cur.fetchall()
    
    # Additional metrics for enhanced charts
    # Conversion rate (confirmed vs total)
    confirmed_bookings = status_data.get('confirmed', 0)
    conversion_rate = (confirmed_bookings / total_bookings * 100) if total_bookings > 0 else 0
    
    # Growth rate (compare last month with previous month)
    cur.execute("""
        SELECT strftime('%Y-%m', created_at) as month, COUNT(*) as count
        FROM bookings 
        WHERE created_at >= date('now', '-2 months')
        GROUP BY month
        ORDER BY month
    """)
    growth_months = dict(cur.fetchall())
    month_keys = list(growth_months.keys())
    if len(month_keys) >= 2:
        current_month = growth_months[month_keys[-1]]
        previous_month = growth_months[month_keys[-2]]
        growth_rate = ((current_month - previous_month) / previous_month * 100) if previous_month > 0 else 0
    else:
        growth_rate = 0
    
    # Satisfaction rate (mock data - would come from reviews in real app)
    satisfaction_rate = 70  # Mock value
    
    # Utilization rate (mock data - would calculate based on capacity)
    utilization_rate = 3  # Mock value
    
    # Weekly trends for combination charts
    cur.execute("""
        SELECT strftime('%Y-%W', created_at) as week, COUNT(*) as count
        FROM bookings 
        WHERE created_at >= date('now', '-8 weeks')
        GROUP BY week
        ORDER BY week
        LIMIT 8
    """)
    weekly_data = dict(cur.fetchall())
    
    # Activity performance trends
    cur.execute("""
        SELECT activity, strftime('%Y-%m', created_at) as month, COUNT(*) as count
        FROM bookings 
        WHERE created_at >= date('now', '-6 months')
        GROUP BY activity, month
        ORDER BY activity, month
    """)
    activity_trends = cur.fetchall()
    
    conn.close()
    
    return jsonify({
        'total_bookings': total_bookings,
        'status_data': status_data,
        'activity_data': activity_data,
        'monthly_data': monthly_data,
        'daily_trend': daily_trend,
        'total_users': total_users,
        'user_roles': user_roles,
        'popular_activities': popular_activities,
        'conversion_rate': round(conversion_rate, 1),
        'growth_rate': round(growth_rate, 1),
        'satisfaction_rate': satisfaction_rate,
        'utilization_rate': utilization_rate,
        'weekly_data': weekly_data,
        'activity_trends': activity_trends
    })

# AI RECOMMENDATION (Simple Logic)
@app.route('/recommend', methods=['POST'])
def recommend():
    if 'user_id' not in session:
        return redirect('/login')
        
    preference = request.form['preference']

    recommendations = {
        "adventure": "Trek via Salacafe Trail + Overnight Camping (2-day adventure)",
        "relax": "Lake Viewing + Short Trek + Picnic (Perfect for families)",
        "family": "Short Trek and Lake Viewing with Guide (Kid-friendly)",
        "photography": "Golden Hour Photography Session + Lake Viewing (Best lighting: 6-8 AM, 4-6 PM)"
    }
    
    suggestion = recommendations.get(preference, "Full Experience Package - Trek + Camp + Photography")
    
    flash(f'Recommended: {suggestion}', 'info')
    return redirect('/dashboard')

# ADMIN SETTINGS
@app.route('/admin/settings')
def admin_settings():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Access denied! Admin privileges required.', 'error')
        return redirect('/login')
    
    # Get current admin user info
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT username, created_at FROM users WHERE id=?", (session['user_id'],))
    admin_info = cur.fetchone()
    conn.close()
    
    return render_template('admin_settings.html', admin_info=admin_info)

# CHANGE USERNAME
@app.route('/admin/change-username', methods=['POST'])
def change_username():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'})
    
    new_username = request.form.get('new_username', '').strip()
    current_password = request.form.get('current_password', '')
    
    if not new_username or not current_password:
        return jsonify({'success': False, 'message': 'All fields are required'})
    
    if len(new_username) < 3:
        return jsonify({'success': False, 'message': 'Username must be at least 3 characters long'})
    
    # Verify current password
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT password FROM users WHERE id=?", (session['user_id'],))
    user = cur.fetchone()
    
    if not user or not check_password_hash(user[0], current_password):
        conn.close()
        return jsonify({'success': False, 'message': 'Current password is incorrect'})
    
    # Check if username already exists
    cur.execute("SELECT id FROM users WHERE username=? AND id!=?", (new_username, session['user_id']))
    existing_user = cur.fetchone()
    
    if existing_user:
        conn.close()
        return jsonify({'success': False, 'message': 'Username already exists'})
    
    # Update username
    cur.execute("UPDATE users SET username=? WHERE id=?", (new_username, session['user_id']))
    conn.commit()
    conn.close()
    
    # Update session username
    session['username'] = new_username
    
    return jsonify({'success': True, 'message': 'Username updated successfully'})

# CHANGE PASSWORD
@app.route('/admin/change-password', methods=['POST'])
def change_password():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'})
    
    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')
    
    if not current_password or not new_password or not confirm_password:
        return jsonify({'success': False, 'message': 'All fields are required'})
    
    if len(new_password) < 6:
        return jsonify({'success': False, 'message': 'New password must be at least 6 characters long'})
    
    if new_password != confirm_password:
        return jsonify({'success': False, 'message': 'New passwords do not match'})
    
    # Verify current password
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT password FROM users WHERE id=?", (session['user_id'],))
    user = cur.fetchone()
    
    if not user or not check_password_hash(user[0], current_password):
        conn.close()
        return jsonify({'success': False, 'message': 'Current password is incorrect'})
    
    # Update password
    hashed_password = generate_password_hash(new_password)
    cur.execute("UPDATE users SET password=? WHERE id=?", (hashed_password, session['user_id']))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Password updated successfully'})

if __name__ == '__main__':
    app.run(debug=True)