from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.filters.command import CommandStart

from data import texts_dict
from init import dp


# Команда старт
@dp.message()
async def free_msg_hnd(msg: Message, state: FSMContext):
    await state.clear()

    await msg.answer(texts_dict.get('free_msg_hnd'), disable_web_page_preview=True,)
