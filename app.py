
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from functools import wraps
from datetime import datetime

app = Flask(__name__)

# Secret key for sessions
app.secret_key = "change-this-secret-key"

DATABASE = "university.db"

# Admin credentials for initial testing
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Insert sample departments only if the table is empty
    count = cursor.execute(
        "SELECT COUNT(*) FROM departments"
    ).fetchone()[0]

    if count == 0:
        departments = [
            ("Computer Science", "Software Engineering, AI and Computer Science."),
            ("Mathematics", "Applied and Fundamental Mathematics."),
            ("Electronics", "Electronics and Embedded Systems."),
            ("Chemistry", "Chemical Sciences and Research.")
        ]

        cursor.executemany(
            "INSERT INTO departments (name, description) VALUES (?, ?)",
            departments
        )

    conn.commit()
    conn.close()


# ---------------- ADMIN AUTHENTICATION ----------------

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    conn = get_db()

    announcements = conn.execute("""
        SELECT * FROM announcements
        ORDER BY id DESC
        LIMIT 3
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        announcements=announcements
    )


# ---------------- DEPARTMENTS ----------------

@app.route("/departments")
def departments():
    conn = get_db()

    departments = conn.execute(
        "SELECT * FROM departments"
    ).fetchall()

    conn.close()

    return render_template(
        "departments.html",
        departments=departments
    )


# ---------------- ANNOUNCEMENTS ----------------

@app.route("/announcements")
def announcements():
    conn = get_db()

    announcements = conn.execute("""
        SELECT * FROM announcements
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "announcements.html",
        announcements=announcements
    )


# ---------------- ADMIN LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin"] = True
            flash("Welcome, Administrator!", "success")
            return redirect(url_for("admin"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin")
@login_required
def admin():

    conn = get_db()

    announcements = conn.execute("""
        SELECT * FROM announcements
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        announcements=announcements
    )


# ---------------- ADD ANNOUNCEMENT ----------------

@app.route("/add_announcement", methods=["POST"])
@login_required
def add_announcement():

    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()

    if not title or not content:
        flash("All fields are required.", "danger")
        return redirect(url_for("admin"))

    conn = get_db()

    conn.execute("""
        INSERT INTO announcements (title, content, created_at)
        VALUES (?, ?, ?)
    """, (
        title,
        content,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    flash("Announcement added successfully!", "success")

    return redirect(url_for("admin"))


# ---------------- EDIT ANNOUNCEMENT ----------------

@app.route("/edit_announcement/<int:id>", methods=["GET", "POST"])
@login_required
def edit_announcement(id):

    conn = get_db()

    announcement = conn.execute(
        "SELECT * FROM announcements WHERE id = ?",
        (id,)
    ).fetchone()

    if announcement is None:
        conn.close()
        flash("Announcement not found.", "danger")
        return redirect(url_for("admin"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not content:
            flash("All fields are required.", "danger")
            conn.close()
            return redirect(url_for("edit_announcement", id=id))

        conn.execute("""
            UPDATE announcements
            SET title = ?, content = ?
            WHERE id = ?
        """, (title, content, id))

        conn.commit()
        conn.close()

        flash("Announcement updated successfully!", "success")

        return redirect(url_for("admin"))

    conn.close()

    return render_template(
        "edit_announcement.html",
        announcement=announcement
    )


# ---------------- DELETE ANNOUNCEMENT ----------------

@app.route("/delete_announcement/<int:id>", methods=["POST"])
@login_required
def delete_announcement(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM announcements WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    flash("Announcement deleted successfully!", "success")

    return redirect(url_for("admin"))


# ---------------- LOGOUT ----------------

@app.route("/logout")
@login_required
def logout():

    session.clear()

    flash("You have logged out.", "info")

    return redirect(url_for("home"))


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
