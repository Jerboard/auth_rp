import telebot
import logging
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
from django.utils.timezone import localtime, make_aware

from gcp_web.settings import PRODAMUS_URL, PRODAMUS_KEY, PRODAMUS_SUCCESS_URL, DATETIME_FORMAT, MOSCOW_TZ, RETURN_URL
from payment.models import Tariff
from .init import bot
from .text import texts_dict
from .payment_utils import ProdamusPayment


logger = logging.getLogger(__name__)


def send_success_payment_tg(chat_id: int, end_time: datetime) -> None:
    logger.warning('send_success_payment_tg')
    try:
        # ✅ Делаем дату "осведомлённой" (если она наивная)
        if end_time.tzinfo is None:
            end_time = make_aware(end_time)

        msc_end_time = localtime(end_time, MOSCOW_TZ)

        text = texts_dict.get('send_success_payment_tg')

        text = text.format(
            end_time=msc_end_time.strftime(DATETIME_FORMAT)
        )

        bot.send_message(chat_id=chat_id, text=text)

    except Exception as e:
        logger.warning(e)


def send_notice_tg(user_id: int, text_key: str, tariff_id: int) -> None:
    logger.warning(f'send_notice_tg: {user_id}, {text_key} {tariff_id}')
    try:
        text = texts_dict.get(text_key)
        tariff = Tariff.get_by_id(tariff_id)

        if tariff:
            Prodamus = ProdamusPayment(
                prodamus_url=PRODAMUS_URL,
                prodamus_secret_key=PRODAMUS_KEY,
                prodamus_success_url=PRODAMUS_SUCCESS_URL,
                return_url=RETURN_URL,
                tariff=tariff
            )

            url = Prodamus.create_payment_link(user_id=user_id,)

            kb = InlineKeyboardMarkup(row_width=1)
            kb.add(InlineKeyboardButton(text='Перейти к оплате', url=url))

        else:
            kb = None

        bot.send_message(chat_id=user_id, text=text, reply_markup=kb)

    except Exception as e:
        logger.warning(e)
