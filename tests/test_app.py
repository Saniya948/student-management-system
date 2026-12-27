import contextlib
import io
import unittest
from unittest import mock

import app
from tests.helpers import make_database


def run_session(connection, typed_lines):
    """Run a login and menu session with scripted keyboard input.

    Returns the user and the screen output."""
    output = io.StringIO()
    with mock.patch(
        "builtins.input", side_effect=typed_lines
    ), contextlib.redirect_stdout(output):
        user = app.login_screen(connection)
        if user is not None:
            app.run_menu("Menu", app.MENUS[user["role"]], connection, user)
    return user, output.getvalue()


class AppFlowTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()

    def test_student_sees_only_own_results(self):
        user, screen = run_session(
            self.connection, ["student1", "Student@2026", "2", "0"]
        )
        self.assertEqual(user["role"], "student")
        self.assertIn("COM101", screen)
        self.assertIn("78.0", screen)  # Aisha's mark in COM101

    def test_failed_login_returns_none(self):
        user, screen = run_session(
            self.connection,
            ["admin", "bad1", "admin", "bad2", "admin", "bad3"],
        )
        self.assertIsNone(user)
        self.assertIn("locked", screen)

    def test_student_cannot_record_grades(self):
        user, screen = run_session(
            self.connection, ["student1", "Student@2026", "9", "0"]
        )
        self.assertIn("Please choose a number from the menu", screen)

    def test_lecturer_can_record_a_grade(self):
        user, screen = run_session(
            self.connection,
            ["lecturer1", "Lecturer@2026", "2", "S003", "COM103", "74", "0"],
        )
        self.assertIn("Grade added", screen)

    def test_invalid_mark_shows_an_error_instead_of_crashing(self):
        user, screen = run_session(
            self.connection,
            ["lecturer1", "Lecturer@2026", "2", "S003", "COM103", "150", "0"],
        )
        self.assertIn("The mark must be between 0 and 100", screen)


if __name__ == "__main__":
    unittest.main()
