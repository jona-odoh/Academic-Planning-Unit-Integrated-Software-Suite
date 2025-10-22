import sqlite3
import os

DB_NAME = "acadplan.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    # If DB exists and you want a fresh start, uncomment this line:
    # if os.path.exists(DB_NAME): os.remove(DB_NAME)

    conn = get_connection()
    cur = conn.cursor()

    # Users table (very simple for demo)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT CHECK(role IN ('admin','staff')) NOT NULL
    )
    """)

    # Courses table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT UNIQUE,
        course_title TEXT,
        unit INTEGER DEFAULT 0
    )
    """)

    # Timetable table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS timetable (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT,
        course_title TEXT,
        day TEXT,
        start_time TEXT,
        end_time TEXT,
        venue TEXT
    )
    """)

    # Exam schedule table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_schedule (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT,
        course_title TEXT,
        date TEXT,
        time TEXT,
        venue TEXT
    )
    """)

    # Seed default admin if not exists
    cur.execute("SELECT id FROM users WHERE username = ?", ("admin",))
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                    ("admin", "admin123", "admin"))

    # Seed sample courses if table empty
    cur.execute("SELECT COUNT(*) FROM courses")
    if cur.fetchone()[0] == 0:
        sample_courses = [
            ("CSC101", "Introduction to Computer Science", 3),
            ("MTH101", "Calculus I", 3),
            ("ENG101", "English Composition", 2),
            ("PHY101", "General Physics I", 3),
        ]
        cur.executemany("INSERT INTO courses (course_code, course_title, unit) VALUES (?, ?, ?)",
                        sample_courses)

    conn.commit()
    conn.close()
