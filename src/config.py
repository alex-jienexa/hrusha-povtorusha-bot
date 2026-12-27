"""
config.py
==========

Содержит загрузку переменных окружения и сохраняет их в константы.
Другие модули могут использовать константы для работы и сохранения
данных.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(ROOT_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not specified in .env")

ALLOWED_USERS = {
    int(user_id.strip())
    for user_id in os.getenv("ALLOWED_USERS", "").split(",")
    if user_id.strip()
}

IMG_DIR = ROOT_DIR / "img"
DB_PATH = ROOT_DIR / "database.sqlite3"

IMG_DIR.mkdir(parents=True, exist_ok=True)
