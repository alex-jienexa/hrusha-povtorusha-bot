"""
keyboards.py
==========

Содержит внутри клавиатуры - кнопки для сообщений в Telegram, которые
добавляются в конце сообщения.
"""
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton
)


def invite_keyboard(bot_username: str):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="➕ Добавить бота в группу",
                    url=f"https://t.me/{bot_username}?startgroup=true"
                )
            ]
        ]
    )


def confirmation_keyboard(user_id: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Подтвердить",
                    callback_data=f"confirm:{user_id}"
                ),
                InlineKeyboardButton(
                    text="❌ Отменить",
                    callback_data=f"cancel:{user_id}"
                )
            ]
        ]
    )
