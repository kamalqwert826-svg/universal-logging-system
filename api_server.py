from flask import Flask, request, jsonify, render_template_string
from datetime import datetime
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

# MySQL configuration
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Kamalcricket@11",  # change this
    "database": "logging_system"   # change or create this DB
}

# HTML template as a Python string
logs_ui_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Logs Dashboard</title>
    <style>
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid black; padding: 8px; text-align: left; }
        th { background-color: #ddd; }
        body { font-family: Arial, sans-serif; margin: 20px; }
        h1 { margin-bottom: 20px; }
    </style>
</head>
<body>
    <h1>API Logs</h1>
    <table>
        <tr>
            <th>Timestamp</th>
            <th>Level</th>
            <th>Module</th>
            <th>Server</th>
            <th>Message</th>
        </tr>
        {% for log in logs %}
        <tr>
            <td>{{ log.timestamp }}</td>
            <td>{{ log.level }}</td>
            <td>{{ log.module }}</td>
            <td>{{ log.server }}</td>
            <td>{{ log.message }}</td>
        </tr>
        {% endfor %}
        {% if logs|length == 0 %}
        <tr><td colspan="5" style="text-align:center;">No logs received yet.</td></tr>
        {% endif %}
    </table>
</body>
</html>
"""

# ------------------ Database Utility Functions ------------------

def get_db_connection():
    """Create a MySQL connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def create_logs_table():
    """Create logs table if it doesn't exist"""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                timestamp VARCHAR(50),
                level VARCHAR(20),
                module VARCHAR(50),
                server VARCHAR(50),
                message TEXT
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()

def insert_log_to_db(log_data):
    """Insert a single log entry into MySQL"""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO logs (timestamp, level, module, server, message)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            log_data.get("timestamp", ""),
            log_data.get("level", ""),
            log_data.get("module", ""),
            log_data.get("server", ""),
            log_data.get("message", "")
        ))
        conn.commit()
        cursor.close()
        conn.close()

def fetch_logs_from_db():
    """Fetch all logs from MySQL"""
    conn = get_db_connection()
    logs = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT timestamp, level, module, server, message FROM logs ORDER BY id DESC")
        logs = cursor.fetchall()
        cursor.close()
        conn.close()
    return logs

# ------------------ Flask Routes ------------------

@app.route("/logs", methods=["POST"])
def receive_log():
    try:
        log_data = request.get_json()
        if not log_data:
            return jsonify({"status": "error", "message": "No JSON received"}), 400

        # Insert into MySQL
        insert_log_to_db(log_data)

        # Also print to console
        print(f"[{log_data.get('timestamp')}] {log_data.get('level')} - "
              f"{log_data.get('module')} - {log_data.get('server')} - {log_data.get('message')}")

        return jsonify({"status": "success"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/ui")
def logs_ui():
    # Fetch logs from MySQL for UI
    logs = fetch_logs_from_db()
    return render_template_string(logs_ui_html, logs=logs)

#main

if __name__ == "__main__":
    create_logs_table()  # Ensure table exists
    print("API Server running on http://127.0.0.1:8000")
    app.run(host="127.0.0.1", port=8000, debug=True)
