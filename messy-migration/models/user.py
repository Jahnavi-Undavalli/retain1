from werkzeug.security import generate_password_hash, check_password_hash
from utils.database import get_db_connection
import sqlite3

class User:
    def __init__(self, id, name, email, password_hash):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = password_hash

    @classmethod
    def get_all(cls):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email, password FROM users")
            return [cls(*row) for row in cursor.fetchall()]
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, user_id):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email, password FROM users WHERE id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            return cls(*row) if row else None
        finally:
            conn.close()

    @classmethod
    def get_by_email(cls, email):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email, password FROM users WHERE email = ?",
                (email,)
            )
            row = cursor.fetchone()
            return cls(*row) if row else None
        finally:
            conn.close()

    @classmethod
    def create(cls, name, email, password):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            password_hash = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, password_hash)
            )
            conn.commit()
            return cls.get_by_id(cursor.lastrowid)
        finally:
            conn.close()

    def update(self, data):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            updates = []
            params = []
            
            if 'name' in data:
                updates.append("name = ?")
                params.append(data['name'])
            if 'email' in data:
                updates.append("email = ?")
                params.append(data['email'])
            
            if not updates:
                return self
                
            query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
            params.append(self.id)
            
            cursor.execute(query, params)
            conn.commit()
            return self.__class__.get_by_id(self.id)
        finally:
            conn.close()

    def delete(self):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (self.id,))
            conn.commit()
        finally:
            conn.close()

    @classmethod
    def search_by_name(cls, name):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email, password FROM users WHERE name LIKE ?",
                (f"%{name}%",)
            )
            return [cls(*row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email
        }

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    @classmethod
    def get_db_connection(cls):
        """Get a database connection (for testing)"""
        from utils.database import get_db_connection
        return get_db_connection()