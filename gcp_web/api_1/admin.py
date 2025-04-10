from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import JournalConfigRequest


# ✅ Регистрация в админке
@admin.register(JournalConfigRequest)
class UserAdmin(ModelAdmin):
    list_display = ("created_at", "user", "request", "response")
    search_fields = ("user_id",)
    readonly_fields = ("created_at", "request", "response")
    ordering = ("-created_at",)



