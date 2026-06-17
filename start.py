# handlers/start.py
from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from utils.db import DB

router = Router()
db = DB()

def get_main_keyboard(user_id: int) -> InlineKeyboardMarkup:
    is_prem = db.is_premium(user_id)
    is_admin = (user_id == 925139369)
    builder = InlineKeyboardBuilder()
    builder.button(text="💎 Мой профиль", callback_data="profile")
    builder.button(text="⚙ Настройки", callback_data="settings")
    if is_prem:
        builder.button(text="🔍 Поиск (PREMIUM)", callback_data="search")
        builder.button(text="🪓 Снос (PREMIUM)", callback_data="smash")
        builder.button(text="💼 Ратник (PREMIUM)", callback_data="ratnik")
    builder.button(text="🛒 Покупка", callback_data="shop")
    if is_admin:
        builder.button(text="👑 Админ-панель", callback_data="admin")
    builder.adjust(2, 1, 2, 1)  # подстройка колонок
    return builder.as_markup()

@router.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    # Проверка бана
    if db.is_banned(user_id):
        await message.answer("🎀 Вы были забанены в боте, если вы думаете, что это было совершенно по ошибке, то пишите - @dscown а также, пишите сразу причину почему вы думаете что это было ошибкой и вас должны разбанить, в случае, если вы будете спамить и общаться неадекватно, мы будем вынуждены заблокировать вас!")
        return
    text = ("🎀Привет, это - утилита binance, тут ты можешь - если у тебя есть подписка, делать абсолютно ВСЕ что хочешь в интернете, а также доминировать над всеми вплоть до поиска данных на человека, сноса аккаунту в TELEGRAM человеку, а также, закидывать вирусы людям на пк!")
    keyboard = get_main_keyboard(user_id)
    await message.answer(text, reply_markup=keyboard)

# Обработчик callback'ов для главного меню
@router.callback_query(F.data == "profile")
async def cb_profile(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    # Перенаправляем в обработчик profile
    from handlers.profile import show_profile
    await show_profile(callback.message, callback.from_user.id)

@router.callback_query(F.data == "settings")
async def cb_settings(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    from handlers.settings import show_settings
    await show_settings(callback.message, callback.from_user.id)

@router.callback_query(F.data == "search")
async def cb_search(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    from handlers.search import start_search
    await start_search(callback.message, callback.from_user.id)

@router.callback_query(F.data == "smash")
async def cb_smash(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    from handlers.smash import start_smash
    await start_smash(callback.message, callback.from_user.id)

@router.callback_query(F.data == "ratnik")
async def cb_ratnik(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    from handlers.ratnik import start_ratnik
    await start_ratnik(callback.message, callback.from_user.id)

@router.callback_query(F.data == "shop")
async def cb_shop(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    from handlers.shop import show_shop
    await show_shop(callback.message, callback.from_user.id)

@router.callback_query(F.data == "admin")
async def cb_admin(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if callback.from_user.id != 925139369:
        await callback.message.answer("У вас нет доступа к админ-панели.")
        return
    from handlers.admin import show_admin
    await show_admin(callback.message, callback.from_user.id)