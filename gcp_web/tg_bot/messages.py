import telebot
import logging
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
from django.utils.timezone import localtime, make_aware

from gcp_web import settings
from payment.models import Tariff, User, Payment, UserEmail
from .init import bot
from .text import texts_dict
from .payment_utils import ProdamusPayment


logger = logging.getLogger(__name__)


# def send_success_payment_tg(chat_id: int, end_time: datetime) -> None:
def send_success_payment_tg(user: User, tariff: Tariff, duration: int, end_time: datetime) -> None:
    # сообщение пользователю
    logger.info('send_success_payment_tg')
    try:
        # ✅ Делаем дату "осведомлённой" (если она наивная)
        if end_time.tzinfo is None:
            end_time = make_aware(end_time)

        msc_end_time = localtime(end_time, settings.MOSCOW_TZ)

        text = texts_dict.get('send_success_payment_tg')
        text = text.format(
            end_time=msc_end_time.strftime(settings.DATETIME_FORMAT)
        )

        bot.send_message(chat_id=user.user_id, text=text)

        # сообщение владельцу

        text = (
            f'<b>Новая оплата</b>\n'
            f'<b>Пользователь:</b> {user.full_name}\n'
            f'<b>Тариф:</b> {tariff.name} на {duration} мес.\n'
        )
        bot.send_message(chat_id=settings.OWNER_ID, text=text)

    except Exception as e:
        logger.warning(e)


def send_error_payment_tg(request_data: dict) -> None:
    # сообщение пользователю
    logger.info('send_error_payment_tg')
    try:
        error_text = ''
        for k, v in request_data.items():
            error_text += f'{k}: {v}\n'.replace('<', '').replace('>', '')

        # сообщение владельцу
        text = (
            f'<b>❗️ Ошибка оплаты</b>\n\n'
            f'<code>{error_text}</code>'
        )
        bot.send_message(chat_id=settings.OWNER_ID, text=text, parse_mode=None)

    except Exception as e:
        logger.warning(e)


def send_notice_tg(user_id: int, text_key: str, payment_id: int) -> None:
    logger.warning(f'send_notice_tg: {user_id}, {text_key} {payment_id}')
    try:
        text = texts_dict.get(text_key)
        payment = Payment.get_full_data(payment_id)
        tariff: Tariff = payment.tariff

        user = User.get_by_id(user_id)
        email = UserEmail.get_emil(user)

        if tariff:
            Prodamus = ProdamusPayment(
                prodamus_url=settings.PRODAMUS_URL,
                prodamus_secret_key=settings.PRODAMUS_KEY,
                prodamus_success_url=settings.PRODAMUS_SUCCESS_URL,
                prodamus_return_url=settings.PRODAMUS_RETURN_URL,
                prodamus_notice_url=settings.PRODAMUS_NOTICE_URL,
                duration=payment.duration,
                tariff_id=tariff.id,
                tariff_name=tariff.name,
                amount=tariff.price,
            )

            url = Prodamus.create_payment_link(user_id=user_id, phone=user.phone, email=email)

            kb = InlineKeyboardMarkup(row_width=1)
            kb.add(InlineKeyboardButton(text='Перейти к оплате', url=url))

        else:
            kb = None

        bot.send_message(chat_id=user_id, text=text, reply_markup=kb)

    except Exception as e:
        logger.warning(e)

# tree /F /A "D:\PycharmProjects\other\recode-plugins" > "D:\PycharmProjects\other\recode-plugins\Projects_Structure.txt"
