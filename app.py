"""Student Management System: command-line application.

Users log in and see a menu that depends on their role (student, lecturer or administrator).
Run  python seed_data.py  once to create the demo data, then  python app.py.
"""
import getpass
import sys

import auth
import database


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


STUDENT_OPTIONS = []

LECTURER_OPTIONS = []

ADMIN_OPTIONS = []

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
