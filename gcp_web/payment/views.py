from django.http import JsonResponse, HttpRequest
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import datetime, timedelta

import logging


from gcp_web.settings import PERIOD_LEN, DEBUG
from tg_bot.messages import send_success_payment_tg
from .models import User, Tariff, Payment, Subscription
from . import utils as ut
from enums import UserStatus


logger = logging.getLogger(__name__)


# Обрабатывает запросы на Success URL.
@csrf_exempt
def payment(request: HttpRequest):
    try:
        user_id = request.GET.get("user")
        tariff_id = request.GET.get("tariff")
        payform_status = request.GET.get("_payform_status")
        payform_id = request.GET.get("_payform_id")
        payform_order_id = request.GET.get("_payform_order_id")
        payform_sign = request.GET.get("_payform_sign")

        if payform_status != 'success':
            # Если адрес не совпадает
            response = {"status": "error", "message": "Invalid request"}
            return JsonResponse(response, status=400)

        user = User.get_by_id(int(user_id))
        tariff = Tariff.get_by_id(int(tariff_id))

        # сохраняем данные платежа
        Payment.objects.create(
            id=payform_order_id,
            user=user,
            tariff=tariff,
            plugin=tariff.plugin,
            price=tariff.price,
            duration=tariff.duration,
            is_corporate=tariff.is_corporate,
        )

        # проверяем есть ли подписка
        subscription = Subscription.get_sub(user_hash=user.plugin_hash, plugin_id=tariff.plugin)

        logger.warning(f'>>> {subscription}')

        # считаем дату окончания подписки
        end_subscribe_time = datetime.now()
        if subscription and subscription.end_sub_time > end_subscribe_time:
            end_subscribe_time = subscription.end_sub_time
            logger.warning(f'subscription.end_sub_time: {subscription.end_sub_time}')

        for i in range(0, tariff.duration):
            end_subscribe_time += timedelta(days=PERIOD_LEN)
            logger.warning(f'end_subscribe_time: {end_subscribe_time}')

        # Обновляем данные подписки или создаём новую строку
        if subscription:
            subscription.end_sub_time = end_subscribe_time
            subscription.save()

        else:
            Subscription.objects.create(
                user_hash=user.plugin_hash,
                plugin=tariff.plugin,
                end_sub_time=end_subscribe_time
            )

        # ставим напоминания
        ut.create_notifications(user_id=user.user_id, tariff_id=tariff.id, end_date=end_subscribe_time)

        # ставим в план отключение от подписки
        ut.scheduler_end_subscribe(subscribe_id=subscription.id, end_date=end_subscribe_time)

        # ut.list_scheduled_jobs()

        # отправляем сообщение пользователю
        send_success_payment_tg(chat_id=user.user_id, end_time=end_subscribe_time)

        response = {"status": "success"}
        return JsonResponse(response, status=200)

    except Exception as e:
        logger.warning(e)
        response = {"status": "error", "message": "Invalid request"}
        return JsonResponse(response, status=400)


