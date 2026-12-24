"""Student Management System: command-line application.

Users log in and see a menu that depends on their role (student, lecturer or administrator).
Run  python seed_data.py  once to create the demo data, then  python app.py.
"""
import getpass
import sys

import auth
import database
import students

def ask(prompt):
    """Read one line of input."""
    return input(prompt).strip()


def read_password():
    """Read a password without showing it on the screen (when run in a terminal)."""
    return getpass.getpass("Password: ") if sys.stdin.isatty() else input("Password: ")


def login_screen(connection):
    """Ask for the credentials (up to three tries). Return the user, or None if the login failed."""
    print("=== Student Management System ===")
    for _ in range(auth.MAX_FAILED_ATTEMPTS):
        username = ask("Username: ")
        user, message = auth.authenticate(connection, username, read_password())
        print(message)
        if user is not None:
            return user
        if "locked" in message.lower():
            break
    return None


def run_menu(title, options, connection, user):
    """Show a numbered menu and run the chosen option until the user logs out."""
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
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")


def pick_student(connection):
    """Ask for a student number and return that student."""
    student = students.get_student_by_number(connection, ask("Student number: "))
    if student is None:
        raise ValueError("Student not found")
    return student


def show_student(student):
    """Print one student profile."""
    print(f"  Student number : {student['student_number']}")
    print(f"  Name           : {student['full_name']}")
    print(f"  Email          : {student['email']}")
    print(f"  Programme      : {student['programme']} (year {student['year']})")


def view_my_profile(connection, user):
    student = students.get_student_by_user(connection, user["id"])
    if student is None:
        print("No student profile is linked to this account.")
        return
    show_student(student)


def admin_list_students(connection, user):
    auth.require_role(user, "admin", "lecturer")
    for student in students.list_students(connection):
        print(f"  {student['student_number']:<6}{student['full_name']:<20}{student['programme'] or '':<14}year {student['year']}")


def admin_add_student(connection, user):
    auth.require_role(user, "admin")
    number, name, email = ask("Student number: "), ask("Full name: "), ask("Email: ")
    programme, year, username = ask("Programme: "), ask("Year (1-6): "), ask("Username for the student: ")
    students.add_student(connection, number, name, email, programme, year, username, read_password())
    print("Student added.")


def admin_update_student(connection, user):
    auth.require_role(user, "admin")
    student = pick_student(connection)
    field = ask("Field to change (full_name, email, programme, year): ")
    value = ask("New value: ")
    students.update_student(connection, student["id"], **{field: int(value) if field == "year" else value})
    print("Profile updated.")


def admin_unlock_account(connection, user):
    auth.require_role(user, "admin")
    print("Account unlocked." if auth.unlock_user(connection, ask("Username to unlock: ")) else "No such user.")


STUDENT_OPTIONS = [
    ("View my profile", view_my_profile),
]

LECTURER_OPTIONS = []

ADMIN_OPTIONS = [
    ("List students", admin_list_students),
    ("Add a student", admin_add_student),
    ("Update a student's profile", admin_update_student),
    ("Unlock a user account", admin_unlock_account),
]

MENUS = {"student": STUDENT_OPTIONS, "lecturer": LECTURER_OPTIONS, "admin": ADMIN_OPTIONS}


def main(db_path=None):
    """Start the application."""
    connection = database.connect(db_path)
    database.initialise(connection)
    if connection.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        print("No users found. Run  python seed_data.py  first.")
        return
    user = login_screen(connection)
    if user is None:
        print("Login failed. Goodbye.")
        return
    print(f"\nWelcome, {user['username']} ({user['role']})")
    run_menu(f"{user['role'].title()} menu", MENUS[user["role"]], connection, user)
    print("You have logged out. Goodbye.")


if __name__ == "__main__":
    main()
