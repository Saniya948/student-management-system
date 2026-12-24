"""Create the database with demo accounts.

Run once:  python seed_data.py
The demo passwords are for testing only and must be changed in a real system.
"""
import os

import auth
import database

DEMO_ACCOUNTS = [
    ("admin", "Admin@2026", "admin"),
    ("lecturer1", "Lecturer@2026", "lecturer"),
    ("student1", "Student@2026", "student"),
    ("student2", "Student@2026", "student"),
]


def seed(connection):
    """Fill an empty database with the demo accounts."""
    database.initialise(connection)
    for username, password, role in DEMO_ACCOUNTS:
        auth.create_user(connection, username, password, role)


if __name__ == "__main__":
    if os.path.exists(database.DB_PATH):
        os.remove(database.DB_PATH)                   # start from a clean demo database
    connection = database.connect()
    seed(connection)
    connection.close()
    print(f"Demo database created: {database.DB_PATH}")
    print("Accounts: admin / Admin@2026, lecturer1 / Lecturer@2026, student1 and student2 / Student@2026")
