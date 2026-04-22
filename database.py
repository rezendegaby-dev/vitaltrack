import sqlite3

DB_PATH = "vitaltrack.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            height_cm REAL NOT NULL,
            age INTEGER DEFAULT 25,
            sex TEXT DEFAULT 'No especificado',
            activity_level TEXT DEFAULT 'Sedentario',
            diet_pref TEXT DEFAULT 'Sin preferencia',
            target_weight REAL DEFAULT NULL,
            target_weeks INTEGER DEFAULT 12,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migración: agregar columnas nuevas si ya existe la tabla sin ellas
    new_columns = [
        ("age", "INTEGER DEFAULT 25"),
        ("sex", "TEXT DEFAULT 'No especificado'"),
        ("activity_level", "TEXT DEFAULT 'Sedentario'"),
        ("diet_pref", "TEXT DEFAULT 'Sin preferencia'"),
        ("target_weight", "REAL DEFAULT NULL"),
        ("target_weeks", "INTEGER DEFAULT 12"),
    ]
    for col_name, col_def in new_columns:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")
        except Exception:
            pass  # La columna ya existe

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS weight_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            weight REAL NOT NULL,
            bmi REAL NOT NULL,
            notes TEXT DEFAULT '',
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def create_user(username, email, password_hash, height_cm,
                age=25, sex="No especificado", activity_level="Sedentario",
                diet_pref="Sin preferencia", target_weight=None, target_weeks=12):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users
        (username, email, password_hash, height_cm, age, sex, activity_level, diet_pref, target_weight, target_weeks)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (username, email, password_hash, height_cm, age, sex, activity_level, diet_pref, target_weight, target_weeks))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id


def get_user_by_username(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_email(email):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_goal(user_id, target_weight, target_weeks):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET target_weight = ?, target_weeks = ? WHERE id = ?",
        (target_weight, target_weeks, user_id)
    )
    conn.commit()
    conn.close()


def update_user_profile(user_id, age, sex, activity_level, diet_pref, height_cm, target_weight, target_weeks):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users SET age=?, sex=?, activity_level=?, diet_pref=?, height_cm=?,
        target_weight=?, target_weeks=? WHERE id=?
    """, (age, sex, activity_level, diet_pref, height_cm, target_weight, target_weeks, user_id))
    conn.commit()
    conn.close()


def add_record(user_id, weight, bmi, notes=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO weight_records (user_id, weight, bmi, notes) VALUES (?, ?, ?, ?)",
        (user_id, weight, bmi, notes)
    )
    conn.commit()
    conn.close()


def get_user_records(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, user_id, weight, bmi, notes, recorded_at FROM weight_records WHERE user_id = ? ORDER BY recorded_at ASC",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [tuple(row) for row in rows]


def delete_record(record_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM weight_records WHERE id = ? AND user_id = ?", (record_id, user_id))
    conn.commit()
    conn.close()
