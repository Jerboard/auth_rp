from rest_framework import serializers


class PaymentSerializer(serializers.Serializer):
    date = serializers.CharField()
    order_id = serializers.IntegerField()
    order_num = serializers.CharField()
    domain = serializers.CharField()
    sum = serializers.IntegerField()
    currency = serializers.CharField()
    customer_phone = serializers.CharField()
    customer_email = serializers.CharField()
    customer_extra = serializers.CharField()
    payment_type = serializers.CharField()
    commission = serializers.FloatField()
    commission_sum = serializers.FloatField()
    attempt = serializers.CharField()
    sys = serializers.CharField()
    _param_user = serializers.CharField()
    _param_tariff = serializers.CharField()
    products = serializers.ListField(child=serializers.DictField())
    payment_status = serializers.CharField()
    payment_status_description = serializers.CharField()
    payment_init = serializers.CharField()


class PaymentSerializer1(serializers.Serializer):
    user = serializers.IntegerField()
    tariff = serializers.IntegerField()
    duration = serializers.IntegerField()
    order = serializers.IntegerField()
