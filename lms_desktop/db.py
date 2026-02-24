
import pymysql
import pymysql.cursors

# ── Configure your MySQL credentials here ─────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "root",   # ← CHANGE THIS
    "database": "LMS",
    "charset":  "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}


def get_connection():
    
    return pymysql.connect(**DB_CONFIG)


def test_connection():
    
    try:
        conn = get_connection()
        conn.close()
        return True
    except Exception:
        return False
