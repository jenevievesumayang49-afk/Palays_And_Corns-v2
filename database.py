import sqlite3
import hashlib
import os
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), "palays_corns.db")
DEFAULT_CSV = os.path.join(os.path.dirname(__file__), "data", "rice_corn_inventory.csv")


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Admin',
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # System settings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT NOT NULL
        )
    """)

    # Agricultural inventory & production dataset table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crop_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Record_ID TEXT UNIQUE,
            Year INTEGER,
            Month INTEGER,
            Region TEXT,
            Crop_Type TEXT,
            Variety TEXT,
            Season TEXT,
            Area_Harvested_Ha REAL,
            Rainfall_mm REAL,
            Avg_Temp_C REAL,
            Fertilizer_Used_Kg REAL,
            Yield_MT REAL,
            Current_Stock_MT REAL,
            Farmgate_Price_PHP REAL,
            Total_Value_PHP REAL,
            Yield_Status TEXT
        )
    """)

    # Seed default admin if none exists
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO users (username, full_name, role, password_hash) VALUES (?, ?, ?, ?)",
            ("admin", "System Administrator", "Super Admin", hash_password("admin123")),
        )

    # Seed default settings
    default_settings = {
        "system_name": "PALAYS & CORNS Management System",
        "currency": "PHP (₱)",
        "low_stock_threshold_mt": "10.0",
        "test_split_ratio": "0.2",
        "random_state": "42",
    }
    for k, v in default_settings.items():
        cursor.execute(
            "INSERT OR IGNORE INTO system_settings (setting_key, setting_value) VALUES (?, ?)",
            (k, v),
        )

    # Seed dataset from CSV if crop_records is empty
    cursor.execute("SELECT COUNT(*) FROM crop_records")
    if cursor.fetchone()[0] == 0 and os.path.exists(DEFAULT_CSV):
        df = pd.read_csv(DEFAULT_CSV)
        df.to_sql("crop_records", conn, if_exists="append", index=False)

    conn.commit()
    conn.close()


def load_dataset() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM crop_records", conn)
    conn.close()
    if "id" in df.columns:
        df = df.drop(columns=["id"])
    return df


def replace_dataset(df: pd.DataFrame):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM crop_records")
    conn.commit()
    df.to_sql("crop_records", conn, if_exists="append", index=False)
    conn.close()


def append_record(record: dict):
    conn = get_connection()
    df = pd.DataFrame([record])
    df.to_sql("crop_records", conn, if_exists="append", index=False)
    conn.close()


def delete_record(record_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM crop_records WHERE Record_ID = ?", (record_id,))
    conn.commit()
    conn.close()


def get_setting(key: str, default: str = "") -> str:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    return row["setting_value"] if row else default


def update_setting(key: str, value: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO system_settings (setting_key, setting_value) VALUES (?, ?)",
        (key, str(value)),
    )
    conn.commit()
    conn.close()
