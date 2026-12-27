"""Grade recording, uploading and viewing.

Marks are numbers from 0 to 100. A student has at most one mark per module:
recording a mark again replaces the earlier one.
"""

import csv
import sqlite3

MIN_MARK, MAX_MARK = 0, 100
REQUIRED_COLUMNS = {"student_number", "module_code", "mark"}


def classify(mark):
    """Return the grade band for a mark.

    Args:
        mark (float): A mark from 0 to 100.

    Returns:
        str: ``Distinction`` (70 and above), ``Merit`` (60 to 69), ``Pass``
        (40 to 59) or ``Fail`` (below 40).
    """
    if mark >= 70:
        return "Distinction"
    if mark >= 60:
        return "Merit"
    if mark >= 40:
        return "Pass"
    return "Fail"


def list_modules(connection):
    """Return all modules ordered by code."""
    return connection.execute("SELECT * FROM modules ORDER BY code").fetchall()


def get_module_by_code(connection, code):
    """Return one module by code (capital letters and spaces are ignored)."""
    return connection.execute(
        "SELECT * FROM modules WHERE code = ?", (code.strip().upper(),)
    ).fetchone()


def record_grade(connection, student_id, module_id, mark, recorded_by):
    """Save a mark for a student in a module.

    Args:
        connection (sqlite3.Connection): An open connection.
        student_id (int): The student.
        module_id (int): The module.
        mark (float or str): A number from 0 to 100.
        recorded_by (int): The id of the user who records the mark.

    Returns:
        str: ``"added"`` for a new mark, ``"updated"`` if an earlier mark
        was replaced.

    Raises:
        ValueError: If the mark is not a number from 0 to 100, or the
            student or the module does not exist.
    """
    try:
        mark = float(mark)
    except (TypeError, ValueError):
        raise ValueError("The mark must be a number") from None
    if not MIN_MARK <= mark <= MAX_MARK:
        raise ValueError(f"The mark must be between {MIN_MARK} and {MAX_MARK}")
    existing = connection.execute(
        "SELECT id FROM grades WHERE student_id = ? AND module_id = ?",
        (student_id, module_id),
    ).fetchone()
    try:
        connection.execute(
            """INSERT INTO grades (student_id, module_id, mark, recorded_by)
               VALUES (?, ?, ?, ?)
               ON CONFLICT (student_id, module_id)
               DO UPDATE SET mark = excluded.mark,
                             recorded_by = excluded.recorded_by,
                             recorded_at = CURRENT_TIMESTAMP""",
            (student_id, module_id, mark, recorded_by),
        )
    except sqlite3.IntegrityError:
        connection.rollback()
        raise ValueError("The student or the module does not exist") from None
    connection.commit()
    return "updated" if existing else "added"


def get_student_results(connection, student_id):
    """Return a student's marks with the module code and title."""
    return connection.execute(
        """SELECT modules.code, modules.title, grades.mark FROM grades
           JOIN modules ON modules.id = grades.module_id
           WHERE grades.student_id = ? ORDER BY modules.code""",
        (student_id,),
    ).fetchall()


def get_module_results(connection, module_id):
    """Return every student's mark for one module."""
    return connection.execute(
        """SELECT students.student_number, students.full_name, grades.mark
           FROM grades JOIN students ON students.id = grades.student_id
           WHERE grades.module_id = ? ORDER BY students.student_number""",
        (module_id,),
    ).fetchall()


def _cell(row, column):
    """Return a CSV cell as clean text ('' if the cell is missing)."""
    return (row.get(column) or "").strip()


def upload_grades_csv(connection, path, recorded_by):
    """Load marks from a CSV file.

    The file needs the columns ``student_number``, ``module_code`` and
    ``mark``. A row that cannot be used is rejected, with the reason, and
    does not stop the other rows.

    Args:
        connection (sqlite3.Connection): An open connection.
        path (str): The CSV file.
        recorded_by (int): The id of the user who uploads the marks.

    Returns:
        dict: ``added`` and ``updated`` (counts) and ``rejected`` (a list of
        ``(line number, reason)``).

    Raises:
        ValueError: If the file cannot be read, is not a CSV text file, or
            lacks a required column.
    """
    summary = {"added": 0, "updated": 0, "rejected": []}
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
            if missing:
                raise ValueError(
                    f"The file needs the columns: {', '.join(sorted(missing))}"
                )
            for line_number, row in enumerate(reader, start=2):
                _upload_row(connection, row, line_number, recorded_by, summary)
    except UnicodeDecodeError:
        raise ValueError("The file is not a text (CSV) file") from None
    except csv.Error as error:
        raise ValueError(f"The file is not valid CSV: {error}") from None
    except OSError as error:
        raise ValueError(f"The file cannot be read: {error}") from None
    return summary


def _upload_row(connection, row, line_number, recorded_by, summary):
    """Save one CSV row, or add it to the rejected list with the reason."""
    number = _cell(row, "student_number")
    code = _cell(row, "module_code")
    if not number or not code:
        summary["rejected"].append(
            (line_number, "a required value is missing")
        )
        return
    student = connection.execute(
        "SELECT id FROM students WHERE student_number = ?", (number.upper(),)
    ).fetchone()
    module = get_module_by_code(connection, code)
    if student is None:
        summary["rejected"].append((line_number, "unknown student number"))
    elif module is None:
        summary["rejected"].append((line_number, "unknown module code"))
    else:
        try:
            action = record_grade(
                connection,
                student["id"],
                module["id"],
                _cell(row, "mark"),
                recorded_by,
            )
        except ValueError as error:
            summary["rejected"].append((line_number, str(error)))
        else:
            summary[action] += 1
