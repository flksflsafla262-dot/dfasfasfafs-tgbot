# handlers/search.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from utils.db import DB

router = Router()
db = DB()

class SearchStates(StatesGroup):
    waiting_input = State()

async def start_search(message: types.Message, user_id: int):
    if not db.is_premium(user_id):
        await message.answer("Эта функция доступна только по подписке.")
        return
    text = ("🎀Приветствую, наш покупатель, если вы захотели пробить информацию по человеку и сделать в дальнейшем что либо с ним - напишите нам - его @username телеграма, его номер телефона (если имеется) или его ФИО, после написания - мы вам выдадим все, что смогли найти!")
    await message.answer(text)
    # Устанавливаем состояние ожидания ввода
    await message.answer("Введите данные для поиска (можно @username, телефон или ФИО):")
    # Сохраняем состояние в FSM
    from aiogram.fsm.context import FSMContext
    # Но у нас нет доступа к FSM здесь, передадим через хендлер
    # Для простоты используем отдельный хендлер с фильтром состояния

@router.message(SearchStates.waiting_input)
async def process_search(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if not db.is_premium(user_id):
        await message.answer("Подписка истекла.")
        await state.clear()
        return
    query = message.text.strip()
    # Определяем тип: если начинается с @ - username, если цифры - телефон, иначе ФИО
    result = None
    if query.startswith('@'):
        result = db.search_by_username(query[1:])
    elif query.replace('+', '').replace('-', '').replace(' ', '').isdigit():
        result = db.search_by_phone(query)
    else:
        result = db.search_by_name(query)
    if result:
        # Формируем вывод
        text = "🔍 Найдено:\n"
        for k, v in result.items():
            text += f"{k}: {v}\n"
        await message.answer(text)
    else:
        await message.answer("Ничего не найдено по вашему запросу.")
    await state.clear()