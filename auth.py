"""Authentication: password hashing, login with account lock-out, and role checks (FR01, NFR01)."""
import hashlib
import hmac
import os

ITERATIONS = 200_000
MAX_FAILED_ATTEMPTS = 3
ROLES = ("student", "lecturer", "admin")
MIN_PASSWORD_LENGTH = 8


def hash_password(password, salt=None):
    """Return (hash, salt). A new random salt is made if none is given. Passwords are never stored as plain text."""
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), ITERATIONS)
    return digest.hex(), salt


def verify_password(password, stored_hash, salt):
    """Check a password against the stored hash (constant-time comparison)."""
    digest, _ = hash_password(password, salt)
    return hmac.compare_digest(digest, stored_hash)


def create_user(connection, username, password, role, commit=True):
    """Add a user with a hashed password and return the new user id."""
    if role not in ROLES:
        raise ValueError(f"Role must be one of: {', '.join(ROLES)}")
    if not username or not username.strip():
        raise ValueError("Username cannot be empty")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must have at least {MIN_PASSWORD_LENGTH} characters")
    digest, salt = hash_password(password)
    cursor = connection.execute(
        "INSERT INTO users (username, password_hash, salt, role) VALUES (?, ?, ?, ?)",
        (username.strip(), digest, salt, role),
    )
    if commit:
        connection.commit()
    return cursor.lastrowid


def authenticate(connection, username, password):
    """Check a login. Return (user, message): the user row if valid, otherwise None and the reason.

    After MAX_FAILED_ATTEMPTS wrong passwords the account is locked until an administrator unlocks it.
    """
    user = connection.execute("SELECT * FROM users WHERE username = ?", (username.strip(),)).fetchone()
    if user is None:
        hash_password(password)                      # similar time for unknown users, so names cannot be guessed
        return None, "Invalid username or password"
    if user["locked"]:
        return None, "This account is locked. Please contact an administrator."
    if verify_password(password, user["password_hash"], user["salt"]):
        connection.execute("UPDATE users SET failed_attempts = 0 WHERE id = ?", (user["id"],))
        connection.commit()
        return user, "Login successful"

    attempts = user["failed_attempts"] + 1
    locked = 1 if attempts >= MAX_FAILED_ATTEMPTS else 0
    connection.execute("UPDATE users SET failed_attempts = ?, locked = ? WHERE id = ?", (attempts, locked, user["id"]))
    connection.commit()
    if locked:
        return None, "Too many failed attempts. The account is now locked."
    remaining = MAX_FAILED_ATTEMPTS - attempts
    return None, f"Invalid username or password ({remaining} attempt{'s' if remaining != 1 else ''} left)"


def unlock_user(connection, username):
    """Unlock an account and reset its failed attempts. Return True if the user exists."""
    cursor = connection.execute("UPDATE users SET locked = 0, failed_attempts = 0 WHERE username = ?", (username.strip(),))
    connection.commit()
    return cursor.rowcount > 0


def require_role(user, *roles):
    """Raise PermissionError unless the logged-in user has one of the given roles."""
    if user is None or user["role"] not in roles:
        raise PermissionError("You do not have permission to do this")
