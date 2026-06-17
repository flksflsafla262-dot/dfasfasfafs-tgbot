# handlers/settings.py
from aiogram import Router, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from utils.db import DB
import time

router = Router()
db = DB()

async def show_settings(message: types.Message, user_id: int):
    is_prem = db.is_premium(user_id)
    status = "Активна" if is_prem else "Отсутствует"
    days_left = 0
    if is_prem:
        expires = db.get_premium_expiry(user_id)
        if expires:
            days_left = max(0, (expires - int(time.time())) // 86400)

    text = f"⚙ Настройки\nСтатус подписки: {status}"
    if is_prem:
        text += f"\nОсталось дней: {days_left}"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Продлить подписку", callback_data="extend")],
        [InlineKeyboardButton(text="❌ Отказаться от подписки", callback_data="cancel_sub")],
        [InlineKeyboardButton(text="◀ Назад", callback_data="back_to_main")]
    ])
    await message.answer(text, reply_markup=kb)

@router.callback_query(F.data == "extend")
async def cb_extend(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.answer("🎀 Для продления подписки напишите @dscown. После оплаты подписка будет продлена.")

@router.callback_query(F.data == "cancel_sub")
async def cb_cancel_sub(callback: types.CallbackQuery):
    await callback.answer()
    text = ("Если вы хотите отказаться от подписки, чтобы она пропала, и вы больше не смогли пользоваться нашим сервисом до последующей покупки подписки, то нажмите кнопку ниже, а также, при отмене подписки средства возвращены НЕ БУДУТ.")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗑 Удалить подписку", callback_data="confirm_cancel")],
        [InlineKeyboardButton(text="◀ Назад", callback_data="settings")]
    ])
    await callback.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data == "confirm_cancel")
async def cb_confirm_cancel(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    db.remove_premium_user(user_id)
    await callback.answer("Подписка удалена.", show_alert=True)
    # Возвращаем в главное меню
    from handlers.start import get_main_keyboard
    await callback.message.edit_text("Подписка удалена. Вы вернулись в главное меню.", reply_markup=get_main_keyboard(user_id))

@router.callback_query(F.data == "back_to_main")
async def cb_back_to_main(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    from handlers.start import get_main_keyboard
    await callback.message.edit_text("Главное меню:", reply_markup=get_main_keyboard(user_id))