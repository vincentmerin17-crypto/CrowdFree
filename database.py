import sqlite3

DB_NAME = "crowdfree.db"

def get_db():
    db = sqlite3.connect(DB_NAME)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS counters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        rate REAL NOT NULL,
        is_open INTEGER NOT NULL DEFAULT 1
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS tokens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        counter_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'waiting',
        FOREIGN KEY(counter_id) REFERENCES counters(id)
    )""")
    count = db.execute("SELECT COUNT(*) FROM counters").fetchone()[0]
    if count == 0:
        db.executemany("INSERT INTO counters(name, rate) VALUES (?, ?)",
                       [("Counter A", 2.0), ("Counter B", 1.5), ("Counter C", 2.5)])
    db.commit()
    db.close()
