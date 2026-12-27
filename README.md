- [English](#hrusha-povtorusha-bot)
- [Русский](#хрюша-повторюша-бот)


# Hrusha Povtorusha Bot

A simple Telegram bot for groups that sends a GIF, MP4, or image in response to a specific keyword in a message.
Administrators can configure the keywords and the corresponding media responses.

## Running the Bot
- Download the code from this repository.
- Create a bot via [@BotFather](https://t.me/BotFather) and save its token. **IMPORTANT: To allow the bot to read chat messages, disable the `/setprivacy` setting in BotFather!**
- Find your ID (or the IDs of other users you wish to designate as bot administrators). You can do this via `Settings → Advanced → Experimental settings → Show Peer IDs in Profile`.
- Copy `env.example` and add your bot's token and the administrator IDs:
```sh
cp .env.example .env
```
- Set up a virtual environment and install the dependencies:
```sh
python -m venv .venv
source .venv/bin/activate
# or use the appropriate activation command for your OS/terminal
pip install -r requirements.txt
```
- Launch the application:
```sh
python3 ./main.py
```
- Start your bot and follow the instructions it provides.

## Use of AI
This application was developed with the partial use of AI for generating code within certain modules and/or functions.


# Хрюша Повторюша Бот

Простой Телеграм бот для групп, который присылает GIF, MP4 или изображения в ответ на определённое слово в сообщении.
Администраторы могут настраивать слова и медиа-ответ на сообщения.

## Запуск бота
- Скачайте код из этого репозитория
- Создайте бота в [@BotFather](https://t.me/BotFather) и сохраните его токен. **ВАЖНО: чтобы бот мог читать чат, выключите параметр `/setprivacy` в Bot Father!**
- Найдите своё ID или ID других пользователей, которых вы хотите сделать Администратором приложения. Делается это через `Настройки → Продвинутые настройки → Экспериментальные настройки → Show Peer IDs in Profile`
- Скопируйте `env.example` и добавьте токен созданного бота и ID администраторов: 
```sh
cp .env.example .env
```
- Включите виртуальное окружение и установите зависимости:
```sh
python -m venv .venv
source .venv/bin/activate
# или другой способ активации venv в зависимости от ОС или терминала
pip install -r requirements.txt 
```
- Запустите приложение.
```sh
python3 ./main.py
```
- Запустите вашего бота и выполните его инструкции.

## Применение ИИ
Данное приложение было написано с частичным применением ИИ в области генерации кода в некоторых модулях и/или функциях приложения.