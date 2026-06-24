"""
Database Module - SQLite with Password History
"""
import sqlite3
import time
import os
from config import DATABASE_PATH

class Database:
    def __init__(self, db_path=None):
        self.db_path = db_path or DATABASE_PATH
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initialize database with all tables."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT,
                totp_secret TEXT,
                failed_attempts INTEGER DEFAULT 0,
                locked_until REAL DEFAULT 0,
                created_at REAL DEFAULT 0,
                last_login REAL DEFAULT 0
            )
        """)

        # Password history table (NEW)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS password_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                changed_at REAL DEFAULT 0,
                FOREIGN KEY (username) REFERENCES users(username)
            )
        """)

        conn.commit()
        conn.close()

    def add_user(self, username, password_hash, totp_secret=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash, totp_secret, created_at) VALUES (?, ?, ?, ?)",
            (username, password_hash, totp_secret, time.time())
        )
        conn.commit()
        conn.close()

    def get_user(self, username):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def list_users(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT username, created_at, last_login FROM users")
        rows = cursor.fetchall()
        conn.close()
        return [(r["username"], r["created_at"], r["last_login"]) for r in rows]

    def update_failed_attempts(self, username, count):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET failed_attempts = ? WHERE username = ?", (count, username))
        conn.commit()
        conn.close()

    def update_lockout(self, username, lock_time):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET locked_until = ? WHERE username = ?", (lock_time, username))
        conn.commit()
        conn.close()

    def update_last_login(self, username):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET last_login = ? WHERE username = ?", (time.time(), username))
        conn.commit()
        conn.close()

    def update_password(self, username, new_hash):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (new_hash, username))
        conn.commit()
        conn.close()

    # Password history methods (NEW)
    def add_password_history(self, username, password_hash):
        """Store old password hash in history."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO password_history (username, password_hash, changed_at) VALUES (?, ?, ?)",
            (username, password_hash, time.time())
        )
        conn.commit()
        conn.close()

    def get_password_history(self, username):
        """Get all password hashes for a user."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT password_hash FROM password_history WHERE username = ? ORDER BY changed_at",
            (username,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [r["password_hash"] for r in rows]