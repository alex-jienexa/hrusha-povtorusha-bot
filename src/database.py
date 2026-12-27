"""
database.py
==========

Содержит функции для работы с базой данных.
В приложении используется SQLITE3 для простоты работы, однако
можно подключить другую базу данных при необходимости.
"""
import sqlite3

from src.config import DB_PATH


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS words (
                word TEXT PRIMARY KEY COLLATE NOCASE,
                image TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()


def get_word(word: str):
    with get_connection() as db:
        return db.execute(
            "SELECT * FROM words WHERE word = ?",
            (word,)
        ).fetchone()


def get_all_words():
    with get_connection() as db:
        return db.execute(
            "SELECT word, image FROM words"
        ).fetchall()


def save_word(word: str, image: str):
    """
    Сохраняет слово.
    Если оно уже существует, заменяет изображение.
    Возвращает имя предыдущего изображения или None.
    """
    with get_connection() as db:
        old = db.execute(
            "SELECT image FROM words WHERE word = ?",
            (word,)
        ).fetchone()

        db.execute("""
            INSERT INTO words (word, image)
            VALUES (?, ?)
            ON CONFLICT(word) DO UPDATE SET
                image = excluded.image,
                created_at = CURRENT_TIMESTAMP
        """, (word, image))

        db.commit()

        return old["image"] if old else None
