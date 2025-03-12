from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters.command import Command

import keyboards as kb
import utils as ut
from db import User, Plugin, Tariff
from settings import conf, log_error
from init import dp, bot
from data import texts_dict
from enums import CB, MenuCommand


# Команда старт
@dp.message(Command(MenuCommand.PAY.value))
async def com_pay(msg: Message, state: FSMContext):
    await state.clear()

    # проверяем подписку
    is_sub = await ut.check_subscribe(msg.from_user.id)
    if not is_sub:
        await ut.send_subscribe_msg(msg.from_user.id)
        return

    plugins = await Plugin.get_all()

    if len(plugins) == 0:
        await ut.sent_main_msg(msg.from_user.id)

    elif len(plugins) == 1:
        await ut.sent_select_tariff_msg(user_id=msg.from_user.id, plugin_id=plugins[0].id)

    else:
        await msg.answer(texts_dict.get('com_pay'), reply_markup=kb.get_select_plugin_kb(plugins))


# Выбор тарифа
@dp.callback_query(lambda cb: cb.data.startswith(CB.SELECT_PLUGIN.value))
async def select_plugin(cb: CallbackQuery, state: FSMContext):
    _, plugin_id_str = cb.data.split(':')
    plugin_id = int(plugin_id_str)

    await ut.sent_select_tariff_msg(user_id=cb.from_user.id, plugin_id=plugin_id)


# Формирует ссылку по тарифу и отдаёт пользователю
@dp.callback_query(lambda cb: cb.data.startswith(CB.CREATE_PAY_URL.value))
async def create_pay_url(cb: CallbackQuery, state: FSMContext):
    _, tariff_id_str = cb.data.split(':')
    tariff_id = int(tariff_id_str)

    tariff = await Tariff.get_by_id(tariff_id)

    Prodamus = ut.ProdamusPayment(
        prodamus_url=conf.prodamus_url,
        prodamus_secret_key=conf.prodamus_secret_key,
        prodamus_success_url=conf.prodamus_success_url,
        return_url=conf.return_url,
        tariff=tariff
    )
    url = Prodamus.create_payment_link(user_id=cb.from_user.id)

    text = texts_dict.get('create_pay_url')

    await cb.message.answer(text=text, reply_markup=kb.get_pay_url_kb(url))





