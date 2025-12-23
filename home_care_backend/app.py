from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB_NAME = "home_care.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service TEXT,
            date TEXT,
            time TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return "Home Care Backend Running"

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (data["name"], data["email"], data["password"])
        )
        conn.commit()
        return jsonify({"message": "Registered successfully"})
    except sqlite3.IntegrityError:
        return jsonify({"message": "Email already exists"}), 400

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (data["email"], data["password"])
    ).fetchone()

    if user:
        return jsonify({"message": "Login success"})
    return jsonify({"message": "Invalid credentials"}), 401

@app.route("/book", methods=["POST"])
def book():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT INTO bookings (service, date, time) VALUES (?, ?, ?)",
        (data["service"], data["date"], data["time"])
    )
    conn.commit()
    return jsonify({"message": "Booking successful"})

@app.route("/bookings", methods=["GET"])
def bookings():
    conn = get_db()
    rows = conn.execute("SELECT * FROM bookings").fetchall()
    return jsonify([dict(row) for row in rows])

if __name__ == "__main__":
    app.run(debug=True)
