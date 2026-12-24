"""Report generation: student transcript and module (class) report (FR06)."""
import csv

import grades
import students


def student_transcript(connection, student_id):
    """Return a text transcript for one student: profile, marks, grade bands and the average."""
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
        lines.append(f"{row['code']:<8}{row['title']:<32}{row['mark']:>6.1f}  {grades.classify(row['mark'])}")
    if results:
        average = sum(row["mark"] for row in results) / len(results)
        lines += ["-" * 60, f"Average mark: {average:.1f} ({grades.classify(average)})"]
    else:
        lines.append("No marks have been recorded yet.")
    return "\n".join(lines)


def module_report(connection, module_id):
    """Return statistics for one module: number graded, average, highest, lowest and pass rate."""
    results = grades.get_module_results(connection, module_id)
    if not results:
        return {"count": 0, "average": None, "highest": None, "lowest": None, "pass_rate": None, "rows": []}
    marks = [row["mark"] for row in results]
    return {
        "count": len(marks),
        "average": sum(marks) / len(marks),
        "highest": max(results, key=lambda row: row["mark"]),
        "lowest": min(results, key=lambda row: row["mark"]),
        "pass_rate": sum(1 for mark in marks if mark >= 40) / len(marks) * 100,
        "rows": results,
    }


def format_module_report(module, report):
    """Return the module report as text."""
    lines = [f"CLASS REPORT: {module['code']} {module['title']}", "=" * 50]
    if report["count"] == 0:
        return "\n".join(lines + ["No marks have been recorded for this module yet."])
    lines += [
        f"Students graded : {report['count']}",
        f"Average mark    : {report['average']:.1f}",
        f"Highest         : {report['highest']['mark']:.1f} ({report['highest']['full_name']})",
        f"Lowest          : {report['lowest']['mark']:.1f} ({report['lowest']['full_name']})",
        f"Pass rate (>=40): {report['pass_rate']:.1f}%",
        "",
        f"{'Number':<9}{'Name':<24}{'Mark':>6}  Result",
        "-" * 50,
    ]
    for row in report["rows"]:
        lines.append(f"{row['student_number']:<9}{row['full_name']:<24}{row['mark']:>6.1f}  {grades.classify(row['mark'])}")
    return "\n".join(lines)


def export_module_report_csv(connection, module_id, path):
    """Write the module's marks to a CSV file and return the number of rows written."""
    rows = grades.get_module_results(connection, module_id)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["student_number", "full_name", "mark", "result"])
        for row in rows:
            writer.writerow([row["student_number"], row["full_name"], row["mark"], grades.classify(row["mark"])])
    return len(rows)
