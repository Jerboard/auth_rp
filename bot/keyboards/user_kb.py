from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardMarkup

from settings import conf
from db import Plugin, Tariff
from enums import CB, TariffType, UserStatusFSM


# Кнопки подписаться на канал
def get_subscribe_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text='🏃‍➡️ ПОДПИСАТЬСЯ', url=conf.channel_link)
    kb.button(text='🎯 Я ПОДПИСАН(А)', callback_data=f'{CB.CHECK_SUBSCRIBE.value}')
    return kb.adjust(1).as_markup()


# Кнопки выбор плагина
def get_select_plugin_kb(plugins: list[Plugin]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for plugin in plugins:
        kb.button(text=plugin.name, callback_data=f'{CB.SELECT_PLUGIN.value}:{plugin.id}')
    return kb.adjust(1).as_markup()


# Кнопки выбора тарифа
def get_select_tariff_kb(tariffs: list[Tariff]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for tariff in tariffs:
        kb.button(
            text=f'{tariff.name} {round(tariff.price)} руб.',
            callback_data=f'{CB.SELECT_DURATION.value}:{tariff.id}'
        )

    return kb.adjust(1).as_markup()


# Кнопки выбора тарифа
def get_select_duration_kb(tariff_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for i in range(1, 13):
        kb.button(text=f'{i}', callback_data=f'{CB.CREATE_PAY_URL.value}:{tariff_id}:{i}')

    return kb.adjust(6).as_markup()


# Кнопки со ссылкой на оплату
def get_pay_url_kb(url: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text='💸 ПЕРЕЙТИ К ОПЛАТЕ', url=url)
    return kb.adjust(1).as_markup()


# Кнопки изменить данные
def get_edit_user_data_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text='📩 ИЗМЕНИТЬ ПОЧТУ', callback_data=f'{CB.EDIT_USER_DATA.value}:{UserStatusFSM.EMAIL.value}')
    kb.button(text='📱 ИЗМЕНИТЬ ТЕЛЕФОН', callback_data=f'{CB.EDIT_USER_DATA.value}:{UserStatusFSM.PHONE.value}')
    return kb.adjust(1).as_markup()
