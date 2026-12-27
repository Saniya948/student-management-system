# Technical documentation: Student Management System

## 1. Purpose and scope
The system lets a college keep student records and gives students, lecturers and administrators controlled access to them. It is a command-line application written in Python with an SQLite database. This document is for developers who install, maintain or extend the system. The user instructions are in `docs/user_guide.md`.

## 2. Architecture
The system has three layers. A layer only talks to the layer next to it.

| Layer | Files | Responsibility |
|---|---|---|
| User interface | `app.py` | Login screen, role menus, reading input, showing results and error messages |
| Application logic | `auth.py`, `students.py`, `grades.py`, `reports.py` | Business rules, validation, access control |
| Core database | `database.py` (SQLite) | Storage of `users`, `students`, `modules` and `grades` |
| Support | `seed_data.py` | Creates the demo data |

The diagram is in `docs/architecture.png`. Because the menus only call functions of the logic layer, the interface can be replaced (for example by a web page) without changing the business rules.

## 3. Components
| Module | Main functions | Notes |
|---|---|---|
| `auth.py` | `hash_password`, `verify_password`, `create_user`, `authenticate`, `unlock_user`, `require_role` | Salted PBKDF2-SHA256 (200,000 rounds); lock after 3 failed attempts |
| `students.py` | `add_student`, `get_student_by_number`, `get_student_by_user`, `list_students`, `update_student` | Adds the login and the profile in one step; validates year (1 to 6) and email |
| `grades.py` | `record_grade`, `upload_grades_csv`, `get_student_results`, `get_module_results`, `classify` | Marks 0 to 100; one mark per student and module; a bad CSV row is rejected, not fatal |
| `reports.py` | `student_transcript`, `module_report`, `format_module_report`, `export_module_report_csv` | Pass rate counts marks of 40 or more |
| `database.py` | `connect`, `initialise` | Foreign keys switched on |
| `seed_data.py` | `seed`, `main` | Refuses to delete an existing database unless `--force` is given |
| `app.py` | `login_screen`, `run_menu`, option handlers, `main` | Menus are tables of `(label, handler)` pairs per role |

## 4. Data model
| Table | Columns | Rules |
|---|---|---|
| `users` | id, username, password_hash, salt, role, failed_attempts, locked | `username` unique; `role` is student, lecturer or admin |
| `students` | id, student_number, user_id, full_name, email, programme, year | `student_number` unique; `user_id` links to `users` |
| `modules` | id, code, title | `code` unique |
| `grades` | id, student_id, module_id, mark, recorded_by, recorded_at | `mark` between 0 and 100; `UNIQUE (student_id, module_id)`; foreign keys |

The rules are enforced twice: in the Python code (clear messages) and in the database (a last line of defence).

## 5. Key design decisions
| Decision | Reason |
|---|---|
| SQLite | No server needed, ships with Python, enough for a college-sized data set |
| Salted PBKDF2 hashes | Passwords are never stored as text, and equal passwords give different hashes |
| Account lock-out after 3 failures | Slows down password guessing; an administrator unlocks the account |
| `?` placeholders in every SQL statement | Prevents SQL injection |
| Role check inside every restricted function (`require_role`) | Access control does not depend on which menu was shown |
| Errors as `ValueError` / `PermissionError` | The menu loop catches them and shows a message, so wrong input never ends the program |
| Menu tables | A new option is one line in a list |

## 6. Error-handling strategy
| Situation | Behaviour |
|---|---|
| Invalid value (mark outside 0 to 100, bad year, bad email, unknown student or module) | `ValueError` with a clear message, shown as `Error: ...` |
| Action not allowed for the role | `PermissionError`, shown as `Error: ...` |
| CSV file missing, not text or without the needed columns | `ValueError`; a row with a problem is rejected with its line number and the rest is loaded |
| File cannot be written (report export) | `ValueError` |
| Database file damaged | Message and exit code 1 |
| Ctrl+C or end of input | Clean exit with "Goodbye" |

## 7. Installation and configuration
- Python 3.9 or later. The program itself needs no extra packages.
- Development tools: `python -m pip install -r requirements-dev.txt` (coverage and pycodestyle).
- The database file name is the constant `DB_PATH` in `database.py` (`student_management.db`).
- Create the demo data: `python seed_data.py`. If a database already exists the command stops; add `--force` to delete it first.
- Start: `python app.py`.

## 8. Testing strategy
| Type | Where | What |
|---|---|---|
| Unit tests | `tests/test_auth.py`, `test_students.py`, `test_grades.py`, `test_reports.py` | Each function with normal, boundary and invalid input |
| Menu and session tests | `tests/test_app.py`, `tests/test_app_menus.py` | Whole sessions with scripted keyboard input for every role |
| Regression tests for found problems | `tests/test_quality_issues.py` | One test for each of the 11 issues found in the review |

Run all: `python -m unittest discover -s tests -t . -v`.
Measure coverage: `coverage run -m unittest discover -s tests -t .` then `coverage report`.
Check the style: `python -m pycodestyle *.py tests`.
Result at delivery: 76 tests, 99% coverage, 0 style problems.

## 9. Continuous integration
The workflow `.github/workflows/ci.yml` (name "Run Tests") runs on every push to `main` and `feature/**` branches and on every pull request to `main`. For Python 3.11, 3.12 and 3.13 it installs the development tools, checks the style with pycodestyle, runs the tests with coverage and fails if the coverage is below 90%. The coverage report is saved as a downloadable file. A failed run means the change must be fixed before it is merged.

## 10. How to extend the system
- **New menu option:** write a handler `def my_option(connection, user)` in `app.py`, call `auth.require_role(...)` if it is restricted, and add `("Label", my_option)` to the list of the role.
- **New student field:** add the column in `database.py`, the field name to `EDITABLE_FIELDS` in `students.py`, and a validation rule and tests.
- **New role:** add it to `ROLES` in `auth.py` and to the `CHECK` rule in the schema, then add a menu list to `MENUS`.

## 11. Known limitations and future work
- Command-line interface only.
- An administrator types a new student's password; there is no password-change screen and no forced change at first login.
- Lecturers can record marks for any module, not only their own.
- Changed marks are overwritten without a history (the database stores who recorded the latest mark and when).
- The demo passwords are for testing only.
