# Requirements document: Student Management System

## Project background
A college needs a system to manage student records and to give students, lecturers and administrators controlled access to academic information. At present records are kept in separate spreadsheets, which are slow to search, easy to change by mistake and hard to protect.

## Target users
| User | Role in the system | Expectations |
|---|---|---|
| Student | Views own profile, results and transcript | Quick access, only to own data |
| Lecturer | Records grades (one by one or from a CSV file), views module results, produces class reports | Fast entry, protection against wrong marks |
| Administrator | Manages student profiles and accounts, views any transcript | Full control, simple screens |

## Constraints
- Limited development time (the first version covers the high-priority requirements)
- Secure handling of student data
- Simple, easy-to-use interface

## Requirements
| ID | Requirement | Type | Priority |
|---|---|---|---|
| FR01 | Users can log in with a username and password | Functional | High |
| FR02 | After login each user sees a menu for their role (student, lecturer or administrator) | Functional | High |
| FR03 | Administrators can add, view and update student profiles | Functional | High |
| FR04 | Lecturers can record grades, one at a time or from a CSV file | Functional | High |
| FR05 | Students can view their own results | Functional | High |
| FR06 | The system can generate a student transcript and a class report for a module, with CSV export of the class report | Functional | Medium |
| FR07 | Administrators can unlock an account that was locked after failed logins | Functional | Medium |
| NFR01 | Secure authentication: passwords stored only as salted hashes, and an account is locked after 3 failed attempts | Non-Functional | High |
| NFR02 | Access control: a student can see only their own records, and only lecturers can record grades | Non-Functional | High |
| NFR03 | Data integrity: marks must be between 0 and 100 and each student has one mark per module | Non-Functional | High |
| NFR04 | System response within 2 seconds for every action | Non-Functional | Medium |
| NFR05 | Usability: simple numbered menus and clear error messages | Non-Functional | Medium |
| NFR06 | Reliability: data is kept in a database file, and invalid input never crashes the program | Non-Functional | Medium |
| NFR07 | Maintainability: modular code with documentation and automated tests | Non-Functional | Medium |
| NFR08 | Portability: Python 3.9 or later, standard library only | Non-Functional | Low |
