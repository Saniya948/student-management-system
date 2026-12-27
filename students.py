"""Student profile management: add, find, list and update students."""

import sqlite3

import auth

EDITABLE_FIELDS = {"full_name", "email", "programme", "year"}
MIN_YEAR, MAX_YEAR = 1, 6


def _check_year(year):
    """Return the year as an integer, or raise ValueError if it is invalid."""
    try:
        year = int(year)
    except (TypeError, ValueError):
        raise ValueError(
            f"Year must be a whole number from {MIN_YEAR} to {MAX_YEAR}"
        ) from None
    if not MIN_YEAR <= year <= MAX_YEAR:
        raise ValueError(f"Year must be from {MIN_YEAR} to {MAX_YEAR}")
    return year


def _check_email(email):
    """Raise ValueError if a given email address has no '@'."""
    if email and "@" not in email:
        raise ValueError("The email address is not valid")


def add_student(
    connection,
    student_number,
    full_name,
    email,
    programme,
    year,
    username,
    password,
):
    """Create a student login and a student profile together.

    Both are saved in one step: if anything is wrong, nothing is saved.

    Args:
        connection (sqlite3.Connection): An open connection.
        student_number (str): A new student number, for example ``S005``.
        full_name (str): The student's full name.
        email (str): An email address (may be empty).
        programme (str): The programme of study.
        year (int or str): The year of study, 1 to 6.
        username (str): The login name for the student.
        password (str): The password (at least 8 characters).

    Returns:
        int: The id of the new student.

    Raises:
        ValueError: If a value is not valid or the student number or the
            username already exists.
    """
    if not student_number.strip() or not full_name.strip():
        raise ValueError("Student number and full name are required")
    _check_email(email)
    year = _check_year(year)
    try:
        user_id = auth.create_user(
            connection, username, password, "student", commit=False
        )
        cursor = connection.execute(
            "INSERT INTO students (student_number, user_id, full_name, email, "
            "programme, year) VALUES (?, ?, ?, ?, ?, ?)",
            (
                student_number.strip().upper(),
                user_id,
                full_name.strip(),
                email,
                programme,
                year,
            ),
        )
        connection.commit()
    except sqlite3.IntegrityError as error:
        connection.rollback()
        raise ValueError("That student number already exists") from error
    except ValueError:
        connection.rollback()
        raise
    return cursor.lastrowid


def list_students(connection):
    """Return all students ordered by student number."""
    return connection.execute(
        "SELECT * FROM students ORDER BY student_number"
    ).fetchall()


def get_student(connection, student_id):
    """Return one student by id, or None if there is no such student."""
    return connection.execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()


def get_student_by_number(connection, student_number):
    """Return one student by student number, or None.

    Spaces and capital letters in the number are ignored (``" s001 "`` finds
    ``S001``).
    """
    return connection.execute(
        "SELECT * FROM students WHERE student_number = ?",
        (student_number.strip().upper(),),
    ).fetchone()


def get_student_by_user(connection, user_id):
    """Return the student profile that belongs to a login, or None."""
    return connection.execute(
        "SELECT * FROM students WHERE user_id = ?", (user_id,)
    ).fetchone()


def update_student(connection, student_id, **changes):
    """Change profile fields.

    Args:
        connection (sqlite3.Connection): An open connection.
        student_id (int): The student to change.
        **changes: Any of ``full_name``, ``email``, ``programme``, ``year``.

    Raises:
        ValueError: If a field cannot be changed or a value is not valid.
    """
    unknown = set(changes) - EDITABLE_FIELDS
    if unknown or not changes:
        allowed = ", ".join(sorted(EDITABLE_FIELDS))
        raise ValueError(f"Only these fields can be changed: {allowed}")
    if "email" in changes:
        _check_email(changes["email"])
    if "year" in changes:
        changes["year"] = _check_year(changes["year"])
    if "full_name" in changes and not str(changes["full_name"]).strip():
        raise ValueError("The full name cannot be empty")
    assignments = ", ".join(f"{field} = ?" for field in changes)
    connection.execute(
        f"UPDATE students SET {assignments} WHERE id = ?",
        (*changes.values(), student_id),
    )
    connection.commit()
