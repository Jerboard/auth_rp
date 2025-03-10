from django.db import models
from datetime import datetime

import typing as t

from enums import UserStatus


class User(models.Model):
    choices_status = (
        (UserStatus.NEW.value, 'Новый'),
        (UserStatus.SUBSCRIBER.value, 'Подписан'),
        (UserStatus.UNSUBSCRIBED.value, 'Кончилась подписка'),
    )

    user_id = models.BigIntegerField(primary_key=True, verbose_name="ID пользователя")
    first_visit = models.DateTimeField(auto_now_add=True, verbose_name="Первый визит")
    last_visit = models.DateTimeField(auto_now_add=True, verbose_name="Последний визит")
    # end_sub_time = models.DateTimeField(null=True, verbose_name="Конец подписки")
    last_check_time = models.DateTimeField(null=True, blank=True, verbose_name="Время последней проверки")
    full_name = models.CharField(max_length=255, verbose_name="Полное имя")
    username = models.CharField(max_length=255, null=True, blank=True, verbose_name="Имя пользователя")
    is_sub = models.BooleanField(default=False, verbose_name="Подписка активна")
    plugin_hash = models.CharField(max_length=255, null=True, blank=True, verbose_name="Хеш плагина")
    status = models.CharField(max_length=255, null=True, blank=True, choices=choices_status, verbose_name="Статус")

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


class Plugin(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID плагина")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    name = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(null=True, blank=True, verbose_name="Описание")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    class Meta:
        db_table = "plugins"
        managed = False
        verbose_name = "Плагин"
        verbose_name_plural = "Плагины"

    def __str__(self):
        return self.name


class Tariff(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID тарифа")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    plugin = models.ForeignKey(Plugin, on_delete=models.CASCADE, related_name="tariffs", verbose_name="Плагин")
    name = models.CharField(max_length=255, verbose_name="Название тарифа")
    price = models.FloatField(verbose_name="Цена")
    duration = models.IntegerField(verbose_name="Длительность (месяцы)")
    is_corporate = models.BooleanField(default=False, verbose_name="Корпоративный")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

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


# платежи
class Payment(models.Model):
    # id = models.BigAutoField(primary_key=True, verbose_name="ID оплаты")
    id = models.CharField(max_length=255, primary_key=True, verbose_name="Ордер")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="payment", verbose_name="Пользователь")
    tariff = models.ForeignKey(Tariff, on_delete=models.SET_NULL, null=True, related_name="payment", verbose_name="Тариф")
    plugin = models.ForeignKey(Plugin, on_delete=models.SET_NULL, null=True, related_name="payment", verbose_name="Плагин")
    price = models.FloatField(verbose_name="Цена")
    duration = models.IntegerField(verbose_name="Длительность (месяцы)")
    is_corporate = models.BooleanField(default=False, verbose_name="Корпоративный")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "payments"
        # managed = False
        verbose_name = "Оплата"
        verbose_name_plural = "Оплаты"

    def __str__(self):
        return f"{self.name} ({self.price} ₽)"

    @classmethod
    def add(cls, order_id: str, tariff_id: int):
        pass


# платежи
class Subscription(models.Model):
    id = models.BigAutoField(primary_key=True, verbose_name="ID оплаты")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    user_hash = models.CharField(max_length=255, verbose_name="Пользователь")
    plugin = models.ForeignKey(Plugin, on_delete=models.SET_NULL, null=True, related_name="sub", verbose_name="Плагин")
    end_sub_time = models.DateTimeField(verbose_name="Конец подписки")

    objects: models.Manager = models.Manager()

    class Meta:
        db_table = "subscriptions"
        managed = False
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"

    def __str__(self):
        return f"{self.user_hash} {self.plugin}"

    @classmethod
    def get_sub(cls, user_hash: str, plugin_id: int) -> t.Optional[t.Self]:
        result = Subscription.objects.filter(user_hash=user_hash, plugin_id=plugin_id).first()
        return result if result else None

    @classmethod
    def get_sub_by_id(cls, sub_id: int) -> t.Optional[t.Self]:
        result = Subscription.objects.filter(id=sub_id).first()
        return result if result else None

