"""Student Management System: command-line application.

Users log in and see a menu that depends on their role (student, lecturer or
administrator). The menus only call functions of the other modules; the
business rules and the validation are in those modules.

Usage:
    python seed_data.py     (once, to create the demo data)
    python app.py
"""

import getpass
import sqlite3
import sys

import auth
import database
import grades
import reports
import students


def ask(prompt):
    """Read one line of input and remove the spaces around it."""
    return input(prompt).strip()


def read_password():
    """Read a password without showing it (when run in a terminal)."""
    if sys.stdin.isatty():
        return getpass.getpass("Password: ")
    return input("Password: ")


def login_screen(connection):
    """Ask for the credentials (up to three tries).

    Args:
        connection (sqlite3.Connection): An open connection.

    Returns:
        sqlite3.Row or None: The user, or None if the login failed.
    """
    print("=== Student Management System ===")
    for _ in range(auth.MAX_FAILED_ATTEMPTS):
        username = ask("Username: ")
        user, message = auth.authenticate(
            connection, username, read_password()
        )
        print(message)
        if user is not None:
            return user
        if "locked" in message.lower():
            break
    return None


def run_menu(title, options, connection, user):
    """Show a numbered menu and run the chosen option until log out.

    Errors raised by an option are shown as a message and the menu returns,
    so wrong input never ends the program.

    Args:
        title (str): The menu title.
        options (list): ``(label, handler)`` pairs. A handler is called as
            ``handler(connection, user)``.
        connection (sqlite3.Connection): An open connection.
        user (sqlite3.Row): The logged-in user.
    """
    while True:
        print(f"\n--- {title} ---")
        for number, (label, _) in enumerate(options, start=1):
            print(f"{number}. {label}")
        print("0. Log out")
        choice = ask("Choose an option: ")
        if choice == "0":
            return
        if not choice.isdigit() or not 1 <= int(choice) <= len(options):
            print("Please choose a number from the menu.")
            continue
        try:
            options[int(choice) - 1][1](connection, user)
        except (ValueError, PermissionError, OSError, sqlite3.Error) as error:
            print(f"Error: {error}")


def pick_student(connection):
    """Ask for a student number and return that student.

    Raises:
        ValueError: If there is no such student.
    """
    student = students.get_student_by_number(
        connection, ask("Student number: ")
    )
    if student is None:
        raise ValueError("Student not found")
    return student


def pick_module(connection):
    """Ask for a module code and return that module.

    Raises:
        ValueError: If there is no such module.
    """
    module = grades.get_module_by_code(connection, ask("Module code: "))
    if module is None:
        raise ValueError("Module not found")
    return module


def show_student(student):
    """Print one student profile."""
    print(f"  Student number : {student['student_number']}")
    print(f"  Name           : {student['full_name']}")
    print(f"  Email          : {student['email']}")
    print(
        f"  Programme      : {student['programme']} (year {student['year']})"
    )


def view_my_profile(connection, user):
    """Student option: show the student's own profile."""
    student = students.get_student_by_user(connection, user["id"])
    if student is None:
        print("No student profile is linked to this account.")
        return
    show_student(student)


def staff_list_students(connection, user):
    """Administrator and lecturer option: list all students."""
    auth.require_role(user, "admin", "lecturer")
    for student in students.list_students(connection):
        print(
            f"  {student['student_number']:<6}{student['full_name']:<20}"
            f"{student['programme'] or '':<14}year {student['year']}"
        )


def admin_add_student(connection, user):
    """Administrator option: add a student with a login."""
    auth.require_role(user, "admin")
    number, name, email = (
        ask("Student number: "),
        ask("Full name: "),
        ask("Email: "),
    )
    programme, year = ask("Programme: "), ask("Year (1-6): ")
    username = ask("Username for the student: ")
    students.add_student(
        connection,
        number,
        name,
        email,
        programme,
        year,
        username,
        read_password(),
    )
    print("Student added.")


def admin_update_student(connection, user):
    """Administrator option: change one field of a student profile."""
    auth.require_role(user, "admin")
    student = pick_student(connection)
    field = ask("Field to change (full_name, email, programme, year): ")
    value = ask("New value: ")
    students.update_student(connection, student["id"], **{field: value})
    print("Profile updated.")


def admin_unlock_account(connection, user):
    """Administrator option: unlock an account locked after failed logins."""
    auth.require_role(user, "admin")
    username = ask("Username to unlock: ")
    unlocked = auth.unlock_user(connection, username)
    print("Account unlocked." if unlocked else "No such user.")


def view_my_results(connection, user):
    """Student option: show the student's own marks."""
    student = students.get_student_by_user(connection, user["id"])
    results = (
        grades.get_student_results(connection, student["id"])
        if student
        else []
    )
    if not results:
        print("No marks have been recorded for you yet.")
    for row in results:
        print(
            f"  {row['code']:<8}{row['title']:<30}{row['mark']:>6.1f}  "
            f"{grades.classify(row['mark'])}"
        )


def lecturer_list_modules(connection, user):
    """Lecturer option: list the modules."""
    for module in grades.list_modules(connection):
        print(f"  {module['code']:<8}{module['title']}")


def lecturer_record_grade(connection, user):
    """Lecturer option: record one mark."""
    auth.require_role(user, "lecturer")
    student, module = pick_student(connection), pick_module(connection)
    action = grades.record_grade(
        connection,
        student["id"],
        module["id"],
        ask("Mark (0-100): "),
        user["id"],
    )
    print(f"Grade {action}.")


def staff_module_results(connection, user):
    """Lecturer and administrator option: show all marks of a module."""
    auth.require_role(user, "lecturer", "admin")
    module = pick_module(connection)
    for row in grades.get_module_results(connection, module["id"]):
        print(
            f"  {row['student_number']:<6}{row['full_name']:<20}"
            f"{row['mark']:>6.1f}"
        )


def lecturer_upload_csv(connection, user):
    """Lecturer option: load marks from a CSV file."""
    auth.require_role(user, "lecturer")
    path = ask("Path of the CSV file: ")
    summary = grades.upload_grades_csv(connection, path, user["id"])
    print(
        f"Added: {summary['added']}  Updated: {summary['updated']}  "
        f"Rejected: {len(summary['rejected'])}"
    )
    for line_number, reason in summary["rejected"]:
        print(f"  line {line_number}: {reason}")


def view_my_transcript(connection, user):
    """Student option: show the student's own transcript."""
    student = students.get_student_by_user(connection, user["id"])
    if student is None:
        print("No student profile is linked to this account.")
        return
    print(reports.student_transcript(connection, student["id"]))


def show_class_report(connection, user):
    """Lecturer and administrator option: class report, optionally as CSV."""
    auth.require_role(user, "lecturer", "admin")
    module = pick_module(connection)
    report = reports.module_report(connection, module["id"])
    print(reports.format_module_report(module, report))
    if ask("Export to a CSV file? (y/n): ").lower() == "y":
        path = f"{module['code']}_report.csv"
        count = reports.export_module_report_csv(
            connection, module["id"], path
        )
        print(f"{count} rows written to {path}")


def admin_student_transcript(connection, user):
    """Administrator option: show the transcript of any student."""
    auth.require_role(user, "admin")
    print(
        reports.student_transcript(connection, pick_student(connection)["id"])
    )


STUDENT_OPTIONS = [
    ("View my profile", view_my_profile),
    ("View my results", view_my_results),
    ("View my transcript", view_my_transcript),
]

LECTURER_OPTIONS = [
    ("List modules", lecturer_list_modules),
    ("Record a grade", lecturer_record_grade),
    ("View module results", staff_module_results),
    ("Upload grades from a CSV file", lecturer_upload_csv),
    ("Class report", show_class_report),
]

ADMIN_OPTIONS = [
    ("List students", staff_list_students),
    ("Add a student", admin_add_student),
    ("Update a student's profile", admin_update_student),
    ("Unlock a user account", admin_unlock_account),
    ("View a student's transcript", admin_student_transcript),
    ("Class report", show_class_report),
]

MENUS = {
    "student": STUDENT_OPTIONS,
    "lecturer": LECTURER_OPTIONS,
    "admin": ADMIN_OPTIONS,
}


def main(db_path=None):
    """Start the application.

    Args:
        db_path (str, optional): The database file. Defaults to
            ``database.DB_PATH``.

    Returns:
        int: 0 after a normal session, 1 after an error or a failed login.
    """
    connection = None
    try:
        connection = database.connect(db_path)
        database.initialise(connection)
        user_count = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]
    except sqlite3.DatabaseError:
        if connection is not None:
            connection.close()  # Windows cannot delete an open file
        print("Error: the database file is damaged or is not a database.")
        return 1
    try:
        if user_count == 0:
            print("No users found. Run  python seed_data.py  first.")
            return 1
        user = login_screen(connection)
        if user is None:
            print("Login failed. Goodbye.")
            return 1
        print(f"\nWelcome, {user['username']} ({user['role']})")
        run_menu(
            f"{user['role'].title()} menu",
            MENUS[user["role"]],
            connection,
            user,
        )
        print("You have logged out. Goodbye.")
        return 0
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye.")
        return 0
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main())
