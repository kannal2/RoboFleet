

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from database import (
    create_tables,
    seed_robots,
    get_robots,
    get_alert_count,
    get_recent_alerts
)
import sqlite3
import os

app = Flask(__name__)

# Development secret key. Change this before deployment.
app.secret_key = os.environ.get(
    "ROBOFLEET_SECRET_KEY",
    "change-this-development-secret-key"
)

# Demo administrator account
ADMIN_USERNAME = "kannal_2"
ADMIN_PASSWORD_HASH = generate_password_hash("Robofleet")


create_tables()
seed_robots()


@app.route("/")
def home():
    if "admin" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if (
            username == ADMIN_USERNAME
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        ):
            session.clear()
            session["admin"] = username
            return redirect(url_for("dashboard"))

        error = "Invalid username or password!"

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect(url_for("login"))

    robots = get_robots()

    total = len(robots)
    online = sum(1 for r in robots if r["status"] == "Online")
    offline = sum(1 for r in robots if r["status"] == "Offline")
    alerts = get_alert_count()


    return render_template(
        "dashboard.html",
        robots=robots,
        total=total,
        online=online,
        offline=offline,
        alerts=alerts,
   
    )



@app.route("/api/telemetry")
def telemetry_api():

    if "admin" not in session:
        return {"error": "Unauthorized"}, 401

    conn = sqlite3.connect("database/robots.db")
    conn.row_factory = sqlite3.Row

    readings = conn.execute("""
        SELECT robot_id, battery, temperature, speed, timestamp
        FROM telemetry
        ORDER BY id DESC
        LIMIT 30
    """).fetchall()

    conn.close()

    return [dict(row) for row in reversed(readings)]


if __name__ == "__main__":
    app.run(debug=True)
