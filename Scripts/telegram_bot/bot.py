import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters.command import Command
from aiogram import F

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_USER_ID
from ai_handler import transcribe_audio, process_text_for_obsidian
from github_manager import push_to_github

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()

def check_auth(user_id: int) -> bool:
    if TELEGRAM_ALLOWED_USER_ID == 0:
        return True
    return user_id == TELEGRAM_ALLOWED_USER_ID

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    if not check_auth(message.from_user.id):
        return
    await message.answer("Привет! Я твой Обсидиан-ассистент. Отправь мне текст, ссылку или голосовое, и я сохраню это в твой Github репозиторий Обсидиана.")

@dp.message(F.voice)
async def handle_voice(message: types.Message):
    if not check_auth(message.from_user.id):
        return
    
    msg = await message.answer("🎧 Скачиваю голосовое...")
    file_id = message.voice.file_id
    file = await bot.get_file(file_id)
    file_path = f"temp_{file_id}.ogg"
    await bot.download_file(file.file_path, file_path)
    
    await msg.edit_text("🧠 Распознаю через Whisper...")
    try:
        text = await transcribe_audio(file_path)
    except Exception as e:
        await msg.edit_text(f"Ошибка распознавания: {e}")
        os.remove(file_path)
        return
    
    os.remove(file_path)
    
    await msg.edit_text("✨ Обрабатываю через GPT и пушу в Github...")
    await process_and_push(text, msg)

@dp.message(F.text)
async def handle_text(message: types.Message):
    if not check_auth(message.from_user.id):
        return
    
    msg = await message.answer("✨ Обрабатываю текст и пушу в Github...")
    await process_and_push(message.text, msg)

async def process_and_push(text: str, msg: types.Message):
    try:
        data = await process_text_for_obsidian(text)
        # Пушим в гитхаб (в отдельном треде, чтобы не блочить asyncio)
        await asyncio.to_thread(push_to_github, data['filename'], data['content'])
        await msg.edit_text(f"✅ Сохранено в Obsidian Inbox: `{data['filename']}`\nСкоро появится на Mac!", parse_mode="Markdown")
    except Exception as e:
        await msg.edit_text(f"❌ Ошибка: {str(e)}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
