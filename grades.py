"""Grade recording and viewing (FR04, FR05)."""
import csv


def classify(mark):
    """Return the grade band for a mark."""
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
    """Return one module by code, or None."""
    return connection.execute("SELECT * FROM modules WHERE code = ?", (code.strip().upper(),)).fetchone()


def record_grade(connection, student_id, module_id, mark, recorded_by):
    """Save a mark (0 to 100). If the student already has a mark for the module it is replaced.

    Return 'added' or 'updated'.
    """
    try:
        mark = float(mark)
    except (TypeError, ValueError):
        raise ValueError("The mark must be a number") from None
    if not 0 <= mark <= 100:
        raise ValueError("The mark must be between 0 and 100")
    existing = connection.execute(
        "SELECT id FROM grades WHERE student_id = ? AND module_id = ?", (student_id, module_id)).fetchone()
    connection.execute(
        """INSERT INTO grades (student_id, module_id, mark, recorded_by) VALUES (?, ?, ?, ?)
           ON CONFLICT (student_id, module_id)
           DO UPDATE SET mark = excluded.mark, recorded_by = excluded.recorded_by, recorded_at = CURRENT_TIMESTAMP""",
        (student_id, module_id, mark, recorded_by),
    )
    connection.commit()
    return "updated" if existing else "added"


def get_student_results(connection, student_id):
    """Return a student's marks with module code and title."""
    return connection.execute(
        """SELECT modules.code, modules.title, grades.mark FROM grades
           JOIN modules ON modules.id = grades.module_id
           WHERE grades.student_id = ? ORDER BY modules.code""",
        (student_id,),
    ).fetchall()


def get_module_results(connection, module_id):
    """Return every student's mark for one module."""
    return connection.execute(
        """SELECT students.student_number, students.full_name, grades.mark FROM grades
           JOIN students ON students.id = grades.student_id
           WHERE grades.module_id = ? ORDER BY students.student_number""",
        (module_id,),
    ).fetchall()


def upload_grades_csv(connection, path, recorded_by):
    """Load marks from a CSV file with the columns student_number, module_code, mark.

    Return a summary: how many rows were added, updated and rejected (with the reason for each rejected row).
    """
    summary = {"added": 0, "updated": 0, "rejected": []}
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        missing = {"student_number", "module_code", "mark"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"The file needs the columns: {', '.join(sorted(missing))}")
        for line_number, row in enumerate(reader, start=2):
            student = connection.execute(
                "SELECT id FROM students WHERE student_number = ?", (row["student_number"].strip(),)).fetchone()
            module = get_module_by_code(connection, row["module_code"])
            if student is None:
                summary["rejected"].append((line_number, "unknown student number"))
            elif module is None:
                summary["rejected"].append((line_number, "unknown module code"))
            else:
                try:
                    summary[record_grade(connection, student["id"], module["id"], row["mark"], recorded_by)] += 1
                except ValueError as error:
                    summary["rejected"].append((line_number, str(error)))
    return summary
