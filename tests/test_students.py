import unittest

import students
from tests.helpers import make_database


class StudentTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()

    def test_add_student_creates_profile_and_login(self):
        student_id = students.add_student(
            self.connection,
            "S100",
            "Nadia Faris",
            "nadia@college.example",
            "Computing",
            1,
            "nadia",
            "Student@2026",
        )
        student = students.get_student(self.connection, student_id)
        self.assertEqual(student["full_name"], "Nadia Faris")
        self.assertIsNotNone(
            students.get_student_by_user(self.connection, student["user_id"])
        )

    def test_duplicate_student_number_is_rejected_and_nothing_is_left_behind(
        self,
    ):
        with self.assertRaises(ValueError):
            students.add_student(
                self.connection,
                "S001",
                "Copy Cat",
                "copy@college.example",
                "Computing",
                1,
                "copycat",
                "Student@2026",
            )
        self.assertIsNone(
            self.connection.execute(
                "SELECT 1 FROM users WHERE username = 'copycat'"
            ).fetchone()
        )

    def test_invalid_year_and_email_are_rejected(self):
        with self.assertRaises(ValueError):
            students.add_student(
                self.connection,
                "S101",
                "Test One",
                "t@college.example",
                "Computing",
                9,
                "test1",
                "Student@2026",
            )
        with self.assertRaises(ValueError):
            students.add_student(
                self.connection,
                "S102",
                "Test Two",
                "not-an-email",
                "Computing",
                1,
                "test2",
                "Student@2026",
            )

    def test_update_allowed_field(self):
        student = students.get_student_by_number(self.connection, "S001")
        students.update_student(
            self.connection, student["id"], programme="Cyber Security"
        )
        self.assertEqual(
            students.get_student(self.connection, student["id"])["programme"],
            "Cyber Security",
        )

    def test_update_forbidden_field_is_rejected(self):
        student = students.get_student_by_number(self.connection, "S001")
        with self.assertRaises(ValueError):
            students.update_student(self.connection, student["id"], user_id=99)


class StudentValidationTests(unittest.TestCase):
    """Extra checks of the validation rules of the student functions."""

    def setUp(self):
        self.connection = make_database()

    def test_empty_student_number_is_refused(self):
        with self.assertRaises(ValueError):
            students.add_student(
                self.connection, " ", "No Number", "a@b.example", "IT", 1,
                "nonumber", "Student@2026",
            )  # fmt: skip

    def test_duplicate_username_is_refused_and_nothing_is_saved(self):
        with self.assertRaises(ValueError):
            students.add_student(
                self.connection, "S070", "Dup Name", "a@b.example", "IT", 1,
                "student1", "Student@2026",
            )  # fmt: skip
        self.assertIsNone(
            students.get_student_by_number(self.connection, "S070")
        )

    def test_update_without_fields_is_refused(self):
        student = students.get_student_by_number(self.connection, "S001")
        with self.assertRaises(ValueError):
            students.update_student(self.connection, student["id"])

    def test_update_rejects_bad_email_and_empty_name(self):
        student = students.get_student_by_number(self.connection, "S001")
        with self.assertRaises(ValueError):
            students.update_student(
                self.connection, student["id"], email="nope"
            )
        with self.assertRaises(ValueError):
            students.update_student(
                self.connection, student["id"], full_name=" "
            )

    def test_students_are_listed_in_order_of_student_number(self):
        rows = students.list_students(self.connection)
        numbers = [row["student_number"] for row in rows]
        self.assertEqual(numbers, sorted(numbers))
