from rest_framework import serializers

from .models import PluginSettings  # Импортируем модель


# GET /get-config?projectId=Number&projectDomains=Array&userId=Number&userEmail=String&bindHash=String
class GetSettingSerializer(serializers.Serializer):
    projectId = serializers.IntegerField()
    projectDomains = serializers.ListField(
        child=serializers.CharField(max_length=255)
    )
    userId = serializers.IntegerField(required=False, default=None)
    userEmail = serializers.EmailField(required=False, default=None)
    bindHash = serializers.CharField(max_length=255, required=False, default=None)


class NewPluginSerializer(serializers.Serializer):
    pluginId = serializers.CharField(max_length=255)
    name = serializers.CharField(max_length=255)
    isActive = serializers.BooleanField()
    baseSettings = serializers.JSONField()
    tariffs = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=[]
    )


# POST /update-plugin?projectId=Number&pluginId=Number&settings=Object
class UpdatePluginSerializer(serializers.Serializer):
    projectId = serializers.IntegerField()
    pluginId = serializers.IntegerField()
    settings = serializers.JSONField()


# POST /add-user?userEmail=String&userHash=String&tgId=String&plugins=Object
class AddUserSerializer(serializers.Serializer):
    userEmail = serializers.EmailField(max_length=255)
    userHash = serializers.CharField(max_length=255)
    tgId = serializers.IntegerField(required=False, default=None)
    plugins = serializers.ListField(
        child=serializers.DictField()
    )


# для настроек
class PluginSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PluginSettings
        fields = "__all__"  # Или укажи нужные поля явно

