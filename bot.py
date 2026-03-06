import os
import random
import datetime
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
FRIEND_NAME = "Федя"
TARGET_USERNAME = "FOBOMOR"
CHAT_ID_FILE = "chat_id.json"

images = [f"Картинки/{i}.jpg" for i in range(1, 54)]

wishes = [
    "Пусть сегодня случится что-то хорошее.",
    "Сегодня отличный день для новой идеи ✨",
    "Не забывай сегодня улыбаться 🙂",
    "Сегодня может начаться что-то важное.",
    "Миру повезло, что ты есть.",
    "Твой путь имеет значение.",
    "Сегодняшний день — новая возможность.",
    "Иногда маленький шаг меняет многое.",
    "Ты сильнее, чем думаешь.",
    "Сегодня может появиться новая мысль."
]

surprises = [
    f"🎁 Секретный бонус дня\n\n{FRIEND_NAME}, сегодня тебе полагается +1 удача 🍀",
    f"🔎 Проверка системы...\n\n{FRIEND_NAME}, ты сегодня улыбался? 🙂",
    f"✨ Секретное сообщение\n\nСегодня хороший день, чтобы сделать что-то приятное для себя."
]

def save_chat_id(chat_id: int):
    with open(CHAT_ID_FILE, "w") as f:
        json.dump({"chat_id": chat_id}, f)

def load_chat_id():
    if os.path.exists(CHAT_ID_FILE):
        with open(CHAT_ID_FILE) as f:
            data = json.load(f)
            return data.get("chat_id")
    return None

target_chat_id = load_chat_id()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global target_chat_id
    user = update.effective_user
    if user.username and user.username.lower() == TARGET_USERNAME.lower():
        target_chat_id = update.effective_chat.id
        save_chat_id(target_chat_id)
        await update.message.reply_text(
            f"🔐 Secret project activated...\n\nПривет, {FRIEND_NAME}.\n\n"
            "Этот бот был создан специально для тебя.\n"
            "Его задача — иногда напоминать,\n"
            "что в мире есть кто-то,\n"
            "кто желает тебе хорошего дня ☀️\n\n"
            "Проект запущен успешно."
        )
    else:
        await update.message.reply_text("Этот бот предназначен для другого человека. Извините 😌")

async def send_daily(context: ContextTypes.DEFAULT_TYPE):
    global target_chat_id
    if target_chat_id is None:
        target_chat_id = load_chat_id()
    if target_chat_id is None:
        return

    choice = random.randint(1, 3)
    if choice == 1:
        await context.bot.send_message(chat_id=target_chat_id, text=random.choice(wishes))
    elif choice == 2:
        img_path = random.choice(images)
        try:
            with open(img_path, "rb") as photo:
                await context.bot.send_photo(
                    chat_id=target_chat_id,
                    photo=photo,
                    caption=f"{FRIEND_NAME}, хорошего тебе дня ☀️"
                )
        except:
            await context.bot.send_message(chat_id=target_chat_id, text=random.choice(wishes))
    else:
        await context.bot.send_message(chat_id=target_chat_id, text=random.choice(surprises))

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))

    job_queue = app.job_queue
    if job_queue:
        try:
            import pytz
            tz = pytz.timezone("Europe/Moscow")
        except:
            tz = None
        job_queue.run_daily(send_daily, time=datetime.time(hour=5, minute=0, tzinfo=tz))
        print("Расписание установлено на 5:00 (Москва).")

    print("Бот запущен.")
    app.run_polling()

if __name__ == "__main__":
    main()