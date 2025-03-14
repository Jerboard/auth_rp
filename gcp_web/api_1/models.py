from django.db import models
from django.http import Http404

import typing as t
import logging

from payment.models import Plugin


logger = logging.getLogger(__name__)


class PluginSettings(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID подписки")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    user_hash = models.CharField(max_length=255, verbose_name="Хеш пользователя")
    plugin_internal_id = models.CharField(max_length=255, verbose_name="Внешний ID плагина", default='1f')
    # plugin = models.ForeignKey(
    #     Plugin,
    #     on_delete=models.SET_NULL,
    #     null=True,
    #     related_name="plugin_settings",
    #     verbose_name="Плагин"
    # )
    settings = models.TextField(verbose_name="Настройки")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "plugin_settings"
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"
        # managed = False

    def __str__(self):
        return f"Настройки {self.user_hash} на {self.plugin_internal_id}"

    @classmethod
    def _create_new_setting(cls, plugin_internal_id: str, user_hash: str, settings: str = None) -> t.Optional[t.Self]:
        if not settings:
            plugin = Plugin.objects.filter(internal_id=plugin_internal_id).first()
            if plugin:
                settings = plugin.base_settings
            else:
                raise Http404(f"Плагин с internal_id={plugin_internal_id} не найден")

        result = cls.objects.create(
            user_hash=user_hash,
            plugin_internal_id=plugin_internal_id,
            settings=settings
        )
        result.save()
        return result

    # возвращает настройки плагина, если их ещё нет создаёт из стандартных настроек
    @classmethod
    def get_plugin_settings(cls, internal_id: str, user_hash: str) -> t.Optional[t.Self]:
        result = cls.objects.filter(user_hash=user_hash, plugin_internal_id=internal_id).first()

        if result:
            return result

        else:
            try:
                return cls._create_new_setting(user_hash=user_hash, plugin_internal_id=internal_id)
            except Exception as e:
                logger.warning(e)

    # обновляет настройки плагина для пользователя
    @classmethod
    def update_plugin_settings(cls, internal_id: str, user_hash: str, settings: str) -> None:
        current_settings: t.Self = cls.objects.filter(user_hash=user_hash, plugin_internal_id=internal_id).first()

        if current_settings:
            current_settings.settings = settings
            current_settings.save()

        else:
            try:
                cls._create_new_setting(user_hash=user_hash, plugin_internal_id=internal_id, settings=settings)
            except Exception as e:
                logger.warning(e)

