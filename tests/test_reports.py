import os
import tempfile
import unittest

import grades
import reports
import students
from tests.helpers import make_database


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.connection = make_database()

    def test_transcript_shows_marks_and_average(self):
        student = students.get_student_by_number(
            self.connection, "S001"
        )  # marks 78, 82, 71
        text = reports.student_transcript(self.connection, student["id"])
        self.assertIn("Aisha Khan", text)
        self.assertIn("Average mark: 77.0", text)

    def test_transcript_without_marks(self):
        students.add_student(
            self.connection,
            "S200",
            "New Student",
            "new@college.example",
            "Computing",
            1,
            "newstudent",
            "Student@2026",
        )
        student = students.get_student_by_number(self.connection, "S200")
        self.assertIn(
            "No marks have been recorded yet",
            reports.student_transcript(self.connection, student["id"]),
        )

    def test_module_report_statistics(self):
        module = grades.get_module_by_code(
            self.connection, "COM101"
        )  # marks 78, 65, 88, 35
        report = reports.module_report(self.connection, module["id"])
        self.assertEqual(report["count"], 4)
        self.assertAlmostEqual(report["average"], 66.5)
        self.assertEqual(report["highest"]["mark"], 88)
        self.assertEqual(report["lowest"]["mark"], 35)
        self.assertEqual(report["pass_rate"], 75.0)

    def test_empty_module_report(self):
        self.connection.execute(
            "INSERT INTO modules (code, title) "
            "VALUES ('COM199', 'Empty Module')"
        )
        module = grades.get_module_by_code(self.connection, "COM199")
        report = reports.module_report(self.connection, module["id"])
        self.assertEqual(report["count"], 0)
        self.assertIn("No marks", reports.format_module_report(module, report))

    def test_csv_export(self):
        module = grades.get_module_by_code(self.connection, "COM101")
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "report.csv")
            self.assertEqual(
                reports.export_module_report_csv(
                    self.connection, module["id"], path
                ),
                4,
            )
            with open(path, encoding="utf-8") as file:
                self.assertEqual(
                    len(file.read().splitlines()), 5
                )  # header + 4 rows


class ReportFormatTests(unittest.TestCase):
    """The text of the reports and the error cases."""

    def setUp(self):
        self.connection = make_database()

    def test_transcript_of_an_unknown_student_is_refused(self):
        with self.assertRaises(ValueError):
            reports.student_transcript(self.connection, 9999)

    def test_class_report_text_contains_the_statistics(self):
        module = grades.get_module_by_code(self.connection, "COM101")
        report = reports.module_report(self.connection, module["id"])
        text = reports.format_module_report(module, report)
        for expected in (
            "Students graded : 4",
            "Pass rate (>=40): 75.0%",
            "Yusuf Ali",
        ):
            self.assertIn(expected, text)
