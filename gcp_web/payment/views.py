from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils.timezone import now
from django.db import transaction
from datetime import timedelta
import logging

from gcp_web.settings import PERIOD_LEN
from tg_bot.messages import send_success_payment_tg, send_error_payment_tg
from .models import User, Tariff, Payment, Subscription
from . import utils as ut
from .serializers import PaymentSerializer

# logger = logging.getLogger(__name__)


class PaymentView(APIView):
    def post(self, request):
        serializer = PaymentSerializer(data=request.data)  # ✅ Берём тело POST-запроса

        # logging.warning(f'>>>>>  request.data\n\n{request.data}')

        if not serializer.is_valid():
            send_error_payment_tg(request.data)
            return Response({"status": "error", "message": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        user_id = data["_param_user"]
        email = data["customer_email"]
        tariff_id = data["_param_tariff"]
        order_num = data["order_num"]
        order_id = data["order_id"]
        payment_status = data["payment_status"]
        duration = data["_param_duration"]

        if payment_status != "success":
            send_error_payment_tg(request.data)
            return Response({"status": "error", "message": "Invalid payment status"},
                            status=status.HTTP_200_OK)

        try:
            with transaction.atomic():
                user = User.get_by_id(user_id)
                tariff = Tariff.get_tariff_with_plugin(tariff_id)

                # ✅ Создаём запись о платеже
                new_payment = Payment.objects.create(
                    id=order_id,
                    order_num=order_num,
                    user=user,
                    tariff=tariff,
                    plugin=tariff.plugin,
                    price=float(data["sum"]),
                    duration=duration,
                    is_corporate=tariff.is_corporate,
                )

                # ✅ Проверяем подписку
                subscription = Subscription.get_sub_internal(
                    user_hash=user.plugin_hash,
                    plugin_internal_id=tariff.plugin.internal_id
                )

                # ✅ Определяем дату окончания подписки
                end_subscribe_time = now()
                if subscription and subscription.end_sub_time > end_subscribe_time:
                    end_subscribe_time = subscription.end_sub_time

                end_subscribe_time += timedelta(days=duration * PERIOD_LEN)

                # ✅ Обновляем или создаём подписку
                if subscription:
                    subscription.end_sub_time = end_subscribe_time
                    subscription.save()
                else:
                    subscription = Subscription.objects.create(
                        user_hash=user.plugin_hash,
                        plugin_internal_id=tariff.plugin.internal_id,
                        plugin=tariff.plugin,
                        is_corporate=tariff.is_corporate,
                        end_sub_time=end_subscribe_time,
                        paid_email=email
                    )

                # ✅ Ставим напоминания и таймер отмены подписки
                ut.create_notifications(user_id=user.user_id, payment_id=new_payment.id, end_date=end_subscribe_time)
                ut.scheduler_end_subscribe(subscribe_id=subscription.id, end_date=end_subscribe_time)

                # ✅ Отправляем сообщение пользователю
                send_success_payment_tg(
                    user=user,
                    tariff=tariff,
                    duration=duration,
                    end_time=end_subscribe_time
                )

                return Response({"status": "success"}, status=status.HTTP_200_OK)

        except Exception as e:
            logging.warning(f"Ошибка обработки платежа:\n {e}", exc_info=True)
            send_error_payment_tg(request.data)
            return Response({"status": "error", "message": f"{e}"}, status=status.HTTP_400_BAD_REQUEST)
