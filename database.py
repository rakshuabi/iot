import sqlite3

def connect():
    return sqlite3.connect("database.db")

def create_tables():
    db = connect()
    cur = db.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        regno TEXT PRIMARY KEY,
        name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        regno TEXT,
        name TEXT,
        hour TEXT,
        datetime TEXT,
        confidence REAL,
        status TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS admin(
        username TEXT,
        password TEXT
    )
    """)

    cur.execute("INSERT OR IGNORE INTO admin VALUES('admin','admin')")

    db.commit()
    db.close()
