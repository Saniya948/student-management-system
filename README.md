# Student Management System

A command-line application for a college to manage student records and give controlled access to academic information. Students, lecturers and administrators log in and see a menu that matches their role.

## Features
| Role | What they can do |
|---|---|
| Student | View own profile, results and transcript |
| Lecturer | List modules, record a grade, upload grades from a CSV file, view module results, produce a class report (with CSV export) |
| Administrator | List, add and update students, unlock locked accounts, view any student's transcript, produce a class report |

Security: passwords are stored as salted PBKDF2 hashes, an account is locked after 3 failed logins, and every action checks the user's role.

## Requirements
Python 3.9 or later. No extra packages are needed (standard library only).

## Setup and use
```
python seed_data.py     # creates the demo database (run once)
python app.py           # starts the program
```

Demo accounts (testing only, change them in a real system):

| Username | Password | Role |
|---|---|---|
| admin | Admin@2026 | Administrator |
| lecturer1 | Lecturer@2026 | Lecturer |
| student1 to student4 | Student@2026 | Student |

To upload grades, give the program a CSV file with the columns `student_number,module_code,mark`, for example:
```
student_number,module_code,mark
S003,COM103,74
S004,COM101,41
```

## Project structure
| File | Purpose |
|---|---|
| `app.py` | User interface: login and the menus for each role |
| `auth.py` | Password hashing, login, account lock-out, role checks |
| `students.py` | Student profile management |
| `grades.py` | Recording, uploading and viewing grades |
| `reports.py` | Transcript and class report, CSV export |
| `database.py` | SQLite connection and table definitions |
| `seed_data.py` | Creates the demo data |
| `tests/` | Automated unit tests |
| `docs/` | Requirements, flowcharts and the architecture diagram |

## Running the tests
```
python -m unittest discover -s tests -t .
```

## Git workflow
`main` holds the stable code. Each feature was built on its own branch (`login-feature`, `grades-and-reports-feature`) and merged into `main` with a merge commit after it worked.

## Limitations and future work
Command-line interface only; passwords for new users are typed by an administrator; no password change screen yet; a web interface could be added on top of the same modules.
