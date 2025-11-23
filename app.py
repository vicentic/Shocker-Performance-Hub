import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = 'shocker_hoops_secret_key' 

# --- LOGIN SETUP ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User Class for Login
class User(UserMixin):
    def __init__(self, id, name, role):
        self.id = id
        self.name = name
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM Users WHERE User_ID = ?', (user_id,)).fetchone()
    conn.close()
    if user:
        return User(id=user['User_ID'], name=user['Name'], role=user['Role'])
    return None

# --- DATABASE HELPER ---
def get_db_connection():
    conn = sqlite3.connect('shocker_hoops.db')
    conn.row_factory = sqlite3.Row 
    return conn

# --- ROUTES ---
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM Users WHERE Email = ?', (email,)).fetchone()
        conn.close()

        if user and password == "password123":
            user_obj = User(id=user['User_ID'], name=user['Name'], role=user['Role'])
            login_user(user_obj)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    players = conn.execute('SELECT * FROM Players').fetchall()
    conn.close()
    return render_template('dashboard.html', players=players)

@app.route('/player/<int:player_id>')
@login_required
def player_view(player_id):
    conn = get_db_connection()

    # Get Player Info
    player = conn.execute('SELECT * FROM Players WHERE Player_ID = ?', (player_id,)).fetchone()

    # Get Logs with Drill and Session info
    logs = conn.execute('''
        SELECT p.Log_ID, d.Name as Drill_Name, d.Measurement, s.Session_Date, p.Result
        FROM Performance_Log p
        JOIN Drills d ON p.Drill_ID = d.Drill_ID
        JOIN Practice_Sessions s ON p.Session_ID = s.Session_ID
        WHERE p.Player_ID = ?
        ORDER BY s.Session_Date
    ''', (player_id,)).fetchall()

    # Prepare Data for Chart (Group results by drill)
    # Sample Struct: { 'Drill Name': { 'dates': [], 'scores': [] } }
    chart_data = {}
    for log in logs:
        drill = log['Drill_Name']
        if drill not in chart_data:
            chart_data[drill] = {'dates': [], 'scores': []}
        chart_data[drill]['dates'].append(log['Session_Date'])
        # Try to convert result to float for charting, otherwise 0
        try:
            score = float(log['Result'])
        except ValueError:
            score = 0
        chart_data[drill]['scores'].append(score)

    conn.close()
    return render_template('player_view.html', player=player, logs=logs, chart_data=chart_data)

@app.route('/add_log', methods=['GET', 'POST'])
@login_required
def add_log():
    conn = get_db_connection()
    if request.method == 'POST':
        player_id = request.form['player_id']
        drill_id = request.form['drill_id']
        session_id = request.form['session_id']
        result = request.form['result']

        conn.execute('INSERT INTO Performance_Log (Player_ID, Drill_ID, Session_ID, Result) VALUES (?, ?, ?, ?)',
                     (player_id, drill_id, session_id, result))
        conn.commit()
        conn.close()
        return redirect(url_for('player_view', player_id=player_id))

    players = conn.execute('SELECT * FROM Players').fetchall()
    drills = conn.execute('SELECT * FROM Drills').fetchall()
    sessions = conn.execute('SELECT * FROM Practice_Sessions ORDER BY Session_Date DESC').fetchall()
    conn.close()
    return render_template('add_log.html', players=players, drills=drills, sessions=sessions)

@app.route('/delete_log/<int:log_id>')
@login_required
def delete_log(log_id):
    conn = get_db_connection()
    log = conn.execute('SELECT Player_ID FROM Performance_Log WHERE Log_ID = ?', (log_id,)).fetchone()
    if log:
        player_id = log['Player_ID']
        conn.execute('DELETE FROM Performance_Log WHERE Log_ID = ?', (log_id,)).commit()
        conn.close()
        return redirect(url_for('player_view', player_id=player_id))

    conn.close()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
