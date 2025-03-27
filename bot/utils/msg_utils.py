import uuid
from aiogram.fsm.context import FSMContext

import keyboards as kb
from init import bot
from data import texts_dict
from settings import conf, log_error
from db import User, Tariff
from .payment_utils import ProdamusPayment
from enums import UserStatusFSM, Key


# отправляет предложение подписаться на канал
async def send_subscribe_msg(user_id: int) -> None:
    await bot.send_message(
        chat_id=user_id,
        text=texts_dict.get('send_subscribe_msg'),
        disable_web_page_preview=True,
        reply_markup=kb.get_subscribe_kb(),
    )


# основное меню
async def sent_main_msg(user_id: int, msg_id: int = None) -> None:
    user = await User.get_by_id(user_id)
    # проверяем быль ли присвоен хеш
    if not user.plugin_hash:
        plugin_hash = uuid.uuid4().hex[:16]
        await User.update(user_id=user_id, plugin_hash=plugin_hash)

    else:
        plugin_hash = user.plugin_hash

    text: str = texts_dict.get('sent_main_msg')

    if msg_id:
        await bot.edit_message_text(
            chat_id=user_id,
            message_id=msg_id,
            text=text.format(
                plugin_hash=plugin_hash
            )
        )
    else:
        await bot.send_message(
            chat_id=user_id,
            disable_web_page_preview=True,
            text=text.format(
                plugin_hash=plugin_hash
            )
        )


# выбор тарифа
async def sent_select_tariff_msg(user_id: int, plugin_id: int) -> None:
    tariffs = await Tariff.get_plugin_tariffs(plugin_id)

    await bot.send_message(
        chat_id=user_id,
        text=texts_dict.get('sent_select_tariff_msg'),
        disable_web_page_preview=True,
        reply_markup=kb.get_select_tariff_kb(tariffs)
    )


# выбор продолжительности тарифа
async def sent_pay_link_msg(user_id: int, tariff_id: int, duration: int, state: FSMContext) -> None:
    tariff = await Tariff.get_by_id(tariff_id)
    amount = tariff.price * duration

    user: User = await User.get_by_id(user_id)

    if not user.email:
        await send_ask_user_data_msg(
            user_id=user_id,
            current_state=UserStatusFSM.EMAIL.value,
            state=state,
            next_step=Key.PAYMENT.value,
            tariff_id=tariff_id,
            duration=duration,
        )
        return

    if not user.phone:
        await send_ask_user_data_msg(
            user_id=user_id,
            current_state=UserStatusFSM.PHONE.value,
            state=state,
            next_step=Key.PAYMENT.value,
            tariff_id=tariff_id,
            duration=duration,
        )
        return

    Prodamus = ProdamusPayment(
            prodamus_url=conf.prodamus_url,
            prodamus_secret_key=conf.prodamus_secret_key,
            prodamus_success_url=conf.prodamus_success_url,
            prodamus_return_url=conf.return_url,
            prodamus_notice_url=conf.prodamus_notice_url,
            duration=duration,
            tariff_id=tariff_id,
            tariff_name=tariff.name,
            amount=tariff.price,
        )
    url = Prodamus.create_payment_link(user_id=user.user_id, email=user.email, phone=user.phone)

    text: str = texts_dict.get('sent_pay_link_msg')
    text = text.format(
        tariff_name=tariff.name,
        duration=duration,
        amount=amount,
    )

    await bot.send_message(chat_id=user_id, text=text, disable_web_page_preview=True, reply_markup=kb.get_pay_url_kb(url))


# отправляет просьбу отправить почту
async def send_ask_user_data_msg(
        user_id: int,
        current_state: str,
        state: FSMContext,
        **kwargs
) -> None:
    await state.set_state(current_state)
    await state.update_data(data={
        **kwargs,
    })

    # выбираем текст
    if current_state == UserStatusFSM.PHONE.value:
        text = texts_dict.get('send_ask_phone_msg')
    else:
        text = texts_dict.get('send_ask_email_msg')

    await bot.send_message(chat_id=user_id, disable_web_page_preview=True, text=text)


# посмотреть данные пользователя
async def send_user_settings_msg(user_id: int):
    user = await User.get_by_id(user_id)
    text = texts_dict.get('send_user_settings_msg')
    text = text.format(
        full_name=user.full_name,
        phone=user.phone,
        email=user.email,
    )
    await bot.send_message(chat_id=user_id, text=text, disable_web_page_preview=True, reply_markup=kb.get_edit_user_data_kb())


# отправляет просьбу отправить почту
# async def send_save_user_data_msg(user_id: int, current_state: str, state: FSMContext) -> None:
#
#     data = await state.get_data()
#     await state.clear()
#
#     log_error(f'data >> {data}', wt=False)
#
#     if current_state == UserStatusFSM.PHONE.value:
#         await User.update(user_id=user_id, phone=data['phone'])
#         text = texts_dict.get('send_save_phone_msg')
#
#     elif current_state == UserStatusFSM.EMAIL.value:
#         await User.update(user_id=user_id, email=data['email'])
#         text = texts_dict.get('send_save_email_msg')
#
#     else:
#         await bot.send_message(chat_id=user_id, text=texts_dict.get('error'))
#         return
#
#     if data.get(Key.NEXT_STEP.value) == Key.PAYMENT.value:
#         await sent_pay_link_msg(
#             user_id=user_id,
#             tariff_id=data.get('tariff_id'),
#             duration=data.get('duration'),
#             state=state
#         )
#
#     else:
#         await bot.send_message(
#             chat_id=user_id,
#             text=text,
#             reply_markup=kb.get_subscribe_kb(),
#         )


