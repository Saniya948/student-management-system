"""Authentication: password hashing, login with lock-out, and role checks.

Passwords are never stored as text. Each password gets a random salt and is
hashed with PBKDF2-SHA256, so identical passwords have different hashes.
An account is locked after MAX_FAILED_ATTEMPTS wrong passwords.
"""

import hashlib
import hmac
import os
import sqlite3

ITERATIONS = 200_000
MAX_FAILED_ATTEMPTS = 3
ROLES = ("student", "lecturer", "admin")
MIN_PASSWORD_LENGTH = 8


def hash_password(password, salt=None):
    """Hash a password with a salt.

    Args:
        password (str): The plain-text password.
        salt (str, optional): A hexadecimal salt. A new random one is made
            if none is given.

    Returns:
        tuple: ``(hash, salt)`` as hexadecimal strings.
    """
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), ITERATIONS
    )
    return digest.hex(), salt


def verify_password(password, stored_hash, salt):
    """Check a password against a stored hash (constant-time comparison).

    Args:
        password (str): The password typed by the user.
        stored_hash (str): The hash saved in the database.
        salt (str): The salt saved with the hash.

    Returns:
        bool: True if the password is correct.
    """
    digest, _ = hash_password(password, salt)
    return hmac.compare_digest(digest, stored_hash)


def create_user(connection, username, password, role, commit=True):
    """Add a user with a hashed password.

    Args:
        connection (sqlite3.Connection): An open connection.
        username (str): A new, non-empty username.
        password (str): At least MIN_PASSWORD_LENGTH characters.
        role (str): One of ROLES.
        commit (bool): Save immediately. Use False when the caller saves
            several changes together.

    Returns:
        int: The id of the new user.

    Raises:
        ValueError: If the role, username or password is not valid, or the
            username already exists.
    """
    if role not in ROLES:
        raise ValueError(f"Role must be one of: {', '.join(ROLES)}")
    if not username or not username.strip():
        raise ValueError("Username cannot be empty")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"Password must have at least {MIN_PASSWORD_LENGTH} characters"
        )
    digest, salt = hash_password(password)
    try:
        cursor = connection.execute(
            "INSERT INTO users (username, password_hash, salt, role) "
            "VALUES (?, ?, ?, ?)",
            (username.strip(), digest, salt, role),
        )
    except sqlite3.IntegrityError:
        raise ValueError(f"The username '{username.strip()}' already exists")
    if commit:
        connection.commit()
    return cursor.lastrowid


def authenticate(connection, username, password):
    """Check a login attempt.

    After MAX_FAILED_ATTEMPTS wrong passwords the account is locked until an
    administrator unlocks it.

    Args:
        connection (sqlite3.Connection): An open connection.
        username (str): The username typed by the user.
        password (str): The password typed by the user.

    Returns:
        tuple: ``(user, message)``. ``user`` is the user row if the login is
        valid, otherwise None; ``message`` explains the result.
    """
    user = connection.execute(
        "SELECT * FROM users WHERE username = ?", (username.strip(),)
    ).fetchone()
    if user is None:
        hash_password(password)  # similar time, so names cannot be guessed
        return None, "Invalid username or password"
    if user["locked"]:
        return None, "This account is locked. Please contact an administrator."
    if verify_password(password, user["password_hash"], user["salt"]):
        connection.execute(
            "UPDATE users SET failed_attempts = 0 WHERE id = ?", (user["id"],)
        )
        connection.commit()
        return user, "Login successful"

    attempts = user["failed_attempts"] + 1
    locked = 1 if attempts >= MAX_FAILED_ATTEMPTS else 0
    connection.execute(
        "UPDATE users SET failed_attempts = ?, locked = ? WHERE id = ?",
        (attempts, locked, user["id"]),
    )
    connection.commit()
    if locked:
        return None, "Too many failed attempts. The account is now locked."
    remaining = MAX_FAILED_ATTEMPTS - attempts
    plural = "s" if remaining != 1 else ""
    return (
        None,
        f"Invalid username or password ({remaining} attempt{plural} left)",
    )


def unlock_user(connection, username):
    """Unlock an account and reset its failed attempts.

    Args:
        connection (sqlite3.Connection): An open connection.
        username (str): The account to unlock.

    Returns:
        bool: True if the user exists.
    """
    cursor = connection.execute(
        "UPDATE users SET locked = 0, failed_attempts = 0 WHERE username = ?",
        (username.strip(),),
    )
    connection.commit()
    return cursor.rowcount > 0


def require_role(user, *roles):
    """Stop the action unless the logged-in user has one of the roles.

    Args:
        user (sqlite3.Row): The logged-in user.
        *roles (str): The roles that are allowed.

    Raises:
        PermissionError: If the user is missing or has another role.
    """
    if user is None or user["role"] not in roles:
        raise PermissionError("You do not have permission to do this")
