from rest_framework import serializers


class PaymentSerializer(serializers.Serializer):
    user = serializers.IntegerField()
    tariff = serializers.IntegerField()
    duration = serializers.IntegerField()
    order = serializers.IntegerField()
