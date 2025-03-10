import uuid

import keyboards as kb
from init import bot
from data import texts_dict
from settings import conf, log_error
from db import User, Tariff


# отправляет предложение подписаться на канал
async def send_subscribe_msg(user_id: int) -> None:
    await bot.send_message(
        chat_id=user_id,
        text=texts_dict.get('send_subscribe_msg'),
        reply_markup=kb.get_subscribe_kb(),
    )


# основное меню
async def sent_main_msg(user_id: int) -> None:
    user = await User.get_by_id(user_id)
    # проверяем быль ли присвоен хеш
    if not user.plugin_hash:
        plugin_hash = uuid.uuid4().hex[:16]
        await User.update(user_id=user_id, plugin_hash=plugin_hash)

    else:
        plugin_hash = user.plugin_hash

    text: str = texts_dict.get('sent_main_msg')

    await bot.send_message(
        chat_id=user_id,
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
        reply_markup=kb.get_select_tariff_kb(tariffs)
    )

