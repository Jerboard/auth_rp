from rest_framework import serializers


class PaymentSerializer(serializers.Serializer):
    user = serializers.IntegerField()
    tariff = serializers.IntegerField()
    _payform_status = serializers.CharField()
    _payform_id = serializers.CharField()
    _payform_order_id = serializers.CharField()
    _payform_sign = serializers.CharField()
