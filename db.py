import sqlite3

DB_NAME = "training.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS training_day (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT UNIQUE,
            week INTEGER,
            year INTEGER,

            wu_type TEXT,
            wu_value REAL,
            wu_pace REAL,

            series_count INTEGER,
            work_type TEXT,
            work_value REAL,
            work_pace REAL,
            rest_type TEXT,
            rest_value REAL,
            rest_pace REAL,

            cd_value REAL
        )
    """)

    conn.commit()
    conn.close()


def get_week_data(week, year):
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute(
        "SELECT * FROM training_day WHERE week=? AND year=?",
        (week, year),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def upsert_training_day(data):
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        INSERT OR REPLACE INTO training_day (
            date, week, year,
            wu_type, wu_value, wu_pace,
            series_count, work_type, work_value, work_pace,
            rest_type, rest_value, rest_pace,
            cd_value
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()
