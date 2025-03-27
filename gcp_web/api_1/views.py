from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework import status
from django.utils.dateparse import parse_datetime
from datetime import datetime

import logging

from gcp_web.settings import USER_BEARER, ADMIN_BEARER
from payment.models import Subscription, Plugin, User
from .models import PluginSettings
from .serializers import (
    GetSettingSerializer,
    NewPluginSerializer,
    UpdatePluginSerializer,
    AddUserSerializer,
    PluginSettingsSerializer,
)


logger = logging.getLogger(__name__)


# проверка токена
def check_token(request: Request, is_admin: bool = False):
    # return True
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return Response({"error": "Токен отсутствует"}, status=status.HTTP_401_UNAUTHORIZED)

    incoming_token = auth_header.split(" ")[1]  # Получаем сам токен
    valid_token = ADMIN_BEARER if is_admin else USER_BEARER

    return incoming_token == valid_token


# 1️⃣ Получение настроек
class GetSettingView(APIView):
    def get(self, request: Request):
        if not check_token(request=request):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = GetSettingSerializer(data=request.GET)
        if serializer.is_valid():

            internal_id = serializer.validated_data["internal_id"]
            user_hash = serializer.validated_data["user_hash"]

            # проверка пользователя
            user = User.get_by_hash(user_hash=user_hash)
            if not user:
                return Response({'error': 'user not found'}, status=status.HTTP_400_BAD_REQUEST)
            if not user.is_sub:
                return Response({'error': 'access is closed'}, status=status.HTTP_400_BAD_REQUEST)

            # подтягиваем данные
            settings_data = PluginSettings.get_plugin_settings(internal_id=internal_id, user_hash=user_hash)
            subscribe = Subscription.get_sub_internal(plugin_internal_id=internal_id, user_hash=user_hash)

            return Response(
                {
                    "paid": bool(subscribe),  # Преобразуем в bool
                    "settings": settings_data.settings if settings_data else '{}'
                }
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 2️⃣ Создание нового плагина
class NewPluginView(APIView):
    def post(self, request: Request):
        if not check_token(request=request, is_admin=True):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = NewPluginSerializer(data=request.data)

        if serializer.is_valid():
            plugin_data = serializer.validated_data

            Plugin.objects.create(
                internal_id=plugin_data['internal_id'],
                name=plugin_data['name'],
                description=plugin_data['description'],
                base_settings=plugin_data['base_settings'],
                is_active=plugin_data['is_active'],
            )

            return Response({"message": "Плагин успешно создан"}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 3️⃣ Обновление плагина
class UpdatePluginView(APIView):
    def post(self, request: Request):
        if not check_token(request=request):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = UpdatePluginSerializer(data=request.data)
        if serializer.is_valid():
            plugin_data = serializer.validated_data

            # проверяем есть ли плагин
            plugin = Plugin.get_by_internal_id(plugin_data['internal_id'])
            if not plugin:
                return Response({'error': 'plugin not found'}, status=status.HTTP_400_BAD_REQUEST)

            PluginSettings.update_plugin_settings(
                internal_id=plugin_data['internal_id'],
                user_hash=plugin_data['user_hash'],
                settings=plugin_data['settings'],
            )
            return Response({"message": "Плагин успешно обновлён"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 4️⃣ Добавление пользователя с подписками
class AddUserView(APIView):
    def post(self, request: Request):
        if not check_token(request=request, is_admin=True):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = AddUserSerializer(data=request.data)
        if serializer.is_valid():
            user_data = serializer.validated_data

            user_hash: str = user_data['user_hash']
            user_plugins: list[dict] = user_data['plugins']

            # создаём пользователя если ещё нет
            user = User.get_by_hash(user_hash=user_hash)
            if not user:
                User.add_user(user_hash=user_hash)

            error_list = []
            for new_plugin in user_plugins:
                try:
                    plugin = Plugin.get_by_internal_id(new_plugin['internal_id'])
                    Subscription.add_sub_api(
                        user_hash=user_hash,
                        plugin_internal_id=plugin.internal_id,
                        is_corporate=False,  # спросить про индивидуальную и корпоративную
                        end_sub_time=parse_datetime(new_plugin['end_date'])
                    )
                except Exception as e:
                    error_list.append(
                        {
                            'plugin_id': new_plugin['internal_id'],
                            'error': str(e)
                        }
                    )

            return Response({
                "message": "Пользователь успешно добавлен",
                "error_list": error_list
            },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

