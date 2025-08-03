import sqlite3
import threading
from flask import current_app

local_storage = threading.local()

def get_db():
    """Get thread-local database connection"""
    if not hasattr(local_storage, 'db'):
        local_storage.db = sqlite3.connect(
            current_app.config['DATABASE'],
            check_same_thread=False
        )
        local_storage.db.row_factory = sqlite3.Row
    return local_storage.db

def init_db(app):
    """Initialize database tables"""
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS url_mappings (
                short_code TEXT PRIMARY KEY,
                original_url TEXT NOT NULL,
                clicks INTEGER DEFAULT 0,
                created_at TIMESTAMP NOT NULL
            )
        ''')
        db.commit()