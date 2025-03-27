from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters.command import Command

from datetime import datetime

import keyboards as kb
import utils as ut
from db import User, Plugin, Tariff, get_plugins_with_subscriptions
from settings import conf, log_error
from init import dp, bot
from data import texts_dict
from enums import CB, MenuCommand


# Команда старт
@dp.message(Command(MenuCommand.SUB.command))
async def com_sub(msg: Message, state: FSMContext):
    await state.clear()

    # проверяем подписку
    is_sub = await ut.check_subscribe(msg.from_user.id)
    if not is_sub:
        await ut.send_subscribe_msg(msg.from_user.id)
        return

    user = await User.get_by_id(msg.from_user.id)
    
    plugins = await get_plugins_with_subscriptions(user.plugin_hash)
    
    text = "🔹 <b>🪄 ТВОИ ДОСТУПНЫЕ ПЛАГИНЫ</b>\n\n"
    
    for plugin in plugins:

        if not plugin.end_sub_time:
            sub_type = 'БЕСПЛАТНАЯ'
        elif plugin.is_corporate:
            sub_type = 'КОРПОРАТИВНАЯ'
        else:
            sub_type = 'ИНДИВИДУАЛЬНАЯ'

        end_date = datetime.strftime(plugin.end_sub_time, conf.date_format) if plugin.end_sub_time else 'НЕОГРАНИЧЕНО'

        text += (
            f'🔹 {plugin.name}\n'
            f'Тип подписки: {sub_type}\n'
            f'Дата окончания: {end_date}\n\n'
        )
    
    await msg.answer(text=text, disable_web_page_preview=True)
