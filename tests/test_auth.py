import unittest

import auth
from tests.helpers import make_database


class PasswordTests(unittest.TestCase):
    def test_same_password_gives_different_hashes(self):
        first, _ = auth.hash_password("Secret@123")
        second, _ = auth.hash_password("Secret@123")
        self.assertNotEqual(first, second)  # a random salt is used each time

    def test_verify_password(self):
        digest, salt = auth.hash_password("Secret@123")
        self.assertTrue(auth.verify_password("Secret@123", digest, salt))
        self.assertFalse(auth.verify_password("secret@123", digest, salt))


class LoginTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()

    def test_valid_login(self):
        user, message = auth.authenticate(
            self.connection, "admin", "Admin@2026"
        )
        self.assertEqual(user["role"], "admin")
        self.assertEqual(message, "Login successful")

    def test_wrong_password_is_rejected(self):
        user, message = auth.authenticate(
            self.connection, "admin", "wrong-password"
        )
        self.assertIsNone(user)
        self.assertIn("2 attempts left", message)

    def test_unknown_user_is_rejected(self):
        user, _ = auth.authenticate(self.connection, "nobody", "Whatever@123")
        self.assertIsNone(user)

    def test_account_locks_after_three_failures(self):
        for _ in range(3):
            auth.authenticate(self.connection, "student1", "wrong-password")
        user, message = auth.authenticate(
            self.connection, "student1", "Student@2026"
        )  # the right password now
        self.assertIsNone(user)
        self.assertIn("locked", message)

    def test_unlock_restores_access(self):
        for _ in range(3):
            auth.authenticate(self.connection, "student1", "wrong-password")
        self.assertTrue(auth.unlock_user(self.connection, "student1"))
        user, _ = auth.authenticate(
            self.connection, "student1", "Student@2026"
        )
        self.assertIsNotNone(user)

    def test_successful_login_resets_failed_attempts(self):
        auth.authenticate(self.connection, "student2", "wrong-password")
        auth.authenticate(self.connection, "student2", "Student@2026")
        row = self.connection.execute(
            "SELECT failed_attempts FROM users WHERE username = 'student2'"
        ).fetchone()
        self.assertEqual(row["failed_attempts"], 0)

    def test_passwords_are_not_stored_in_plain_text(self):
        row = self.connection.execute(
            "SELECT password_hash FROM users WHERE username = 'admin'"
        ).fetchone()
        self.assertNotIn("Admin@2026", row["password_hash"])


class UserCreationTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()

    def test_short_password_is_rejected(self):
        with self.assertRaises(ValueError):
            auth.create_user(self.connection, "newuser", "short", "student")

    def test_unknown_role_is_rejected(self):
        with self.assertRaises(ValueError):
            auth.create_user(
                self.connection, "newuser", "LongEnough@1", "manager"
            )

    def test_require_role(self):
        user, _ = auth.authenticate(
            self.connection, "student1", "Student@2026"
        )
        with self.assertRaises(PermissionError):
            auth.require_role(user, "lecturer")
        auth.require_role(user, "student")  # no error expected


class UsernameTests(unittest.TestCase):
    def test_empty_username_is_refused(self):
        connection = make_database()
        with self.assertRaises(ValueError):
            auth.create_user(connection, "  ", "LongEnough@1", "student")
