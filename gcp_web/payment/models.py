from django.db import models
from datetime import datetime

import typing as t
import random

from enums import UserStatus


class User(models.Model):

    # class AnonymousUser:
    #     user_id = random.randint(100000000000000000, 999999999999999999)
    #     full_name = 'not_tg'
    #     username = 'not_tg'

    id = models.AutoField(primary_key=True, verbose_name="ID")
    user_id = models.BigIntegerField(verbose_name="ID Телеграм", null=True, blank=True)
    first_visit = models.DateTimeField(auto_now_add=True, verbose_name="Первый визит")
    last_visit = models.DateTimeField(auto_now=True, verbose_name="Последний визит")
    last_check_time = models.DateTimeField(null=True, blank=True, verbose_name="Время последней проверки")
    full_name = models.CharField(max_length=255, verbose_name="Полное имя")
    username = models.CharField(max_length=255, null=True, blank=True, verbose_name="Имя пользователя")
    phone = models.CharField(max_length=255, null=True, blank=True, verbose_name="Телефон")
    email = models.CharField(max_length=255, null=True, blank=True, verbose_name="Почта")
    is_sub = models.BooleanField(default=False, verbose_name="Подписка активна")
    is_tg_user = models.BooleanField(default=True, verbose_name="Пользователь телеграм")
    plugin_hash = models.CharField(max_length=255, null=True, blank=True, verbose_name="Хеш плагина")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "users"  # 👈 Используем существующую таблицу
        managed = False  # 👈 Django НЕ будет управлять этой таблицей (не создаст миграции)
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.full_name} ({self.user_id})"

    @classmethod
    def get_by_id(cls, user_id: int) -> t.Optional[t.Self]:
        return cls.objects.filter(user_id=user_id).first()

    @classmethod
    def get_by_hash(cls, user_hash: str) -> t.Optional[t.Self]:
        return cls.objects.filter(plugin_hash=user_hash).first()

    @classmethod
    def get_by_email(cls, email: str) -> t.Optional[t.Self]:
        return cls.objects.filter(plugin_hash=email).first()

    @classmethod
    def add_user(cls, email: str, plugin_hash: str) -> t.Self:
        # user = cls.AnonymousUser()
        user = cls.objects.create(
            email=email,
            plugin_hash=plugin_hash,
            is_tg_user=False
        )
        return user


class Plugin(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID плагина")
    internal_id = models.CharField(max_length=255, unique=True, verbose_name="Внешний ID")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    name = models.CharField(max_length=255, verbose_name="Название")
    # description = models.TextField(null=True, blank=True, verbose_name="Описание")
    base_settings = models.TextField(null=True, blank=True, verbose_name="Базовые настройки")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "plugins"
        managed = False
        verbose_name = "Плагин"
        verbose_name_plural = "Плагины"

    def __str__(self):
        return self.name

    @classmethod
    def get_by_internal_id(cls, internal_id: str) -> t.Optional[t.Self]:
        return cls.objects.filter(internal_id=internal_id).first()


class Tariff(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID тарифа")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    plugin = models.ForeignKey(Plugin, on_delete=models.CASCADE, related_name="tariffs", verbose_name="Плагин")
    name = models.CharField(max_length=255, verbose_name="Название тарифа")
    price = models.IntegerField(verbose_name="Цена")
    is_corporate = models.BooleanField(default=False, verbose_name="Корпоративный")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "tariffs"
        managed = False
        verbose_name = "Тариф"
        verbose_name_plural = "Тарифы"

    def __str__(self):
        return f"{self.name} ({self.price} ₽)"

    @classmethod
    def get_by_id(cls, tariff_id: int) -> t.Optional[t.Self]:
        return cls.objects.filter(id=tariff_id).first()

    @classmethod
    def get_tariff_with_plugin(cls, tariff_id: int) -> t.Optional[t.Self]:
        return cls.objects.select_related("plugin").filter(id=tariff_id).first()


# платежи
class Payment(models.Model):
    # id = models.BigAutoField(primary_key=True, verbose_name="ID оплаты")
    id = models.IntegerField(verbose_name="ID Продамус", primary_key=True)
    order_num = models.CharField(max_length=255, verbose_name="Ордер")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="payment", verbose_name="Пользователь")
    tariff = models.ForeignKey(Tariff, on_delete=models.SET_NULL, null=True, related_name="payment", verbose_name="Тариф")
    plugin = models.ForeignKey(Plugin, on_delete=models.SET_NULL, null=True, related_name="payment", verbose_name="Плагин")
    price = models.IntegerField(verbose_name="Цена")
    duration = models.IntegerField(verbose_name="Длительность (месяцы)")
    is_corporate = models.BooleanField(default=False, verbose_name="Корпоративный")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "payments"
        # managed = False
        verbose_name = "Оплата"
        verbose_name_plural = "Оплаты"

    def __str__(self):
        return f"{self.id} ({self.price} ₽)"

    @classmethod
    def get_full_data(cls, payment_id: int) -> t.Optional[t.Self]:
        return Payment.objects.select_related("tariff").filter(id=payment_id).first()


# платежи
class Subscription(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID оплаты")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    user_hash = models.CharField(max_length=255, verbose_name="Пользователь", )
    # plugin = models.ForeignKey(Plugin, on_delete=models.SET_NULL, null=True, related_name="sub", verbose_name="Плагин")
    plugin_internal_id = models.CharField(max_length=255, verbose_name="Плагин")
    is_corporate = models.BooleanField(default=False, verbose_name="Корпоративный")
    end_sub_time = models.DateTimeField(verbose_name="Конец подписки")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "subscriptions"
        managed = False
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"

    def __str__(self):
        return f"{self.user_hash} {self.plugin_internal_id}"

    @classmethod
    def get_sub(cls, user_hash: str, plugin_id: int) -> t.Optional[t.Self]:
        result = cls.objects.filter(user_hash=user_hash, plugin_id=plugin_id).first()
        return result if result else None

    @classmethod
    def get_sub_internal(cls, user_hash: str, plugin_internal_id: int) -> t.Optional[t.Self]:
        result = cls.objects.filter(user_hash=user_hash, plugin_internal_id=plugin_internal_id).first()

    @classmethod
    def get_sub_by_id(cls, sub_id: int) -> t.Optional[t.Self]:
        result = cls.objects.filter(id=sub_id).first()
        return result if result else None

    # создаёт запись, если не существует или обновляет срок подписки
    @classmethod
    def add_sub_api(cls, user_hash: str, plugin_internal_id: str, is_corporate: bool, end_sub_time: datetime) -> None:
        result = cls.objects.filter(user_hash=user_hash, plugin_internal_id=plugin_internal_id).first()
        if result:
            result.end_sub_time = end_sub_time
            result.save()

        else:
            cls.objects.create(
                user_hash=user_hash,
                plugin_internal_id=plugin_internal_id,
                is_corporate=is_corporate,
                end_sub_time=end_sub_time,
            )


class ErrorJournal(models.Model):
    id = models.AutoField(primary_key=True, verbose_name="ID")
    created_at = models.DateTimeField( verbose_name="Дата создания")
    user_id = models.BigIntegerField(verbose_name="ID пользователя")
    traceback = models.TextField(verbose_name="Traceback ошибки")
    message = models.TextField(verbose_name="Сообщение об ошибке")
    comment = models.CharField(max_length=255, blank=True, null=True, verbose_name="Комментарий")

    class Meta:
        db_table = "error_journal"
        verbose_name = "Журнал ошибок"
        verbose_name_plural = "Журнал ошибок"
        managed = False

    def __str__(self):
        return f"Ошибка (User: {self.user_id}) (Error: {self.message})"
