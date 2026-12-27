"""Create the database with demo accounts, students, modules and marks.

Usage:
    python seed_data.py            create the demo database
    python seed_data.py --force    delete an existing database first

The demo passwords are for testing only and must be changed in a real
system. Without ``--force`` an existing database is never deleted.
"""

import os
import sys

import auth
import database
import grades
import students

DEMO_ACCOUNTS = [
    ("admin", "Admin@2026", "admin"),
    ("lecturer1", "Lecturer@2026", "lecturer"),
]

DEMO_STUDENTS = [
    # student number, full name, email, programme, year, username
    (
        "S001",
        "Aisha Khan",
        "aisha.khan@college.example",
        "Computing",
        2,
        "student1",
    ),
    (
        "S002",
        "Omar Hassan",
        "omar.hassan@college.example",
        "Computing",
        2,
        "student2",
    ),
    (
        "S003",
        "Layla Ahmed",
        "layla.ahmed@college.example",
        "Computing",
        1,
        "student3",
    ),
    (
        "S004",
        "Yusuf Ali",
        "yusuf.ali@college.example",
        "Business IT",
        1,
        "student4",
    ),
]

DEMO_MODULES = [
    ("COM101", "Programming Fundamentals"),
    ("COM102", "Databases"),
    ("COM103", "Software Engineering"),
]

DEMO_MARKS = [
    ("S001", "COM101", 78), ("S001", "COM102", 82), ("S001", "COM103", 71),
    ("S002", "COM101", 65), ("S002", "COM102", 58), ("S002", "COM103", 62),
    ("S003", "COM101", 88), ("S003", "COM102", 91),
    ("S004", "COM101", 35), ("S004", "COM102", 47), ("S004", "COM103", 52),
]  # fmt: skip


def seed(connection):
    """Fill an empty database with the demo data.

    Args:
        connection (sqlite3.Connection): An open connection to an empty
            database.
    """
    database.initialise(connection)
    for username, password, role in DEMO_ACCOUNTS:
        auth.create_user(connection, username, password, role)
    for number, name, email, programme, year, username in DEMO_STUDENTS:
        students.add_student(
            connection, number, name, email, programme, year, username,
            "Student@2026",
        )  # fmt: skip
    for code, title in DEMO_MODULES:
        connection.execute(
            "INSERT INTO modules (code, title) VALUES (?, ?)", (code, title)
        )
    connection.commit()
    lecturer = connection.execute(
        "SELECT id FROM users WHERE username = 'lecturer1'"
    ).fetchone()
    for number, code, mark in DEMO_MARKS:
        student = students.get_student_by_number(connection, number)
        module = grades.get_module_by_code(connection, code)
        grades.record_grade(
            connection, student["id"], module["id"], mark, lecturer["id"]
        )


def main(argv=None):
    """Create the demo database.

    Args:
        argv (list, optional): Command-line arguments. ``--force`` allows an
            existing database file to be deleted.

    Returns:
        int: 0 on success, 1 if a database exists and ``--force`` is missing.
    """
    args = sys.argv[1:] if argv is None else argv
    if os.path.exists(database.DB_PATH):
        if "--force" not in args:
            print(
                f"The database {database.DB_PATH} already exists and was "
                "not changed.\nTo delete it and create the demo data, run: "
                "python seed_data.py --force"
            )
            return 1
        os.remove(database.DB_PATH)
    connection = database.connect()
    seed(connection)
    connection.close()
    print(f"Demo database created: {database.DB_PATH}")
    print(
        "Accounts: admin / Admin@2026, lecturer1 / Lecturer@2026, "
        "student1 to student4 / Student@2026"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
