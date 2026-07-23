# RamPath Course Registration Portal — Sprint 2

A working Flask application for the Online Course Registration System. The project demonstrates a real backend, authentication, SQLite persistence, SQL joins, course registration, schedule management, advisor search, and administrative visibility.

## Demo account

- Student number: `V00999999`
- Password: `Sprint2Demo!`

## Run the application

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Open `http://127.0.0.1:5000`.

## Sprint 2 working features

- Backend login with hashed password verification
- Professional student dashboard
- Search and filter course catalog
- Register for courses with capacity and duplicate checks
- Registration confirmation page
- Persistent schedule saved in SQLite
- Drop courses from the database
- Advisor directory and search
- Student profile
- Read-only administrative registration view
- Database Proof page showing table counts and a live SQL JOIN

## Persistence demonstration

1. Register for a course.
2. Open **Database Proof** and show the persisted record.
3. Stop Flask with `Control + C`.
4. Restart with `python3 app.py`.
5. Log in and confirm the course remains in **My Schedule**.

The application stores data in `registration.db`; it does not use localStorage or static sample registrations.
