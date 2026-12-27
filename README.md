# Student Management System

![Run Tests](https://github.com/YOUR-USERNAME/student-management-system/actions/workflows/ci.yml/badge.svg)

A command-line application for a college to manage student records and give controlled access to academic information. Students, lecturers and administrators log in and see a menu that matches their role.

## Features
| Role | What they can do |
|---|---|
| Student | View own profile, results and transcript |
| Lecturer | List modules, record a grade, upload grades from a CSV file, view module results, produce a class report (with CSV export) |
| Administrator | List, add and update students, unlock locked accounts, view any student's transcript, produce a class report |

Security: passwords are stored as salted PBKDF2 hashes, an account is locked after 3 failed logins, and every restricted action checks the user's role.

## Requirements
Python 3.9 or later. No extra packages are needed to run the program (standard library only).

## Setup and use
```
python seed_data.py     # creates the demo database (run once)
python app.py           # starts the program
```
If a database already exists, `seed_data.py` stops without changing it. Use `python seed_data.py --force` to delete it and start again.

Demo accounts (testing only, change them in a real system):

| Username | Password | Role |
|---|---|---|
| admin | Admin@2026 | Administrator |
| lecturer1 | Lecturer@2026 | Lecturer |
| student1 to student4 | Student@2026 | Student |

## Documentation
- [User guide](docs/user_guide.md): how to use every function and what to do when something goes wrong
- [Technical documentation](docs/technical_documentation.md): architecture, data model, design decisions, testing, CI and how to extend the system
- [Requirements](docs/requirements.md), flowcharts and the architecture diagram in `docs/`
- [Peer review notes](docs/peer_review.md) and [improvement evaluation](docs/improvement_evaluation.md)

## Tests and quality checks
```
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -t . -v                 # 76 tests
coverage run -m unittest discover -s tests -t . && coverage report   # 99% coverage
python -m pycodestyle *.py tests                             # PEP 8 style check
```
The same checks run automatically on GitHub for every push and pull request (`.github/workflows/ci.yml`).

## Project structure
| File | Purpose |
|---|---|
| `app.py` | User interface: login and the menu of each role |
| `auth.py` | Password hashing, login, lock-out, role checks |
| `students.py` | Student profile management |
| `grades.py` | Recording, uploading and viewing grades |
| `reports.py` | Transcript and class report, CSV export |
| `database.py` | SQLite connection and table definitions |
| `seed_data.py` | Creates the demo data |
| `tests/` | Automated tests |
| `docs/` | Documentation, diagrams and review notes |

## Git workflow
`main` holds the stable code. Each improvement was built on its own branch (`login-feature`, `grades-and-reports-feature`, then `feature/ci-workflow`, `feature/tests-and-fixes`, `feature/documentation`, `feature/peer-review`) and merged through a pull request after the checks passed.

## Limitations and future work
Command-line interface only; no password-change screen; lecturers can record marks for any module; no history of changed marks.
