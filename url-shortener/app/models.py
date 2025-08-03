# TODO: Implement your data models here
# Consider what data structures you'll need for:
# - Storing URL mappings
# - Tracking click counts
# - Managing URL metadatafrom datetime import datetime

class UrlMapping:
    @staticmethod
    def create(db, short_code, original_url, created_at):
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO url_mappings VALUES (?, ?, ?, ?)",
            (short_code, original_url, 0, created_at)
        )
        db.commit()

    @staticmethod
    def get(db, short_code):
        cursor = db.cursor()
        cursor.execute(
            "SELECT * FROM url_mappings WHERE short_code = ?",
            (short_code,)
        )
        return cursor.fetchone()

    @staticmethod
    def increment_clicks(db, short_code):
        cursor = db.cursor()
        cursor.execute(
            "UPDATE url_mappings SET clicks = clicks + 1 WHERE short_code = ?",
            (short_code,)
        )
        db.commit()