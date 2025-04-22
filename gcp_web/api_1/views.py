from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework import status
from rest_framework.exceptions import NotFound
from django.utils.dateparse import parse_datetime
from django.db import transaction
from django.db.utils import IntegrityError
from datetime import datetime

import logging

from gcp_web.settings import USER_BEARER, ADMIN_BEARER, DEBUG, DATETIME_FORMAT_ISO
from payment.models import Subscription, Plugin, User, UserEmail, UserGetCourse, Tariff
from .models import PluginSettings, JournalConfigRequest
from .utils import get_sub_type, hand_user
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
    if DEBUG:
        return True

    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return Response({"error": "Токен отсутствует"}, status=status.HTTP_401_UNAUTHORIZED)

    incoming_token = auth_header.split(" ")[1]  # Получаем сам токен
    valid_token = ADMIN_BEARER if is_admin else USER_BEARER

    return incoming_token == valid_token





# GET /get-config?projectId=Number&projectDomains=Array&userId=Number&userEmail=String&bindHash=String
# 1️⃣ Получение настроек
class GetSettingView(APIView):
    # def post(self, request: Request):
    def get(self, request: Request):
        if not check_token(request=request):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = GetSettingSerializer(data=request.GET)
        if not serializer.is_valid():
            response = serializer.errors
            JournalConfigRequest.add(user=None, request=request.GET, response=response)

            return Response(response, status=status.HTTP_400_BAD_REQUEST)

        # получаем переменные
        project_id = serializer.validated_data["projectId"]
        project_domains = serializer.validated_data["projectDomains"]
        gc_id = serializer.validated_data["userId"]
        email = serializer.validated_data["userEmail"]
        bind_hash = serializer.validated_data["bindHash"]

        # данные пользователя
        # если пользователь не передан
        if not gc_id and not email and not bind_hash:
            user = None
            user_dict = None

        else:
            # получаем результат
            user, email, gc_id_list = hand_user(bind_hash=bind_hash, email=email, gc_id=gc_id)

            user_dict = {
                'hash': user.plugin_hash,
                'email': email,
                'tg_name': user.full_name,
                'tg_channel_sub': user.is_sub,
                'bind_hash': user.bind_hash,
                'getcourse_id': gc_id_list,
                # 'projects': projects
            }

        # подтягиваем все плагины
        plugins = Plugin.get_all_plugins()

        # подтягиваем настройки
        settings_data = PluginSettings.get_project_settings(project_id=project_id)
        # exist_settings = [setting.plugin_internal_id for setting in settings_data]
        exist_settings_dict = {setting.plugin_internal_id: setting for setting in settings_data}
        plugins_settings = {}
        user_subscriptions = {}

        exist_sub_dict = {}
        if user:
            subscriptions = Subscription.get_user_sub(user_hash=user.plugin_hash)
            exist_sub_dict = {sub.plugin_internal_id: sub for sub in subscriptions}

        # проверяем настройки, создаём отсутствующие
        for plugin in plugins:
            settings = exist_settings_dict.get(plugin.internal_id)
            if not settings:
                settings = PluginSettings.create_new_setting(plugin=plugin, project_id=project_id)

            subscription_type = None
            expires_at = None
            if user:
                sub: Subscription = exist_sub_dict.get(plugin.internal_id)
                if sub:
                    subscription_type = get_sub_type(user=user, email=email, sub=sub)
                    expires_at = sub.end_sub_time.strftime(DATETIME_FORMAT_ISO)

                user_subscriptions[plugin.internal_id] = {
                    'subscription_type': subscription_type,
                    'expires_at': expires_at
                }

            plugins_settings[plugin.internal_id] = {
                'settings': settings.settings,
                'subscription_type': subscription_type,
                'expires_at': expires_at
            }

        if user_dict:
            user_dict['plugins'] = user_subscriptions

        response = {
                'project': {
                    'id': project_id,
                    'domains': project_domains,
                    'plugins': plugins_settings,
                },
                'user': user_dict
            }

        JournalConfigRequest.add(user=user, request=request.GET, response=response)
        return Response(response)


# 2️⃣ Новый плагин
class NewPluginView(APIView):
    def post(self, request: Request):
        if not check_token(request=request, is_admin=True):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = NewPluginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        internal_id = data['pluginId']
        name = data['name']
        base_settings = data['baseSettings']
        is_active = data['isActive']
        tariffs = data['tariffs']

        try:
            with transaction.atomic():
                try:
                    plugin = Plugin.objects.create(
                        internal_id=internal_id,
                        name=name,
                        base_settings=base_settings,
                        is_active=is_active,
                    )
                except IntegrityError:
                    plugin = Plugin.get_by_internal_id(internal_id)
                    plugin.name = name
                    plugin.base_settings = base_settings
                    plugin.is_active = is_active
                    plugin.save()

                for tariff in tariffs:
                    if not all(k in tariff for k in ('name', 'price', 'is_corporate')):
                        raise ValueError("Неверный формат тарифа")

                    Tariff.objects.create(
                        plugin=plugin,
                        name=tariff['name'],
                        price=tariff['price'],
                        is_corporate=tariff['is_corporate']
                    )

            return Response({"message": "Плагин успешно создан"}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


# 3️⃣ Обновление плагина
class UpdatePluginView(APIView):
    def post(self, request: Request):
        if not check_token(request=request):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = UpdatePluginSerializer(data=request.data)
        if serializer.is_valid():
            plugin_data = serializer.validated_data

            internal_id = serializer.validated_data["pluginId"]
            project_id = serializer.validated_data["projectId"]
            settings = serializer.validated_data["settings"]

            # проверяем есть ли плагин
            plugin = Plugin.get_by_internal_id(plugin_data['internal_id'])
            if not plugin:
                return Response({
                    'message': 'Ошибка в данных',
                    'error': 'plugin not found',
                    'data': settings
                }, status=status.HTTP_400_BAD_REQUEST)

            PluginSettings.update_plugin_settings(
                internal_id=internal_id,
                project_id=project_id,
                settings=settings,
            )
            return Response({"message": "Плагин успешно обновлён"}, status=status.HTTP_200_OK)

        return Response({
            'message': 'Ошибка в данных',
            'errors':  serializer.errors,
            'data': serializer.data.get('settings'),
        }, status=status.HTTP_400_BAD_REQUEST)


# 4️⃣ Добавление пользователя с подписками
class AddUserView(APIView):
    def post(self, request: Request):
        if not check_token(request=request, is_admin=True):
            return Response({"error": "Неверный токен"}, status=status.HTTP_403_FORBIDDEN)

        serializer = AddUserSerializer(data=request.data)
        if serializer.is_valid():

            try:
                with transaction.atomic():
                    user_data = serializer.validated_data

                    email: str = user_data['userEmail']
                    user_hash: str = user_data['userHash']
                    tg_id: int = user_data['tgId']
                    user_plugins: list[dict] = user_data['plugins']

                    user = User.add_user(plugin_hash=user_hash, tg_id=tg_id)
                    UserEmail.add(user, email)

                    for new_plugin in user_plugins:
                        plugin_internal_id = int(new_plugin['pluginId'])
                        end_sub = parse_datetime(new_plugin['endDate'])

                        plugin = Plugin.get_by_internal_id(plugin_internal_id)
                        if not plugin:
                            raise NotFound(detail=f"Плагин с таким ID {plugin_internal_id} не найден")

                        Subscription.add_sub_api(
                            user_hash=user_hash,
                            email=email,
                            plugin_id=plugin.id,
                            plugin_internal_id=plugin.internal_id,
                            is_corporate=False,
                            end_sub_time=end_sub
                        )

                return Response({"message": "Пользователь успешно добавлен"}, status=status.HTTP_201_CREATED)

            except Exception as e:
                logger.warning(e, exc_info=True)
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
