
import sqlite3
import os

DB_PATH = "database/robots.db"

os.makedirs("database", exist_ok=True)


def connect_db():
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS robots (
        robot_id TEXT PRIMARY KEY,
        battery REAL,
        temperature REAL,
        speed REAL,
        status TEXT,
        location TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS telemetry (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        robot_id TEXT,
        battery REAL,
        temperature REAL,
        speed REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        robot_id TEXT,
        message TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS event_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def seed_robots():
    conn = connect_db()
    cursor = conn.cursor()

    robots = [
        ("RB-001", 95, 35, 4.5, "Online", "Zone A"),
        ("RB-002", 18, 42, 2.1, "Low Battery", "Zone B"),
        ("RB-003", 0, 0, 0, "Offline", "Zone C"),
        ("RB-004", 78, 32, 3.8, "Online", "Zone A"),
        ("RB-005", 65, 38, 3.2, "Online", "Zone D")
    ]

    cursor.executemany("""
    INSERT OR IGNORE INTO robots
    VALUES (?, ?, ?, ?, ?, ?)
    """, robots)

    conn.commit()
    conn.close()


def get_robots():
    conn = connect_db()
    conn.row_factory = sqlite3.Row

    robots = conn.execute(
        "SELECT * FROM robots"
    ).fetchall()

    conn.close()
    return robots




if __name__ == "__main__":
    create_tables()
    seed_robots()
    print("Database initialized successfully!")
    print("Robot records inserted successfully!")
def get_recent_alerts():
    conn = connect_db()
    conn.row_factory = sqlite3.Row

    alerts = conn.execute("""
        SELECT id, robot_id, message, timestamp
        FROM alerts
        ORDER BY id DESC
        LIMIT 20
    """).fetchall()

    conn.close()
    return alerts
def get_alert_count():
    conn = connect_db()
    count = conn.execute("""
        SELECT COUNT(*) FROM robots
        WHERE battery < 20 AND status != 'Offline'
    """).fetchone()[0]
    conn.close()
    return count
