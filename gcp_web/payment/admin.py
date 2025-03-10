from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import User, Tariff, Plugin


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
