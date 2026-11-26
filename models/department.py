
from flask import Blueprint, render_template, request, redirect, url_for, flash
from department import department_bp
import sqlite3

department_bp = Blueprint("department", __name__)

DATABASE = "university.db"


# Connect to database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Display all departments
@department_bp.route("/departments")
def departments():
    conn = get_db()
    departments = conn.execute(
        "SELECT * FROM departments ORDER BY id"
    ).fetchall()
    conn.close()

    return render_template(
        "departments.html",
        departments=departments
    )


# Add a department
@department_bp.route("/departments/add", methods=["POST"])
def add_department():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name or not description:
        flash("Please fill in all fields.", "danger")
        return redirect(url_for("department.departments"))

    conn = get_db()
    conn.execute(
        "INSERT INTO departments (name, description) VALUES (?, ?)",
        (name, description)
    )
    conn.commit()
    conn.close()

    flash("Department added successfully!", "success")
    return redirect(url_for("department.departments"))


# Edit a department
@department_bp.route("/departments/edit/<int:id>", methods=["GET", "POST"])
def edit_department(id):
    conn = get_db()

    department = conn.execute(
        "SELECT * FROM departments WHERE id = ?",
        (id,)
    ).fetchone()

    if department is None:
        conn.close()
        flash("Department not found.", "danger")
        return redirect(url_for("department.departments"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()

        if not name or not description:
            flash("Please fill in all fields.", "danger")
            conn.close()
            return redirect(
                url_for("department.edit_department", id=id)
            )

        conn.execute(
            """
            UPDATE departments
            SET name = ?, description = ?
            WHERE id = ?
            """,
            (name, description, id)
        )

        conn.commit()
        conn.close()

        flash("Department updated successfully!", "success")
        return redirect(url_for("department.departments"))

    conn.close()

    return render_template(
        "edit_department.html",
        department=department
    )


# Delete a department
@department_bp.route("/departments/delete/<int:id>", methods=["POST"])
def delete_department(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM departments WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    flash("Department deleted successfully!", "success")
    return redirect(url_for("department.departments"))
