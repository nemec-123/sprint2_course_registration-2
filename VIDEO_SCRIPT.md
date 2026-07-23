# Sprint 2 Product Review Video Script

## Opening
Hello, we are presenting our Sprint 2 Product Review for the Online Course Registration System. Our Sprint Goal was to move beyond static interface screens and deliver a working application that connects the user interface, server-side logic, and a persistent relational database.

## Accomplishments
During Sprint 2, we completed student authentication, database-driven course search, course registration, schedule viewing, course withdrawal, seat tracking, and persistence verification. These features support the product vision by allowing a student to complete real registration tasks instead of only navigating prototype pages.

## Live Demonstration
1. Show Terminal with the Flask server running.
2. Open the login page.
3. First enter an incorrect password to demonstrate validation.
4. Log in with V00999999 and Sprint2Demo!.
5. Search for INFO and explain that the results come from the courses table.
6. Filter by the INFO department.
7. Register for a course.
8. Open My Schedule and show the new registration.
9. Refresh the page to show that the data remains.
10. Open Database Proof and explain that the page uses a SQL JOIN across students, courses, and registrations.
11. Return to My Schedule and drop the course.
12. Return to Database Proof and show that the registration record was removed.
13. Register again, stop the server, restart it, and reopen the schedule to prove persistent storage.

## Challenges and Resolutions
Our main challenge was connecting the interface to server-side database operations. We solved this by implementing and testing each transaction separately: reading courses, inserting registrations, retrieving a student schedule, and deleting registrations. We also used database constraints to prevent duplicate registrations and foreign keys to protect data integrity.

A second challenge was proving that the application did not rely on browser storage or hard-coded registration data. We addressed this by placing all student, course, and registration records in SQLite and adding a database verification view that displays data returned by relational queries.

## Closing
The completed Sprint 2 increment satisfies the working-software requirement because the demonstrated features run through a Flask backend and use SQLite for persistent storage. The data remains after refreshing the page and restarting the application.
