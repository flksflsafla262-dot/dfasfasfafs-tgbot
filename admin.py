# handlers/admin.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from utils.db import DB

router = Router()
db = DB()

class AdminStates(StatesGroup):
    waiting_give_id = State()
    waiting_give_days = State()
    waiting_remove_id = State()
    waiting_ban_id = State()

async def show_admin(message: types.Message, user_id: int):
    if user_id != 925139369:
        await message.answer("Нет доступа.")
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Выдать подписку", callback_data="admin_give")],
        [InlineKeyboardButton(text="❌ Удалить подписку", callback_data="admin_remove")],
        [InlineKeyboardButton(text="🔨 Забанить человека", callback_data="admin_ban")],
        [InlineKeyboardButton(text="◀ Назад", callback_data="back_to_main")]
    ])
    await message.answer("👑 Админ-панель", reply_markup=kb)

@router.callback_query(F.data == "admin_give")
async def cb_give(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Введите ID пользователя:")
    await state.set_state(AdminStates.waiting_give_id)

@router.message(AdminStates.waiting_give_id)
async def process_give_id(message: Message, state: FSMContext):
    try:
        user_id = int(message.text.strip())
    except ValueError:
        await message.answer("ID должен быть числом.")
        return
    await state.update_data(give_id=user_id)
    await message.answer("Введите количество дней:")
    await state.set_state(AdminStates.waiting_give_days)

@router.message(AdminStates.waiting_give_days)
async def process_give_days(message: Message, state: FSMContext):
    try:
        days = int(message.text.strip())
    except ValueError:
        await message.answer("Дни должны быть числом.")
        return
    data = await state.get_data()
    user_id = data.get("give_id")
    db.set_premium_user(user_id, days)
    await message.answer(f"Подписка выдана пользователю {user_id} на {days} дней.")
    await state.clear()

@router.callback_query(F.data == "admin_remove")
async def cb_remove(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Введите ID пользователя для удаления подписки:")
    await state.set_state(AdminStates.waiting_remove_id)

@router.message(AdminStates.waiting_remove_id)
async def process_remove_id(message: Message, state: FSMContext):
    try:
        user_id = int(message.text.strip())
    except ValueError:
        await message.answer("ID должен быть числом.")
        return
    db.remove_premium_user(user_id)
    await message.answer(f"Подписка удалена у пользователя {user_id}.")
    await state.clear()

@router.callback_query(F.data == "admin_ban")
async def cb_ban(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Введите ID пользователя для бана:")
    await state.set_state(AdminStates.waiting_ban_id)

@router.message(AdminStates.waiting_ban_id)
async def process_ban_id(message: Message, state: FSMContext):
    try:
        user_id = int(message.text.strip())
    except ValueError:
        await message.answer("ID должен быть числом.")
        return
    db.ban_user(user_id)
    await message.answer(f"Пользователь {user_id} забанен.")
    await state.clear()