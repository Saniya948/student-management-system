# User guide: Student Management System

## 1. Who this guide is for
Students, lecturers and administrators of the college. You do not need to know programming.

## 2. Starting the program
1. Open a terminal in the project folder.
2. First time only: `python seed_data.py` creates demo data. (If it says that a database already exists, the data is safe: do not use `--force` unless you want to delete it.)
3. Start the program: `python app.py`
4. Type your username and password. The password is not shown while you type.

Demo accounts (for testing only):

| Username | Password | Role |
|---|---|---|
| admin | Admin@2026 | Administrator |
| lecturer1 | Lecturer@2026 | Lecturer |
| student1 to student4 | Student@2026 | Student |

You have three tries. After three wrong passwords the account is locked, and an administrator must unlock it.

## 3. Students
After login you see:
```
--- Student menu ---
1. View my profile
2. View my results
3. View my transcript
0. Log out
```
- **View my profile:** your student number, name, email, programme and year.
- **View my results:** each module, your mark and the result (Distinction 70 or more, Merit 60 to 69, Pass 40 to 59, Fail below 40).
- **View my transcript:** your profile, all marks and your average mark.
You can only see your own records.

## 4. Lecturers
```
--- Lecturer menu ---
1. List modules
2. Record a grade
3. View module results
4. Upload grades from a CSV file
5. Class report
0. Log out
```
- **Record a grade:** type the student number (for example `S003`; capital letters are not needed), the module code (for example `COM103`) and the mark (0 to 100). If the student already has a mark for that module, it is replaced and the message says "Grade updated".
- **Upload grades from a CSV file:** type the path of the file. The file needs a first line with the column names and then one line per mark:
```
student_number,module_code,mark
S003,COM103,74
S004,COM101,41
```
The program shows how many marks were added, updated and rejected, and the reason for each rejected line (for example "unknown student number"). A wrong line never stops the upload of the others.
- **Class report:** type a module code to see the average, highest and lowest mark, the pass rate and every student. You can export the list to a CSV file named after the module (for example `COM101_report.csv`).

## 5. Administrators
```
--- Admin menu ---
1. List students
2. Add a student
3. Update a student's profile
4. Unlock a user account
5. View a student's transcript
6. Class report
0. Log out
```
- **Add a student:** answer the questions (student number, full name, email, programme, year 1 to 6, username and a password of at least 8 characters). The student can log in at once.
- **Update a student's profile:** type the student number, the field (`full_name`, `email`, `programme` or `year`) and the new value.
- **Unlock a user account:** type the username of a locked account.

## 6. Troubleshooting
| Message or problem | What to do |
|---|---|
| `Invalid username or password (2 attempts left)` | Check the spelling and the capital letters of the password. |
| `This account is locked` | Ask an administrator to unlock it (menu option 4). |
| `No users found. Run python seed_data.py first.` | The database is empty: run `python seed_data.py`. |
| `The database ... already exists and was not changed` | This protects your data. Use `--force` only if you really want to delete everything. |
| `Error: The mark must be between 0 and 100` | Type a number from 0 to 100. |
| `Error: Student not found` / `Module not found` | Check the student number or the module code (menu option 1 lists the modules). |
| `Error: The file cannot be read` | Check the path of the CSV file. |
| `Error: The file needs the columns: ...` | The first line of the CSV file must be `student_number,module_code,mark`. |
| `Error: the database file is damaged` | Restore the database from a backup or run `python seed_data.py --force` (this deletes the data). |
| The program stopped with Ctrl+C | It ends cleanly; start it again. |

## 7. Questions
**Can a student see another student's marks?** No. A student only sees their own records, and the check is made inside the program, not only in the menu.
**Are passwords safe?** Passwords are never stored as text; they are saved as salted hashes.
**Where is the data?** In the file `student_management.db` in the project folder.
