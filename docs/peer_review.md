# Code review notes

## 1. Review checklist (from the session)
- [ ] Are variable and function names clear?
- [ ] Is any logic duplicated and could be refactored?
- [ ] Is error handling missing for edge cases?
- [ ] Is the formatting and style consistent?
- [ ] Does the software meet all its requirements?
- [ ] Is it easy to modify and test?

How to write feedback: **identify the issue**, **explain the impact**, **suggest a fix**, keep it constructive (say "we could improve this by..."), and **acknowledge strengths** first.

## 2. Review round 1: self-review with automated tools (first round)
This round was done by the author with help from an AI assistant and tools (coverage.py and pycodestyle). It is **not** a peer review.

### Strengths
- Clear three-layer structure: the menus only call the logic modules.
- Safe SQL (placeholders) and salted password hashes.
- Database rules (`CHECK`, `UNIQUE`, foreign keys) protect the data as well as the code.
- A first suite of 34 tests existed.

### Findings
| # | Issue (identify) | Impact | Fix | Status |
|---|---|---|---|---|
| 1 | A missing CSV file during the grade upload ends the program with a traceback | A lecturer's typing mistake crashes the program | Convert file errors to `ValueError`; the menu shows `Error: ...` | Fixed |
| 2 | A CSV row with missing values crashes the upload (`None.strip()`) | One bad line stops all the marks | Reject the row with its line number and continue | Fixed |
| 3 | A non-text file gives a technical message about `utf-8` | The user cannot understand it | Message "The file is not a text (CSV) file" | Fixed |
| 4 | `update_student` accepts any year (for example 99) | Wrong data in the database | One shared `_check_year` for add and update | Fixed |
| 5 | Student number lookup is case-sensitive (`s001` is not found) | Poor usability | Normalise with `strip().upper()` | Fixed |
| 6 | Duplicate username gives a raw database error | Unclear message | Clear `ValueError` | Fixed |
| 7 | Mark for an unknown student gives a raw database error | Unclear message | Clear `ValueError` | Fixed |
| 8 | Export to an unwritable path crashes | Traceback in the menu | `ValueError` with a clear message | Fixed |
| 9 | `seed_data.py` silently deletes an existing database | Loss of real data | Stops unless `--force` is given | Fixed |
| 10 | Ctrl+C or end of input shows a traceback | Unprofessional ending | Clean "Goodbye" | Fixed |
| 11 | A damaged database file shows a traceback | Confusing | Clear message and exit code 1 | Fixed |
| 12 | `admin_list_students` and `lecturer_module_results` are also used by other roles | Misleading names | Renamed to `staff_list_students` and `staff_module_results` | Fixed |
| 13 | Year and email checks written separately | Duplicated logic | Helpers `_check_year` and `_check_email` | Fixed |
| 14 | 137 PEP 8 problems and most functions without argument documentation | Harder to read and maintain | Formatted with black (79 characters) and Google-style docstrings | Fixed |

### Suggestions not applied (future work)
Password-change screen; asking for the password twice when adding a student; lecturers limited to their own modules; a history of changed marks.

## 3. Peer review by a classmate
Reviewer: a classmate (name withheld at their request). Date: 27 December 2026.

| Question | Classmate's comment |
|---|---|
| Good thing | The system is easy to use and has separate menus for lecturers and admins. |
| Hard to understand | The CSV upload function because it has several steps for checking and saving data. |
| Wrong input tried | I entered an invalid email address (@). |
| What happened | The system accepted it and displayed "Profile updated." |
| Would improve | I would add stronger input validation for email addresses. |
| Why | It would prevent users from saving incorrect email addresses and keep student records accurate. |

**My response:** I agree. The email weakness also appears in my self-review. I have not changed it yet, so it is listed as future work.

Separately, an AI assistant (Claude) suggested reading CSV files with `utf-8-sig` so that files saved by Excel are accepted. I applied this (commit `Apply review: accept CSV files saved by Excel`). It was not the classmate's suggestion.

## 4. Self-review by Saniya
This is my own review, not a peer review. An AI assistant suggested some of the inputs to test.

| Question | My answer |
|---|---|
| Good thing | The code checks inputs before saving, which helps prevent incorrect data. |
| Hard to understand | The record_grade() function, because it uses SQL commands to add and update marks. |
| Wrong input I tried | I entered a mark of 150. The app showed an error saying the mark must be between 0 and 100. |
| I would improve | I would improve the email validation so that it rejects invalid email addresses. |
| Why | The app accepted "@" as an email address and displayed "Profile updated." It should check that the email address is valid before saving it. |
| Status | Future work |