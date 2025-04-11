from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters.state import StateFilter
from aiogram.filters.command import Command
from aiogram.enums.message_entity_type import MessageEntityType

import utils as ut
import keyboards as kb
from data import texts_dict
from db import User, UserEmail
from init import dp
from enums import UserStatusFSM, Key, MenuCommand, CB


# Команда настройки пользователя
@dp.message(Command(MenuCommand.PROFILE.command))
async def com_settings(msg: Message, state: FSMContext):
    await state.clear()

    await ut.send_user_settings_msg(msg.from_user.id)

    # user = await User.get_by_id(msg.from_user.id)
    # text = (
    #     f'{user.full_name}\n'
    #     f'Телефон: <tg-spoiler>{user.phone}</tg-spoiler>\n'
    #     f'Почта: <tg-spoiler>{user.email}</tg-spoiler>\n'
    # )
    # await msg.answer(text=text, reply_markup=kb.get_edit_user_data_kb())


# Выбор тарифа
@dp.callback_query(lambda cb: cb.data.startswith(CB.EDIT_USER_DATA.value))
async def edit_user_data(cb: CallbackQuery, state: FSMContext):
    _, current_state = cb.data.split(':')

    await ut.send_ask_user_data_msg(
        user_id=cb.from_user.id,
        current_state=current_state,
        state=state,
        next_step=Key.EDIT_USER.value,
    )


# Команда старт
@dp.message(StateFilter(UserStatusFSM.PHONE.value, UserStatusFSM.EMAIL.value))
async def update_user_data(msg: Message, state: FSMContext):
    current_state = await state.get_state()
    data = await state.get_data()

    if current_state == UserStatusFSM.PHONE.value:
        cleaned_phone = msg.text.translate(str.maketrans('', '', ' +-()'))
        if cleaned_phone.isdigit():
        # if msg.entities and msg.entities[0].type == MessageEntityType.PHONE_NUMBER.value:
            await User.update(user_id=msg.from_user.id, phone=msg.text)
            text = texts_dict.get('send_save_phone_msg')

        else:
            await msg.answer(text='❗️ Некорректный номер телефона')
            return

    elif current_state == UserStatusFSM.EMAIL.value:
        if msg.entities and msg.entities[0].type == MessageEntityType.EMAIL.value:
            await UserEmail.add(user_id=msg.from_user.id, email=msg.text)
            text = texts_dict.get('send_save_email_msg')

        else:
            await msg.answer(text='❗️ Некорректный адрес электронной почты')
            return

    else:
        await msg.answer(chat_id=msg.from_user.id, text=texts_dict.get('error'))
        return

    # очищаем состояние
    await state.clear()

    if data.get(Key.NEXT_STEP.value) == Key.PAYMENT.value:
        await ut.sent_pay_link_msg(
            user_id=msg.from_user.id,
            tariff_id=data.get('tariff_id'),
            duration=data.get('duration'),
            state=state
        )

    elif data.get(Key.NEXT_STEP.value) == Key.EDIT_USER.value:
        await ut.send_user_settings_msg(msg.from_user.id)

    else:
        await msg.answer(text=text, disable_web_page_preview=True)
