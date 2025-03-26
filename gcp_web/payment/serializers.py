from rest_framework import serializers


class PaymentSerializer(serializers.Serializer):
    date = serializers.CharField()
    order_id = serializers.IntegerField()
    order_num = serializers.CharField()
    domain = serializers.CharField(required=False)
    sum = serializers.IntegerField(required=False)
    currency = serializers.CharField(required=False)
    customer_phone = serializers.CharField(required=False)
    customer_email = serializers.CharField(required=False)
    customer_extra = serializers.CharField(required=False)
    payment_type = serializers.CharField()
    commission = serializers.FloatField(required=False)
    commission_sum = serializers.FloatField(required=False)
    attempt = serializers.CharField(required=False)
    sys = serializers.CharField()
    _param_user = serializers.CharField()
    _param_tariff = serializers.IntegerField()
    _param_duration = serializers.IntegerField()
    products = serializers.ListField(child=serializers.DictField())
    payment_status = serializers.CharField()
    payment_status_description = serializers.CharField(required=False)
    payment_init = serializers.CharField(required=False)


class PaymentSerializer1(serializers.Serializer):
    user = serializers.IntegerField()
    tariff = serializers.IntegerField()
    duration = serializers.IntegerField()
    order = serializers.IntegerField()
