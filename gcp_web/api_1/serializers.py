from rest_framework import serializers

from .models import PluginSettings  # Импортируем модель


class GetSettingSerializer(serializers.Serializer):
    internal_id = serializers.CharField(max_length=255)
    user_hash = serializers.CharField(max_length=255)
    email = serializers.CharField(max_length=255)
    project_id = serializers.CharField(max_length=255)


class NewPluginSerializer(serializers.Serializer):
    internal_id = serializers.CharField(max_length=255)
    name = serializers.CharField(max_length=255)
    # description = serializers.CharField()
    is_active = serializers.BooleanField()
    base_settings = serializers.JSONField()


class UpdatePluginSerializer(serializers.Serializer):
    internal_id = serializers.CharField(max_length=255)
    project_id = serializers.CharField(max_length=255)
    # user_hash = serializers.CharField(max_length=255)
    settings = serializers.JSONField()


class AddUserSerializer(serializers.Serializer):
    email = serializers.CharField(max_length=255)
    user_hash = serializers.CharField(max_length=255)
    plugins = serializers.ListField(
        child=serializers.DictField()
    )


# для настроек
class PluginSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PluginSettings
        fields = "__all__"  # Или укажи нужные поля явно

