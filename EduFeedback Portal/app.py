from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector

app = Flask(__name__)
app.secret_key = "your_secret_key"   # session ku required

# MySQL connection
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",        # XAMPP default
        password="",        # default empty
        database="feedback_db"
    )
    return conn

# Home
@app.route('/')
def home():
    return render_template('index.html')

# Register
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username,password,role) VALUES (%s,%s,%s)",
                       (username,password,role))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect('/login')
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s",(username,password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        if user:
            session['username'] = user[1]
            session['role'] = user[3]
            return redirect('/')
        else:
            return "Invalid credentials"
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# Student Feedback Form
@app.route('/feedback', methods=['GET','POST'])
def feedback():
    if 'role' in session and session['role'] == 'student':
        if request.method == 'POST':
            name = session['username']
            email = request.form['email']
            message = request.form['message']
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO feedback (name,email,message) VALUES (%s,%s,%s)",
                           (name,email,message))
            conn.commit()
            cursor.close()
            conn.close()
            return redirect('/')
        return render_template('feedback.html')
    return "Access Denied"

# Staff View Feedbacks
@app.route('/view')
def view():
    if 'role' in session and session['role'] == 'staff':
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM feedback")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('view.html', feedbacks=data)
    return "Access Denied"

if __name__ == '__main__':
    app.run(debug=True)
