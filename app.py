from functools import wraps
from pathlib import Path
import os
import sqlite3

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "registration.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "sprint-2-course-registration-demonstration-key"
)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def column_exists(db, table_name, column_name):
    columns = db.execute(f"PRAGMA table_info({table_name})").fetchall()
    return any(column[1] == column_name for column in columns)


def add_column_if_missing(db, table_name, column_definition):
    column_name = column_definition.split()[0]
    if not column_exists(db, table_name, column_name):
        db.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_definition}")


def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            major TEXT DEFAULT 'Information Systems',
            classification TEXT DEFAULT 'Senior',
            advisor_name TEXT DEFAULT 'Dr. Renee Morgan'
        );

        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            department TEXT NOT NULL,
            instructor TEXT NOT NULL,
            capacity INTEGER NOT NULL CHECK(capacity > 0),
            credits INTEGER DEFAULT 3,
            meeting_days TEXT DEFAULT 'TBA',
            meeting_time TEXT DEFAULT 'TBA',
            location TEXT DEFAULT 'TBA',
            description TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(student_id, course_id),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS advisors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            office TEXT NOT NULL,
            office_hours TEXT NOT NULL,
            specialization TEXT NOT NULL
        );
        """
    )

    # Safe migration for users upgrading from the original Sprint 2 package.
    add_column_if_missing(db, "students", "major TEXT DEFAULT 'Information Systems'")
    add_column_if_missing(db, "students", "classification TEXT DEFAULT 'Senior'")
    add_column_if_missing(db, "students", "advisor_name TEXT DEFAULT 'Dr. Renee Morgan'")
    add_column_if_missing(db, "courses", "credits INTEGER DEFAULT 3")
    add_column_if_missing(db, "courses", "meeting_days TEXT DEFAULT 'TBA'")
    add_column_if_missing(db, "courses", "meeting_time TEXT DEFAULT 'TBA'")
    add_column_if_missing(db, "courses", "location TEXT DEFAULT 'TBA'")
    add_column_if_missing(db, "courses", "description TEXT DEFAULT ''")

    student = db.execute(
        "SELECT id FROM students WHERE student_number = ?", ("V00999999",)
    ).fetchone()
    if student is None:
        db.execute(
            """
            INSERT INTO students
            (student_number, name, email, password_hash, major, classification, advisor_name)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "V00999999",
                "Charlotte Neme",
                "student@vcu.edu",
                generate_password_hash("Sprint2Demo!"),
                "Information Systems",
                "Senior",
                "Dr. Renee Morgan",
            ),
        )

    sample_courses = [
        ("INFO 320", "Database Systems", "INFO", "Dr. Renee Morgan", 25, 3, "Mon/Wed", "10:00–11:15 AM", "Snead Hall 301", "Relational database design, SQL, normalization, transactions, and data integrity."),
        ("INFO 350", "Systems Analysis and Design", "INFO", "Prof. Jordan Ellis", 30, 3, "Tue/Thu", "1:00–2:15 PM", "Snead Hall 214", "Requirements analysis, process modeling, solution design, and stakeholder communication."),
        ("INFO 465", "Intelligent Systems", "INFO", "Dr. Maya Carter", 20, 3, "Mon/Wed", "2:00–3:15 PM", "Snead Hall 402", "Applied artificial intelligence, intelligent agents, APIs, and responsible system integration."),
        ("CMSC 255", "Introduction to Programming", "CMSC", "Prof. Devin Williams", 28, 4, "Tue/Thu", "9:30–10:45 AM", "Engineering East 123", "Programming fundamentals, problem solving, control structures, and software testing."),
        ("MKTG 301", "Marketing Principles", "MKTG", "Dr. Taylor Reed", 35, 3, "Mon/Wed", "12:00–1:15 PM", "Snead Hall 112", "Customer value, segmentation, positioning, pricing, promotion, and market strategy."),
        ("INFO 361", "Information Systems Project Management", "INFO", "Prof. Ibrahim Grant", 24, 3, "Tue/Thu", "3:30–4:45 PM", "Snead Hall 305", "Agile planning, scope, risk, scheduling, teamwork, and project delivery."),
        ("INFO 370", "Data Communications", "INFO", "Dr. Asher Simpson", 22, 3, "Mon/Wed", "4:00–5:15 PM", "Snead Hall 208", "Network architecture, protocols, cloud connectivity, security, and troubleshooting."),
        ("ACCT 303", "Intermediate Accounting", "ACCT", "Prof. Naomi Brooks", 32, 3, "Tue/Thu", "11:00 AM–12:15 PM", "Snead Hall 118", "Financial reporting, revenue recognition, assets, liabilities, and professional judgment."),
    ]
    for course in sample_courses:
        db.execute(
            """
            INSERT OR IGNORE INTO courses
            (course_code, title, department, instructor, capacity, credits,
             meeting_days, meeting_time, location, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            course,
        )
        db.execute(
            """
            UPDATE courses
            SET title=?, department=?, instructor=?, capacity=?, credits=?,
                meeting_days=?, meeting_time=?, location=?, description=?
            WHERE course_code=?
            """,
            (course[1], course[2], course[3], course[4], course[5], course[6],
             course[7], course[8], course[9], course[0]),
        )

    sample_advisors = [
        ("Dr. Renee Morgan", "Information Systems", "rmorgan@vcu.edu", "Snead Hall 311", "Mon/Wed 1:00–3:00 PM", "Degree planning, graduation checks, and information systems careers"),
        ("Prof. Jordan Ellis", "Computer Science", "jellis@vcu.edu", "Engineering East 224", "Tue/Thu 10:00 AM–12:00 PM", "Programming pathways, transfer credit, and technical electives"),
        ("Dr. Maya Carter", "Business", "mcarter@vcu.edu", "Snead Hall 410", "Wednesday 9:00 AM–12:00 PM", "Business minors, internships, and interdisciplinary programs"),
        ("Ms. Alana Price", "University Advising", "aprice@vcu.edu", "Hibbs Hall 101", "Mon–Fri 9:00 AM–4:00 PM", "Academic standing, major exploration, and student success referrals"),
    ]
    for advisor in sample_advisors:
        db.execute(
            """
            INSERT OR IGNORE INTO advisors
            (name, department, email, office, office_hours, specialization)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            advisor,
        )

    db.commit()
    db.close()


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if "student_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


def current_student():
    return get_db().execute(
        "SELECT * FROM students WHERE id = ?", (session["student_id"],)
    ).fetchone()


@app.route("/", methods=["GET", "POST"])
def login():
    if "student_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        student_number = request.form.get("student_number", "").strip()
        password = request.form.get("password", "")
        student = get_db().execute(
            "SELECT * FROM students WHERE student_number = ?", (student_number,)
        ).fetchone()

        if student is None or not check_password_hash(student["password_hash"], password):
            flash("Invalid student number or password.", "error")
        else:
            session.clear()
            session["student_id"] = student["id"]
            session["student_name"] = student["name"]
            flash(f'Welcome back, {student["name"]}.', "success")
            return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    student = current_student()
    metrics = db.execute(
        """
        SELECT COUNT(r.id) AS registered_courses,
               COALESCE(SUM(c.credits), 0) AS registered_credits
        FROM registrations r
        JOIN courses c ON c.id = r.course_id
        WHERE r.student_id = ?
        """,
        (session["student_id"],),
    ).fetchone()
    available_courses = db.execute(
        "SELECT COUNT(*) AS total FROM courses"
    ).fetchone()["total"]
    recent = db.execute(
        """
        SELECT c.course_code, c.title, c.meeting_days, c.meeting_time
        FROM registrations r
        JOIN courses c ON c.id = r.course_id
        WHERE r.student_id = ?
        ORDER BY r.registered_at DESC LIMIT 3
        """,
        (session["student_id"],),
    ).fetchall()
    return render_template(
        "dashboard.html",
        student=student,
        metrics=metrics,
        available_courses=available_courses,
        recent=recent,
    )


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/courses")
@login_required
def courses():
    search = request.args.get("search", "").strip()
    department = request.args.get("department", "").strip()

    query = """
        SELECT c.*,
               COUNT(r.id) AS enrolled,
               c.capacity - COUNT(r.id) AS seats_remaining,
               EXISTS(
                   SELECT 1 FROM registrations myr
                   WHERE myr.course_id = c.id AND myr.student_id = ?
               ) AS is_registered
        FROM courses c
        LEFT JOIN registrations r ON r.course_id = c.id
        WHERE 1=1
    """
    params = [session["student_id"]]

    if search:
        query += " AND (c.course_code LIKE ? OR c.title LIKE ? OR c.instructor LIKE ?)"
        like = f"%{search}%"
        params.extend([like, like, like])

    if department:
        query += " AND c.department = ?"
        params.append(department)

    query += " GROUP BY c.id ORDER BY c.course_code"

    course_rows = get_db().execute(query, params).fetchall()
    departments = get_db().execute(
        "SELECT DISTINCT department FROM courses ORDER BY department"
    ).fetchall()
    return render_template(
        "courses.html",
        courses=course_rows,
        departments=departments,
        search=search,
        selected_department=department,
    )


@app.post("/register/<int:course_id>")
@login_required
def register(course_id):
    db = get_db()
    course = db.execute(
        """
        SELECT c.*, COUNT(r.id) AS enrolled
        FROM courses c
        LEFT JOIN registrations r ON r.course_id = c.id
        WHERE c.id = ?
        GROUP BY c.id
        """,
        (course_id,),
    ).fetchone()

    if course is None:
        flash("Course not found.", "error")
    elif course["enrolled"] >= course["capacity"]:
        flash("This course is full.", "error")
    else:
        try:
            db.execute(
                "INSERT INTO registrations (student_id, course_id) VALUES (?, ?)",
                (session["student_id"], course_id),
            )
            db.commit()
            flash(
                f'Registration confirmed: {course["course_code"]} — {course["title"]}.',
                "success",
            )
            return redirect(url_for("confirmation", course_id=course_id))
        except sqlite3.IntegrityError:
            flash("You are already registered for this course.", "error")

    return redirect(url_for("courses"))


@app.route("/confirmation/<int:course_id>")
@login_required
def confirmation(course_id):
    course = get_db().execute(
        """
        SELECT c.*, r.registered_at
        FROM registrations r
        JOIN courses c ON c.id = r.course_id
        WHERE r.student_id = ? AND r.course_id = ?
        """,
        (session["student_id"], course_id),
    ).fetchone()
    if course is None:
        flash("Registration confirmation was not found.", "error")
        return redirect(url_for("courses"))
    return render_template("confirmation.html", course=course)


@app.route("/schedule")
@login_required
def schedule():
    registrations = get_db().execute(
        """
        SELECT r.id AS registration_id, r.registered_at,
               c.id AS course_id, c.course_code, c.title, c.credits,
               c.department, c.instructor, c.meeting_days,
               c.meeting_time, c.location
        FROM registrations r
        JOIN courses c ON c.id = r.course_id
        WHERE r.student_id = ?
        ORDER BY c.course_code
        """,
        (session["student_id"],),
    ).fetchall()
    total_credits = sum(item["credits"] for item in registrations)
    return render_template(
        "schedule.html", registrations=registrations, total_credits=total_credits
    )


@app.post("/drop/<int:course_id>")
@login_required
def drop(course_id):
    db = get_db()
    registration = db.execute(
        """
        SELECT c.course_code, c.title
        FROM registrations r
        JOIN courses c ON c.id = r.course_id
        WHERE r.student_id = ? AND r.course_id = ?
        """,
        (session["student_id"], course_id),
    ).fetchone()

    if registration is None:
        flash("Registration not found.", "error")
    else:
        db.execute(
            "DELETE FROM registrations WHERE student_id = ? AND course_id = ?",
            (session["student_id"], course_id),
        )
        db.commit()
        flash(
            f'{registration["course_code"]} — {registration["title"]} was dropped.',
            "success",
        )
    return redirect(url_for("schedule"))


@app.route("/advisors")
@login_required
def advisors():
    search = request.args.get("search", "").strip()
    query = "SELECT * FROM advisors WHERE 1=1"
    params = []
    if search:
        like = f"%{search}%"
        query += " AND (name LIKE ? OR department LIKE ? OR specialization LIKE ?)"
        params.extend([like, like, like])
    query += " ORDER BY department, name"
    advisor_rows = get_db().execute(query, params).fetchall()
    return render_template("advisors.html", advisors=advisor_rows, search=search)


@app.route("/profile")
@login_required
def profile():
    student = current_student()
    metrics = get_db().execute(
        """
        SELECT COUNT(r.id) AS registered_courses,
               COALESCE(SUM(c.credits), 0) AS registered_credits
        FROM registrations r
        JOIN courses c ON c.id = r.course_id
        WHERE r.student_id = ?
        """,
        (session["student_id"],),
    ).fetchone()
    return render_template("profile.html", student=student, metrics=metrics)


@app.route("/admin")
@login_required
def admin():
    registrations = get_db().execute(
        """
        SELECT s.student_number, s.name, s.email, c.course_code, c.title,
               c.instructor, r.registered_at
        FROM registrations r
        JOIN students s ON s.id = r.student_id
        JOIN courses c ON c.id = r.course_id
        ORDER BY r.registered_at DESC
        """
    ).fetchall()
    totals = get_db().execute(
        """
        SELECT (SELECT COUNT(*) FROM students) AS students,
               (SELECT COUNT(*) FROM courses) AS courses,
               (SELECT COUNT(*) FROM registrations) AS registrations
        """
    ).fetchone()
    return render_template("admin.html", registrations=registrations, totals=totals)


@app.route("/database-proof")
@login_required
def database_proof():
    registrations = get_db().execute(
        """
        SELECT s.student_number, s.name, c.course_code, c.title, r.registered_at
        FROM registrations r
        JOIN students s ON s.id = r.student_id
        JOIN courses c ON c.id = r.course_id
        ORDER BY r.registered_at DESC
        """
    ).fetchall()
    table_counts = get_db().execute(
        """
        SELECT (SELECT COUNT(*) FROM students) AS students,
               (SELECT COUNT(*) FROM courses) AS courses,
               (SELECT COUNT(*) FROM advisors) AS advisors,
               (SELECT COUNT(*) FROM registrations) AS registrations
        """
    ).fetchone()
    return render_template(
        "database_proof.html",
        registrations=registrations,
        table_counts=table_counts,
        database_name=DATABASE.name,
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
