"""Report generation: student transcript and module (class) report."""

import csv

import grades
import students


def student_transcript(connection, student_id):
    """Return a text transcript for one student.

    The transcript shows the profile, every mark with its grade band, and
    the average mark.

    Args:
        connection (sqlite3.Connection): An open connection.
        student_id (int): The student.

    Returns:
        str: The transcript.

    Raises:
        ValueError: If the student does not exist.
    """
    student = students.get_student(connection, student_id)
    if student is None:
        raise ValueError("Student not found")
    results = grades.get_student_results(connection, student_id)
    lines = [
        "STUDENT TRANSCRIPT",
        "==================",
        f"Name           : {student['full_name']}",
        f"Student number : {student['student_number']}",
        f"Programme      : {student['programme']} (year {student['year']})",
        "",
        f"{'Module':<8}{'Title':<32}{'Mark':>6}  Result",
        "-" * 60,
    ]
    for row in results:
        band = grades.classify(row["mark"])
        lines.append(
            f"{row['code']:<8}{row['title']:<32}{row['mark']:>6.1f}  {band}"
        )
    if results:
        average = sum(row["mark"] for row in results) / len(results)
        lines += [
            "-" * 60,
            f"Average mark: {average:.1f} ({grades.classify(average)})",
        ]
    else:
        lines.append("No marks have been recorded yet.")
    return "\n".join(lines)


def module_report(connection, module_id):
    """Return statistics for one module.

    Args:
        connection (sqlite3.Connection): An open connection.
        module_id (int): The module.

    Returns:
        dict: ``count``, ``average``, ``highest``, ``lowest``, ``pass_rate``
        (percentage with a mark of 40 or more) and ``rows``. All values
        except ``count`` and ``rows`` are None if no marks exist.
    """
    results = grades.get_module_results(connection, module_id)
    if not results:
        return {
            "count": 0,
            "average": None,
            "highest": None,
            "lowest": None,
            "pass_rate": None,
            "rows": [],
        }
    marks = [row["mark"] for row in results]
    passed = sum(1 for mark in marks if mark >= 40)
    return {
        "count": len(marks),
        "average": sum(marks) / len(marks),
        "highest": max(results, key=lambda row: row["mark"]),
        "lowest": min(results, key=lambda row: row["mark"]),
        "pass_rate": passed / len(marks) * 100,
        "rows": results,
    }


def format_module_report(module, report):
    """Return the module report as text.

    Args:
        module (sqlite3.Row): The module (``code`` and ``title``).
        report (dict): The result of :func:`module_report`.
    """
    lines = [f"CLASS REPORT: {module['code']} {module['title']}", "=" * 50]
    if report["count"] == 0:
        lines.append("No marks have been recorded for this module yet.")
        return "\n".join(lines)
    highest, lowest = report["highest"], report["lowest"]
    lines += [
        f"Students graded : {report['count']}",
        f"Average mark    : {report['average']:.1f}",
        f"Highest         : {highest['mark']:.1f} ({highest['full_name']})",
        f"Lowest          : {lowest['mark']:.1f} ({lowest['full_name']})",
        f"Pass rate (>=40): {report['pass_rate']:.1f}%",
        "",
        f"{'Number':<9}{'Name':<24}{'Mark':>6}  Result",
        "-" * 50,
    ]
    for row in report["rows"]:
        band = grades.classify(row["mark"])
        lines.append(
            f"{row['student_number']:<9}{row['full_name']:<24}"
            f"{row['mark']:>6.1f}  {band}"
        )
    return "\n".join(lines)


def export_module_report_csv(connection, module_id, path):
    """Write a module's marks to a CSV file.

    Args:
        connection (sqlite3.Connection): An open connection.
        module_id (int): The module.
        path (str): The file to write.

    Returns:
        int: The number of student rows written.

    Raises:
        ValueError: If the file cannot be written.
    """
    rows = grades.get_module_results(connection, module_id)
    try:
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["student_number", "full_name", "mark", "result"])
            for row in rows:
                writer.writerow(
                    [
                        row["student_number"],
                        row["full_name"],
                        row["mark"],
                        grades.classify(row["mark"]),
                    ]
                )
    except OSError as error:
        raise ValueError(f"The file cannot be written: {error}") from None
    return len(rows)
