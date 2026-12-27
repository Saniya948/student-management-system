"""Database layer: the SQLite connection and the table definitions.

The four tables are ``users``, ``students``, ``modules`` and ``grades``.
Rules in the schema (``CHECK``, ``UNIQUE`` and ``FOREIGN KEY``) protect the
data even if a bug in the application code lets a wrong value through.
"""

import sqlite3

DB_PATH = "student_management.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('student', 'lecturer', 'admin')),
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_number TEXT UNIQUE NOT NULL,
    user_id INTEGER UNIQUE REFERENCES users(id),
    full_name TEXT NOT NULL,
    email TEXT,
    programme TEXT,
    year INTEGER
);

CREATE TABLE IF NOT EXISTS modules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS grades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id),
    module_id INTEGER NOT NULL REFERENCES modules(id),
    mark REAL NOT NULL CHECK (mark BETWEEN 0 AND 100),
    recorded_by INTEGER REFERENCES users(id),
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (student_id, module_id)
);
"""


def connect(path=None):
    """Open a connection to the database.

    Args:
        path (str, optional): Path of the SQLite file, or ``":memory:"`` for
            a temporary database (used in the tests). Defaults to DB_PATH.

    Returns:
        sqlite3.Connection: A connection whose rows can be read by column
        name, with foreign-key checking switched on.
    """
    connection = sqlite3.connect(path or DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialise(connection):
    """Create the tables if they do not exist yet.

    Args:
        connection (sqlite3.Connection): An open connection.
    """
    connection.executescript(SCHEMA)
    connection.commit()
