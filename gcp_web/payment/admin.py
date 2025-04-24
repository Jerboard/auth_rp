from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import User, Tariff, Plugin, Payment, ErrorJournal, UserEmail, UserGetCourse, Subscription


class UserEmailInline(TabularInline):  # 👈 Инлайн-редактирование емейлов внутри пользователей
    model = UserEmail
    fields = ("email", )
    extra = 0
    show_change_link = True


class UserGCInline(TabularInline):  # 👈 Инлайн-редактирование емейлов внутри пользователей
    model = UserGetCourse
    fields = ("gc_id", )
    extra = 0
    show_change_link = True


class SubscriptionInline(TabularInline):
    model = Subscription
    extra = 0
    fields = ("user", "plugin", "end_sub_time", "is_corporate")
    readonly_fields = ("created_at", "updated_at")
    show_change_link = True


# ✅ Регистрация в админке
@admin.register(User)
class UserAdmin(ModelAdmin):
    list_display = ("user_id", "full_name", "username", "is_sub", "bind_hash", "last_visit")
    list_filter = ("is_sub", "is_tg_user")
    search_fields = ("user_id", "full_name", "username", "bind_hash")
    readonly_fields = ("first_visit", "last_visit", "last_check_time", "is_sub", "is_tg_user")
    ordering = ("-last_visit",)
    inlines = [UserEmailInline, UserGCInline, SubscriptionInline]


@admin.register(Tariff)
class TariffAdmin(ModelAdmin):
    list_display = ("name", "plugin", "price", "is_corporate", "is_active")
    list_filter = ("is_active", "is_corporate")
    search_fields = ("name", "plugin__name")
    ordering = ("-created_at",)


class TariffInline(TabularInline):  # 👈 Инлайн-редактирование тарифов внутри плагинов
    model = Tariff
    extra = 0  # Количество пустых форм для добавления новых тарифов
    fields = ("name", "price", "is_corporate", "is_active")
    show_change_link = True


@admin.register(Plugin)
class PluginAdmin(ModelAdmin):
    list_display = ("name", "internal_id", "is_active", "created_at", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "internal_id")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [TariffInline]  # 👈 Встраиваем тарифы в плагины


@admin.register(Payment)
class PaymentAdmin(ModelAdmin):
    list_display = ("user", "plugin", "tariff", "is_corporate", "price")
    list_filter = ("is_corporate",)
    search_fields = ("user", 'id', 'order_num')
    readonly_fields = ("created_at", "updated_at", "user", "plugin", "tariff", "is_corporate", "price", 'order_num', 'duration', 'id')
    ordering = ("-created_at",)


@admin.register(Subscription)
class SubscriptionAdmin(ModelAdmin):
    list_display = ("user", "plugin", "paid_email", "is_corporate", "end_sub_time")
    search_fields = ("user_hash", "paid_email")
    list_filter = ("plugin", "is_corporate")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ErrorJournal)
class ErrorJournalAdmin(ModelAdmin):
    list_display = ("id", "created_at", "user_id", "message", "comment")
    search_fields = ("user_id", "message", "traceback")
    list_filter = ("created_at",)
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "user_id", "traceback", "message")
