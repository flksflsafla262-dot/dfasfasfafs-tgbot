# bot.py – главный файл
import asyncio
import json
import logging
import os
import time
from datetime import datetime
from typing import Dict, Optional

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from handlers import start, profile, settings, search, smash, ratnik, shop, admin
from utils.db import DB
from utils.ratnik_server import RatnikServer

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Токен бота из переменной окружения
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not set")

ADMIN_ID = 925139369  # ID администратора

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Инициализация базы данных
db = DB()

# Инициализация и запуск TCP-сервера для ратников (в отдельном потоке)
ratnik_server = RatnikServer(port=8888, http_port=8889)
asyncio.create_task(ratnik_server.start())

# Регистрация роутеров
dp.include_router(start.router)
dp.include_router(profile.router)
dp.include_router(settings.router)
dp.include_router(search.router)
dp.include_router(smash.router)
dp.include_router(ratnik.router)
dp.include_router(shop.router)
dp.include_router(admin.router)

async def main():
    # Запуск бота в режиме polling
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())