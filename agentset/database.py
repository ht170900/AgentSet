import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

# Ensure database path is in the backend root directory
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agentset.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Create users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        salt TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # Create sessions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        token TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        expires_at TIMESTAMP NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    
    # Create saved_contexts table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS saved_contexts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        framework TEXT NOT NULL,
        config TEXT NOT NULL,
        result TEXT,
        is_autosave INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    
    conn.commit()
    conn.close()

def create_user(username: str, password_hash: str, salt: str) -> Optional[int]:
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username.strip(), password_hash, salt)
        )
        conn.commit()
        user_id = cursor.lastrowid
        return user_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username.strip(),))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def create_session(user_id: int, token: str, expires_in_days: int = 7) -> str:
    conn = get_db_connection()
    cursor = conn.cursor()
    expires_at = datetime.utcnow() + timedelta(days=expires_in_days)
    cursor.execute(
        "INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
        (token, user_id, expires_at.isoformat())
    )
    conn.commit()
    conn.close()
    return token

def verify_session(token: str) -> Optional[int]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id, expires_at FROM sessions WHERE token = ?",
        (token,)
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    
    expires_at_str = row['expires_at']
    try:
        expires_at = datetime.fromisoformat(expires_at_str)
    except ValueError:
        expires_at = datetime.strptime(expires_at_str.split(".")[0], "%Y-%m-%dT%H:%M:%S")
        
    if expires_at < datetime.utcnow():
        delete_session(token)
        return None
    return row['user_id']

def delete_session(token: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()

def save_context(user_id: int, name: str, framework: str, config: str, result: Optional[str] = None, is_autosave: int = 0) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if is_autosave:
        # Check if autosave already exists for this framework and user
        cursor.execute(
            "SELECT id FROM saved_contexts WHERE user_id = ? AND framework = ? AND is_autosave = 1",
            (user_id, framework)
        )
        row = cursor.fetchone()
        if row:
            cursor.execute(
                "UPDATE saved_contexts SET config = ?, result = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (config, result, row['id'])
            )
            conn.commit()
            context_id = row['id']
            conn.close()
            return context_id
            
    # Otherwise insert new
    cursor.execute(
        "INSERT INTO saved_contexts (user_id, name, framework, config, result, is_autosave) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, name, framework, config, result, is_autosave)
    )
    conn.commit()
    context_id = cursor.lastrowid
    conn.close()
    return context_id

def get_saved_contexts(user_id: int) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM saved_contexts WHERE user_id = ? AND is_autosave = 0 ORDER BY updated_at DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_autosave_context(user_id: int, framework: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM saved_contexts WHERE user_id = ? AND framework = ? AND is_autosave = 1",
        (user_id, framework)
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def delete_context(user_id: int, context_id: int) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM saved_contexts WHERE user_id = ? AND id = ?",
        (user_id, context_id)
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0
