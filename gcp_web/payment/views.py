from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils.timezone import now
from datetime import timedelta
import logging

from gcp_web.settings import PERIOD_LEN
from tg_bot.messages import send_success_payment_tg
from .models import User, Tariff, Payment, Subscription
from . import utils as ut
from .serializers import PaymentSerializer

logger = logging.getLogger(__name__)


class PaymentView(APIView):
    def get(self, request):
        serializer = PaymentSerializer(data=request.query_params)  # ✅ Берём GET-параметры

        if not serializer.is_valid():
            return Response({"status": "error", "message": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        user_id = data["user"]
        tariff_id = data["tariff"]
        payform_status = data["_payform_status"]
        payform_order_id = data["_payform_order_id"]

        if payform_status != "success":
            return Response({"status": "error", "message": "Invalid request"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.get_by_id(user_id)
            tariff = Tariff.get_tariff_with_plugin(tariff_id)

            # ✅ Создаём запись о платеже
            Payment.objects.create(
                id=payform_order_id,
                user=user,
                tariff=tariff,
                plugin=tariff.plugin,
                price=tariff.price,
                duration=tariff.duration,
                is_corporate=tariff.is_corporate,
            )

            # ✅ Проверяем подписку
            subscription = Subscription.get_sub_internal(
                user_hash=user.plugin_hash,
                plugin_internal_id=tariff.plugin.internal_id
            )

            # ✅ Считаем дату окончания подписки
            end_subscribe_time = now()
            if subscription and subscription.end_sub_time > end_subscribe_time:
                end_subscribe_time = subscription.end_sub_time

            end_subscribe_time += timedelta(days=tariff.duration * PERIOD_LEN)

            # ✅ Обновляем или создаём подписку
            if subscription:
                subscription.end_sub_time = end_subscribe_time
                subscription.save()
            else:
                subscription = Subscription.objects.create(
                    user_hash=user.plugin_hash,
                    plugin_internal_id=tariff.plugin.internal_id,
                    end_sub_time=end_subscribe_time
                )

            # ✅ Ставим напоминания и таймер отмены подписки
            ut.create_notifications(user_id=user.user_id, tariff_id=tariff.id, end_date=end_subscribe_time)
            ut.scheduler_end_subscribe(subscribe_id=subscription.id, end_date=end_subscribe_time)

            # ✅ Отправляем сообщение пользователю
            # send_success_payment_tg(chat_id=user.user_id, end_time=end_subscribe_time)
            send_success_payment_tg(
                user=user,
                tariff=tariff,
                duration=tariff.duration,
                end_time=end_subscribe_time
            )

            return Response({"status": "success"}, status=status.HTTP_200_OK)

        except Exception as e:
            logger.warning(f"Ошибка обработки платежа: {e}")
            return Response({"status": "error", "message": "Ошибка обработки"}, status=status.HTTP_400_BAD_REQUEST)
