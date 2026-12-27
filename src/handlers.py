"""
handlers.py
==========

Содержит внутри хендлеры - реакции бота на различные действия
пользователей.
"""
import re
import uuid

from pathlib import Path
import logging  

from datetime import timezone
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
    CallbackQuery,
    FSInputFile,
    BufferedInputFile
)

from src.config import ALLOWED_USERS, IMG_DIR
from src.database import (
    get_word,
    get_all_words,
    save_word
)
from src.keyboards import (
    invite_keyboard,
    confirmation_keyboard
)

STARTED_AT = None
router = Router()


class WordStates(StatesGroup):
    WAITING_FOR_DATA = State()
    WAITING_FOR_CONFIRMATION = State()


def extract_word(text: str | None):
    """
    Берём первое слово из сообщения.
    Удаляем окружающую пунктуацию.
    """
    if not text:
        return None

    parts = text.split()

    if not parts:
        return None

    word = parts[0].strip(".,!?;:\"'()[]{}<>«»„“”")

    return word.casefold() if word else None


async def save_media(message: Message, bot: Bot) -> str | None:
    """
    Загружает фотографию или анимацию Telegram
    и сохраняет её в IMG_DIR.
    """

    IMG_DIR.mkdir(parents=True, exist_ok=True)

    if message.photo:
        media = message.photo[-1]
        extension = ".jpg"

    elif message.animation:
        media = message.animation

        extension = (
            ".mp4"
            if media.mime_type == "video/mp4"
            else ".gif"
        )

    elif (
        message.document
        and message.document.mime_type in {
            "image/gif",
            "video/mp4"
        }
    ):
        media = message.document
        extension = (
            ".mp4"
            if media.mime_type == "video/mp4"
            else ".gif"
        )

    else:
        return None

    filename = f"{uuid.uuid4().hex}{extension}"
    filepath = IMG_DIR / filename
    temp_path = IMG_DIR / f"{uuid.uuid4().hex}.tmp"

    try:
        # Получаем информацию о файле в Telegram.
        telegram_file = await bot.get_file(media.file_id)

        if not telegram_file.file_path:
            raise RuntimeError("Telegram не вернул file_path")

        # Загружаем непосредственно по полученному пути.
        await bot.download_file(
            telegram_file.file_path,
            destination=str(temp_path)
        )

        # Проверяем, что файл действительно сохранён.
        if not temp_path.is_file() or temp_path.stat().st_size == 0:
            raise RuntimeError("Загруженный файл отсутствует или пуст")

        # Публикуем файл под окончательным именем.
        temp_path.replace(filepath)

        logging.info(
            "Media saved: %s (%s bytes)",
            filepath,
            filepath.stat().st_size
        )

        return filename

    except Exception:
        temp_path.unlink(missing_ok=True)
        logging.exception("Failed to download media: %s", media.file_id)
        raise


async def send_confirmation(
    message: Message,
    state: FSMContext,
    user_id: int
):
    data = await state.get_data()

    word = data.get("word")
    image = data.get("image")

    if not word or not image:
        return

    existing = get_word(word)

    caption = f"Слово: {word}\n\n"

    if existing:
        caption += (
            "⚠️ Такое слово уже существует!\n"
            "При подтверждении старое изображение "
            "будет заменено.\n\n"
        )

    caption += "Подтвердить добавление?"

    await send_media(
        message,
        image,
        caption=caption,
        reply_markup=confirmation_keyboard(user_id)
    )

    await state.set_state(
        WordStates.WAITING_FOR_CONFIRMATION
    )


@router.message(CommandStart())
async def start_handler(
    message: Message,
    bot: Bot,
    state: FSMContext
):
    await state.clear()

    me = await bot.get_me()

    text = (
        "Привет! 👋\n\n"
        "Добавь меня в свою группу, "
        "и я буду реагировать на специальные слова."
    )

    if message.from_user.id in ALLOWED_USERS:
        text += (
            "\n\n"
            "Тебе также доступна команда /word, "
            "с помощью которой можно добавлять "
            "собственные слова и изображения."
        )

    await message.answer(
        text,
        reply_markup=invite_keyboard(me.username)
    )


@router.message(Command("word"))
async def word_handler(
    message: Message,
    state: FSMContext
):
    user_id = message.from_user.id

    # Пользователи вне списка не получают никакой реакции.
    if user_id not in ALLOWED_USERS:
        return

    # Добавление слов выполняется в личном чате.
    if message.chat.type != "private":
        return

    await state.clear()

    await state.set_state(
        WordStates.WAITING_FOR_DATA
    )

    await state.update_data(
        word=None,
        image=None
    )

    await message.answer(
        "📝 Отправь мне слово и изображение.\n\n"
        "Порядок не имеет значения:\n"
        "• Сначала слово, потом изображение.\n"
        "• Сначала изображение, потом слово.\n"
        "• Слово и изображение одним сообщением "
        "(текстом к фотографии).\n\n"
        "Я буду ждать, пока получу оба элемента."
    )


@router.message(WordStates.WAITING_FOR_DATA)
async def receive_word_data(
    message: Message,
    bot: Bot,
    state: FSMContext
):
    data = await state.get_data()

    word = data.get("word")
    image = data.get("image")

    # Обрабатываем фотографию или анимацию.
    if (
        message.photo
        or message.animation
        or (
            message.document
            and message.document.mime_type in {
                "image/gif",
                "video/mp4"
            }
        )
    ):
        try:
            new_image = await save_media(message, bot)

        except Exception:
            logging.exception("Media upload failed")

            await message.answer(
                "Не удалось загрузить файл. "
                "Попробуй отправить его ещё раз."
            )
            return

        if new_image:
            # Новый файл успешно сохранён.
            # Только теперь удаляем предыдущий временный файл.
            if image:
                (IMG_DIR / image).unlink(missing_ok=True)

            image = new_image

            logging.info(
                "User %s uploaded media: %s",
                message.from_user.id,
                image
            )

    # Обрабатываем текст или подпись фотографии.
    text = message.text or message.caption

    if text and not text.startswith("/"):
        new_word = extract_word(text)

        if new_word:
            word = new_word

    await state.update_data(
        word=word,
        image=image
    )

    if word and image:
        await send_confirmation(
            message,
            state,
            message.from_user.id
        )
        return

    if not word and not image:
        await message.answer(
            "Не удалось получить данные. "
            "Отправь слово или фотографию."
        )
    elif not word:
        await message.answer(
            "📷 Изображение получено! "
            "Теперь отправь слово."
        )
    else:
        await message.answer(
            "📝 Слово получено! "
            "Теперь отправь изображение."
        )


@router.message(WordStates.WAITING_FOR_CONFIRMATION)
async def waiting_confirmation_handler(message: Message):
    await message.answer(
        "Ожидаю твоего решения. "
        "Используй кнопки под предыдущим сообщением."
    )


@router.callback_query(F.data.startswith("confirm:"))
async def confirm_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    user_id = callback.from_user.id

    # Проверяем владельца операции.
    if callback.data != f"confirm:{user_id}":
        await callback.answer(
            "Это подтверждение предназначено другому пользователю.",
            show_alert=True
        )
        return

    if await state.get_state() != WordStates.WAITING_FOR_CONFIRMATION:
        await callback.answer(
            "Срок действия операции истёк.",
            show_alert=True
        )
        return

    data = await state.get_data()

    word = data.get("word")
    image = data.get("image")

    if not word or not image:
        await callback.answer(
            "Не удалось найти данные операции.",
            show_alert=True
        )
        return

    # Сохраняем новую запись или заменяем существующую.
    old_image = save_word(word, image)

    # Удаляем старое изображение только после успешной записи.
    if old_image and old_image != image:
        old_path = IMG_DIR / old_image
        old_path.unlink(missing_ok=True)

    await state.clear()

    if callback.message:
        await callback.message.edit_reply_markup(
            reply_markup=None
        )
        await callback.message.answer(
            f"Круто, всё сохранено! 🎉\n"
            f"Слово «{word}» теперь активно."
        )

    await callback.answer("Сохранено!")


@router.callback_query(F.data.startswith("cancel:"))
async def cancel_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    user_id = callback.from_user.id

    if callback.data != f"cancel:{user_id}":
        await callback.answer(
            "Это действие предназначено другому пользователю.",
            show_alert=True
        )
        return

    if await state.get_state() != WordStates.WAITING_FOR_CONFIRMATION:
        await callback.answer(
            "Срок действия операции истёк.",
            show_alert=True
        )
        return

    data = await state.get_data()

    image = data.get("image")

    # Удаляем временное изображение.
    if image:
        filepath = IMG_DIR / image
        filepath.unlink(missing_ok=True)

    await state.clear()

    if callback.message:
        await callback.message.edit_reply_markup(
            reply_markup=None
        )
        await callback.message.answer(
            "Круто, всё удалено! 🗑"
        )

    await callback.answer("Отменено!")


@router.message(
    F.chat.type.in_({"group", "supergroup"}),
    F.text | F.caption
)
async def group_message_handler(
    message: Message,
    bot: Bot
):
    """
    Проверяет только новые сообщения в группах.
    Для каждого найденного слова отправляет изображение.
    """
    # Игнорируем накопленные обновления от предыдущего запуска.
    if STARTED_AT and message.date < STARTED_AT:
        return

    text = message.text or message.caption

    if not text:
        return

    normalized_text = text.casefold()

    words = get_all_words()

    for item in words:
        word = item["word"]
        image = item["image"]

        # Ищем целое слово, а не произвольную часть другого слова.
        pattern = (
            r"(?<!\w)"
            + re.escape(word)
            + r"(?!\w)"
        )

        if re.search(pattern, normalized_text):
            filepath = IMG_DIR / image

            if not filepath.is_file():
                continue

            content = filepath.read_bytes()

            file = BufferedInputFile(
                content,
                filename=image
            )

            if filepath.suffix.lower() in {".gif", ".mp4"}:
                await message.reply_animation(
                    animation=file
                )
            else:
                await message.reply_photo(
                    photo=file
                )

async def send_media(
    message: Message,
    filename: str,
    caption: str = None,
    reply_markup=None
):
    filepath = IMG_DIR / filename

    if not filepath.is_file():
        raise FileNotFoundError(filepath)

    content = filepath.read_bytes()

    if not content:
        raise ValueError(f"Empty media file: {filepath}")

    file = BufferedInputFile(
        content,
        filename=filename
    )

    if filepath.suffix.lower() in {".gif", ".mp4"}:
        await message.answer_animation(
            animation=file,
            caption=caption,
            reply_markup=reply_markup
        )
    else:
        await message.answer_photo(
            photo=file,
            caption=caption,
            reply_markup=reply_markup
        )