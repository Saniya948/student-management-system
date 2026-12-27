"""Tests for the menus of the three roles and for starting the program."""

import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

import app
import auth
import database
import seed_data
import students
from tests.helpers import make_database, run_session

STUDENT = ["student1", "Student@2026"]
LECTURER = ["lecturer1", "Lecturer@2026"]
ADMIN = ["admin", "Admin@2026"]


class StudentMenuTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()

    def test_student_sees_profile_results_and_transcript(self):
        _, screen = run_session(
            self.connection, STUDENT + ["1", "2", "3", "0"]
        )
        self.assertIn("Aisha Khan", screen)
        self.assertIn("COM101", screen)
        self.assertIn("STUDENT TRANSCRIPT", screen)

    def test_student_without_marks_is_told_so(self):
        students.add_student(
            self.connection, "S050", "Nadia Faris", "n@college.example",
            "Computing", 1, "nadia", "Student@2026",
        )  # fmt: skip
        _, screen = run_session(
            self.connection, ["nadia", "Student@2026", "2", "0"]
        )
        self.assertIn("No marks have been recorded", screen)

    def test_login_without_a_student_profile(self):
        auth.create_user(self.connection, "orphan", "Orphan@2026", "student")
        _, screen = run_session(
            self.connection, ["orphan", "Orphan@2026", "1", "2", "3", "0"]
        )
        self.assertEqual(screen.count("No student profile is linked"), 2)

    def test_invalid_menu_choices_are_refused(self):
        _, screen = run_session(self.connection, STUDENT + ["abc", "99", "0"])
        self.assertEqual(screen.count("Please choose a number"), 2)

    def test_student_cannot_use_staff_functions(self):
        user, _ = run_session(self.connection, STUDENT + ["0"])
        for handler in (
            app.admin_add_student,
            app.admin_update_student,
            app.admin_unlock_account,
            app.admin_student_transcript,
            app.lecturer_record_grade,
            app.lecturer_upload_csv,
            app.show_class_report,
            app.staff_module_results,
            app.staff_list_students,
        ):
            with self.subTest(handler=handler.__name__):
                with self.assertRaises(PermissionError):
                    handler(self.connection, user)


class LecturerMenuTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        previous = os.getcwd()
        os.chdir(self.folder.name)
        self.addCleanup(os.chdir, previous)

    def test_list_modules_and_module_results(self):
        _, screen = run_session(
            self.connection, LECTURER + ["1", "3", "COM101", "0"]
        )
        self.assertIn("Programming Fundamentals", screen)
        self.assertIn("Aisha Khan", screen)

    def test_record_then_replace_a_grade(self):
        _, screen = run_session(
            self.connection,
            LECTURER
            + ["2", "S003", "COM103", "74", "2", "S003", "COM103", "80", "0"],
        )
        self.assertIn("Grade added", screen)
        self.assertIn("Grade updated", screen)

    def test_unknown_student_and_module_are_reported(self):
        _, screen = run_session(
            self.connection,
            LECTURER + ["2", "S999", "2", "S001", "XYZ", "0"],
        )
        self.assertIn("Student not found", screen)
        self.assertIn("Module not found", screen)

    def test_upload_reports_added_and_rejected_rows(self):
        path = os.path.join(self.folder.name, "marks.csv")
        with open(path, "w", encoding="utf-8") as file:
            file.write(
                "student_number,module_code,mark\n"
                "S003,COM103,74\nS999,COM101,50\n"
            )
        _, screen = run_session(self.connection, LECTURER + ["4", path, "0"])
        self.assertIn("Added: 1", screen)
        self.assertIn("line 3: unknown student number", screen)

    def test_class_report_with_and_without_export(self):
        _, screen = run_session(
            self.connection,
            LECTURER + ["5", "COM101", "n", "5", "COM102", "y", "0"],
        )
        self.assertIn("CLASS REPORT: COM101", screen)
        self.assertIn("rows written to COM102_report.csv", screen)
        self.assertTrue(os.path.exists("COM102_report.csv"))

    def test_lecturer_cannot_use_administrator_functions(self):
        user, _ = run_session(self.connection, LECTURER + ["0"])
        with self.assertRaises(PermissionError):
            app.admin_add_student(self.connection, user)


class AdministratorMenuTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()

    def test_list_and_add_a_student(self):
        _, screen = run_session(
            self.connection,
            ADMIN + ["1", "2", "S060", "Sami Noor", "sami@college.example",
                     "Computing", "1", "sami", "Student@2026", "1", "0"],
        )  # fmt: skip
        self.assertIn("Student added", screen)
        self.assertIn("Sami Noor", screen)

    def test_adding_a_duplicate_student_shows_an_error(self):
        _, screen = run_session(
            self.connection,
            ADMIN + ["2", "S001", "Copy", "c@college.example", "Computing",
                     "1", "copy", "Student@2026", "0"],
        )  # fmt: skip
        self.assertIn("Error: That student number already exists", screen)

    def test_update_a_student_profile(self):
        _, screen = run_session(
            self.connection,
            ADMIN + ["3", "S001", "programme", "Cyber Security", "0"],
        )
        self.assertIn("Profile updated", screen)
        student = students.get_student_by_number(self.connection, "S001")
        self.assertEqual(student["programme"], "Cyber Security")

    def test_update_with_an_invalid_year_shows_an_error(self):
        _, screen = run_session(
            self.connection, ADMIN + ["3", "S001", "year", "99", "0"]
        )
        self.assertIn("Error: Year must be from 1 to 6", screen)

    def test_unlock_an_account(self):
        for _ in range(3):
            auth.authenticate(self.connection, "student2", "wrong-password")
        _, screen = run_session(
            self.connection, ADMIN + ["4", "student2", "4", "nobody", "0"]
        )
        self.assertIn("Account unlocked", screen)
        self.assertIn("No such user", screen)

    def test_transcript_and_class_report(self):
        _, screen = run_session(
            self.connection, ADMIN + ["5", "S001", "6", "COM101", "n", "0"]
        )
        self.assertIn("Aisha Khan", screen)
        self.assertIn("CLASS REPORT: COM101", screen)


class StartUpTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "sms.db")

    def run_main(self, typed_lines):
        output = io.StringIO()
        with mock.patch("builtins.input", side_effect=typed_lines):
            with contextlib.redirect_stdout(output):
                code = app.main(self.path)
        return code, output.getvalue()

    def seed(self):
        connection = database.connect(self.path)
        seed_data.seed(connection)
        connection.close()

    def test_a_normal_session_ends_with_log_out(self):
        self.seed()
        code, screen = self.run_main(ADMIN + ["0"])
        self.assertEqual(code, 0)
        self.assertIn("You have logged out", screen)

    def test_failed_login_ends_the_program(self):
        self.seed()
        code, screen = self.run_main(
            ["admin", "x", "admin", "y", "admin", "z"]
        )
        self.assertEqual(code, 1)
        self.assertIn("Login failed", screen)

    def test_empty_database_asks_for_the_seed_script(self):
        code, screen = self.run_main([])
        self.assertEqual(code, 1)
        self.assertIn("seed_data.py", screen)

    def test_password_is_hidden_in_a_terminal(self):
        with mock.patch("sys.stdin.isatty", return_value=True):
            with mock.patch("getpass.getpass", return_value="secret") as fake:
                self.assertEqual(app.read_password(), "secret")
        fake.assert_called_once()


if __name__ == "__main__":
    unittest.main()
