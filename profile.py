# handlers/profile.py
from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from utils.db import DB
import time

router = Router()
db = DB()

async def show_profile(message_or_callback, user_id: int):
    # Определяем, откуда пришло
    if isinstance(message_or_callback, types.CallbackQuery):
        message = message_or_callback.message
    else:
        message = message_or_callback

    user = message.from_user
    username = user.username if user.username else "Не указан"
    is_prem = db.is_premium(user_id)
    status = "Активна" if is_prem else "Отсутствует"
    days_left = 0
    if is_prem:
        expires = db.get_premium_expiry(user_id)
        if expires:
            days_left = max(0, (expires - int(time.time())) // 86400)
    text = (f"💎 Ваш профиль:\n"
            f"🆔 ID: {user_id}\n"
            f"👤 Username: @{username}\n"
            f"📅 Подписка: {status}\n")
    if is_prem:
        text += f"⏳ Осталось дней: {days_left}"
    await message.answer(text)

# Можно добавить команду /profile
@router.message(Command("profile"))
async def cmd_profile(message: types.Message):
    await show_profile(message, message.from_user.id)