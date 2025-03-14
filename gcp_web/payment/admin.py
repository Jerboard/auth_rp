from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import User, Tariff, Plugin, Payment, ErrorJournal


# ✅ Регистрация в админке
@admin.register(User)
class UserAdmin(ModelAdmin):
    list_display = ("user_id", "full_name", "username", "is_sub", "first_visit", "last_visit")
    list_filter = ("is_sub",)
    search_fields = ("user_id", "full_name", "username")
    readonly_fields = ("first_visit", "last_visit", "last_check_time")
    ordering = ("-last_visit",)


@admin.register(Tariff)
class TariffAdmin(ModelAdmin):
    list_display = ("name", "plugin", "price", "duration", "is_corporate", "is_active")
    list_filter = ("is_active", "is_corporate")
    search_fields = ("name", "plugin__name")
    ordering = ("-created_at",)


class TariffInline(TabularInline):  # 👈 Инлайн-редактирование тарифов внутри плагинов
    model = Tariff
    extra = 1  # Количество пустых форм для добавления новых тарифов
    fields = ("name", "price", "duration", "is_corporate", "is_active")
    show_change_link = True


@admin.register(Plugin)
class PluginAdmin(ModelAdmin):
    list_display = ("name", "is_active", "created_at", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    ordering = ("-created_at",)
    inlines = [TariffInline]  # 👈 Встраиваем тарифы в плагины


@admin.register(Payment)
class PaymentAdmin(ModelAdmin):
    list_display = ("user", "plugin", "tariff", "is_corporate", "price")
    list_filter = ("is_corporate",)
    search_fields = ("user",)
    ordering = ("-created_at",)


@admin.register(ErrorJournal)
class ErrorJournalAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "user_id", "message", "comment")
    search_fields = ("user_id", "message", "traceback")
    list_filter = ("created_at",)
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "user_id", "traceback", "message")

    fieldsets = (
        ("Основная информация", {
            "fields": ("created_at", "user_id", "message", "traceback"),
        }),
        ("Дополнительно", {
            "fields": ("comment",),
        }),
    )
