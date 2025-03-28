from aiogram.types import Message, CallbackQuery, InputMediaPhoto, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.filters.command import CommandStart, Command

import asyncio

import keyboards as kb
import utils as ut
from db import User
from settings import conf, log_error
from init import dp, bot
from data import texts_dict
from enums import CB, MenuCommand


# Команда старт
@dp.message(CommandStart())
async def com_start(msg: Message, state: FSMContext):
    await state.clear()

    # добавляем или обновляем данные пользователя
    await User.add(user_id=msg.from_user.id, full_name=msg.from_user.full_name, username=msg.from_user.username)

    # проверяем подписку
    is_sub = await ut.check_subscribe(msg.from_user.id)

    if is_sub:
        await ut.sent_main_msg(msg.from_user.id)

    else:
        await ut.send_subscribe_msg(msg.from_user.id)


# проверяет подписку, в случае удачи пропускает
@dp.callback_query(lambda cb: cb.data.startswith(CB.CHECK_SUBSCRIBE.value))
async def check_subscribe(cb: CallbackQuery, state: FSMContext):
    # проверяем подписку
    is_sub = await ut.check_subscribe(cb.from_user.id)

    if is_sub:
        # Заменяем сообщение
        await cb.message.edit_text('Видим вашу подписку, сейчас отправим инструкцию...')  #  перенести
        # ждём 5 секунд
        await asyncio.sleep(5)

        # Удаляем сообщение. Возможна проблема с сообщениями старее 48 часов
        try:
            await cb.message.delete()
        except Exception as e:
            log_error(e)

        # await ut.sent_main_msg(cb.from_user.id, msg_id=cb.message.message_id)
        await ut.sent_main_msg(cb.from_user.id)

    else:
        await cb.answer(texts_dict.get('check_subscribe'), show_alert=True)


# Команда инструкции
@dp.message(Command(MenuCommand.INSTRUCTION.command))
async def com_instruction(msg: Message, state: FSMContext):
    await state.clear()
    text = texts_dict.get('com_instruction')

    await msg.answer(text, disable_web_page_preview=True)


# Команда помощь
@dp.message(Command(MenuCommand.HELP.command))
async def com_help(msg: Message, state: FSMContext):
    await state.clear()
    text = texts_dict.get('com_help')

    await msg.answer(text, disable_web_page_preview=True)