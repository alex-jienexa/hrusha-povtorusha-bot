"""
main.py
==========

Точка входа приложения. 
Загружает токен бота и запускает его.
"""
import asyncio
import logging
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from src.config import BOT_TOKEN
from src.database import init_db
from src.handlers import router
import src.handlers as handlers


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    # Не обрабатываем сообщения, поступившие до запуска бота.
    handlers.STARTED_AT = datetime.now(timezone.utc)

    init_db()

    bot = Bot(token=BOT_TOKEN)

    dp = Dispatcher(
        storage=MemoryStorage()
    )

    dp.include_router(router)

    logging.info("Bot started successfully")

    try:
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types()
        )
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
