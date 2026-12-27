# Improvement evaluation: before and after

Starting point: the Student Management System as delivered in LO4 (working, with a first set of tests). Measured with the same tools before and after.

## 1. Measured results
| Dimension | Before improvements (LO4) | After improvements (LO5) |
|---|---|---|
| Automated tests | 34 tests | **76 tests**, all passing |
| Test coverage (coverage.py) | 76% (the menu code was only half tested) | **99%** |
| Known defects | 11 behaviour defects (16 failing checks on the original code; 18 on Windows, where open database files cause two more) and 3 code-quality findings | **0**: every issue has a regression test that passes |
| PEP 8 problems (pycodestyle) | 137 | **0** |
| Functions with a docstring | 34 of 47 (72%), none describing arguments, results or errors | **52 of 52 (100%)**, 24 with Args, Returns or Raises |
| Documentation | README, requirements and diagrams | README, **technical documentation, user guide**, requirements, diagrams, review notes |
| Delivery pipeline | No automated checks | **GitHub Actions** workflow: style check, tests on Python 3.11, 3.12 and 3.13, coverage of at least 90% |
| Code review | Individual development only | **Structured review** (checklist, findings, fixes), my own self-review and a classmate's peer review (see the review notes) |

## 2. Why each improvement matters
| Improvement | Why it matters |
|---|---|
| More tests (including invalid input) | The 34 original tests only covered the normal path, so they did not notice that a bad CSV file crashed the program. Tests that try wrong input find such problems before users do. |
| Coverage measurement | It shows which code no test has run. The menu handlers (54% covered) were the weakest part, and they are the code that users touch. |
| Fixing the review findings | The program no longer crashes on a missing or non-text file, a short CSV row, an invalid year, a duplicate username or a damaged database, and seeding can no longer delete real data by accident. |
| Docstrings and documentation | A new developer (or the author, months later) can understand what each function needs, returns and raises, and a user can solve common problems without help. |
| PEP 8 and one style | The code looks the same everywhere, so reviews are about logic, not layout. |
| Continuous integration | Every push is checked in the same way and in the same clean environment, so a change that breaks the tests or the style is noticed at once, before it is merged. |
| Peer review, self-review and AI suggestion | Trying wrong inputs showed that the email check is weak; an AI suggestion found the Excel CSV problem. |

## 3. What did not change
The features and the menus are the same; the quality work did not add features. One naming change was made for clarity (see the review notes).

## 4. Remaining limitations
No password-change screen, no per-module permission for lecturers, no history of changed marks, command-line interface only.
