# handlers/shop.py
from aiogram import Router, types
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

async def show_shop(message: types.Message, user_id: int):
    text = ("🎀 Если вы захотели купить нашу PREMIUM подписку, то напишите нам в ЛИЧНЫЕ сообщения - @dscown , цены:\n"
            "7 дней - 15$\n"
            "30 дней - 52$\n"
            "90 дней - 100$")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀ Назад", callback_data="back_to_main")]
    ])
    await message.answer(text, reply_markup=kb)

@router.callback_query(F.data == "shop")
async def cb_shop(callback: CallbackQuery):
    await callback.answer()
    await show_shop(callback.message, callback.from_user.id)