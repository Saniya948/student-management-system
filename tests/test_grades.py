import os
import tempfile
import unittest

import grades
import students
from tests.helpers import make_database


class GradeTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()
        self.student = students.get_student_by_number(self.connection, "S003")
        self.module = grades.get_module_by_code(
            self.connection, "COM103"
        )  # S003 has no mark here yet
        self.lecturer = self.connection.execute(
            "SELECT id FROM users WHERE username = 'lecturer1'"
        ).fetchone()

    def test_record_new_grade(self):
        self.assertEqual(
            grades.record_grade(
                self.connection,
                self.student["id"],
                self.module["id"],
                74,
                self.lecturer["id"],
            ),
            "added",
        )

    def test_recording_again_replaces_the_mark(self):
        grades.record_grade(
            self.connection,
            self.student["id"],
            self.module["id"],
            60,
            self.lecturer["id"],
        )
        self.assertEqual(
            grades.record_grade(
                self.connection,
                self.student["id"],
                self.module["id"],
                65,
                self.lecturer["id"],
            ),
            "updated",
        )
        marks = [
            row["mark"]
            for row in grades.get_student_results(
                self.connection, self.student["id"]
            )
            if row["code"] == "COM103"
        ]
        self.assertEqual(marks, [65.0])

    def test_invalid_marks_are_rejected(self):
        for bad in (101, -1, "abc", None):
            with self.assertRaises(ValueError):
                grades.record_grade(
                    self.connection,
                    self.student["id"],
                    self.module["id"],
                    bad,
                    self.lecturer["id"],
                )

    def test_boundary_marks_are_accepted(self):
        grades.record_grade(
            self.connection,
            self.student["id"],
            self.module["id"],
            0,
            self.lecturer["id"],
        )
        grades.record_grade(
            self.connection,
            self.student["id"],
            self.module["id"],
            100,
            self.lecturer["id"],
        )

    def test_classification_boundaries(self):
        self.assertEqual(grades.classify(39.9), "Fail")
        self.assertEqual(grades.classify(40), "Pass")
        self.assertEqual(grades.classify(60), "Merit")
        self.assertEqual(grades.classify(70), "Distinction")

    def test_csv_upload_counts_good_and_rejected_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "marks.csv")
            with open(path, "w", encoding="utf-8") as file:
                file.write(
                    "student_number,module_code,mark\n"
                    "S003,COM103,74\nS001,COM101,80\nS999,COM101,50\n"
                    "S002,COM101,150\nS002,XXX999,50\n"
                )
            summary = grades.upload_grades_csv(
                self.connection, path, self.lecturer["id"]
            )
        self.assertEqual(
            (summary["added"], summary["updated"], len(summary["rejected"])),
            (1, 1, 3),
        )

    def test_csv_with_missing_columns_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "bad.csv")
            with open(path, "w", encoding="utf-8") as file:
                file.write("student_number,mark\nS001,50\n")
            with self.assertRaises(ValueError):
                grades.upload_grades_csv(
                    self.connection, path, self.lecturer["id"]
                )
