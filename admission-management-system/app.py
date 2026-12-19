"""Admission Management System - Flask + SQLite.

Features: register applicants, search/filter, edit, approve/reject, delete.
"""
import re
import sqlite3
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "admission.db"

COURSES = [
    "B.E. Computer Science",
    "B.E. Data Science",
    "B.E. Electronics",
    "B.E. Mechanical",
    "B.E. Civil",
]
STATUSES = ["Pending", "Approved", "Rejected"]

app = Flask(__name__)
app.secret_key = "change-this-secret-key"  # replace for real deployments


# ---------- Database helpers ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            course TEXT NOT NULL,
            percentage REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            applied_on TEXT NOT NULL DEFAULT (date('now'))
        )
        """
    )
    db.commit()
    db.close()


# ---------- Validation ----------
def validate(form):
    """Return (cleaned_data, errors)."""
    data = {
        "name": form.get("name", "").strip(),
        "email": form.get("email", "").strip().lower(),
        "phone": form.get("phone", "").strip(),
        "course": form.get("course", "").strip(),
        "percentage": form.get("percentage", "").strip(),
    }
    errors = []
    if len(data["name"]) < 2:
        errors.append("Name must have at least 2 characters.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
        errors.append("Enter a valid email address.")
    if not re.fullmatch(r"\d{10}", data["phone"]):
        errors.append("Phone number must be exactly 10 digits.")
    if data["course"] not in COURSES:
        errors.append("Select a valid course.")
    try:
        data["percentage"] = float(data["percentage"])
        if not 0 <= data["percentage"] <= 100:
            raise ValueError
    except ValueError:
        errors.append("Percentage must be a number between 0 and 100.")
    return data, errors


# ---------- Routes ----------
@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()

    query = "SELECT * FROM students WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE ? OR email LIKE ?)"
        params += [f"%{search}%", f"%{search}%"]
    if status in STATUSES:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY id DESC"

    db = get_db()
    students = db.execute(query, params).fetchall()
    counts = {
        row["status"]: row["total"]
        for row in db.execute(
            "SELECT status, COUNT(*) AS total FROM students GROUP BY status"
        )
    }
    return render_template(
        "index.html",
        students=students,
        statuses=STATUSES,
        counts=counts,
        search=search,
        selected_status=status,
    )


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data, errors = validate(request.form)
        if not errors:
            try:
                get_db().execute(
                    "INSERT INTO students (name, email, phone, course, percentage) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (data["name"], data["email"], data["phone"],
                     data["course"], data["percentage"]),
                )
                get_db().commit()
                flash("Application submitted successfully.", "success")
                return redirect(url_for("index"))
            except sqlite3.IntegrityError:
                errors.append("An application with this email already exists.")
        for error in errors:
            flash(error, "error")
        return render_template("form.html", student=data, courses=COURSES, title="New Application")
    return render_template("form.html", student={}, courses=COURSES, title="New Application")


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    db = get_db()
    student = db.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        data, errors = validate(request.form)
        if not errors:
            try:
                db.execute(
                    "UPDATE students SET name=?, email=?, phone=?, course=?, percentage=? WHERE id=?",
                    (data["name"], data["email"], data["phone"],
                     data["course"], data["percentage"], student_id),
                )
                db.commit()
                flash("Application updated.", "success")
                return redirect(url_for("index"))
            except sqlite3.IntegrityError:
                errors.append("Another application already uses this email.")
        for error in errors:
            flash(error, "error")
        return render_template("form.html", student=data, courses=COURSES, title="Edit Application")
    return render_template("form.html", student=dict(student), courses=COURSES, title="Edit Application")


@app.route("/status/<int:student_id>", methods=["POST"])
def update_status(student_id):
    new_status = request.form.get("status")
    if new_status not in STATUSES:
        flash("Invalid status.", "error")
    else:
        db = get_db()
        db.execute("UPDATE students SET status = ? WHERE id = ?", (new_status, student_id))
        db.commit()
        flash(f"Status changed to {new_status}.", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    db = get_db()
    db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    db.commit()
    flash("Application deleted.", "success")
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
