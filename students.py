"""Student profile management (FR03)."""
import sqlite3

import auth

EDITABLE_FIELDS = {"full_name", "email", "programme", "year"}


def add_student(connection, student_number, full_name, email, programme, year, username, password):
    """Create a student login and a student profile together. Return the new student id."""
    if not student_number.strip() or not full_name.strip():
        raise ValueError("Student number and full name are required")
    if email and "@" not in email:
        raise ValueError("The email address is not valid")
    if not 1 <= int(year) <= 6:
        raise ValueError("Year must be between 1 and 6")
    try:
        user_id = auth.create_user(connection, username, password, "student", commit=False)
        cursor = connection.execute(
            "INSERT INTO students (student_number, user_id, full_name, email, programme, year) VALUES (?, ?, ?, ?, ?, ?)",
            (student_number.strip(), user_id, full_name.strip(), email, programme, int(year)),
        )
        connection.commit()
    except sqlite3.IntegrityError as error:
        connection.rollback()
        raise ValueError("That student number or username already exists") from error
    except ValueError:
        connection.rollback()
        raise
    return cursor.lastrowid


def list_students(connection):
    """Return all students ordered by student number."""
    return connection.execute("SELECT * FROM students ORDER BY student_number").fetchall()


def get_student(connection, student_id):
    """Return one student by id, or None."""
    return connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()


def get_student_by_number(connection, student_number):
    """Return one student by student number, or None."""
    return connection.execute("SELECT * FROM students WHERE student_number = ?", (student_number.strip(),)).fetchone()


def get_student_by_user(connection, user_id):
    """Return the student profile that belongs to a login, or None."""
    return connection.execute("SELECT * FROM students WHERE user_id = ?", (user_id,)).fetchone()


def update_student(connection, student_id, **changes):
    """Change allowed profile fields (full_name, email, programme, year)."""
    unknown = set(changes) - EDITABLE_FIELDS
    if unknown or not changes:
        raise ValueError(f"Only these fields can be changed: {', '.join(sorted(EDITABLE_FIELDS))}")
    if "email" in changes and changes["email"] and "@" not in changes["email"]:
        raise ValueError("The email address is not valid")
    assignments = ", ".join(f"{field} = ?" for field in changes)
    connection.execute(f"UPDATE students SET {assignments} WHERE id = ?", (*changes.values(), student_id))
    connection.commit()
