import sqlite3, json

DB_PATH = 'animals.db'

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS animals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                image_path TEXT,
                feature_vector TEXT
            )
        """)
        conn.commit()

def add_animal(name, image_path, feature_vector):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO animals
            (name, image_path, feature_vector)
            VALUES (?, ?, ?)
        """, (
            name,
            image_path,
            json.dumps(feature_vector)
        ))
        conn.commit()

def get_all_animals():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM animals")
        rows = cur.fetchall()
    return rows
