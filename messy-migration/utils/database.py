import sqlite3
from config import DATABASE

def get_db_connection():
    """Create and return a new database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with schema and sample data"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        ''')
        
        # Insert sample data (only if table is empty)
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            from werkzeug.security import generate_password_hash
            sample_users = [
                ('John Doe', 'john@example.com', generate_password_hash('password123')),
                ('Jane Smith', 'jane@example.com', generate_password_hash('secret456')),
                ('Bob Johnson', 'bob@example.com', generate_password_hash('qwerty789'))
            ]
            cursor.executemany(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                sample_users
            )
        
        conn.commit()
    finally:
        conn.close()