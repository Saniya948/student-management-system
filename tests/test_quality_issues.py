"""Tests for the quality issues found in the review of the LO4 solution.

Each test describes one issue. Before the fixes these tests failed or the
program crashed; after the fixes they all pass.
"""

import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

import app
import auth
import database
import grades
import reports
import seed_data
import students
from tests.helpers import make_database, run_session


class UploadRobustnessTests(unittest.TestCase):
    """Issues 1 to 3: the grade upload must never crash the program."""

    def setUp(self):
        self.connection = make_database()
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def write(self, data, name="marks.csv"):
        path = os.path.join(self.folder.name, name)
        mode = "wb" if isinstance(data, bytes) else "w"
        with open(path, mode) as file:
            file.write(data)
        return path

    def test_issue1_missing_upload_file_shows_an_error(self):
        _, screen = run_session(
            self.connection,
            ["lecturer1", "Lecturer@2026", "4", "no_such_file.csv", "0"],
        )
        self.assertIn("Error:", screen)

    def test_issue2_row_with_missing_columns_is_rejected(self):
        path = self.write("student_number,module_code,mark\nS001\n")
        lecturer = self.connection.execute(
            "SELECT id FROM users WHERE username = 'lecturer1'"
        ).fetchone()
        summary = grades.upload_grades_csv(
            self.connection, path, lecturer["id"]
        )
        self.assertEqual(len(summary["rejected"]), 1)

    def test_issue3_file_that_is_not_text_is_rejected(self):
        path = self.write(b"\xff\xfe\x00\x80\x81")
        with self.assertRaisesRegex(ValueError, "not a text"):
            grades.upload_grades_csv(self.connection, path, 1)


class ValidationTests(unittest.TestCase):
    """Issues 4 to 8: wrong data must be refused with a clear message."""

    def setUp(self):
        self.connection = make_database()
        self.student = students.get_student_by_number(self.connection, "S001")

    def test_issue4_invalid_year_is_refused_when_updating(self):
        for bad_year in (0, 7, 99, "x"):
            with self.subTest(year=bad_year):
                with self.assertRaises(ValueError):
                    students.update_student(
                        self.connection, self.student["id"], year=bad_year
                    )

    def test_issue5_student_number_lookup_ignores_case(self):
        found = students.get_student_by_number(self.connection, " s001 ")
        self.assertIsNotNone(found)

    def test_issue6_duplicate_username_gives_a_clear_error(self):
        with self.assertRaises(ValueError):
            auth.create_user(self.connection, "admin", "LongEnough@1", "admin")

    def test_issue7_grade_for_unknown_student_gives_a_clear_error(self):
        with self.assertRaises(ValueError):
            grades.record_grade(self.connection, 9999, 1, 50, 1)

    def test_issue8_export_to_an_unwritable_path_gives_a_clear_error(self):
        module = grades.get_module_by_code(self.connection, "COM101")
        bad_path = os.path.join("no_such_folder", "report.csv")
        with self.assertRaises(ValueError):
            reports.export_module_report_csv(
                self.connection, module["id"], bad_path
            )


class SeedSafetyTests(unittest.TestCase):
    """Issue 9: seeding must not silently delete an existing database."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "real_data.db")
        with open(self.path, "w") as file:
            file.write("important data")
        patcher = mock.patch.object(database, "DB_PATH", self.path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_seed(self, arguments):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = seed_data.main(arguments)
        return code, output.getvalue()

    def test_existing_database_is_not_deleted_without_force(self):
        code, printed = self.run_seed([])
        self.assertEqual(code, 1)
        self.assertIn("--force", printed)
        with open(self.path) as file:
            self.assertEqual(file.read(), "important data")

    def test_a_new_database_is_created_when_none_exists(self):
        os.remove(self.path)
        code, _ = self.run_seed([])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(self.path))

    def test_force_option_recreates_the_database(self):
        code, _ = self.run_seed(["--force"])
        self.assertEqual(code, 0)
        connection = database.connect(self.path)
        self.addCleanup(connection.close)
        count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        self.assertGreater(count, 0)


class ResilienceTests(unittest.TestCase):
    """Issues 10 and 11: the program must end cleanly, not with a traceback."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "sms.db")

    def run_app(self, typed_lines):
        output = io.StringIO()
        with mock.patch("builtins.input", side_effect=typed_lines):
            with contextlib.redirect_stdout(output):
                code = app.main(self.path)
        return code, output.getvalue()

    def test_issue10_end_of_input_exits_cleanly(self):
        connection = database.connect(self.path)
        seed_data.seed(connection)
        connection.close()
        code, printed = self.run_app(EOFError)
        self.assertEqual(code, 0)
        self.assertIn("Goodbye", printed)

    def test_issue11_damaged_database_file_gives_a_message(self):
        with open(self.path, "wb") as file:
            file.write(b"this is not a database" * 200)
        code, printed = self.run_app(["admin", "x"])
        self.assertEqual(code, 1)
        self.assertIn("database", printed.lower())


if __name__ == "__main__":
    unittest.main()
