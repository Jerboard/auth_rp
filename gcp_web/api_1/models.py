from django.db import models
from django.http import Http404

import typing as t
import logging

from payment.models import Plugin, User


logger = logging.getLogger(__name__)


class PluginSettings(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID подписки")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    project_id = models.BigIntegerField(verbose_name="ID проекта")
    plugin_internal_id = models.CharField(max_length=255, verbose_name="Внешний ID плагина")
    settings = models.TextField(verbose_name="Настройки")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "plugin_settings"
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"
        # managed = False

    def __str__(self):
        return f"Настройки {self.project_id} на {self.plugin_internal_id}"

    @classmethod
    def create_new_setting(cls, plugin: Plugin, project_id: str) -> t.Optional[t.Self]:
        result = cls.objects.create(
            plugin_internal_id=plugin.internal_id,
            project_id=project_id,
            settings=plugin.base_settings,
        )
        result.save()
        return result

    # возвращает настройки плагина, если их ещё нет создаёт из стандартных настроек
    @classmethod
    def get_project_settings(cls, project_id: str) -> list[t.Self]:
        result = cls.objects.filter(project_id=project_id).all()
        return result if result else []

        # else:
        #     return cls._create_new_setting(project_id=project_id, plugin_internal_id=internal_id)

    # обновляет настройки плагина для пользователя
    @classmethod
    def update_plugin_settings(cls, internal_id: str, settings: str, project_id: str) -> None:
        current_settings: t.Self = cls.objects.filter(project_id=project_id, plugin_internal_id=internal_id).first()

        if current_settings:
            current_settings.settings = settings
            current_settings.save()


class JournalConfigRequest(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID подписки")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="journal_config", verbose_name="Пользователь"
    )
    request = models.JSONField(verbose_name="Запрос", null=True)
    response = models.TextField(verbose_name="Ответ", null=True)

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "journal_config"
        verbose_name = "Журнал запросов к config"
        verbose_name_plural = "Журналы запросов к config"
        # managed = False

    def __str__(self):
        return f"Запрос {self.created_at} от {self.user}"

    @classmethod
    def add(cls, user: User = None, request: dict = None, response: dict = None) -> None:
        try:
            cls.objects.create(user=user, request=request, response=response)
        except Exception as e:
            logger.warning(e)

